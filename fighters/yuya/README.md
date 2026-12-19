# Yuya Fungami (`yuya`): phase 1

Yuya Fungami (JoJo's Bizarre Adventure, from All-Star Battle R: ASBR) with his Stand Highway Star, as a **new kind
`0x4A`**: folder `fighter/yuya`, Capitalised name `Yuya`, character id **68**, menu name **"Yuya"** (the user, Dec 18: "Rename Yuya from \"Yuya Fungami\" to Yuya";
phase 1 to the follow-ups package shipped "Yuya Fungami"), subtitle **"Speed King"**, on **Rosalina's base** (`rosetta`, `0x27`). Highway Star is **his own Luma**: weapon kind **`0x1AB`**
(a copy of Rosalina's `tico`, article 0 of Yuya's own article list), driven by its own MSC.

Phase 1 is a test of the one thing the whole design rests on (`docs/yuya-build-plan.md` 2.1 / 2.2): **can Luma be
pinned to Yuya and switched on / off and hidden by MSC alone?** Everything else is Rosalina's for now: her model,
animations, moves, stats, sounds, portraits, series and CPU AI. Not an Ultimate port (Yuya isn't in Ultimate): the
values come from Smash 4's files, the user's answers or are placeholders, as noted.

Trait: **Technical** (user), on hold: not in `docs/character-traits.md` or `kirby_copy_trait()` yet, and Kirby's copy
of Yuya waits for a later phase (Kirby copying kind 0x4A gets the default).

## What's built

### Executable (`tools/yuya_cave.py`, `tools/exe_chain.py` step `yuya`)

The chain: base c5f30431 (Incineroar v5) -> series -> gaogaen_rope -> acmd_vars -> trail_guard -> line_guard
(e809477c, the user's line_guard v1 executable, reproduced byte for byte) -> **yuya** (`39fa2062e97321badd013ede77350998bcfc7cf9`,
Cemu RPXHash 16f2878f). One step, four parts, each checked against a stepwise build:

1. `kind_expand_incremental.py build` with `tools/extra_kinds.json`'s `yuya` record (old spec: the record left out;
   `--list` the earlier ports' article lists, read from the executable's descriptor copies). Ten kinds overflow
   kind_expand's old cave past 0x04BAD800, where costume_group, sound_alias and kirby_copy_pool live, so
   **`kind_expand.SPILL`** (`--spill 0x04BAD800:0x04C2A000:0x04C2C000`) moves every allocation that would cross
   0x04BAD800 to the new region `kind_spill` (0x04C2A000 - 0x04C2C000, used to 0x04C2B360): the tail cases, the
   descriptor switch table (now 0x04C2A8F0) and the sound-name tables. The nine-kind spec without SPILL lays as before.
   Kind 0x4A: Rosalina's specializer, descriptor, vl cases and AI; id 68 named `Yuya`, its save record and random-scan
   entry; base_effects loads his own effect bank (0x34A); base_customs gives id 68 Rosalina's custom moves.
2. The words other caves had written into the re-laid region, at their new places (3): Greninja's descriptor case
   (entry 0x30 of the moved switch = 0x04BF49E0) and kirby_copy_pool's two hooks on Sephiroth's vl cases.
3. sound_alias row 0x4A (0x04BAE14C, 3 words): his own bank ids answer to Rosalina's (se 2043, vc 6038, cheer 6112).
4. `weapon_expand_append.py`: weapon kind 0x1AB (Rosalina's tico copied: per-kind table entries, descriptor copy /
   cases, singleton) in the new region `yuya_weapons` (0x04C2C000 - 0x04C2C4F0) and Yuya's own article list (tico ->
   0x1AB at article 0; descriptor +8 = the list). **No vtable slot is nulled** (see "Native follow" below).

The text grows to 0x04C2D000; the rollback snapshot's cave range runs from 0x04B77E20 to the text end, so both new
regions are in it. Everything the step writes is tables and data: no hook, no run-time writable state.

`tools/gaogaen_rope_cave.py` now builds against the spec "as of the rope" (`as_of_rope`: kinds past 0x49 and weapon
kinds past 0x1AA left out), so the earlier chain steps make the same bytes whatever `extra_kinds.json` gains later.

### Data (`tools/add_fighter.py --only yuya`, `--folder`)

- `fighter/yuya/`: Rosalina's folder (443 files; 435 byte-identical to vanilla `fighter/rosetta`), her effect ids
  renumbered 0x327 -> 0x34A in the body and tico ACMD; the Luma's model / motion / scripts under `model/tico`,
  `motion/tico`, `script/animcmd/weapon/tico`.
- Sounds: Rosalina's vanilla banks with Yuya's own BINF ids (`tools/sound_bank_ids.py copy-base`; se 46288, vc 46289,
  cheer 46290; `reference/port_sound_ids.json`), her soundseq / voiceanim.
- `script/msc/yuya.mscsb` (from `yuya.c`) and `script/msc/tico/tico.mscsb` (from `weapons/tico.c`): below.
- `script/animcmd/body/game.bin`: roll-off speed added (`tools/rolloff_acmd.py --plain --add 2.2 EscapeF EscapeB`;
  EscapeB created; the other 173 scripts unchanged).
- Params: `fighter_param.bin` with Rosalina's row as kind 0x4A, `fighter_param_vl_yuya.bin` (= vanilla
  `fighter_param_vl_rosetta.bin`), the AI tables, simple mode, cheer table, `ui_character_db` (id 68 at position 68),
  `ui_layout_db`, `ui_skill_db`, `ui_sound_call_voice_db` (Rosalina's announcer call).
  `fighter_param.bin` is Incineroar v4's (sha1 8ad1d7d9, the last one a package shipped; it has Giga Mac's air
  edits) plus kind 0x4A's row (`fighter_param.py add ... rosetta 0x4A`; every other value kept), sha1 0fcee346.
  `ui_character_db` is css_portraits_fix_v2's, `ui_layout_db` the user's.
- `param/ui/result_param.bin`: the user's file plus a `yuya` entry, a copy of `rosetta`'s (`result_param.py add ...
  yuya --like rosetta`).
- `sound/config/commonsoundtable.csb`: the user's file plus record 0x47 for Yuya = Rosalina's (`fighter_extras.py
  common ... --only yuya`).
- `ui/message/melee.msbt` (English): the user's with MmelCharaN_68 "Yuya Fungami", the C / R "YUYA FUNGAMI", the
  subtitle "Speed King". Renamed Dec 18 (follow-ups package): N "Yuya", C / R "YUYA" (`extra_kinds.json` title "Yuya";
  phase 1's file with the three texts set, every other text unchanged, round trip checked). French / Spanish: not shipped (the user's files hold no port names).
- `ui/replace/chr/...`: Rosalina's vanilla portraits under Yuya's names (47 files, texture ids 0x28010900 -
  0x2801092E); `chr_40` / `chrn_41` don't exist for her in the UI dump.

### Yuya's MSC (`yuya.c`)

Rosalina's MSC (`mscdec -x tools/mscinfo.xml`) plus `tools/universal_mechanics.py --name yuya` (reverse tilts
func_247 / 248; tilts / down smash / shield out of run, dash and the turns func_715 - 732; roll-off Hero's momentum,
speed 2.2, air multiplier 1.0: func_362 / 363 / 370 / 372 / 381 / 382, Fall's main func_501, the per-frame hook
func_82), plus the Stand code at the end (`yy_*`):

- **Shared state** (Yuya's float VARs, seen by the Luma as `SLOTn_SHARED_0 - 2` = 0x0F000340 + 8 x slot + k,
  `docs/position-variables.md`):
  `VAR_24` (0x0F000318) Stand on; `VAR_25` (0x0F000319) hidden; `VAR_26` (0x0F00031A) the Luma's claim (1 when Yuya
  makes his Luma, 2 once it has found him: dittos).
- **Spawn** (`yy_spawn`): his Luma is made (`ArticleModule(0x2710, 0)`) at match start (Entry 0x14F: its init
  func_2161 and the status-shift hook, whichever runs first) and at the first status after a KO, **only when he has
  none** (`ArticleModule(0x2717, 0)`), so a Luma that outlived the KO is kept.
- **Toggle** (`yy_toggle_check` / `yy_toggle_step`): **shield + special on the ground** (special pressed in GuardOn
  0x1B or Guard 0x1C) goes to GuardOff (0x1D), whose loop then does nothing else until the toggle's end lag is over.
  No cooldown. Placeholder lag (user: its own startup and end lag; later the lengths of ASBR's `STY_S_IN` /
  `STY_S_OUT`): counted from the press frame, the **Stand switches on frame 6** (`yy_toggle_startup()`) and Wait is
  asked on **frame 16** (`yy_toggle_total()`). A status change before frame 6 (a hit) cuts the toggle short with the
  Stand as it was; after frame 6 the new state stays.
- **The air switch** (`yy_air_check` / `yy_air_step`, the phase 1 fix: the user's test found the toggle ground-only,
  and "Airdodge should be able to cancel into Stand On/Off up to frame 5"): in the air shield is the air dodge
  (EscapeAir 0x22); **special pressed on its frames 1 - 5** (`yy_air_window()`) cancels it into the switch (EscapeAir's
  loop func_377). **Frame counting**: frame N of the air dodge is the game's own EscapeAir frame count, status int
  `0x11000002`: its main sets it to 1 on the dodge's first frame (func_376 zeroes it, then calls its per-frame function
  func_379, which adds 1) and func_379, as `global16`, adds 1 on every later frame in func_11 before the status loop
  reads it (func_11 also sets the `global18` / `global20` every loop reads). It is the count the vanilla loop times
  the dodge's techs and item catches by. The cancel ends the dodge's intangibility (`HitModule(0x2710, 0)`, at the
  press and again at Fall's status change; Rosalina's EscapeAir ACMD has no Body_Collision, the window is the
  motion's) and asks **Fall (0xE)**, the switch's air host (`yy_tog_air` = 1), whose loop (func_503) then does nothing
  else until the lag is over: Rosalina's fall motion; his gravity, air drift and the speed he had in the dodge, as at
  the dodge's own end into Fall; fast fall works (func_553 runs in Fall's per-frame `global16`, not the loop). The
  same clock and constants as the ground toggle: the press is the switch's frame 1, the Stand flips on frame 6
  (`yy_toggle_startup()`), and on frame 16 (`yy_toggle_total()`) Fall's own loop runs again (he can act).
  - **Landing** during it (`global18` 0 in the held Fall, before frame 16) asks GuardOff, and the ground toggle
    (`yy_toggle_step`) finishes the switch with the count kept: the flip and the end (Wait) on the same frames as in
    the air. Chosen over ending the switch on landing (a press that silently does nothing when he lands early) and
    over a landing status of its own (new code, a second landing path): one host per situation, the same total lag.
    Landing on frame 16 or later is the game's own landing (Fall's loop runs then).
  - A **hit** (any status change but Fall / the landing's GuardOff) cuts it short as on the ground: before frame 6 the
    old state, after it the new (`yy_status_shift`).
  - A **ledge grab interrupts it** (the user: "A ledge grab should interrupt the switch"; in phase 2's release): Fall's
    own cliff check (func_56, CliffCatchMove 0x72) now runs before the hold in func_503 (the two calls swapped, nothing
    else), so the ledge is caught on any held frame and `yy_status_shift` ends the switch as a hit does: caught on
    frames 2 - 6 the old Stand (the frame's step, and so the flip on 6, doesn't run), from 7 on the new. Everything
    else stays held: no attack, jump, air dodge or special until frame 16.
  - No limit per airtime, as Smash 4's air dodge has none; no cooldown. Not on the dodge's landing frame (`global18`
    must be air: the game's landing).
  - Shield + special on the same frame from a fall: the game's own order (specials before the air dodge, func_58 then
    func_62 in func_41), so most likely a special move, not checked in game.
- **Hide / show** (`yy_status_shift`, run by func_80 at every status change): `VAR_25` = 1 in every status of
  `yy_hide_status()` and 0 in every other. **The Stand flag `VAR_24` is never touched by a hit**: it is the flag
  saved when the hit landed, so when Yuya leaves the hidden statuses Highway Star comes back if and only if the
  Stand was on at the hit (ASBR: every hit, light flinches included, makes him vanish; he returns when Yuya can act).
- **KO**: at Dead (0xB1) the Stand goes off (`VAR_24` = 0): **he respawns in Stand off** (user: the Stand doesn't
  carry over a lost stock). Match start is Stand off too.

**The statuses Highway Star hides in** (`yy_hide_status`; names from `reference/msc-note-sheet/Actions_Fighters.csv`):

| Statuses | What |
|---|---|
| 0x3F - 0x44 | grabbed: CapturePull, CaptureWait, CaptureDamage (pummel), CaptureCut, CaptureJump (grab escape), Thrown |
| 0x45 - 0x4C | every hit: Damage (ground flinch), Damage (air flinch), DamageFly (tumble launch), DamageFlyRoll, WallDamage, CeilingDamage, floor bounce, DamageFall (tumble) |
| 0x4D - 0x58 | knocked down: DownBound, DownSpot, DownWait, DownEat, DownStand, DownForward / Back, DownAttack, DownDamage |
| 0x59 - 0x63 | shield break and its tumble, DownFuraFura, FuraFura (dizzy) start / loop / end, sleep (start / loop / air / end), stun |
| 0x64 - 0x68 | techs: in place, roll, wall tech, wall-tech jump, ceiling tech |
| 0x83 - 0x89 | tripped: Slip, SlipDown, SlipAttack, SlipStand, SlipEscapeF / B |
| 0xB1, 0xB2, 0x14C | Dead (KO), Rebirth (respawn platform), waiting to respawn |
| 0xB4 - 0xC1 | footstooled (pose, end, air, fall); grabbed by Ganondorf's up / side special, Captain Falcon's up special, Bowser's side special, Donkey Kong's cargo throw |
| 0xC2 - 0xC7 | buried, frozen and their escapes |
| 0xCD, 0xDA | Tornado, Link's / Toon Link's Final Smash |
| 0xDF - 0xF0 | inhaled / swallowed (Kirby, Dedede), Wario's bite, Diddy Kong's side special, Yoshi's egg and grab |
| 0xF6, 0xF7 | Robin's Nosferatu, Midna / Master Hand grabs |
| 0x100 - 0x103 | Beetle, Mega Man's Final Smash |
| 0x109, 0x110 - 0x112, 0x114 - 0x14B | other fighters' Final Smashes (and their scenes), Galaga, Nabbit, Zoroark, Mewtwo's side special, Ryu's focus crumple (0x139 / 0x13A), Corrin's side-special pin, ... |

Not hidden: shield stun (0x1E GuardDamage), an edge slip (0x7D MissFoot), the ledge, items, swimming, Entry / Win /
Lose, his own moves. Highway Star is visible only with **Stand on and not hidden**.

Later phases (user): a hit during **Stand Rush** turns the Stand off and he doesn't come back (phase 1 has no Stand
Rush); **hits on Highway Star during Stand Rush and the travelling specials do hurt Yuya** (`docs/yuya-build-plan.md`
2.3, Route 1: proxy hurtboxes on Yuya).

### Highway Star's MSC (`weapons/tico.c`)

Rosalina's Luma MSC with every status replaced (`yy_register`, after Rosalina's own registrations in func_43): for
statuses 0 - 0x31 pre / main / end are `yy_pre` / `yy_main` / `yy_end` and init / exec / the sixth none. So **no AI,
no following, no falling, no catch-up, no KO countdown, no respawn timer**: whatever status the game or Rosalina's MSC
asks for, it is the pinned idle. `yy_pre` is Luma's vanilla status 4 pre (`StatusModule(5, 5, 2, 0, ...)`). The pin
is `global14` (`yy_pin`), which func_13 calls every frame (hitlag / stop frames too) before the status loops:

- **Owner** (`yy_find_owner`): the kind-0x4A slot whose claim is 1 (nearest of those; the claim then set to 2), else
  the nearest Yuya. Searched again when the slot is no longer kind 0x4A. No Yuya: hidden, not moved.
- **Position**: Yuya's position (0x0F000020 + 4 x slot + n) plus **(-7 x his facing, +6)** (`yy_offset_fwd()` /
  `yy_offset_up()`: placeholder, behind his shoulder; ASBR's per-move `STAND_OFFSET_SET` later), set with
  `PostureModule(0x2714, x, y, z)`; his facing copied (`PostureModule(1)` + `(2)` when it differs). Not moved while
  Yuya is Dead or waiting to respawn.
- **Never hit, never hits**: `HitModule(0x2710, 3)` (hurtbox off) and `AttackModule(0x2719)` (attacks cleared)
  **every frame**, shown or not. So he can't take damage, be launched or be KO'd by an attack.
- **Visible** (`VisibilityModule(0x2710, 1 / 0)`) iff `SLOTn_SHARED_0` (Stand on) and not `SLOTn_SHARED_1` (hidden).
- **Motion**: Rosalina's Luma's FreeWait1 (motion 0x3D, `FitRosettaTicoMainA00FreeWait1`; the id is the index in the
  executable's tico motion table 0x10421320, 121 crc32s), replayed when it ends or something else plays.

### Native follow

Luma's native per-frame code (vtable +0x74 0x031E4238 and friends) has no position write found in it, so phase 1
pins by MSC only (kinetic 2, every status replaced, the position set every frame) and nulls no slot. **If Luma
drifts, lags behind, jitters or snaps between Yuya and somewhere else in game**, the native follow still moves him:
the next build nulls +0x74 (then +0x34, +0xEC) for kind 0x1AB only (`weapon_expand_append.py` would need its `nop2`
support on a plain copy). Still to see in game.

## Placeholders and approximations

- (Phase 2 replaces the portraits, plates and series: "Phase 2: UI" below.) Model, animations, moves, hitboxes,
  stats, sounds, effects, portraits (name plates say Rosalina), announcer call,
  series (Mario's: JoJo would need a new series entry, an executable change), CSS position, CPU AI: Rosalina's.
- Toggle lag 6 / 16 frames, Highway Star's offset (-7, +6) and idle motion: placeholders.
- Rosalina's moves that use Luma (Luma Shot, Star Bits, Gravitational Pull's and every normal's Luma half): the
  Luma just floats; Rosalina's MSC still asks for his statuses, which all land in the pinned idle.
- Highway Star can be one frame behind Yuya (the order the game updates them in; Luma reads Yuya's position as the
  game last wrote it).
- Highway Star is never KO'd by damage (no hurtbox); whether the game's blast zone removes him when Yuya is KO'd
  (he's pinned to Yuya until Dead) isn't known: either way a new one is made at respawn if he's gone.
- No win cameras: `motion/camera/result/yuya/` isn't shipped (Rosalina's vanilla camera isn't in the dumps used), so
  the results screen uses its default camera for him (port_check R1, below).
- No victory fanfare record (`bgm_fighter.fbb`): the user's current file isn't available to add to (port_check A4).

## Tests

    python3 tools/yuya_msc_test.py YUYA.mscsb TICO.mscsb     # the Stand's MSC in the interpreter (88 checks)
    python3 tools/yuya_cave.py test OUT.rpx IN.rpx           # the executable step (and the five tests it runs)

- `tools/yuya_msc_test.py` (Yuya's and the Luma's compiled MSC run in `rolloff_hold_test.py`'s interpreter, modules
  mocked): A spawn (Entry either order, once; after a KO; never a second), B toggle (GuardOn / Guard + special asks
  GuardOff, the Stand flips on frame 6, Wait asked on frame 16, nothing in the air or without the press, off again),
  C a hit cutting the toggle short (before / after the switch), D every status 0 - 0x156 hidden exactly per the list
  with the Stand flag kept, back after flinch / tumble / down / grab only if the Stand was on, E KO (Stand off at
  Dead, no Luma made at Dead / waiting, one at Rebirth), F the Luma's whole status table and pre, G the pin (offset,
  facing, turns, not moved while Yuya is dead), H visibility, I owner and claim (dittos), J the idle motion, K the air
  switch (the dodge run as the game runs it: its main, then func_379 and its loop each frame; the cancel on frames 1 - 5
  only, the count = the frame, the intangibility cleared, nothing without the press / with another button / on the
  ground; Fall held 2 - 15, the flip on 6, Fall's own loop on 16, both ways; a hit after frames 4, 5, 6, 10; landing on
  frames 3, 5, 6, 10, 15 -> GuardOff, flip on 6, Wait on 16; landing on 16: the game's; a plain Fall and a Fall after
  a ground toggle not held; two switches in one airtime; a ledge grab on held frames 3, 6, 8: CliffCatchMove with the
  Stand old / old / new, the switch over; nothing let through on held frames 2 - 15 with every transition on, every
  input in and the probe set, while the same inputs in a plain Fall take an action).
- `msc_stack_check`: 0 of 2326 (Yuya) / 0 of 303 (Luma) scripts with stack problems. `msc_fingerprint` against
  vanilla: Yuya's 23 changed functions are exactly the universal mechanics' and the Stand hooks (func_80, 400, 406,
  410, 2161); the Luma's only func_43. Decompile -> recompile round trip: 0 functions differ (both).
- The air switch (phase 1 fix, `yuya.mscsb` sha1 c5de75b7): `msc_stack_check` 0 of 2329; `msc_fingerprint` against
  phase 1's (1b2fa2ad) with `--added 3`: 3 functions differ, func_377 (EscapeAir's loop), func_503 (Fall's loop) and
  func_2322 (`yy_status_shift`), plus 12 flagged "only in function addresses" that are a constant 0x20000 which
  happens to be func_780's new address (instruction by instruction, with jumps taken relative and pushed function
  addresses by function number, only those 3 differ). Round trip 0 differ (2329). `rolloff_hold_test.py`: Yuya as
  Hero's. The Luma's MSC is unchanged (ff9a5d1b).
- The ledge grab through the air switch (for phase 2's package, `yuya.mscsb` sha1 089257f3): against c5de75b7
  `msc_fingerprint` 0 functions differ (the same instructions: func_503's two checks only swapped) and instruction by
  instruction only func_503; against phase 1's (1b2fa2ad, `--added 3`) the same 3 as above. `msc_stack_check` 0 of
  2329, round trip 0 differ, `rolloff_hold_test.py` Yuya as Hero's, `yuya_msc_test.py` 88 checks, 0 failed.
  `rolloff_hold_test.py`: Yuya as Hero's.
- `yuya_cave.py test`: the one-call patch = the stepwise build; kind_expand words below the spill boundary or in
  kind_spill; costume_group / sound_alias / kirby_copy_pool unchanged but the 0x4A row; kind_expand_test (584 ok),
  base_effects_test (45), base_customs_test (6), sound_alias_cave_test (58), weapon_expand_test (397) with no
  failure but the by-design ones: comparisons against the already-expanded input (its "unpatched" side), the 3 moved
  words, Yuya's own article list, Sephiroth's kirby_copy_pool hooks.
- Rollback (all on vanilla v288, be400445, line_guard e809477c and 39fa2062): `check_gameplay_sites` 0 of 3597
  sites differ; `check_loaded_words` 0 ERROR; `rpx_reloc_at` on the 35 words the step changes in the original text:
  no import relocation.
- `port_check.py yuya PKG --rpx ... --vanilla ...`: what doesn't fit a non-Ultimate stand-in. ERRORs: B1 / S7 / E13 /
  F3 (Rosalina's moves, effects and faces are the placeholders by design), A1 article-skin (a zero-scale bone in
  Rosalina's Luma motions), E12 effect-leak, S12 loop-spin (three of her effect scripts), T1 texture-clash (two of
  her own effect folders), F4 display-face: all in files byte-identical to vanilla Rosalina's (effect.bin: only the
  ids renumbered); R1 win-camera (above). WARNs: A4 fanfare, U5 series, K1 trait (on hold), U6 the select screen's
  preload (the known blank panel portraits), the base-leftover lists.

## What to test in game (no debug build needed)

Install the package, pick **Yuya** (Rosalina's art, id 68), Training mode or a match.

1. **At the start Highway Star is off** (nothing next to Yuya). Hold shield and press special on the ground: Yuya drops
   his shield, and a few frames in **Luma appears just behind his shoulder**. Do it again: he disappears.
   - Nothing ever appears: the Luma isn't made or isn't shown. Tell me (and whether Rosalina's own Luma appears in
     a match with her).
   - Yuya does a special move instead: the toggle input isn't read in the shield.
   - **In the air** (the fix): air dodge, then special on its frames 1 - 5: the dodge stops, he falls (Rosalina's
     fall), the Stand switches a few frames in, he can act after ~16 frames; landing during it finishes it standing.
2. **Move around with the Stand on**: walk, dash, run, turn, jump, double jump, fall off the stage, land, roll, ledge.
   Luma should stay at the same spot relative to Yuya and face his way.
   - **Stays glued: the pin works and the Highway Star plan holds.**
   - Glued but a frame behind on fast moves (a small trail when dashing): the update order; fixable, not a blocker.
   - Drifts away, slides back towards Yuya, jitters, falls, or flickers between Yuya and another place: the game's own
     Luma follow is still moving him; the next build turns it off for Yuya's Luma.
3. **Get hit with the Stand on**, by the lightest hit (a jab) and by a strong one (tumble, a knockdown), get grabbed
   and thrown, get your shield broken: **Luma vanishes for the whole hit / grab / dizzy and comes back as soon as Yuya
   can act**. With the Stand off he stays off after the hit.
4. **Toggle and get hit at once**: hit during the first few frames of the toggle keeps the old state, later keeps
   the new one (either is fine; tell me if it ever gets stuck half-way: Yuya frozen in the shield drop, or Luma
   visible while hidden).
5. **Hit Luma** (attack the spot where he floats, throw items at him): nothing happens to him or Yuya. He never hits
   anyone.
6. **Get KO'd with the Stand on**: on the respawn platform and after it the Stand is **off**; turning it on works
   again (Luma back).
7. **Two Yuyas** (or Yuya against Rosalina): each Luma follows its own Yuya; Rosalina's Luma acts as always.
8. Use Rosalina's specials: Luma won't shoot or join in (expected in phase 1); tell me about any freeze or crash.

Tell me which of these differ, and for 2. which of the three you see.

## Later phases (user's notes)

- **Facial animation for both Yuya and Highway Star** is wanted: solve the bone budget (Yuya 178 bones), don't drop
  the face bones.
- Costumes: **ASBR's four colours** now, more later.
- Sounds: **ASBR's voice files**.
- Stand Rush and the travelling specials: hits on Highway Star then **do** hurt Yuya; a hit during Stand Rush turns
  the Stand off and he doesn't come back.
- The toggle's lag becomes the lengths of ASBR's `STY_S_IN` / `STY_S_OUT`; the offsets ASBR's `STAND_OFFSET_SET`.
- `docs/yuya-build-plan.md` (the plan) and `docs/yuya-moveset-plan.md` (the moves).

## Editing Yuya / Highway Star's params

**The sheet:** `reference/params/vl/Yuya_and_Highway_Star.csv`: every value of `fighter_param_vl_yuya.bin` with what it
does for Yuya / Highway Star now, a status (Stand on stat, Highway Star: used, Yuya: used, Stand-off special, Unused now
(Rosalina/Luma only), Unknown), its evidence and confidence. `tools/fighter_param_vl.py` labels his file with it
(`dump fighter_param_vl_yuya.bin`, no `--kind` needed). `tools/yuya_param_labels.py` writes it from the shipped files,
plus a spreadsheet (a sheet per section, his fighter_param row 74, and what is not in a param file: Highway Star's
game.bin scripts per move, Yuya's body script flags, the MSC constants) and the **Smash Forge labels**
(`reference/params/vl/smashforge/`: copy the two .ini files into Forge's `param_labels` folder, README.txt there;
`tools/forge_labels.py check` reads them as Forge does).

| Change | File | Where | Rebuild |
|---|---|---|---|
| Stand-off stats: walk / run / jumps / air / gravity / weight, size (44) | `param/fighter/fighter_param.bin` | row 74 (kind 0x4A); `tools/fighter_param.py set FILE OUT 74 INDEX=VALUE` | none |
| Stand-on stats | `param/fighter/fighter_param_vl_yuya.bin` | group 13 (m12) fields 0 - 3, 5 - 14, 16 - 18, all 4 entries alike; `tools/yuya_stats.py set` (-1 = the Stand-off value) | none |
| A move's cancel frame, intangibility, blend | the vl file | group 1, entry = motion id (StandOn* 0x253 - 0x269), value 2 / 3 - 4 / 1 | none |
| His hurtboxes, ledge-grab boxes, ground box, idle odds | the vl file | groups 5, 7, 4, 2 | none |
| Air down special drift and gravity (both Stands) | the vl file | group 16 (m15) fields 0 - 2, all 4 entries | none |
| Highway Star's HP (9999) and the knockback he takes | the vl file | group 17 (m18) fields 6, 8, 9 | none |
| Highway Star's hurtbox, the Power Star (his Final Smash), his crawl speeds | `fighter_param_vl_rosetta.bin` (Rosalina's: the game reads hers for him, his copies do nothing) | groups 18, 23+, 16+ | none; changes Rosalina too |
| Hitboxes: damage, angle, knockback, size, frames | `fighter/yuya/script/animcmd/body` and `weapon/tico` game.bin | Sm4shCommand (the spreadsheet lists Highway Star's script per move) | none |
| Highway Star's offsets from Yuya, travel speeds, up special flight and ledge box, smash shake; the Stand toggle; the specials' charge, travel and footprint values; the drain and gray health | the vl file | the table below (group 13 field 15, group 16 fields 5, 6, 8 - 17, group 17) | none |
| The rest: special timings tied to their animations, Stand Rush windows, the open-decision switches | MSC constants (`yy_*()` in `yuya.c` / `weapons/tico.c`) | the spreadsheet's "MSC constants" sheet | MSC recompile: send the values |

### The Stand / Highway Star values in the vl file

The MSC reads these from `fighter_param_vl_yuya.bin` (they were constants in `yuya.c` / `weapons/tico.c`), so Smash
Forge edits them: open the file, change the value, save, start a new match (the game copies them when the match starts).
**Groups 13 and 16 have four entries (the custom slots 0 - 3): give all four the same value.** Group 17 has one entry.
The shipped values were the old constants (yuya_vl_params); the bug 1216 gameplay package changes group 17 fields 35 / 37
(1 / 2 -> 1.5 / 3, "Bug 1216 gameplay fixes" G2).

How they are read: Yuya's WorkModule categories 5 / 8 are his custom slot's entry of groups 13 / 16 (`WorkModuleF(0,
0x080000xx)` / `WorkModule(0x6, 0x1X0000xx)` in `yuya.c`); Highway Star's category 4 is group 17 entry 0 (his param
getter `0x04C2C408` reads `[mgr+0x26D8]+0x158`, Yuya's file's m18 entry 0; tico native `0x031EC540` reads `0x04000008`
from it), read through `yy_vl(field)` in `tico.c`; and his categories 2, 3, 5 - 8 are Yuya's (tico native `0x031E358C`,
Luma class vtable `0x101833C4` +0x20, copies his owner's category pointers into his WorkModule; vanilla Luma's MSC reads
Rosalina's `0x1500000F` / `0x16000002` that way), so the values both use (the up special's travel) live once, in
group 16. All are static: the same every frame and in every rollback.

Units: "units" are Smash units (x Yuya's size, fighter_param 44, where noted); "ASBR units" are ASBR's cm (x 0.1 =
Smash units, x his size); ASBR speeds are cm per 1/30 s (Smash units a frame = speed / 20; a move's distance = speed x
0.5 a frame over its window); ASBR health x 0.4 = Smash %. The spreadsheet / CSV and the Forge tooltips say the same.

| Smash Forge | ID | Name (Forge label) | Default | Unit | Was |
|---|---|---|---|---|---|
| Group [13] > Entries [0]-[3] > 15 | `0x1500000F` (u32) | Stand off: drain tick interval | 20 | frames | `yuya.c yy_dr_every()` |
| Group [16] > Entries [0]-[3] > 5 | `0x18000005` (u32) | Stand toggle: switch frame | 6 | frames | `yy_toggle_startup()` |
| Group [16] > Entries [0]-[3] > 11 | `0x1800000B` (u32) | Stand toggle: total frames | 16 | frames | `yy_toggle_total()` |
| Group [16] > Entries [0]-[3] > 6 | `0x08000006` | Up special: shortest travel (Stand on; its flight speed is slowest here) | 40 (was 33: "Stand-on tuning") | units x size | `yy_hi_dist_min()`, `tico.c yy_tv_dmin()` |
| Group [16] > Entries [0]-[3] > 8 | `0x08000008` | Up special: longest travel (full charge, Stand on; the Stand off keeps 139.297, the constant `yy_hio_dist_max` / `tico.c yy_tvo_dmax`) | 110 (was 139.297 for both: "Stand-on tuning") | units x size | `yy_hi_dist_max()`, `tico.c yy_tv_dmax()` |
| Group [16] > Entries [0]-[3] > 9 | `0x08000009` | Stand off: up special shortest travel | 23.5 | units x size | `yy_hio_dist_min()`, `tico.c yy_tvo_speed_of()` |
| Group [16] > Entries [0]-[3] > 10 | `0x0800000A` | Stand off: side stomps, nearest (uncharged) | 13 | units x size ahead | `yy_fs_dmin()` |
| Group [16] > Entries [0]-[3] > 12 | `0x0800000C` | Stand off: side stomps, farthest (full charge) | 69.6 | units x size ahead | `yy_fs_dmax()` |
| Group [16] > Entries [0]-[3] > 13 | `0x0800000D` | Stand off: drain amount (AbsorbLifeDamage) | 0.2 | ASBR health a tick (x 0.4 / 2 = % a frame) | `yy_dr_absorb()` |
| Group [16] > Entries [0]-[3] > 14 | `0x0800000E` | Stand off: drain heal (AbsorbLifeRecover, as gray health) | 0.2 | ASBR health a tick | `yy_dr_recover()` |
| Group [16] > Entries [0]-[3] > 15 | `0x0800000F` | Stand off: gray health recovery (cureLifeRecoverValue) | 1 | ASBR health a tick | `yy_gr_recover_cmn()` |
| Group [16] > Entries [0]-[3] > 16 | `0x08000010` | Stand off: gray health delay | 180 | frames (whole) | `yy_gr_delay()` |
| Group [16] > Entries [0]-[3] > 17 | `0x08000011` | Specials: max charge frames (Stand-on side / up, Stand-off neutral / side) | 60 | frames (whole) | `yy_s_charge_max()`, `yy_hi_charge_max()`, `yy_fn_charge_max()`, `yy_fs_charge_max()` |
| Group [17] > Entry [0] > 0 / 1 / 2 | `0x04000000` - `02` | HS: preset offset, forward / up / sideways (every move without its own) | 40 / 10 / 50 | ASBR units | `tico.c yy_live()` |
| Group [17] > Entry [0] > 3 / 4 / 11 | `0x04000003`, `04`, `0B` | HS: dash attack offset, forward / up / sideways | 50 / -10 / 30 | ASBR units | `yy_live()` |
| Group [17] > Entry [0] > 12 / 19 / 20 | `0x0400000C`, `13`, `14` | HS: down smash offset, forward / up / sideways | 80 / 10 / 50 | ASBR units | `yy_live()` |
| Group [17] > Entry [0] > 21 / 26 / 27 | `0x04000015`, `1A`, `1B` | HS: forward air offset, forward / up / sideways | 50 / -40 / 50 | ASBR units | `yy_live()` |
| Group [17] > Entry [0] > 30 / 36 | `0x0400001E`, `24` | HS: up special offset, forward / up (Stand on) | 50 / 20 | ASBR units | `yy_live()` |
| Group [17] > Entry [0] > 47 | `0x1400002F` (u32) | HS: sideways offset counts as distance (1: in front = hypot(forward, sideways); 0: dropped) | 1 | switch | `yy_flatten_depth()` |
| Group [17] > Entry [0] > 52 | `0x04000034` | HS: command grab reach (Stand-on neutral) | 90 | ASBR units | `yy_n_travel()` |
| Group [17] > Entry [0] > 54 | `0x04000036` | HS: travel speed, forward tilt (Yuya's frames 3 - 9) | 30 | ASBR speed | `yy_trav_out()` |
| Group [17] > Entry [0] > 13 | `0x0400000D` | HS: travel speed, forward smash (5.33 - 11.33) | 25 | ASBR speed | `yy_trav_out()` |
| Group [17] > Entry [0] > 14 / 15 / 16 / 17 | `0x0400000E` - `11` | HS: travel speed, dash attack 1 - 4 (13.33 / 17.78 / 21.11 / 27.78 - 37.11) | 15 / 70 / 40 / 10 | ASBR speed | `yy_trav_out()` |
| Group [17] > Entry [0] > 18 / 31 | `0x04000012`, `1F` | HS: travel speed, side special uncharged / added at full charge | 5 / 30 | ASBR speed | `yy_trav_out()` |
| Group [17] > Entry [0] > 32 / 33 / 34 | `0x04000020` - `22` | HS: travel speed, down special 1 - 3 (5 / 10 / 12.5 - 24.5) | 5 / 10 / 12 | ASBR speed | `yy_trav_out()` |
| Group [17] > Entry [0] > 35 / 37 | `0x04000023`, `25` | HS: up special flight speed, uncharged / full | 1.5 / 3 (bug 1216 G2; were 1 / 2) | units a frame x size | `yy_tv_speed_l()` / `_h()` |
| Group [17] > Entry [0] > 41 / 42 / 43 | `0x04000029` - `2B` | HS: up special ledge box, front / back / top | 15 / 9 / 23 | units x size | `yy_tv_box_front()` / `_back()` / `_high()` |
| Group [17] > Entry [0] > 44 | `0x0400002C` | HS: smash charge shake | 0.3 | units x size | `yy_shake_amp()` |
| Group [17] > Entry [0] > 45 | `0x0400002D` | Stand off: neutral kick distance (charge x this) | 40 | units x size | `yy_fn_dist()` |
| Group [17] > Entry [0] > 46 | `0x0400002E` | Stand off: down runner speed | 1.5 | units a frame x size | `yy_fd_speed()` |
| Group [17] > Entry [0] > 48 | `0x04000030` | Stand off: down runner turn | 0.2 | speed change a frame x size | `yy_fd_turn()` |
| Group [17] > Entry [0] > 49 / 50 | `0x04000031`, `32` | Stand off: down runner leap distance / leap speed | 15 / 1.25 | units x size / a frame | `yy_fd_leap_x()` / `_leap_speed()` |
| Group [17] > Entry [0] > 39 | `0x14000027` (u32) | Stand off: down runner leap frames | 14 | frames | `yy_fd_leap_max()` |
| Group [17] > Entry [0] > 53 | `0x04000035` | Stand off: down runner reach (sideways) | 5 | units x size | `yy_fd_reach()` |
| Group [17] > Entry [0] > 38 | `0x14000026` (u32) | Stand off: down runner lifetime (0 = none) | 0 | frames | `yy_fd_life()` |
| Group [17] > Entry [0] > 40 | `0x14000028` (u32) | Stand off: down runner print interval | 6 | frames | `yy_fd_trail()` |
| Group [17] > Entry [0] > 51 | `0x14000033` (u32) | Stand off: down runner stopped by shield (0: unblockable) | 0 | switch | `yy_fd_guard()` |

The fields were picked so that nothing else reads them for Yuya / Highway Star: group 13 field 15 was read only by
Luma's (dead) MSC; group 16 fields 5, 6, 8 - 17 have no category-8 read in Rosalina's native code or in `yuya.c`
(field 7 is left alone: another fighter's kinetic code reads `0x08000007`); group 17's fields have no read in the
Luma / tico native code (0x031E0000 - 0x031F8000, constant and base-register scan) except fields 13 - 18, 31 - 35, 37,
41 - 46, 48 - 50, 53, which only Luma's kinetic class reads (vtable `0x101838D8`, kinetic types 0x21 - 0x31 / 2 / 0x20:
Highway Star is always kinetic 5), and Luma's MSC, which Highway Star no longer runs. Rosalina's guarded special code
(group 13 field 4, groups 14, 15, group 16 fields 3 - 4) and group 17's fields with another native reader (5 - 10,
22 - 25, 28, 29: e.g. 22, 23, 29 in the follow code at `0x031E4238`) were left alone. `tools/yuya_msc_test.py` (X) checks each value reads back as its old constant and that
changing one in a copy of the file changes the move.

Still MSC constants (no free field, or they belong with something else): the specials' hold frames and spawn frames
(`yy_fn_hold_f`, `yy_fn_tap_f`, `yy_fs_hold_f`, `yy_fs_spawn_f`, `yy_s_hold_f`, `yy_hi_hold_f`, `yy_hio_hold_f`,
`yy_fl_spawn`, the command grab's frames: tied to their animations), the offsets' and travels' frame windows (ASBR's
anm frames through the baked rates), the side stomps' length `yy_fs_life` (tied to their game script's hits), the
prints' tilt / aim `yy_fp_tilt` / `yy_fp_up_aim` (the effect scripts use the same angles: `tools/yuya_fx.py`), the up
special's pull / hang / slow fall / grace / travel limits, its ledge box's bottom and probe step, the Stand-off up
special's 0.5 / 1.5 speeds, the runner's spine / aim / fall / drop / gravity / lost / range stand-ins, the drain's
0.4 health ratio and HUD length, the Stand Rush windows, the dash stop, the air toggle window and the open-decision
switches (`yy_rush_free`, `yy_dr_heal`, `yy_fp_end_on_hit`, ...). Yuya can read only categories 4 - 8 (his category 4
is one value Forge doesn't show), and the free fields of groups 13 / 16 are all used.

Values that do nothing now (status "Unused now"): groups 14 and 15 (Rosalina's side / up specials), group 13 field 4,
group 16 fields 3, 4 and 7, Luma's fields of group 17 that are not listed above, and groups 18 - 23 and the members after
them (the game reads Rosalina's file for those). Group 12's stat-boost modifiers (Rosalina's) name group 13 fields 7 and
8 (now the Stand-on jump speed max and jump height) x 1.2: a "Special" stat boost (equipment / Smash Tour) may scale
them (not checked in game).

## Phase 2: models

Yuya's and Highway Star's own models from ASBR in place of Rosalina's and Luma's (`docs/yuya-build-plan.md` phase 2).
Moves and animations are still Rosalina's / Luma's until the motion converter (phase 3).

    python3 -I tools/asbr_model.py fighters/yuya/model.json ASBR_DIR VANILLA/fighter/rosetta/model OUT

`fighters/yuya/model.json` says what goes where; `tools/xfbin_skeleton.py` writes the skeletons (test:
`tools/xfbin_skeleton_test.py`); each build writes `body_skeleton.json` / `tico_skeleton.json` (`--sidecar-dir`):
every bone's source bone, bind position, frame change and ACMD joint id, and the dropped bones.

**Sources.** Yuya: `4fgm01bod1.xfbin` (skeleton, the 11 meshes, normal map, iris), `4fgm01col0`-`col3` (each colour's
`t_4fgm01_body01_d_#N` and `_s_#N`). Highway Star: `4hws01bod1.xfbin` (152 bones, 9 meshes), `4hws01col0` / `col1`.
Base: Rosalina's vanilla `model/body/c00` (material templates, mesh slots, moi / mta / ik / xmb / flp / nhb, the
material animation pacs, the metal material) and Luma's `model/tico/c00`.

**Skeletons** (ASBR is Z up in cm facing -Y: x 0.1 and turned Y up; Yuya's HipN 10.28 against Rosalina's 10.18):
- Yuya, **176 bones**: the 26 standard ones first (jtb table 0), named by the build plan's §6 table exactly (ThrowN
  new, at Rosalina's place under RotN); then **145 of his own: every skinned bone, the whole face kept** (face01 /
  face02 trees: brows, lids, cheeks, lips, jaw, tongue01-04, teeth, eye bones, tears), fingers, arm twist bones,
  knots, skirts, pockets; `spine1` (between spine = WaistN and spine2 = BustN) hangs from WaistN. Last, leaves with
  nothing skinned: Rosalina's TicoN / FaceN (her hashes; joints 1000 / 1001) and the Highway Star hurtbox proxies
  `HS_TrallN` / `HS_NeckN` / `HS_SpineN` (joints 1002-1004, under TransN at his rest trall / neck / spine). Dropped (no
  vertex, no child): the mesh nodes `tongue`, `eye_r`, `eye_l`, `face`, `body` and `l arm sub02`, `l arm sub1`,
  `l arm sub004`. Own bones are named without the `4fgm01t0 ` prefix, spaces as `_` (`l cheek 03` -> `l_cheek_03`),
  hash CRC32 of that name.
- Highway Star, **140 bones**: Luma's 14 first, his jtb Luma's (one table, 14 entries): TransN trall, RotN 4hws01t0,
  HipN pelvis, LLegJ / RLegJ thigh, LFootJ / RFootJ foot, WaistN **spine**, HeadN head, LArmJ / RArmJ **upperarm**,
  LHandN / RHandN hand, EyeN new (a leaf at Luma's place: he has no such bone); then his 126 others (calves, forearms,
  clavicles, spine1 / spine2 / neck, the face, fingers). Dropped: the mesh nodes, `l / r tears 01-03`, `l / r wep d`.
  Luma's code asks for no more joints: his scripts use joints 2000-2012, his jtb has 14 entries.
- **The bone limit** (docs/ultimate-fighter-port.md, "What the bone limit is"): not a bone count but the skinning
  palette, one per model, NUD header 0x0E + 1 matrices, up to 191 on the vanilla upload path. Yuya's NUD uses bones
  2-170 (palette 171), Highway Star's 2-139: no cut, no split meshes.
- **Bind frames.** Rosalina's (Luma's) motions key every standard bone's rotation and position, so each standard
  bone's bind frame is the base's, swung onto Yuya's own limb direction (`xfbin_skeleton.py`); his other bones keep
  ASBR's frames. A converter of ASBR's animations must use the sidecar's `frame_change` C per bone:
  world(t) = [A R_asbr(t) C | 0.1 A t_asbr(t)].

**Meshes and materials.** All of Yuya's meshes go into Rosalina's `fullhand` slot, all of Highway Star's into Luma's
`group1`; every other slot (the eye / mouth VIS meshes the material animations switch) holds one empty triangle, so
Rosalina's blinks and mouths switch nothing: the face moves only by its bones (phase 3). Materials as the Ultimate
pipeline's: Yuya's skin / teeth / tongue on Rosalina's skin material (her copy of the skin ramp), hair / cloth / metal /
black cloth / eyes on her body material; Highway Star's three on Luma's body material. Colours are ASBR's textures as
they are; the eyes' iris (`t_4fgm01_iris`, UV set 1) baked over the eye white (flat #ffffff in all four colours); the
eyelash cards alpha-tested (518 / 128) as ASBR cuts them; specular white at each material's mean `_s` level.
Costumes: c00-c03 ASBR's col0-col3, c04-c07 the same again (own texture ids 0x40CA0000 + 0x400 x NN); l00-l07 copies.
Highway Star's two colours: Luma's one model folder takes its colour from its `model.mta` texture pattern (frame =
the costume); ours has his materials' hash and col0 / col1 alternating (frames 0-6), ids 0x40CA4800+.

**Approximations and open points.**
- ASBR's toon look (hatching, outlines, the `_m` maps, the shared `haching*` textures) is not reproduced: Smash 4's
  lighting draws them. Textures at most 1024 (ASBR's 2048 x 1024 halved), one mip; the normal map's green taken as
  Smash 4's. Highway Star's flesh-red second layer (`body02`, NU_blendParam 0 at rest) left out.
- Rosalina's motions key positions: Yuya takes her proportions and poses in them (previews: no explosions, no zero
  scales). On Luma's motions Highway Star is squashed to Luma's size (Luma's joint positions) until his own motions.
- **Highway Star needs his own `motion/tico/main.pac`** keying his skinned bones (port_check A1: 13591 vertices on bones
  Luma's motions never key, drawn stretched to the origin). With a constant bind track for each added to Luma's 77
  motions the check passes, but for vanilla Luma's own zero-scale faults.
- Phase 1's `model.sbwl` (Rosalina's swing-bone wind list) should not be installed with these models (no swing bones:
  model.sb is empty).
- Whether Luma's pattern frame really follows the costume for our weapon kind is not checked in game.

## Phase 3: motions

Yuya's and Highway Star's own animations from ASBR's clips, on phase 2's skeletons (`docs/yuya-build-plan.md` phase 3).
They ship with phase 2's models: Rosalina's motions keep his body in her proportions, Luma's squash Highway Star.

**Tools.** `tools/asbr_anim_to_omo.py` converts one clip (library + CLI); `tools/yuya_motions.py` builds every pack;
`tools/asbr_anim_to_omo_test.py` tests both. The skeleton is an input, so a new vbn from phase 2 needs a rebuild, not a
code change:

    python3 -I tools/yuya_motions.py --src ASBR_DIR --base PHASE1/fighter/yuya --exe cross_f.rpx \
        --skeleton body_skeleton.json --vbn model/body/c00/model.vbn \
        --tico-skeleton tico_skeleton.json --tico-vbn model/tico/c00/model.vbn --out OUT

- `ASBR_DIR`: the unpacked ASBR files (4fgm01bod1 / mot* / prm, 4hws01bod1 / mot* / prm).
- `PHASE1`: phase 1's unzipped `data/fighter/yuya`. Its `motion/body*` folders give the slots and the motions kept.
- `cross_f.rpx`: a vanilla executable, for Rosalina's and Luma's motion-table flags.
- The sidecars and vbns: phase 2's (`tools/xfbin_skeleton.py`).

It writes `OUT/fighter/yuya/motion/{body,bodyentry,bodyresult,bodyroutemap,tico}` at install paths, plus three lists:
- `yuya_motions.txt` / `.json`: each slot's clips, entry, frames, loop and root.
- The Highway Star table, and the slots each new motion needs.
- `modanimnames.txt`.

About 1 minute. `--only REGEX` (on the slot key) converts part of it.

**Coordinates and scale.** A Smash bone's world at a frame is `[A R_src C | 0.1 A t_src]`:
- A is ASBR's Z up turned to Y up: (x, y, z) -> (x, z, -y).
- C is phase 2's frame change per bone, from the sidecar (identity for the non-standard bones). The vbn's bind agrees
  with it to 0.0002 rad and 4e-6 units.

Those worlds become locals against the vbn's parents. Scale 0.1 is phase 2's (cm -> Smash units; the fit of ASBR's rest
to the vbn gives 0.1000000). Every target bone is keyed in every motion (176 / 140), including Yuya's face (it moves
only by bones) and his hair and cloth (no swing bones). No clip has a zero scale; scales are clamped at 0.01 anyway.

The test converts Yuya's 5L and idle and Highway Star's Stand 5L, reads the OMOs back and runs forward kinematics. The
results match xfbin_to_fbx's decoded FBX of the same clips:
- On phase 2's skeletons: positions within 1e-3 units, rotations within 3e-4.
- On ASBR's own skeleton: 4e-3 (ASBR's non-uniform thigh stretch shears down the leg, as in ASBR).

Rotations near 180 degrees use OMO rotation type 10 (smallest three, 20-bit; vanilla Rosalina and Luma use it too).
Type 5 rebuilds w from 16-bit x y z, which left Highway Star's arm 2e-2 off. About 2% of tracks use it.

**Timing: 30 fps, speeds baked.** An anm frame is 1/30 s (docs/xfbin-conversion.md "Why 30 fps": ASBR's PRM startup
frames match its frame data only at 1/30). Smash plays an OMO frame per 60 fps game frame, so every half anm frame is
sampled. Each slot's PRM entry's `ME_ANM_SPEED_SET` rates are baked in, with the Mapper's / Hitbox Viewer's arithmetic
(`moveset_mapper.slot_timing`; the 5L's hit lands on game frame 6). Baked rather than left to ACMD because:
- the OMO frame is then the game frame that ACMD, the vl cancel frames and the MSC's frame tests count;
- `Set_Frame_Duration` dies with a motion change inside a status;
- ASBR's Yuya and Highway Star rates differ in four Stand moves (ATK_S_5M, ATK_S_2H, SPA_S_12, SPA_S_16). Each is baked
  from its own entry, so Highway Star stays in step with Yuya.

A joined slot (pose start + loop + end) takes its first entry's rates.

**Loops and travel: Rosalina's motion-table flags** (read from the exe).
- A slot whose motion loops (flag 0x2: Wait*, walks, run, falls, DamageFall, FuraFura, Down waits, win waits) samples
  0 .. the clip's end, the last frame its first pose. ASBR's own loop flag is 0 on every clip.
- ASBR's `trall` never moves (every Yuya and Highway Star clip: ASBR moves its characters in code). A slot whose motion
  moves the fighter (flag 0x4: walks, run, rolls, dash grab, tech rolls, Rosalina's dash attack / forward smash / up
  special) gets Rosalina's TransN travel per frame (resampled when the lengths differ), the speed the game moves her at.

**Slots** (the Moveset Mapper's rules `asbr_4fgm01.json`, sets "main" and "stand_on"). Each clip's facts (frames, PRM
entries, hits) are read from the xfbin, and reproduce the FBX sidecars' automap line for line.
- **Stand off**: 99 of Rosalina's slots get Yuya's clips:
  - the idles (Wait1-3), turn, walks, dash / run, jumps, falls, landings, crouch;
  - shield on / hold, rolls (bas_axis), spot dodge (Flash Cancel);
  - jab 1-2 (5M), up tilt (5L), down tilt (2M), forward smash (5H), down smash (2H), neutral / forward / down air (JL /
    JH / JM);
  - the four specials and the Final Smash (hha_01);
  - grabs, pummel cut, throws, damage, tumble, down / getups, techs, dizzy;
  - taunts (appeal 01-03), entries, wins.
- **Stand on**: a slot whose Yuya clip is Stand off's shares Stand off's motion (Yuya's own idle, jumps, falls, walk,
  dash, crouch, shield, rolls), and Highway Star's pairing rides on it. One whose clip differs gets a new body motion
  `<group>StandOn<name>`. There are 18:
  - jab (Stand 5L), dash attack (SPA_S_15), forward tilt (S_5M), down tilt (S_2M), forward smash (S_5H), down smash
    (S_2H);
  - neutral / forward / down air (S_8L as S_8L / 8M / 8H);
  - up air (S_8L held at anm frame 10; Highway Star's borrowed Zero Suit Samus up air not converted; since "Borrowed
    moves" both are Zero Suit Samus's up air and Yuya's StandOnAttackAirN re-timed);
  - the four specials (SPA_S_13 / 10 / 11 / 12), ground and air.
- **Still Rosalina's**: 220 slots, listed in `yuya_motions.txt`. They are the slots no rule picks:
  - item hand / item moves, brakes, run / walk falls, step (ASBR's dash step unused), back double jump;
  - jab 3 / rapid jab / AttackEnd, forward tilt (Stand off), up smash, back / up air (Stand off), the landing lags;
  - the specials' charge / start / end parts;
  - catch wait / pummel, thrown, cliff, swim, ladder, wall, slip, passive wall / ceiling;
  - bodyroutemap's 4 and bodyresult's Lose.

  Stand on's rapid jab, jab 2-3, up tilt, up smash, back air, landings and charges are "you choose" in the rules.
- **lhand / rhand**: Rosalina's hand layers key LHandN / LHaveN as well as her fingers. A converted motion's entries
  there are emptied (one constant node on a Rosalina finger bone Yuya lacks). `rosettapt2` (TicoN) and `rosettasw1`
  (her skirt bones) are kept as they are.

**Highway Star (`motion/tico/main.pac`, 104 motions, all 140 bones in each).** Clips are paired as ASBR's MOT_FOLLOW
pairs them (the Stand plays his entry of the same id). His rates come from his own entry.

How he is named and indexed (for phase 4/5's MSC):
1. A Stand-on slot's pairing goes under **Luma's name for that slot when Luma has one**, with its index in Luma's
   motion table (exe `0x10421320`: 121 entries of [crc32 of the name, seeded 0xFFFFFFFF; flags]). These are:
   - A00Wait1 [36], A01Turn [43], A02Dash [40], A02Run [41, 65], A02TurnRun [44], A03JumpSquat [48, 71];
   - A05LandingLight / Heavy [50 / 49];
   - C00Attack11 [8], C00AttackDash [13], C01AttackS3S [19], C02AttackLw3 [21], C03AttackS4S [23], C04AttackLw4 [28];
   - C05AttackAirN / F / Lw [14 / 15 / 18];
   - D01SpecialS [98-101], D02SpecialHi [106-109], D03SpecialLw [114-117].
2. Otherwise under a new `FitRosettaTicoMain<group>Hs<name>` (A01HsWalkMiddle, D00HsSpecialN, ...).
3. A Stand-off move he appears in goes under `<group>HsOff<name>` (up special's 4hws01_spa_04: D02HsOffSpecialHi /
   AirHi).
4. Luma's other names get his nearest clip, so phase 1's MSC (it plays A00FreeWait1 [61]) and any of Luma's statuses
   show him properly: walk, dash, jump, fall, landing, shield, damage, D04Final his hha_01; else his idle bas_s_nut.

`yuya_motions.json` "tico" lists each with its hash, table index (or "new") and the Yuya motions it goes with. The MSC
plays it when Yuya plays them: a table from Yuya's motion to Highway Star's index. The 27 "new" ones need entries
appended to Luma's table (exe), or the 121-entry table grown for kind 0x1AB.

**Highway Star inside Yuya's motions.** The proxies HS_TrallN / HS_NeckN / HS_SpineN (joints 1002-1004) are keyed from
the paired clip, frame for frame on Highway Star's own timeline, so Yuya's ACMD can hit and draw on him. The test
checks they sit where his trall / neck / spine are in his own motion (4e-15). HaveN bake (Stand-on item moves):
`asbr_anim_to_omo.have_override` is ready, but no Stand-on item slot is picked yet.

**Placement.** His clips keep ASBR's placement relative to Yuya's origin (in the idle about 2.2 units to Yuya's left).
In ASBR the Stand object stands at the user's position plus `STAND_OFFSET_SET` and plays these clips there. Phase 1's
pin adds (-7 x facing, +6) on top (placeholder). Phase 4 sets the offset per move from ASBR's `STAND_OFFSET_SET` (0
puts him where the clip has him: overlapping Yuya in the idle).

**Checks.** `port_check yuya` over phase 1, phase 2's models and these packs:
- **A1 passes**: phase 2's 6 A1 errors (Highway Star's unkeyed bones and Luma's zero scales) are gone.
- **M17 motion-unplayed (WARN, new)** lists the 18 Stand-on body motions (plus 3 of Rosalina's own leftovers): no
  motion-table slot names them yet.
- The 3 remaining errors are phase 1 / 2's own: F4 display-face, R1 win cameras, S12 three effect scripts.

The test is `python3 -I tools/asbr_anim_to_omo_test.py [--real ASBR_DIR --sidecars FBX_DIR --skeleton ... --vbn ...
--tico-skeleton ... --tico-vbn ...]`. Without game data it runs the unit cases:
- timing, the FK round trip, the OMO writer (type 10 included);
- the job logic (shared / StandOn / Hs / HsOff / Luma names), base travel.

**Open (phase 4/5 and later).**
- **Motion-table slots** for the 18 Stand-on body motions (extra_kinds.json "motions" + kind_expand; flags proposed in
  yuya_motions.json "motion_table_proposal": loop 0x2 / move 0x4). Also entries in Luma's table for the 27 new
  Highway Star motions. Until then the Stand-on attacks play Stand off's motion.
- The MSC pairing (Yuya's motion -> Highway Star's index) and the toggle animations: STY_S_IN = Yuya's atk_s_5h at its
  own rate entry + 4hws01_sty_s_in; STY_S_OUT = atk_s_5m + sty_s_out. These have no slot yet.
- `STAND_OFFSET_SET` per move for the pin.
- ASBR's face clips (fce_*, lip_*) are not layered: the face moves as each body clip keys it.
- Stand-on "you choose" slots; up air's borrowed Zero Suit Samus clip for Highway Star.
- Joined clips take the first entry's rates. A rebuild on phase 2's final vbn is the command above with the new files.

## In-game results

- Test 1 (the user, Dec 15): no Luma at the match start (by design: Stand off); shield + special spawned "a luma that
  followed Rosalina's position". The spawn, the toggle and the pin work in game.
- Test 2 (the user): "The luma stays glued to the same spot next to the user, no jitter" (a): the MSC pin alone
  holds him; the game's own Luma follow does not move him, so no tico vtable slot needs nulling.
- Test 7 (the user): "Real Rosalina/Luma have no effect on Yuya's base": a real Rosalina's Luma acts as always and
  Yuya's stays his.
- Test 1 in the air (the user): "Shield + Special turns off too, but only on the ground, the airdodge cancel doesn't
  seem like it's in" (phase 1 had no air toggle) and "Airdodge should be able to cancel into Stand On/Off up to frame
  5": built (the air switch above; package `yuya_air_toggle.zip`, the MSC only).
- The user on the air switch's open point: "A ledge grab should interrupt the switch": built, shipped with phase 2.
- Still to report: hiding on hits / grabs, the toggle cut by a hit, KO, two Yuyas; the air switch.

## Phase 2: UI

The user: "Also please Add Yuya's UI in the next Yuya release (with more than the UI files)", the select screen in
their connected honeycomb with their UI mod's hexagon icons (phase 1's chr_10 was Rosalina's rectangle and stuck out
of the grid). Package (scratch, not in the repo): `yuya_p2/ui/` with `INSTALL_TO_data/`, `INSTALL_TO_data(us_fr)/`,
`INSTALL_TO_data(us_sp)/`, `INSTALL_TO_data_and_data_us_en/` and `INSTALL_TO_code/` as phase 1's. It goes out with
the model pass's files in the same release.

**Where the art comes from.** ASBR's UI files in the patch (`patch220/data/ui/*.xfbin`: bu_4fgm01, csel_support,
icon_s, playercard_bg, name_l, duel name, title_call_char) are compressed and encrypted (no NUCC header, entropy 8.0
bits a byte; no tool here decrypts them), so phase 2 **rendered every portrait from his ASBR model**
(`tools/yuya_portraits.py render`: the FBX of 4fgm01bod1 / col0-3 from `tools/xfbin_to_fbx.py`, ASBR's own lit / shadow
colour maps and iris map, cel shading, ink outline; pose `4fgm01_dem_win_02_lp` frame 0, yaw -35). The user then
supplied the launch-data copies, which are plain NUCC: `btlsel/char/bu_4fgm01.xfbin` (texture bu_4fgm01, DXT5, 1080 x
1080: Yuya with Highway Star behind him, cut at the thighs; decoded with `tools/xfbin.py` load / parse_texture /
decode_ntp3), `csel_support_4fgm01.xfbin` (260 x 320, two slanted panels) and `csel_face_220.xfbin` (96 x 96 faces);
name_l / icon_s not yet. The select-screen sets now come from **ASBR's drawn art** (bu_4fgm01; the panels and faces are
not used), the rest stay rendered (below).

**ASBR's art** (`tools/yuya_portraits.py art BU_4FGM01.png ART --fbx-dir FBX`, then `build ... --art ART`; not committed):
- Landmarks, measured by hand on zoomed pixel grids: iris centres (540, 175.6) and (591, 198) (his head rolled ~24
  degrees), eye midpoint (565.5, 186.8); chin (564, 264), the lowest skin under the mouth (the jaw's ink at y 264 - 266);
  eye-chin 77.2 px; crown y ~66 (crown-chin 2.56 eye-chins, the model's 2.28).
- Cleaned: its cream glow round the figure (~8 px, Smash's portraits have none) taken off, the outline's glow-mixed
  pixels given their inside colour with the glow's share off their alpha; the cut at the thighs faded over 60 px.
- From the art: chr_13, chr_11, chr_12, chr_90 (the same framing anchors as the render: the user's chr_13 humans moved
  through Rosalina's sets) and chr_00 / chr_10. Highway Star stays wherever the crop takes him in (chr_11 / 12 / 13 /
  90: ASBR's composition); Yuya's face is the anchor. Scale the art takes: chr_13 x0.73, chr_11 x0.54, chr_12 x0.38
  (vertical), chr_00 x0.47, chr_10 x0.48; **chr_90 x1.70, upscaled** (the art's eye-chin 77 px, chr_90 wants 131):
  modest: a little softer than the other sets at full size, the art's DXT5 blocks not visible at that scale.
- The hexagons: chin where the user's heads have theirs (y 91 / 103), s near theirs (art's head is taller for its
  eye-chin, which puts his crown at the hexagon's top), eyes 7 / 8 px right of theirs to centre his head (the back of
  his head is to the left): chr_00 E (56, 55) s 36; chr_10 E (100, 66) s 37. Every corner clear (port_check U7).
- chr_70 (his whole figure: the art has no legs) and stock_90 (his head alone: Highway Star's arm is drawn behind it)
  stay rendered from the model, byte for byte phase 2's, as are the plates.
- **Costume colours**: the art is colour 1 (navy); colours 2 - 4 (c01 - c03, c05 - c07) are **recoloured from it** by
  the model's own colour change: per class (coat and trousers, the coat's diamonds, scarf with its ink, belt, hair,
  gold), a table from col0 luminance to colN colour from the col0 / colN texel pairs of the lit and shadow maps (same
  UV layout). The art's pixels are sorted into those classes by colour (ink and shading take their nearest classed
  neighbour's class) with hand-drawn regions for his face / neck / hand (kept), the hair, the scarf and two of Highway
  Star's dark blue-shaded parts; each pixel becomes its class's colour N at its own luminance. Highway Star (purple,
  lavender, silver, his gold bracelets, yellow eyes), skin, eyes and tattoo are never changed. Checked on a contact
  sheet beside the model renders: maroon / blue scarf / green belt / gold diamonds / maroon hair, orange / cream scarf /
  teal diamonds / olive hair, teal / beige diamonds / blue scarf ink / green hair as the model's, no blotches on
  Highway Star or the skin. Approximate: the art's coat is drawn near black, so the recoloured coats are darker than
  the model's (its shading kept); colour 3's hair takes the model's yellow-olive strands as orange-olive streaks on his
  shaved side; a few dark hatch lines at the scarf knot's edge read as the coat's colour.

**Portraits** (`tools/yuya_portraits.py build`, 47 files, the sets phase 1 shipped, phase 1's files as templates: format,
size and GIDX id kept, 0x28010900 - 0x2801092E; c00 - c03 ASBR's colours 1 - 4 (navy, maroon, orange, teal: col0 - 3),
c04 - c07 repeat them). Phase 2's (all rendered, `build` without `--art`, still reproduced byte for byte):
- chr_13 (panel): eyes and eye-chin of the user's chr_13 human fighters (Marth, Ike, Link, Robin: E (228, 101), 56 px).
- chr_11 / chr_12 / chr_90: that framing moved through Rosalina's sets (each a crop of her chr_90: register_best
  0.84 / 0.84 / 0.80), so his are crops of one render as hers are. chr_70: his whole figure in rows 6 - 506.
- chr_00 / chr_10: the user's own hexagon: ring = the median of their 13 icons outside the fitted inner hexagon,
  backdrop = a smooth surface fitted to what those icons show; his head sized and placed as their heads (chr_00 E (49,
  50) s 40; chr_10 E (93, 63) s 40). Every corner clear (port_check U7).
- stock_90: his head alone (cut under the chin), fitted into Rosalina's head box with her icon's dark outline (her rim's
  colour, 44 / 44 / 44) and drop shadow.
- chrn_11 / chrn_12 / chrn_40 (the name plates, image-based: the game draws no text there): "YUYA / FUNGAMI" (since the
  Dec 18 rename "YUYA", one line: `PLATE_TEXT`; the rebuild changed only these three files) in the game's plate style
  (`tools/sm4shclonetool` plates, DF Mincho SU) in Rosalina's plates' colours and layout. The msbt text (melee.msbt) is
  phase 1's (renamed Dec 18).
- Contact sheet (every set and colour beside Rosalina and the user's Marth / Ike / Link / Robin / Hero) and the select
  grid (`gigamac_build.py css-preview` with the user's chr_10 and his) are in the package's `previews/`.
- The art update (scratch `yuya_ui2/ui/`, on top of phase 2): the 35 files that changed (chr_00 x8, chr_10, chr_11 x8,
  chr_12 x8, chr_13 x8, chr_90 x2), with its contact sheet, recolour-vs-model sheet and select grid. port_check over
  phase 1 + phase 2 + it: 0 errors, U7 clear (9 icons), U3 47 ids from 47 files.

**Select screen**: `ui/lumen/chara/chara.lm` is the user's own, frames 67 - 72 already rewritten, shipped as is (SHA-1
0c2d18de). port_check R6: 67 entries -> num_067, rows 14 / 13 / 14 / 13 / 13.

**Series: JoJo's Bizarre Adventure, id 0x2D (45).** The symbol is the JoJo's Bizarre Adventure title logo the user supplied (Dec 15: "Can you turn this logo gray and use it for Yuya's series Icon?"; 960 x 479, not committed). Its pink katakana fills and the red kanji are the symbol; the black outlines, the 3D extrusion and the white / outer red rims are the gaps, as the game's own text symbols keep their letters apart. The mask: the katakana = every non-black component the black outlines enclose (not touching the outside; the first ジ's long stroke fades from pink to near white, so no saturation floor), except the subtitle's white rims (touching its red with mean saturation < 0.25); the kanji = the red pixels a flood from any see-through pixel (the outside and the holes inside 妙) can't reach with the white rims (luminance >= 0.55) as walls, specks under 150 px dropped. (User, on the first try: "The first letter J is gone in the logo and there's a weird outlined bit in the 2nd letter in the 2nd line": the saturation floor dropped ジ's white-fading stroke, and 妙's hole rim was kept.) Then `tools/logo_to_mark.py MASK.png --name jojo --templates <user's ui/replace/mark> --tex-id 0x2803A040` (wide fit 0.96 / 0.96 / 0.92; mark_00 / 30 / 60 0x2803A040 - 42, in `ui/replace/append/mark/`). (The first build drew "JOJO" in Inter Black Italic, before the user gave the logo.) `tools/add_series.py --no-marks --id 0x2D --title "JoJo's Bizarre Adventure"`:
`ui_mark_db` row `[45, 1, 34, 0]` (on css_portraits_fix_v2's file), `Mmen_MarkN_jojo` in menu.msbt (en: Add Friend
v2's file, the newest the user has; fr / sp: css_portraits_fix_v2's), the results emblem a stand-in (the Smash Bros.
emblem, `ui/result/mark/model/jojo/`, texture 0x2803A033). His `ui_character_db` row 68 value [4] 9 (mario) -> 0x2D (one byte,
0x21D8, on phase 1's file); extra_kinds `ui.series` "jojo"; series_ids ADDED. port_check U5: series 45 (jojo).

**Executable**: a new `tools/exe_chain.py` step after `yuya`, `jojo_series` (`series_cave.py --add 0x2D:jojo`, test
`series_test.py OUT IN --add 0x2D:jojo`, 0 failed). The chain from c5f30431 gives yuya 39fa2062 as before, then
**022a11917917fa832153eb0aca73c5e2fe0461d7** (Cemu RPXHash 0a5dd918), twice byte for byte. Changed: the stub's count
`li r4` at 0x0293DD4C (0xCF -> 0xD0), the only original word; the rest is in the series cave (its table and names,
read only, no writable state). Rollback: `check_gameplay_sites.py` 0 of 3597 differ, `check_loaded_words.py` 0 ERROR,
`rpx_reloc_at.py 0x0293DD4C` exit 0 (no relocation) in vanilla v288, be400445 and 022a1191.

**Results screen**:
- Loser panel: the panel is his 3D model framed by `param/ui/result_param.bin` (keyed by model name), not a 2D picture;
  phase 1's entry (Rosalina's, byte for byte) stays until his model and lose motions land, then `tools/result_param.py
  port` refits it on them.
- Win cameras: Yuya isn't in Ultimate, so there are none to port; `port_check` R1 now treats him as `NON_ULTIMATE`
  (INFO: the scene frames him with `motion/camera/result/default/1/`). Optional: the user's vanilla
  `data/motion/camera/result/rosetta/` copied as `motion/camera/result/yuya/` frames Rosalina's win poses (his phase 1
  ones); not shipped (not in any dump here), and wrong once his own win poses come.
- Victory fanfare: needs the user's current `sound/config/bgm_fighter.fbb` (only the vanilla one is here, and the
  ports since Squirtle extras 2 grew it), then `tools/fighter_extras.py fanfare FBB OUT --set 0x4A=<kind>` (port_check A4).
- Announcer: `title_call_char_4fgm01.xfbin` is the title screen's call (Yuya saying the game's title: his
  `v_sys_4fgm01.acb` cue `V_title_4fgm01_03`), not a name call, and it is an encrypted ui file. ASBR's sound files are
  plain (`data/sound/PC/JP/v_sys_4fgm01.acb / .awb`: `V_charasel_4fgm01_01 / 02` his select-screen lines,
  `V_title_4fgm01_03`; `v_btl_4fgm01`: battle lines) but their HCA is keyed (ciph 56), so decoding needs ASBR's HCA key.
  A narrator saying "Yuya Fungami" would be in ASBR's narration bank (the launch data's sound folder), not the 4fgm01
  files. Either clip then goes into `snd_se_narration_characall.nus3bank` with his ids in `ui_sound_call_voice_db.bin`
  (`fighter_extras.py narration`, written for Ultimate's bank: a wav input is still to add). Phase 1's call (Rosalina's)
  stays.

**port_check** (phase 1's zip + this package, `--rpx` 022a1191): U3 47 ids / 47 files, U4 his face placed and bound,
U5 jojo, U7 clear, R1 INFO, R4 / R6 INFO; no U* / R* ERROR. WARN: U1 (phase 2's art replaces phase 1's: intended),
U4 the other ports' chr_10 (in their own packages), U6 3.21 MB in the preloaded folders (the same as phase 1: the
files are the same sizes), A4 (above). The ERRORs left are phase 1's gameplay files (A1 Luma's zero-scale frames, F4
display.mta, E12, S12, T1), which the model / moveset passes replace.

Approximated: the portraits are renders, not ASBR's drawn art (lighting, pose and outline mine); the series symbol is
the user's JoJo title logo (above); the results emblem is the Smash Bros. one; the hexagon's backdrop is fitted, not the
user's source file; the dark band under his eyes is the face texture's own.

## Phase 2: hitboxes

His hitboxes from ASBR's move data, and his Stand-on normals played for real (they were in main.pac with no slot since
phase 3). Package (scratch, not in the repo): `yuya_p2/hitboxes/` (`INSTALL_TO_code/cross_f.rpx`, `INSTALL_TO_data/`:
body and tico animcmd, both MSCs, `fighter_param_vl_yuya.bin`, the face pacs), with `yuya_hitboxes_table.txt` (every
hit: frames, damage, angle, BKB / KBG / FKB, size, bone, the PRM entry it came from and what was adapted) and
`previews/`. It goes over phase 1, phase 2's models and UI and phase 3's motions.

**Executable: step `yuya_motions`** (`tools/yuya_motion_cave.py`, test `tools/yuya_motion_test.py`, region
`yuya_motions` 0x04C2E000 - 0x04C34000; 0x04C2D000 - 0x04C2E000 is reserved for the Stand Rush World_Stop). Kind 0x4A's
motion table grows 0x253 -> 0x265 (his 18 `StandOn*` motions at 0x253 - 0x264, extra_kinds.json "motions_new") and
Highway Star's 121 -> 148 (his 27 `Hs*` motions, "weapon_motions_new" 0x1AB). Five words change, all in the earlier
steps' own copies: the body motion info 0x04BAC3A8 / AC / B0 (table, count, part list) and tico's 0x04C2C008 / 0C;
none has a relocation (`rpx_reloc_at.py`, vanilla v288, be400445 and the new exe). The chain from c5f30431 gives
**3b7c9f9ce1f1453e322865ef195b4d5f17b5b25a** (Cemu RPXHash e94203ce), twice byte for byte. Rollback:
`check_gameplay_sites.py` 0 of 3597 differ, `check_loaded_words.py` 0 ERROR. vl group 1 and both motion.mtables grow
with the tables (the new vl entries copy their Stand-off slot's bytes).

**MSC.** `yuya.c`: `yy_standon_motion` maps the 18 base slots (Attack11 0x50, AttackDash 0x56, AttackS3 0x58, AttackLw3
0x5D, AttackS4 0x5F, AttackLw4 0x65, the four aerials, and the specials' first motions; SpecialHi in the air goes to
StandOnSpecialAirHi) to their StandOn slot while the Stand is on (VAR 0) and Highway Star is shown (VAR 1 0), in
global21's motion change (func_107) and the custom-variant lookup (func_32); every frame (`yy_publish`, func_82) it
publishes the motion it plays (VAR 3) and its frame (VAR 4). `weapons/tico.c`: Highway Star plays the paired motion
(`yy_hs_motion`, 52 pairs) on Yuya's frame and is pinned at offset 0 while Yuya attacks (`yy_attacking`), so his
hitboxes land where the paired ASBR clip puts them; hidden and idle when the Stand is off.
`tools/yuya_msc_test.py` (new M / N / P sections): 107 ok, 0 failed.

**Hitboxes** (`tools/yuya_acmd.py`, one rule for every move; `--dump` lists the PRM hits read):
- Source: each slot's ASBR PRM entry (`4fgm01prm` / `4hws01prm`, the clip phase 3 converted), its ATKHIT commands and
  the damage block after each (+0x00 level, +0x60 / +0x64 horizontal / vertical launch, +0x6C damage as a u32). The
  L / M / H / EX strength variants (same frame, same box) give one hit: the middle one by damage.
- Frames: an anm frame F is live from game frame real_frame(F) (the clip's rate list, as phase 3 baked it: OMO frame =
  game frame), written FRAME(real_frame - 1); the OFF frame itself is not live; "End" = the group's other off, else
  on + 2; a same-ATKHIT group re-arms at its next ON (multi-hits); at least 1 frame.
- Damage = 0.4 x ASBR's, rounded to 0.5. Evidence: a least-squares fit of ASBR's damage on Rosalina's for the same
  move kinds gives 0.268 against Rosalina alone and 0.463 against Rosalina + Luma (0.435 without the up tilt); Yuya
  hits with Highway Star as Rosalina does with Luma, so 0.4 sits between and puts his heavies at 12 - 13.5 (Rosalina's
  fsmash 12).
- Angle: ASBR's stagger reactions (SMALL_UC, RUSH, COLLAPSE, DUMMY) -> 361; launch reactions (TUMBLE, SMASH,
  SMASH_UP, SMASH_ROLL, RISE, CRASH_GROUND) -> atan2(v, |h|) (180 - that when h < 0).
- Knockback: KBG by level L 80 / M 95 / H 105 (Rosalina's M moves 90 - 98, H 102 - 111); BKB stagger 30, launch
  40 + 10 |v|; RUSH (the rush hits) KBG 100, FKB 25, BKB 0. FKB 0, hitlag / SDI 1, shield damage 0 (never negative:
  `port_check` S9, and all 108 hitbox commands checked), clang / rebound 1, effect 0; SFX level by tier, punch / kick
  by bone.
- Size: ASBR's half sizes x 0.1 (cm -> units: his phase 2 model, from ASBR's at 0.1, stands 18.6 units); sphere radius = their
  geometric mean; a capsule when the forward (or up) half is >= 1.6 x the others.
- Position: FK of the slot's own OMO on phase 2's vbn at the first live frame: the PRM bone's world position +
  (0, up, forward) x 0.1 (model space, +Z forward), written bone-local (rotation only) on the nearest ancestor with a
  joint id (ACMD bone = jtb entry + 1 for table 0, table 1's 1000 + k as is; the weapon was written 2000 + entry + 1
  here, which the game reads one bone down his jtb: fixed in 1219f, "Hitbox plane", the weapon's is 2000 + entry).
- Grabs: ASBR's two boxes (trall, forward 35 / 80, halves 20 / 60 / 60) -> one Extended_Grab_Collision on bone 0,
  radius 3, Y 3, Z 4.5 -> 7: the part of the boxes above the floor (the boxes are centred on the root, so ASBR's grab
  reaches from the floor to about his waist).
- Throws (forward, back): Rosalina's Throw_Specifier template; damage 0.4 x the final hit (35 -> 14), angle 45, KBG
  105, BKB 60; Throw_Applier at real_frame(final): ThrowF game frame 51, ThrowB 61 (back keeps her FacingRestriction 4,
  angle 45). The three DUMMY_NOREACTION pre-hits (25 each) are left out.
- Flags: jab ON 0x2100000D at the hit's end (Attack12 also 0x21000011 for 6 frames); smash charge 0x2100001B at
  first - 4; aerials 0x2100000D around the hit. Stand-on body scripts hold only the flags, timed on Highway Star's hits;
  his tico scripts (Luma's names where Luma has the slot, the `Hs*` ones otherwise) hold the hitboxes; motion 0x74's
  Luma hitboxes are emptied (Highway Star plays it).
- Cancel: ASBR's cancel masks only open on-hit chains (no IASA), so every converted move's vl group 1 byte 2 = its
  motion length.
- Effect / sound / expression scripts of converted slots: Rosalina's, retimed by the first hit's shift; her own
  effects (bank 0x34A), voice, own sounds and dodge `Visibility` are taken off every slot that plays Yuya's animation
  (42 effect, 69 sound, 3 expression scripts), her wand glow off every script; the smash-hold flashes moved to his
  joints 12 / 23 (E13); three vanilla effect scripts that JUMP to themselves (specialairnshoot*) emptied (S12).

**Coverage.**
- Real (ASBR data): jab 1; up / down tilt, forward / down smash, neutral / forward / down air (Stand off); Highway
  Star's jab, forward / down tilt, forward / down smash, dash attack, neutral / forward / down air (Stand on); grab,
  dash grab, pivot grab; forward and back throw.
- Stand-ins (flagged in the table): jab 2 (5M's hit again: the plan leaves jab 2 / 3 to the user); Stand-on up air
  (the plan wants Zero Suit Samus's up air on Highway Star; no vanilla ZSS game.bin here and he has no motion for it:
  his Stand JL hit 6 above Yuya's head).
- Rosalina's own, kept (her animation still plays; the plan leaves them open, `port.json` "base_scripts_kept"): jab 3,
  rapid jab (+ end, sub), Stand-off forward tilt, up smash, back air, Stand-off up air, Stand-off dash attack, the
  angled forward smashes, pummel, up / down throw, ledge / getup / trip attacks, bat swing, motions 0x21D - 0x21F and
  three special variants.
- Specials: plain hits only, flagged (Highway Star's up special Stand off 6 / 6 / 8, side special's rush 1.5 x 10 +
  15, up special 26, down special 16). For the specials phase: HsOffSpecialHi needs Highway Star shown with the Stand
  off; neutral special's THROW_COMMAND (a command grab) is left out; Stand-off SpecialAirHi has no slot (Rosalina has
  none; it uses the ground scripts, `port_check` M17 lists it with Rosalina's two unused leftovers AttackLw42 /
  SpecialAirHiEnd, as vanilla Rosalina's pack has them); Set_Frame_Duration dropped from (Air)SpecialLw (the rates are
  baked).

**Faces** (`tools/yuya_faces.py`): the result-screen face entries (J02Win*, J02Lose, display.mta) of
`material_anime_face(_lang).pac` rewritten to default.mta's visibility state (mouth FaceM shown), each entry's frames
and materials kept: his face moves only by bones (F3 / F4).

**Checks.** `port_check yuya` over phase 1, phase 2 models, UI, phase 3 motions and this package, `--vanilla` Rosalina,
`--rpx` 3b7c9f9c: 0 ERROR, 64 WARN, 18 notes (pc before: B1, E12, E13, F3, F4, S12, T1). T1 was Rosalina's own two
effect models (EffRosettaTicoDead2 / EffRosettaTicoFlyrollAura) sharing 0x15122004 for different pictures, in vanilla
too: `fighter_texture_ids.check` now reports such a clash as INFO `T1 texture-clash-base` (a port's own picture under
the id is still the ERROR; guide row). Sm4shCommand (SALT, Mono): 984 / 984 scripts of the body and tico game /
effect / sound / expression files decompile and compile back to the same bytes; no hitbox with shield damage < 0.
Previews (`previews/`: the package's game.bin read back, the model posed with the slot's OMO at the hit's first live
frame): jab, Stand-on forward tilt with Highway Star's box, forward smash, forward air, grab.

**Still approximated.** Common effect / sound timings are Rosalina's (retimed); no Yuya swing sounds or voice (ASBR's swings since: "ASBR sound
effects"); the
smash charge animations are Rosalina's; the result faces are neutral; the 0.4 damage rule and the level knockback are
mine (ASBR has no Smash knockback); his ASBR stagger hits (most of them, smashes included) are 361 stagger hits here,
so his Stand-off smashes don't kill early.

## Phase 2 fixes: size, shield, idle

The user, after phase 2 (screenshots beside Donkey Kong and Marth): "Yuya is too small. His shield is placed on his
feet. Please scale Yuya and Highway Star up to match other human characters like Marth. Also his 2nd idle animation
happens far too often."

**Size: fighter_param 44 = 1.15.**
- Measured. In the user's screenshot 172 (both standing in their idles on the same plane) Yuya is 275 px from hair to
  soles and Marth 283 px, so Marth is about 1.03 times Yuya. Yuya's skinned Wait1 is 18.06 units tall (his bind 18.64,
  HeadN 16.75), which puts Marth at about 18.6 in game (his model x his 44 of 0.96). Rosalina's Wait1 is 21.8 (21.7
  bind) at 1.0. Highway Star's bind is 18.7; he stands 15.6 in his hunched idle.
- Target 1.15: Yuya stands 20.8, about 12 % taller than Marth and just under Rosalina (21.9). That is Ike-like, fits
  a JoJo lead, and keeps him inside the collision, ledge boxes and camera of his base. No vanilla Marth model was at
  hand, so Marth's height is the screenshot's ratio, not a mesh measurement. Changing the size later means one word
  (44) plus the shield word and `yuya_acmd.py --scale`.
- The command (his row only, every other byte kept):

      python3 -I tools/fighter_param.py set FP_IN fighter_param.bin 74 44=1.15 45=9.652 49=1.035 185=11.04

  - 44 scale 1 -> 1.15.
  - 45 shield 11.1 -> 9.652, so the shield he draws stays Rosalina's 11.1. The shield is joint 26 on the scaled
    model, so it is x 44 in game.
  - 49 effect_scale 0.9 -> 1.035 and 185 freeze_size 9.6 -> 11.04, both x 1.15. Neither follows 44, so his effects
    and his ice block keep their size against his body.
  - 48 tumble hitbox stays 3.885. It is an attack radius, and those don't follow 44 (below).
- What 44 scales (docs/ultimate-port-guide.md "Sizes"; the exe):
  - The model: the ModelModule's scale at creation (0x02E53E98 -> creation info +0x12C -> ModelModule vt +0x14,
    0x02BF5070).
  - With the model: the shield (joint 26), the vl hurtboxes, ECB and ledge boxes (model units), and the hitbox
    offsets.
  - Not the hitbox radii. AttackModule multiplies every radius by its own scale +0xB4 (0x02C0E8D4, unless NoScale),
    and that comes only from the PostureModule's scale getter (vt +0xDC: +0x5C x the item scales +0x68 / +0x6C, set
    at 0x02BF5938). The PostureModule starts at 1 and fighter_param 44 never reaches it.
  - So `tools/yuya_acmd.py --scale 1.15` multiplies every body hitbox, grab and search radius by 1.15. That is 50 in
    phase 2's game.bin, Rosalina's kept moves included, since they play on his 1.15 body. The offsets are left
    alone: they go through the joint's world matrix (0x02C0EAFC), which carries the model's scale.
  - Also not: jump heights, speeds, the camera boxes, item boxes.
- Highway Star: an article is drawn at its own scale (1), not at its owner's 44.
  - `yuya.c` `yy_publish` (func_82, every frame) puts Yuya's size in his VAR_29 (0x0F00031D, Highway Star's
    SLOTn_SHARED_5). The size is `WorkModuleF(0, 0x300002C)` (his 44) x `PostureModuleF(7)` (mushrooms, the stage's
    scaling).
  - `weapons/tico.c` `yy_scale()` reads it (1 until Yuya has published). `yy_apply_scale()` sets it as Highway Star's
    posture scale with `PostureModule(0x2713, k)`, only when it differs, every frame from `yy_pin`. The pin's offsets
    are not changed here.
  - A weapon's posture scale sizes its model, and with it its hitbox radii (AttackModule +0xB4, as Mii Gunner's
    pillar) and offsets. So his tico game.bin is unchanged.
  - The specials pass's STAND_MODE offset (about 4 forward, 1 up) should be x `yy_scale()` so it grows with him.
- Where the change lives: fighter_param.bin (his row), body game.bin (`--scale`), yuya.mscsb and tico.mscsb.

**Shield on his feet: ThrowN.**
- Cause. Every fighter's MSC func_456 draws the shield bubble on joint 26 (ThrowN): `ModelModule(0, 0x1a, s, s, s)`,
  with s = shield size x health. Vanilla guard motions key ThrowN at the body's middle: Rosalina's GuardOn / Guard
  hold it 10.2 up, and her Guard's 361 frames (the frame is the stick's angle, func_455) tilt it z +3.8 -> -3.8.
- ASBR has no ThrowN. The converter left it at its bind under RotN, so in his converted GuardOn / Guard it sat at
  y -1.3 (-2.6 in GuardOn's crouch): the bubble around his feet.
- The same bone holds a caught fighter. His converted Catch / CatchDash / CatchTurn / CatchCut / ThrowF / ThrowB had
  it at his feet too.
- Fix (`tools/yuya_motions.py` `throw_joint_from_base`). In every converted body motion, ThrowN is the base motion's
  own ThrowN, relative to TransN:
  - read with Rosalina's vbn (`--base-vbn`, default phase 1's model/body/c00/model.vbn);
  - sized by k = his HipN height / hers over the motion (0.86 GuardOn, 0.90 Guard, 0.92 - 1.01 the grabs / throws,
    clamped 0.75 - 1.25);
  - frame for frame when the lengths match, else stretched over the motion.
- His Guard (and Highway Star's HsGuard pair) is now held on its first pose for Rosalina's 361 frames
  (`HOLD_BASE`), so the stick-angle frame lands on a real frame and ThrowN tilts as hers does.
- Result. ThrowN is at 8.8 in GuardOn and 9.2 in Guard (z +3.4 -> -3.4), 10.6 in game at 1.15. The shield's top
  (21.7) clears his head in Guard (18.8). Apart from Wait1 / FreeWait1 / Guard (lengthened, below), every motion
  differs from phase 2's only in ThrowN's track.
- Approximated: the grabbed fighter follows Rosalina's held path (her ThrowF lifts them 28 up at mid-throw), stretched
  to his throw's length. His guard pose sinks his feet about 1.5 into the floor (ASBR's own pose), unchanged.
- `port_check` M18 shield-joint (new): an ERROR when ThrowN is below 0.35 x HeadN's height in GuardOn / Guard. It
  fires on phase 2's package and not on this build. A NOTE when Guard is under 361 frames. Guide bug-catalogue row.

**Second idle too often.**
- Cause. yuya.c func_681 / 682 call `FighterUtil(0xd, 0)` when Wait1 ends. The exe (0x030AF760 case 13 ->
  0x030B029C) rolls 1 - 100 against vl group 2's odds, only out of Wait1 (Wait2 / 3 always go back to Wait1).
- Rosalina's slots, and so his: Wait1 35, Wait2 35, Wait3 30.
- His Wait1 was one ASBR idle (51 anm frames, 101 game frames), so a 125-frame JoJo pose came every 155 frames
  (2.6 s) on average, 45 % of his standing time.
- For comparison (mean time before a variant = Wait1 frames / (1 - Wait1 odds) / 60):

  | Fighter | Wait1 | Odds (Wait1 / 2 / 3) | Mean time to a variant |
  |---|---|---|---|
  | Rosalina | 184 frames | 35 / 35 / 30 | 4.7 s, her variants short |
  | Mario | 51 frames | 70 / 15 / 15 | 2.8 s |
  | Bowser | 201 frames | 20 / 35 / 45 | 4.2 s |

  The long JoJo poses are what made his feel constant.
- Fix (`tools/yuya_motions.py` `LOOP_CYCLES`). Wait1 is three ASBR idle cycles in one motion (301 frames). The
  repeated end frame is dropped between cycles, so it stays seamless (the biggest frame-to-frame step at the joins is
  0.013, against a median of 0.008).
- Result: a variant every 463 frames (7.7 s), 21 % of his standing time. The odds (vl) are unchanged.
- Kept consistent: Stand on plays the same body Wait1 (no StandOnWait1). Highway Star's paired A00Wait1 (played at
  Yuya's frame) and his own FreeWait1 are three cycles too (301 frames).
- No script changes. Wait1 has only an expression Slope_Full; the cancel frames in the vl cover converted hit moves
  only. `yuya_acmd.py` over the new motions writes every file as before but body game.bin's radii.

**Rebuilding** (S = the build folder; the same command over phase 2's inputs reproduces phase 2's motion packs byte for
byte before these changes):

    python3 -I tools/yuya_motions.py --src ASBR/p220dec --base PHASE1/data/fighter/yuya --exe PHASE2/code/cross_f.rpx \
        --skeleton body_skeleton.json --vbn P2/model/body/c00/model.vbn --tico-skeleton tico_skeleton.json \
        --tico-vbn P2/model/tico/c00/model.vbn --out OUT_MOTIONS
    python3 -I tools/yuya_acmd.py --asbr ASBR/p220dec --motions OUT_MOTIONS/yuya_motions.json --phase1 PHASE1/.../yuya \
        --motion OUT_MOTIONS/fighter/yuya/motion --model P2/model --skeleton body_skeleton.json \
        --tico-skeleton tico_skeleton.json --rpx PHASE2/code/cross_f.rpx --out OUT/fighter/yuya \
        --vl PHASE1/param/fighter/fighter_param_vl_yuya.bin --vl-out OUT/param/fighter/fighter_param_vl_yuya.bin --scale 1.15
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb

**Checks.**
- `tools/yuya_motions_test.py`: 10 checks (the cycles, ThrowN's height, tilt, stretch, turn, rebuilt locals, the
  clamp).
- `tools/yuya_msc_test.py`: 112 checks, 0 failed. New S group: VAR_29 published; Highway Star takes 1.15, is not set
  again while it holds, follows a change while hidden, and stays at 1 before Yuya has published.
- `msc_stack_check`: 0 of 2331 (Yuya) and 0 of 308 (Luma). Decompile -> recompile round trip: 0 functions differ
  (both).
- `msc_fingerprint` against phase 2's:
  - Yuya: only func_2330 (`yy_publish`) differs.
  - Luma: func_43 and the functions after the two added ones (renumbered).
- The old sources still compile byte for byte to phase 2's mscsb.
- `port_check yuya` over phase 1 + phase 2 + this build, `--vanilla` Rosalina, `--rpx` phase 2's: 0 errors, 63
  warnings, 18 notes, the same lines as phase 1 + phase 2 alone. Over phase 1 + phase 2 alone, the new M18 is the
  ERROR.
- `port_check` S7 now compares a move with the base's with the radii left out, so his scaled Rosalina moves are still
  listed as hers. C2's facing heuristic no longer reads "return" as "turn".

**To test in game:**
- Yuya and Highway Star beside Marth / Ike.
- The shield's place, with the stick tilted.
- Hitbox display on a few moves: the radii should cover the same limbs as before, relative to his body. That 44
  doesn't reach the radii is read from the exe, not seen in game.
- Highway Star's size (the weapon posture scale from MSC).
- The idle rate.
- Grabbed opponents held in front of him rather than at his feet.

## Phase 4: Stand-on specials

### Highway Star's place and the Stand-on smashes (fix of the phase 2 in-game reports)

**Placement (ASBR's, `weapons/tico.c` yy_live / yy_offset_*).** Every frame Highway Star snaps to Yuya's position plus
the live STAND_MODE offset, as ASBR's placement (docs/asbr-stand-code.md "Placement", "STAND_OFFSET_SET"):
- the preset is Highway Star's constructor's (40, 50, 10) (ASBR 0xDD828), in every motion, the idle and Stand off
  included (phase 1's (-7, +6) placeholder and phase 2's "offset 0 during attacks" are gone: they put him on Yuya);
- the first value goes along Yuya's facing, the third up, in ASBR units x 0.1 (the model's scale) x Yuya's size
  (`yy_scale()`: his VAR_29 = fighter_param 44 x his posture scale, from "Phase 2 fixes" above), so the offsets grow
  with him;
- the second value (50, sideways = ASBR's depth) is **dropped**: Smash 4's hit tests are 3D (sphere / capsule
  distances with z) and every fighter stands at z 0, so a depth offset would make Highway Star's hits miss; MSC has
  no separate drawn offset, so the drawn place is the hit place (**phase 4 fix:** no longer dropped but turned into
  forward distance, and each move's ME_FWDVELOCITY travel added: "Phase 4 fix" below);
- the fourth value (1.1) is not used (its meaning is open in ASBR);
- each move's ME_STAND_OFFSET_SET / RESET (PRM opcodes 0x9C / 0x9D, read with `tools/asbr_prm.py`) at its anm
  frames, converted to the slot's game frames through its baked rates (yuya_motions.json; game frame = the sum of
  2 / rate over the anm frames before it), blended linearly over the blend frames (ASBR's curve is open):

| Yuya motion | PRM (file, entry, anm frame) | Offset (ASBR units) | Game frames |
|---|---|---|---|
| 0x254 StandOnAttackDash | 4hws01prm SPA_S_15 anm 2 SET, blend 4 | (50, 30, -10) | 4.44 - 13.33 |
| 0x258 StandOnAttackLw4 | 4fgm01prm ATK_S_2H anm 7 SET, blend 0; anm 13 RESET, blend 3 | (80, 50, 10) | 9.33; back 19.33 - 23.33 |
| 0x259 StandOnAttackAirF | 4hws01prm ATK_S_8M anm 0 SET, blend 5 | (50, 50, -40) | 0 - 10 |
| 0x261 / 0x262 StandOnSpecial(Air)Hi | 4hws01prm SPA_S_11 anm 6 SET, blend 4; anm 35 RESET, blend 9 | (50, 0, 20) | 10.08 - 16.81; back 52.73 - 63.51 |
| every other motion | (the entries' End RESETs, blend -1) | the preset (40, 50, 10) | |

**The Stand-on smashes (`yuya.c`).** Phase 2 mapped only the smash's start motion. The charge hold plays its own
motion (AttackS4Hold 0x62, AttackLw4Hold 0x67) and the release changes motion directly (MotionModule 0x26, not
through the Stand-on map), so Yuya fell back to his Stand-off smash and Highway Star (no pair for the hold) went
back to his idle. Now, Stand on:
- the hold motions and the angled forward smashes (0x5E / 0x61) map to the StandOn attack (0x257 / 0x258);
- the hold status puts Yuya's StandOn pose back on the start's frame (its hold frame) at rate 0 (yy_smash_hold);
- the release goes through the Stand-on map, so the StandOn pose goes on from the hold frame;
- Highway Star holds his paired attack on Yuya's frame while Yuya's frame stands still (rate 0: the hold frame of
  the body script, which is ACMD's charge flag frame, just before Highway Star's first hit), then plays it in sync;
- the charge: Yuya's smash power multiplier (the value his attack status gives `AttackModule(0x2728)`) is published
  in VAR_27's fraction (motion + power - 1) and Highway Star sets it on his own AttackModule (0x2728) every frame he
  follows. Vanilla Luma's smashes take Rosalina's charge without any MSC call (her tico.c sets no power), so the
  game does it natively for her Luma's own statuses; Highway Star's statuses are all MSC, so the MSC sets it.
  Not checked in game: whether the native path also applies Yuya's charge to Highway Star (it would then be applied
  twice: 1.4 x 1.4 at full charge).
- Stand off: unchanged (the map returns the motion itself).
- Checked the other multi-status Stand-on moves: the dash attack is one motion (no gap). Aerials' landing lag plays
  the Stand-off landing motion (no StandOn landing slot; Highway Star idles through it); the jab has only jab 1 in
  Stand on.

### Stand-on stats (`tools/yuya_stats_cave.py`, `tools/yuya_stats.py`, exe chain step `yuya_stats`)

Yuya's Stand-on movement stats are in his vl file's special_n group (`fighter_param_vl_yuya.bin` m12, group 13); the
executable answers them in place of his fighter_param stats while his Stand is on. No recompiling: edit the vl file,
copy it to `data/param/fighter/`.

```
python3 tools/yuya_stats.py list                                  the stat names, vl slots and fighter_param indices
python3 tools/yuya_stats.py get VL [NAME ...]                     the Stand-on values (every name without NAME)
python3 tools/yuya_stats.py set VL OUT NAME=VALUE ...             set them (all four custom-slot entries alike)
python3 tools/yuya_stats.py same VL OUT FIGHTER_PARAM [NAME ...]  Stand on = his Stand-off value (fighter_param kind 0x4A)
python3 tools/yuya_stats.py table VL FIGHTER_PARAM                the table below
```

NAME is the fighter_param name (`tools/fighter_param.py`'s: `walk_speed_max`, `run_speed_max`, `jump_height`,
`air_accel_y` (gravity), `dive_speed_y` (fast fall), `weight`, ...) or the vl ID (`0x05000008`). VALUE -1 (any
negative) means "the same as Stand off" (the executable then answers the fighter_param value). For example
`python3 tools/yuya_stats.py set fighter_param_vl_yuya.bin out.bin run_speed_max=2.0 weight=-1`. A Sm4sh param editor
shows the same values as group 13 (special_n) entries 0 - 3, fields 0 - 18 (field 4, `0x05000004`, and field 15, a
u32, are not stats. Field 4 was the Stand-off neutral special's max charge while that was Rosalina's status; since the
Stand-off specials pass it is `yy_fn_charge_max()` in `yuya.c` (group 16 field 17) and field 4 is read only by
Rosalina's own neutral special code, which his guards skip; field 15 is the drain's tick interval, `yy_dr_every()`:
"Editing Yuya / Highway Star's params" below).

How it works: the fighters' WorkModule get_float head (0x02F1DBE4, on the chain `b 0x037EDC78`) is extended by the
`yuya_stats` cave (0x04C34000 - 0x04C35000, no writable data): a fighter_param read (category 3) at one of the 17
indices below, by the WorkModule of a live Yuya (fighter kind 0x4A) whose VAR_24 (Stand on) is set, answers his vl
value instead when it is 0 or more. Stand off (or a negative vl value) answers the fighter_param value, so switching
back is immediate and nothing is saved or restored. Other fighters (Rosalina included), Highway Star and Kirby are
untouched (the cave checks the WorkModule against Yuya's fighter entry). The game reads these stats as it uses them,
so a change shows from the frame the Stand comes on (a jump already started keeps the speed it started with).
Tests: `tools/yuya_stats_test.py NEW.rpx PREV.rpx` (runs the cave's code on a faked fighter table).

| Stat | vl group 13 (m12) field / ID | Stand off | Stand on | ASBR source |
|---|---|---|---|---|
| walk speed (`walk_speed_max`, fighter_param 0x03) | 0 / 0x05000000 | 1.0835 | 1.0835 | not available: Stand on = Stand off |
| initial dash speed (`dash_speed`, fighter_param 0x08) | 1 / 0x05000001 | 1.5 | 1.5 | not available: Stand on = Stand off |
| run acceleration (multiplier) (`run_accel_mul`, fighter_param 0x09) | 2 / 0x05000002 | 0.1181 | 0.1181 | not available: Stand on = Stand off |
| run acceleration (added) (`run_accel_add`, fighter_param 0x0A) | 3 / 0x05000003 | 0.04 | 0.04 | not available: Stand on = Stand off |
| run speed (`run_speed_max`, fighter_param 0x0B) | 5 / 0x05000005 | 1.632 | 1.632 | not available: Stand on = Stand off |
| jump horizontal speed (`jump_speed_x`, fighter_param 0x0D) | 6 / 0x05000006 | 0.72 | 0.72 | not available: Stand on = Stand off |
| jump horizontal speed max (`jump_speed_x_max`, fighter_param 0x0F) | 7 / 0x05000007 | 1.1 | 1.1 | not available: Stand on = Stand off |
| jump height (`jump_height`, fighter_param 0x11) | 8 / 0x05000008 | 40 | 40 | not available: Stand on = Stand off |
| short hop height (`mini_jump_height`, fighter_param 0x12) | 9 / 0x05000009 | 19.3706 | 19.3706 | not available: Stand on = Stand off |
| double jump height (`jump_aerial_height`, fighter_param 0x13) | 10 / 0x0500000A | 40 | 40 | not available: Stand on = Stand off |
| air acceleration (multiplier) (`air_accel_x_mul`, fighter_param 0x14) | 11 / 0x0500000B | 0.1 | 0.1 | not available: Stand on = Stand off |
| air acceleration (added) (`air_accel_x_add`, fighter_param 0x15) | 12 / 0x0500000C | 0.01 | 0.01 | not available: Stand on = Stand off |
| air speed (`air_speed_x_stable`, fighter_param 0x16) | 13 / 0x0500000D | 1 | 1 | not available: Stand on = Stand off |
| gravity (`air_accel_y`, fighter_param 0x18) | 14 / 0x0500000E | 0.062 | 0.062 | not available: Stand on = Stand off |
| fall speed (`air_speed_y_stable`, fighter_param 0x19) | 16 / 0x05000010 | 1.2 | 1.2 | not available: Stand on = Stand off |
| fast fall speed (`dive_speed_y`, fighter_param 0x1B) | 17 / 0x05000011 | 1.92 | 1.92 | not available: Stand on = Stand off |
| weight (`weight`, fighter_param 0x21) | 18 / 0x05000012 | 77 | 77 | not available: Stand on = Stand off |

The ASBR source column: ASBR keeps a character's movement stats in duelPlayerParam (no record for Yuya) and
constParam (now decrypted: Yuya's `4fgm01_constParam` holds only the down special's drain values, no movement stats),
so there are no ASBR numbers to take; the Stand-on values start equal to
his Stand-off values (`yuya_stats.py same`) and are the user's to tune. The values are absolute (stage units per
frame, weight), not sized against his model, so the size change (44 = 1.15, "Phase 2 fixes" above) does not need them changed.
This phase makes no fighter_param changes of its own (kind 0x4A's row is the phase 2 fixes' one).

### The Stand-on specials (`yuya.c` "Phase 4", `weapons/tico.c` "Phase 4", `tools/yuya_specials_acmd.py`)

Stand on, each special's status is Rosalina's own number (0x152 neutral, 0x153 side, 0x154 up, 0x155 down); one
guard line at the top of her pre / main runs Yuya's code instead (`yy_n_pre` / `yy_n_main`, `yy_s_main`,
`yy_hi_main`, `yy_lw_main`), so her functions stay hers for the Stand-off specials (another pass). Stand off, or while
a Stand mode runs, the guards return and her code runs. Frames are game frames: anm frame F of a slot is the sum of
2 / rate over the anm frames before it, with the slot's baked rates (`yuya_motions.json`).

**Yuya and Highway Star share a mode** (Yuya's VAR_31 = Highway Star's SLOTn_SHARED_7) with its data in VAR_30
(SHARED_6) and, from mode 3 on, VAR_28 (SHARED_4, otherwise Yuya's motion frame). VAR_29 (SHARED_5) is always Yuya's
size (the scale fix), never mode data.

| VAR_31 | Meaning | Written by |
|---|---|---|
| 0 | Highway Star follows Yuya | Yuya (`yy_mode_reset`) |
| 1 | Stand Rush split; VAR_30 -1 the scripts' cue, 1 World_Stop ran, 2 the flash ran | Yuya; his scripts |
| 2 | Highway Star's attack has ended: Yuya goes to Stand off | Highway Star (`yy_split`) |
| 3 | up special launch; VAR_28 / VAR_30 the travel vector | Yuya (`yy_hi_launch`) |
| 4 | Highway Star on his way | Highway Star (`yy_launch`) |
| 5 / 7 | a ledge at (VAR_28, VAR_30), the stage on its right / left | Highway Star |
| 6 | his travel ended, no ledge | Highway Star |
| 9 / 10 | Highway Star was hit while away, VAR_30 the damage he took / Yuya has taken it | Highway Star / Yuya |

**Side special, SPA_S_10 "Highway Star!" (StandOnSpecialS 0x260 / Air 0x25F).**
- The hits are Highway Star's paired motion's (D01SpecialS / HsSpecialAirS, from 4hws01prm SPA_S_10 by phase 2:
  1.5% rapid hits game 17 - 38, the 15% finisher on 39).
- The Stand Rush window is anm 11 - 26: game 18.0 - 44.29, the last anm frame included (`yy_rush_last_in()`; 42.86
  without it). Shield held in it splits them (`yy_rush_check`): the cue, World_Stop(30, 4) from the game script, the
  flash from the effect script (docs/stand-rush-pause.md part C), then Yuya goes to Wait / Fall.
- Highway Star stays where he is and finishes his attack alone (his motion at rate 1, its own hitboxes, power 1, a
  hurtbox: `yy_split`). Its end puts Yuya in Stand off (ASBR).
- Meanwhile Yuya can move only: walk, dash, run, jump, dodge, shield (the transition groups for specials, item
  throws, grabs, ground attacks, air specials / throws / grabs and aerials are off each frame: `yy_rush_free()` 0).
  His moves are his Stand-off ones.
- A hit on Yuya during it (any status Highway Star hides in): Stand off at once, Highway Star gone. A hit on Highway
  Star: his damage is added to Yuya's (`DamageModule(9)`), then the same.

**Down special, SPA_S_12 "Sniff sniff sniff!" (StandOnSpecialLw 0x264 / Air 0x263).** Highway Star's hit is his paired
motion's (D03SpecialLw: game 28 - 31, the COLLAPSE hit, anm 11 - 13). Rosalina's gravity field is not made. The Stand
Rush window is anm 11 - 22: game 26.5 - 53.19 (50.89 without its last frame), as the side special's.

**Neutral special, SPA_S_13 -> S_14 "Shut up already, you idiot!" (StandOnSpecialN 0x25E / Air 0x25D), a command
grab.**
- Highway Star goes forward 90 ASBR units (spa_08_str's ME_FWDVELOCITY M (15, 5) over anm 10 - 16; the 5 is
  sideways, dropped) over game 17.39 - 27.83, and back over 53.83 - 60.08 (GOBACK at anm 35, 5 anm frames).
- His grab box (spa_08_str THROW_COMMAND / ATKHIT at anm 16 = game 27.83): Yuya's game script, FRAME(28) - FRAME(30),
  `Grab_Collision2` on bone 0 at (0, 10.19, 18.62), radius 5.34 (the half sizes 40 / 50 / 50 cm: geometric mean
  4.64, x 1.15 as every body radius), capture 0x3F. Its place is Highway Star's there: 13 forward, 1 up + his WaistN
  at that frame (-0.88 forward, 10.69 up) + the ATKHIT offset (65 forward, -15 up).
- A catch on game 28 - 31 (`CatchModule(0x2712)`, or a fighter in the capture status 0x3F within 40 x his size)
  asks CatchPull (**phase 4 fix:** this never caught; the move now changes to Catch on frame 27: "Phase 4 fix"). The game moves only Catch / CatchDash / CatchTurn there by itself. CatchWait then asks the throw
  at once, and its exit picks ThrowF's status (0x78: the victim's ThrownF), which plays spa_08_hit
  (StandOnSpecialNHit, since bug 1216 G1: "Bug 1216: the follow-ups"). No catch: the move ends.
- In the air there is no grab box (Smash's catch is a ground one; the air script is its own copy without it).

**Up special, SPA_S_11 "It still remembers your scent!" (StandOnSpecialHi 0x262 / Air 0x261), a recovery.**
- Ground or air. Yuya's pose holds on frame 25 while special is held (up to 60 frames of charge). Letting go (or a
  full charge) sends Highway Star the stick's way (any direction; neutral: up). Yuya turns to face it.
- Distance: 33 uncharged (spa_06's ME_FWDVELOCITY M, 30 cm an anm frame over anm 13 - 24) up to 139.297 at full
  charge, linear.
  - **Smashville's width:** the main floor of `XVillage00.lvd` (the melee stage's collision, COL_00_Floor01) runs
    between its two ledges (CLIFF_00_Floor01L at x -69.051, CLIFF_00_Floor01R at x 70.246), measured with
    `sm4shclonetool`'s LVD reader.
  - The Omega form (`Z_XVillage_00.lvd`) is wider, -86.9 to 86.9.
- Highway Star flies at 4 units a frame (**phase 4 fix:** 1 - 2 x Yuya's size, ASBR's; the ledge test below is now a
  box: "Phase 4 fix") with his up-special pair (D02SpecialHi / HsSpecialAirHi from its hit frame
  27, its 17 frames stretched over the flight: its 26% hit, game 27 - 44), with a hurtbox (`yy_travel`). He finds
  the stage with the stage line test (`LINE_*`, `tools/line_test_cave.py`):
  - aimed at the ground: he lands and slides along it with the distance left;
  - a wall: a solid floor over it within 25 x Yuya's size is a ledge;
  - a solid floor's edge crossed flying over it, or slid off: a ledge;
  - the distance used up, a ceiling, a wall with no ledge in reach, a wall met sliding: the end.
- A ledge (air start only: `yy_hi_ledge_ground()` 0) pulls Yuya, facing the stage, to 3 out and 12 under it (x his
  size) at 6 units a frame. His own cliff check runs every frame, so he catches the ledge as from Fall. No ledge
  caught 6 frames after the pull: Fall.
- After it: Wait / Fall, never the special fall. Slow fall (gravity 0.015, fall speed 0.45) once per airtime, given
  back on landing or a ledge.
- A hit on Highway Star in flight: his damage is Yuya's, the move ends.

**Stand Rush pause.** World_Stop(30, 4): docs/stand-rush-pause.md part C. The flash is the common smash flash
0x1000010 on his spine (joint 12): a placeholder for ASBR's 0x36 (`ecmn_stand_rush00`).

**Open decisions (ASBR's where known; each one constant in `yuya.c` / `tico.c`).**

| Decision | Default | Where |
|---|---|---|
| Yuya during a Stand Rush | no specials (bug 1216 G8; 2 = move only, the old default; 1 = anything) | `yy_rush_free()` |
| the window's last anm frame | included | `yy_rush_last_in()` |
| frames Yuya waits for the pause's answer | 3 | `yy_rush_wait()` |
| the pause | 30 frames, Keep 4 (everyone, Yuya and Highway Star too, frozen) | `tools/yuya_specials_acmd.py` PAUSE / KEEP |
| start flash | common smash flash 0x1000010, joint 12 (stand-in for ASBR's 0x36) | `tools/yuya_specials_acmd.py` FLASH |
| a hit on Highway Star | his damage added to Yuya's; knockback / hitstun not passed on | `yy_specials_frame`, `yy_hit` |
| command grab's catch frames | game 28 - 31 (box 28 - 29) | `yy_n_catch_first / _last()` |
| command grab in the air | no grab box | `yuya_specials_acmd.py` |
| command grab grabs invincible fighters | no (CanGrabInvincible 0) | `yuya_specials_acmd.py` |
| command grab's throw | ThrowF's status 0x78 playing StandOnSpecialNHit 0x265 (spa_08_hit; bug 1216 G1) | `yy_cmd_throw_pick`, `yy_standon_motion` |
| up special charge / distance | 40 frames; 40 - 110 ("Stand-on tuning"; were 60, 33 - 139.297) | `yy_hi_on_charge_max`, `yy_hi_dist_min / _max` (vl group 16 fields 6, 8) |
| up special travel speed | 1.5 (40 away) - 3.0 (110 away) a frame x his size (bug 1216 G2; "Stand-on tuning" distances); max 120 frames; back to Yuya at 4 a frame ("Stand-on tuning") | tico `yy_tv_speed_l / _h` (vl group 17 fields 35 / 37), `yy_tv_max`, `yy_ur_speed` |
| up special neutral stick | up; straight down slides along his facing | `yy_hi_launch`, tico `yy_fly` |
| ledge pull from a ground start | no | `yy_hi_ledge_ground()` |
| ledge box (phase 4 fix; was a point and 25 over a wall) | 15 in front, 9 behind, 4 under to 23 over his feet, a probe every 2.5, x his size | tico `yy_tv_box_front / _back / _low / _high / _step` (front / back / high: vl group 17 fields 41 / 42 / 43) |
| ledge pull speed / hang place / grace | 6 a frame; 3 out, 12 under; 6 frames | `yy_hi_pull_speed`, `yy_hi_hang_x / _y`, `yy_hi_pull_grace` |
| slow fall | gravity 0.015, fall 0.45, once an airtime | `yy_hi_slow_grav / _fall` |

**Not done / approximated.**
- spa_08_hit (the command grab's hits): done in bug 1216 G1 ("Bug 1216: the follow-ups").
- Highway Star's hurtbox is Luma's.
- His flight pose is not turned to the aim.
- The Stand Rush's white tint and sound 0x1043 are not ported.
- Whether the game also applies Yuya's smash charge to Highway Star natively (twice) is not checked in game.
- The universal out-of-run tilts / down smash may not go through the move-only transition groups (not checked in
  game).
- vl group 13 (m12) fields 0 - 3, 5 - 14 and 16 - 18 hold the Stand-on stats. Rosalina's Luma Shot flight in
  `tico.c` (the Stand-off neutral special's, dead while every Highway Star status is the pinned idle) reads 0x05000005
  - 0x05000012 from there: if the Stand-off pass brings Luma Shot back, it must read its values from elsewhere.

**Checks.**
- `tools/yuya_msc_test.py`: 202 checks, 0 failed (new groups Q, Yuya's specials, and R, Highway Star's: 62).
- `tools/yuya_specials_acmd_test.py`: 30 checks, 0 failed.
- `tools/yuya_stats_test.py`: 13.
- Sm4shCommand (`NvTest`): every body game script (193) and every effect script decompiles and compiles back to the
  same bytes.
- `port_check yuya` over phase 1, the phase 2 models / UI / fanfare, phase 3 motions, phase 2 hitboxes and this
  package, `--vanilla` Rosalina, `--rpx` d376fd4c: 0 errors, 63 warnings, 19 notes.
  - E3 counts 4 more scripts: the flash.
  - S40 (new) is an INFO for two expression-only JUMPs.
- The exe chain from c5f30431, twice: d376fd4c both times, every earlier step's hash kept. Rollback:
  `check_gameplay_sites` 0 of 3597 differ, `check_loaded_words` 0 ERROR, `rpx_reloc_at` 0 on every hook / changed
  word in v288, be400445 and d376fd4c.

**Build.**

    python3 -I tools/yuya_acmd.py ... --scale 1.15 --out BASE/fighter/yuya     (as "Phase 2 fixes")
    python3 tools/yuya_specials_acmd.py --base BASE/fighter/yuya/script/animcmd --out OUT/fighter/yuya/script/animcmd --scale 1.15
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 tools/exe_chain.py BASE.rpx OUT.rpx --work DIR
    python3 tools/fighter_param.py set fighter_param.bin OUT.bin 74 44=1.15 45=9.652 49=1.035 185=11.04   (the phase 2 fixes' row; this phase adds none)

## Effects (first build)

His effects: ASBR's common Stand effects (`launch_eff/ecmn.xfbin`) in his own bank (0x34A), Smash 4's common attack
effects on every attack, and Rosalina's / Luma's effects taken off him and Highway Star. No exe change: the bank
(base_effects, kind 0x4A) and the effect models already load by name; the new entries are appended.

### What's built (`tools/yuya_fx.py`, `weapons/tico.c` "Effects")

| ASBR (ecmn.xfbin) | Smash 4 | Played from |
|---|---|---|
| `ecmn_stand_start00` (Stand on): ring `bd_hitsimblering20f_00`, sparks `bd_add_particle00`, shock, flame billboard, distortion, black lines | `0x34A002A` PtcYuyaStandOn: ring, glow, shock, flame, 40 black lines | `tico.c` yy_vis: Highway Star shown |
| `ecmn_stand_end00` (Stand off) | `0x34A002B` PtcYuyaStandOff: the ring shrinking, yellow-white glow, shock, flame, lines | yy_vis: Highway Star hidden (Stand off, a hit, a KO) |
| `ecmn_stand_rush00` (Stand Rush) | `0x34A002C` PtcYuyaStandRush: 8 streaks, shock, wave ring, ring | body effect.bin, the Stand-on side / down specials (phase 4's placeholder 0x1000010 on joint 12) |
| `ecmn_stand_loop_aura00` (the two `ecmn_stand_aura00` shells, `aura04` gold scrolled, `aura01` mask) | `0x34A002D` the effect model `EffYuyaStandAura` (model-only entry, flags 0x200 as Luma's FlyrollAura) | yy_vis: while Highway Star is shown; meant to follow RotN, but the first build's joint 0x7D2 is HipN (fixed: "Visual fixes" below) |
| Rosalina's 42 entries `0x34A0000` - `0x34A0029` | each on `PtcYuyaNone` (one emitter that draws nothing) | whatever still asks for one (Luma's native twinkles / attack glow) gets nothing |
| (Smash 4's own) | AttackLine `0x100008D` the frame before each hit window, AttackImpact `0x100008F` on the hit | 30 body attack scripts (65 commands), 28 Highway Star scripts (81) |

Textures: every piece's texture is ASBR's, baked into the template emitter's BC4 shape (grey in R = G = B):
`ecmn_hitring00` (ring), `ecmn_wave01` (wave), `ecmn_shock00` (shock), `ecmn_stand_aura01` x `aura04` (flame),
`ecmn_particle01` mirrored (glow), `ecmn_line00` (lines), `ecmn_particle00` mirrored (streaks). Colours: ASBR's three
RGBA colour keys per record (+0x8C / +0x9C / +0xAC) as the emitter's colour keys, and the records' scale keys
(+0x50) and lives (u16 +0x28, 30 fps frames x 2). The aura: ASBR's meshes (A matrix Z-up -> Y-up, x 0.06 = 0.1 x the
loop's 0.6, then the loop's (0, 0, -50) cm drop), `aura04` (DXT5 gold) on UV0 scrolled U 1 / V 6 (inner) and V 7
(outer) per 400 game frames (ASBR's 200), `aura01`'s mask (UV1) baked into the vertex alpha x ASBR's own vertex alpha.
No emitter brings a shader: every new one is a copy of one already in the bank (TicoImpactLight/flare1,
TicoDead2/DeadLine1).

Scripts (`yuya_fx.py scripts`, over `yuya_specials_acmd.py`'s output; only body/effect.bin and
weapon/tico/effect.bin change):
- body: every bank-0x34A effect under 0x34A002A dropped (19, with the LAST_EFFECT_* after them); the smash-hold
  flashes, dust and the other common effects kept. Rush placeholder -> 0x34A002C on bone 0 at his spine's (joint 12)
  place that frame, Y 90 (the streaks lie in the call's XY plane).
- Highway Star: every effect command dropped (78: Luma's own and her common ones, placed for her size), then the
  attack effects made for him. The pink-white glow and stars on his moves in the user's video were these, Luma's
  native twinkles (now empty entries) and two hard-coded calls in `tico.c` (0x3270012 Luma's KO effect, 0x3270013
  her flyroll aura: taken out).
- The attack effects: per hit window (a window starts where a hitbox is made while none is live; windows under 4
  frames apart share one), the strongest hitbox's centre by forward kinematics of the slot's own animation; the line
  from his chest (0, 9.5, 0) toward it, ending on it (XRot = -atan2(dy, dz), size |d| / 14 in 0.6 - 1.2); the impact
  on it, size 0.8 + 0.03 x damage (max 1.3). Scripts with loops / conditions (body 0x23F, tico 0x5C) get none.
- Commands dropped inside loops / If-Else blocks shorten the block lengths and the loop's Goto (port_check S41).

`tico.c` (new functions before `yy_pin`, the visibility sites in yy_pin / yy_split / yy_travel calling `yy_vis(on)`
instead of `VisibilityModule(0x2710, on)`): on shown, the on flash world-placed at Highway Star (x, y + 10.25 x
yy_scale(), z; world-placed so it isn't hidden with him) and the aura (`0x2723` kill at once, then `0x2712` on joint 0x7D2 (HipN, not RotN: "Visual fixes"),
size yy_scale()), renewed every 400 frames (its model's 401); on hidden, the off flash and the aura killed at once.
Two globals (yy_fx_vis, yy_fx_t; 49 of 128).

### Approximations

- The flashes' piece sizes: ASBR's scale keys x a base per piece chosen against the Stand (ring 11, glow 5, shock 10,
  flame 18, lines 8 x 10, streaks 20 x 30 units at ratio 1): ASBR's billboards' own base sizes aren't decoded.
- The keys' times: drawn at 0 / 50 / 100 % of the life (not decoded). An added fade (alpha held to 70 % of the life,
  then to 0) where ASBR's keys hold: ASBR cuts the piece at its life end.
- The flame: ASBR's orange flame texture as a grey shape (`aura01` around a ring x `aura04`'s brightness) with
  ASBR's orange colour key; its upward / downward UV scroll left out.
- The distortion (refraction) piece left out. The black lines: alpha blend, black; their count (40), speed and
  spread by eye.
- The aura: one texture layer (`aura04`) where ASBR has the `falloff05` ramp too; the mask in the vertex alpha (it
  doesn't scroll, ASBR's mask scrolls U -4 / +4); NU_effColorGain 2.0 rgb (a stand-in for ASBR's glare / bloom),
  alpha 0.5 (the loop's opacity); the -5 drop unscaled; the effect size yy_scale(); the scroll direction (sign) not
  checked against ASBR in motion. The renewal every 400 frames restarts the model at frame 0, the same picture as
  frame 400 (every scroll a whole number of periods).
- The flashes' height (10.25 x his scale, the Stand's middle) and the rush flash's place (his spine) are ours;
  ASBR plays them on `spine1`.
- The off flash also plays when a hit hides Highway Star (and the on flash when he comes back after it): ASBR's
  behaviour on a hit isn't traced.
- Attack lines from his chest, not along the swing (a hitbox's offset is valid on its first frame only).
- Not done yet: the throws' stand_end flash, his own move effects from `4fgm01eff1.xfbin` (Highway Star's blue move
  aura `4hws01_eff_aura01`, the foot flames, leg lines, bullets), the Final Smash bank 0x44A. Native Luma code may
  still call Rosalina's real bank (0x327) ids for the article; those draw only when Rosalina's bank is loaded (a
  Rosalina in the match).

### Checks

- `tools/yuya_fx_test.py --bank --scripts --msc`: 44 checks, 0 failed (textures, clean with blocks / loops, the
  attack effects' geometry, the rush call, the bank's ids, the scripts, yy_vis in the MSC interpreter).
- `tools/yuya_msc_test.py`: 0 failed (331 tico scripts with no stack problem, globals 49 of 128).
- Sm4shCommand round trip (each script decompiled and compiled back): body effect.bin 184 scripts, Highway Star's
  54, 0 differ.
- `tools/effect_ref_check.py yuya ... --kind 0x4A=yuya --ids 0x34A002A 0x34A002B 0x34A002D` (new options): no ERROR
  of ours; R11 reports 0x15122004 in Rosalina's EffRosettaTicoDead2 / FlyrollAura, as vanilla Rosalina's bank has it
  (no entry uses those models now).
- ptcl validate: no error; 102 shaders, none added.

### Build

    python3 -I tools/yuya_fx.py bank PHASE1/fighter/yuya/effect/yuya ASBR/launch_eff/ecmn.xfbin OUT/fighter/yuya/effect/yuya
    python3 -I tools/yuya_fx.py scripts --base BASE/fighter/yuya/script/animcmd --out OUT/animcmd --rpx PHASE4.rpx \
        --model MODEL --motion MOTION --skeleton body_skeleton.json --tico-skeleton tico_skeleton.json
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb

BASE: phase 4's build (`yuya_specials_acmd.py`'s output). The package holds the bank (ptcl, efc,
model/EffYuyaStandAura), body/effect.bin, weapon/tico/effect.bin and tico.mscsb; it goes on after phase 4.

## Phase 4 fix

The phase 4 in-game report, item by item. Package: after the effects package (its tico.mscsb is built from both
passes' `tico.c`).

**1. "Yuya looks slightly pixelated by comparison to Marth": no mipmaps.** Every texture of his model.nut (body
c00 - c07, l00 - l07, Highway Star's) was one level: `ultimate_fighter.Textures.nut` wrote them with
`nut.write_ntwu`'s single-mip layout (made for UI sheets), so the game sampled the 1024 x 1024 maps at full size
however small he was drawn: aliasing, speckles. Every vanilla fighter body texture of 512 px or more has its full
chain (Mario, Bowser, Rosalina: 0 of 192 without). Now `nut.write_ntwu(mips=True)` writes a box-filtered chain to
1 x 1 in the game's GX2 layout (`nut.mip_layout`: levels macro-tiled while 32 x 16 elements or more, then 1D-tiled;
mipOffset[0] the image size; the header's (image size, mip size) list; checked against the 532 vanilla fighter
textures by `tools/nut_mip_test.py`), and `Textures.nut` uses it for every texture except the lighting ramps (one
level, as Rosalina's skin ramp 0x40220015). His model.nut grows from 1.63 to 2.20 MB a costume; level 0 is the same
pixels as before. Preview: `yuya_mips_before_after.png` (him ~150 px tall: level 0 only / the mip each mesh
samples / 4x supersampled). Every port built with `Textures` has the same trap: `port_check` M19 nut-mips (ERROR for a
body texture of 512 px or more with one level).

**2. Charge shake, both Stands (`yuya.c` yy_charge_shake).** The shake is the hold's expression script's
`START_CHARGE` (MSC `PhysicsModule(7, 6 floats, target)`, ACMD handler 0x02BD8454; `PhysicsModule(8)` in the holds'
exits stops it). Stand on, the hold plays the StandOn attack (0x257 / 0x258), whose expression scripts have none, so
yy_smash_hold now calls it every hold frame in both Stands with Yuya's own hold scripts' values (AttackS4Hold:
-1 x 6; AttackLw4Hold: 0.9, 0.7, -1, 0.8, 0.8, -1). Highway Star (an article: no expression script, no PhysicsModule)
shakes in his MSC while Yuya's frame stands still: +-0.3 x Yuya's size along x, alternating each frame
(`tico.c` yy_charge_shake, `yy_shake_amp()`: an approximation by eye of the body's shake).

**3. Shield size.** fighter_param 45 (shield size) 10.957: drawn x 1.15 = 12.60, the Guard pose's farthest body point
from the bubble's centre (ThrowN, 10.56 x 1.15 up) is 12.29 (his feet), + 0.3. Rosalina for reference: 11.1 against
her farthest 11.31. Preview `yuya_shield_full.png`. One command over the phase 2 fixes' file:

    python3 -I tools/fighter_param.py set fighter_param.bin OUT.bin 74 44=1.15 45=10.957 49=1.035 185=11.04

**4. Up special (SPA_S_11): the charge, the speed.** The charge read the button's press (`ControlModule(0x2710)`, one
frame) instead of its hold (`yy_hi_loop` now reads 0x2712, as the smash holds). The speed: ASBR's ME_FWDVELOCITY L / M / H
is 20 / 30 / 40 cm per 1/30 s, integrated in real time (v / 2 cm a 60 fps frame, x 0.1): 1.0 / 1.5 / 2.0 units a
game frame, x Yuya's size; phase 4 flew at 4. Now the speed goes with the distance, 1.0 at 33 (uncharged) to 2.0 at
139.297 (full charge) x his size (`yy_tv_speed_l / _h`).

**5. Neutral special (SPA_S_13) never caught anyone.** The game's catch event (exe 0x02E31A90, event 8 at 0x02E31F68)
moves only a fighter in Catch / CatchDash / CatchTurn (0x35 / 0x37 / 0x39) to CatchPull; the grab box was out in the
special's own status 0x152. Now on frame 27 (the box is out on 28 - 29) on the ground the special changes to Catch
(`yy_n_catch`, `yy_n_grab_f()`), whose main plays StandOnSpecialN (0x25E) from that frame (`yy_n_grab_main`: same
script, same box). A catch: CatchPull -> CatchWait -> the command throw, as phase 4 planned (`yy_n_cmd`); none: Wait at
the motion's end (Fall in the air). A plain grab is unchanged (its own motion 0x72). Guide row + `port_check` C9.

**6. Side special (SPA_S_10): the charge, Highway Star's travel.** Yuya's pose holds on game 6 while special is held,
up to 60 frames (`yy_s_hold_f()`, `yy_s_charge_max()`, `yy_s_charge`). The charge (0 - 1) picks ASBR's strength L - H:
Highway Star's ME_FWDVELOCITY 5 (L) / 20 (M) / 35 (H) from anm 4 (game 6.4) to his GOBACK 6 at anm 32 (game 51.43):
112.6 ASBR units uncharged up to 788 at full charge, then back over 12 frames. The charge is published in VAR_27's
fraction (as the smashes').

**7. Every Stand-on attack: Highway Star not far enough in front.** Checked against ASBR frame by frame: the offsets
(preset (40, 50, 10) and the moves' ME_STAND_OFFSET_SET) were applied right (x 0.1 x his size, mirrored by his facing,
no root motion in ASBR's clips). Two things were missing:
- the depth (ASBR's second value, 50 in the preset) was dropped (phase 4's open decision): his place is now at
  ASBR's distance from Yuya, sqrt(forward^2 + depth^2): the preset 64.0 instead of 40 (`yy_flatten_depth()` 1);
- the moves where ASBR lets him go (ME_STAND_FOLLOW_OFF) and pushes him with ME_FWDVELOCITY_SET (cm per 1/30 s, held
  until the next set: v / 2 a game frame), then brings him back with ME_STAND_GOBACK n (2n frames, eased: (frames
  left / 2n) ^ 3.32 of the way; here ^ 3.25, MSC has no pow):

| Yuya motion | ASBR (4hws01prm) | Travel (ASBR units) | Back |
|---|---|---|---|
| 0x255 StandOnAttackS3S | ATK_S_5M: v 30 anm 2 - 6 (game 3 - 9) | 90 | GOBACK 6 at anm 12 (game 14.33) |
| 0x257 StandOnAttackS4S | ATK_S_5H: v 25 anm 4 - 8 (game 5.33 - 11.33) | 75 | GOBACK 7 at anm 18 (game 26) |
| 0x254 StandOnAttackDash | SPA_S_15: v 15 / 70 / 40 / 10 / 0 at anm 6 / 8 / 10 / 15 / 20 (game 13.33 / 17.78 / 21.11 / 27.78 / 37.11) | 330 | none (FOLLOW_ON at its end) |
| 0x25F / 0x260 StandOnSpecial(Air)S | SPA_S_10: L 5 / M 20 / H 35 from anm 4 (game 6.4) | 112.6 - 788 | GOBACK 6 at anm 32 (game 51.43) |
| 0x263 / 0x264 StandOnSpecial(Air)Lw | SPA_S_12 (M): v 5 / 10 / 12 / 0 at game 5 / 10 / 12.5 / 24.5 | 97 | GOBACK 6 at anm 22 (game 50.89) |
| 0x25D / 0x25E StandOnSpecial(Air)N | SPA_S_13 (phase 4's, kept) | 90 | (phase 4's) |

  The other attacks (jabs, up / down tilts, up / down smashes, aerials) have no FWDVELOCITY in ASBR: only the
  offset. `tico.c` yy_trav_out / yy_trav / yy_place_fwd. In a Stand Rush split the travel goes on on his own frame
  from where he was (`yy_sp_trav`). Preview: `yuya_hs_placement_before_after.png` (jab, forward tilt, forward / down
  smash, dash attack 20 / 32, forward air, down special; phase 4 left, now right).

**8. Dash attack: Yuya stops, both Stands** (since the single jab: Stand on only; the Stand-off dash attack is jab 1
and keeps his run's speed, "Single jab" below). At the status's start and on its first 3 frames (`yy_dash_stop_frames()`)
his stop and dash energies' X go to 0 (`yy_dash_stop`), and its kinetic type is 0x6 (ground stop) instead of 0xF
(motion), so the root travel phase 3 gave StandOnAttackDash (Rosalina's AttackDash TransN, `yuya_motions.py`
base_travel) no longer carries him. ASBR's Stand-on dash attack is SPA_S_15: Yuya's own entry (4fgm01prm) has no
movement; Highway Star's (4hws01prm) goes to (50, 30, -10) over anm 2 - 6 and lunges 330 (table above), which is now
his travel. Stand off: ASBR has no Stand-off dash attack (4fgm01's ATK entries: 5L / 5M / 5H, 2L / 2M / 2H, 8L / 8M /
8H ...), so phase 2's stand-in (Rosalina's AttackDash script and motion) stays, without the slide. Preview:
`yuya_dash_attack.png` (frames 1, 13, 20 (the hit), 32).

**9. Up special: Highway Star's ledge catch.** Phase 4 caught with a point (his feet): a wall line with a floor
within 25 x his size over it, or a floor edge crossed within 4 below. The ledges of Smashville and Battlefield sit
on short walls (2.5 / 1.25 units) over sloped undersides, which the line test reports as ceilings: aimed at them he
stopped. Now a box like a fighter's ledge box: Yuya's own vanilla one (Rosalina's vl group 7, (0, 9, 15, 14), the
falling mode's 0.6 x width behind: 15 in front, 9 behind, 9 to 23 over the feet) with its bottom taken down to 4
under his feet (he flies at ledge height, a fighter hangs under it), x his size (`yy_tv_box_front / _back / _low /
_high`). Every frame of the flight (and from just before a line he meets) the stage is probed down through the box
every 2.5 (`yy_tv_box_step`, then bisected): a probe on open air next to one on a floor is a ledge; the nearest is
caught if the way to it (along, then up) crosses no line. None is caught over the stage (a floor under his own x), so
it never catches through the stage, from under its middle or from far below. Checks: `yuya_msc_test.py` R, 7 catches
(Smashville / Battlefield diagonals, the sloped underside, a wall, straight up beside a ledge, flying just over it)
and 4 refusals. Preview `yuya_ledge_box.png`: Smashville's right ledge and Battlefield's left one, the lvd outlines
(`XVillage00.lvd`, `BattleField_f00.lvd`), five aims each, phase 4 left, the box (drawn where it caught) right.

**Approximations (phase 4 fix).**
- The travel is measured from Yuya's place, not from where Highway Star was when ASBR let him go (the same while Yuya
  stands; the moves that travel stop him or barely move him).
- A FWDVELOCITY speed holds until the next set (ASBR's Stand is airborne, no brake: read so, not traced frame by
  frame); the GOBACK ease ^ 3.25 for ^ 3.32.
- The depth is folded into forward distance (`yy_flatten_depth()`); ASBR's 1.1 draw scale for Highway Star is still
  not applied.
- Highway Star's charge shake (+-0.3 x size) is ours; the command grab's travel is phase 4's 90.
- Stand-off dash attack: the stand-in (no ASBR move).
- Not checked in game: whether the Catch status changes anything else for the command grab (its own grab box only).

**Checks.**
- `tools/yuya_msc_test.py`: 238 checks, 0 failed (P offsets / travel / shake, Q side special charge, dash stop,
  command grab via Catch, up-special charge, R speed, ledge box).
- `tools/msc_stack_check.py`: yuya.mscsb 0 of 2382 scripts, tico.mscsb 0 of 353 (globals 90 / 59 of 128).
- `tools/yuya_fx_test.py --msc`, `tools/yuya_specials_acmd_test.py`, `tools/yuya_motions_test.py`: 0 failed.
- `tools/nut_mip_test.py` with the vanilla fighter folders: 0 failed (532 textures).
- No game.bin / motion change: the effect scripts are the effects package's.
- `port_check yuya` over phase 1, phase 2, phase 4, the effects package and this one (`--vanilla` Rosalina, `--rpx`
  phase 4's d376fd4c), from a fresh `git archive`: 0 errors, 61 warnings, 19 notes (without this package: 16 errors,
  all M19 nut-mips; the warnings the same).

**Build.**

    python3 -I tools/asbr_model.py fighters/yuya/model.json ASBR_DIR VANILLA/fighter/rosetta/model OUT   (model.nut with mips)
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 -I tools/fighter_param.py set fighter_param.bin OUT.bin 74 44=1.15 45=10.957 49=1.035 185=11.04

## Stand-off specials

The four Stand-off specials from the user's notes (`docs/yuya-moveset-plan.md` "Stand-off specials, from the user").
MSC only, no executable change: each is Rosalina's own special status with one guard line after the Stand-on one
(`yuya.c` "The Stand-off specials": `yy_off_ok()`, Stand off and no Stand Rush, runs ours; Stand on the Stand-on
specials exactly as before). Highway Star stays hidden in Stand off and is the footprints' **carrier**: put where the
footprints are, playing one of Luma's attack slots that no Highway Star move uses, whose game script holds the
footprints' hits on his bone 0 and whose effect script draws their prints (`weapons/tico.c` "Stand-off footprints").
His hidden state keeps him from being hit (no hurtbox) and from drawing; one-shot effects still show while he is
hidden (`docs/native-notes.md`), so the prints are seen. The hits are an article's attacks, not a projectile: nothing
can reflect or absorb them (reflect / absorb flags 0, shield damage 0). Everything is in VAR_24 - 31 (Yuya) and
Highway Star's own globals: a rollback replays it like every other Stand state.

| Special | Yuya | Highway Star (carrier) | Hits from |
|---|---|---|---|
| Neutral, up | SpecialN held, then SpecialNChargeStart 0x215 (spa_03_01) | attack12 (motion 9) | 4fgm01prm PL_ANM_SPA_05 ATKHIT1-5 |
| Neutral, forward | SpecialN held, then SpecialNReturn 0x21D (spa_03_02) | attack13 (motion 10) | PL_ANM_SPA_06 ATKHIT1 |
| Neutral, low (crouching) | SpecialN held, then SpecialAirNChargeStart 0x225 (spa_03_03) | attack100 (motion 11) | PL_ANM_SPA_07 ATKHIT1 |
| Side | SpecialS (spa_02) | attackairb (motion 16): five hits | `4fgm_skl_spa02_bullet` |
| Down | SpecialLw (spa_01) | the runner: no motion, MSC contact | `4fgm_skl_spa01_bullet`, the drain `4fgm01_constParam` (MSC) |
| Up | SpecialHi (spa_04) | HsOffSpecialHi 0x91 (4hws01_spa_04) | 4hws01 SPA_04 (phase 2's) |

The three release slots are Rosalina's charge-start / return slots, repurposed (`tools/MovesetMapper/rules/
asbr_4fgm01.json` picks; `tools/yuya_acmd.py` STANDOFF_N empties their scripts: the hits are Highway Star's). Every
Stand-off special's cancel frame is its motion's length (vl group 1 byte 2: SpecialN / AirN 64, the releases 55 / 69
/ 59, SpecialS / AirS 61, SpecialHi 74, SpecialLw / AirLw 65).

**Neutral** (`yy_fn_*`). The first hit lands on ASBR's startup: up 18, forward 24, low 18 (`yy_fn_first_hit`; ASBR's
command list, jojowiki "Come on, haggle with me a little more.": L 18, M 24, H 18). ASBR's own data gives the release
clips' first hit on game 21 / 29 / 21 (4fgm01prm PL_ANM_SPA_05 / 06 / 07 ATKHIT1 on anm 8 / 10 / 8 after their slow
wind-up: 0.5 / 0.34 / 0.5 speed to anm 2), and the start (spa_03, SPA_03) leaves the footprints on game 30 of the clip
(anm 5 at its slowest speed set, H's 0.35), so start + release would be ~50; neither alone fits, so:
- The release goes **as soon as special is up** (on the status's first frame for a tap): no wait for the start. The
  release clip is **entered past the start of its wind-up**, on its frame clip hit - 1 - first hit + t (t the status
  frame, `yy_fn_clip_hit`): a tap enters up / low on 3 - 4, forward on 5 - 6, and its first hit is on 18 / 24 / 18
  whenever special is let go by status frame `yy_fn_tap_f()` 11. Cutting into the release (rather than playing it
  faster) keeps the release's hits and footprints on their own clip frames (the carrier's game / effect scripts are the
  clip's) and only drops part of its slow wind-up (ASBR's own 0.34 - 0.5 speed stretch).
- Held, the start clip plays **faster**, x 2.64 (`yy_fn_hold_f() / yy_fn_tap_f()`), to its frame 29 by status frame 12
  (about ASBR's speed 1.0 over anm 0 - 5: the clip carries H's 0.35), and is held there while special is held, up to
  `yy_fn_charge_max()` 60 frames; let go (or full) it releases at once: it can't be stored. From the hold the release
  is entered on frame clip hit - first hit + 11, so its first hit is 6 (up / low) or 12 (forward) frames after the
  let-go (as a let-go on frame 12 would give: the timing is continuous).
- First hit (status frames), from `yuya_msc_test.py` U: uncharged 18 / 24 / 18 (up / forward / low); held 25 frames
  32 / 38 / 32; full charge (released by itself after 60 frames of charge, status frame 72) 78 / 84 / 78. Highway
  Star's carrier plays on Yuya's published frame: in game the same frame or one later. Preview `neutral_timing.png`.

The stick at the release picks it (up / down past `yy_fn_stick()` 0.5, else forward), on the ground or in the air.
The charge (0 - 1) goes to Highway Star in VAR_27's fraction; he is put at Yuya + charge x `yy_fn_dist()` 40 x his
size along the aim (up: (0.695, 0.719), the line of SPA_05's boxes, 35 cm a box each way; forward / low: straight
ahead) and plays the carrier on Yuya's frame. Hits (`tools/yuya_specials_acmd.py --asbr`, the usual conversion):
each ATKHIT box live from its anm frame, offsets and radii from the PRM box; up 3% at 66 (the last 68), 23 boxes over
five windows (clip frames 21 - 38); forward / low 3% at 361 four times, the last 3% at 34 / 45 BKB 60 (forward 29 -
46, low 21 - 38). The cancel frames stay the motions' lengths (the releases end with their clips).

**ASBR's skill objects** (the user's decrypted `data/spc` files, patch 2.2.0, read as XML: `4fgm_skl_spa01_bullet`
down, `4fgm_skl_spa02_bullet` side, `4fgm_skl_spa03_bullet_l / _m / _h` neutral, `4fgm01_constParam` the drain) give
the values below; each is a named constant whose comment names its field. **Units.** A skill object steps once per
1/30 s (a *tick*, 2 Smash frames), the same 1/30 s as an anm frame and the PRM's ME_FWDVELOCITY (cm per 1/30 s); its
`Velocity` is cm a tick and `FRAME_ELAPSED n` moves on after n + 1 ticks. Why a tick and not a second: the neutral
bullets' appear phases (FRAME_ELAPSED 4 / 6 / 4) put their first hits a constant time after the PRM's spawn (anm 2)
only at 1/30 s, and their hits' FRAME_ELAPSED 1 spacing is the PRM's 2-anm ATKHIT spacing; the down leap's Velocity 25
for FRAME_ELAPSED 6 covers about the 150 cm that starts it (CLOSE_TO_TARGET_HORIZONAL 150), so speed and frame count
share a clock; the side special's first hit comes on game 23 (SPA_02's spawn) + 5 ticks = 33 (jojowiki: startup 32);
per second, 30 cm would be 0.25 cm a Smash frame, the footprints would crawl. So v cm a tick = v / 2 cm a frame = v / 20
units a frame (cm x 0.1, x Yuya's size); damage: ASBR's x 0.4 (`tools/yuya_acmd.py` DMG_K, every converted hit).

| What | Old (stand-in) | Now | ASBR field | Conversion |
|---|---|---|---|---|
| down: run speed `yy_fd_speed` | 2.4 | 1.5 | spa01 action 0 (SHA_S) Velocity 30 | 30 / 20 |
| down: lifetime / range `yy_fd_life` / `yy_fd_range` | 100 / 160 | none (0) | action 0 has no FRAME_ELAPSED / ANIMATION_END | jojowiki: "an indefinite amount of time" |
| down: the leap's start `yy_fd_leap_x` | a target in the air, 35 ahead / 45 above | any target within 15 sideways | CLOSE_TO_TARGET_HORIZONAL 150 | cm x 0.1 |
| down: leap speed / length `yy_fd_leap_speed` / `_max` | 3.0 homing / 30 | 1.25 / 14 frames, aimed once | action 1 (SHA_A) Velocity 25, FRAME_ELAPSED 6, InductiveNoUpdate | 25 / 20; 7 ticks |
| down: the leap's aim `yy_fd_spine` + `yy_fd_aim_up` | the target + 8 | the target + 8 + 2 | TargetCoordName spine, InductiveOffset_Z 20 | 20 cm = 2 |
| down: after the leap `yy_fd_drop` / `yy_fd_grav` | 0.15 gravity | on at 0.75, gravity 0.05 | action 2 (ARROW) Velocity 15, Gravity 2 | 15 / 20; 2 / 4 x 0.1 |
| down: a shield `yy_fd_guard` | blocks it (gone) | doesn't (0) | action 1 SkillAttack GuardImp true | jojowiki: "Unblockable" |
| down: catch `yy_fd_reach` / `_height` | 5 / 16 | 5 / 16 | hitRadius 20 (+ a stand-in body 3 x 14) | 20 cm = 2 |
| drain `yy_dr_tick` / `yy_dr_heal_tick` | 1% / 1% | 0.8% / 0.8% every 20 frames (2.4% a second) | constParam AbsorbLifeDamage / AbsorbLifeRecover 0.2 | 0.2 a tick x 0.4 x 10 ticks |
| drain length `yy_dr_frames` | 180 | none (0) | (no time in the ailment, hlthId 78) | jojowiki "Drain Nutrients" |
| drain ends | KO, Yuya hit, Stand on, a special | + his throw (Throw 0x3E) | jojowiki: ends when he "connects his Throw" | `yy_dr_end_on_throw` |
| side: hits | 8 / 16 / 24 / 32 / 40, 2 frames each | 10 / 14 / 18 / 22 / 26, 4 frames each | spa02 action 0 FRAME_ELAPSED 4, actions 1 - 5 FRAME_ELAPSED 1 | 5 ticks, then 2 a hit |
| side: damage | 1.5% x 4, 8% | 3% x 5 | Amount 8 each | x 0.4 |
| side: knockback | 361 KBG 100 set 25; 86 KBG 105 BKB 70 | 361 KBG 100 set 25 x 4; 51 KBG 105 BKB 55 | DAMAGE_ID_RUSH x 4; DAMAGE_ID_SMASH (ReacXY 1.2, ReacZ 1.5), Strength High | `yuya_acmd.convert` |
| side: boxes | a sphere r 4.63, 4.63 up | hit 1 sphere r 3.68 at 14.1 up / 5.13 back; 2 - 5 capsule r 3.16, 2.97 - 15.82 up leaning back 20 | OBB half 40 / 25 / 50 at Z 150, then 40 / 25 / 100 at Z 100; RotPitch -20 | x 0.1; the skill frame X side, Y back, Z up |
| side: its length `yy_fs_life` | 48 | 30 | 5 + 5 x 2 ticks | x 2 |
| neutral L / M / H | PRM | unchanged | spa03_l / _m / _h: 5 hits of Amount 8, reactions as the PRM's ATKHITs | (the PRM already matched) |

**Side** (`yy_fs_*`). SpecialS runs to `yy_fs_hold_f()` 22, held while special is held (60 frames at most); on frame
`yy_fs_spawn_f()` 23 (ASBR SPA_02's spawn, anm 6) the footprints are sent `yy_fs_dmin()` 13 (ASBR's L place, 130 cm)
to `yy_fs_dmax()` 69.6 (half of Smashville: its ledges at -69.05 / 70.25) ahead by the charge (mode 11, VAR_28 /
VAR_30 the place). Highway Star goes onto the ground under that place (in the air if there is none) and runs
attackairb: `4fgm_skl_spa02_bullet`'s five hits on frames 10 / 14 / 18 / 22 / 26, 4 frames each (`SPA02_HITS`, the table
above): the prints appear over the place, then come down at it, a column from the ground leaning back 20 degrees; done
on frame 30 (`yy_fs_life`). They go on by themselves: Yuya can act once his motion ends.

**Down** (`yy_fl_*`, `tico.c` `yy_fd_*`: `4fgm_skl_spa01_bullet`). On SpecialLw's first frame the footprints start
`yy_fl_spawn()` 14 x his size ahead (ASBR SPA_01: 140 cm toward the enemy; mode 12). They fall to the floor if sent in
the air (gravity 0.05), run along it at 1.5 a frame toward the nearest other fighter (not KO'd), turning by changing
speed (0.2 a frame), leave a sole print every 6 frames, and with a target within 15 sideways (on the ground or in the
air) leap at him: aimed once at his middle + 2, 14 frames at 1.25 a frame, then on at 0.75 a frame falling (gravity
0.05) back to the floor and the run. On contact they cling (mode 13, VAR_30 the victim's slot): Highway Star sits on the
victim and Yuya drains (`yy_drain`: every 20 frames the victim takes 0.8% and Yuya gains 0.8% of gray health, which
comes back into his % 180 frames after the last tick unless he is hit: "Drain HUD and gray health" below; no time
limit). A shield doesn't stop them (unblockable); intangible / invincible targets are passed through and miss a tick
when clinging. Off the stage they stop at the edge and wait; fallen 80 under their start they are gone (mode 19). They
have no lifetime or range: they end on the catch, Yuya hit (ASBR's OWNER_DAMAGED), his next Stand-off special, the
Stand turned on, his KO; the drain also on his throw. Constants (`tico.c` / `yuya.c`; "vl G.F" = read from
`fighter_param_vl_yuya.bin` group G field F, the value shipped: "The Stand / Highway Star values in the vl file"):

| Constant | Value | What |
|---|---|---|
| `yy_fd_speed()` (vl 17.46) | 1.5 | run speed (units a frame, x his size): spa01 Velocity 30 |
| `yy_fd_turn()` (vl 17.48) | 0.2 | speed change a frame when turning toward the target (stand-in) |
| `yy_fd_life()` (vl 17.38) / `yy_fd_range()` | 0 / 0 | none |
| `yy_fd_leap_x()` (vl 17.49) | 15 | a target this far sideways: the leap (CLOSE_TO_TARGET_HORIZONAL 150) |
| `yy_fd_leap_speed()` / `yy_fd_leap_max()` (vl 17.50 / 17.39) | 1.25 / 14 | leap speed, aimed once / its frames (Velocity 25, FRAME_ELAPSED 6) |
| `yy_fd_spine()` / `yy_fd_aim_up()` | 8 / 2 | the leap's aim over the target's feet (spine stand-in; InductiveOffset_Z 20); the cling's height |
| `yy_fd_drop()` / `yy_fd_grav()` / `yy_fd_fall()` | 0.75 / 0.05 / 2.5 | after the leap (Velocity 15, Gravity 2) / the fall cap (stand-in) |
| `yy_fd_reach()` (vl 17.53) / `yy_fd_height()` | 5 / 16 | the catch: sideways reach, height from the feet (x size): hitRadius 20 + a stand-in body |
| `yy_fd_guard()` (vl 17.51) | 0 | a shield doesn't end it (GuardImp) |
| `yy_fd_trail()` (vl 17.40) | 6 | a sole print every 6 frames on the ground (stand-in) |
| `yy_fd_lost()` | 80 | fallen this far under its start: gone (stand-in) |
| `yy_fl_spawn()` | 14 | where they start (x size ahead) |
| `yy_dr_absorb()` / `yy_dr_recover()` / `yy_dr_k()` / `yy_dr_every()` (vl 16.13 / 16.14 / - / 13.15) | 0.2 / 0.2 / 0.4 / 20 | the drain: AbsorbLifeDamage / AbsorbLifeRecover a tick, x 0.4, ticks of 20 frames: 0.8% each |
| `yy_dr_frames()` | 0 | no time limit |
| `yy_dr_heal()` | 1 | Yuya heals what he drains, as gray health (never below 0%) |
| `yy_fp_end_on_hit()` | 1 | a footprint move ends when Yuya is hit |
| `yy_dr_end_on_throw()` | 1 | the drain ends on his throw |

**Yuya hit.** A footprint mode (11 stomps, 12 run, 13 cling) ends on the status change into any hit status
(`yy_specials_shift`, `yy_hide_status`), and the drain also refuses to tick in a frame whose status is a hit status: the
tick due on the frame he is hit never lands, clinging or not (`yuya_msc_test.py` U).

**The Stand turned on.** Every footprint ends on the switch's flip frame (`yy_toggle_startup()`, frame 6 of the ground
or air switch): `yy_fp_stand_on` puts VAR_31 to 0 and kills his drain prints there; that frame's drain tick (the
per-frame hook runs before the status loop that flips, `func_13`) is skipped. Highway Star, on the first frame he sees
the Stand on (the same game frame, or the next if he updates before Yuya), clears his hits and kills every print of his
(`tico.c` `yy_fp_clean`: EffYuyaFootmark / EffYuyaFootSole), whatever VAR_31 still says, and is his Stand-on self
(shown, on Yuya's frame): the stomps, the runner (running or leaping), the cling and the neutral's carrier alike. In
hitstun the switch can't happen (a hit cuts it). A footprint mode also ends when another Stand-off special starts or
Yuya is KO'd.

**Up** (`yy_hio_*`). The Stand-on up special's code (`yy_hi_*`, `yy_hi_off` 1): held on `yy_hio_hold_f()` 24
(SPA_04's wind-up, anm 0 - 3), charged, aimed any way with the stick, Highway Star shown with his rising chop
(HsOffSpecialHi, phase 2's three hits) and sent `yy_hio_dist_min()` 23.5 (SPA_04's own travel) to the Stand-on
up special's 139.3 at SPA_04's FWDVELOCITY L 0.5 - H 1.5 a frame by the charge (x his size; `tico.c`
`yy_tvo_speed_of`), his chop from frame 34 spread over the flight. Same ledge box and pull as the Stand-on one;
no helplessness (Fall, not FallSpecial).

**Footprints** (`tools/yuya_fx.py bank IN ECMN OUT FOOT_XFBIN`). ASBR's footmark (Yuya's `4fgm01eff1.xfbin`: footmark00's
three feet, texture `t_4hws01_eff_footmark00_d`) and sole (sole00's two prints, `4hws01_eff_sole00`) meshes built
into his effect bank as model entries 0x34A002E EffYuyaFootmark and 0x34A002F EffYuyaFootSole (alpha blend, a pop
from 0.6 and a fade: footmark 30 frames, sole 40), lying flat. **Every print lies on the ground plane tilted 25
degrees about the screen's X toward the camera** (`FOOT_TILT` / `yy_fp_tilt`, the middle of the user's 20 - 30): XRot
90, YRot -25 x lr, ZRot (90 + aim) x lr in the effect scripts (R = Rz Ry Rx, the facing adding 90 x lr to Y); no one
set of angles does it facing both ways, so YRot / ZRot are Highway Star's VAR_0 / VAR_1 / VAR_2 (acmd_vars, a
variable in a number field), which `tico.c` `yy_fp_turn` writes (-25 x lr, 90 x lr, 136 x lr); the MSC prints are
turned (90, 65 x lr, 90 x lr) degrees in the world. The carriers' effect scripts are only the prints: a footmark at
each hit centre when it comes on (along the up kicks' 46 degrees for attack12), the impact at the strongest; the side
special's hits a sole pair on the ground under each plus a footmark at its top and the impact; the drain draws a
footmark at the victim's feet each tick, the runner a sole pair every `yy_fd_trail()` frames.

**Approximations / stand-ins** (what ASBR's skill objects don't give, or what doesn't translate):
- Neutral: the charge's distance (40 x size at full) and its 60 frames (ASBR's L / M / H are three buttons, no charge);
  the startups are the command list's (ASBR's PRM gives 21 / 29 / 21 from the release clips alone); the cut from the
  start (or its hold pose) into the release clip past its first frames is a pose jump the motion blend has to cover.
  The skill objects' hits match the PRM's (5 x Amount 8, the same reactions), so the hits are unchanged.
- Down, turning: action 0's Inductivity 2 (InductiveType 1) has no unit we could pin (the set's only other value is 0.8),
  so the 0.2 speed change a frame stays. The leap's Inductivity is likewise read as "aimed at its start"
  (InductiveNoUpdate). The spine (8 over the feet), the catch body (3 x 14 + hitRadius 2), the fall cap 2.5, the trail
  every 6 frames and "gone 80 under its start" are stand-ins. ASBR's other ends (touching projectiles / traps) aren't
  made.
- Drain: AbsorbHHGDamage / HHGRecover (the Heart Heat gauge) have no Smash meter; ticks every 20 frames (a Smash
  pace: the counter moves in steps of 0.8). The drain amounts are patch 2.2.0's: 2.3.3 raised them without a number
  ("Drain HUD and gray health" below). The heal is ASBR's white health since the drain HUD build (it was healed at once
  before).
- Side: the OBBs are spheres / capsules (yuya_acmd's rule); hit 1's Place Middle (not blockable crouching) and "+8 on
  block" have no Smash counterpart.
- Footprint size (`FOOT_SCALE` 0.15, about 1.5 x life size, for readability); the 25 degree tilt is the user's.
- Teams: done in "Teams: the down special skips teammates" below (it needed an executable addition).
- In game: not seen yet (all of it is tested in the MSC interpreter with the game's modules mocked).

**Checks.**
- `tools/yuya_msc_test.py NEW_YUYA NEW_TICO yuya.c tico.c --base OLD_YUYA OLD_TICO OLD_yuya.c OLD_tico.c` (OLD: the
  first Stand-off build's): 0 failed, 314 ok; U (Yuya's side: the drain's amounts, no limit, its print, Yuya hit while
  clinging, his throw, the Stand turned on in every mode, ground / air switch, a tick due on the flip frame), V
  (Highway Star's: the runner's speed, leap, unblockable, no lifetime, the prints' turn and VAR_0 - VAR_2, the side
  special's 30 frames, the Stand-on clean-up of every mode and the neutral's carrier), W (Stand on unchanged: 7 Yuya
  and 5 Highway Star scenarios give the same system calls, requests, motions and VAR_24 - 31 as the previous build).
- `tools/yuya_specials_acmd_test.py ... P220DEC yuya_motions.json` (46 ok: the neutral's hits never reflectable /
  absorbable, spa02's frames, damage, knockback and boxes), `tools/yuya_fx_test.py --bank --scripts --msc` (58 ok: the
  turn's geometry both facings, flat meshes, every print's XRot 90 / VAR_0 / VAR_1 or VAR_2): 0 failed.
  `tools/msc_stack_check.py`: 0 problems (yuya 2428 scripts, globals 101 as before; tico 395, 71 as before: no new
  state).
- Sm4shCommand round trip of the changed ACMD files (the body files are the same bytes as before): 961 / 961 scripts,
  141 hitboxes, none with negative shield damage.
- `port_check yuya` over the six packages in order, `--vanilla` Rosalina, `--rpx` d376fd4c: 0 errors, 61 warnings, 19
  notes (the same findings as before this package).

**Build** (after the effects package's chain; P220DEC is ASBR's decrypted data):

    python3 -I tools/yuya_motions.py --src P220DEC ...     (as before: the three release motions with them)
    python3 -I tools/yuya_acmd.py ...                       (as before: the release slots emptied, their cancels)
    python3 -I tools/yuya_specials_acmd.py --base BASE --out OUT --scale 1.15 --asbr P220DEC \
        --motions yuya_motions.json --table foot_table.txt
    python3 -I tools/yuya_fx.py bank PHASE1/fighter/yuya/effect/yuya ASBR/launch_eff/ecmn.xfbin OUT_EFFECT \
        P220DEC/4fgm01eff1.xfbin
    python3 -I tools/yuya_fx.py scripts --base OUT --out FX ...
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb

## Teams: the down special skips teammates

The user: in a team battle the Stand-off down special (the footprint runner) never targets, clings to or drains a
teammate (Team Attack on or off: whenever the fighter is on Yuya's team).

**Executable** (`tools/team_vars_cave.py`, `tools/exe_chain.py` step `team_vars` after `yuya_stats`): the read-only
variables TEAM_OF `0x0F000510 + target` (docs/position-variables.md "Team variables"): a fighter's TeamModule team id,
-1 when there is no fighter. In free-for-all every fighter's id differs (the player colour), in a team battle
teammates share it (the team colour), so "same number" is "same team". Where the id comes from (static reading of the
executable, not traced in game) is in the cave's docstring and docs/native-notes.md "Teams".

**Highway Star's MSC** (`weapons/tico.c`): `yy_slot_team(s)` = `(int)WorkModuleF(0, 0x0F000513 + s)` (SLOTn_TEAM);
`yy_fd_target()` (the runner's target, the only place a victim is chosen) skips every slot whose team equals Yuya's
(`yy_slot`'s) when Yuya's is 0 or more. The catch (`yy_fd_contact`, VAR_30 = that slot), the cling (`yy_fp_cling`,
follows VAR_30) and Yuya's drain (`yuya.c` `yy_drain`, VAR_30) only ever take that target, so a teammate is never
caught, clung to or drained. With only teammates left the runner has no target and runs on as it does with nobody
in the match (no lifetime: it ends as before, on a hit on Yuya, another special, the Stand turned on, his KO). The
other Stand-off specials' hits are ordinary hitboxes: the game's own team rules apply to them as to any attack.
`yuya.c` is unchanged.

**Needs** this executable (team_vars, sha1 e3b19926): an older one reads something else for these IDs (its
category-F table), so ship them together.

**Checks.**
- `tools/team_vars_test.py OUT IN` (unicorn on the executable's own code, a fake fighter table): 31 ok, 0 failures
  (free-for-all, teams, empty / not-live slots, KO'd, an article reading, last hit / this attack's hit, every other
  ID unchanged, writes dropped, deterministic and no byte written).
- `tools/yuya_msc_test.py ... --base` (the yuya_standoff_asbr build): 320 ok, 0 failed; new V teams scenarios: an ally
  nearer than the enemy (the enemy caught, VAR_30 its slot), Yuya on another team number, only allies left (no
  target: the same path as with nobody, mode 12 on, VAR_30 untouched), free-for-all (the nearest caught as before),
  Yuya's own team -1 (nothing filtered), the cling only follows VAR_30. W (Stand on unchanged): 12 scenarios the same.
- `tools/msc_stack_check.py`: 0 problems (tico 396 scripts, globals 71; yuya 2428, 101).

**In game, to check:** a 2v2 (Team Attack off, then on): Yuya's down special with his teammate nearer than the
enemies runs past the teammate to an enemy; while both enemies are KO'd (respawning) it runs on and catches no one,
not his teammate; free-for-all as before (the nearest caught).

## Drain HUD and gray health

The user: "increase the drain to its later values and use the drain effect that's used on the super meter for the %",
then "for gray health, add a much smaller +/- % hud indicator, color coded to match".

**The later drain values: none found, so the drain is unchanged (2.2.0's).** Patch 2.3.3 (2024-02-09) raised it with
no number anywhere we could read:
- Bandai Namco, https://www.bandainamcoent.com/news/jojos-bizarre-adventure-all-star-battle-r-patch-v2-3-3, Yuya, "I
  got you!": "Increased rate of Health drain from the activation of "Drain Nutrients" as a result of this skill
  hitting." (the same line for "Attack by following their scent!").
- jojowiki, https://jojowiki.com/ASBR/Yuya_Fungami (2.3.3): "Increased the effect of Drain Nutrience from this skill
  when it hits, resulting in the amount of health and Heart Heat drained increasing."
- The official Japanese notes, https://jojoasbr.bn-ent.net/products/ (Ver.2.3.3): 「喰い込んだぞッ！」
  "ヒットさせた際に発動する能力「『養分』を吸う」による、相手から体力を奪い続ける速度を早めました。" (faster, no figure).
- 2.2.0 (https://www.bandainamcoent.com/news/jojos-bizarre-adventure-all-star-battle-r-patch-v2-2-0) and 2.3.0
  (https://www.bandainamcoent.com/news/update-patch-version-23-details) have no drain line; the 2026-11-11 update
  (PC 2.3.4.0) is security only. jojowiki's Update_History (https://jojowiki.com/All-Star_Battle_R/Update_History)
  links the same notes.
The decrypted `4fgm01_constParam` is 2.2.0's (AbsorbLifeDamage / AbsorbLifeRecover 0.2 a tick); a 2.3.3 constParam
would give the new numbers. `yuya.c` says so above `yy_gr_delay`.

**Gray health** (`yuya.c` `yy_gray_frame`, ASBR's white health). What a tick heals (AbsorbLifeRecover 0.2 x 0.4 x 10 =
0.8%) is first gray: his % does not drop yet (`yy_gr`, never more than his %: at 0% he gets none). `yy_gr_delay()`
180 frames after the last tick (AbsorbRecoverDelay 90 ticks of 1/30 s, as 0cmn01's cureLifeDelayTime 90) it starts
coming back into his % at `yy_gr_rate()` 0.2% a frame. A hit loses what is left: his % going up, or any hit status
(`yy_hide_status`), and his KO. Units and patches: ASBR's skill tick is 1/30 s (2 Smash frames), health x 0.4 = Smash %.
2.2.0's AbsorbRecoverRate 0.1 (health a tick: 0.02% a frame) was Yuya's own slow rate; 2.3.3 ("Health regeneration
rate: Fixed White Damage regeneration rate being slower than other characters. (Applies common rules that other
characters follow.)", the Bandai Namco page above; JP "他のキャラクターに比べて、「白ダメージ」の回復速度が遅くなっていた点を
修正しました。") puts him on the common rule, 0cmn01_constParam cureLifeRecoverValue 1 (health a tick: 0.2% a frame).
That reading (the rate an absolute amount a tick, the common value the 2.3.3 one) is an inference from the param names;
the other common values (cureLifeRecoverRateVampire 0.3 etc.) are not used.

**The HUD values** (`yy_hud_frame`, Yuya's own VAR_16 - VAR_19, 0x0F000310 - 313, written only when they change):
VAR_16 the absorb effect's frame (0 none, 1 - 50: it starts on a tick, plays `yy_dh_len()` 50 frames, ASBR's 25 at
30 fps, and again at once when more ticks landed meanwhile), VAR_17 the victim's slot + 1 (VAR_30's), VAR_18 the
tick in tenths of a % while the effect plays (8), VAR_19 the gray in tenths (rounded up). VARs are cleared at his
set-up (KO); the HUD reads only these.

**The effect** (ASBR `data/ui/hud/btl_cmn_launch.xfbin`, `btl_absorption_hhg_01`: read only, with `tools/xfbin.py`).
Three ribbon planes (a, b, c: one curved strip each, x -196 - 243 scaled 1.447, about 9 tall; a mirrored top to
bottom, b 46 units above), texture `btl_spark00` (64 x 128 DXT5, a quarter flame), vertex colour (121, 111, 255)
with alpha fading at both ends, NUD blend 1 / 2 (additive). Material curves: U scale 3.5 (mirrored repeat: streaks
across the strip), V scale 2 and V offset -2 -> 1 eased over 20 frames (c from anm frame 0, b from 4, a from 5;
clamped): one flame, half the ribbon long, runs from the v = 1 end (the drained gauge's side) to v = 0 (the
absorber's). 25 anm frames (30 fps). `btl_absorption_life_01` is the same on the life gauges. It spans both gauges, so
on Smash's HUD it is drawn as one ribbon across the screen from the victim's damage percent to Yuya's (below).
`tools/yuya_drain_hud.py strip XFBIN OUT.png` renders the 25 frames (as ASBR draws them).
**At HUD size** (the only changes to the planes): each plane is drawn `PLANE_THICK` 2x as wide about its middle line
(the vertex and its partner across the strip, same v, u 0.5 off), so it reads on the panels; the ribbon's height
(the three planes' span, 0.138 of the length once widened) follows its length on screen, kept within 50 - 90
units.
**Colours from ASBR's data:** the effect's own (texture x vertex colour, additive). The gray "-X.X%": the
recoverable-health bar `btl_life_r` (material `life_recover`: `life_a` x `btl_life_bar` at its uv1 U 0.754 = the bar
texture's column 48, rows V 0.008 - 0.698), a gradient (238, 238, 238) -> (136, 135, 136) -> (180, 182, 180) top to
bottom. The victim's "+X.X%": the ribbon's brightest rendered colour (221, 168, 255) to its vertex colour (121, 111,
255). The glyphs' font (Inter Black Italic, as Lucario's HUD) and their dark outline are ours.

**The panel art** (`tools/yuya_drain_hud.py build SRC_DMG XFBIN OUT`):
- The ribbon `yydhribfx_mc` (a sprite: frame 1 none, 1 + k the whole ribbon at anm frame k = 1 - 25, blend 9): its
  source end (v = 1, the drained gauge's) at x 0, the absorber's at x 1000, its planes' middle at y 0, 100 tall.
- The span `yydhrib_mc`, in the panel sprites of the per-player-count layouts (1, 3, 4; not 2, the `dmg_emy*`
  layouts' small panels), at the top of the panel, alpha 0: frame 1 none, then one frame for every player count n = 2
  - 8 and every (victim panel v, Yuya's y), 168 in all: `span_frame(n, v, y)` = 2 + n(n-1)(n-2)/3 + v(n-1) + (y if y <
  v else y-1). Each places the ribbon from the victim's percent to Yuya's in the host panel's units: the host is the
  later panel of the two (max(v, y): drawn over every panel between), the positions are the root labels `dmg_2` -
  `dmg_8`'s panel places (translation only) plus each panel sprite's two-digit percent's centre (num_mc's `num_2`
  cells: panel 3 / 4 (23, 14), panel 1 (-19, 12)), the ribbon scaled to the distance (x) and to its height (y), and
  mirrored when Yuya is left of the victim (written with flags 0x2F, which the game does not decode: fixed to 0x3F,
  "Visual fixes" below). Frame 1 keeps the ribbon (blank) too, so it is one
  instance whatever frame the span is on. `tools/yuya_drain_hud.py check OUT` follows every span frame through the
  root layouts' real matrices: both ends on the two percents' centres (168 spans, worst 0.0001 units).
- `yydh_mc` in every panel sprite (1 - 4), alpha 0, at num_mc's origin: `yydhnum_mc`, seven glyph clips `yydhg0_mc` -
  `yydhg6_mc` (frame 1 none, 2 - 15 gray "0" - "9" . - + %, 16 - 29 the same purple), 30 units tall (the percent's
  digits about 70), right end at the two-digit percent's "%", bottom 2 above its cells (unchanged).
- One new texture (slot len(texlist), BC3 1024 x 1024, id 0x2800FE35): the 25 ribbon cells (480 x 68, the render's
  box 682 x 106 units) and the 28 glyphs. It is additive over the installed dmg folder, so it must be built over the
  user's (the trait badge, Greninja's, Cementoss's, Mewtwo's and Lucario's HUDs in it); none is shipped (the package
  carries the builder). It refuses a dmg.flx that already has any of its clips.

**Executable** (`tools/yuya_drain_hud_cave.py` / `.c`, `tools/exe_chain.py` step `yuya_drain_hud` after
`team_vars`, region `yuya_drain_hud` 0x04C36000 - 0x04C37000): the damage panel's update chain mewtwo ->
`yd_panel_hook` -> lucario -> cementoss -> greninja -> trait badge -> game. For every panel whose fighter is Yuya now
(kind 0x4A) it reads VAR_16 - VAR_19 (WorkModule get_float, as the MSC does), finds the victim's panel (the fighter
table [[0x1035184C]]'s entry VAR_17 - 1: its WorkModule matched to a panel's fighter entry's forms) and sets each
panel's clips: on the later of the two panels (the host) `yydhrib_mc` goes to `yd_span_frame(n, victim, Yuya)` and its
`yydhribfx_mc` to 1 + k (k = (VAR_16 + 1) / 2), both stopped; every other panel's span frame 1 and ribbon frame 1,
alpha 0. n, the player count, is the fighter manager's entry count ([[0x102F7024] + 0x18], 2 - 8); panel slot i is
the layout's panel `dmg_(i+1)` (version 2; both wrong, version 3 reads the game's layout and ordinals: "Visual fixes"). The victim's panel gets "+0.8%" (fading over the effect's last 10 frames), Yuya's his
"-X.X%" while he has gray. Alpha follows the panel's fade. Its only writable data are the atoms and per-slot tables
(.bss, inside the rollback snapshot's range); the HUD state is the MSC's. Words written: the region (header version 2)
and Mewtwo's header word 0x04C10008 (the update he chains); the panel word stays Mewtwo's hook. Only the flx calls
the other HUDs use (intern, find, visible, goto, colour): no position is set at run time, the placement is all in the
span's frames.

**Previews** (`tools/yuya_drain_hud_preview.py`): each frame from the real MSC in `yuya_msc_test.py`'s interpreter,
the real cave in unicorn on its values, and the panels drawn by `tools/flx_render.py` from a dmg built with
`--preview` over the unmodified Smash 4 dmg (the real dmg.flx art; run-time textures, e.g. portraits, grey boxes).
Scenarios 1 - 5 as before (1v1 full drain, hit mid-recovery, Stand on, four players P1 -> P3, a 3-digit victim), 6
four players with Yuya P4 draining P1 (three panels away), 7 1v1 with Yuya left of his victim, 8 eight players (Yuya
P3 draining P8); 1 and 6 also one tick close up (3x zoom, 6x slow motion), every scenario a still mid-tick.

**Approximations / unverified in game.** The victim's panel is found through the fighter table entry the MSC uses
(VAR_30) matched by WorkModule. The ribbon's places come from the game's per-player-count layouts (root labels
`dmg_2` - `dmg_8`): they assume panel slot i is panel `dmg_(i+1)` and that the layout's player count is the fighter
manager's entry count; a mode with other panel places (`dmg_emy*`: no span clip, no ribbon; stadium, `dmg_rest`,
`dmg_fgr_*`: one-fighter modes, the n-player places) would misplace it. Two Yuyas whose ribbons share a host panel show
one (the later Yuya's). The planes' doubled width and the ribbon's height range are ours (for HUD size); the glyph sizes
and place are ours; the gray rate's reading (above).

**Checks.**
- `tools/yuya_msc_test.py ... --base` (the merged cbae605 sources): 333 ok, 0 failed (the MSC is unchanged by the
  ribbon: yuya.mscsb bbbdc329, tico.mscsb f668bf4e). New U checks: gray +0.8 a tick
  with no heal, nothing back for 180 frames, then 0.2% a frame, all of it back, lost on a hit (% up), a hit status, his
  KO, capped at his % (and at a low %), each tick restarting the delay; the HUD values on a tick (1, 3, 8, 8), the
  effect's 50 frames and its replay, played out once when the drain ends, nothing written while there is nothing to
  show. W (Stand on unchanged): the same.
- `tools/msc_stack_check.py`: yuya.mscsb 0 of 2438 scripts, globals 107 of 128 (tico unchanged: yuya_teams').
- `tools/yuya_drain_hud_cave_test.py OUT IN`: 41 ok, 0 failures (the chain, the header, a rebuild the same, nothing else
  changed, no relocation; `yd_span_frame` against the builder's order for all 168 (n, victim, Yuya); the panel: the
  ribbon on the host panel at the span frame and 1 + k, both ways round and three panels apart, 6 / 8 / 12 / 1 entries
  (players 6, 8, 8, 2), a victim past the player count, the glyphs, the fade, stale victims cleared, not-live /
  out-of-range / own slot, other panels' span frame 1 and alpha 0, state 2 untouched, the clips stopped).
- `tools/yuya_drain_hud.py check`: the built dmg's 168 spans end on both percents' centres (worst 0.0001 units);
  `tools/flx.py check`: dmg.flx and texlist.lst round-trip byte for byte.
- `tools/exe_chain.py`: every step's hash as before (yuya_stats d376fd4c, team_vars e3b19926), yuya_drain_hud
  86e4a2a9 (Cemu RPXHash 0fb34c25). `tools/rollback/check_gameplay_sites.py`: 0 of 3597 sites differ;
  `check_loaded_words.py`: 0 ERROR; `rpx_reloc_at.py` over the panel word and the hook: exit 0 on the vanilla v288,
  be400445 and the new executable.
- `tools/port_check.py` over the full install (phase 1 ... yuya_standoff_asbr, the combined yuya_teams_drain): 0
  errors (the same 61 warnings as yuya_teams' install).

**Build.**

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/exe_chain.py c5f30431.rpx cross_f.rpx
    python3 -I tools/yuya_drain_hud.py build <installed data/ui/info/dmg> <ASBR btl_cmn_launch.xfbin> dmg_out
    python3 -I tools/yuya_drain_hud.py check dmg_out

## Training reset (crash report: Reset in Training Mode with the Stand on)

**The report.** Training Mode, Stand on, Reset: the game crashed. Cemu's log (exe 86e4a2a9, RPX hash 0fb34c25): 40
lines `GX2RSetAttributeBuffer(): Offset exceeds buffer size`, five a frame for 8 frames, then nothing (no crash log:
Cemu itself died, as in docs/rollback-netplay.md's case). The game's only caller is NU's attribute-buffer setter
`0x036F3CE4`, which binds a model polygon's vertex streams: something is drawn from a buffer too small for it. Past cases
of the same line: an effect from a bank not loaded (Hero's Whack), heap corruption (Supamario's eft sizing, Sephiroth's
joint overrides, an article hitbox Part past its groups: docs/ultimate-port-guide.md's catalogue).

**What the reset does, read in the executable (vanilla v288; not run in game).**
- Highway Star is **not removed**. The reset's per-fighter step (`0x02FB7960` -> `0x02E48080`) removes only the
  articles whose kind flags (u16 table `0x1018A970`) have bit 0x80 (ArticleModule vt +0x3C(4) -> `0x02C0283C`);
  Luma's are 0x1C4C (26 of 388 kinds have the bit), and weapon kind 0x1AB copies tico's. So he keeps his MSC globals
  (`yy_slot`, `yy_fx_vis`, `yy_fx_t`, the footprint state).
- Object set-up (`0x02BF57B0`) removes no articles (ArticleModule vt +0x24 is `blr`) and its EffectModule reset kills no
  effects; it does run acmd_ext_cave's `hk_wmreset`, so **if** the reset sets Yuya up again his VARs (VAR_24 - 31:
  Stand on, the claim, the shared values) read 0. Whether it does is not settled (docs/hot-reload-research.md section
  4 reads the fighters as reset in place).
- The game's clear-all (`0x02FB3498`, every cave's `*_clear` chained on it) kills every effect: the aura goes.
- The bank 0x34A is released only at the fighter's teardown (`0x02E13A54`), which the reset doesn't reach.

**Replayed** (`tools/yuya_msc_test.py` RS, both ways: Yuya's VARs forgotten / kept): no second Highway Star, he keeps
his Yuya, reads no slot past 0 - 7, asks only bank 0x34A's effects 0x00 - 0x2F (the .efc's 48), is put at Yuya's new
place. VARs forgotten: hidden, the off flash, the aura killed; the Stand on again brings the on flash and a new aura.
Nothing in the MSC draws, removes or asks anything the crash could come from. **One gap (not the crash):** with the
VARs kept, the clear-all kills the aura and nothing tells Highway Star (`yy_fx_vis` stays 1), so it is missing until
its renewal (up to 0x190 frames). Fixed in "Visual fixes" below: Highway Star asks the effect system whether his
aura's handle is still live (EffectModule 0x1A, is_exist) and makes it again the next frame.

The vl build (`yy_vl`: category 4 reads on Highway Star's WorkModule) postdates the crashing build. Its reads are
fixed fields of group 17 (no index from game state), and an article kept through the reset keeps its WorkModule, so
it adds nothing here.

**Not pinned down from code.** Five streams a frame fit five polygons drawn at once that are not drawn before the
reset: Highway Star's five one-triangle VIS meshes (Luma's eye / mouth slots), the footmark (3) and sole (2) prints
together, or the aura (2) with a footmark (3). Native Luma code asking an effect of Rosalina's bank 0x327 (not loaded),
drawn only because Highway Star is visible in Stand on, also fits.

**Diagnostic build** (`tools/diag_yuya_reset_cave.py`, test `tools/diag_yuya_reset_test.py`: 0 failed; not in the
chain): the release executable with OSReport lines `S4YR ...` (cave 0x04C37000 - 0x04C38000, the text grown to it):
`gx2` every bad offset in NU's setter (offset, the buffer's size, the buffer, stream / stride, three return
addresses: who draws it), `req` / `made` / `kill` for banks 0x34A / 0x327 and any request to a bank not registered (with
who asked), `rst` the training restart step. `--sizes NUD...` lists the vertex buffer size of each of our polygons
(Highway Star's model, the aura, the prints), so a `gx2` line's size names the polygon or rules ours out. Checks on it:
check_gameplay_sites 0 differ (the `made` hook sits past the rollback patches' `0x032F0250`), check_loaded_words 0
ERROR, rpx_reloc_at 0 on every hook.

### Two more crashes: the Stand off, and the down special latched (report 2026-12-19)

The user, on the release exe (Cemu RPX hash 35aea223, exe chain d0e095e6): Training, **Stand off**, Reset: the same
`GX2RSetAttributeBuffer(): Offset exceeds buffer size`, five a frame for about 8 frames, then Cemu stops with **Luma's
moving sound looping**. And: "Down special also seems to cause a crash if attached to an opponent then reset is
pressed" (Stand-off down special, mode 13: the footprints clinging and draining).

**Read in the executable (static, v288 and the current exe; not run).**
- The line's only caller is still NU's attribute-buffer setter `0x036F3CE0` (bl at `0x036F3DA4`): a **model draw**.
  The HUD and the effect library bind their streams with GX2SetAttribBuffer directly, so a 2D layout or an eft
  particle can't print it; an effect *model* (our prints, the aura's shells) or a fighter / article model can.
- The reset: the training restart step `0x02FBA350`; the battle sequence's restart virtual `0x02FF5E7C` -> the
  clear-all `0x02FB3498` -> the effect manager's kill-all `0x032EE7F8` (every live record reset). `0x02FB7960` is the
  post-entry release, not the reset. Highway Star is still not removed (above), and with the Stand off he is hidden.
- Luma's sound looping means a SoundModule request of Rosalina's rows (0x4A4 / 0x4A5) still being renewed, or a loop
  never stopped, after the game stopped drawing frames: it names Highway Star's (Luma's) SoundModule, not the cause.
- Nothing pins the draw: no path from the reset into our MSC draws a model, and the MSC replays below show nothing bad.

**Replayed** (`tools/yuya_msc_test.py` RS2, Yuya's VARs wiped / kept / no status change at all):
- Stand-off reset: Highway Star hidden, no effect asked, no move (op 0x17) on a handle the clear-all killed, every
  slot read in 0 - 7, his slot kept, his hidden place moved with Yuya; the Stand on again brings the flash and the
  aura.
- Down special clinging (mode 13) at the reset: the footprints end, the victim's slot is no longer read as live.
- The drain at the reset, three ways. **A gap found and fixed:** with Yuya's VARs kept, the reset's entry status
  (0x14F) didn't end the footprint modes, so the drain went on into the new life (ticks on the victim, gray health,
  HS on the victim). `yuya.c` `yy_specials_shift` now ends the modes on the entry status as on a KO
  (`yy_mode_reset`). With no status change at all (only the place moved) the drain goes on from 0 %, which is what a
  reset that doesn't restart Yuya would give; whether the game restarts him is not settled.

**Diagnostic build, second** (`tools/diag_yuya_reset2_cave.py`, test `tools/diag_yuya_reset2_test.py`: 0 failed, 47
ok; TEMPORARY, not in the chain): the release exe with OSReport lines `S4YR2 <tag> ...` (cave 0x04C3D000 -
0x04C3F000). Lines: `gx2` / `gxc` (the bad offset, the buffer, ten return addresses: who draws), `req` / `made` /
`kill` (banks 0x34A / 0x327 / unregistered), `rst` / `rsv` (the reset steps), `yv` / `yw` / `yp` (every fighter's
Stand / hidden / claim / footprint mode / victim, motion, drain HUD, gray health, status and place at the reset),
`mot` (Highway Star's motion changes: a 0x3D is a status start), `snd` (Luma's sound requests and who made them),
`free` (resources released after a reset), `kal` (the kill-all), `fst` (status changes after a reset), and `col`
(an effect's colour set by handle at `0x0334C938`: for Highway Star's magenta glow, below; it turned out not to be a
colour change: "Highway Star's magenta glow and cut-short hitboxes"). Built on cross_f.rpx
d0e095e6: Cemu hash **0dee0638**, SHA-1 c3ed256c0abfa0cc2c6e0a145079c4f4a5ba6784. rpx_reloc_at 0 on v288,
be400445 and the release exe; check_gameplay_sites 0 of 3631 differ; check_loaded_words 0 ERROR.

    python3 tools/rpx_patch.py cross_f.rpx OUT.rpx $(python3 tools/diag_yuya_reset2_cave.py --rpx cross_f.rpx)
    python3 tools/diag_yuya_reset2_test.py OUT.rpx cross_f.rpx

**To do with it:** back up the release cross_f.rpx (hash 35aea223), put the diagnostic one in its place, reproduce
both crashes (Stand off, then the down special latched), send Cemu's log.txt, then put the release exe back.

## Visual fixes (the aura, the Stand on / off flashes, the drain HUD ribbon)

The user: "Highway Star's aura is upside down", "The stand summoning/off effect looks nothing like the real thing",
"the drain effect on the hud also seems to not connect Yuya's % to the opponent % visually".

**The aura (upside down).** The cause: `tico.c` yy_fx_aura asked joint 0x7D2. A weapon's MSC joint id is 0x7D0 + its
jtb entry, and Highway Star's jtb is the identity (u16 14, entries 0 - 13), so 0x7D2 is bone 2, **HipN**, not RotN
(0x7D1; ACMD's hitboxes use the same numbering: the "2000 + entry + 1" they were written with was the 1219f bug). HipN's +Y in Wait1 is (-0.67, -0.74,
0.06): down and back, so the shell hung upside down and its flames ran down; RotN's is (-0.64, 0.75, -0.17), within
about 12 degrees of the torso. ASBR's aura follows the Stand's t0, whose Smash bone is RotN (source 4hws01t0, frame
change C = q(0.5, 0.5, 0.5, 0.5): a t0 point p is 0.1 C^T p in RotN's frame, C^T (x, y, z) -> (y, z, x)). The first
build also left out the rig's mesh bone (skin00 / skin01 at z -80 under trall), used the skeleton's A matrix where
t0's frame change applies, and drew both shells with one UV scale. Now (`tools/yuya_fx.py` aura_place /
aura_uv_trans): the mesh bone's -80, the loop's trall (0, 0, -50) at 0.6, Highway Star's standAuraScale 0.8
(4hws01_constParam), C^T, each shell's own aura04 scale (inner 2 x 0.5, outer 3 x 0.5) and mask scale (2 x 1, 3 x 1),
ASBR's uv x s + o written through Smash's effect UV (U = (u + t.x) s.x, V = 1 - s.y (1 - (v + t.y))). The ASBR-data
render of the loop at bind (t0 at (0, 1, 102.5) cm) runs from the ground to about y 21, as ours on RotN does.

**Training's Reset with the Stand on (the gap in "Training reset" above).** If the reset keeps Yuya's VARs, the
game's clear-all kills every effect (the effect manager's kill-all 0x032EE7F8: every record with a live handle word
-> 0x0334D568 -> the record reset 0x0334CDB4, which zeroes the handle word) while Highway Star stays shown
(`yy_fx_vis` 1). yy_vis now asks every shown frame whether the aura still exists: `EffectModule(0x1A, handle)` is the
effect system's is_exist (MSC case 0x02C2E64C -> EffectModule vt +0x15C 0x02C2C144 -> 0x0334C78C -> 0x032F0744: the
handle's record, its index in the top byte, still holds that handle), the handle being `EffectModule(0x30)` read
right after the request (vt +0x2FC: the module's +0x14, which the following request vt +0x64 sets to the manager's
new handle). Gone: the aura is made again at once (no flash: a flash every time the effect system drops it would
read wrong); otherwise the 0x190-frame renewal as before. Deterministic: effects are simulated state (a rollback
restores them with the rest), the query only reads. If the request itself fails (handle 0: is_exist 0) it is asked
again every shown frame (a kill and a request of one effect: no other effect). One global (`yy_fx_h`, 72 of 128).

**The Stand on / off flashes.** What ASBR plays: `ecmn_stand_start00` / `ecmn_stand_end00` (launch_eff/ecmn.xfbin),
five particle records each (ring `bd_hitsimblering20f_00` / `10f_00`, glow `bd_add_particle00`, shock `shock00`, the
flame billboard on `stand_aura02`, the black lines `line00`) plus a distortion disc (`ptcl_hitsimble07`). The first
build sized every piece by eye (ring 11, glow 5 ... units), drew the scrolled textures still and the flame as a ring.
Rebuilt from the data (`tools/yuya_fx.py` "the flashes"):
- size: every one of ecmn's 125 billboards has header field 50 (0x32): read as a half size in cm, a 1 m quad
  (ASBR's distortion disc mesh is +-51.5 cm), so a billboard's base is 10 units x standAuraScale 0.8 = `BILL` 8, times
  the record's scale keys (+0x58 / +0x70 / +0x7C, the middle key's time +0x6C 0.5) at the call's size;
- the UV tracks (the billboard's 2nd / 3rd of 14 tracks, a sample every 2 ASBR frames): ring20f V 0 -> -0.75 over its
  11 samples, ring10f -0.75 -> -0.267 over 6, shock00 V offset 0 -> 0.8 and V scale 1 -> 4 over 7. eft emitters here
  have no texture animation, so a scrolled piece is `SLICES` 3 emitters one after another (emit_start / end_frame),
  each baked at its slice's middle UV with the keys of its part of the life;
- the flame: `stand_aura02` (bd_stand_aura00 / 01's flame mask) in polar form, 3 repeats, V mapped (0.44, 0.25), x
  aura04's brightness; 4 flames on, 5 off. The lines: 50 streaks, base (8, 8);
- colours: the records' three RGBA keys (+0x8C / +0x9C / +0xAC) as the emitter's colour keys; lives u16 +0x28 x 2.
`tools/yuya_fx_preview.py flash` renders the first build, the rebuild and an ASBR reference drawn from the same data
(continuous scroll, cut at the life) side by side; the rebuild matches the reference but for the stepped scroll.

**The drain HUD ribbon (it did not join the two percents).** Two causes:
- The mirrored span frames (Yuya left of his victim) had transform flags 0x2F. The game's flx2 decoder
  (0x034024A8) switches on the whole flag byte and decodes only 0x03 / 0x07 / 0x0F / 0x13 / 0x17 / 0x1F / 0x33 /
  0x37 / 0x3F; any other stores x / y alone (clip +0xD8 / +0xDC) and leaves the matrix (+0x44) as it was: identity
  at the host panel's origin when created. That is the purple streak right of the other fighter's % in the user's
  frame. A mirror is now 0x3F with angles A 0, B 0x8000 (m0 = sx cos B, m1 = -sx sin B, m2 = sy sin A, m3 = sy cos A;
  `yuya_drain_hud.py` mirror). `flx.Transform.game_matrix` decodes as the game does (used by the builder's check and
  `flx_render`), `flx.py check` and port_check U9 report any other flags (the old art: 84 placements; the vanilla UI:
  none in 48 movies).
- The cave (version 2) took the player count from the fighter manager (2 in a 1v1: `dmg_2`'s places) and slot i as
  panel i. The panel's root label is `dmg_[P+0xA0]` (chooser 0x0265F904: mode W32(P+0x186C8) 2 - 8 the `dmg_emy*` /
  `dmg_fgr_*` layouts; modes 0, 1, > 8 by sub W32(P+0x186CC): 0xC stadium or `dmg_n`, 0xF stadium, 6 `dmg_rest`, else
  `dmg_[P+0xA0]`); a 1v1 in a normal Smash is `dmg_4` (the user's frame: the two panels at `dmg_4`'s x 330 / 750). Panels
  go to the non-empty slots in order (0x0265FD28: slot+8 != 2 gets the next ordinal k, panel `dmg_(k+1)`). Version 3
  (`tools/yuya_drain_hud_cave.c`): n = W32(P+0xA0) (no ribbon unless 2 - 8, mode not 2 - 8, sub not 6 / 0xF), each
  slot's ordinal in `yd_panel_of` (.bss), the span frame `yd_span_frame(n, victim's ordinal, Yuya's)`, drawn only when
  both ordinals are under n. The art's 168 frames are unchanged in meaning (n = 2 - 8).

**Still approximated.** The billboard size reading (50 = half size in cm: inferred, the same in all 125; the glow,
6 -> 10 x 8 = 48 - 80 units, is the piece it matters most for), the colour keys' middle time (50 %; not found in the
record: +0x88 / +0xBC undecoded), the scroll in three steps, the flame record type's other fields; the distortion is
left out (the bank has no refraction shader). The aura's falloff05 ramp and glare (the gain stand-in) as before. Not
traced in game: whether the HUD's sub 0xC with its flag set (`dmg_n`) ever reaches a 1v1.

**Checks.**
- `tools/yuya_fx_test.py`: 37 pure ok; `--bank --msc`: 0 failed (the aura on 2001 RotN, its handle kept, asked alive
  each shown frame, made again the frame after the clear-all with no flash, renewed at 400).
- `tools/yuya_msc_test.py ... --vl` (the merged vl and Training reset build): 346 ok, 0 failed; RS: with Yuya's VARs
  kept the aura is made again the frame after the reset, then only at its renewal (frame 400).
- `tools/msc_stack_check.py`: tico.mscsb 0 of 397 scripts, globals 72 of 128; yuya.mscsb 0 of 2438 (unchanged,
  e5fc4e18).
- ptcl validate clean, no shader added; `effect_ref_check`: no ERROR of ours (R11 0x15122004 is Rosalina's vanilla
  pair, as above).
- `tools/yuya_drain_hud_cave_test.py`: 54 ok, 0 failures (version 3: the ordinals with an empty slot, far and dmg_8
  spans, the 1v1 in dmg_4, layout counts 12 / 1 / 0 and the special modes / subs with no ribbon).
- `tools/yuya_drain_hud.py check`: 168 spans through the game's decoding, worst 0.0001 units; `flx.py check`: 0
  mismatches / bad transforms (the earlier art: 84 bad).
- `tools/exe_chain.py`: every earlier step's hash unchanged, yuya_drain_hud 43597cd2 (Cemu RPXHash cd9931eb);
  check_gameplay_sites 0 of 3597 differ, check_loaded_words 0 ERROR, rpx_reloc_at exit 0 on vanilla v288, be400445
  and the new executable; only the region's words changed, its .bss ends 0x04C36EE0 (inside the snapshot range).
- `tools/port_check.py` over phase 1 ... yuya_vl_params, this package and the HUD art: 0 errors, 61 warnings (as
  before), U9 clean.

**Previews.** `tools/yuya_fx_preview.py aura NEW_EFFECT_DIR OLD_EFFECT_DIR ECMN TICO_VBN TICO_MAIN_PAC OUT` (the aura
on his poses and at bind, ours next to the first build), `tools/yuya_fx_preview.py flash NEW_PTCL OLD_PTCL ECMN OUT`
(first build / rebuild / ASBR data), `tools/yuya_drain_hud_preview.py` (scenarios 1, 4, 7, 8: 1v1 both ways round,
4 and 8 players, with the version-3 cave and `dmg_4` for a 1v1).

**Build.**

    python3 -I tools/yuya_fx.py bank PHASE1/fighter/yuya/effect/yuya ASBR/launch_eff/ecmn.xfbin OUT/fighter/yuya/effect/yuya
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 tools/exe_chain.py c5f30431.rpx cross_f.rpx
    python3 -I tools/yuya_drain_hud.py build <the dmg before the drain HUD> <ASBR btl_cmn_launch.xfbin> dmg_out
    python3 -I tools/yuya_drain_hud.py check dmg_out

The package holds the executable, tico.mscsb, the ptcl and model/EffYuyaStandAura (the .efc and the foot models are
unchanged); the HUD art, built over the user's dmg, ships on its own.

## Bug 1216 gameplay fixes

The user's in-game reports (G1 - G9). Package `yuya_p13/gameplay` (install after `yuya_vl_params`): `yuya.mscsb`,
`tico.mscsb`, body and tico `game.bin` (the chain's knockback test), `fighter_param_vl_yuya.bin` (group 17 fields 35 /
37). The MSC is built on the vl merge (1df2fbe): the moved values still read the vl file.

**G1 neutral special (Stand on) throws with the forward throw; G7 the dash attack has no follow-up on a hit: not done
here (done since: "Bug 1216: the follow-ups and the glide back").**
Both need a motion the game has no slot for: the command grab's spa_08_hit (PL_ANM_SPA_S_14, ME_DAMAGE_SET_DIRECT at
anm 8, 24, 36, 48, 69; Yuya's and Highway Star's) and the dash attack's spa_09_hit (PL_ANM_SPA_S_16). New motion
slots are motion-table kinds (extra_kinds.json "motions" + kind_expand: an executable change), or an unused kept slot
of Rosalina's / Luma's repurposed with a `tools/yuya_motions.py` conversion. The command grab keeps ThrowF 0x78
(`yy_cmd_throw_pick`), the dash attack its single hit.

**G2 up special (Stand on and off): Highway Star's motion and travel "extremely slow".**
- Cause: phase 4 stretched the flight motion's hit frames over the whole flight (rate 17 / n Stand on, 23 / n Stand
  off: 0.24 - 0.6), and its speeds were ASBR's L speeds over the M distance (Stand on 1 - 2, Stand off 0.5 - 1.5 a
  frame x his size).
- Now: the flight motion plays at rate 1 from its hit frame (Stand on D02SpecialHi / HsSpecialAirHi from 27; Stand off
  HsOffSpecialHi from 34), stands on its last hit frame (`yy_tv_hold_f()` 43: the 26% hit live until FRAME 44;
  `yy_tvo_hold_f()` 57: after SPA_04's third hit) while he flies, plays on at rate 1 at its end / ledge (`yy_tv_pose`).
  Speeds: Stand on 1.5 (uncharged, ASBR SPA_S_11's M FWDVELOCITY 30 cm a tick: 33 units in 22 frames, its anm 13 -
  24) to 3 (full charge, 139.3 in 46 frames), vl group 17 fields 35 / 37; Stand off 1 (SPA_04's M 20 cm a tick: the
  uncharged 23.5 in 23.5 frames) to 2, `yy_tvo_speed_l()` / `_h()` (were inline 0.5 / 1.5). The full-charge values
  are stand-ins (ASBR's moves don't charge).

**G3 the footprint attacks don't move (down special: no jump).**
- Side (Stand off, mode 11): the stomps now walk from in front of Yuya (`yy_fs_from()` 6.4 x his size: Highway Star's
  own place, ASBR's STAND_MODE preset (40, 50) cm) to their place, reached on the last stomp's frame
  (`yy_fs_path_end()` 25: attackairb hits 9 / 13 / 17 / 21 / 25), on the ground under their way (a step down 6 / up 3),
  on the line between off the floor's end. ASBR's spa02 bullet stands where it is spawned: the walk is the user's ask.
- Down (mode 12): the leap was there but showed nothing (prints only on the ground) and was aimed once (ASBR's
  InductiveNoUpdate) at 17.5 x his size. Now its prints go on in the air (`yy_fd_trail_step`), the leap is aimed at the
  target's spine every frame (`yy_fd_aim`; a target that jumps or stands on a platform is reached) and lasts while the
  target is out of reach, `yy_fd_leap_max()` frames at least and `yy_fd_leap_far()` 40 at most (50 x his size at
  1.25), then the drop. Once its aim point is within two frames' way or passed sideways (an intangible target) the
  aiming stops (`yy_fd_lk`). The per-frame aim is ours (ASBR's is aimed once).

**G4 the drain heals only 1%.** `DamageModule(9, -x)` is deferred: v288 0x02C22E94 adds it to the damage entry's
pending (+0xC4), the update 0x02C220EC applies it (0x02C215C8: entry +0 += it, clamped) and clears it, and returns
early on byte +0xF2; it runs from 0x02E411EC only under its conditions (0x02E41358). So `DamageModuleF(0)` reads the
old % the frame the heal was asked, and `yy_gray_frame` took `d - r` (his % less the heal asked) as the % seen: the
next frame's real % looked like a hit and dropped the gray health. Now the observed % is kept as is (`yy_gr_dmg =
d`): a heal that lands one to three frames late still gives all 7.6 back (tests U). Not checked in game whether the
update can skip several frames.

**G5 neutral special (Stand off) charged appears farther away.** The charge's extra distance was added from frame 0.
Now it is covered while the footprints kick: none on the first hit's frame, all of it on the last's
(`yy_fn_path_from()` / `_to()`: attack12 / attack100 20 - 36, attack13 28 - 44), so a charged release starts where an
uncharged one does and travels farther (faster) in the same frames.

**G6 up special (Stand on): the hitbox is live while it charges.** Highway Star's pair follows Yuya's frame at rate 1
a frame ahead; with Yuya's pose held on 25 (the charge) he reached FRAME 26 (the 26% hit, tico game specialhi /
hsspecialairhi). Now his pair never passes `yy_hi_pre_last()` 25 before the launch (`yy_pre_cap` / `yy_pre_clamp`:
frame capped, rate 0); the launch puts him on 27.

**G8 Stand Rush blocks most of Yuya's moves.** `yy_rush_free()` 0 blocked eight transition groups (specials, item
throws, attacks, aerials, catch...). Now 0 (default) blocks only the specials (0x1F000000 / 0x1F00000A: each needs
Highway Star); 2 is the old move-only set; 1 anything.

### The cancel chain (G9)

docs/yuya-moveset-plan.md "Cancel chain", Stand on and off: **jab > tilt > smash attack (no charge) > special.**

| From (status) | Into | Not into |
|---|---|---|
| jab 0x25; Stand-off dash attack 0x27 (single jab: the rapid jab 0x26 is gone, "Single jab" below) | tilt, smash, special | jab |
| tilt 0x28 - 0x2A | smash, special | tilt |
| smash 0x2B - 0x33 (start, hold, attack) | special | tilt, smash |
| special 0x152 - 0x155 | nothing | |
| aerial 0x34 | special | aerial, tilt, smash |

- **Opens** on a hit or a shield hit, from the hit's frame (since 1219n read by one reader, `yy_hit_kinds()`: Yuya's
  `AttackModule(0x2726, 2)` hurtbox / `(0x2726, 4)` shield, Highway Star's the same through VAR_26 + 256 / + 512;
  "Autocombo, shield chains, Mario's jab, the dash" below; before: `AttackModule(0x2726, 6)`, latched for the move;
  Highway Star's: his `yy_chain_report` adds 1 to Yuya's VAR_26, 2 -> 3 / 6 -> 7, while Yuya's VAR_26 says he has
  claimed it). A whiff never opens it. The cancel is a status request (`func_16`) on the first frame the game runs
  Yuya's status (`global3` 0: not in hitlag).
- **Any direction; steps can be skipped; forward only** (no step twice). Several pressed at once: the highest step
  (special S / Hi / Lw / N, as the game's own order; then side / up / down smash; then up / down / forward tilt). In
  Stand Rush no special (G8's rule). In the air only the specials.
- **Chained normals** (a tilt or smash reached through the chain): knockback x `yy_chain_kb()` 0.6, base and growth
  alike, through one value: Yuya's VAR_20 (0x0F000314) = 0.6 on a chained normal (0 otherwise), Highway Star's copy
  his VAR_3 (0x0F000303). Each tilt / smash game script (body attacks3 / attackhi3 / attacklw3 / attacks4 / attacks4hi
  / attacks4lw / attackhi4 / attacklw4; Highway Star's of the same names) starts with
  `Float_Var_Compare(VAR, 5 (>), 0) True{ SET_FLOAT(Value=VAR, Variable=REACTION_MUL) } Else{ SET_FLOAT(1,
  REACTION_MUL) }` (`tools/yuya_chain_acmd.py`; REACTION_MUL 0x0F0003FB, power_mul v1; SET_FLOAT's Value takes a
  variable, acmd_vars v1: nothing new in the executable or ACMD). Yuya's MSC puts REACTION_MUL back to 1 on every
  status change, Highway Star's on every new paired motion. Set-knockback hitboxes are not scaled. A script can be
  given its own value by writing a number in place of the VAR. Chained specials keep their full knockback.
- **A chained smash doesn't charge:** its hold status (0x2C / 0x2F / 0x32) asks its attack at once.
- VAR_23 (0x0F000317): the move's step (1 jab, 2 tilt, 3 smash, 4 special, 5 aerial) + 8 hit + 16 chained + 32 x the
  step asked.

**Buffering.** The input is the game's command flags (`global24`: tilts 0x2 / 0x4 / 0x8, smashes 0x10 / 0x20 / 0x40,
specials 0x1000 - 0x8000). Each new press is kept in Yuya's own VARs (VAR_21 the press, VAR_22 the frames left + 64 x
the last frame's flags; fighter VARs, so rollback restores them) for `yy_chain_buf()` = 10 frames, Smash's own buffer
window (docs/native-notes.md "The input buffer"): its own frame and the 9 after. The frames count only while the
game runs his status, so hitlag doesn't age it. A press made in the move's startup, its active frames before the hit,
or hitlag fires on the chain's first open frame; a press older than the buffer is dropped; a whiff does nothing; a
press made with the chain open acts on its own frame (no delay). **Direction: the press's** (as Smash's own buffer:
the command flag's category, so its direction, is fixed when it is pressed; the stick at fire time is not read again).

**Open.** Whether the Stand toggle or Stand Rush are chain steps; whether the dash attack and grabs take part (now
they don't: the Stand-on dash attack 0x27 and grabs neither open nor end a chain; since the single jab the Stand-off
dash attack, a copy of jab 1, is a jab step). The chain bypasses each move's transition terms
(it's a cancel), except Stand Rush's specials. Highway Star's `AttackModule(0x2726, 6)` (a weapon's AttackModule) is
assumed to answer as a fighter's.

**Constants.** Changed vl values: group 17 field 35 1 -> 1.5, field 37 2 -> 3. New `yy_*()`: tico.c `yy_hi_pre_last`
25, `yy_tv_hold_f` 43, `yy_tvo_hold_f` 57, `yy_tvo_speed_l` 1, `yy_tvo_speed_h` 2, `yy_fn_path_from` 20 / 28 (attack13),
`yy_fn_path_to` 36 / 44, `yy_fs_from` 6.4, `yy_fs_path_end` 25, `yy_fd_leap_far` 40, `yy_chain_kb` 0.6 (yuya.c's
mirror); yuya.c `yy_chain_kb` 0.6, `yy_chain_buf` 10. `yy_rush_free()`: value 0 unchanged, its meaning (above).

**Checks.**
- `tools/yuya_msc_test.py Y T yuya.c tico.c --vl fighter_param_vl_yuya.bin --base (1df2fbe's build)`: 399 ok, 0
  failed. New: U (G4, late heals), Q (G8), R (G6; G2 speeds and pose), V (G5, G3 side walk and down leap), X (the
  Stand-off speeds), Z (the chain: 46, the steps, forward only, Stand Rush, Stand off, whiff, the latch, the six
  buffer cases, VAR_20 / VAR_3 / VAR_26, the smash's hold). W (Stand on unchanged) leaves out the intended changes:
  G8's groups (side scenarios), G2's flight motion (up special travel, travel hit), the chain's bookkeeping (VAR_20 -
  23, VAR_3, REACTION_MUL resets, the hit query) in every scenario.
- `tools/msc_stack_check.py`: 0 problems; globals yuya 107, tico 76 of 128.
- `tools/yuya_chain_acmd.py`: run twice gives the same bytes (nothing new the second time); `acmd.py` load / save
  round-trip of both game.bin files; Sm4shCommand (`NvTest`): every body (194) and tico (39) game script decompiles
  and compiles back to the same bytes.
- `tools/port_check.py` over the full install (phase 1 ... yuya_teams_drain, yuya_vl_params, this package): 0 errors,
  61 warnings, 19 notes, the same list as without it. S7 (base-moves) now looks past a leading knockback-multiplier
  test (the chain's prologue), so the four tilts / smashes that keep Rosalina's hitboxes are still listed.

**Build.**

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 tools/yuya_chain_acmd.py body/game.bin body_out.bin tico/game.bin tico_out.bin   (yuya_standoff_specials'
        body, yuya_standoff_asbr's tico)
    python3 tools/fighter_param_vl.py set fighter_param_vl_yuya.bin OUT "m18[0].35=1.5" "m18[0].37=3"

## Bug 1216: the follow-ups and the glide back

Package `yuya_p14/g1g7` (install after `yuya_bugfixes_1216` and `yuya_drain_hud_art`): `cross_f.rpx`, `yuya.mscsb`,
`tico.mscsb`, body game / effect / sound / expression.bin and motion.mtable, tico game / effect / sound.bin and
motion.mtable, `fighter_param_vl_yuya.bin`, motion/body and motion/tico main.pac.

**New motion slots** (exe chain step `yuya_motions2`, `tools/yuya_motion_cave.py --stage 2`, docs/kind-expansion.md):
body 0x265 FitRosettaBodyMainD00StandOnSpecialNHit (anim hash 0x49376303) and 0x266
FitRosettaBodyMainC00StandOnAttackDashHit (0xDA0B821C); tico 148 FitRosettaTicoMainD00HsSpecialNHit (0x9A463C27)
and 149 FitRosettaTicoMainC00HsAttackDashHit (0x47A06E64). The executable d0e095e6 (Cemu RPXHash 35aea223). Their
animations: `tools/yuya_motions.py --follow-ups` (ASBR's 4fgm01 / 4hws01 spa_08_hit and spa_09_hit, appended to the
shipped body / tico main.pac; every other motion byte for byte the same). Their scripts, motion-table rows and vl
rows: `tools/yuya_followups_acmd.py` (vl group 1 grown to 0x267: 0x265 ThrowF's row, cancel 161 = its length; 0x266
AttackDash's row, cancel 28; ASBR's entries set no cancel). Highway Star pairs 0x265 -> 148, 0x266 -> 149
(`yy_hs_motion`).

**G1, the command grab's throw (ASBR PL_ANM_SPA_S_14, spa_08_hit).** The throw keeps ThrowF's status (status int
0x11000002 0x78, so the victim's ThrownF link and the throw's BattleObject stay); `yy_standon_motion` sends ThrowF to
StandOnSpecialNHit while it is the command grab's (`yy_n_cmd`). Its game script (161 frames): Rosalina's ThrowF
Throw_Specifiers, Kind 0 with the last hit's values; the hits on the held fighter as her pummel's hitbox (catchattack:
NoGrabRelease 1, 5.75, effect 0x1A) moved onto ThrowN (26), one frame each; Throw_Applier on the last hit's frame.

| Game frame | Damage | Angle / KBG / BKB | From (ASBR) |
|---|---|---|---|
| 1 | 4 % | 80 / 100 / 30 (the pummel's) | 4hws01 SPA_S_13 anm 16 ATKHIT THROW_COMMAND dmg 20 (the catch: ASBR deals it on the grab) |
| 17, 49, 73, 97 | 4.75, 3, 3, 3 % | 80 / 100 / 30 | 4hws01 SPA_S_14 ME_DAMAGE_SET_DIRECT DUMMY_NOREACTION anm 8 / 24 / 36 / 48, dmg 24 / 15 / 15 / 15 |
| 139 (throw) | 0.25 % | 53 / 95 / 60 | anm 69 DAMAGE_ID_SMASH dmg 1, vector (1.5, 2), level 17 |

Six hits, as the user's clip counts. Frames through the clip's rates (rate 1: anm f -> game 2f + 1); values by
`yuya_acmd.py`'s conversion rule (0.4 x damage to the nearest 0.5; a launch's angle from its vector, KBG by level, BKB
40 + 10 x its vertical speed): 36 % in all, then **halved at the user's request (2026-12-18: "Lower grab damage")**:
`G1_DAMAGE_SCALE` 0.5 in `yuya_followups_acmd.py`, every hit scaled, ASBR's spread and the knockback kept, **18 %
in all** (about Bowser's side special). Left out: Yuya's
ME_FWDVELOCITY_SET -30 at anm 13 (his step back: the held fighter hangs on his ThrowN). The pre-hits' angle / KBG are
the pummel's (they don't release the fighter); the camera work is not attempted. Highway Star's HsSpecialNHit plays at
his normal place (ASBR's RESET_POS at 0; he deals no hit of his own: ASBR's hits are through Yuya). The victim's ThrownF
is Rosalina's (about 50 frames): it ends long before the 161-frame throw and holds its last pose (not seen in game).

**G7, the dash attack's follow-up (PL_ANM_SPA_S_16, spa_09_hit), on hit only.** Highway Star's lunge (StandOnAttackDash
0x254) hitting a fighter's hurtbox (`AttackModule(0x2726, 2)`, not a shield) starts it: tico.c `yy_dh_report` looks for
the fighter it hit, for `yy_dh_look()` 8 frames, the nearest one (not Yuya, not on his team) within `yy_dh_reach()` 40 x Yuya's size of
him in a damage status (0x45 - 0x4C) or with hitstun / hitstop (an invincible one registers the hit but has neither:
no follow-up), and sends its slot to Yuya in VAR_26 (+ 8 x (slot + 1); the chain's own values stay in VAR_26 % 8).
Yuya's dash attack loop (`yy_dh_loop`, status 0x27) then plays StandOnAttackDashHit (28 frames) and deals ASBR's
bullets' hits on that fighter where he is each frame (bone 0 at his offset, a capsule from 4 to 12 above his feet,
radius 6, all / Yuya's size): ASBR's Yuya spawns 31 footprint bullets (ME_ENTRY_SKILL_ANY 4FGM_SLOT_15 - 22 with their
ME_ENTRY_SKILL_ANY_COORD_TO_ENEMY3D offsets from the enemy's spine, anm 4 - 12; 4fgm01prm_sklslot names them, slot 18 is
an effect with no hit), each homing on the spine (bullets 01 - 06: an elevator tick, then 40 cm a tick; 07: 3 ticks, then
35), so each lands real_frame(its spawn) + 2 x (wait + ceil(distance / speed)) game frames in (a tick is 1/30 s: the skill
objects' own clock). They land on 7 ticks (game 17 - 31). Each bullet: Amount 2, Strength High, DAMAGE_ID_SMALL_UC,
HitStop 0 -> 361 / KBG 105 / BKB 30, no hitlag. **Smash 4 deals one hit a frame from one hit log, so each tick's
bullets are two hits, one on each of its two frames, with their half's damage summed: 13 hits, 25 % (ASBR's 62 x
0.4 = 24.8, each hit to the nearest 0.5).** The count is not ASBR's: 31 bullets + the lunge = the 32 hits on ASBR's counter in the user's clip (which
is spa_09_hit: checked against the data: the swarm, the count and the Stand gone at the end). Two hits a frame on two
hitbox parts (separate hit logs) might keep the count, but whether Smash 4 lets two parts of one attacker land on the
same frame was not checked. The table (`yy_dh_frame` / `yy_dh_dmg`) is generated: `tools/yuya_followups_acmd.py --c`,
and `--check fighters/yuya/yuya.c` fails if the source differs.
- The Stand goes off on ASBR's ME_STAND_DISAPPEARANCE (0, 0) frame (anm 13: follow-up frame 23), as in the clip where
  Yuya ends alone (`yy_dh_stand_off()` 0 keeps it on). Highway Star stays where his lunge left him until then
  (`yy_offset_fwd` / `_up` on 0x266: the dash attack's place on its last frame), playing HsAttackDashHit.
- The last bullet lands on frame 31, after the 28-frame motion: its last frame is held until the last box has been out
  (frame 32 Wait). In the air (off a ledge) it falls at once.
- Not ported: SPA_S_15's own ME_STAND_DISAPPEARANCE (1, 0) at anm 22 (the dash attack's end without a hit); the bullets'
  effects (ASBR's 4hws01_eff_spa09_bullet* footprints) and their sounds: the hits only.

**The glide back (the user: "ASBR does a glide on all moves that move the stand ... most of them don't glide back.
Don't put it on every move").** Only the moves whose ASBR data sends Highway Star out and brings him back with
ME_STAND_GOBACK glide (tico.c `yy_gb_*`): StandOnAttackS3S (GOBACK 6 anm frames, at game 14.33), StandOnAttackS4S (7, at
26), StandOnSpecial(Air)S (6, at 51.43), StandOnSpecial(Air)Lw (6, at 50.89). Played through, their own GOBACK brings
him back as before (`yy_trav`, now through the same table). **New: cut short** (a chain, the cancel frame, a
jump, the same move restarted; a hit on Yuya hides Highway Star: a snap), also before its GOBACK has started, he
glides from where he is that frame over the move's own GOBACK length (2n frames: 12 / 14), eased as the GOBACK ((frames left / 2n) ^ 3.25, ASBR's
3.32), to where he belongs now (Yuya + his live offset, in world units: a moving target); Yuya turning mid-glide
mirrors its start about Yuya's X. The air / ground pair (0x25F / 0x260, 0x263 / 0x264) is one move; hitlag (Yuya's
frame still) is no cut. Every other move snaps as before, the dash attack (no GOBACK) among them. The glide ends at once
on the Stand toggled, Highway Star hidden, a mode (`yy_modes`: the splits, the up special's travel, the footprints keep
priority), another owner, Yuya dead or respawning, and Yuya's place jumping more than `yy_gb_jump()` 20 in a frame
(Training's reset). Plain globals, no RNG: deterministic (rollback-safe); hitboxes unchanged (his own move from the
glide's place).
**Inferred:** ASBR's data has the GOBACK only at its own frame; what ASBR does when such a move is cut short was not
read in its code (the user's clips show the GOBACK as the move plays through, e.g. the side special's).

**Checks.**
- `tools/yuya_msc_test.py Y T yuya.c tico.c --vl (this vl) --base (the yuya_bugfixes_1216 build)`: 0 failed. New: GB
  (the glide: each GOBACK move cut before / into its GOBACK, played through, restarted, the air / ground switch,
  hitlag, every other StandOn motion snapping, the moving target, the turn, the six snaps), FU (G1: the map and the
  Throw status; G7: the report (hit, invincible, late damage status, too late, hitstun, shield, another move, out of
  reach, a teammate, Yuya himself), Highway Star's hold and pair, the hit frames / damage / box / Stand off / hold / air). P pairs
  0x265 / 0x266; P's offset rows and W's follow scenario (it cuts the forward smash short) reset the glide before each
  frame (GB tests it).
- `tools/msc_stack_check.py`: 0 problems; globals yuya 111, tico 90 of 128.
- `tools/yuya_followups_acmd.py --check fighters/yuya/yuya.c`: matches. `acmd.py` load / save round trip of every new
  script file; Sm4shCommand (`NvTest`): every body game (196), sound (244), expression (250) and effect (186) script
  decompiles and compiles back to the same bytes.
- Executable: `yuya_motion_test.py --stage 2` (only the region and the five motion-info words changed, 0x267 / 150, the
  run-time build), `rpx_reloc_at.py` on the changed words (v288, be400445, d0e095e6: exit 0), `check_gameplay_sites.py`
  (0 of 3597 differ), `check_loaded_words.py` (0 ERROR); every earlier chain step reproduced.
- `tools/port_check.py` over the install with this package last: 0 errors, 62 warnings, 20 notes, the same list as
  without it.

**Build.**

    python3 tools/exe_chain.py keep/exes/c5f30431_incineroar_v5.rpx cross_f.rpx            (-> d0e095e6)
    python3 -I tools/yuya_motions.py ... --follow-ups --body-pac (shipped body main.pac) --tico-pac (shipped tico) --out MOT
    python3 -I tools/yuya_followups_acmd.py --asbr P220DEC --spc SPC_TXT --motions MOT/yuya_motions.json \
        --cur (the install's data folder) --out OUT --table TABLE.txt
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb

## Effects from ASBR's data (hit effects, shake, smears, onomatopoeia, distortion, Highway Star's move effects)

The user asked for:
- "Hit effects and shake";
- "please fix our current effects";
- "add Highway Star's foot flames and move aura, as well as make them move";
- the Stand Rush as clip d2 shows it, and the side special's fist after-images ("likely just models");
- "Make sure stand on/off has its distortion effect and moves draw their ontomotpeia";
- "add the line smears drawn on many attacks".

The package goes on after g1g7 (it needs that build's executable and scripts). It changes no hitbox, damage, knockback,
hitlag or hitstun: game.bin is untouched (body 409ee19b, tico 186e29b2, as g1g7's). It holds:
- the bank (ptcl, efc, the new effect models, `trail/`);
- body/effect.bin and weapon/tico/effect.bin;
- tico.mscsb.

No executable change. Sources:
- ASBR's `launch_eff/ecmn.xfbin` (the common effects);
- patch 2.2.0's `4fgm01eff1.xfbin` (Highway Star's own effects) and `4hws01col0.xfbin` (his body texture);
- `4fgm01mot1` / `4hws01mot1.xfbin` (nuccChunkTrail) and `4fgm01prm` / `4hws01prm` (ME_GION_BEGIN, the damage blocks);
- `data/ui/duel/gion/gion.xfbin`;
- for the refraction shader, Bayonetta's vanilla bank;
- the user's clips d2 (Stand Rush) and e3 (hits of each strength).

### The bank (`tools/yuya_fx.py bank ... --body-xfbin --bayonetta --gion`): 48 sets, 62 entries, 103 shaders

| Id | Entry | What |
|---|---|---|
| `0x34A002A` / `2B` | PtcYuyaStandOn / Off | As in "Visual fixes" plus a 10th emitter, `distortion`. |
| `0x34A002C` | PtcYuyaStandRush | The shock, wave and ring now scroll on their UV tracks, as ASBR's do. The first build drew them still. This is the white arc sweeping out in clip d2. |
| `0x34A0030` - `33` | PtcYuyaHitL / M / H / Rush | ASBR's `ecmn_common_hit00` - `03`: glow, spike star, spark streaks and spikes, the hit star's 4 cells; ring and line fan on H. |
| `0x34A0034` - `36` | PtcYuyaInkL / M / H | The same records' black ink / splash flipbooks and grey shock. An eft set holds at most 16 emitters, so each strength is two sets. |
| `0x34A0037` / `38` | EffYuyaArmL / R (model, one-shot) | `4hws01_eff_l_arm01` / `r_arm01`, his body texture. They are placed on LHandN / RHandN by a rigid fit to his forearm (ICP, about 1 cm). Each lives 6 frames and fades out after 2. |
| `0x34A0039` | EffYuyaFootFlame (model, one-shot, 29 frames) | `4hws01_eff_aura02`, moved by `4hws01_eff_spa_bullet00_lp`: one 28-frame loop. |
| `0x34A003A` | EffYuyaMoveAura (model, 0x200, 401 frames) | `4hws01_eff_aura01`: the aura shells at 0.25 in his blue texture, scrolled as the Stand aura. |
| `0x34A003B` - `3D` | EffYuyaGionSwing02 / Attack01 / StandOn (model, one-shot, 30 frames) | The onomatopoeia `gion_cmn_swing02`, `gion_cmn_attack01`, `gion_stand_on01`. |
| `trail/eff_enem_MI_porky_zanzo01` - `03.nut` | The smears' textures (Sword_Glow ids 53 - 55) | `ecmn_trail00`, `ecmn_trail02`, `ecmn_sword_trail00`. |

**The distortion.** ASBR bends the picture behind the on / off flashes with `ecmn_hitsimble07`:
- an annulus whose vertex colour is the mask;
- `ecmn_normal01` mapped on it;
- life 10, scale 2 -> 2.2 -> 2.4 x 0.8, alpha .734 -> .6 -> 0 x 205/255.

Rosalina's bank has no shader that draws into Smash's distortion pass (its `ring1_riflaction1` is a colour draw). The emitter is therefore Bayonetta's vanilla `PtcBayonettaEntry` / `ciecle1_rif`, a mode-5 camera-facing mesh with life 10, imported with its shader by `ptcl.import_emitter` (102 -> 103 shaders; the build asserts exactly one added).

Its pixel program (shader 34, disassembled) is:

    offset = (clamp(vc.rgb x (c1 + (c0 - c1) t0.rgb)) - 0.5) x clamp(c0.a x vc.a x t0.a) x CB4[0].x / (960, 540)

So the emitter is set to:
- c0 white and c1 black (the offset is the normal map's rgb - 0.5);
- vertex rgb 1, with the mask in the vertex alpha;
- ASBR's mesh and UVs as its primitive;
- `ecmn_normal01` as DXT1;
- ASBR's scale and alpha keys.

Shulk's `rifraction2` (shader 45) is the other mode-5 template, not used.

**The hit sets.** Each value is the record's:
- life x 2 (30 -> 60 fps);
- scale, colour and alpha keys (the colour times the texture's own alpha-weighted colour, because the template draws a BC4 shape);
- flipbooks drawn as slices, one emitter a cell.

The spike star (`ptcl_hitsimble12`) and the line fan (`ptcl_line01`) are model pieces in ASBR. They are baked to front-view textures here. The call's size, `HIT_SIZE` 0.5, is fitted to clip e3 because ASBR's call scale is not in the data.

**The onomatopoeia.** The glyph meshes are pixels, y down, z 0, coloured by UV into `gion_cmn` (64 x 64, #D1D2D1 / black, alpha 205).
- Placed at 0.058 units a pixel: Yuya is about 322 px tall in ASBR's 1280-wide frame and 18.6 units in Smash.
- Animated over 15 ASBR frames (30 game frames): scale 0 -> 1 -> 1.2 and a drift up, hidden at frame 15.
- Each mesh is drawn twice: the front, and a mirrored copy wound the other way, with back faces culled (nud cull 1029). The letters read correctly from either side without a facing branch.

Yuya's own glyphs (`4FGM_*`: spa_dokyuuuun, spa_gaon, hha_dohhyaa ...) are only in patch 2.2.0's `gion_4fgm01.xfbin`, which is encrypted (no NUCC header), so they can't be ported. The commands that name the common glyphs are ported.

**The smear textures.** Smash's Sword_Glow draws a texture named by id from the executable's table. A new name would need an executable change, so I used ids 53 - 55. They name `eff_enem_MI_porky_zanzo01` - `03` (checked in g1g7's executable), textures that no vanilla folder ships and no mod here uses. A fighter's `effect/<bank>/trail/*.nut` is looked up by name across the loaded fighters (docs/acmd-params/effects.md).

The textures are ASBR's, transposed and white:
- ASBR runs V along the trail (V 0 the newest); Smash runs U along it (the blade at U 1), so the picture is transposed;
- trail shader 1 has no colour;
- NTP3 DXT5, 128 x 128.

### The scripts (`tools/yuya_fx.py hitfx`, over g1g7's installed scripts)

**Hit effects and shake by strength.**
- **Strength:** each hit window takes its strongest box's ASBR strength, carried in the SFX level field (params[19]: 0 / 1 / 2 = light / medium / heavy, as `yuya_acmd.convert` writes ASBR's level).
- **Rush:** a box with set knockback (FKB > 0, ASBR's rush hits) is RUSH.
- **Sets:**
  - L: 0x34A0034 then 0x34A0030;
  - M: 0x35 then 0x31;
  - H: 0x36 then 0x32, plus `QUAKE(3)`;
  - Rush: 0x33 alone.

  The ink is made first so the flash draws over it, as in clip e3 where the hit's middle is bright on the first frames. This assumes eft draws in creation order, which is not checked in game.
- **Shake:** clip e3 shakes the camera on its heavy hits only, so QUAKE is on H only.
- **When the effect plays:** ACMD doesn't run during hitlag, so the effect plays on the frame after the hit, when the victim's hitlag ends.
  - From the window's first frame + 1 to its end + 1 (at most 24 frames), every frame runs `Float_Var_Compare(VAR_13, ==, 0) True{ Hit_Check(0, 0, 2) True{ the effects, QUAKE, VAR_13 = 1 } }`.
  - VAR_13 is set to 0 at the window's start.
  - The effect is placed where the strongest box is that frame, by forward kinematics of the slot's own animation. 1219o: that box is now only the input; the effect is drawn on the victim (below, "Hit effects on the victim").
  - VAR_13 (0x0F00030D) and VAR_14 (0x0F00030E) are free in both objects' scripts and MSC: body uses VAR_16 - 31, Highway Star VAR_0 - 3.
- **Body 0x266** (StandOnAttackDashHit; its hits come from MSC on frames 16 - 30): heavy polls on frames 17 - 32, placed at the victim (`Position_Offset_Get(2, 0, 1, VAR_14)` as the forward offset, Y 9.5). 1219l: gone (the script is empty; yuya.c `yy_dh_impact` draws the impacts on the fighter hit).
- **Results:**
  - AttackImpact is gone from both files.
  - Body: 283 polls (L 22, M 68, H 97, rush 96) in 47 scripts.
  - Highway Star: 347 polls (L 18, M 35, H 210, rush 84) in 33 scripts.
  - The Extra_Special_Hitbox / Extra_Extended_Special_Hitbox windows are read too (their SFX level is at the same index), for the Stand-off up special's rework.
- **Deterministic:** no RNG, and the knockback, damage, hitlag and hitstun are untouched.

**Smears (Sword_Glow).** ASBR's nuccChunkTrail windows (two bones, the texture, the sample count, the on / off frames, from the motion files) become:
- `Sword_Glow` between the two bones, each as a joint plus an offset by forward kinematics at the window's middle;
- `Terminate_Sword_Glow(2)` at the off frame.

ASBR's animated dummies (`ecmn_dmy001` ...) have no Smash bone. For those, the strongest box of the window spans the smear, from its joint (offset x 0.25) to its centre.

The AttackLine is dropped in the scripts that draw a smear. It stays (body 26 commands, Highway Star 24) in the moves whose ASBR animation has no trail, e.g. body AttackAirN, AttackHi3, AttackLw3; Highway Star Attack11, AttackDash, AttackHi4, AttackLw4, SpecialS.

Smears now drawn (Sword_Glow commands):
- body, 5 scripts: Attack11 / Attack12 (5M), AttackLw4 (2H), AttackAirF (8H), JumpAerialF (the air recovery's feet);
- Highway Star, 16 commands in 11 scripts: AttackLw3 (2M), AttackS4S (5H), AttackAirF (8M), HsOffSpecialHi / AirHi (spa_04), HsSpecialAirHi and SpecialHi (spa_06), SpecialLw (two scripts) and HsSpecialAirLw (spa_07), HsSpecialNHit (spa_08_hit).

**Onomatopoeia.** ASBR's ME_GION_BEGIN with a common glyph (`GIONS`: Yuya's 2H, his neutral special's four clips, Highway Star's 5H). Each is a `Graphic_Effect2` at the bone's place on its frame, plus its screen offset (forward, up) at 0.058 a pixel, scale as ASBR's, turned Y 90 to the camera. The Stand-on letters come from tico.c (below).

**Fist after-images.** Highway Star's side special (`4hws01_spa_05`, his SpecialS / HsSpecialAirS): one copy of each arm on his LHandN / RHandN (0x7DC / 0x7DE) every 2 frames, 16 - 38 (24 commands). They are model-only entries, as the user guessed ASBR's are.

**Stand Rush (clip d2).**
- The flash is moved to his spine1 (forward kinematics that frame), where ASBR spawns `ecmn_stand_rush00`.
- His body is greyed: `Color_Overlay(160, 160, 170, 200)`, then `Change_Overlay(36, 160, 160, 170, 0)` fades it back over 36 frames (clip d2: 0.5 - 0.8 s).
- `Terminate_Overlays` runs at the script's end.
- This is in the four Stand-on specials' rush blocks.

**See-through is not possible from ACMD.** No command sets a fighter's model alpha, so the grey overlay alone stands for it.

Scripts with loops, CALL / JUMP, or timing inside a block (67 body, 6 Highway Star, none holding an AttackImpact) are left as they are. Their game scripts hold no hitbox of their own, apart from the JUMPs to reworked scripts and Luma's leftover 0x5C.

### tico.c (Highway Star's MSC): the exact changes, for the merge

All the changes are in `yy_fx_flash`, new functions after it, and `yy_vis`. No carrier, yy_pin or yy_trav code is touched.

1. `yy_fx_flash`: the height is `12.76f * yy_scale()` (spine1: his bind 12.76 units over TransN), was 10.25.
2. New globals `yy_ff_t`, `yy_ma_t`, `yy_ma_h` (93 of 128).
3. New functions:
   - **`yy_fx_gion_on()`**: `EffectModule(0x3, 0x34a003d, x + 5.8 x facing x yy_scale(), y + 12.76 x yy_scale(), z, 0, 0, 0, 1.6 x yy_scale(), 0, -1)`. This is STY_S_IN's ME_GION_BEGIN STAND_ON: offset (100, 0) px, scale 1.6, world-placed.
   - **`yy_fx_moves_off()`**: kills the flames (and gives back the effect sync, `EffectModule(0x26, 1)`) and the move aura if they are up.
   - **`yy_fx_moves(on)`**:
     - With `yy_slot` outside 0 - 7, it only calls `yy_fx_moves_off()`.
     - **Foot flames** are wanted when he is shown in HsAttackDashHit (`MotionModule(7)` 0x95), or when he is hidden and Yuya is in the Stand-off side / down special's runner (Yuya's mode `yy_shared(slot, 7)` 12 with the Stand off).
     - While wanted, every 28 frames the model is killed and remade: `EffectModule(0x26, 0)`, `EffectModule(0x1C, 1)` (the hidden article's effects shown, docs/native-notes.md), then `EffectModule(0x2712, 0x34a0039, 0x7D0 TransN, size yy_scale())`.
     - When no longer wanted, the flames are killed and sync is restored.
     - **Move aura** is wanted when he is shown in HsSpecialNHit (0x94) or Yuya is in his forward throw (Yuya's motion 0x78).
     - While wanted it is made with `0x2717` on LLegJ 0x7D3 (its handle kept) and on RLegJ 0x7D5. It is renewed at 400 frames or when `EffectModule(0x1A, handle)` says it is gone, and killed when no longer wanted.
4. `yy_vis`:
   - hidden -> shown: `yy_fx_moves_off()` before the on flash, `yy_fx_gion_on()` after it;
   - `yy_fx_moves(1)` before the shown branch's return;
   - shown -> hidden: `yy_fx_moves_off()` before the off flash;
   - `yy_fx_moves(0)` at the end.

So both effects die at once on Stand on, Stand off and any hit that hides him. A one-shot flame model also ends on its own within a loop when the calls stop.

Highway Star's motion is read a frame late: yy_vis runs before the frame's motion change. The effects therefore start and stop one frame after the motion does.

Everything is plain globals and effect state, with no RNG: deterministic.

### What changed against the earlier approximations ("Effects (first build)", "Visual fixes")

- The flashes are now at spine1's height (12.76 x scale), and the rush flash is on spine1 by forward kinematics.
- The distortion is added, through the imported refraction shader.
- The rush flash's shock / wave / ring scroll as ASBR's, and its ring base is 10 (ASBR's 1 m quad), was 11.
- AttackImpact is replaced by ASBR's hit sets. AttackLine is replaced by ASBR's smears where ASBR has one.
- Unchanged and still approximated:
  - the billboard size reading (field 50 as half size);
  - the colour keys' middle time;
  - the three-step scroll;
  - the black lines (count, speed);
  - the aura's falloff05 layer and its mask scroll (one texture, the mask in the vertex alpha).

### Still approximated

- **Hit effects:**
  - `HIT_SIZE` 0.5 is fitted to clip e3.
  - `Hit_Check(0, 0, 2)` counts hits since the move started. In a multi-window move, a later window's effect can play on its first polled frame once an earlier window has hit, even if this window misses.
  - The ink-then-flash draw order rests on eft drawing in creation order.
  - QUAKE(3) (Smash's M) on heavy hits only: clip e3 shows no shake on light / medium hits.
- **Onomatopoeia:**
  - `GION_UNIT` 0.058 comes from Yuya's height in the frame.
  - Only the common glyphs are drawn (the 4FGM ones are encrypted). The walk / run / crouch / down steps are left out.
  - The letters are not strength-driven (ASBR plays them per move, clip e3).
- **Smears:**
  - Smash draws one Sword_Glow at a time, so overlapping windows keep the first (logged).
  - The dummy-bone fallback spans the strongest box.
  - Left out:
    - `atk_4nage_hit` / `6nage_hit` (the throws' leg model, not in his Smash rig);
    - `4hws01_spa_06` in the two SpecialHi scripts with no hit window (dummy bones; drawn in HsSpecialAirHi / SpecialHi, which have one);
    - the tech rolls' `bas_recovery` (Passive, PassiveStandF / B) and Highway Star's HsJumpAerialF: their slots have no effect script in the file, and hitfx only reworks existing ones.
  - Ids 53 - 55 are untested in game.
- **The 0x266 polls:** (up to 1219k) Y was fixed at 9.5, and the forward offset the victim's; since 1219l drawn by yuya.c.
- **The distortion:** its strength is Bayonetta's shader constant (CB4[0].x, not known), and `ecmn_normal01`'s mean is not exactly 128 (a slight constant shift).
- **Foot flames:**
  - Their small turns about X are left out.
  - Their glare is a colour gain (1.5).
  - The model restarts every 28 frames, so a renewal shows no seam (frame 28 = frame 0).
- **The fist after-images:** life 6 and hold 2 are read from the record (2 ASBR frames) and the clip (three copies behind the arm).
- **Stand Rush:** grey only, not see-through.

### Checks

- **`tools/yuya_fx_test.py --bank BANK --hitfx SCRIPTS --msc tico.mscsb`: 125 ok, 0 failed.** New checks:
  - the strength -> set / shake map;
  - the poll blocks' offsets and port_check S41;
  - the Extra_ hitbox windows;
  - the trail texture transpose and ids;
  - the full bank: hit sets, the models' flags and files, the flames' 29 frames, the gion meshes' front / back / cull / texture, the trail .nut files, the distortion emitters on the one new shader;
  - over the scripts: no AttackImpact, every poll's structure, QUAKE only with the heavy set, Sword_Glow ended, 0x266's polls, the rush overlay, the letters, the arms;
  - in the MSC interpreter: the STAND ON letters; the flames made, renewed at 28 and killed (HsAttackDashHit, the runner, Stand on); the move aura on both legs, held, remade after the clear-all, killed on a hit / out of the throw.
- **`tools/yuya_msc_test.py`** (g1g7's yuya.mscsb, this tico.mscsb, `--vl`): 0 failed.
- **`tools/msc_stack_check.py`:** tico 0 of 429 scripts with problems, globals 93 of 128.
- **Sm4shCommand round trip:** body effect.bin 186 / 186, Highway Star 56 / 56, 0 differ.
- **`tools/port_check.py`** over phase 1 ... g1g7 and this package: 0 errors, 62 warnings, 20 notes, as g1g7's baseline. B1 is one leftover fewer and E3 one common effect fewer (AttackImpact).
- **`tools/effect_ref_check.py ... --ids 0x34A002A 2B 2C 2D 39 3A 3D`:** one ERROR, R11 (Rosalina's vanilla 0x15122004 pair, as before, unused).
  - The foot flames are crossed flat cards. R15 called them an open dome, so `_flat_pieces` now reports a mesh of several separate flat pieces as R13.
  - The gion meshes are flat (R13 WARN) on purpose: they face the camera.
- **ptcl validate:** clean, 103 shaders (1 added: the distortion).

### Previews

`tools/yuya_fx_preview.py extras --bank --scripts --model --motion --skeleton --tico-skeleton --rpx --ecmn --clips --out --motions [--only hits,distortion,models,smears,rush]` writes (CLIPS: a folder holding the user's clips as d2.mp4 / e3.mp4):
- `hits` (L / M / H / rush next to clip e3's light and heavy hits);
- `distortion` (the shift on a grid);
- `models` (flames on HsAttackDashHit, move aura on HsSpecialNHit, the fist copies on the side special, the three onomatopoeia; next to clips d2 / e3);
- `smears` (every Sword_Glow on its move, next to e3's 5H);
- `rush` (the overlay fade next to d2).

Each is a PNG and an MP4. `flash` draws the on / off flashes at spine1's height.

### Build

    python3 -I tools/yuya_fx.py bank PHASE1/fighter/yuya/effect/yuya ASBR/launch_eff/ecmn.xfbin OUT/effect/yuya \
        P220DEC/4fgm01eff1.xfbin --body-xfbin P220DEC/4hws01col0.xfbin \
        --bayonetta VANILLA/fighter/bayonetta/effect/bayonetta/bayonetta.010d0000.ptcl --gion GION/gion.xfbin
    python3 -I tools/yuya_fx.py hitfx --base G1G7/fighter/yuya/script/animcmd --out OUT/animcmd --rpx G1G7/cross_f.rpx \
        --model MODEL --motion MOTION --skeleton body_skeleton.json --tico-skeleton tico_skeleton.json \
        --motions yuya_motions.json (phase 6's) yuya_motions.json (g1g7's)
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb

`hitfx` refuses an effect.bin that already holds its polls (a second pass would add each twice). Give it the scripts
from before it, e.g. g1g7's, or a later game.bin with them.

No new ACMD command or variable is introduced, so Sm4shCommand's command list is unchanged. No new script either, so
ModAnimNames.txt is unchanged.

## Up special (Stand off): the hits link (Dec 18)

The user: "Can you make it so Yuya's up special hits connect into each other with the 3rd hit launching the opponent
up with medium knockback capped at 140kb using our Extra_ hitboxes?" The three-hit up special is the Stand-off one,
Highway Star's rising chop (HsOffSpecialHi / HsOffSpecialAirHi, motion 0x91; the Stand-on one has a single 26% hit).
Its hits come on game 34 / 44 / 54 while he flies at 1 - 2 units a frame. ASBR's first two (6% at 361, KBG 105,
BKB 30) knocked the victim away while he flew on, so the next one missed.
`tools/yuya_upb_link_acmd.py` (a post-process on tico game.bin, run before `yuya_fx.py hitfx`, whose hit windows
read the Extra commands too):

| Hit | Was | Now |
|---|---|---|
| 1 (34 - 35) | Special_Hitbox 6%, 361, KBG 105, BKB 30, size 4.63 | Extra_Special_Hitbox 6%, **367**, KBG 100, **set 50**, BKB 0, size 4.63, SDI x 0.5 |
| 2 (44 - 45) | the same, size 4.63 | the same as hit 1, **size 6** |
| 3 (54 - 55) | Special_Hitbox 8%, 86, KBG 105, BKB 70, size 4.89 | Extra_Special_Hitbox (49 parameters) 8%, 86, KBG 105, BKB 70, **size 6, KBMax 140** |

- **Angle 367:** the victim is given the hitbox's own motion over the frame (`docs/native-notes.md` "Special angles
  365 - 367"), on the ground too, so it is carried along Highway Star's flight into the next hit.
- **Set knockback 50:** 20 frames of hitstun at any percent, more than the 10 frames to the next hit plus hitlag, and
  under tumble.
- **Hit 3:** ASBR's launch, about 104 knockback at 0%, 140 from about 50% (100-weight). It is held to 140 by the
  knockback limits (exe_v46z_ui13 / gkb24, `tools/hitbox_kb_cave.py`), which are in Yuya's exe (0x02C218EC hooked in
  c5f30431 and d0e095e6).
- **Unchanged:** damage, hit frames, effects, sounds and hitlag.
- **The flight still has to reach hit 3:** an uncharged flight lasts 23.5 frames from motion frame 34, to 57.5. A wall
  with no ledge, a ceiling or a ledge catch before that clears the hits (`yy_tv_end` / `yy_ledge`), as before.
  (Wrong: at Yuya's size 1.15 it lasts 20.4 frames, and the hitlag ate more of it. Fixed in "Up special (Stand off):
  hitlag and the carry" below.)
- **Not confirmed in game:** angle 367 on an article's hitbox. The native notes read it from the code, and it isn't
  tested yet.

## The feet move (report 2026-12-18)

The user, in game (after `yuya_bugfixes_1216` / g1g7): "fix the feet projectiles (neutral special, down special,
side special) not actually moving) also only side special is supposed to appear further from Yuya when charged,
neutral special at all angles when charged should increase speed and length of the feet".

### The cause

**Every print was a one-shot effect, and a one-shot effect never moves.** The carriers' prints were ACMD
`Graphic_Effect2` (attack12 / attack13 / attack100 / attackairb) and the runner's MSC `EffectModule(0x3, ...)`.
Both are placed once, at the request (docs/native-notes.md "EffectModule requests": vt `+0x4C` / `+0x54` the bone's
place at that moment, `+0x44` a world place). Only a following request (vt `+0x64`) is put on its bone again every
frame (the record's follow target `+0x34` / `+0x38`, `0x0334E4A8`), and a hidden article's following effects are
hidden with him ("Effects follow the model's visibility"). So bug 1216's G3 / G5 moved the hidden carrier (the MSC
test saw that), but each print stayed where it was made:
- **Neutral, uncharged:** the carrier did not move at all (G5's way was the charge x 40: 0 uncharged). The same 2 - 3
  footmarks flashed five times on the same spots.
- **Neutral, charged; side:** the carrier moved, so each hit window's prints appeared a little farther. They were
  still prints left behind every 4 frames, never a footprint that travels.
- **Down:** the runner moved at 1.5 a frame, but what showed was a static sole pair every 6 frames, the first only
  after 6 frames. Nothing on screen went along with it.

**Ruled out:**
- *A hidden article's bone not updated* (prints and hits left at a stale place): G5's own report ("charged appears
  farther away") shows the one-shot prints on bone 0 followed the hidden carrier's MSC place. Only that place
  depended on the charge. The model's draw byte (`MI +0x7DB`, `0x03426498`) switches only its draw-list path
  (`0x03424CB4`: shown -> `[MI +0x7A8]` vt `+0x24`, hidden -> vt `+0x2C`), not the motion's world matrices. This was
  read in the code but not traced to the matrix update.
- *Something putting the carrier back every frame*: in a footprint mode `yy_modes` returns before the pin's follow.
  The neutral's carrier sets its place once a frame, after which only the native Luma follow could move it, and that
  doesn't move him (In-game results, test 2).

### The fix (tico.c "the moving prints", `yy_pm_*`; tools/yuya_fx.py `foot_effects` / `msc-feet`)

The carriers' prints are drawn by tico.c as world requests (`EffectModule(0x3, ...)`, which returns the handle), up to
three at once. Each one is moved every frame by handle (`EffectModule(0x17, handle, x, y, z)`) while it is alive
(`EffectModule(0x1A, handle)`). This is Smash 4's own way (func_1764), and Sephiroth's aim arrow, Shadow Flare and
snaketip work this way in game. The carriers' effect scripts keep only their impacts (`foot_effects`; `yuya_fx.py
msc-feet` makes the same change on a built tico effect.bin, before `hitfx`). The prints' turn is the scripts' one
(flat, tilted `yy_fp_tilt()` 25 toward the camera; the up kicks' toes 46 up).

- **Neutral, every release:** it starts where an uncharged one does. Between the first hit and the last
  (`yy_fn_path_from` / `_to`: up / low 20 - 36, forward 28 - 44) the carrier and its hits travel `yy_fn_len()` 12 +
  the charge x `yy_fn_dist()` 40 (vl 17.45), x his size, along the aim. That is 0.75 a frame uncharged and 3.25 at full
  charge (x 1.15: 0.86 / 3.74), so the charge makes the feet faster and go farther at every angle. On the first hit 3
  (up: boxes 0 / 2 / 4) or 2 (forward / low: the capsule's two ends) footmarks are made on the kicks' line. They are
  moved with him to the last hit, then left to fade (their 30 frames).
- **Side:** it appears at its place, so it is farther charged. Yuya's `yy_fs_dmin()` 13 - `yy_fs_dmax()` 69.6 ahead,
  unchanged; G3's walk from in front of Yuya hid that. From the first stomp (`yy_fs_path_from()` 9) to the last
  (`yy_fs_path_end()` 25) it walks `yy_fs_walk()` 16 x his size on (1 a frame) along the ground, its hits with it. One
  that started on the ground is held at a floor's end; one sent in the air goes on along the line. On each stomp
  (`yy_fs_stomp_f`: 9 / 13 / 17 / 21 / 25) a sole pair is left on the ground under its foot (the steps). On the first
  stomp the footmark at the stomps' top is made (hit 1's 14.1 up / 5.13 back, then 15.82 / 5.76) and moved with them
  to the end of the walk.
- **Down:** unchanged way and speeds. Its newest sole pair runs with it, moved every frame, from its first step
  (`yy_fd_tr` starts at `yy_fd_trail() - 1`). A new one every `yy_fd_trail()` 6 frames leaves the one before where it
  was (the trail, 9 apart). No charge: its start is `yy_fl_spawn()` 14 x his size ahead whatever is held (checked).
- The Stand on (`yy_fp_clean`), the end of a mode (`yy_fp_hold`), a new mode and a new neutral release forget the
  handles, so nothing is moved after them. Stand on kills the prints at once as before.
- Records: at most 3 moving prints at a time, plus the side's 5 static soles and the runner's trail (about 7 alive).
  That is about the same as the ACMD prints before (13 / 5 / 5 / 10 a move), out of the effect manager's 100.
  Per frame: one alive test and one place per moving print. New globals `yy_pm_h0 - 2`, `yy_pm_k`; `yy_fs_y1` is now
  `yy_fs_gnd` (tico 97 of 128). `yy_fs_from()` is gone.

**Stand-ins (no ASBR value):** ASBR's spa03 neutral bullets and its spa02 side bullet have no Velocity: they stand
where they are spawned, and their legs' kick is the effect's own animation (4hws01_eff_foot03 / foot02: the leg models
strike from 250 cm in along the axis). So the travel lengths and speeds (neutral 12 + 40 x charge in 16 frames, side
16 in 16) are ours. The down runner's Velocity 30 is ASBR's.

### Not confirmed without the game

- `EffectModule(0x17)` on an effect **model** (EffYuyaFootmark / EffYuyaFootSole are model entries, one-shot flag
  0x100). The in-game uses so far moved particle sets. If the prints still stand still, this is the first thing to
  look at. The fallback is to remake them every frame or two along the way (many more records).
- That `0x17` keeps the rotation the request gave (the arrow was turned with `0x18` too). The prints are flat, so a
  lost turn would show them upright.
- The hits travel with the carrier as before (bone 0 on the hidden article: G5's report).

### Checks

- `tools/yuya_msc_test.py` (yuya 91a0ad5b, tico c3c1fdf9, g1g7's vl): 0 failed, 456 ok. The neutral's carrier at
  12 + the charge (uncharged moves too), from the same start. Its footmarks are made once on the first hit at the same
  place whatever the charge, moved every frame (op 0x17), and end 12 + charge x 40 (x 1.15) along the aim, a frame's
  step 3x larger at full charge, both facings, every release. The side appears at its place (on the ground), walks 16
  on from frame 9 to 25, is held at a floor's end (60 -> 70), and walks on along the line in the air. It leaves a
  sole pair on each stomp, each farther, and its footmark is moved to the walk's end, both facings. The runner's
  newest print is on it every frame, made on its first step and every 6, with the trail left 9 apart. The Stand on
  stops all moving (no 0x17 after). The down special's start is the same held 0 / 30 / 90 frames. A vl copy with
  field 45 at 80 gives 12 + 40. The mock now returns op 3's handle, keeps op 0x17's places and ends a print's record
  after its model's life (30 / 40 frames).
- `tools/yuya_fx_test.py --scripts (g1g7 animcmd + msc-feet's tico effect.bin) --msc tico.mscsb`: 0 failed. A carrier
  gets only its impacts; msc-feet drops 13 / 5 / 5 / 10 prints and keeps the impacts on their frames, and refuses a
  print outside the carriers (78 ok). Run by hand on the effects package's post-`hitfx` file it refuses it too
  (attack12 is no longer a plain timeline).
- `tools/msc_stack_check.py`: 0 problems (tico 440 scripts, globals 97; yuya 2459, 111).

### Build

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 -I tools/yuya_fx.py msc-feet G1G7/fighter/yuya/script/animcmd/weapon/tico/effect.bin PRE_HITFX/effect.bin
    (then `yuya_fx.py hitfx` over the scripts with PRE_HITFX's tico effect.bin: msc-feet needs the pre-hitfx file)

No new script, motion slot or ACMD command, so ModAnimNames.txt and Sm4shCommand are unchanged.

## The feet look like ASBR's (report 2026-12-19)

The user, after the Dec 18 package: "The footprints for down special don't have a purple outline and glow, side
special releases feet sideways like unangled neutral special rather than a group of diagonally descending feet. All of
the footprints from neutral special and side special don't move as a group with layers of footprints, they just
slide." The prints did move (op 0x17 works on them in game). What was wrong was how they looked and where they went.

### Why it looked wrong

- **Neutral:** two or three footmarks (`EffYuyaFootmark`: footmark00's three flat feet, no glow) were made once, on the
  kicks' hit boxes, and slid as one rigid row with the carrier. ASBR fires a volley per bullet instead. Each volley is
  three bare feet in purple rings with streaks, layered one behind the other, and flies from Yuya's hand onto its spot,
  one volley after another (the ASBR clip).
- **Side:** it drew the same footmark, turned the same way (its way ahead), so it looked like an unangled neutral. ASBR's
  side bullet (`4fgm_skl_spa02_bullet`, RotPitch -20) brings its feet down onto the spot from 250 cm up its axis, 20
  degrees off straight down from behind.
- **Down (and the drain print):** the prints were `4hws01_eff_sole00`'s dark sole stains. ASBR leaves bare feet in
  purple glow (the clip).

### What ASBR's data says (4fgm01eff1.xfbin, the skill objects)

- `4hws01_eff_foot03(_st)` (neutral) / `foot02(_st)` (side) each animate three instances of the foot (clump
  `4hws01leg1_l`), three of `4hws01_eff_aura03` and three of `4hws01_eff_l_legline00`.
- The feet start 250 / 300 / 270 cm out along the bullet's axis (x, y 0 0 / 15 -5 / -15 20 cm aside: three layers).
  They hold, then fly 44 cm an ASBR frame over its last six frames (12 game frames) to 7 / 57 / 27 cm.
- Their turns about that axis are 50 / 50 / 10 degrees. foot02's are the same turns after a -90 turn about X.
- The visibility track hides them on the last two frames.
- aura03 is three crossed rings. Vertex alpha is 0 at 12.5 cm, peaks between 25 and 31 cm, and is 0 again at 50. The
  material is aura03 (#7566E0) with aura04, additive, glare 0.2. The instances are scaled (0.13, 0.13, 0.32): stretched
  along the way.
- legline00 is a grey streak texture; its vertex colour averages (0.52, 0.41, 0.30), additive.
- The skill objects: spa03 L / M / H at the trall plus (ahead 20 / 28 / 28, up 30 / 12 / 6 cm); L pitched -45. spa02
  pitched -20.

### What is drawn now

- **`EffYuyaFootmark` (0x34A002E) is the kick volley** (`tools/yuya_fx.py write_volley`). It holds three of
  footmark00's feet (ASBR's own footprint feet, on their skin texture) at `FOOT_SCALE`, laid out as foot03's (0 /
  -7.5 / -3 along the way). Each foot has its aura03 rings (alpha and stretch from the data) and a streak behind it.
  The model is 13 frames, one-shot: it pops in over 2 frames and fades from frame 10.
- **`EffYuyaFootStomp` (0x34A003E, new) is the stomp volley.** It is the same, with the soles down its way.
- **`EffYuyaFootSole` (0x34A002F)** is a left and a right bare foot flat on the ground, each in its rings. It is used
  by the down special's runner (unchanged code: the newest pair runs with it, the trail stays behind) and the side's
  landing steps. Yuya's drain print also uses it now (yuya.c; it was the footmark). The Stand on kills it.
- **tico.c `yy_fv_*`.** A volley is made at its way's start and moved (op 0x17) to its end over `yy_fv_fly()` 10
  frames. One is made per hit, so up to three fly at once, at different points of the way.
  - Neutral: volley k on frame `yy_fn_path_from() - 2 + 4k`. It starts at the first box's place (Yuya's hand,
    whatever the charge) and ends at the last box's place at the line's full length (12 + charge x 40, x his size).
    Charged, it flies farther in the same frames (faster), at every angle.
  - Side: volley k 6 frames before stomp k (`yy_fs_lead()`), at 24.3 x his size up the way from the walk's spot.
    It lands on the spot 10 frames later (4 after its hit), where a sole pair is left. The last one lands on frame 29
    of 30.
  - The hits, the carriers' motions, the walk and the runner are unchanged.
- Records: at most 3 volleys at a time plus the soles, under the effect manager's 100.

### Approximated (from the clips, not the data)

- The kick's soles face the camera with the toes up. The stomp's feet were to be tipped 45 degrees toward the camera
  (`STOMP_TIP`), but the 1219 package shipped them untipped (its model is the 0 build); 1219l sets `STOMP_TIP` to 0,
  as in game. How ASBR's bullet frame sits in the world for each skill isn't decoded, so the way's direction comes
  from the clips and the hit boxes. The side's 20 degrees matches attackairb's capsule and RotPitch -20.
- Ring size. ASBR's 0.13 scale of a 50 cm ring would sit inside the foot, so the rings are drawn round each foot as the
  clips show (`GLOW_ACROSS`, `SOLE_GLOW`). The 0.32 / 0.13 stretch is kept.
- Ring colour: aura03's own violet, with aura04's brightness as the mottling. The clips' glow is that violet (median
  (92, 65, 148) over ASBR's stage). aura03 x aura04 would be a dark blue, and how ASBR's shader mixes them isn't
  decoded.
- The streaks are quads behind each foot (2.5 foot lengths), with legline00's texture and colour. ASBR's legline mesh
  stands across the way; the clips' streaks trail along it.
- Flight 10 frames, not ASBR's 12, so the side's last volley lands within its 30 frames.
- Neither ASBR's particle emitters on the volley (the ecmn flight dummies) nor the down runner's legline dust are drawn.
- The feet are footmark00's three (two right, one left), not leg1_l three times: the same foot, flattened.

### Not confirmed in game

- The look of all three moves. Moving a model by handle (op 0x17) is confirmed for the old prints. The new models
  use the same effect shader and blend modes as the foot flames and arms.

### Checks

- `tools/yuya_msc_test.py`: 0 failed. New checks:
  - V neutral: five volleys from path_from - 2 every 4, made at the line's start whatever the charge, half way at 5
    frames, at the full-length end at 10, three in flight at most; charged faster and farther at every angle.
  - V side: five stomp volleys (0x34A003E, never the footmark) at 3 / 7 / 11 / 15 / 19 from the way's top, turned
    down (ZRot 20 x lr), landing on the walk's spot, sole pairs on landing (13 - 29), both facings.
  - U drain: its print is 0x34A002F.
  - The mock's model lives: 13 (volleys) / 40 (soles).
- `tools/yuya_fx_test.py --bank` (on the effect folder as installed, all packages then this one): 0 failed, including
  63 entries, the three models' parts (feet alpha-blended, rings and streaks additive), and the layers along the way.
- `tools/msc_stack_check.py`: 0 problems (tico 449 scripts, globals 101; yuya 2459, 111).
- `tools/port_check.py` over the full install with this package: 0 errors, 62 warnings, 20 notes (as before).

### Build

    python3 -I tools/yuya_fx.py feet BUILT_BANK/yuya.010d0000.efc P220DEC/4fgm01eff1.xfbin OUT_EFFECT
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb

A full `yuya_fx.py bank` build adds 0x34A003E after the onomatopoeia (`add_stomp`). No new script, motion slot or ACMD
command.

## Hit effects and the up special's link (report 2026-12-19)

The user, after installing `yuya_followups_1218`: "Yuya's effects other than Stand on/Off still display the odd
yellow dial effect and don't have correct effects. This includes his aerials and tilts, as well as specials." and "Up
special doesn't connect into its other hits".

### The yellow dial

**What it was.** The heavy hit's ring: set PtcYuyaHitH (bank entry 0x34A0032, ptcl set 45), emitters `ring40_0` /
`ring40_1`. It comes from ASBR's `bd_hitsimblering40f_00` (ecmn.xfbin, ecmn_common_hit02), whose texture
`ecmn_hitring00` is a strip of spikes over white. The first build wrapped that strip round a thick band (0.55 to 0.98
of the half size), coloured white, then gold, then orange, held for 40 frames, at about half ASBR's size. The result
was a thick gold ring of teeth: a dial.

**Where it showed.** The heavy set is the most used one: 198 hit polls in 19 Highway Star scripts and 97 in Yuya's.
That covers Highway Star's tilts, aerials, dash attack and specials (AttackHi3, AttackHi4, AttackDash, AttackAirLw, the
up / down / side specials, attacks4), Yuya's AttackAirF / AttackAirHi / AttackHi4 / AttackS4, and the neutral's
carriers (attack12 / 13 / 100). Only the Stand on / off flashes don't use it, which is what the user saw.

**What ASBR draws** (clip 4744c405, the heavy hit at 2.85 - 3.24 s). A thin line, white, then yellow, then orange.
It is about 27 units across at the start and 33 at the end (1.5 - 1.8 x the fighter's height), and breaks into arcs
over its last third.

**Now** (`tools/yuya_fx.py` RING_BAND / RING_BASE / RING_TEX / RING_SLICES, `hits-redo`):
- a thin band, 0.94 - 0.985 of the half size;
- a 256 px texture;
- three V-scroll slices (ASBR's track: -0.756 over its life). The heavy set is now 16 emitters, eft's most;
- base 27, so 27 -> 33 units across at the call's 0.5 size.

Only the seven hit sets were rebuilt, in place. The set indices, the efc and the shaders are unchanged, and the
textures nobody uses any more were dropped (217088 bytes). Preview next to ASBR's frames:
`heavy_before_vs_asbr.jpg` / `heavy_after_vs_asbr.jpg` (yuya_p15/preview).

### The swing lines

Smash's common AttackLine (0x100008D) was still in 26 of Yuya's effect scripts and 24 of Highway Star's. The first
effects pass put it there, and `hitfx` only replaced AttackImpact. ASBR draws no line on a swing that has no trail of
its own, so it is gone (`yuya_fx.py drop-lines`, and `hitfx` now drops it too). port_check's E3 now counts one Smash
common effect fewer.

### Each move against ASBR

- **Every hit** (tilts, smashes, aerials, specials, Highway Star's moves) draws ASBR's common hit for its strength, as
  before. Only the heavy one's ring changed.
- **The light / medium flashes** are unchanged. Their orange glow (bd_add_particle00: life 16, scale up to 4) stays
  a few frames longer and larger than it looks in clip e3, but it is ASBR's own record, so it is kept.
- **Swings** draw no Smash line. The smears, after-images and onomatopoeia from the earlier passes are kept.
- **The footprint specials** (de1636f6 / a2b16a47 / 5936a200) are another change's work (`yuya_feet_fix_1219`); this
  one doesn't touch them.

### Up special (Stand off): hitlag and the carry

**The causes** (the Stand-off up special, HsOffSpecialHi: three hits on motion frames 34 / 44 / 54; the Stand-on one
has a single hit):
1. **He flew through his hitlag.** `tico.c` yy_travel runs every frame from the pin, hitlag included. After hit 1
   (6%: 7 frames of hitlag) his ACMD, his motion and the victim were frozen while he flew on at 1.15 - 2.3 units a
   frame, so he was 8 - 16 units ahead before the victim could move.
2. **The flight ended before hit 3.** The uncharged flight is 23.5 units at 1 x 1.15 a frame, 20.4 frames, so it
   ended on motion frame 54. The hitlag frames used up its distance too, so it ended about frame 46 and hit 3 never
   came out.
3. **Angle 367 couldn't make up for it.** It gives the victim the hitbox's movement over the frame it hits, eased in
   (docs/native-notes.md "Special angles 365 - 367", read from the code, unconfirmed). On a hitbox's first frame that
   movement is 0.

**The fix** (`tico.c`):
- **In his hitlag he stands still.** `StopModule(0x1)`: no step, no distance used, no frame counted, as Rosalina's
  own Luma and `weapons/flash.c` do.
- **The flight waits at its end until hit 3's window is over** (motion frame 56, `yy_hc_wait`). The 120-frame safety
  still applies.
- **The hits carry their victims** (`yy_hc_mark` / `yy_hc_carry`, `tools/vec_target.py`'s method, the same as
  Sephiroth's up tilt in test 151, which the user confirmed works):
  - A fighter in hitstop or hitstun within a box round hit 1's or hit 2's place, on that hit's frames, is marked. Yuya
    and his teammates are never marked.
  - Each frame neither of them is in hitlag and it is still in hitstun, it is moved a 1 / (frames left) part of the
    way to the next hit's place: forward along his facing, up minus 8 for the body's middle, x his size. It gets the
    air's stage collision for this.
  - So it is there on that hit's first frame.
- The Stand-on up special is unchanged (`yuya_msc_test.py` W).

**The simulation** (`yuya_msc_test.py` UL, `--upb-trace OUT` for the frame-by-frame table; yuya_p15/sim). It runs the
built tico MSC and models the victim:
- a medium body;
- Smash 4 hitlag for both fighters;
- set knockback 50's 20 frames of hitstun;
- Mario's gravity and Smash 4's knockback decay;
- angle 367 three ways: his motion, nothing, or a push away.

The cases are 0% and 100% (the hits before the last are set knockback, so the path is the same), ground and air,
tapped and full charge, up / diagonal / forward, with and without hitlag on him: 144 runs. All three hits land in every
run, on game frames 0 / 18 / 36. With the previous build's tico.mscsb, 24 of 24 flights land hit 1 only: at hit 2
its place is 20 - 46 units from the victim's body (straight up; the reach is about 11), and the tapped flight ends at
motion frame 46.

### Approximated

- **The ring's width and size** are fitted to clip e3. ASBR's call scale and the ring's band width aren't in the data
  read.
- **The carry's place** uses a body middle 8 over the feet, `vec_target.py`'s default, for every fighter.
- **The simulation's victim** is a capsule from 3 to 13 over its feet, radius 4, with Mario's gravity.

### Not confirmed in game

- The ring's look, size and colour.
- That nothing else draws a line on a swing now.
- The up special linking (all three hits) at every percent and charge.
- That he holds still in his hitlag.
- How a carried victim looks.
- That an article's hitlag lasts as long as its victim's, which the carry assumes.
- That the position variables' writes from an article move the victim (the slot reads work from it already).
- A ledge or wall before hit 3 still ends the move early, as before.

### Checks

- `tools/yuya_msc_test.py` (this yuya.mscsb / tico.mscsb): 0 failed, 467 ok. New UL group: the hitlag hold, the
  end's wait, the mark (box, team, hitstop / hitstun, window), the carry (fraction, all the way on the hit, none in
  hitlag or hitstop or out of hitstun), the 144-run simulation, and the previous build's misses. The V flight check
  now plays the motion.
- `tools/yuya_fx_test.py --bank --hitfx --msc`: 0 failed, 134 ok. New checks: the ring's slices and texture, and no
  AttackLine in either effect.bin.
- `tools/msc_stack_check.py`: 0 problems (tico 463 scripts, globals 102; yuya 2459, 111).
- `tools/yuya_specials_acmd_test.py PHASE2/animcmd P220DEC yuya_motions.json`: 0 failed, 46 ok.
- Sm4shCommand round trip: body effect.bin 186 / 186, Highway Star 56 / 56.
- `tools/port_check.py` over phase 1 ... yuya_followups_1218, yuya_feet_fix_1219 and this package: 0 errors, 62
  warnings, 20 notes. That is yuya_feet_fix_1219's own totals; E3 now finds 22 common effects (was 23). New check: W16
  article-travel-hitlag (WARN), which finds the previous tico.c's yy_travel and nothing else in the repo.

### Build

    python3 -I tools/yuya_fx.py hits-redo INSTALLED_EFFECT_DIR ecmn.xfbin OUT        # the .ptcl only
    python3 -I tools/yuya_fx.py drop-lines body/effect.bin OUT/body/effect.bin
    python3 -I tools/yuya_fx.py drop-lines weapon/tico/effect.bin OUT/tico/effect.bin
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb

A full `yuya_fx.py bank` / `hitfx` build gives the same: the ring is built into `hit_pieces`, and `hitfx` drops
AttackLine. No new script, motion slot, bank entry or ACMD command.

## Whiffed hit effects, the neutral's victim, the side and down specials (report 2026-12-19, second set)

### Hit effects on whiffs, on Highway Star

The user: "Yuya and Highway Star in general have hit effects even when not hitting an opponent, and the hit effects
are placed on him or Highway Star rather than where he hit the opponent."

**Cause.** Every hit-effect poll in his scripts (`yuya_fx.py hitfx`) is `Hit_Check(0, 0, 2)`: When 0 is AttackModule
`+0xC8`, "hit since the start", which `0x02C09C0C` ORs in on each connect and only a new status clears (the
AttackModule init, vt +0x2C `0x02C07F7C`, and `0x02C0DEE0`, vtable slot +0x4F4) or `Hit_Reset` / MSC 0x2724
(handler store at `0x02C0BC18`). Highway Star registers the same pinned functions for all 50 statuses, so his status
never changes: after his first connect the record stayed set for the rest of the match, and every later poll fired on
a whiff, at the poll's place (his box, on him). Yuya's own records clear on his status changes.

**Fix** (`tico.c`): his per-frame hook (global14) is now `yy_frame`: the pin, then `yy_hit_log_new`, which clears his
record (AttackModule 0x2724) when his motion changes or its frame goes back (a restart). A real hit still shows: the
poll runs in the frame of the connect, after it.

**Checks:** `yuya_msc_test.py` HL (a clear after each new move, a restart, back to the wait; none mid-move); F (global14
is `yy_frame`). `port_check` **W17 article-hit-since-start** (a bug class: an article with pinned statuses whose effect /
game scripts poll Hit_Check / Hit_Get "since start" and never reset it): fires on the old tico.c with the Dec 19 effect
file (27 scripts), silent now; catalogue row in docs/ultimate-port-guide.md.

**Placement:** a real hit's effects are drawn at the poll's box centre, not the contact point (Smash gives the MSC /
ACMD no contact point). Approximated.

### Highway Star's magenta glow (fixed in 1219i)

The user: "Highway Star glows magenta after hitting an opponent with a normal attack until hitting them again. It also
seems to happen randomly on some attacks." First read here as his aura recoloured (with Rosalina's bank read as
PtcYuyaNone): wrong, that was his own bank 0x34A. It is Luma's native twinkle, Rosalina's TwinkleAttack, from her bank
0x327: see "Highway Star's magenta glow and cut-short hitboxes" below.

### The pink sphere in the Stand on / off clip

It is Yuya's own shield bubble (player 1's red): the toggle is shield + special, and the sphere shows only when shield
was held between the Stand going on and off (the second Stand-on in the clip has none). Not a Luma / Rosalina effect:
left as it is. The flashes themselves ("a visible dial ... a large wave of light") wait for the ASBR particle code.

### Stand-on neutral special: the victim in front of Highway Star

"Stand on neutral special isn't aligned with the opponent when hitting them." The victim hangs on Yuya's ThrowN
(StandOnSpecialNHit, ThrowF 0x78), which was constant at 6.46 forward / 11.07 up; Highway Star plays HsSpecialNHit
(motion 148) at 6.403 forward (vl preset), and his fists reach 4.1 (frame 17) and 7.6 (49 / 73 / 97) farther: the
victim hung inside his body. ASBR's spa_08_hit holds him in front of the fists.

**Fix** (`tools/yuya_nhit_hold.py`, data): ThrowN's forward place in FitRosettaBodyMainD00StandOnSpecialNHit.omo is
6.403 + the farthest fist + 2.0 on each hit frame (12.507 / 15.990 / 16.009 / 16.008), linear between, held before
the first and after the last; height and turn kept. Only that entry of the 326 differs.

    python3 -I tools/yuya_nhit_hold.py BODY_MAIN.pac TICO_MAIN.pac BODY.vbn TICO.vbn OUT_BODY_MAIN.pac
    python3 -I tools/yuya_nhit_hold.py --check OUT_BODY_MAIN.pac TICO_MAIN.pac BODY.vbn TICO.vbn   (gaps 2.00 x 4)

Approximated: each victim's own thrown pose offset (ThrownF) is not known; 2.0 clears the fist. Test NH: Highway Star
at 6.403 on motion 148 through the move.

### Stand-on side special: no gravity once released

"Please make Stand on side special not have gravity for Highway Star after being released." From the release
(FOLLOW_OFF, game 1.6) to the glide back (GOBACK, game 51.43, 12 frames) he now holds the height he was released at
and goes on from where he was, whatever Yuya does (`tico.c` `yy_sr_*`: anchored at the release, blended into the glide
back). Test SG (0x25F / 0x260, Yuya falling 0.8 a frame and drifting 0.3): height constant from frame 2 to 51, x
monotone, the glide back descends onto Yuya; the Stand-on up special still follows.

### Side special (Stand off): soles only on a floor

"Please make it so side special only does the flat foot effect if it touches a floor." A landing's sole pair
(EffYuyaFootSole, MSC only: no tico effect script draws 0x34A002F) is left only where a ground ray from the stomp's
spot (3 up, down `yy_fs_sole_reach()` 4 x his size, platforms too) finds a floor, at the floor's height; none in the
air, over a gap or off the stage. Test: 5 on the stage at 0.5, 5 on the platform at 30.5, none off the stage or 60 up.

### Down special (Stand off)

"Please fix down special" (the clips: our prints small and in the air, no hit, nothing on the victim; ASBR's run on
the ground, a burst on the victim, then a purple glow on his chest).
- **On the ground.** The runner starts on the floor under its place at once (a ground ray down 80 x his size,
  platforms too: ASBR's action 0 walks the ground), so sent from the air or over a platform it runs there. Along a
  leap its prints go on the floor under it (`yy_fd_print_y`, down 40); none over a gap. Speed 1.5 (spa01 Velocity 30)
  as before; a print every 6 frames (stand-in).
- **The arrival is a hit.** ASBR's action 1 SkillAttack: Amount 0, HitStop 0, DAMAGE_ID_SMALL_UC (a flinch), Strength
  Low, GuardImp, hlthId 78 (the drain). By `yuya_acmd.py`'s rule: 0.5 %, 361, KBG 80, BKB 30; unblockable, no
  hitlag, indirect, kick, no native graphic. One frame's box over the victim's body (`yy_fd_strike`: bone 0 at his
  offset, capsule 4 - 12 up, radius 6), cleared by the cling's next frame. ASBR's burst (PtcYuyaHitL 0x34A0030) at
  his spine. The drain then runs as before (2.3.3 values).
- **The scent mark.** One looping particle set kept on the victim's chest (9 up) for the whole drain (`yuya.c`
  `yy_dr_mark`): requested with its colour (EffectModule 0x272C), moved by handle every frame (0x17), made again after
  a clear-all (0x1A), ended by handle at once (0x8) whenever the drain stops (`yy_fp_modes`, `yy_mode_reset`: KO,
  Yuya hit, the Stand on, a special, the reset's entry). **Stand-ins until the ASBR particle code is read:** the set
  (Highway Star's Stand aura 0x34A002D), its colour (x (0.47, 0.57, 10): the aura's gold to aura03's violet #7566E0)
  and size (0.8), the print size (x his size, unchanged).
- Tests (V / U): on the floor at once from 25 up; on the platform from it and from 50 over it (prints at 30.3); leap
  prints on the floor, none in the air; the hit box's values, still out at the frame's end, the burst at (40, 8); the
  mark made once, on the chest, remade after a clear-all, ended when Yuya is hit and when the victim is KO'd.

### Checks and build

- `tools/yuya_msc_test.py`: 0 failed (new: RS2, HL, SG, NH, the side soles, the down special's ground / hit / mark).
- `tools/msc_stack_check.py`: 0 problems (yuya 2465 scripts, globals 112 of 128; tico 478, 110).
- `tools/port_check.py` over the full install with this package: 0 errors.

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb

No new script, motion slot or ACMD command (ModAnimNames.txt and Sm4shCommand unchanged).

## The flashes, the hits and the down special from ASBR's particle code (report 2026-12-19, second set)

`docs/asbr-particle-code.md` (the particle code and records read; its section 7 is the change list) applied with
`tools/yuya_fx.py fx-redo` (the hit sets and the Stand flashes made again in a built bank's .ptcl), `drop-ink`
(Highway Star's scripts) and `write_soles` (EffYuyaFootSole). Sizes are the records' keys x the billboards' own
meshes (cm / 10), read with `tools/asbr_eff_info.py --group-scale`.

### Stand on / off flash (PtcYuyaStandOn / Off, 0x34A002A / 2B)

- Keys are half sizes in units at scale 1.0 (the doc: the flashes measure at 0.95 - 1.0, not standAuraScale 0.8); eft
  quads are +-0.5, so `BILL` = 2 / `FLASH_CALL` (tico.c calls them at Highway Star's 1.15). The first build's `BILL`
  10 x 0.8 read the header's 50 (a time step) as a size.
- Ring: a line (inner 0.9918 of the outer: `ring_line`, rows v 0.958 - 1.0 of hitring00, binarised: no blend, cut by
  alpha), radius 12.86 -> 14.14 @0.477 -> 15.43 over 24 frames from frame 2; white -> (0.918, 0.875, 0.705) @0.545 ->
  (0.749, 0.728, 0.162); V offset -0.075 a sample (one every 2 frames) to -0.75 at frame 20, held. Off: 16.07 -> 9.64
  @0.408 -> 3.21 over 20 frames from frame 3, V -0.75 -> -0.267 by frame 10. 6 emitters each (the scroll in steps).
- Glow: half 9 -> 12 -> 15 (on; off 15 -> 12 -> 1.5), (0.851, 0.911, 1), alpha 0.518 -> 0 faded over the last 30 %,
  additive. This was the "large wave of light": the first build's 48 -> 80 were full widths, so 2.7x (the doc's
  5.3x reads them as half sizes).
- Shock: alpha blend, on x 10.6 / y 12.3 -> 14.9 / 17.2; off 4.25 -> 6.38 from frame 14; V 0 -> 0.8, scale 1 -> 4 by
  frame 12. Black lines: 8 over 11 frames (off 12, from frame 5), 8 frames each, on a 5.6-unit circle (eft has no
  sphere volume for billboards here: a circle). Flames: 4 (on) / 5 (off) fans (`flame_fan`: aura02's mask x aura04's
  strands, from the centre up), the size factor (1 + rand) as its mean 1.5, ASBR's alpha keys.
- `FADE_TAIL` is gone: each piece fades only as its record does (`asec`).
- Previews (`tools/yuya_fx_preview.py flash`): the first build, this build and the records drawn the same way, and
  the ASBR clip (flash_asbr.mp4). The rebuild matches the records but for the stepped scroll.

### Hits (PtcYuyaHit* / PtcYuyaInk*, 0x34A0030 - 36)

- Half sizes in units at the call's `HIT_CALL` 1.1 (measured; the doc's section 4): `HIT_BILL` = 2 x 1.1 / `HIT_SIZE`
  0.5 (the scripts' call size, unchanged). The first build drew 5 units x the key wide: 1.5x ASBR's, not the doc's
  3x (eft's quad is +-0.5: its 10 x 0.5 was a full width).
- Each piece's middle times, fades and spawn times from its record: the 66 / 100 ms pieces (star05, sparks, smoke,
  shock; splash / ink) 2 / 4 frames after the 33 ms glow (on the hit frame); the heavy ring a line as the flash's
  (`ring40`); the spikes (bd_hitsimble06, dst 177) alpha blended.
- **Highway Star's hits draw no ink**: his own hit, 4hws01eff1's `4hws01_eff_hit01`, is hit00 with its splash / ink
  records never emitted (their only key a stop). `yuya_fx.py drop-ink` takes PtcYuyaInk* out of his effect.bin (251
  calls), and `hitfx` no longer writes them for him (`hit_effect_cmds(..., ink=False)`); Yuya's own hits keep theirs.
- **Fitted to the clips where the data drawn by eft looked wrong** (the coordinator's review of the compare; clips e3
  and 4744c405):
  - The smoke (bd_hitsimble07) showed as big grey smeared squares: ASBR draws smoke_line00's cell (a streak along its
    left edge) on the billboard's own +-59.2 cm mesh, whose UV layout isn't decoded; on eft's flat quad the cell's
    borders showed. Now `smoke_puff`: the streak wrapped round the centre over a soft disc, 0 at the quad's edges;
    white (0.95), alpha 0.75 -> 0.6 -> 0, half 8 -> 9 -> 10 units (the clips' burst; the data's 17.7 -> 20.1 is the
    quad's).
  - The stars and streaks read orange and thin; ASBR's read bright yellow with a white core (glare / bloom we don't
    have). The glow's colour keys whitened toward its core ((1, .9, .55) -> (1, .75, .25) -> (1, .8, .15); data
    (1, .559, .235) -> (1, .749, .216) -> (1, .898, .22)); the spike star (`HIT_STAR_BASE` 40, 1.5x the earlier clip
    fit of 27; the data's 135 cm x key x 1.1 would be ~59), the spikes and the long spikes yellow (1, .95, .55) ->
    (1, .8, .2) -> (1, .6, .08), additive (their material is dst 177: alpha blend); the sparks and line01
    `HIT_YELLOW` (1, .85, .3).
  - Streak length: the spikes at the least of x (1 + rand) along (the mean 1.5 made the heavy ones ~26 units; the
    clips' 13 - 17), the long M / H spikes at half the data's (12.6 -> 21 units).
- Kept as the data: the glow's sizes, the white star (hit_effect00), the ink, the heavy ring.

### Down special (Stand off)

- `4hws01_eff_hit01` in 4fgm01eff1 (the arrival burst) is the same records as above: PtcYuyaHitL with no ink, as
  tico.c already calls it. Unchanged.
- The prints (`write_soles`, EffYuyaFootSole 0x34A002F): footmark00's feet (26.4 cm) at cm / 10 (`SOLE_SCALE` =
  0.1 / `FOOT_SCALE`: 2/3 of before; the volleys keep `FOOT_SCALE`), each in aura03's rings scaled so their outer
  edge is footprints01's glow (record 1, ecmn_bd_particle01: a +-15 cm disc at keys 0.05 -> 2 @0.169 -> 3, so a half
  size of 3 -> 4.5 units; `SOLE_GLOW_HALF` 3.75). Approximated: a ring round each foot rather than ASBR's soft disc
  emitted along the trail (a model effect has no emitter), aura03's violet rather than the record's (0.294, 0.196,
  0.784), the spacing (`SOLE_STEP`; footprints01's trail positions are in its model, not decoded).
- The runner (`4hws01_eff_spa_bullet00_lp`) is a walking leg model (4hws01leg1_l / _r) in aura02 glows, not drawn
  here (the prints and EffYuyaFootFlame stand for it). The scent mark stays a stand-in: hlthId 78's effect is not in
  4fgm01eff1.

### Where the doc and the clips disagree

- The flames: at their mean size factor the fans are 9 - 18 units tall at key 1; the clip's are about 5 - 6 units over
  Highway Star's head. Built from the data; check in game.
- The hits' smoke, star, spikes and colours (above): fitted to the clips.
- The glow's "5.3x" and the hits' "3x" in the doc are 2.7x and 1.5x (eft's quad is +-0.5).

### Checks

- `tools/yuya_fx_test.py` (pure, `--bank`, `--hitfx`): 0 failed. Its flash checks now test the doc's reading (6 ring
  parts, V -0.75 at frame 20, `BILL` 2 / 1.15, the ring's radii and spawn, no `FADE_TAIL`, the end shock at frame 14,
  8 black lines), that Highway Star's hits carry no ink, and the smoke puff (0 on its border, round).
- `tools/port_check.py` over the full install with this package: 0 errors (62 warnings, 20 notes).

## The endless Luma whirl, the Stand-on stop, diag 3 (report 2026-12-19, third set)

### The log of diag 2 (Cemu, RPXHash 0dee0638; package yuya_fixes_1219b)

583 `S4YR2` lines: gx2 96 (its cap, all at the match start: Cemu's 160 GX2RSetAttributeBuffer warnings, buffers
0x64840 / 0x5E7C0 / 0x66F30, ra1 the outline shell cave, ra6 CPUSkinningManager: the known match-start burst, none
at the end), req / made 200 each, mot 26, snd 19, fst 16, gxc 16, kal 6, col 3, rst 1; no yv / yw / yp (the reset's
dump found no live entry), no kill / free / rsv. The session: the Stand-off neutral (Highway Star's motions 0xA, then
0xB with snd 0x4A4004B), side specials (motion 0x10, 0x4A4004A), down specials (the scent mark's col lines), the
kill-all and the reset (03:48.1 / .2), Yuya walking, a run's brake (snd 0x4A4000B: Rosetta's dash_stop on Yuya's own
SoundModule, benign), shield (fst 1B), the Stand toggle (fst 1D, 03:49.700) and in the toggle's MSC frame (03:49.767)
the flash 0x34A002A (h 0x11C), the gion 0x34A003D (0x100011D) and the aura 0x34A002D (0x300011E). The log ends there.
Highway Star's MSC changes his motion (0x24) right after the aura, in the same call (yuya_msc_test's replay of that
frame: the aura's 0x2712, EffectModule 0x30, MotionModule 7, WorkModule reads, AttackModule 0x2728 / 0x2726 /
0x272E, then MotionModule 1 0x24); the `mot` hook (its cap had room: 2 of MOT_A's 160) never logged it. So the game
stopped in that frame between the aura's request being made and his motion change, at the first Stand-on of the
session. Cemu logged no exception: the main thread hung (the sound kept looping). Not reproduced: the MSC's calls in
that frame are the same after any neutral / side / down special, mid-move or after it, as on a fresh Stand-on; the
cause is not known. The col lines are all the scent mark's own colour (yuya.c yy_dr_mark): nothing about the magenta
glow in this session.

### The endless whirl (fixed)

"Neutral special causes an infinitely whirling Luma sound" (Stand off). The low release's carrier is Luma's Attack100
(Highway Star's motion 0xB); its sound script, kept from Rosalina's, plays `Transient_Sound_Effect` 0x4A4004B
(snd_se_Chico_Attack100, row 0x4A4 = Rosetta's se bank, label 0x4B: the rapid jab's loop). Transient is PLAY_STATUS:
the game stops it at a status end, and Highway Star's status never ends (tico.c yy_register pins every status to
yy_main), so it played for ever, through a Training reset too: the "Luma's moving sound looping" in every crash report.
The up / forward / side carriers played Luma's one-shot swings (0x4A40049 / 4A) from the hidden Stand as well.
- `tools/yuya_hs_sound.py` (tico sound.bin): every Transient_Sound_Effect out of every script, and every sound out of
  the carriers (attack12 / attack13 / attack100 / attackairb, the mtable's crcs checked): 6 commands.
- `tico.c` yy_snd_guard, every frame (Stand on or off, hidden, any mode, after a reset): 0x4A4004B stopped if it plays
  (SoundModule 0x271E / 0x2714, as Luma's own code stops his), for an old sound.bin or a loop already running.
- `yuya_msc_test.py` SN; `port_check` W18 article-status-sounds (a pinned article's PLAY_STATUS sound with no MSC stop:
  ERROR; the install before this package has two).

### Diag 3 (`tools/diag_yuya_reset3_cave.py`, `S4YR3`)

Diag 2's lines with higher caps (MAX_LINES 6000, gx2 96 before the first reset and 160 after, MOT_U 48), plus:
- `hbo` / `hba` / `hbc`: a heartbeat at the battle frame's objects phase (0x02FF4F38), eft's calc start (0x02D88C18)
  and end (0x02FF54A8): every frame for 300 frames after a reset and after each Stand flash request, else every
  0x200th; the last one says which phase a stop is in.
- `efr`: the return of each MSC EffectModule call (0x030B2D0C), 48 after each reset / flash request: whether the
  aura's request and the 0x30 after it came back.
- the fighters' dump (yv / yw / yp) again 30 frames after each reset and at the frame after each flash request.
Hook sites checked: rpx_reloc_at on the three exes, check_gameplay_sites 0 of 3631 differ (0x02FF4F48 / 4C are 0201's
sites, so `hbo` sits at 0x02FF4F38), check_loaded_words 0 ERROR. `tools/diag_yuya_reset3_test.py` runs every hook in
unicorn on the diagnostic exe and the release it was built on (0 failed).

## Borrowed moves (request 2026-12-19)

Nine moves taken from other fighters, for the slots ASBR's data leaves empty or the user wanted changed. The user's
words: Highway Star: "ZSS up air for up air, Ganon up smash for up smash, Ganon forward air backwards for back air,
Peach up tilt (ignore the dress) for up tilt"; Yuya: "Captain Falcon down air flipped with his legs above his head
quickly for up air, Donkey Kong back air for back air, Bayonetta F-tilt 2 for up tilt, Fox up smash for up smash",
then "Please make forward tilt into Little Mac's jab 2".

| Slot | Source (Smash 4 files) | Frames (source) | Cancel (vl group 1 byte 2) |
|---|---|---|---|
| Yuya up tilt, AttackHi3 0x5C (was ASBR's 5L) | Bayonetta AttackS32 (forward tilt 2) | 63 (78, her frame durations 0.6 / 0.85 baked) | 40 (her 52 on the baked frames) |
| Yuya forward tilt, AttackS3 0x58 (was Rosalina's) | Little Mac Attack12 (jab 2) | 38 | 22 |
| Yuya up smash, AttackHi4 0x63 + hold 0x64 | Fox AttackHi4 / AttackHi4Charge | 60 / 61 | 56 / 0 |
| Yuya back air, AttackAirB 0x6A + landing 0x6F | Donkey Kong AttackAirB / LandingAirB | 50 / 31 | 32 / 0 |
| Yuya up air, AttackAirHi 0x6B + landing 0x70 | Captain Falcon AttackAirLw / LandingAirLw, flipped | 55 / 31 | 45 / 0 |
| Highway Star up tilt (tico attackhi3 0x14), Yuya StandOnAttackHi3 0x267 | Peach AttackHi3, the dress left out | 40 | 38 |
| Highway Star up smash (tico attackhi4 0x1A), Yuya StandOnAttackHi4 0x268 (held: 0x268 too) | Ganondorf AttackHi4 | 55 | 42 |
| Highway Star back air (tico attacks4hi 0x16), Yuya StandOnAttackAirB 0x269 | Ganondorf AttackAirF, turned round | 60 | 45 |
| Highway Star up air (tico attackairhi 0x11), Yuya StandOnAttackAirHi 0x25A (was S_8L held) | Zero Suit Samus AttackAirHi | 74 | 34 |

Blend (byte 1) 4 on the two tilts (the sources' 0: a combo's second hit starts from the first's last pose, here from
his idle); every other new row 0. Landing lag (MSC, `yuya.c yy_land_lag`, read by the LandingAttackAir status in place
of the param): back air Stand off 18 (Donkey Kong's) / on 22 (Ganondorf's forward air), up air off 11 (Captain
Falcon's down air) / on 9 (Zero Suit Samus's up air); the other aerials read the param as before.

### How each was made (`tools/yuya_borrow.py`)

- **Motions** (`motions`): the source's animation retargeted onto Yuya's or Highway Star's skeleton
  (R_tgt = R_src . inv(R_src_bind) . B . R_tgt_bind per bone, the chains aimed bone by bone; positions x k, the hip
  height ratio), written over the slot's .omo in motion/body or motion/tico main.pac; the three new StandOn body
  motions appended to body/main.pac. The root moves the fighter (move flag 0x4) on AttackS3 / AttackHi3, whose sources
  travel (Little Mac's jab 2 1.2 units, Bayonetta's forward tilt 2 12.3): exe step `yuya_motions3` sets it.
  - **Falcon's down air flipped**: turned about his side axis, 0 -> 180 degrees over source frames 0 - 6 (quick, as
    asked), held, back to upright over 24 - 40, so the stomp is a kick over his head; its spike angle 270 -> 90 (the
    other hit's 361 kept).
  - **Ganondorf's forward air "backwards"**: turned about the vertical axis (not played in reverse), 0 -> 180 over
    frames 0 - 5, back over 44 - 56; Highway Star's place moves behind Yuya over the same frames (`tico.c
    yy_bair_side`); his hits FacingRestrict 4 (launched the way they strike: behind Yuya).
  - **Peach's up tilt**: her dress / skirt bones have no counterpart and are left out; the arms, head and legs as hers.
  - **Yuya's body in Highway Star's moves** (the Stand-on slots 0x267 - 0x269 and 0x25A): his own Stand-on clips,
    re-timed so their command pose lands on Highway Star's first hit: up tilt from StandOnAttack11 (hit 3 -> 9), up
    smash from StandOnAttackS4S (hit 11 -> 21, its charge frame 8 -> 10), back air and up air from StandOnAttackAirN
    (hit 7 -> 14 / 6). His HS_* proxies follow Highway Star's motion.
- **Scripts** (`scripts`): the source's game script on our frames (Bayonetta's frame durations baked), hitboxes moved
  to the matching bone (the standard 26 joints; Highway Star's 14 at 2001 +), offsets through the bind rotation x the
  limb ratio (leg / arm chain length, else k), sizes x the limb ratio x 1.15 / the source's model scale (hit radii
  aren't scaled by a fighter's model scale; Yuya's 1.15 is in the value; Highway Star's posture 1.15 scales his in
  game, so his are x the ratio / the source's scale only). A bone-0 hit stays on bone 0, its offset x k (Fox's low
  front hit, Peach's overhead sweep), except in the flipped / turned moves, where it is anchored on the source bone
  nearest to it on its frame. Damage, angle, knockback, hitlag, SDI and active frames are the source's; shield damage
  clamped at 0; Highway Star's magic / fire hit types (Peach, Ganondorf) become punch (SFX 1, type hand). Kept flags:
  the aerials' landing-lag window (0x2100000D) and the smash charge frame (0x2100001B); the jab / combo flags are
  dropped (Little Mac's 0x21000011 / 13 / 0D, Bayonetta's). The chain's knockback prologue (`tools/yuya_chain_acmd.py`)
  on the tilts and smashes, not on the aerials. Highway Star's flags and sounds are on Yuya's StandOn script beside
  his move.
- **Effects / sounds**: the source's own effect bank and voices dropped; kept the common swing arcs / flashes (the
  up smash flash, Little Mac's arc 0x1000090, Zero Suit Samus's 0x100008E, the up tilt's dust); no dust or cracks on
  Highway Star (he floats); the hit polls Yuya's ASBR hit effects (`yuya_fx.py hit_poll`, Highway Star without ink).
  Sounds: the common swings 0x6E / 0x6F (Yuya's sound scripts; for Highway Star's moves his StandOn one), the up
  smash's hold sound 0x11C stopped on the release; Highway Star's sound scripts for the four slots empty (no Luma
  swing, port_check W18).
- **Exe** (step `yuya_motions3`, `tools/yuya_motion_cave.py --stage 3`, region 0x04C3D000 - 0x04C43000): kind 0x4A's
  motion table copied again with 0x267 - 0x269 appended (0x26A entries) and the move flag on 0x58 / 0x5C; tico's 150
  entries copied, none new (his four moves use Luma's slots). Diag 3's cave moved past it (0x04C43000 - 0x04C46000).
- **vl** (`vl`): group 1 to 0x26A rows (the new rows copied from 0x5C / 0x63 / 0x6A, then the values above).
- **MSC**: `yuya.c` yy_standon_motion 0x5C -> 0x267, 0x63 / 0x64 -> 0x268, 0x6A -> 0x269; the up smash hold
  publishes 0x268 for Highway Star's held pose (yy_smash_hold); yy_land_lag. `tico.c` yy_hs_motion pairs 0x25A / 0x267
  / 0x268 / 0x269 with 0x11 / 0x14 / 0x1A / 0x16; the back air's place (yy_bair_side), the follow / charge shake on
  0x268. Highway Star's AttackAirB (tico 0x10) stays the Stand-off side special's footprint carrier, so his back air
  plays Luma's unused AttackS4Hi (0x16).

### Hits

Frame = the game frame it starts on.
- Yuya up tilt (Bayonetta): f12, 3 % angle 43 KBG 25 BKB 60 and 3 % angle 75 KBG 25 BKB 58, capsules size 6.21 on bone
  0 (hers 7, k 0.794); 1 frame; her Set_Weight_Hitbox kept. Her forward tilt 2 is a combo hit: weak on its own.
- Yuya forward tilt (Little Mac jab 2): f2, 2 % angle 80 KBG 80 BKB 10, size 4.81 on RArmJ and a 3.25 capsule on bone 0
  (his 4.5 / 2.5), 2 frames. Jab-combo values: on its own it pops the foe up a little (the user may want them changed).
- Yuya up smash (Fox): f9, 16 % angle 80 KBG 94 BKB 30 on RKneeJ (6.66 and 9.26) and 14 % on bone 0 (2.96, low in
  front); f11 late 11 % angle 361 KBG 100 BKB 10 (6.66 / 7.64); charge frame 4, head intangible as Fox's.
- Yuya back air (Donkey Kong): f8, 13 % angle 361 KBG 97 BKB 20 on LFootJ 7.18 / LKneeJ 5.13 / HipN 4.48; f10 late
  8 % KBG 100 BKB 10; landing window 8 - 32.
- Yuya up air (Captain Falcon, flipped): f17, 14 % angle 90 (his 270) KBG 100 BKB 10 on RToeN 5.81 and 14 % angle 361
  BKB 40 on RKneeJ 5.91; landing window 5 - 40.
- Highway Star up tilt (Peach): f10, 8 % angle 94 KBG 84 BKB 40 (8.96, overhead) and 10 % angle 92 BKB 65 (a 5.60
  capsule), both on bone 0.
- Highway Star up smash (Ganondorf): f22, 24 % angle 85 KBG 71 BKB 40 (LLegJ 6.16), 24 % angle 78 (LLegJ 4.11), 21 %
  angle 75 KBG 75 (bone 0, 4.86); charge frame 11 (Yuya's StandOn script); held, Highway Star holds his pose and shakes.
- Highway Star back air (Ganondorf forward air, turned): f15, 17 % / 18 % angle 361 KBG 93 BKB 20 on RArmJ (2.63 /
  3.61: his arm ratio 0.63), hitlag 1.1 on the sweet spot, FacingRestrict 4; landing window 8 - 56.
- Highway Star up air (Zero Suit Samus): f7, 6.5 % angle 80 KBG 125 BKB 30 on RFootJ 4.67 and RLegJ 3.65 x 2; landing
  window 1 - 26.

### Approximated / not done

- The retarget keeps the sources' bone motion; limbs of other proportions (Ganondorf's long arms on Highway Star,
  Donkey Kong's on Yuya) reach less far, and their hitboxes are scaled down with them.
- A bone-0 hit's offset scaled by k in model units (as a joint's): whether the game scales bone-0 offsets by the
  model scale isn't checked.
- Blend 4 on the tilts is ours (the sources' 0 follows their combo's first hit).
- Highway Star's back air leaves the back of Yuya over 5 frames and returns over 12 (ours: the source has no Stand).
- Not checked in game.

### Checks

- `tools/yuya_borrow_test.py` (new; game data: -I): every motion in its slot, finite, unit quaternions, no bone
  turning much faster than the source's fastest, the grounded moves' feet on the ground, hits on the source's frames
  with the source's values, each bone-anchored hit's direction from the hips the source's (cos >= 0.8; the flipped
  kick's above, the turned chop's behind), the StandOn bodies on Highway Star's hit, shield damage >= 0, only common /
  Yuya's effects, only the common swings, Highway Star's sound scripts empty, the chain prologue, the flags, the
  mtable, the vl rows: 177 checks, 0 failed.
- `tools/yuya_motion_test.py --stage 3` (with the mtables and vl): 0 failed; `--stage 2` on the chain's stage-2 output
  reproduces d0e095e6.
- `tools/yuya_msc_test.py`: 0 failed (new BM: landing lag on / off, the hold on Highway Star, the back air's place,
  the new pairs); `tools/msc_stack_check.py` 0 problems; `tools/yuya_fx_test.py --hitfx`: 0 failed.
- Rollback: check_gameplay_sites 0 of 3631 differ, check_loaded_words 0 ERROR (release and diag 3),
  `rpx_reloc_at.py` on every changed word: no relocation in v288, be400445 or d0e095e6.
- `tools/port_check.py` over the full install with the package: 0 errors, 62 warnings, 20 notes (as before; S7 now 12
  base moves, was 16).

    python3 -I tools/yuya_borrow.py motions SOURCES BODY_VBN TICO_VBN BODY_PAC TICO_PAC MOT
    python3 -I tools/yuya_borrow.py scripts SOURCES MODEL MOT ANIMCMD OUT
    python3 -I tools/yuya_borrow.py vl fighter_param_vl_yuya.bin OUT_VL
    python3 -I tools/yuya_borrow.py preview SOURCES MODEL MOT PREVIEWS --animcmd OUT
    python3 tools/exe_chain.py BASE cross_f.rpx      (step yuya_motions3)

## Diag 4 and the A / B builds (report 2026-12-19: the Reset freeze, test A)

**Diag 3's log** (Cemu hash 3000004d: diag 3 rebuilt on the borrowed moves' exe a9ff5d8f; test A, the user pressing
Training's Reset): the Stand on / off three times (on flash 34A002A, onomatopoeia 34A003D, aura 34A002D made, every
`efr` returned, Highway Star's motions 3D -> 24 -> 8A -> 3D, the off flash 34A002B; the late dumps sane: VAR_24 1 / 0),
the Stand off from the third. Then Reset: `hbo` (the objects phase) stops (its frame function runs with its skip flag
set in a reset's frames), `hba` / `hbc` go on for nine frames, the kill-all twice and `rst` (as in diag 2's reset),
the re-entry (Highway Star's motion 3D twice, the four fighters' statuses -1 -> 0), two more `hba` / `hbc` frames, and
the log ends: no Cemu error, no GX2 warning (Cemu's own bad-offset lines only at the match start), no efr (no MSC
EffectModule call after the reset). The main loop stopped between a frame's eft calc end and the next one's start: the
draw, the GPU's sync, the next frame's start. With diag 2's log (a reset with the Stand never shown went through, the
first Stand-on after it hung in its frame) the pattern is: **Highway Star shown at some time, and a Training reset, in
either order**. Highway Star's MSC after a reset does what it does in a fresh match (yuya_msc_test RS / RS2), so what is
left is native: his model's draw or the Stand effects across the reset. Not pinned.

**Diag 4** (`tools/diag_yuya_reset4_cave.py`, `S4YR4`, on a9ff5d8f; cave 0x04C43000 - 0x04C47000): diag 3 with higher caps
(MAX_LINES 20000, HB_MAX 9000) plus `fra` (the battle frame function's start 0x02FF4E00 and its skip flag) and `drw`
(each polygon part NU's command thread draws, NU::CommandDrawModel's execute 0x037173EC: the command, its vertex
declaration, its mesh name object, instances, sub-draws, LR) for 8 frames after each reset and 3 after each Stand flash
request (two caps, so the toggles can't use up the reset's lines). Checks: rpx_reloc_at exit 0 on v288, be400445,
d0e095e6 and a9ff5d8f; check_gameplay_sites 0 of 3631 differ (0x02FF4DF8 itself is a rollback cave's entry, so `fra`
sits on its mflr); check_loaded_words 0 ERROR; `tools/diag_yuya_reset4_test.py` 0 failed (unicorn). Cemu hash 6b43af8b.

**A / B builds** (`tools/yuya_ab_variants.py`, TEST ONLY tico.mscsb): `nomodel` never shows Highway Star (every
VisibilityModule show made 0), the effects as released; `nofx` shows him, no Stand effects (yy_fx_flash / gion / aura
empty). `--check` replays the Stand on / off on each. Which one stops the hang says model or effects.

## ASBR sound effects (request 2026-12-19)

"Add his ASBR sound effects." Sound effects only: **ASBR's player bank is voice**. `4fgm01_pl.xfbin` (PL_4fgm01:
`S_PL_atk*`, `skill_*`, `styleOn / Off`, `hha`, `dmg`, `dead`, `clash` ...) and Highway Star's `S_STA_atk*` are spoken
lines (voiced runs at 150 - 450 Hz with gliding pitch, split by fricatives: syllables, in their spectrograms), and
ASBR's sound event tables pair each move's battle SE with one of them. So the two separate cleanly: only ASBR's common
battle bank (`sound_cpk/PC/battle.xfbin`) is used, and Yuya's voice bank and voice clips are unchanged.
`tools/yuya_asbr_sound.py` does all of it (package `yuya_asbr_sounds_1219g`, after `yuya_borrowed_moves_1219d`).

### Where each sound and frame comes from

- **Sound event tables** (`4fgm01_ev.xfbin`, `4hws01_ev.xfbin`, the `player/*_ev.bin` chunk: 202-byte records,
  strings obfuscated `~(c ^ "sndev.xfbin"[j % 11])` then each 4 bytes reversed): the SE name, the anm frame (u16 at
  +0x2C, 30 fps), the anm, the event `PL_ANM_*`. The event names the clip; a slot whose `yuya_motions.json` entry is
  that event takes the sound at game frame = sum of anm frames x 2 / rate over the slot's baked rates. Below, "ev N"
  is the record number.
- **Skill objects** (`data/spc` `4fgm_skl_*.xml`, `<SoundEffect>`): the side special's bullet, the neutral's release
  bullets, the down special's footprints (`S_4fgm_walk`, repeat 0, interval 10 ticks; ticks are 1/30 s).
- **The Stand's toggle**: ASBR's common `S_std_appear` / `S_std_disappear` (by name; his entry event plays
  `std_appear` as Highway Star comes out).
- **GUESS**: no ASBR event for the move (the borrowed moves, and the Stand-on dash attack, whose event is voice only):
  an ASBR swing of the same weight on the frame the move's common swing had.
- The smashes take their swing on the charge's release (where their hold sound stops), not ASBR's frame 1: ASBR has
  no charge.

| Script (body sound.bin) | Sound (battle.xfbin) | Game frame | Source |
|---|---|---|---|
| Attack11 / Attack12 | S_swing02 | 1 | ev 4fgm01 #9 ATK_5M |
| AttackLw3 | S_swing02 | 1 | ev #15 ATK_2M |
| AttackS4 | S_2jsp_swing3 | 7 | release (ev #11 ATK_5H) |
| AttackLw4 | S_swing06 | 10 | release (ev #17 ATK_2H) |
| AttackAirN / F / Lw | S_swing01 / S_swing06 / S_swing02 | 1 / 4 / 2 | ev #19 / #23 / #21 |
| AttackS3, AttackHi3 | S_swing01, S_swing04 (in place of 0x6E) | 5, 8 | GUESS (Little Mac's / Bayonetta's) |
| AttackHi4, AttackAirB, AttackAirHi | S_swing06, S_swing06, S_swing02 (in place of 0x6F) | 8, 7, 16 | GUESS (Fox's / DK's / Falcon's) |
| Catch / CatchDash / CatchTurn | S_swing01 (common grab 0x6C and its stop dropped) | 1 | ev #25 / #25 / #29 |
| EscapeF / B, Passive, PassiveStandF / B | S_swing10 | 2 | ev #2 / #3 / #5 |
| SpecialHi | S_std_swing03 | 8 | ev #34 SPA_04 |
| SpecialLw / SpecialAirLw | S_swing02 | 3 | ev #31 SPA_01 |
| SpecialS / SpecialAirS | S_6jln_string3 | 23 | skill 4fgm_skl_spa02_bullet (sent on frame 23) |
| SpecialNChargeStart / SpecialNReturn / SpecialAirNChargeStart | S_std_swing03 | 8 / 12 / 8 | skill spa03 bullets (spawned at anm 2) |
| Final / FinalAir (new scripts) | S_change, S_6elm_swing, S_6jln_string3 | 30, 96, 118 | ev #42 / #45 / #44 HHA_01 |
| StandOnAttack11 | S_std_swing04 | 1 | ev 4hws01 #0 ATK_S_5L |
| StandOnAttackS3S / Lw3 | S_std_swing01 | 2 / 1 | ev #2 / #8 |
| StandOnAttackS4S / Lw4 | S_std_swing03 | 7 / 10 | release (ev #4 / #10) |
| StandOnAttackAirF | S_std_swing01, S_std_swing04 | 2, 20 | ev #14, #15 |
| StandOnAttackAirLw / AirN | S_std_swing03 / S_std_swing04 | 2 / 1 | ev #17 / #12 |
| StandOnAttackAirHi | S_std_swing04 (in place of 0x6E) | 4 | GUESS (ZSS's up air) |
| StandOnAttackDash | S_std_swing01 | 1 | GUESS (ev SPA_S_15 is voice only) |
| StandOnAttackHi3 / Hi4 / AirB | S_std_swing01 / S_std_swing03 / S_std_swing03 | 10 / 20 / 14 | GUESS (Peach's / Ganondorf's / Ganondorf's); Hi4 keeps its stop of 0x11C at 11 |
| StandOnSpecialS / AirS | S_6elm_swing | 10 | ev #20 SPA_S_10 |
| StandOnSpecialHi / AirHi | S_std_swing05 | 13 | ev #21 SPA_S_11 |
| StandOnSpecialLw / AirLw | S_swing10, S_std_swing03 | 3, 15 | ev #22, #23 SPA_S_12 |
| StandOnSpecialN / AirN | S_std_swing04 | 12 | ev #25 SPA_S_13 |
| StandOnSpecialNHit | S_std_swing03, S_energy x 3 | 2, 52 / 76 / 100 | ev #27 - #30 SPA_S_14 |
| StandOnAttackDashHit | S_change | 0 | ev #32 SPA_S_16 |

Highway Star's sounds are on Yuya's StandOn body scripts (as the borrowed moves' are): his motion follow can skip a
restart of his script, and his status is pinned (README "The endless whirl"), so nothing is added to tico's
sound.bin; it only loses Luma's swings on the motions he plays beside the StandOn moves (`LUMA_SWINGS`: 0x48 - 0x4E and
the side special's 0x32 x 3). The checks keep tico one-shot only (no Transient, no loop), `yy_snd_guard` and W18 as
they were.

**MSC** (the sounds no script frame can carry):
- `yuya.c yy_snd_stand()`: `S_std_appear` (0x4A40028) / `S_std_disappear` (0x4A4002A) on both toggles
  (`yy_toggle_step`, `yy_air_step`). The other ways the Stand goes away (KO, being hit, the end of a Stand attack,
  `ME_STAND_DISAPPEARANCE`) stay silent.
- `weapons/tico.c yy_fd_walk()`: the footprints' `S_4fgm_walk` (0x4A40027) every `yy_fd_walk_every()` = 20 frames
  (10 ticks) while they run on the ground (`yy_fd_step`'s ground branch), the last one stopped (0x2714) by
  `yy_snd_guard` on the first frame it isn't renewed (the leap's first frame, or the footprints ending).

### The bank and the levels

17 of Rosalina's silent 624-byte (0.02 s) placeholder tones in `snd_se_Yuya.nus3bank` (smash_H02 - S05, Special_H02 -
L02; nothing of hers plays them) get the sounds in place (`lucario_spiritbomb_sound`'s swap): labels, bank id, tone
order and soundlabeltable unchanged; the tool asserts each label's tone is the named placeholder and used once.
Labels 0x16 - 0x2A of row 0x4A4. Each sound: decoded with `tools/g7221` (vgmstream's G.722.1 Annex C decoder,
`VENDORED.md`; built with cc), mono, peak -0.5 dBFS, DSP-ADPCM (28 - 53 dB SNR against the decode), its tone volume =
target - its loudness (RMS of the 50 ms windows over a tenth of the loudest). Targets come from Rosalina's tones of the
same use measured the same way (loudness + volume): swing_s / m -20.6 / -20.1, swing_l -18.0, Escape -19.3,
smash_S01 / H01 / L01 -13.0 / -16.8 / -15.1, Special_S01 / S02 -21.5 / -21.1, Special_L01 -20.0, Appear01 -21.8,
AttackAir_N01 -18.5. Light swings -20.5, heavy -18 to -19.5, `2jsp_swing3` -16.5, the toggle -20, the footprints'
steps -24. Every tone's loudness + volume comes out at its target.

### Not done / guessed

- Hit sounds: still the hitboxes' (game.bin, being changed by the hitbox fix).
- Voice: see "ASBR voices" below.
- Footsteps / landings: ASBR has no shoe type for him; `S_4fgm_warp`, the entry's `std_appear`, the air recovery /
  step / body-fall events: not placed.
- The guesses above; the footprints' interval read as 10 ticks of 2 frames (20 frames).

### Checks

- `python3 -I tools/yuya_asbr_sound.py check ...`: the three files as built (deterministic);
  `tools/yuya_hs_sound.py --check` on the tico sound.bin: as written.
- `tools/yuya_msc_test.py`: 519 ok, 0 failed (new: the ground toggle's and the air switch's sounds; the footprints'
  steps on frames 1 and 21, each stopped before the next and the last on the leap's first frame).
- `tools/msc_stack_check.py`: 0 problems (yuya 2467 scripts, tico 483; globals 112 / 128).
- `tools/yuya_fx_test.py --hitfx`: 97 ok, 0 failed. `tools/yuya_borrow_test.py`: 177 checks, 0 failed (its sound
  check now takes the common swings or ASBR's).
- Sm4shCommand (SALT as in the tree): every script of the new body (249) and tico (33) sound.bin decompiles and
  compiles back to the same bytes, and the files export byte-identical.
- `tools/port_check.py` over the full install with the package: 0 errors, 62 warnings, 20 notes (as before).

### Build

    python3 -I tools/yuya_asbr_sound.py build BATTLE_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT --previews PREVIEWS
    python3 -I tools/yuya_asbr_sound.py check BATTLE_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT

FIGHTER_DIR is fighter/yuya as installed before this step: it runs after `yuya_borrow.py scripts` and
`yuya_hs_sound.py`. The MSC is built from `fighters/yuya/yuya.c` and `weapons/tico.c` as usual.

## ASBR voices (request 2026-12-19: "add Yuya and Highway Star's voices")

`tools/yuya_asbr_voice.py` (run after `yuya_asbr_sound.py`) adds Yuya's and Highway Star's voices from ASBR's player
bank (`4fgm01_pl.xfbin`, PL_4fgm01: Yuya's `S_PL_*`, Highway Star's `S_STA_*`; G.722.1 decoded with `tools/g7221`).
ASBR's `v_btl` / `v_sys` ACB / AWB banks were not used: they're keyed HCA. His intro, taunt, victory and select-screen
lines are there, so those slots are missing (the guesses below fill them). The cheer bank is unchanged (ASBR has
nothing for it).

### The labels (vc row 0x4A5, bank snd_vc_Yuya; replaced in place)

Labels, ids, tone order and the soundlabeltable are unchanged. Every label that held a Rosalina or Luma voice now
holds Yuya's line or her own silent placeholder (`rules()` checks this). Sources: `ev` = the line ASBR's sound event
table puts on the move (4fgm01_ev / 4hws01_ev record), `ALT` = that line's `_02` alternate, `GUESS` = picked by use.

| Label | Rosalina's tone | Line | Plays on |
|---|---|---|---|
| 0x30 / 0x31 | 001 / 002 | atkSM_01 / atkSM_02 | jab 1 (ev #10 ATK_5M) / jab 2 (ALT) |
| 0x32 | 003 | atkGM_02 | down tilt (ev #16 ATK_2M) |
| 0x33 | 004 | atkJM_01 | down air (ev #22 ATK_8M); up air GUESS |
| 0x34 | 005 | throwA_01 | grabs (ev #26 / #28 NAGE_STR) |
| 0x35 / 0x36 | 006 / 007 | throwB_01 / throwB_02 | forward / back throw (ev #27 / #30 NAGE_HIT); up / down throw GUESS |
| 0x37 / 0x38 | 008 / 009 | skill_01 / 02 | down special (ev #32 SPA_01) / air (ALT) |
| 0x39 / 0x3A | 010 / 011 | skill_03 / 04 | side special (ev #33 SPA_02) / air (ALT) |
| 0x3B / 0x3C | 012 / 013 | skill_05 / 06 | neutral up and low (ev #36 - #38) / forward (ALT) |
| 0x3D | 014 | skill_07 | up special (ev #35 SPA_04) |
| 0x3E / 0x3F | 046 / 047 | skill_09 / 10 | Stand side special (ev #39 SPA_S_10) / air (ALT) |
| 0x40 | 048 | skill_11 | Stand down special (4hws01 ev #24 SPA_S_12) |
| 0x41 | 049 | skill_13 | Stand neutral special (4hws01 ev #26 SPA_S_13) |
| 0x60 | Chico_Angry | skill_15 | Stand neutral special hit (4hws01 ev #31 SPA_S_14) |
| 0x61 | Chico_ChiChi | skill_17 | Stand up special (ev #40 SPA_S_11) |
| 0x62 | Chico_Chico | skill_19 | Stand dash attack (ev #41 SPA_S_15) |
| 0x63 | Chico_Glad | hha_01 | Final Smash (ev #43 HHA_01, anm 9) |
| 0x64 / 0x65 | Chico_Meta / Myu | styleOn_01 / styleOff_01 | Stand toggle on / off, ground (ev #46 / #47) |
| 0x66 / 0x67 | Chico_Sad / Win01_02 | styleOn_02 / styleOff_02 | the air switch (ALT) |
| 0x43 / 0x44 / 0x45 | Appeal01 / 02 / 03 | gogogo_01 / gogogo_02 / move_01 | up / side / down taunt (GUESS) |
| 0x46 - 0x49 | Attack01 - 04 | atkSS_01, atkGS_01, atkJS_01, atkGS_02 | seq 7 pool (item throws); up tilt, forward tilt GUESS, neutral air (ev #20), dash attack GUESS |
| 0x4A - 0x4C | Attack05 - 07 | atkSL_01, atkGL_01, atkJL_01 | forward smash (ev #12), down smash (ev #18; up smash GUESS), forward air (ev #24; back air GUESS) |
| 0x4D | CliffCatch | sideA_01 | ledge catch (GUESS) |
| 0x4E | Damage_hoshikie | dead_02 | star KO (commonsoundtable) |
| 0x4F / 0x50 | Damage01 / 02 | dmgS_03 / dmgS_05 | the game's damage pick (seq 8) |
| 0x51 / 0x52 | DamageFly01 / 02 | dmgL_01 / dmgL_02 | the game's launched pick (seq 9) |
| 0x53 | FuraFura | gdcrash_02 | shield break landing |
| 0x55 | HeavyGet | throwA_02 | heavy item lift (GUESS) |
| 0x58 / 0x59 | MissFoot01 / 02 | dead_01 / dmgL_06 | KO screams (commonsoundtable) |
| 0x5B | Passive | getup_01 | tech, wake-up |
| 0x5D / 0x5E / 0x5F | Win01 / 02 / 03 | ghha_01 / ghha_05 / move_02 | victories (GUESS; PLAY_SE_NO_3D at vanilla's frames 35 / 20 / 75) |
| 0x54 / 0x5A / 0x5C | FuraSleep / Ottotto / SwimUp | silence | ASBR has none |
| 0x42, 0x56 / 0x57 | ouen_Rosetta, Jump01 / 02 | unchanged | already silent |

Highway Star's lines go on six of Rosalina's silent se placeholders (row 0x4A4, bank snd_se_Yuya). The vc row has no
free label left, and they are the Stand's own sounds:

| Label | Placeholder | Line | Plays on (StandOn body scripts) |
|---|---|---|---|
| 0x2B | Special_L03 | STA_atkSS_01 | jab (4hws01 ev #1); up air GUESS |
| 0x2C | Special_L04 | STA_atkSS_02 | neutral air (ALT of #13) |
| 0x2D | Special_L05 | STA_atkSM_01 | forward tilt (#3), forward air (#16) |
| 0x34 | Special_S03 | STA_atkSM_02 | down tilt (ALT of #9); up tilt GUESS |
| 0x36 | Special_S05 | STA_atkSL_01 | forward smash (#5), down air (#18); back air GUESS |
| 0x3C | swing_ll | STA_atkSL_02 | down smash (ALT of #11); up smash GUESS |

These play from Yuya's StandOn body sound scripts, one-shot `Sound_Effect`s, never from a tico status sound (W18).

### Frames and levels

- Each line plays on its event's anm frame through the slot's baked rates (`yuya_asbr_sound.gf`).
- The smashes play on the charge's release (frame 7 / 10, as the SE do).
- The borrowed moves and the Stand's guessed moves play on their swing's SE frame.
- Natives play at Rosalina's vanilla frames: the launched pick (PLAY_FLY_VOICE) back at frame 10 on damageflyhi / n /
  lw / roll (an earlier pass had dropped it); her shield-break launch's damage pick (seq 8, motion 0xF0, frame 10).
- Levels (loudness + tone volume) match Rosalina's tones of the same use, measured the same way:

| Use | Target (dB) |
|---|---|
| attack / throw / STA shouts | -14.5 (her Attack01 - 07: -12.5 to -16.3) |
| skill / hha / style lines | -13.5 (002, her up special: -13.1) |
| dmgS | -17.5 (Damage01 / 02: -18.0 / -17.4) |
| dmgL | -15.5 (DamageFly: -14.6 / -17.6) |
| KO screams | -13.5 (MissFoot: -14.0 / -13.0) |
| star KO | -16 (-17.4) |
| CliffCatch / FuraFura | -17.5 |
| HeavyGet / Passive | -16.5 |
| taunts | -12.5 (Appeal03 -12.1) |
| victories | -14 (Win01 - 03: -15.0 / -11.2 / -16.4) |

### One voice at a time

The exe does not limit a fighter to one voice line. His SoundModule's voice player keeps 3 sequence slots
(cross_f `0x02762188`: `li r4, 3; bl 0x03121D68`). A sequence pick (`Low_Voice_Clip`, SoundModule vt+0x7C =
`0x02C72848` -> `0x03121080`) takes a free slot and stops nothing. Only the stop-all paths (`0x031221D0(-1)`) end them,
and no ACMD or MSC command reaches those. So:

- Every line he starts is a `Sound_Effect` (PLAY_SE: stoppable by id), and the 46 voice ids he has are each stopped
  (`Stop_Sound_Effect`) on the frame just before it. Those are the 40 vc labels his scripts and MSC play, plus Highway
  Star's 6 se lines; Yuya and Highway Star share one voice.
- In cliffcatch the stops go inside vanilla's `IS_RANDOM(2)` True block, so they run only when he speaks: True's
  Offset grows to 96 words.
- The damage, capture, swallowed and missfoot scripts stop all 46 on frame 0, so a hit cuts his line. damagehi1 - 3,
  n1 - 3, lw1 - 3, air1 - 3, damageelec, missfoot and swallowed are new sound scripts on vanilla slots; missfoot and
  swallowed are added to ModAnimNames.txt.
- The game's own picks stay as vanilla. That covers seq 7 for the item throws, seq 8 / 9 for damage / launched and
  seq A for the teeter (now silent). They keep the game's own RNG and can't be stopped by id; the stops still run
  before the item throws' pick.
- The KO screams are the game's (commonsoundtable).
- MSC: `yuya.c yy_vc_stop()` stops the same 46 ids (`yuya_asbr_voice.py ids`). `yy_snd_stand(on, air)` calls it
  before the toggle's line: 0x64 / 0x65 on the ground (`yy_toggle_step`), 0x66 / 0x67 in the air (`yy_air_step`).
- No new randomness: ASBR's random `_01` / `_02` pair is split across move variants.
- Luma's voices are gone from Highway Star. tico's sound.bin loses its Chico_Angry / ChiChi plays (5 scripts; 3 of
  them inside Float_Var_Compare True / Else blocks, shortened by `drop()`). tico.c loses Luma's KO cry
  (Chico_Sad: that label is Yuya's now).

### Not done / guessed

- Missing (keyed banks): entry / intro, taunt, victory, select-screen and results lines. The taunts and victories
  use the GUESS lines above.
- No line (silent): jumps (Rosalina's were already silent), teeter, swimming, sleep, the dizzy loop.
- ASBR's stun lines are empty in the bank, so shield break gets the guard-crash line once, on the landing.
- GUESS rows above: ledge, heavy lift, up / down throw, dash attack, the borrowed moves and the Stand's guessed moves.
  The taunts' and victories' frames are their scripts' (vanilla) frames.
- The game's sequence picks and KO screams can overlap a line he is already saying (vanilla behaviour, not reachable
  from scripts).

### Checks

- `python3 -I tools/yuya_asbr_voice.py check ...`: all four files as built (deterministic). `rules()`: every line
  played; no Rosalina or Luma tone left in row 0x4A5; no voice on tico; the stops before every voice; port_check
  S41 on every True / Else.
- `tools/yuya_hs_sound.py --check` on the new tico sound.bin: as written.
- `tools/yuya_msc_test.py`: 522 ok, 0 failed. New VC checks: the ground and air toggle lines, the 46 stops before
  them, no vc id in tico.c.
- `tools/msc_stack_check.py`: 0 problems (yuya 2468 scripts, tico 483; globals 112 / 128).
- `tools/yuya_fx_test.py --hitfx --msc`: 98 ok, 0 failed.
- `tools/yuya_borrow_test.py`: 186 checks, 0 failed. Its sound check now also takes at most one voice line and the
  voices' stops.
- `tools/hitbox_plane_test.py --vanilla`: 20 ok, 0 failed.
- Sm4shCommand round trip: body sound.bin 264 / 264 and tico 33 / 33 byte-identical, files export byte-identical.
- `tools/port_check.py` over the 14 installs, 1219f, 1219g and this package: 0 errors, 62 warnings, 20 notes (as
  without it).

### Build

    python3 -I tools/yuya_asbr_voice.py build PL_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT --previews PREVIEWS
    python3 -I tools/yuya_asbr_voice.py check PL_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT
    python3 -I tools/yuya_asbr_voice.py ids          # yy_vc_stop()'s list

FIGHTER_DIR is fighter/yuya as installed after `yuya_asbr_sound.py`. The MSC is built from `fighters/yuya/yuya.c` and
`weapons/tico.c` as usual.

## Hitbox plane: Highway Star's joints (report 2026-12-19: "hitboxes being in the camera's back axis")

The user: "Can you fix Yuya's hitboxes being in the camera's back axis (and not hitting opponents)". Package
`yuya_hitbox_plane_1219f` (Highway Star's game.bin and effect.bin), installed after `yuya_borrowed_moves_1219d`.

**The cause.** A weapon's (article's) joint id is **0x7D0 + its model.jtb entry**, in ACMD as in MSC: the exe's weapon
joint converter `0x030B63A0` (stored for the weapon's MotionModule at `0x02BCBB2C` / `0x02BCBBC4`, called from
`0x02C645DC`) is `joint == 0 ? root : table[joint - 0x7D0]`, with no count check; AttackModule `0x02C0EAFC` takes the
hitbox joint's matrix through ModelModule vt+0xDC -> MotionModule `0x02C64588`, so hitboxes use it too. Luma's vanilla
scripts use 2000 (TransN); the aura fix ("Visual fixes") already used 0x7D1 = RotN. A fighter body is numbered
differently (id n = table 0 entry n - 1), and phase 2's builder (`tools/yuya_acmd.py` acmd_joint) and the borrowed
moves (`tools/yuya_borrow.py` TICO_ID0 2001) gave Highway Star the body's rule: **2000 + entry + 1**. Every
bone-attached Highway Star hitbox sat one bone down his jtb (TransN, RotN, HipN, LLegJ, LFootJ, RLegJ, RFootJ, WaistN,
EyeN, HeadN, LArmJ, LHandN, RArmJ, RHandN):

- TransN's boxes on **RotN**, whose axes are ASBR t0's (turned: forward / up offsets come out in depth): the angled-down
  forward smash's box 11.5 units into the screen (its sphere 7.5 off the fighters' plane), the forward smash, forward
  tilt and the Stand-off up special's three flight hits moved 12 - 14 units;
- RHandN's (the down smash's two boxes) at **2014**, past his 14 entries: the exe reads the bone index from whatever
  follows the table;
- WaistN's on EyeN (jab, dash attack, forward / neutral air, side special's 11 hits, down special: 2.5 - 2.8 units),
  LHandN's on RArmJ (up special, down tilt), the borrowed moves' limbs on the next bone (up air 10.6, down air 9.4, up
  smash 9.2, back air 5.5).

Body hitboxes were right (vanilla Rosalina's under the same evaluation: all 62 spheres cross the plane; Yuya's 63 placed
ones too, the farthest 0.25 off).

| script (Highway Star) | boxes | joint was -> now | moved | depth before -> after |
|---|---|---|---|---|
| AttackLw4 (down smash) | 2 | 2014 (no bone) -> RHandN | - | no bone -> 1.8 |
| AttackS4Lw (forward smash, down) | 1 | RotN -> TransN | 14.2 | 11.5 -> 0.0 |
| AttackS3 (forward tilt) | 1 | RotN -> TransN | 13.1 | 1.1 -> 0.0 |
| AttackLw3 (down tilt) | 2 | EyeN -> WaistN, RArmJ -> LHandN | 12.2 | 1.6 -> 3.6 |
| AttackS4 (forward smash) | 1 | RotN -> TransN | 12.1 | 2.0 -> 0.0 |
| HsOffSpecialHi / AirHi (Stand-off up special) | 3 + 3 | RotN -> TransN | 11.7 | 3.2 -> 0.0 |
| AttackAirHi (up air, borrowed) | 3 | RFootJ -> RLegJ, WaistN -> RFootJ | 10.6 | 4.4 -> 1.8 |
| AttackAirLw (down air) | 2 | RLegJ -> LFootJ | 9.4 | 5.1 -> 3.4 |
| AttackHi4 (up smash, borrowed) | 2 | LFootJ -> LLegJ | 9.2 | 1.9 -> 2.1 |
| AttackS4Hi (back air, borrowed) | 2 | RHandN -> RArmJ | 5.5 | 3.8 -> 1.9 |
| SpecialHi / HsSpecialAirHi (up special) | 1 + 1 | RArmJ -> LHandN | 4.3 | 2.4 -> 0.7 |
| SpecialLw / HsSpecialAirLw (down special) | 1 + 1 | EyeN -> WaistN | 2.8 | 4.9 -> 3.3 |
| Attack11, AttackAirN, AttackDash, AttackAirF | 1, 1, 1, 2 | EyeN -> WaistN | 2.5 - 2.7 | up to 5.9 -> 3.9 |
| SpecialS / HsSpecialAirS (side special) | 11 + 11 | EyeN -> WaistN | 2.6 | 3.1 -> 2.7 |

(model units at the live frames, FK of each script's own animation; "moved": the farthest a centre moved; depth: the
farthest a centre is from the plane. Bone-0 boxes kept, and Luma's own vanilla commands: two hitboxes (Attack100End's
on 2002, script 95397715's on 2007) and two Set_Bone_Intangibility on 2002, already in the game's numbering.)

**The fix.** `tools/yuya_acmd.py` acmd_joint gives a weapon 2000 + entry as is, `tools/yuya_borrow.py` TICO_ID0 is
2000; `tools/yuya_tico_joints.py` moved the shipped game.bin's 52 joint ids one down (2001 - 2014 -> 2000 - 2013),
leaving commands that are Luma's own (same script, command and parameters as Rosalina's vanilla tico game.bin); damage,
angles, knockback, frames, sizes and offsets unchanged. Every box now sits where its generator meant it (the old file
read with entry + 1 and the new one with the game's rule: 0.000000 apart over 404 centres); `yuya_borrow.py scripts`
rebuilt with TICO_ID0 2000 on the remapped 1219c state gives the shipped game.bin byte for byte.

**Effects (same package).** Highway Star's effect.bin was written with the same `acmd_joint` and had the old
numbering: 105 joint ids (Graphic_Effect2 73, Sword_Glow 32: 2005 x1, 2011 x1, 2012 x49, 2013 x3, 2014 x51), so his
fist after-images and swing trails followed the next bone, and the 51 on 2014 (every right-hand one: Sword_Glow in
AttackAirF, AttackS4, HsOffSpecialHi / AirHi, SpecialLw, HsSpecialAirLw and script 259ab4bb; Graphic_Effect2 in
SpecialS, HsSpecialAirS and script dcb0133d) a garbage bone. `tools/yuya_tico_joints.py --all-commands` moved them
one down on 1219d's file (Luma's own 2000s kept; only Bone / Bone1 / Bone2 / Bone3 changed, each by -1): 79 of them
compared by FK, 0.000000 from where the old file's entry + 1 meant them; the 26 in 259ab4bb / dcb0133d (JUMP targets
with no motion of their name) by id only. Not rebuilt with `yuya_fx.py`: that file is the end of a chain of steps
over several phases (scripts, hitfx, MSC feet, drop lines / ink, borrow) that needs their intermediate files, so the
remap is the reproducible step. `tools/yuya_fx.py` now writes the side special's after-images on 0x7DB / 0x7DD
(LHandN / RHandN), and `tools/yuya_fx_test.py --hitfx` expects those and checks every effect joint is 0 or 2000 -
2013 (1219d's file: 2 FAIL; the new one: 0 failed). `yuya_tico_joints.py` now refuses a file already in the game's
numbering (a non-Luma 2000) or one it can't tell (`--assume-old`).

Highway Star's MSC effects (tico.c) were already in the game's numbering (flames 0x7D0, aura 0x7D1, move aura 0x7D3 /
0x7D5; the Stand on / off flashes and gion are placed by position), his sound.bin has no joint and he has no
expression.bin.

**Checks.**
- `tools/hitbox_plane.py` (new): places every hitbox / grab as the game does (the joint's bone by the exe's
  numbering, FK of the script's own animation with the bind pose for bones it lacks, the offset through the joint's
  matrix); `tools/hitbox_plane_test.py` (new): the numbering, the jtb layouts, live windows, the plane gap, the remap
  (Luma's commands kept, a second run refused), vanilla Rosalina / Luma on the plane, the installed file's two
  unresolved joints and 7.5-off box, the fixed file's none, every fixed box where its generator meant it, port_check
  S42 2 ERROR / 0, the effect.bin's 51 unresolved joints and the fixed one's none, its only change the joint ids, each
  effect where its generator meant it: 23 checks (with `--fixed-effect`), 0 failed.
- `tools/port_check.py` S42 hitbox-plane (new): ERROR for a joint the converter can't resolve or a box more than 6
  units off the plane on every live frame (WARN 4 - 6: vanilla DK / ZSS moves reach 5.6); for a weapon also any
  unresolvable joint in its effect / sound / expression.bin. Over the install as it was:
  2 errors (AttackLw4's and the effect.bin's 2014s, AttackS4Lw 7.5 off), 62 warnings, 20 notes; with this package: 0 errors, 62 warnings,
  20 notes.
- `tools/yuya_borrow_test.py`: new check, every borrowed hit on the joint id the game reads for its bone: 1219d's
  output fails it (Highway Star's three borrowed moves), with this game.bin 186 checks, 0 failed.
- `tools/yuya_msc_test.py` 0 failed; `tools/msc_stack_check.py` 0 problems (MSC unchanged); `tools/yuya_fx_test.py`
  and `--hitfx` 0 failed; `tools/yuya_upb_link_acmd.py` on the new file: the same bytes.
- Sm4shCommand round trip (SALT, the Dec 18 build): effect.bin 56 of 56 (old and new); game.bin 39 of 41 scripts, the same two as before (bf7ef5b8 up smash and
  d61b0c1f back air: the borrowed boxes' -0.0 offsets come back +0.0; values equal).
- Not checked in game.

    python3 -I tools/yuya_tico_joints.py OLD/tico/game.bin VANILLA/rosetta/.../tico/game.bin OUT/game.bin --report
    python3 -I tools/yuya_tico_joints.py --all-commands OLD/tico/effect.bin VANILLA/.../tico/effect.bin OUT/effect.bin
    python3 -I tools/hitbox_plane.py MODEL/tico/c00 MOTION/tico/main.pac OUT/game.bin --weapon

## Stand Rush air dodge, the Stand toggle as a special (requests 2026-12-19)

**"Make it so Stand Rush disables airdodge during activation."** The shield press that splits a side / down special
into a Stand Rush (`yy_rush_check`) would come out as an air dodge as soon as Yuya is free in the air (Fall), held or
buffered. `yy_rush_ad_frame()` (from `yy_specials_frame`, every frame) turns the Airdodge transition group
(`0x1f00000d`, Airdodge `0x1e00003d`; reference/msc-note-sheet/STransGroup_ID.csv) off from that press on, while the
button stays held, and after it is let go until the next press. A held button pressed again is a new press, and the dodge
is his again. The buffered old press can't fire after the pause. A KO / entry clears it. Nothing else changes: the
G8 rule (no specials while Highway Star finishes alone), the ground (his shield there is untouched) and the other air
moves stay as they were.

**"Make it so turning Stand on is counted as a special move and can be buffered into and cancelled from special
cancellable attacks."**
- **A chain step.** The toggle's press (special pressed with shield held) is a special in the cancel chain (G9): from a
  jab, tilt, smash or aerial that hit or was shielded, it cancels into the toggle. On the ground that is the toggle's
  GuardOff (`func_16(0x1D)`). In the air it is the air switch's held Fall (`func_16(0xE)`, `yy_tog_air`). It is taken
  before the special the same press would give.
- **Counted as a special.** It is step 4, so the chain ends there. It doesn't come out of a special (forward only), or
  during a Stand Rush (G8's no-specials rule). Special without shield is still the special.
- **Buffered** like the chain's presses. The press is kept in VAR_21 (bit `0x10000`, besides the command flags) for
  `yy_chain_buf()` = 10 frames of his status (hitlag doesn't age it). It fires on the chain's first open frame. Out of a
  move's lag with no chain, the GuardOn / Guard toggle check (`yy_toggle_check`) and the air dodge's switch
  (`yy_air_check`) read the buffer as well as the press. Shield + special pressed in lag toggles when he can shield,
  with no new press. A press older than the buffer is dropped. A toggle uses up the buffered press (`yy_tog_used`).
- The toggle's own clock, sounds and footprint end are unchanged (`yy_toggle_step` / `yy_air_step`).

**Checks** (`tools/yuya_msc_test.py`):
- Q: only 0x1f00000d is off while the press is held; it stays off after the button is let go; a new press dodges; it is
  off from the split; a KO clears it.
- Z: the toggle cancels from jab / tilt / smash (GuardOff) and an aerial (held Fall), before the special, VAR_23 step
  asked 4. It doesn't come out of a special or a Stand Rush; special alone is the special.
- Z, buffering: buffered from the startup (fires after hitlag); dropped after 10 frames; out of lag into GuardOn (fires,
  the buffer used; not when 10 frames old).

## Single jab (request 2026-12-19)

The user: "remove Yuya's rapid jab, make him only have 1 jab and make his dash attack his jab. Do the same to Highway
Star", then (scope): the dash attack is jab 1 **with the Stand off only**; the Stand-on dash attack (Highway Star's
SPA_S_15 lunge, StandOnAttackDash 0x254, and its G7 follow-up 0x266) stays as it was. Package `yuya_single_jab_1219k`
(`yuya.mscsb` only), after `yuya_rush_toggle_1219j`. All of it is MSC (`yuya.c`); no ACMD, motion or param file
changes, Highway Star's MSC unchanged.

**One jab, Stand on and off.** Rosalina's jab is a three-jab combo with a rapid jab (fighter_param: jab type 2, 3 jabs,
a rapid jab after 6 presses). Every way past jab 1 is cut in the jab status (0x25):
- `func_269` (the jab's start) starts the combo count over (`ComboModule(2)`) before it counts, so it always plays jab
  1: Attack11 0x50, or with the Stand on StandOnAttack11 0x253 (Highway Star's jab, his attack11, paired as before).
- `func_268` no longer restarts the jab inside the status (the next jab on flag 0x21000012 within the combo count).
- `func_270` (the jab's loop) asks neither the rapid jab (0x26, on the jab's hit or the presses) nor the next jab (0x25
  again on flag 0x2100001A). A new jab comes only from the cancel frame on, through the game's transitions (`func_39`),
  and it is jab 1 again.
- `func_47` (the ground attack) no longer asks the rapid jab first for jab type 3 (not Rosalina's type, but no path to
  0x26 stays). Nothing in `yuya.c` asks 0x26 now. Jab 2 / 3 (Attack12 / 13), the rapid jab (Attack100 start / loop /
  end) and their statuses are still in the files, unreachable.
- Highway Star: he only pairs Yuya's motions, and Yuya's jab 2 / 3 / rapid jab were not mapped to Stand-on motions, so
  his side is the single StandOnAttack11 pair; nothing in `tico.c` changes.
- The jab's game scripts still turn their jab flags on (Attack11 `ON_FLAG 0x2100000D` on frame 8, StandOnAttack11 on
  5): nothing reads them into another jab now.

**The Stand-off dash attack is jab 1.** Status 0x27 stays the dash attack (its own status, kinetic, stale-move slot and
item catch window), but `func_272` plays Attack11 (0x50) when the Stand is off (or on but its moves not his: hidden,
Stand Rush; `yy_standon_motion(0x56)` isn't 0x254): jab 1's clip, its game script (the hit: Special_Hitbox on bone
0x12, 8.5 %, angle 361, frames 5 - 8), effect, sound (ASBR's S_swing02 on frame 1) and expression scripts, and its
cancel frame (vl group 1 row 0x50: 23, the clip's length; the old stand-in, Rosalina's AttackDash, had 48 of 65).
Stand on it plays AttackDash 0x56 -> StandOnAttackDash 0x254 as before.
- **Travel (chosen):** Stand off there is no dash stop. Kinetic stays GROUND_STOP (0x6), which keeps the speed he ran
  with and brakes it by his ground friction (fighter_param's, Rosalina's row); `yy_dash_stop` runs only when the motion
  isn't Attack11 (the Stand-on lunge and its follow-up, as before). Attack11 has no root (TransN) travel, so the jab
  clip moves nothing itself.
- **The up smash term's latch:** the dash attack closes its up smash transition (0x1e00005c) on the jump-squat frame
  (0x1300000C) once, with flag 0x2100000D as its latch; jab 1's script turns that flag on, so the latch is now the term
  itself (`WorkModule(0x15, 0x1e00005c)`), the same frame either way.
- **The chain (chosen):** the Stand-off dash attack is a jab step (1): a hit or a shielded hit opens tilt / smash /
  special, as jab 1's does (`yy_chain_step`). The Stand-on dash attack keeps no step (its G7 follow-up is its own
  continuation). Each jab is now its own move: the old rule keeping the hit through 0x25 -> 0x25 (the jab combo) is
  gone, so a new jab that whiffs leaves the chain shut.
- The old Stand-off stand-in (Rosalina's AttackDash script and motion) is left in the files, unreachable.

**Approximated / not confirmed in game:**
- How far he slides: GROUND_STOP with his ground friction (not checked against the game, which may add its own dash
  attack brake).
- That the game's cancel frame for the dash attack follows the motion played (vl group 1 by motion, as every status
  that plays another motion: assumed, not traced in the executable for 0x27).
- Hitbox preview: `previews/dash_attack_standoff_before_after.png` in the package (side view, root travel left out,
  `tools/hitbox_plane.py` placement): the old stand-in's two hits against jab 1's.

**Checks.**
- `tools/yuya_msc_test.py` (new SJ, `--acmd BODY_GAME_BIN`): the jab, Stand on and off, jab types 0 - 2, combo count 0
  - 2 before, every jab flag on, attack pressed and held, hits, 29 frames: only jab 1, no 0x25 / 0x26 asked, then
  Wait; past the cancel frame a new jab, jab 1 again; the ground attack never asks 0x26 (types 0 - 3); `yuya.c` asks
  0x26 nowhere; the dash attack Stand off plays Attack11 only, kinetic 0x6, no speed set, nothing asked before the
  cancel frame, `func_39` from it; Stand on StandOnAttackDash with its stop as before; hidden: Attack11; the up smash
  term's latch with flag 0x2100000D off and on; Attack11's script has its hit. Changed: Q (dash attack: Stand off no
  stop), Z (no rapid-jab row; the Stand-off dash attack chains into a tilt / special; a new jab after a hit doesn't keep
  it), FU G7 (Stand off: Attack11). 566 ok, 0 failed.
- `tools/msc_stack_check.py`: 0 problems (yuya 2471 scripts, globals 113 of 128; tico 483, 112).
- `tools/yuya_fx_test.py` (plain and `--hitfx` over the installed scripts, `--msc` tico): 0 failed;
  `tools/yuya_borrow_test.py`: 186 checks, 0 failed; `tools/hitbox_plane_test.py --vanilla --yuya --fixed
  --fixed-effect`: 28 ok, 0 failed.
- `tools/port_check.py` over the full install (phase 1 ... 1219d, 1219f, 1219g, 1219j, this package): 0 errors, 62
  warnings, 20 notes, the same list as without it.
- `yuya.mscsb` decompiled against 1219j's: only the functions above differ.

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb

## Highway Star's magenta glow and cut-short hitboxes (reports 2026-12-19; package `yuya_hs_fixes_1219i`)

The user: "Can you also fix the Luma magenta effect on Highway Star's normal attacks?" (earlier: "Highway Star glows
magenta after hitting an opponent with a normal attack until hitting them again. It also seems to happen randomly on
some attacks"), and "There's also a bug with Highway Star's attacks where if an attack is cancelled in some way (ex.
landing during an aerial) the hitbox doesn't go away". Package `yuya_hs_fixes_1219i` (Highway Star's tico.mscsb and
effect.bin), installed after `yuya_asbr_sounds_1219g`. No exe change.

### The magenta: Luma's twinkle

**What it is.** Rosalina's `PtcRosettaTicoTwinkleAttack` (her ptcl set 28; her bank 0x327 entry 0x03 = effect
`0x3270003`): emitter flare1, colour (1.0, 0.0, 0.52), additive, one every 8 frames (+ random 1); flare1_alpha (0.66,
0.13, 0.51) every 3; flash1 / particle1 sparkles. `base_effects_cave.py` loads the base fighter's banks with a new kind
(Rosalina's for kind 0x4A: extra_kinds.json has no `"effects_base": false` for yuya), so effect requests on 0x327xxxx
draw her vanilla effects.

**Who asks for it.** Luma's native code, which Highway Star runs as Rosalina's weapon (docs/native-notes.md "Luma's
twinkle"): the per-frame function (vtable `0x101833C0` +0x7C, `0x031E5EA0`) calls the twinkle machine `0x031E5C80`
whenever WorkModule flag `0x20000011` is on (`0x031E6254` / `0x031E6270`), and the machine clears it. With the flag, a
twinkle state other than 1 (TwinkleFree `0x3270016`) goes to 1, and state 1 goes to the status table's state (most
statuses: 2, TwinkleAttack `0x3270003`; 3 is Warp `0x3270015`), the old effect killed, the new one on joint 0x7D2.
Luma's effect scripts set the flag at each attack's start and end (ON_FLAG, in vanilla as in ours): a toggle. Our
effect.bin kept 30 of them in 14 scripts (Highway Star's moves are Luma's scripts reworked), e.g. AttackS3S (motion
0x13) on frames 4 and 14; 0x5A has one (an odd count: it flips for good), 0x5C one before a loop.

**Why after a hit, until the next one.** Any move cut between its two flags leaves the twinkle on attack; the next cut
one flips it back. A hit cuts his script: his hitlag freezes his ACMD and motion while Yuya runs on, and tico.c's
follow re-syncs his frame (`MotionModule 0x2713`) past the second flag, or Yuya's next move switches his motion first.
That is the "randomly": landings, chains and the Stand going off cut moves too. Inferred, not seen frame by frame in game.

**Evidence.**
- The 1219b clip (glow_after_hit.mp4, 60 fps): the magenta starts at the forward tilt's frame 4 (clip 1.18 s), before the
  hit spark; it stays through wait and walking, pulsing; it ends at the next attack's start (6.1 s). The per-frame
  count of magenta pixels has its autocorrelation peaks at 9 and 18 frames (flare1's 8 + random 1); a sample (239, 130,
  192) is flare1's (1, 0, 0.52) added over the background. The gold aura stayed gold.
- `tools/yuya_twinkle_test.py` runs `0x031E5C80` in unicorn (WorkModule / EffectModule stubbed): the toggle, and every
  paired script of the installed effect.bin cut between its flags leaves TwinkleAttack alive 30 frames later, off again
  after the next cut move. The machine, the per-frame gate and the tables are the same words in v288 and the release exe.
- Diag logs 1 / 3 have no 0x327 request: those sessions had no Stand-on normals (no flags), so they agree.

**The fix.**
- `tools/yuya_hs_twinkle.py`: every ON_FLAG(0x20000011) in his effect.bin becomes OFF_FLAG(0x20000011) (same size,
  nothing else changed; 120 bytes of 58024): the per-frame gate never opens. His game.bin's flags are 0x21000002 only.
- `tico.c` yy_twinkle_off (from the per-frame hook yy_frame): `EffectModule(0x2723, id, 1, 1)` on TwinkleFree, Attack
  and Warp every frame, for what the native code may still ask (its status-change handler, mode 1). 0x2723 ends the
  effects of this id **owned by this object** (docs/native-notes.md, EffectModule 0x2723), so a real Rosalina's Luma in
  the match keeps hers. Presentation only, no RNG.
- His gold aura (0x34A002D) and his own effects are untouched.

### Cut-short hitboxes

**The cause.** Highway Star plays every move in one status (his statuses are pinned to tico.c's functions), and his
motion follows Yuya's (yy_follow: MotionModule 1 / func_24). A fighter's hitboxes end at a status change. His only ended
at the outgoing script's own Remove_All_Hitboxes, so a move cut before it (a landing during an aerial, a hit, a grab, a
ledge, a chain cancel, a jump) left its live boxes out where he was. Greninja's clone articles had the same bug
(docs/native-notes.md). It isn't the magenta's cause: both come from a script cut short in a status that never ends.

**The fix: one rule** (`tico.c` yy_cut, from yy_follow's two switches and yy_fp_follow's). Whenever his motion is
switched to follow Yuya's, `AttackModule(0x2719)` (clear-all) runs first, before the new motion, so the new script's
own first-frame boxes stay. His per-Part hit logs start again when the next move sets a box (an ID not out), and his
"hit since the move started" record after the switch (yy_hit_log_new, 0x2724). His motion is Yuya's move's pair (or his
idle) as before.

Kept on purpose:
- an air / ground switch of one special (yy_same_move: StandOnSpecial(Air)N 0x8D / 0x8E, S 0x8F / 0x62, Hi 0x92 / 0x6A,
  Lw 0x93 / 0x72): the move goes on;
- the moves he finishes alone never reach the follow: the splits / Stand Rush (yy_modes, mode 1), the up special's
  travel and launch (yy_travel, yy_launch), the footprints / runner (yy_fp, yy_fd: their own clears). The side
  special's release only moves him while Yuya stays in the move;
- the glide back after a GOBACK cut short (yy_gb_step) is placement only: unchanged.

Follow-ups (the command grab's throw 0x265 -> HsSpecialNHit, the dash attack's 0x266 -> HsAttackDashHit) and the
cancel chain's next moves are switches: the old move's boxes go, the new script's come out on its own frames.

### Checks

- `tools/yuya_twinkle_test.py RPX OLD_EFFECT NEW_EFFECT MTABLE V288_RPX`: 16 ok, 0 failed (T1 the code and tables, both
  exes; T2 the toggle; T3 the installed file: whole moves clean, cut moves stuck on attack, the next cut one off, 0x5A /
  0x5C flip for good; T4 this file: never asked; T5 port_check W19 / W20). With the installed file as NEW: 3 FAIL.
- `tools/yuya_msc_test.py` (this tico.mscsb, `--vl`): 542 ok, 0 failed. New TW (the twinkle ids killed at once every
  frame, shown / idle / hidden / split / no Yuya; no other 0x327 effect) and HC (an aerial cut by a landing, a tilt cut
  by a hit, a chain jab -> forward tilt -> down tilt, the dash attack's follow-up: one clear on the switch frame, before
  the new motion, his hit record started again after it; never mid-move, in hitlag or on a re-sync; the four specials'
  air / ground switches and the splits keep theirs). The previous tico.mscsb (7d17697a): 5 FAIL, TW and the four cut
  cases; the keep checks pass on both. G, V and RS now leave yy_cut's clear and yy_twinkle_off's kills out of what
  they count.
- `tools/msc_stack_check.py`: 0 problems (tico 486 scripts, globals 112 / 128, no new global; yuya 2471).
- `tools/yuya_fx_test.py --hitfx (the install with this package) --msc`: 98 ok, 0 failed (its effect lists leave the
  twinkle kills out). `tools/yuya_borrow_test.py`: 186 checks, 0 failed. `tools/hitbox_plane_test.py --vanilla`: 0
  failed (game.bin unchanged).
- Sm4shCommand round trip (SALT): the new effect.bin 56 of 56 scripts byte-identical, the file rebuilt byte-identical.
- `tools/port_check.py` over the install through 1219g: 0 errors, 63 warnings (the new W19 WARN: the old effect.bin's
  flags with tico.c's kill), 20 notes; with this package: 0 errors, 62 warnings, 20 notes. New checks: **W19
  article-native-twinkle** (a pinned tico article whose effect.bin keeps ON_FLAG(0x20000011) with the base's bank
  loaded: ERROR, WARN with the MSC kill), **W20 article-cut-hitboxes** (a pinned article switching motion to follow
  its owner with no AttackModule(0x2719) first: ERROR; "cut-ok" for a switch that can't have boxes out, yy_fd_begin's).
- Not checked in game.

### Build

    python3 -I tools/yuya_hs_twinkle.py INSTALLED/weapon/tico/effect.bin OUT/effect.bin --report
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o OUT/tico.mscsb

### Unconfirmed

- Why a hit skips the second flag (hitlag, the re-sync, or the next move's switch): inferred from the code; the fix
  doesn't depend on it.
- Whether the native status-change path (mode 1) ever asks a twinkle for him: the logs show none; the per-frame kill
  covers it. If it asks after his MSC in a frame, the effect can live for that one frame.
- A move restarted as the same move (Yuya's frame back to 0, the same pair) isn't a switch: its boxes from before are
  only cleared by its own script. Nothing in his chain repeats a move mid-hit.

## Life steal moves, violet footprints, the dash attack follow-up, the up special's cap (requests 2026-12-19; package `yuya_drain_moves_1219l`)

The user (two clips: the Stand-off down special on Donkey Kong, the Stand-on dash attack):

- "Please increase the strength and life steal on Stand on neutral special and make it do more knockback. Remove the
  hit sound and make it play its ASBR sound effects and add the purple glow around the opponent."
- "Our footprint moves have a white aura and glow rather than a purple one and down special, as well as other moves
  that attach footprints to the opponent (forward throw, back throw) don't attach."
- "Dash attack has its footprint attacks go by far too fast and the small hits do too low knockback. They should be
  set knockback and send into tumble with the final hit being somewhat weak knockback with a low kb cap but always
  sends into tumble with a decently high hitstun multiplier." (the Stand-on dash attack's follow-up)
- "Dash attack, forward/back throw, and stand on neutral special should all have life steal."
- "Please make up special's knockback cap lower (max kb should send DK to where he'd go at 20% currently) and make the
  growth reach the new cap at 80%." (the Stand-off up special)

Package `yuya_drain_moves_1219l`, installed after `yuya_hs_fixes_1219i`: yuya.mscsb, body game.bin / effect.bin,
Highway Star's game.bin, the effect bank's efc and the footprint models. No exe change, no new ACMD command: the
dash attack's final hit and the up special's cap use the mod's Extra hitbox knockback limits (`Extra_Special_Hitbox`'s
KBMin / KBMax / HitstunMul, `tools/hitbox_kb_cave.py`), present in the release exe (`hitbox_kb_cave.present()` True on
the cross_f.rpx in `yuya_borrowed_moves_1219d`). The grab box size and the Stand-on up / side / down specials and
forward air are another change's.

### Attaching: why the down special showed nothing

The drain itself ran (the victim's % rose by its ticks), but what showed it didn't:

- The scent mark on the victim's chest was a bone request (`EffectModule(0x272C)`, the Stand aura in a colour) moved
  onto him every frame by its handle (`0x17`). The game places a moved bone request in the bone's frame
  (docs/native-notes.md, Sephiroth test 65), so it showed somewhere off him and drifted. The victim never showed it.
- Each tick left a print (0x34A002F) at the victim's feet where he was, so it hung in the air as he moved.
- The forward / back throws had no attach code at all.

Now (`yuya.c`, "the drain" and "1219l: the drain attached by a hit"):

- The mark is **EffYuyaDrainMark** (0x34A003F, `yuya_fx.py write_drain_mark`). It is ASBR's drained fighter: three bare
  feet on the chest in a violet glow (asbr_ref de1636f6, Jotaro at 4.6 s, glow median (52, 36, 110)).
  - It is requested in the world (`EffectModule 0x3`) at the victim's chest, 9 x Yuya's size above his feet, size 1 x
    Yuya's size, and moved there by its handle every frame (`yy_dr_mark`).
  - It is made again when it is gone (a Training reset's clear-all) and on each tick, where its 4-frame pop (1.3 -> 1)
    shows the tick in place of the old floor print. It ends by its handle at once.
- `yy_drain_on(slot, t)` is the drain's frame for any source: a tick of 0.8 % every 20 frames, Yuya's gray health, the
  HUD, the mark.
- The down special's cling (mode 13) uses it as before.
- **Attached drains** (`yy_da_*`, one at a time, no time limit as ASBR's ailment):
  - forward / back throw (status Throw with ThrowF / ThrowB's kind): the fighter he holds, the nearest in a capture
    or thrown status within 30 x his size, found in the throw's first 6 frames;
  - the Stand-on neutral special's throw (the command grab's ThrowF);
  - the Stand-on dash attack's follow-up, on its first hit that lands (AttackModule 0x2727).
  - It ends when the victim is KO'd or gone, Yuya is hit or KO'd, the Stand comes on, a special starts (ASBR: a
    skill), the down special clings, or another attach replaces it. Up / down throws attach nothing.
- port_check **E20 msc-bone-effect-moved** (ERROR) now finds a bone request's handle moved with 0x17 in any MSC source
  (docs/ultimate-port-guide.md bug catalogue).

### The neutral special (the command grab) (`tools/yuya_followups_acmd.py` G1_*)

- Damage x 0.65 of ASBR's (was 0.5), to the nearest 0.25: pre-hits 5.25 / 6.25 / 4 / 4 / 4 (was 4 / 4.75 / 3 / 3 / 3),
  23.5 %.
- The throw 3 % / KBG 100 / BKB 70 (was 0.25 / 95 / 60), ASBR's angle 53 kept: 26.5 % in all (was 18).
- The throw's knockback on DK (his % before the grab): 0 % 79.5 -> 96.4, 50 % 86.3 -> 112.1, 100 % 93.0 -> 127.9,
  150 % 99.7 -> 143.7.
- Hit sound: the pre-hits were the pummel's box, SFX type 0x10 (Magic), so Smash's magic hit played on each. Now SFX
  level / type 0 (type 0 is Nothing), so only the ASBR sounds in its sound script play (`yuya_asbr_sound.py`:
  std_swing03 and three energy hits).
- Life steal:
  - the drain attached on the throw (above);
  - and `yy_g1_steal()` 0.5 of its hits' damage healed at once while its motion (0x265) plays and 3 frames after.
    Picked; the ASBR heal of this skill was not decoded.
- The purple glow: the drain mark on the victim (above). Approximated: ASBR's grab colours the victim, which our MSC
  can't do to another fighter.

### Violet footprints (`tools/yuya_fx.py`)

- The glow rings were additive with gain 1.5 on a violet texture, which saturated to white over Smash's bright floors
  (the user's clip).
- Now every glow is alpha blended (`GLOW_DST` 1) in ASBR's footprints01 record colour (0.294, 0.196, 0.784), alpha 0.86
  (`GLOW_RGB`, `GLOW_ALPHA`):
  - the gain is per texture (`violet_gain`: the texture's alpha-weighted mean taken to that colour);
  - the ring alpha is x 1.6 (`GLOW_RING_ALPHA`, picked to match the clip's density).
- The same goes for the Footmark / Sole / Stomp rings and the foot flames (EffYuyaFootFlame, `FLAME_DST`).
- The draw order is glow, skin, streak. The streaks stay additive.
- Before / after: `previews/footprints_violet_before_after.png` in the package (rendered over a frame of the user's
  clip, scratch tool).
- `STOMP_TIP` is 0, as shipped (above).

### The Stand-on dash attack's follow-up (G7, StandOnAttackDashHit 0x266)

Picked (`G7_*`, the generated part of `yuya.c`). ASBR's bullets were 13 flinches a frame apart.

- **Pace.** The motion plays at rate 0.65. 5 small hits 5 frames apart from ASBR's first landing (follow-up frames 16,
  21, 26, 31, 36), then the final hit on frame 41. Highway Star leaves (Stand off) at ASBR's anm 13 / 0.65 (frame 36).
  The last frame is held until the final hit's window is over (frame 43).
- **Small hits** (MSC boxes on the fighter): 3.5 % each, angle 80, KBG 100, set knockback 40, BKB 40, no hitlag. The
  knockback is 84.5 on DK and 83 to 95 for weights 135 to 60: tumble for all.
- **The carry.** From the first hit, the fighter is carried while in hitstun (not in hitstop) to the final hit's place,
  14 forward and 6 up x Yuya's size, reaching it on frame 41 (`yy_dh_carry`, as tico.c's carry: his position, the air's
  stage collision).
- **The final hit**: the game script's `Extra_Special_Hitbox` (49 parameters) at FRAME 26.325 (frame 41 at rate 0.65),
  removed at 27.625.
  - 7 %, angle 45, KBG 60, BKB 60, size 7 at (0, 12, 14), SFX kick (2 / 2), facing 3.
  - HitstunMul 1.5, KBMin 81 (always tumble), KBMax 100 (the low cap).
  - DK (his % before the dash attack): 0 % 81 (KBMin), 50 % 96.2, 100 % and up 100 (KBMax).
- **Impacts**: ASBR's ink + heavy hit (PtcYuyaInkH 0x34A0036, PtcYuyaHitH 0x34A0032) on the fighter's chest from MSC on
  each hit that lands (`yy_dh_impact`). The effect script is empty: its per-motion-frame polls (`yuya_fx.py hitfx`)
  don't line up with the rate.
- Life steal: the drain attached on the first hit that lands.
- The Stand-off down special's runner keeps its pace and hits.

### The Stand-off up special's cap (`tools/yuya_upb_cap.py`)

The launcher (third hit, 8 %, already an Extra hitbox) on DK, his % before the move (hits 1 + 2 add 12):

| DK's % | before (KBG 105, BKB 70, KBMax 140) | after (KBG 26, BKB 94, KBMax 115.4) |
|---|---|---|
| 0 | 102.1 | 102.0 |
| 20 | 115.4 | 105.2 |
| 50 | 135.3 | 110.2 |
| 80 | 140 (capped) | 115.1 |
| 150 | 140 (capped) | 115.4 (capped) |

- KBMax is today's knockback at 20 %, 115.4.
- KBG / BKB are whole numbers that keep 0 % where it was and rise to the cap by 80 %: 115.1 there, the cap at about
  82 %.
- "At 20 %" is read as DK's % before the move.

### Checks

- `tools/yuya_msc_test.py` (this yuya.mscsb, `--vl`): 588 ok, 0 failed. New or rewritten:
  - U drain (1219l): the mark is a world request on the chest, never a bone request; it follows the victim, pops each
    tick, is made again after a clear-all and ends on a hit or KO.
  - FU G7 (1219l): the rate, the hits, set knockback / tumble, the impacts and attach, the carry, the Stand-off frame,
    the hold.
  - FU (1219l): the throws attach (F / B, not Hi / Lw), the command grab attaches and steals, it ends on a special /
    hit / KO.
  - E20: port_check's new check finds the old form.
  - The old build fails U drain, RS2, FU G7 and E20.
- `tools/yuya_fx_test.py`: pure 53 ok; `--bank --hitfx --msc` over the install with this package 148 ok, 0 failed. New:
  the rings and flames alpha blended in ASBR's violet (texture mean x gain), the drain mark entry / model, 0x266 empty.
- `tools/msc_stack_check.py`: 0 problems (yuya 2492 scripts, globals 119 / 128; tico unchanged).
- `tools/yuya_borrow_test.py`: 186 checks, 0 failed. `tools/hitbox_plane_test.py --vanilla`: 0 failed. Highway Star's
  game.bin: 98 boxes, no unresolved joint, max gap 0.83.
- `tools/yuya_followups_acmd.py --check fighters/yuya/yuya.c` and `tools/yuya_upb_cap.py --check`: match.
- Sm4shCommand round trip (SALT): body game.bin 198 / 199 byte-identical (the one failure, 0x6F900DBB, fails the
  same in the shipped file), effect.bin 189 / 189, Highway Star's game.bin 39 / 41 (0xBF7EF5B8 / 0xD61B0C1F, the same
  in 1219f's). The changed scripts (StandOnSpecialNHit, StandOnAttackDashHit with the 49-parameter Extra hitbox and
  fractional FRAMEs, HsOffSpecialHi / AirHi) round-trip; every file is rebuilt byte-identical.
- `tools/port_check.py` over the install through 1219i: 0 errors, 62 warnings, 20 notes; with this package the same.
- Not checked in game.

### Build

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o OUT/yuya.mscsb
    python3 -I tools/yuya_followups_acmd.py --asbr P220DEC --spc SPC_TXT --motions yuya_motions.json \
        --patch INSTALLED/script/animcmd/body --out OUT/body
    python3 -I tools/yuya_upb_cap.py INSTALLED/weapon/tico/game.bin OUT/tico/game.bin
    python3 -I tools/yuya_fx.py feet INSTALLED_EFC P220DEC/4fgm01eff1.xfbin OUT/effect

### Unconfirmed / approximated

- In game: the final hit's fractional FRAME at rate 0.65 against MSC's frame count, the carry's pull, and the hit
  record (0x2727) seeing the ACMD final hit.
- The throws' and the command grab's drain in ASBR (their damage blocks' hlthId wasn't decoded); the 0.5 steal is
  picked; the glow around the grabbed fighter is the chest mark.
- The ring alpha x 1.6 is fitted to the clip.

## Hit effects on the victim (report 2026-12-19; package `yuya_hitfx_on_victim_1219o`)

The report: "many of Yuya and Highway Star's hit effects still happen on their bodies rather than the opponent being
hit". Every hit effect of both objects (Yuya's and Highway Star's effect.bin: normals, aerials, specials, throws, the
footprint carriers, Stand on and off) is now drawn on the fighter that was hit. No executable change and no new ACMD
command: the lookup uses commands the release exe already has (position_vars, got_hit, acmd_vars).

### Cause (from the executable)

- **The axes.** Graphic_Effect2's handler (0x02BDEBAC) passes `Terminate != 0` as EffectModule's place flag (vt +0x4C,
  through vt +0x54 0x02C2A040). Flag 0 puts the effect at the bone's world position plus the offsets on the world axes
  (X times the owner's facing, PostureModule vt +0x74; Y up; Z the world depth) and turns it Y +90 x facing. Flag 1 uses
  the bone's full matrix (Z forward). Vanilla bone-0 calls agree: with Terminate 0 the forward offset is in X, with 1
  in Z. Every hit poll (`hitfx`) had Terminate 0 with the box's forward offset in Z, so the effect was drawn in the
  camera's depth, horizontally at Yuya's (or Highway Star's) own origin: on his body, whatever the reach.
- **The place.** Even along the facing, the strongest box's centre is often on the attacker (a big box, a box on his
  arm) and says nothing about where the victim is.

### Placement

- Each poll (`hit_poll`) sets the box's centre in world units (forward x along the facing, up; FK of the slot's
  animation x `BOX_SCALE` 1.15, the model's size) in VAR_14 / VAR_15, CALLs its file's victim script, and draws its
  effects at `X=VAR_14, Y=VAR_15, Z=0`, Terminate 0 (acmd_vars: variables in Graphic_Effect2's offsets).
- The victim scripts (no frames, no waits: a CALL returns at once) move VAR_14 / VAR_15 to the victim's body point
  nearest the box: forward `Vf + clamp(Bf - Vf, -VICTIM_R, VICTIM_R)`, up `Vy + clamp(By - Vy, VICTIM_LO, VICTIM_HI)`
  (3.5; 2 - 13 above his feet). The box inside him: its centre; beside him: his near side at the box's height.
  - **YuyaHitFxVictim** (body): `Target_Slot_Get(2)`; the victim's `Position_Offset_Get` RelativeTo 1 (VAR_12 forward,
    VAR_11 up). Target 2 is the newest record of his attack, else the fighter whose last attacker he is.
  - **HsHitFxVictim** (Highway Star): Targets 1 / 2 / 12 find nobody from an article (position_vars' find_self matches
    fighters only), so it asks each player slot 1 - 8 `Got_Hit_Check(slot, When, 513, 13)` (a body hit or a
    projectile, by this article's owner) and takes that slot's offsets (slot targets work from an article). When 0
    (since the victim's status began) first, then When 1 (this frame) over it.
  - Nobody found: the box's centre is kept (along the facing now, not in depth).
- **Two victims in one frame:** one effect per poll. Yuya: Target 2's fighter. Highway Star: the highest slot hit this
  frame, else the highest slot hit since his status began.
- **Multi-hits:** each window's poll fires once per window (VAR_13), as before, on its own victim at that frame.
- **The frame after hitlag:** unchanged (ACMD doesn't run in hitlag); the victim lookup runs then.
- **Facing / mirror:** both the box and the victim are read along the attacker's facing (RelativeTo 1 and X x facing),
  so they turn with him.
- **Body 0x266** (the Stand-on dash follow-up): its script is empty since 1219l; yuya.c `yy_dh_impact` draws the
  impacts at the fighter hit (his position variables, chest height 9.5 x size): already on the victim, unchanged.
- Variables: VAR_11, VAR_12, VAR_14, VAR_15 (and VAR_13, the poll's flag), free in both objects' scripts and MSC
  (body uses VAR_16 - 31, Highway Star VAR_0 - 3).

### Tools

`tools/yuya_fx.py`: `hit_effect_cmds`, `hit_poll` (its `kind`), `box_world`, `victim_call`, `clamp_into`,
`victim_offsets`, `victim_place`, `victim_script`, `add_victim_script`, `old_poll_at`, `victim_rework`; `hitfx` adds
the victim script; `hitfx-victim IN OUT --kind body|tico` reworks an installed file's polls in place (any build's).
`tools/yuya_fx_test.py`: a mock ACMD interpreter (`Sim`) runs every poll of both files with a victim beside, above and
below each box, both facings.

### Checks

- `tools/yuya_fx_test.py --bank --hitfx --msc` over the install with this package: 156 ok, 0 failed (new: the polls'
  structure, the victim scripts, 36 placement cases, every poll of both files: body 236, Highway Star 345, each effect
  at the victim's nearest point, never at the box's centre outside him, never at the attacker's origin). `--scripts`
  checks the `scripts` step's output, before `hitfx`: it fails the same on the installed 1219l files.
- `tools/yuya_msc_test.py`: 588 ok, 0 failed. `tools/yuya_borrow_test.py`: 186 / 0 (with Highway Star's installed game.bin).
  `tools/hitbox_plane_test.py --vanilla`: 0 failed. `tools/yuya_hs_twinkle.py --check`: 0 ON_FLAG left;
  `tools/yuya_twinkle_test.py`: 0 failed.
- Sm4shCommand round trip (SALT): body effect.bin 190 / 190, Highway Star's 57 / 57 byte-identical.
- Against the installed files: only the polls changed (body 30 scripts, Highway Star 28; the same frames, levels, ink
  and box centres), plus the one victim script each.
- `tools/port_check.py` with this package last: 0 errors, 62 warnings, 20 notes (the same as without it).

### Build

    python3 -I tools/yuya_fx.py hitfx-victim INSTALLED/body/effect.bin OUT/body/effect.bin --kind body
    python3 -I tools/yuya_fx.py hitfx-victim INSTALLED/weapon/tico/effect.bin OUT/tico/effect.bin --kind tico
    python3 -I tools/yuya_hs_twinkle.py --check OUT/tico/effect.bin

### Unconfirmed / approximated

- Not seen in game. CALL from a weapon's effect agent: no vanilla weapon file uses CALL (fighters' and items' do; the
  handler looks the hash up in the agent's own table).
- Got_Hit_Check When 1 is cleared at the victim's motion step after its ACMD, so whether Highway Star's poll sees it
  depends on the update order (When 0 covers it).
- The victim's body box (3.5 wide, 2 - 13 up) is one size for every fighter; the victim's own size isn't read.
- Highway Star's offsets may be scaled by his posture scale if his EffectModule byte +0x1D is set (some weapon inits
  set it; not checked for Luma's); bone 0's offsets also scale by MotionModule +0xE8 (1.0 at init).
- TransN (joint 0) is taken as the posture position (moved at a hit frame in one body window, Rosalina's AttackHi3).
- The same axis mistake (forward offset in Z with Terminate 0) is likely in the onomatopoeia (`gion_items`) and the
  Stand Rush flash at spine1 (`rush_rework`); not changed here.

## Stand-on tuning (request 2026-12-19; package `yuya_standon_tuning_1219m`)

The user asked: "give the first hit of Stand on forward air autolink, make Stand on up special weaker and have to
return to Yuya rather than teleporting back immediately. Make the uncharged distance slightly further and the fully
charged distance somewhat shorter with less charge time. Also make the pose Highway Star holds during Stand on up special
earlier in the animation before the slide begins"; "reduce the knockback growth and damage by a decent amount on stand on
side special. Also the final hit only connects if it is Stand rushed, please make the multihits connect into the attack
better as it sometimes misses at higher charges"; "make the Stand Rush window in Stand on down special earlier and make
the move do 2/5 shield and have high shieldstun"; "Make stand on neutral special's grab hitbox bigger."

The script changes are made by `tools/yuya_standon_tuning_acmd.py` on the shipped files (every other script byte for
byte; it can be run again: a script it already changed is left alone; `--check` says whether files are its output).

| Move (Stand on) | Before | After | Where |
| --- | --- | --- | --- |
| Forward air hit 1 (5 %, motion frames 10 - 11) | angle 361, KBG 95, BKB 30, SDI 1 | angle 367 (autolink), set knockback FKB 40 / KBG 100 / BKB 0 (47.4 at weight 100: 18 frames of hitstun at any %), SDI 0.5; the victim carried into hit 2 | tico `attackairf`; tico.c `yy_lk_*` |
| Up special hit | 26 %, KBG 105, BKB 71, LHandN (slide pose), size 3.78, FRAME 26 | 18 %, KBG 90, BKB 60, TransN (0, 6, 0), size 4.5, FRAME 19 | tico `specialhi` / `hsspecialairhi` |
| Up special held pose | frame 43 (the slide along the floor, 22 - 44) | frame 20 (crouched, before the slide) from the launch, through the flight and the way back; from 44 at a ledge / once back | tico.c `yy_tv_hold_f`, `yy_tv_rest_f`; `yy_hi_pre_last` 25 -> 18 |
| Up special distance | 33 - 139.297 | 40 - 110 (Stand off unchanged: 23.5 - 139.297) | vl group 16 fields 6 / 8; `yy_hio_dist_max`, tico `yy_tvo_dmax` |
| Up special charge | 60 frames | 40 frames (Stand off still field 17, 60) | yuya.c `yy_hi_on_charge_max` |
| Up special end | Highway Star back at Yuya at once (mode 6) | he flies back (mode 8: 4 a frame x Yuya's size to Yuya + his base offset, facing his way, a hurtbox, no hits); Yuya waits in his end pose; on arrival mode 6 ends it | tico.c `yy_ur_step`; yuya.c `yy_hi_loop`; `yy_hi_travel_max` 120 -> 180 |
| Up special hit effect | the effect script's polls (frames 27 - 45; 1219o: victim-placed) | MSC: 0x34A0032 once, on the flight's first hit on a hurtbox, on the fighter hit (its body point nearest the hitbox, as 1219o's polls; a held motion's script waits, so the polls never ran past frame 20) | tico.c `yy_tv_hit_fx`, `yy_tv_fx_victim`; tico effect `specialhi` / `hsspecialairhi` |
| Side special rapid hits (10) | 1.5 % each, hitlag | 1 % each, DisableHitlag 1; the victim carried with him | tico `specials` / `hsspecialairs`; tico.c `yy_lk_*` |
| Side special finisher | 15 %, KBG 105 | 10 %, KBG 85 (BKB 30) | the same |
| Down special Stand Rush window | from game 26.5 (anm 11) | from 17.5 (anm 7); the cue / flash blocks from FRAME 18 | yuya.c `yy_rush_lw_start`; body `standonspeciallw` / `airlw` |
| Down special shield damage | ShieldDamage 0: (16 + 0) x 1.19 = 19.0 of 50 | ShieldDamage 1: 20.2 of 50 (2/5) | tico `speciallw` / `hsspecialairlw` |
| Down special shield stun | 11 frames (int(16 x 0.58 x 1.19 + 4) - 2) | 25 | tico.c `yy_lw_guard_*` (`yy_lw_stun`) |
| Neutral special grab box | radius 5.34 | 8.0 (x 1.5, `GRAB_R_MUL` in `tools/yuya_specials_acmd.py`), its place kept | body `standonspecialn` |

### Why the side special's finisher only landed in a Stand Rush

Highway Star follows Yuya's motion frame (`yy_follow`). A rapid hit's hitlag froze Highway Star's script while Yuya's
frame ran on, so his travel (`yy_trav`: longer with the charge) and the finisher's single frame (motion frame 38) went
past the frozen victim. In a Stand Rush he plays on his own frame and stops in his own hitlag, so it landed. Now the
rapid hits have no hitlag, and `yy_lk_frame` (every frame, after `yy_pin`) marks a fighter they hit (this frame's
AttackModule 0x2726 2; the fighter in hitstun inside the box around the boxes' place; not Yuya or his team) and moves it
0.6 of the way a frame to the boxes' place: his model's forward 7.0 / up 11.2 x his size, its feet 8 under (FK of
D01SpecialS's boxes on WaistN, motion frames 16 - 37: forward 6.3 - 8.1, up 10.9 - 13.5). A grounded victim is moved
along x only (361 at set knockback 37 keeps it grounded), an airborne one in y too, with the air's collision. None in its
own hitstop is moved. The marks end at the finisher's frame. The forward air uses the same code: hit 1's victim is
moved a 1 / (frames left) part of the way to hit 2's place (forward 7.1, up 11.2, frame 18), as `yy_hc_carry` does.

### The down special's shield stun

A fighter's position variable q 7 (`0x0F0000A0 + 8 (slot + 3) + 7`; 1000 + n = n frames of shield stun left,
WorkModule int 0x11000009; read in exe a9ff5d8f's code, docs/position-variables.md) is written to 1025 on every frame of
a shielding victim's hitstop after the down special hit its shield (this frame's AttackModule 0x2726 4; the fighter in
GuardDamage 0x1E within 25 units x his size), and on its first two frames out of it (1025, 1024: the game may set its
own on either), then left to run. A mark ends when the fighter leaves GuardDamage or after 40 frames.

### Checks

- `tools/yuya_msc_test.py` (this build, `--vl` the new vl file): 613 ok, 0 failed. Updated: Q (the down special's window
  from 17.5; the distances 40 / 110, the charge 40; started on the ground: mode 8, Yuya waits, ends at mode 6, the
  safety at 180; the Stand off still ends at once), R (the pre-launch cap 18; the flight ends in mode 8; the pose 20 /
  44; 27 / 37 frames uncharged / full), X (the vl reads 40 / 110; the charges 40 / 60; the Stand-off 139.297), U / V /
  UL (the Stand-off longest travel `HIO_MAX`). New: R's way back (4 a frame to Yuya + offset, x his size, to where Yuya
  is now, facing his way, a hurtbox, mode 6 on arrival); ST: the side special links into its finisher in all 132 runs
  (charges 0 - 0.9 and 0.999, ground / air, the victim at the first box's centre / far edge, weights 70 / 100 / 120;
  `ss_sim`: the build's MSC placing Highway Star and carrying, set knockback, Smash 4 decay / gravity, the FK boxes;
  without the carry 83 of the 132 miss it), the marking rules, the forward air's hit 1 into hit 2 (18 runs), the down
  special's shield stun, the up special's hit effect (on the victim; nobody: the box) and constants.
- `tools/msc_stack_check.py`: 0 problems (yuya 2496 scripts, globals 119 / 128; tico 503, 119 / 128).
- `tools/yuya_specials_acmd_test.py`: 0 failed. `tools/yuya_fx_test.py`: plain 0 failed; `--bank --hitfx --msc` over the
  install with this package 156 ok, 0 failed. `tools/yuya_hs_twinkle.py --check`: no flag left. `tools/yuya_upb_cap.py
  --check` and `tools/yuya_followups_acmd.py --check fighters/yuya/yuya.c`: match.
- `tools/yuya_borrow_test.py` (over the install's scripts): 186 checks, 0 failed. `tools/hitbox_plane_test.py --vanilla`:
  0 failed; with `--yuya --fixed --fixed-effect` the two "where the generators meant it" checks fail by design (the up
  special's box moved to TransN, its effect polls dropped: against 1219l's evaluated boxes those are the only changed
  ones); no unresolved joint, max gap 0.83.
- Sm4shCommand round trip: body game.bin 198 / 199, effect.bin 190 / 190, tico game.bin 39 / 41, effect.bin 57 / 57
  byte-identical; the same failures as the shipped files (0x6F900DBB, 0xBF7EF5B8, 0xD61B0C1F: none of these scripts).
- `tools/port_check.py` over the install through 1219o: 0 errors, 62 warnings, 20 notes; with this package the same list.
- Not checked in game.

### Build

    python3 -I tools/yuya_standon_tuning_acmd.py INSTALLED/weapon/tico/game.bin INSTALLED/weapon/tico/effect.bin \
        INSTALLED/body/game.bin INSTALLED/body/effect.bin OUT
    python3 -I tools/fighter_param_vl.py set fighter_param_vl_yuya.bin OUT/fighter_param_vl_yuya.bin \
        'm15[0].6=40' 'm15[1].6=40' 'm15[2].6=40' 'm15[3].6=40' 'm15[0].8=110' 'm15[1].8=110' 'm15[2].8=110' 'm15[3].8=110'
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o OUT/yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o OUT/tico.mscsb

### Unconfirmed / approximated

- Nothing checked in game. The shield damage assumes Smash 4 adds ShieldDamage before the 1.19 multiplier; the shield
  stun write assumes q 7 is the counter GuardDamage runs on (the order against the victim's own update is not traced,
  hence the two frames out).
- AttackModule 0x2726 is assumed to report the last collision step's hit when Highway Star's MSC runs (the sims take it
  a frame late). The side special sim keeps Yuya in place (his own motion's movement not modelled).
- The up special's QUAKE(3) from the dropped polls is not played (no MSC call found for it). The victim's body box for
  its hit effect is 1219o's one size (3.5 wide, 2 - 13 up).
- The way back flies straight through the stage (a Stand), at a picked 4 a frame.

## Autocombo, shield chains, Mario's jab, the dash (requests 2026-12-19; package `yuya_standoff_autocombo_1219n`)

The user: "Please make Yuya's up air not have the sideways hitting sourspot. ... Please make up smash have slightly
less recovery. Please add Yuya's dash animation from ASBR for his initial dash, keep his run for his run. Please make
back air slightly weaker. Add autocombos to Yuya and Stand on Yuya. Autocombos should only happen if jab hits an
opponent's hurtbox and the attack button is being pressed continuously. Yuya: Jab 1 -> Forward tilt -> uncharged
Fsmash -> Uncharged neutral special. Stand on: Jab 1 -> Down tilt -> uncharged Fsmash -> Side special"; then "make
sure Yuya's chains in both stand on and stand off can happen on shield", "the moves in them should be faster and have
lower knockback and 40% of their original damage other than jab and the ending special", "Autocombos shouldn't be
doable on shield", "make Yuya and Highway Star's jabs similar in knockback to Mario's jab 1". (The Stand-off up
special's cap from the same message is 1219l's.) Install after `yuya_standon_tuning_1219m`.

### The autocombo (yuya.c `yy_ac_*`, `yy_chain_shift`, `yy_chain_frame`; tico.c `yy_ac_*`, `yy_chain_report`)

Built on the cancel chain (G9): it is the chain's held-attack path.
- **Start:** jab 1 (status 0x25, on the ground), attack held when it starts. The Stand-off dash attack (0x27, jab 1's
  clip) doesn't start one.
- **Each step** goes on on the chain's first open frame (after hitlag, `global3` 0) only while attack has been held
  every frame since the jab (`ControlModule(0x2712, 0)`; released once: over), on the ground (`global18` 0), and the
  step just made hit a hurtbox and touched no shield. Stand off: jab 1 -> forward tilt 0x28 -> forward smash 0x2B
  (its hold skipped: a chained smash never charges) -> neutral special 0x152. Stand on (Highway Star's jab,
  `yy_standon_motion(0x50) == 0x253`): jab 1 -> down tilt 0x2A -> forward smash -> side special 0x153. The Stand is read
  at each step. "Uncharged": the smash's hold is skipped; the neutral special releases at once when special isn't held
  (`yy_fn_loop`), the side special charges only while special is held (`yy_s_charge`).
- **A press goes first:** any new input the chain takes (`yy_chain_pick`: a tilt, a smash, a special, the Stand toggle)
  fires as before and ends the autocombo. Stand Rush (G8): no special, so the autocombo stops after the smash.
- **Shield:** never. A jab, tilt or smash that touched a shield gives no next step; a move that hit a hurtbox and a
  shield (two fighters, or two frames) counts as shielded (the shield wins). The normal chain still opens on a shield.
- **Its tilt and smash** (not jab 1, not the special): damage x 0.4 (`yy_ac_dmg`, POWER_MUL_5TH 0x0F0003FA: the knockback
  figured from the full damage), motion x 1.5 (`yy_ac_rate`, `MotionModule(4, rate)` outside hitlag; the hitboxes follow
  the motion's frames; Highway Star's paired motion at the same rate through VAR_26 + 128), knockback lower: Yuya's own
  x 0.5 (`yy_ac_kb`, VAR_20 -> REACTION_MUL through the chain's prologue, in place of the chain's 0.6) with x 2.4
  hitstun (`tools/yuya_autocombo_acmd.py`: body attacks3 / attacks4 set LASTHIT_HITSTUN_MUL 0x0F000052 right after their
  boxes when VAR_20 is 0.5), so half the launch and 1.2 x the hitstun; Highway Star's x 0.75 (tico.c `yy_ac_kb`: the
  hitstun multiplier counts fighters' hits only, the hook looks for the attacker among the fighters' attack records,
  so his steps keep their hitstun from the knockback). Outside the autocombo nothing changes (the chain's own 0.6
  included).
- Estimates on a 100-weight fighter (knockback; hitstun = knockback x 0.4, frames), the move's own -> the autocombo's:

  | victim % before jab | Stand off forward tilt | Stand off forward smash | Stand on down tilt | Stand on forward smash |
  |---|---|---|---|---|
  | 0 | 27 -> 13 (hitstun 10 -> 12) | 73 -> 32 (29 -> 31) | 90 -> 65 (36 -> 25) | 75 -> 49 (30 -> 19) |
  | 30 | 33 -> 17 (13 -> 15) | 107 -> 49 (42 -> 47) | 112 -> 81 (44 -> 32) | 109 -> 75 (43 -> 30) |
  | 60 | 40 -> 20 (16 -> 19) | 140 -> 66 (55 -> 62) | 134 -> 98 (53 -> 39) | 144 -> 101 (57 -> 40) |
  | 100 | 49 -> 24 (19 -> 23) | 184 -> 88 (73 -> 84) | 163 -> 119 (65 -> 47) | 189 -> 135 (75 -> 53) |

  Next step's first hit after the fire: forward smash about 7 frames at x 1.5 (motion frame 11), neutral special 18 / 24
  (up, low / forward; README "Neutral"), side special Highway Star's frame 16, down tilt 3.
- **VAR bits.** VAR_23 (0x0F000317): + 256 the move hit a hurtbox, + 512 a shield, + 1024 the autocombo is live, + 2048
  the move is an autocombo tilt / smash, + 4096 the step asked is the autocombo's. VAR_26 (Yuya's yy_var(2), Highway
  Star's shared slot 2): + 128 the move is an autocombo tilt / smash, + 256 / + 512 Highway Star's hit was on a hurtbox
  / a shield. `yy_dh_loop` / `yy_dh_report` read the dash follow-up bits below 128 only.

### Chains on shield (checked in the executable)

`AttackModule(0x2726, mask)` (MSC handler, `0x02C09C0C`) clears AttackModule +0xC4 on each call and ORs `1 << kind` of
each pending hit record (record byte +0x23; kind 5, search boxes, skipped; kind 1 with +0x2B set skipped) into it, and
+0xC4 into +0xC8 (since the move started). Bit 2 (kind 1) is a hurtbox, bit 4 (kind 2) a shield (vanilla: Ryu's
specials cancel on 6, hit or shield; Kirby's star missile checks 2). Records are written by the module's event
handlers (`0x02C0F0A4`, `0x02C0F658`, `0x02C0FA8C`, `0x02C0FB60`) from the event's +0x14 kind. There is one
AttackModule vtable (`0x10103524`, +0x334 = `0x02C0ACFC`), so fighters and weapons (Highway Star) share it, and its
per-frame step is called from the fighters' post-collision phase (`0x02E41114`) and the weapons' (`0x02BBF060`,
`0x02BBF400`, `0x02BC02B4`) with no hitlag test. So: Yuya's own shield contact sets mask 4 the same way a hit sets 2;
Highway Star's report (`yy_frame -> yy_pin -> yy_follow -> yy_chain_report`, every frame, hitlag too) sees his; the
attacker's shield hitlag is the same StopModule hitlag (`global3`), so the chain waits it out as for a hit. No path
missed a shield: the change is that the hit kinds are now told apart (`yy_hit_kinds`, one reader for the chain and
the autocombo), so the autocombo can refuse a shield while the chain opens on both.

### Mario's jab 1 (`tools/yuya_autocombo_acmd.py`)

Smash 4's vanilla Mario `attack11` (body game.bin): three boxes, 2.5 %, angle 361 / 361 / 80, KBG 100, FKB 15 / 10 /
15, BKB 0, frames 2 - 4: set knockback 15, about 30 knockback at any % (hitstun 11 - 12). Ours take his main box's
angle 361, KBG 100, FKB 15, BKB 0 and keep their damage:

| | before | after | knockback 0 / 50 / 100 % before -> after |
|---|---|---|---|
| Yuya attack11 (Stand off; the Stand-off dash attack plays it) | 8.5 %, 361, KBG 95, FKB 0, BKB 30 | 8.5 %, 361, KBG 100, FKB 15, BKB 0 | 53 / 88 / 123 -> 30 |
| Highway Star attack11 (Stand on) | 6 %, 361, KBG 80, FKB 0, BKB 30 | 6 %, 361, KBG 100, FKB 15, BKB 0 | 47 / 69 / 92 -> 30 |

Jab -> tilt: about 12 frames of hitstun after the hitlag. The autocombo's tilts hit on their first frame (Yuya's
forward tilt, game frame 2) or about 3 frames in at x 1.5 (Highway Star's down tilt, 5): they connect. Through the
normal chain (x 1): Yuya's forward / down tilt (2 / 6) and Highway Star's down / forward / up tilt (5 / 8 / 10)
connect; Yuya's up tilt (12) and the smashes (9 - 22) no longer do from the jab at any % (Mario's jab 1 doesn't link
into his smashes either). The hit effect stays the shipped one (not rebuilt; `yuya_fx.py` would read FKB 15 as a rush
hit).

### Up air, back air, up smash (Stand off)

- **Up air** (body attackairhi, Captain Falcon's down air flipped): the sideways sourspot (box 1, bone 9: 14 %, angle
  361, KBG 100, BKB 40) takes box 0's angle and BKB (90, BKB 10): the move sends up wherever it hits. Both boxes keep
  their places and sizes (the reach). Box 1's knockback at 0 / 50 / 100 %: 74 / 130 / 186 sideways -> 44 / 100 / 156 up.
- **Back air** (body attackairb, DK's): clean (frame 7, three boxes) 13 % KBG 97 -> 12 % KBG 92; late (frame 9) 8 % KBG
  100 -> 7 % KBG 95; BKB, angles, sizes kept. Knockback at 0 / 50 / 100 %: clean 51 / 102 / 153 -> 47 / 92 / 138, late
  34 / 69 / 104 -> 31 / 61 / 91.
- **Up smash** (Fox's): cancel frame (vl group 1 row 0x63 byte 2) 56 -> 50, 6 frames less recovery. No MSC test of it
  (the up smash's status loops take the game's cancel).
- `tools/yuya_borrow.py` MOVES carries the same: `retune` on body_uair / body_bair (applied to the source's boxes in
  `Mover.hit`, `retuned()`), body_usmash `cancel=50`; `build_scripts` adds the autocombo hitstun to attacks3. A full
  `scripts` run over the installed files gives the shipped game.bins byte for byte (body and Highway Star).

### The initial dash (ASBR's step)

A02Dash (Stand off and on: one motion) is ASBR's dash, `PL_ANM_BAS_STEP_FRONT` `bas_step_front_st` (7 anm frames)
joined with `PL_ANM_BAS_STEP_FRONT_END` `bas_step_front_ed` (6): 29 game frames (was 31, `bas_dash_front[0-15]`), in
place, not looping (Rosalina's flags), so the dash still goes to Run from frame 16 (its STRANS_ON) and to Wait at its
end on its last frame's standing pose. A02Run keeps `bas_dash_front`. The rules (`tools/MovesetMapper/rules/
asbr_4fgm01.json`): a main-set Dash pick and the stand_on Dash pick, both `bas_step_front_st` + join
`bas_step_front_ed`. Built with `yuya_motions.py --only 'Dash$'` and only A02Dash spliced into the shipped body
main.pac (its other 328 entries kept). Highway Star keeps his shipped A02Dash (`bas_s_dash_front`): the mapper would
pair him with his own step (`4hws01_bas_s_step_front_st`, 15 frames) through the entry map; not shipped, as asked. The
proxies HS_TrallN / NeckN / SpineN in Yuya's new A02Dash come from that step clip (nothing in the dash uses them).
Preview `previews/dash_before_after.png`.

### Checks

- `tools/yuya_msc_test.py --vl (this vl) --acmd (this body game.bin)`: 677 ok, 0 failed (with 1219m's ST checks; the
  mocks' AttackModule(0x2726, mask) answers from the move's hit kinds, `hit_answer`). New: AC (each step on its
  first open frame, Stand off / on, held / released, the press first, the air, hitlag, the rate, 40 % / knockback only
  in the autocombo, jab and special untouched, Highway Star's 0.75 / 0.4 / x 1.5) and SH (a shield and a hurtbox told
  apart: the chain opens on a shield on both Stands, the autocombo doesn't: a shielded jab with attack held gives no
  tilt, a shielded tilt mid-combo no smash; both in one move: none); FU / Z / RS updated for the kind bits.
- `tools/msc_stack_check.py`: yuya 0 of 2501 scripts with problems, globals 119 / 128; tico 0 of 508, 119 / 128 (no
  new globals: the autocombo lives in VAR_23 / VAR_26 bits).
- `tools/yuya_autocombo_acmd.py --check`: 6 ok (the shipped 1219m files: the first three fail, as they should).
  `tools/yuya_standon_tuning_acmd.py --check` and `tools/yuya_upb_cap.py --check` on this package's files: 1219m's and
  1219l's changes there.
- `tools/yuya_fx_test.py`: pure 0 failed; `--hitfx --msc` over the install with this package 106 ok, 0 failed.
- `tools/yuya_borrow_test.py --vl`: 186 checks, 0 failed (over the installed scripts; the hits' values checked
  against the source's with the retune). `tools/hitbox_plane_test.py --vanilla`: 0 failed.
  `tools/yuya_motions_test.py`: 0 failed.
- Sm4shCommand round trip (SALT): body game.bin 198 / 199, Highway Star's 39 / 41, every file rebuilt byte-identical;
  the failures are the shipped files' own (0x6F900DBB back air, 0xBF7EF5B8 / 0xD61B0C1F: -0.0 offsets come back +0.0).
  The changed scripts round-trip (the back air's -0.0 as before).
- `tools/port_check.py` over the install through 1219m: 0 errors, 62 warnings, 20 notes; with this package the same.
- Against the installed files: body game.bin 5 scripts (attack11, attackairhi, attackairb, attacks3, attacks4), Highway
  Star's 1 (attack11), body main.pac 1 entry (A02Dash), the vl 1 byte; the MSC sources before this change compile to
  1219m's shipped yuya.mscsb / tico.mscsb byte for byte.

### Build

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 -I tools/yuya_autocombo_acmd.py INSTALLED/body/game.bin INSTALLED/weapon/tico/game.bin OUT/body/game.bin \
        OUT/weapon/tico/game.bin
    python3 -I tools/yuya_borrow.py vl INSTALLED_VL OUT_VL
    python3 -I tools/yuya_motions.py ... --only 'Dash$' (the usual inputs, "Rebuilding" above), then A02Dash spliced
        into the installed motion/body/main.pac

### Unconfirmed / approximated

- Not seen in game. LASTHIT_HITSTUN_MUL from Yuya's ACMD on his own hits is the documented hook
  (docs/native-notes.md "Hitstun x for a move's hits"); writing it also multiplies the hitstun left of the last fighter
  hit (the previous step's victim): on a hit the same frame the new hitstun replaces it; if the step whiffs, that
  victim's few frames left are x 2.4.
- The link estimates are the knockback formula on a 100-weight fighter on the ground, with no DI, rage or stale moves;
  the victim's travel (a 32-knockback launch slides about 9 units) and Highway Star's reach are not modelled.
- The vl is 1219m's (`yuya_standon_tuning_1219m`: group 16 fields 6 / 8) with group 1 row 0x63 byte 2 56 -> 50 on top.

## Stand fixes and tuning (requests 2026-12-19; package `yuya_stand_fixes_1219p`)

The user: "When doing a Stand Rush in the air, airdodge happens immediately as well. Please fix this. Also please make
Stand On side special's multihit segment slightly longer in duration. Highway Star has a bug where effects and hitboxes
don't spawn if it cancelled into the move beforehand via IASA (Ex. Up air -> Up air, all up airs after the first have
no hitbox or effects.) Highway Star's normals and aerials also aren't special cancellable. Please increase the
knockback growth on the final hit of Stand On neutral special. Please keep the current pose for Highway Star as the
charge pose for Stand on Up special, but make it continue the animation after the release. Please remove Yuya's
leftover crawl and angled forward smashes from Rosalina. Please increase Jab's hitstun for both Yuya and Highway Star.
Highway Star doesn't do an autocombo. Please make Yuya's autocombo forward smash have 1.5x hitstun from normal and even
deal less knockback, as well as make the autocombo neutral special cut a few frames of startup. ... Also make it so
stand off dash attack can start autocombos and is treated the same as jab. Please make it so Stand off up special isn't
cancelled by leaving an edge and continues on its path. Please make it so Stand on down tilt is much weaker and still
sends up to make it a consistent combo starter." Also in this package, the deferred fix of the onomatopoeia / Stand
Rush flash offset. Install after `yuya_standoff_autocombo_1219n`. No exe change, no vl change, no new script or motion.

### Air Stand Rush: the air dodge (yuya.c `yy_ad_ok`, `yy_spec_ok`)

Cause: the Stand Rush turns the air dodge group (0x1f00000d) off from the per-frame hook (func_82, which runs before
the status), but its end asks Fall (`yy_rush_check`: func_16(0xe)), and Fall's main (func_501) turns its air groups
back on (func_40: 0x1f000008 - 0x11) and runs its loop at once (func_78) on the same frame. The shield press that
started the Stand Rush was still in the buffer (it doesn't age while the World_Stop pause holds the game), so the
loop's air dodge ask (func_62) took it. The in-game report matches: the dodge came "immediately". Fix: func_62, the
air dodge's one way in, also asks `yy_ad_ok()`: 0 while `yy_rush_ad` is on (the Stand Rush's press held, or let go
and not pressed again; a fresh press puts it to 0 in the hook before the status runs, so it dodges). The specials'
asks had the same hole (groups 0x1f000000 / 0x1f00000a): Rosalina's special hooks global25 - 28 (func_72: none = 1)
are now `yy_spec_ok`, 0 while a Stand Rush blocks the specials (`yy_rush_on && yy_rush_free() != 1`, as
`yy_specials_frame` decides). Before -> after (the old / new build in the test's emulation): Fall's first frame after
an air Stand Rush air dodged ([(0x22, 1)]) -> nothing. New `port_check` C10 hook-group-off (WARN; guide row).

### Stand-on side special's multihit (yuya.c / tico.c `yy_s_mh_rate`)

Yuya's StandOnSpecialS / Air (0x260 / 0x25F) plays frames 16 - 38 at rate 0.8 (`yy_s_charge`'s phase 2; the split
in the air, `yy_split`), Highway Star following it (`yy_follow`: the same rate on Yuya's frame). The multihit: 22 ->
27.5 frames, the move 5.5 frames longer; its hits are the same ones (their frames on the motion), only further apart.

### Highway Star: IASA into the same move (tico.c `yy_restart_due`, `yy_restart`)

Cause: a Stand-on move cancelled into itself (up air -> up air) is the same paired motion again, so `yy_follow` saw his
motion already playing (`MotionModule(0x7) == hm`) and only set his frame back to Yuya's: the motion never started
again, so its game and effect scripts, whose frames had passed, didn't either. Fix: a drop of Yuya's frame to the start
(below 3, from more than 3 above it) on a Stand-on attack (0x253 - 0x269, none of which loops) is the move starting
again: the old move's hitboxes go (`AttackModule(0x2719)`), REACTION_MUL back to 1, and the same motion is changed to
again on Yuya's frame (a change to the motion already playing runs its scripts from the start: the guide's Lucario
Spirit Bomb row). The footprint effect carrier (`yy_fp_follow`) the same. Hitlag and the smash charge hold the frame
and never drop it. Old / new build: motion starts on a same-move repeat [1, 0, 0, 0, 0] -> [1, 0, 0, 0, 1]. New
`port_check` W21 article-same-motion-restart (WARN; guide row).

### Highway Star's autocombo and special cancels (tico.c `yy_claim_keep`)

Cause: his chain / autocombo reports reach Yuya through Yuya's VAR_26 only once it holds the claim (2: yuya.c
`yy_chain_share` writes it only past 1.5, `yy_chain_report` reports only from 2 on), and he claimed it once, in
`yy_find_owner`, when he had no owner. The diag build read v26 = 0 in every `yv` line, so none of his hits (the special
cancels on his normals / aerials and the autocombo, both from the chain report) reached Yuya; the dash attack's
follow-up, whose report doesn't look at the claim, did. Fix: `yy_claim_keep()` in `yy_pin` every frame he has an owner:
below 1.5 (0 lost, 1 made) -> 2, the report bits above kept. Old / new build: VAR_26 after his hit with the claim at
0: 0 -> 259. What zeroes it in game is not found.

### Stand-on neutral special's final hit (body game.bin `standonspecialnhit`)

The throw (Throw_Specifier 0, 3 %, BKB 70, after the pre-hits' 23.5 %): KBG 100 -> 130 (`yuya_followups_acmd.py`
G1_THROW_KBG). Knockback at 0 / 50 / 100 / 150 % (weight 100): 97.3 -> 105.5, 114.8 -> 128.2, 132.3 -> 151.0,
149.8 -> 173.7.

### Stand-on up special: the charge pose and the flight (tico.c `yy_hi_pre_last`, `yy_tv_rate`, `yy_tv_pose`)

Before: the pair stood on frame 18 while Yuya charged and on 20 (rate 0) through the whole flight. Now it stands on 20
(the pose of the flight, as asked) while Yuya charges, and from the launch plays on: frames 20 -> 43.5
(`yy_tv_fly_last`, the dive) over the flight at `yy_tv_rate` = min(1, 23.5 / the flight's frames): 0.881 uncharged
(distance 40), 0.641 fully charged (110); held on 43.5 if the flight runs longer; the way back (md > 7.5) at rate 1 to
its end, held there. The hit (FRAME 19) is inside Float_Var_Compare(VAR_4 0x0F000304 > 0.5) in specialhi /
hsspecialairhi: VAR_4 is 1 from the launch (`yy_hi_live`) and 0 whenever he follows Yuya, so the charge's change to
frame 20 (which runs the commands at frames <= 20) doesn't make it and the launch's does. Its sword trail (effect.bin)
moves from FRAME 20 to 21 for the same reason: the launch starts it a frame later as the motion plays on.

### Crawl and the angled forward smashes (yuya.c `yy_has_crawl`, `yy_s4_angled`)

Rosalina's Squat main turned crawling on (SquatF 0x13 / SquatB 0x14): func_601 by her "Has Crawl" fighter_param
(0x1300011B, 1 in her vl), func_619 / func_621 the Squat loops' ways in; and her forward smash picked AttackS4Hi /
AttackS4Lw (0x5E / 0x61) by the stick (func_291). Both answer 0 for Yuya now: no crawl, the forward smash always
AttackS4S (0x5F; Stand on: StandOnAttackS4S). The base trap is in `reference/port_bases.json` (rosetta).

### Jab hitstun (body / Highway Star game.bin `attack11`)

Both jabs' box becomes Extra_Special_Hitbox (the same 41 parameters) with HitstunMul 1.5: set knockback 29.9 (FKB 15,
KBG 100, BKB 0, weight 100), hitstun 12.0 -> 17.9 frames; knockback kept. The Stand-off dash attack plays attack11, so
it gets it too.

### The autocombo (yuya.c `yy_chain_shift`, `yy_fn_release`; body game.bin `attacks4`)

- Forward smash (Stand off): VAR_20 x 0.5 -> x 0.4 (`yy_ac_kb_smash`, `yy_ac_kb_of`), and its stun block sets x 3.75
  (`yy_ac_stun_smash`; `yuya_autocombo_acmd.py` STUN per script): 0.4 x 3.75 = 1.5 x the smash's own hitstun.
  At 0 / 50 / 100 %: own knockback 63.2 / 118.4 / 173.5 (hitstun 25.3 / 47.3 / 69.4); in the autocombo knockback
  31.6 -> 25.3, 59.2 -> 47.3, 86.7 -> 69.4, hitstun 30.4 -> 37.9, 56.8 -> 71.0, 83.3 -> 104.1 frames. The tilt keeps
  x 0.5 / x 2.4; Highway Star's steps keep x 0.75.
- Neutral special (Stand off): VAR_23 + 8192 marks the autocombo's special; `yy_fn_release` starts it 6 frames later
  in its motion (`yy_ac_fn_cut`): the first hit 24 -> 18 frames after the release forward, 18 -> 12 up / low.
- The Stand-off dash attack (status 0x27, motion attack11's, the jab's box) starts one like jab 1: attack held from its
  start, it hits a body -> forward tilt -> forward smash -> neutral special. Stand on, the dash attack doesn't (its
  follow-up is 1218's).

### Stand-off up special: off a floor's end (tico.c `yy_tv_gnd`, `yy_fly`, `yy_slide`)

Before: from the ground, at a floor's end the slide asked the ledge code and the flight ended there (mode 7, the
recovery's pull) or caught a ledge. Now a flight started on the ground (Yuya's SITUATION 0 at the launch) goes on: off
a floor's end level, in its direction, until its distance is used up; no ledge catch; a wall still ends it. Started in
the air: as before (its ledge). Old / new build at a ground edge: mode 7 -> 6.

### Stand-on down tilt (Highway Star game.bin `attacklw3`)

Both boxes 9 % -> 5 %, angle 77 -> 85, KBG 95 -> 30, BKB 62 -> 50. Knockback at 0 / 50 / 100 / 150 %: 85.7 -> 56.1,
122.3 -> 63.5, 158.8 -> 70.8, 195.4 -> 78.2 (no tumble: 80); hitstun 34 -> 22, 49 -> 25, 64 -> 28, 78 -> 31 frames; in
the autocombo (x 0.75) 42.1 / 47.6 / 53.1 / 58.6.

### The onomatopoeia and Stand Rush flash offset (both effect.bin; `yuya_fx.py`)

Graphic_Effect2 0x34A002C / 3B / 3C / 3D on bone 0 with Terminate 0 places its offset on the fighter's axes (X x
facing forward, Y up, Z depth: 1219o "Cause"), and the forward offset was in Z (toward the camera). X = the old Z, Z =
0: 147 calls in Yuya's effect.bin (13 scripts), 1 in Highway Star's. `yuya_fx.py` rush_call / gion_items / rush_rework
write it in X now.

### Checks

- `tools/yuya_msc_test.py --vl (installed vl) --acmd (this body game.bin)`: 708 ok, 0 failed (677 before). New NP
  (`p1219_checks`, 28 checks): NP1 air dodge / specials in an air Stand Rush, a fresh press dodging; NP2 the side
  special's rate; NP3 the same-move restart (and never on a held frame, a drift or a loop); NP4 / NP9 the claim; NP7
  crawl and angled smash; NP10 the autocombo's special and smash values, the dash attack; NP11 the up special off an
  edge from the ground / air. Updated: R (split rate), G6 / the flight pose (20, VAR_4, the rate), AC (smash 0.4,
  VAR_23 8192, the dash attack now starting one Stand off).
- `tools/msc_stack_check.py`: yuya 0 of 2510 scripts with problems, globals 119 / 128; tico 0 of 517, 121 / 128.
- `tools/yuya_1219p_acmd.py --check` on this package's files: 12 ok (the installed 1219n files fail, as they should).
  `tools/yuya_autocombo_acmd.py --check`: 6 ok; `yuya_standon_tuning_acmd.py --check`: nothing to change;
  `yuya_upb_cap.py --check`: match.
- `tools/yuya_fx_test.py`: pure 0 failed; `--hitfx --msc` with this package 107 ok, 0 failed (new: the bone-0
  Terminate-0 gion / rush calls have Z 0: 148 calls; it fails on 1219n's files).
- `tools/yuya_twinkle_test.py`: 17 ok, 0 failed (new: W21 on tico.c without its restart WARN, as is none).
- `tools/yuya_borrow_test.py --vl`: 186 checks, 0 failed (over this install's scripts, with the report of a
  `yuya_borrow.py scripts` run over the pre-borrow 1219d files; the old report from 1219d's run fails the 1219n retune's
  two moves, as it should). A `scripts` run over this install writes this package's body / Highway Star game.bin byte
  for byte. `tools/hitbox_plane_test.py --vanilla`: 0 failed.
- Sm4shCommand round trip (SALT): body game.bin 198 / 199, effect 190 / 190, Highway Star's game 39 / 41, effect 57 /
  57; the failures are the shipped files' own (0x6F900DBB, 0xBF7EF5B8, 0xD61B0C1F, as 1219n); the changed scripts
  round-trip.
- `tools/port_check.py` over the install through 1219n: 0 errors, 62 warnings, 20 notes; with this package the same
  lines. W21 and C10 WARN on the 1219n sources (yy_follow / yy_fp_follow; func_62 and the special hooks) and not on
  these; no other fighter in the repo is flagged by C10.
- Against the installed files: body game.bin 3 scripts (attack11, attacks4, standonspecialnhit), effect.bin 13;
  Highway Star's game.bin 4 (attack11, attacklw3, specialhi, hsspecialairhi), effect.bin 3 (specialhi, hsspecialairhi,
  attacks4: the flash). The MSC sources before this change compile to 1219n's shipped yuya.mscsb / tico.mscsb byte for
  byte.

### Build

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/yuya.c -o yuya.mscsb
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/yuya/weapons/tico.c -o tico.mscsb
    python3 -I tools/yuya_1219p_acmd.py INSTALLED/body/game.bin INSTALLED/body/effect.bin \
        INSTALLED/weapon/tico/game.bin INSTALLED/weapon/tico/effect.bin OUT
        (writes OUT/body/{game,effect}.bin, OUT/tico/{game,effect}.bin; --check on them; --table the numbers)

### Unconfirmed / approximated

- Not seen in game. The IASA restart relies on a change to the motion already playing starting its scripts again
  (seen for Lucario's Spirit Bomb), not yet on Highway Star.
- The claim fix compensates for VAR_26 reading 0; what clears it is not found.
- VAR_4's Float_Var_Compare on a weapon (VAR_3's compares on Highway Star already work in game); the trail on FRAME 21.
- "1.5x hitstun from normal" is read as 1.5 x the forward smash's own (non-autocombo) hitstun; KBG 130, the down
  tilt's values and the side special's 0.8 are picks. Numbers: the formula on a 100-weight fighter, no DI / rage /
  staleness; the autocombo's 40 % damage is not in the "own" knockback.
- The up special's ground / air choice is Yuya's SITUATION at the launch.
