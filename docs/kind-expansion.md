# Fighter kind expansion (a growing roster)

Goal: real fighter kinds beyond the game's 65 (`0x00`-`0x40`), each a first-class kind with its own
files, params, motion table and UI entry; no per-match or per-slot limit (the alternative of reusing
the Fighting Mii Team kinds, docs/new-fighter-slot.md, caps at three and breaks that mode).

Scoping pass (static analysis of cross_f.rpx; **nothing patched or tested in game yet**). Details:
- [kind-expansion-code.md](kind-expansion-code.md): switches, bounds, tables, UI ids, data files,
  encodings; the per-new-kind record. Tool: `tools/kind_code_scan.py` (`--scan`, `--params DIR`,
  `--plan FILE`, `--json`).
- [kind-expansion-ram.md](kind-expansion-ram.md): per-kind arrays in RAM. Tool:
  `tools/kind_ram_scan.py` (`--summary`, `--csv`, `--missed`, `--loops`, `--plan N`).

## Verdict

Feasible. Nothing found makes kinds above `0x40` impossible.

| Part | Job | Strategy | Confidence |
|---|---|---|---|
| FighterParamManager `[0x102FF448]` (0x25B0 bytes: 9 `[0x41]` arrays from `+0x111C`) | 1344 instructions in 853 functions address the arrays; 993 with the kind built into the offset | (d): grow the allocation, move the per-kind block to its end, keep the old vl array as a mirror for kinds 0x00-0x40: **165 immediates + 2 sizes + 3 loop counts + 2 small hooks**; the 928 constant-kind reads stay untouched, so a missed site still works for vanilla kinds. N ≤ 0x13F (`--plan N`: N = 0x60 → allocation 0x40B0) | inventory high, plan medium |
| Equipment-ability object `[0x10353FC0]` (0x424 bytes, `[0x41]` array at `+0x320`) | 402 accesses, all in the vl load / unload cases | grow in place: 2 size words (`0x02EA5964`, `0x02EA5978`) | high |
| AI object `[[0x102FAD78]+0x794]` (8 × 0x488 records ending in two `[0x41]` amiibo-learning arrays) | 54 instructions in 4 functions | cap: guard the two increments (`0x0274FE18`) with kind < 0x41 (2 small caves); amiibo don't learn against new kinds | high |
| 65-case kind switches | 6 | extend each in a cave (its `bgt` → a stub + one entry a kind) | high |
| Tables (names ×3, value tables ×6, character names) | 10 | cave copies with more entries, readers repointed (~20 relocations moved) | high |
| Immediates (bounds, size getters, UI counts) | 17 | one word each | high |
| Partial switches, predicates, range checks | 62 | none (new kinds take the defaults) | medium (range checks sampled) |
| Kirby copying new kinds | 11 (six 58-entry tables) | optional, later | high |

Per new kind (code and tables): **33 sites**, about 48 words in place, ~20 relocation moves,
~3 KB of cave; the grown code space has ~207 KB free above `0x04B84800`.

## Per new kind: minimum native support (a fighter driven by its own MSC)

- Specializer: a base fighter's singleton (`fighter+0x7538` is read unchecked). Smallest bases:
  purin (4 slots), donkey (5), samus / ganon (6), mario (8).
- Descriptor: its own copy of the base's (kind at `+0`, its own motion table at `+4`, `+0x1C` = 0,
  written at run time: the copy must be writable).
- vl params: copies of the base's load / unload cases storing into the new kind's fields (and loading
  the base's file too: the base's native code reads the base's slot at fixed offsets).
- Size tables, sound class: the base's values. AI: the two AI switches default to the generic AI.
- Data: fighter_param.bin entry (word 0 = kind), `fighter_ai_nfp_learning_param.bin` entry k = kind
  k, vl file, ui_character_db entry (ids 59-199 free; the random-select set caps the database at 96
  entries: 14 new characters before it must widen), ui_layout_db, audience_ouen_param, names
  (melee.msbt), portraits, the fighter folder.

## Data files for a new kind

`tools/add_fighter.py` writes them from an "extra kinds" record (`tools/extra_kinds.json`, the
record of kind-expansion-code.md 3.3) and a base fighter, into a folder laid out like `data/` (only
the changed or new files). Each new row is a copy of the base's. Every edited param file is re-read
with `s4param.py` and checked: without the added rows it rebuilds byte-identical to the input.
Kinds must be consecutive from `0x41` and character ids from 59, because some files are positional.
Run every record in one call on the vanilla files.

```
python3 tools/add_fighter.py --param VANILLA/param --ui VANILLA/ui --out OUT --kinds tools/extra_kinds.json
python3 tools/add_fighter.py --kinds tools/extra_kinds.json --only supamario \
        --folder VANILLA/fighter/mario OUT [--model DIR_WITH_MODEL]
```

| file | keyed by | what is added |
|---|---|---|
| `param/fighter/fighter_param.bin` | word 0 = kind (searched; the kind-map loop is patched to cover new kinds) | the base's entry with word 0 = kind, appended |
| `param/fighter/fighter_param_vl_<name>.bin` | file name (vl name table) | the base's file, byte for byte |
| `param/ai/fighter_ai_fighter_param.bin` | value 0 = kind | the base's entry, appended |
| `param/ai/fighter_ai_nfp_learning_param.bin` | **position** (entry k = kind k) | the base's entry at position kind, value 0 = kind |
| `param/simple/simple_character_db_cafe.bin` | value 0 = kind (not in kind order) | the base's row, appended (Classic; its two id-like values 2 / 3 are the base's) |
| `param/sound/audience_ouen_param.bin` | (kind, variant) | the base's rows, appended (cheer timing) |
| `param/ui/ui_character_db.bin` | **position** = character id (ids `<= 0xC7`) | the base's entry at position id (before the 200+ specials, which are searched for): id, kind (`+0x10`), shown (`+0x05`) = 1, fighter (`+0x0C`) = 1, Mii = 0, DLC = 0, sort keys = after every fighter (or the record's `ui.sort`), series / costumes from the record or the base |
| `param/ui/ui_layout_db.bin` | (id, variant), searched | the base's rows with the new id, after the last fighter row |
| `param/ui/ui_skill_db.bin` | position = id (0-58) | the base's row (custom moves) |
| `param/ui/ui_sound_call_voice_db.bin` | position = id - 1 (1-58) | the base's row: the announcer calls the base's name until a new narration id exists |
| `ui/message/melee.msbt` | label | `MmelCharaN/C/A/R_NN_<UiName>` for each label the base has (`ui.title`; C / R in capitals; A = the base's title) |
| `ui/replace[/append]/chr/<set>/<set>_<UiName>_NN.nut` | file name | the base's portraits (`chr_00/10/11/13/40/90`, `chrn_11/12/40/41`, `stock_90`, `chr_70` when present), each texture with a new GIDX id from `0x28010000 + 0x100 * (id - 59)` (the stage icons showed blank with duplicated ids) |

Left as they are, with the reason:
- `unlock/unlock_condition_of_fighters.bin`: a non-DLC id that isn't listed is unlocked (`0x030A0A3C`).
- `ui_character_mask.bin` / `show_character_mask.bin`: they list ids 0-51 only. The DLC ids 52-58 are
  missing and still show, so a missing id doesn't hide a fighter.
- `ui_sound_voice_chara_db.bin` (the Vault voice list), `ui_sound_voice_db_cafe.bin`, `ui_nfp_db.bin`
  (amiibo): optional.
- `fighter_param_etc / power_up / equipment_ability / common`: they have no per-kind rows.
- `record_vs_param(_cafe).bin` and the save data: not traced (open item below).
- `sound/config/*`: the copied banks keep the base's BINF ids, so they reuse the base's
  `soundlabeltable` rows.

**What a select-screen face shows** (the user: "some character portraits aren't visible (ex. Supamario, Wario)").
The screen goes to `chara.lm`'s `num_<count>` (`0x028BEE20`) and, for the NNth entry, `0x028BE920` builds
`chr_10_<UI name>_<costume 1's index>.nut` (`0x02917A84`; the index is the `ui_character_db` row's `+0x2C`, read by
position = id, `0x030A0C58`) and binds it to the texture `chara_face_rep_NN` (texlist.lst: atlas NN + 2) that face_NNN's
`face_rep` / `rep_lock_mc` frame `face_NNN` draws. In one select mode (the CSS scene's byte `+0x38D` 0: the two
constructors at `0x0204B114` / `0x020552B4` set it to 1) each face also goes to `face_rep`'s `lock` frame unless one of
the character's 10 records (`0x02A4CC54`: `(id * 10 + k) * 0x104`, word `+0x1C` & 0x80000) is set, or for the Mii tile a
Mii fighter exists. A face can lose its portrait to: a shared texture id (one of two icons blank, as on the stage
select), no placement / no `face_rep` / scale 0 / off screen in that keyframe, a `rep_lock_mc` frame showing another
image, a texlist without the name, or a missing chr_10 file. `port_check` U3 / U4 check all of these (the data on disk
of Dec 5 had none of them for Wario or Supamario); the `lock` mode is not checked (it needs the save).

**The panel portrait** (the big picture in a player's panel; the user: "The character portraits that are gone are
Yoshi, Wario, Zelda, Sheik, Toon Link, Samus, Zero Suit Samus, Wii Fit Trainer, Shulk, Sonic, Supamario, Sephiroth,
Steve and Squirtle"). Its set is chr_13: the scene constructor sets `[scene+0x338]` = 0xD (`0x0204D404` / `0x0204D414`).
The CSS does not load the files a panel needs: it preloads whole folders, chr_10 / chrn_11 / mark_30 / chr_00
(`0x0204D790`), then chr_13 (`0x0204E4E8` -> `0x0204E6A8`, the folder pair replace (root 0) / append (root 1) through
`0x2918974`, then `0x0204E6F0` -> `0x3096758`) and chr_12 (`0x0204E72C` / `0x0204E774`). The folder load
(`0x032DDB48`, 512 KB chunks) falls back to one child at a time when it fails, and a child that doesn't fit stays
unloaded with no error (the allocator `0x032D48C8` returns 0; the draw, `0x3096830`, skips a file that isn't loaded).
Every portrait added grows the preload: the user's chr_13 is 524 files / 123.6 MB against vanilla's 454 / 107.0, the
preload 237.2 MB against ~209. The blank ones are exactly those after Rosetta_08 (index 401) in folder order, the
files the load reached last (~155 MB into the preload).

**Not the heap's size** (css_portraits_fix_v1 said it was, and shipped the Extended Memory pack: wrong). The folder
load allocates from the node's heap (`0x032D48C8` -> `0x032D4008`; heap from `0x032D3FE8` / `0x032D3F9C`: the node's
byte `+0x13` when set, else the context's `+0x64`, the default resource heap). The CSS path (`0x30961F4`) passes a
heap only when `[0x102F9140]+0x9C` is set; that object's constructor (`0x309C5DC`) and reset zero it and no setter
was found, so the default resource heap is used. The user's own log (Dec 2026, friend kit 0204) has the pack on and
that heap at `0x2F000000` - `0x5B000000`, 704 MiB (the Extended Memory flag `0x04BAF078` set; the default heap
463.8 MiB, which only the pack gives). `tools/resource_heap_emu.py` runs the executable's own heap code (constructor
`0x032D2C0C`, init `0x032D2DAC`, alloc `0x032D2AC8`) in Unicorn: a 704 MiB heap takes 3000 blocks of the CSS's
512 KB-span size (680 MiB), so the 237 MB preload fits with room to spare (a 444 MiB heap fails at 443.6 MiB).
Also ruled out: the resource table's node count (Samus_01 is entry 88518 of 99712), the packed data (`rf_check
--packed`: 0 bad; zlib headers alike before and after the cut), the patchlist (lists `data/ui/replace/chr/chr_13/
packed`), and a 400-entry bound: no compare or count of 0x18F - 0x192 anywhere in the preload path (the CSS
`0x0204E4E8` - `0x0204E7B0`, `0x030961F4` - `0x030966FC`, the resource code `0x032C0000` - `0x03300000`). The
loader code is word for word the same in be400445 and 101a3866.

The user's answers (Dec 2026): "The DLC portraits showed fine"; a blank one "would appear after being selected,
leaving that screen and returning". What the numbers say: the folder load allocates one span of ~512 KB compressed
at a time (`0x032DCA88`; the block holds the span's files decompressed, each 0x80-aligned + 0x80), and when the
span's block fails, one file at a time (`0x032DDB48`). chr_13's span 58 is Rosetta_08 - Samus_07: Rosetta_08 shows,
Samus_01 on don't, which is that fallback (one 238 KB block given, the next refused). With the game's sizes the
user's six folders are 237.50 MB; what loads is 208.78 MB; vanilla's six are 209.41 MB and all load. So the loads
stop at about vanilla's whole preload, and the DLC ones (the append folders, requested after replace) still load.
The resource heap's free-list allocator (`0x032D2AC8`; +0xB4 its size, +0xB8 bytes in use, +0xA4 / +0xAC its top
and high-water mark, read in unicorn) refuses a big block in a fragmented heap while a small one fits, and on a
refusal it purges unused resources and retries (`0x032D4930` on), unless its throttle (+0x32 a refusal) is past
0x3C. Which of these stops the load is not proven: `tools/diag_resalloc_cave.py` (on the
chain's executable, cave `0x04C06000`; test `diag_resalloc_test.py`, the allocator run in unicorn) logs each refused
allocation (the bytes, the file's package offset / size, the heap's bytes in use / size, the throttle) and the order
the big folders load in. `port_check` U6 css-preload WARNs with the bytes a package adds to these folders.

A lever for a data-only fix if the probe shows the replace folder is the problem: the UI file paths come from
`0x029165D8` through three builders (`0x02916780`, `0x029169E8`, `0x02916B94`), which use the append root when
the character's `ui_character_db` row has +0x1D (DLC) or +0x1E set (`0x030A05D8` / `0x030A07E4`; +0x1E is read
nowhere else and is 0 for every vanilla row), and fall back to replace when the append file doesn't exist. So a
port's portraits can live in `ui/replace/append/chr/...` with its row's value [11] (+0x1E) = 1.

**The series symbol** (panel, pre-battle, results) comes from the `ui_character_db` row's `+0x08` (value [4]): an id
of the executable's id -> name table (`0x1033CEE0`, through the stub `0x0293DD44`). The name picks
`ui/replace[/append]/mark/mark_00 / 30 / 60/mark_NN_<name>.nut` (mark_00 128 and mark_30 256 px are BC4, a white
symbol on black; mark_60 256 px BC3, the symbol black in a ~5 px white outline on transparency; the grey and the
transparency are the layout's, the same for every series), the results 3D emblem `ui/result/mark/model/<name>/`
(the string at `0x100a3ae4`; whole-folder preloads at `0x02826E1C` / `0x028300DC`), `Mmen_MarkN_<name>` and the
`ui_mark_db` row. A new series needs an id in that table (`tools/series_cave.py --add`: a new executable) and its
files (`tools/add_series.py`: the `ui_mark_db` row, `Mmen_MarkN_<name>`, the marks, and with `--result-model` a
stand-in results emblem; from a logo, `tools/logo_to_mark.py`: the dark lettering kept, colour and glow effects
dropped, or with `--effect keep` kept as solid shapes in the symbol's one tone; fitted as the vanilla symbols are: centred, the long side 0.74 - 0.89 of the texture for a square
symbol and 0.95 - 0.99 for a wide one). `tools/series_ids.py` lists the table (`--rpx`) and resolves names.
`series_cave.py` also rebuilds on an executable that already has the cave (it reads the cave's table back, keeps
its names and appends; `series_test.py` checks every old id keeps its name and the new ones are added). The
executable the user runs is built by `tools/exe_chain.py`: a fixed base (`BASE_SHA1`, Incineroar v5's c5f30431)
then ordered steps (`series`: Minecraft 0x2A, Dragon Quest 0x2B, My Hero Academia 0x2C -> 101a3866; ...; after
`yuya` (39fa2062), `jojo_series`: JoJo 0x2D -> 022a1191, the same cave rebuilt, the stub's count 0xCF -> 0xD0 the one
original word changed; then `yuya_motions` (`tools/yuya_motion_cave.py`, Yuya's hitboxes phase): kind 0x4A's motion
table 0x253 -> 0x265 and Highway Star's (tico 0x1AB) 121 -> 148 from extra_kinds.json "motions_new" /
"weapon_motions_new" -> 3b7c9f9c (Cemu RPXHash e94203ce), five words in kind_expand's / weapon_expand_append's own
copies (0x04BAC3A8 / AC / B0, 0x04C2C008 / 0C), the tables in region `yuya_motions` 0x04C2E000 - 0x04C34000; then
`world_stop` (`tools/world_stop_cave.py`, Yuya's Stand-on specials: the ACMD command World_Stop, docs/stand-rush-pause.md)
-> d88cfdda, region 0x04C2D000 - 0x04C2E000, trampolines 0x037EE4E0 - 0x037EE4F4, chained in front of Supamario's
ws_* hooks; then `yuya_stats` (`tools/yuya_stats_cave.py`: Yuya's Stand-on movement stats from his vl file's special_n
while his Stand is on, the fighters' get_float head 0x02F1DBE4 -> `b 0x04C34004`) -> d376fd4c, region `yuya_stats`
0x04C34000 - 0x04C35000, the text section grown to it (rpx header words at 0x10470D00); then `team_vars`
(`tools/team_vars_cave.py`: the read-only team variables TEAM_OF 0x0F000510 + target, docs/position-variables.md
"Team variables"; position_vars' get / set exits for IDs of 0x400 and more, 0x037EDC94 -> `b 0x04C35004` and
0x037EDCB4 -> `b 0x04C350C8`) -> e3b19926 (Cemu RPXHash 77f7d3b2), region `team_vars` 0x04C35000 - 0x04C36000, the
text grown to it; then `yuya_drain_hud` (`tools/yuya_drain_hud_cave.py`: Yuya's drain on the damage panels, ASBR's
absorb effect as one ribbon from the victim's percent to his and the "+0.8%" / gray "-X.X%" numbers from his VAR_16 -
VAR_19, fighters/yuya/README.md "Drain HUD and gray health"; the panel update chain under Mewtwo's hook, mewtwo ->
yuya_drain_hud -> lucario -> ..., Mewtwo's header word 0x04C10008 the only word outside the region; version 3 takes the
layout the game shows, the panel's +0xA0 count and each slot's ordinal among the live slots, no ribbon in the special
layouts: only the region's words changed) -> 43597cd2 (Cemu RPXHash cd9931eb; version 2 was 86e4a2a9, 0fb34c25), region
`yuya_drain_hud`
0x04C36000 - 0x04C37000, the text grown to it; then `yuya_motions2` (`tools/yuya_motion_cave.py --stage 2`, bug 1216 G1 /
G7: Yuya's two follow-up motions, StandOnSpecialNHit 0x265 (the command grab's throw, ASBR spa_08_hit) and
StandOnAttackDashHit 0x266 (the dash attack's follow-up, spa_09_hit), and Highway Star's HsSpecialNHit 148 /
HsAttackDashHit 149, from extra_kinds.json "motions_new2" / "weapon_motions_new2": stage 1's tables copied and grown,
kind 0x4A 0x265 -> 0x267 and tico 148 -> 150, the same five words in kind_expand's / weapon_expand_append's copies
(0x04BAC3A8 / AC / B0, 0x04C2C008 / 0C) pointed at the new tables; no relocation at any of them, its test
`yuya_motion_test.py --stage 2`) -> d0e095e6 (Cemu RPXHash 35aea223), region `yuya_motions2` 0x04C37000 - 0x04C3D000, the
text grown to it (the game builds the main table from vl group 1 at run time, which the package grows to 0x267); then
`yuya_motions3` (`--stage 3`, fighters/yuya/README.md "Borrowed moves": StandOnAttackHi3 / StandOnAttackHi4 /
StandOnAttackAirB 0x267 - 0x269, extra_kinds.json "motions_new3", and the move flag 0x4 ORed into the copies of AttackS3
0x58 / AttackHi3 0x5C; tico's 150 entries copied, none new, so his count word stays; the same five words) -> a9ff5d8f
(Cemu RPXHash 3aac1749), region `yuya_motions3` 0x04C3D000 - 0x04C43000, vl group 1 grown to 0x26A; the step list is
exe_chain.py's docstring), each
in its own `tools/exe_layout.py` region (the series steps in the series cave 0x04B8B000 - 0x04B8C000), each run through `rpx_patch.py` and its test, so a later step (another
fix) is stacked on the same base and the final executable rebuilt byte for byte.

**The fighter folder** (`--folder BASE_DIR OUT_DIR` → `OUT_DIR/fighter/<name>/`). Paths the executable
builds with the names get the new name (`%L` = lowercase, `%C` = Capitalised):
- `script/msc/%L.mscsb`
- `effect/%L/%L.010d0000.efc` / `.ptcl`
- `effect/Fin%C/Fin%C.010d0000.*`
- `sound/snd_se_%C`, `snd_vc_%C`, `snd_vc_%C_ouen`, `soundseq_%C.sqb`, `voiceanim_%C.vat`
- `snd_se_vc_Kirby_copy_%C`

**Low models:** `model/body/l00`-`l07` (the base's low-poly models, `fighter/%s/model/body/l%02d/`,
loaded in most battle modes, `0x030BB540`) must come along with `c00`-`c07`. Supamario v5 had only
the `c` folders and showed nothing in the off-screen magnifying glass (most likely the low model
is what the magnifier draws; not confirmed in game yet).

Names that are found by listing, by hash or from inside another file are kept: `motion/*/<base>pt1.pac`
(no `pt1` string in the executable), the `.omo` names inside the packs (the descriptor copy keeps the
base's animation hashes), and the effect model folders `Eff<Base>*` (named in the `.efc`).

ACMD effect IDs carry the kind (`0x3KK....` own effects, `0x4KK....` Final Smash). Vanilla clones use
their own kind: Dr. Mario `0x324`, Lucina `0x325`, Dark Pit `0x326`. So `body/effect.bin` gets
`0x3BB` / `0x4BB` → `0x3KK` / `0x4KK`, in effect commands only (`--keep-effect-ids` turns this off).
Mario's MSC has no such constants.

Article folders are not copied (`--articles` copies them): weapons load
`fighter/<owner>/model|motion/<article>/`, `script/animcmd/weapon/<article>/` and
`script/msc/<article>/` by the owner name in the weapon table (`0x10418FF0`, `mario`). So the clone's
Fireball, F.L.U.D.D. and cape use Mario's files from `fighter/mario/`.

The Kirby-copy bank is renamed but not loaded: the loader takes it only for kinds up to `0x39`, and
`copy_grant` refuses kinds `>= 0x3A`.

**Sound caveat:** a renamed bank keeps the base's BINF id, so the clone's sounds are the base's
`soundlabeltable` rows and its ACMD sound IDs stay valid. For Mario these are se 2004, vc 6001,
ouen 6086 and Kirby-copy 2077. Two banks with the same id loaded in one match (Mario and Supamario
together) are **untested**. Separate sounds need new ids, new `soundlabeltable` rows and ACMD that
uses the new ids.

First kind: **`supamario` / `Supamario`, kind `0x41`, character id 59, base Mario** (built from the
vanilla dump; `fighter/supamario/` is 213 files, and 212 of them are byte-identical to Mario's;
`effect.bin` differs in 66 effect-ID words).

Second kind: **`edge` / `Edge` (UI name `Sephiroth`, subtitle "One-Winged Angel"), kind `0x42`,
character id 60, base Zelda** (Sephiroth, a port from Ultimate; trait Technical). See
[Adding a fighter to a pack that already has one](#adding-a-fighter-to-a-pack-that-already-has-one).

## Implementation: the executable side

`tools/kind_expand.py` reads `tools/extra_kinds.json` (the records `add_fighter.py` also reads) and
prints one `rpx_patch.py` argument list for every new kind. **Unicorn-tested, not yet run in game.**

```
python3 tools/rpx_patch.py build/cross_f.rpx OUT.rpx $(python3 tools/biome_select_cave.py) \
    $(python3 tools/monster_roll_cave.py) $(python3 tools/trait_badge_cave.py) $(python3 tools/kind_expand.py)
python3 tools/kind_expand_test.py OUT.rpx build/cross_f.rpx \
    --others <(python3 tools/biome_select_cave.py) --others <(python3 tools/monster_roll_cave.py) \
    --others <(python3 tools/trait_badge_cave.py)
```

`--info` prints the cave layout; `--rescan-ram` refreshes `tools/kind_expand_ram.json` (below).

### The JSON

```json
{"capacity": "0x60",
 "kinds": [{"kind": "0x41", "name": "supamario", "cap": "Supamario", "base": "mario",
            "ai": "base", "ui": {"id": 59, "name": "Supamario"}}]}
```

| key | meaning |
|---|---|
| `capacity` | how many kinds the per-kind arrays, tables and switches hold (default `0x60`, at most `0x13F`). Adding a fighter below it changes no RAM layout |
| `kind` | consecutive from `0x41` |
| `name` / `cap` | lowercase (folder, files) and Capitalised (sound banks, effects) names |
| `base` | a game kind (name or number): its specializer, vl parser, size tables, sound class and AI |
| `ai` | `base` (the base's cases in both AI switches, default) or `generic` (the switches' default) |
| `ui.id` / `ui.name` | character id (59-199) and UI name (portraits, `MmelChara` labels); no `ui`: no character select entry |
| `vl` | vl file name (default `fighter_param_vl_<name>`) |
| `descriptor.from` | whose descriptor and motion table to copy (default the base) |
| `motions` | motion table entries changed from the base's: `{"0x51": {"anim": "FitZeldaBodyMainC00Attack12", "flags": "0x0"}}` (anim: the main.pac name it plays, hashed `zlib.crc32(name, 0xFFFFFFFF)`; flags: the entry's word, low byte 0x4 = the root moves the fighter, 0x1 = turn; byte +4 and bit 0x80 are set at run time from vl group 1). For a motion slot the base leaves empty (a 3-hit jab on a one-jab base) or a move flag that differs; other keys are comments |

`add_fighter.py`'s `n` key is ignored here; `ui.title`, `series`, `costumes`, `sort` are its own.

### What each part does

| part | sites | how |
|---|---|---|
| FighterParamManager | 2 sizes, 3 loop counts, 164 immediates, 2 hooks | strategy (d) of kind-expansion-ram.md: allocation `0x25B0` → `0x25B0 + capacity * 0x48` (`0x40B0`); the 9 per-kind arrays get a copy at `+0x25B0` (vl `0x25B0`, refcnt `0x2730`, x1324 `0x28B0`, x1428 `0x2A30`, x152C `0x2BB0`, fpidx `0x2D30`, vl50 `0x2EB0`, att `0x3030`, attp `0x3DB0` for `0x60`); every variable-kind access moves its immediate by its array's offset. The list comes from `kind_ram_scan.py plan_sites()`, cached with each site's original word in `tools/kind_expand_ram.json` (checked against the RPX at every run, so a changed base fails loudly). **Hook A** (vl load's common tail `0x02EA8D50`) copies old vl[k] → new vl[k] for k < 0x41; **hook B** (unload store `0x02EA6AF8`) clears both. The 928 kind-built-in reads of the old vl array keep working for vanilla kinds |
| equipment-ability object | 2 | `0x424` → `0x320 + 4 * capacity` (`0x02EA5964`, `0x02EA5978`) |
| AI amiibo learning | 15 words in place | the two increments (`0x02751B04` / `0x02751B28`) are rewritten in place with a `kind < 0x41` guard (the code is out of a branch's reach from the cave; the two blocks share one increment and the common continuation `0x02751B3C`) |
| 6 kind switches | 3-4 words each | the `b` jump table becomes a table of **addresses** in the cave (`add r0, rK, r0` → `lwzx r0, rK, r0`, table address and bound changed; AI `0x02E02458`: `addis` / `addi` → `addis` / `lwz`), so a case can be anywhere. Entries 0x00-0x40 are the game's targets; a new kind: specializer = the base's case, descriptor / vl load / vl unload = its own cases, AI = the base's or the default. Unused kinds up to the capacity → the default. The dispatch now leaves the target in r0 (r12) instead of the table entry: no case reads it before writing it (tested) |
| name tables, size tables, sound class | 18 reader words, 5 bounds | cave copies of `capacity` rows (new kind = the base's values; unused = `""` / 0), readers repointed |
| character id → UI name | 3 | `0x1033BE68` copied with `{ui id, ui name}` added, count `0x53` → `0x54`; the first row's name, filled at run time in the old table only, is `""` in the copy |
| immediates | 12 | random picks `0x021ED1A0` / `B0` / `E0`, `0x021E6E30`: the count (highest kind + 1); kind → character id `0x0309FE68`: capacity - 1; sound banks, AI motion count, AI files, resource holders: the capacity; random-select entries `0x02FFB644`: `0x51` + 1 a UI entry (≤ 96) |
| relocations | 32 moved | every patched in-place word that carried a relocation (switch dispatch, table readers) has it moved to the dead word `0x037EE73C`, else the loader would put the old addresses back |
| per new kind (cave) | | descriptor (`0x38` bytes: the base's, `+0` = kind, `+4` = its own motion info, `+0x1C` = 0) + motion info (`0x18`, its main table pointer) + main motion table (the base's `count * 8` bytes, written at run time by `0x02EA9008`); the descriptor case; the **vl load case** = the base's case copied (31 words; its `bl`s re-aimed), prefixed with `vl_load(mgr, base)` (the base's params, which the base's native code reads at fixed offsets), storing into the equipment object's `+0x320 + 4 * kind`, the new vl / vl50 arrays; the **vl unload case** = the base's (its kind's field), then `vl_unload(mgr, base)` |

Space: `0x04BA0000` up (after smash_button_cave's `0x04B9B000`); ~5.5 KB of tables shared by all
kinds, ~5 KB a kind (Mario base ~5 KB, Zelda ~5.3 KB: two kinds use `0x04BA0000-0x04BA3C00`; five
`0x04BA0000-0x04BA7EAC`). It ends at `0x04BB0000` (weapon_expand.py's cave follows, to `0x04BB8000`;
the text region ends at `0x04BB8670`): about 10 more kinds. It started at `0x04B85000` (one kind,
`0x04B85000-0x04B877C4`), but the second kind ran into base_effects_cave's `0x04B88000`; that space
is unused now (stale words, nothing points there). 247 words change in place; nothing overlaps the
other caves (checked by the test with `--others`).

**Bases to avoid for now:** kinds 5, 6, 8, 0x17, 0x18, 0x19, 0x1C, 0x20, 0x21, 0x23, 0x26, 0x35. The vl
tail stores an extra vector (x1324 / x152C) for those kinds only, keyed by the kind itself, so a new
kind on such a base gets 0 there (the generator warns). Mario has none.

### Adding the next fighter

1. Append a record to `tools/extra_kinds.json` (next kind, next ui id).
2. `add_fighter.py --kinds tools/extra_kinds.json ...` for the data files and the folder (all records
   in one call on the vanilla files).
3. Rebuild the RPX with the command above and run the test. No RAM change below the capacity.

### Adding a fighter to an executable that grew past the caves (exe_v44 on)

kind_expand.py / base_effects_cave.py / base_customs_cave.py need an un-grown base RPX, which the user's executable
stopped being at exe_v44 (and no un-grown base of it is kept). `tools/kind_expand_incremental.py build` runs them on
the current executable as on a virtual base (each hooked word read as the original the generator states): with the
spec the executable was built with they must reproduce it (all but the words other caves re-hooked), and the words
the new spec changes are the patch; then `kirby_copy_pool_cave.py` again on the result (its hooks sit on the moved
load / unload cases). `test` runs the cave tests the same way. First used for Byleth (exe_v46n -> exe_v46o,
fighters/master/README.md).

**Kind 0x48 (Cementoss, exe_v46z_gkb21 -> gkb21_cem2, fighters/cementoss/README.md):** adding a kind re-lays all of
kind_expand's cave (strings first, then the tables, switches and cases), so every table moves. Other caves that wrote
*into* that region must be redone at the new place: kirby_copy_pool_cave.py (run again on the result) and Greninja's
descriptor case (`gekkouga_clone_cave.py` `DESC_TABLE` + 4 x 0x30: the descriptor switch table moved 0x04BAA208 ->
0x04BAB614; its entry 0x30 set to his case 0x04BF49E0 again). The incremental build's "N differ from the executable" list
names these words. sound_alias_cave.py's cave (0x04BAE000) doesn't move; a new kind's alias row is three words in it.

**Kind 0x49 (Giga Mac, gkb23_cem18 + status trail -> GigaMac v3, fighters/gigamac/README.md):** the same again, on
Little Mac's base, by one script (`tools/gigamac_exe_build.py BASE WORKDIR`, every step's arguments kept): the
incremental build with nine kinds (the cave 0x04BA0000 - 0x04BAD6FC, below costume_group_cave's 0x04BAD800; the new
id 67 gets its name "Gigamac", its save record and the random scan natively), then the three moved words (Greninja's
descriptor case: the switch table 0x04BAB614 -> 0x04BACC88, entry 0x30 at 0x04BACD48; kirby_copy_pool_cave.py's two
hooks on Sephiroth's moved vl load / unload cases, written as the same `bl` / `b` to its stubs: the tool itself no
longer runs on this chain, the reserved weapon kinds 0x1A1 - 0x1A4 break its owner scan), the 0x49 row of
sound_alias_cave.py's table, then `gigamac_copy_cave.py` and `kirby_cem_copy_cave.py`.

**Kind 0x4A (Yuya, line_guard e809477c -> 39fa2062, fighters/yuya/README.md): the cave spills.** Ten kinds no longer
fit below 0x04BAD800 (costume_group 0x04BAD800, sound_alias 0x04BAE000 - 0x04BAE400, other caves' data to 0x04BAF808,
kirby_copy_pool 0x04BAFA00 all sit right after it). `kind_expand.SPILL = (BOUNDARY, LO, HI)` (opt-in, None by
default; `kind_expand_incremental.py --spill B:LO:HI` for build and test) moves every allocation that would cross
BOUNDARY to [LO, HI): with `0x04BAD800:0x04C2A000:0x04C2C000` (exe_layout region `kind_spill`) the tail cases, the
descriptor switch table (0x04BACC88 -> 0x04C2A8F0, Greninja's entry 0x30 at 0x04C2A9B0) and the sound-name tables move
there; strings, descriptor copies and the earlier tables stay below BOUNDARY. Without SPILL (or with nine kinds) the
lay-out is the old one, word for word. `kind_expand_test.py` checks nothing lands between BOUNDARY and the spill
region. Past the text end (the region grows the text) the incremental build's reader returns 0. One step of
`tools/exe_chain.py` (`yuya`, `tools/yuya_cave.py`) does it all: the incremental build (`--list` read from the
executable's descriptor copies), the three moved words, the 0x4A alias row, then the weapon kinds
(`weapon_expand_append.py`, region `yuya_weapons`). An earlier chain step that builds from extra_kinds.json must ignore
the kinds added after it (`gaogaen_rope_cave.py` `as_of_rope`: kind_expand lays the descriptors by the kinds it is
given).

### Adding a fighter to a pack that already has one

How Sephiroth v1 (`build/sephiroth_v1_test.zip`) was built on top of Supamario (v5 data, test 18
executable), without the vanilla-files-in-one-call rule (the positional files only need the new
row to be next, which it is when the earlier fighters' rows are already there):

1. Executable: the current pack's `cross_f.rpx` (the user's `controls_smash_button` build, which
   test 18 extends with weapon_expand) + `kind_expand.py` (all records: its in-place words are
   rewritten, its cave moves as a whole) + `base_effects_cave.py` + `base_customs_cave.py` +
   `weapon_expand.py`. Checked: against test 18's executable only the words of those three
   generators differ; `kind_expand_test.py` (with `--others` for every other cave),
   `weapon_expand_test.py`, `base_effects_test.py`, `base_customs_test.py`: 0 failed.
2. Data: `add_fighter.py --kinds tools/extra_kinds.json --only edge --param V5/param --param
   USER_PARAM --param VANILLA_PARAM --ui USER_UI --msbt V5/ui/message/melee.msbt` (the edited
   files come from the newest pack first, so Supamario's rows stay; each is re-read and checked);
   `add_fighter.py --only edge --folder ZELDA OUT` with Zelda's universal-mechanics `game.bin` /
   `zelda.mscsb` (`build/universal_mechanics_all.zip`) in place of the vanilla ones;
   `add_fighter_customs.py --only edge --menu V5/ui/message/menu.msbt ...`;
   `chara_layout.py USER_chara.lm OUT/ui/lumen/chara/chara.lm --last 59` (frames past `--last`
   are deltas on the rewritten ones: only their keyframes, which the game jumps to, are held
   unchanged).

### Test results (`kind_expand_test.py`, unicorn)

All 84 checks pass on base + biome + monster + trait + kind_expand (supamario), and 143 with a
3-kind file (Mario, Fox with generic AI, kind 0x40 with no UI entry: the fall-through last case):
- every generated word is in the RPX; the 247 in-place words decode (capstone) to the intended
  instruction or the moved immediate; their originals were checked when generating; the copied
  case words differ from the base's only in the planned fields; no relocation is left on a patched
  word; no overlap with the other three caves;
- the six switches: kinds 0x00-0x40 reach the same targets as unpatched; 0x41 reaches the planned
  case; unused kinds and past the capacity reach the default;
- specializer, descriptor (copy: `+0` 0x41, `+0x1C` 0, rest = Mario's; own main table = Mario's
  bytes), names, size getters, sound class, character id → name (59 → "Supamario"), kind →
  character id (fake database) for all game kinds = unpatched;
- param manager with stubbed allocator / file binders and fake vl structs: constructor sizes
  (`0x40B0`, equipment `0x4A0`); loader clears the new arrays for 0x00-0x5F and maps kinds to
  fighter_param entries as unpatched (0x41 too); vl load / load / unload / unload of **every game
  kind** gives the same calls, file names and per-kind values as unpatched, with the old vl array
  mirroring the new one; kind 0x41 loads Mario's params then `param/fighter/fighter_param_vl_supamario.bin`
  with Mario's parser, fills its own fields only (nothing written at the old `0x111C + 4 * 0x41`, which
  is the old refcnt[0]), refcounts, frees with Mario's functions, releases Mario (not freed while a
  Mario player holds it); unload-all reaches it;
- `0x02EA9064(mgr, 0x41)` builds the motion table into supamario's copy (Mario's untouched);
- AI guard: kinds 0x00-0x40 write exactly as unpatched, 0x41 / 0x5F write nothing (unpatched 0x41
  wrote into the next record).

### Not tested (in game only)

- Everything at run time: the character select entry, loading a match, Supamario next to Mario.
- The writable descriptor / motion table in the grown code space (fine on Cemu; maybe not on a console).
- The game's real parsers and file loading (stubbed in the test), the fighter set-up path
  (`0x02E11C60`, module set-up `0x02E3F32C`) with kind 0x41, and the 62 partial switches / predicates
  that send new kinds to their defaults.
- Resource-id collisions (`kind * 9 + n`, `kind * 0x11 + n`), the effect-id decoder, save data by id,
  two banks with the same BINF id, the unverified `0x02FCD770` / `0x02748648` compares.
- The 164 RAM immediates come from a static scan: a site it missed still works for vanilla kinds
  (mirror), but would read stale or wrong values for kind 0x41.

## A new fighter's own sound-effect bank (and new sounds)

`tools/fighter_own_bank.py FIGHTER_DIR SOUNDLABELTABLE OUT --name <Name> [--bank-id N] [--row N]
[--sound LABEL=FILE[@VOLUME_DB] ...]` gives a new fighter's renamed copy of its base's
`snd_se_<Name>.nus3bank` its own bank id and soundlabeltable row, appends sounds from audio files, and
moves the fighter's scripts' sound ids to the new row.

How the game binds sounds (cross_f.rpx):
- A fighter's banks are loaded by file name (`fighter/%s/sound/snd_se_%s.nus3bank`, builder
  `0x030BB464`); no table of bank ids by fighter kind. The bank id is BINF's.
- A sound id is `(row << 16) | label`. `soundlabeltable.bin` (`STB\0`, rows of
  `{bank id, labels, offset, 0}`, then the label lists: tone indices, -1 = none): `0x0311EC30(stb, row)`
  -> the row (bounded by the row count), `0x0311EC80` -> its bank id, `0x0311EDC4` / `0x0311EEC4` ->
  the label's tone index. The bank id is then matched against the banks the player has loaded by
  their BINF id (`0x033EC060` a bank handle's id; e.g. a stage's `0x03125C78` tries its own handles,
  then the global ones). No array is indexed by bank id or row.
- So a renamed copy keeping the base's BINF id plays from the base's row, and with the base in the same
  match two loaded banks share the id (which answers is unknown). With its own id and row it is
  independent.

Supamario: `snd_se_Supamario` BINF `snd_se_Supamario` id **2144** (the fighter se ids run 2000-2143),
soundlabeltable row **3249** (an empty row, bank id -1: the row count stays 3252) = Mario's row 2's 139
labels + 3:

| sound | tone | label | sound id | length | volume |
|---|---|---|---|---|---|
| kame_charge (the charge) | 86 | 139 | `0x0CB1008B` | 6.20 s | 0 dB |
| kame_fire (the beam firing) | 87 | 140 | `0x0CB1008C` | 5.70 s | +1 dB |
| kame_beamhead (the beam head) | 88 | 141 | `0x0CB1008D` | 3.23 s | -2 dB |

Test 25 (the user's Xenoverse 2 clips; rebuilt from vanilla `snd_se_Mario` with row 3249 emptied in the
current table, `--bank-id 2144 --row 3249`): 139 `kame_charge` = burst_kamehameha_basatame (1.21 s),
140 `kame_fire` = _fire_1 (1.95 s), 141 `kame_burst` = _fire_2 (2.69 s, the finish), 142 `kame_syubi` =
_syubi (0.91 s, `0x0CB1008E`, SpecialN / SpecialAirN frame 0); all 0 dB.

Encoded as Mario's se one-shots: Namco IDSP (DSP-ADPCM, 48000 Hz mono; header loop points 0, DSP loop
flag 0; nibble count / loop end as the game's), each clip normalised to a -0.5 dBFS peak (Mario's
special tones peak at ~0 dBFS; their RMS + TONE volume is -12 to -16 dB; these come to -15 / -12 /
-10.6 dB), the TONE entry a copy of `snd_se_Mario_Special_L01`'s (its group / flags), data 0x20-aligned
at the end of PACK. PROP / GRP / DTON untouched (the stage bank's 100 added tones play with GRP as
it was).

Scripts moved from row 2 to row 3249 (same labels): `script/animcmd/body/sound.bin` 190 ids,
`weapon/fireball/sound.bin` 8, `weapon/pumpwater/sound.bin` 4 (every int param of sound.bin commands,
the unnamed ones included; other ACMD files hold none), and the fireball's MSC `sys_1E(0x2710,
0x20037)` (pushInt at 0xE50). MSC pushInts are moved only as a SoundModule call's sound id (after a
`0x27xx` selector, up to `sys 0x1E`): Supamario's main script's `sys_18(0x2713, ..., 0x20001, ...)`
attack flags look like row-2 ids and are left alone. Checks: the scripts' bytes differ only in those
id words (ACMD round trip byte-exact), every moved id maps to the same tone, Mario's row and every other
row unchanged, the new tones decode at 43-49 dB SNR against the clips.

Left on Mario's ids: the voice banks (`snd_vc_Supamario` 6001 row 94, `_ouen` 6086, the Kirby-copy bank
2077) and the soundseq file (voice rows only).

Native code playing Mario's se ids: an immediate scan (`lis rN, 2` + `addi`) finds one, the fireball's
native code at `0x031B1D40` (vtable `+0x54` play, `0x20037` = `snd_se_Mario_Special_N02`, the bounce /
landing). Supamario's fireball (weapon kind 0x185) runs that code, so without Mario in the match that
one sound finds no bank 2004 and is silent; ids built at run time from tables weren't searched. Fixes if
it matters: load the base's se bank for the clone too (as `base_effects_cave.py` does effect banks), or
a weapon_expand hook rewriting the id for the copied kind.

**Later finding (Hero, docs/ultimate-fighter-port.md "Sounds, voice and expressions"):** a sound id's bank
is matched against the banks of the fighter playing it (each fighter's 7 bank slots, `0x03120978`), not
the match's; Hero's banks keep Robin's ids and grow her rows. **Corrected (new kinds' sound fix v1,
docs/native-notes.md "Fighter sound banks: one bank an id"):** nus3 loads only one bank an id, so with the
base (or another port on its ids) in the match the later player's banks are refused and he is silent; costume
every bank of a new kind gets an id of its own while its rows keep the base's ids, aliased by the executable
(`tools/sound_bank_ids.py` + `tools/sound_alias_cave.py` v2, ported sound ids v1).

Only the game can confirm: the bank with id 2144 loading and playing (Supamario's moves' sounds), the
three new sounds from ACMD (`Sound_Effect` 0x0CB1008B...), the fireball bounce, Mario and Supamario
together (now separate banks).

## v1 in game (user) and v2

v1 (Supamario, a copy of Mario): on the character select, loads, plays, stable; effects shown. Then:
- **Mario-only effects missing** (Fireball, F.L.U.D.D. water): an ACMD effect id `0xTKKnnnn` is
  bank `0x300 + kind` (`0x400 +` the Final Smash's). The copy's body ACMD uses `0x341` (loaded), but
  the articles load from `fighter/mario/` by the owner name and their ACMD uses Mario's `0x303`
  (fireball, pump, pumpwater) / `0x403` (hugeflame), only loaded with a Mario in the match.
  `tools/base_effects_cave.py` (cave `0x04B88000`): 13 call sites (effect folder add / remove, bank
  register / release, the Final Smash folder and bank) re-aimed at wrappers that repeat the call
  for the kind's base (`"effects_base": false` in a record turns it off); refcounted like two
  players of one fighter. `base_effects_test.py` (50 checks, the game's own holder / slot code).
  Limit: the bank slot table has 8 slots; a clone without its base uses two.
- **Character select distorted**: it shows frame `num_<count>` of `ui/lumen/chara/chara.lm`
  (`0x028BEE20`) and binds `face_001...` in list order. The user's (4XM honeycomb) file is clean
  up to `num_057` only (their count); `tools/chara_layout.py` rewrites `num_058...num_096` in their
  style. The "big portrait": the grid icon is `chr_10` (`0x028BE920` -> `0x02917A84`, set 0xA); v1
  copied the unmodified (rectangular) art, so `add_fighter.py --ui` must be the UI the game shows
  (the user's); `chr_12` added to `PORTRAIT_SETS`.
- **Customs: no custom moves**: the owned-move save bits are keyed by character id, room for 51
  ids (`0x02A51368`: `0x02A4D40C(id) * 12 + slot * 3 + variant - 1`, -1 past `0x264`; the prize
  code's `0x02946468` the same). `tools/base_customs_cave.py` (cave `0x04B8A000`) rewrites both
  entries to map a new id to its base's (59 -> 4): Supamario owns what Mario owns.
  `tools/add_fighter_customs.py` adds the `MmenSpN__ / MmenSpI__<Name>_*` labels (menu.msbt) and
  `spi_10_<Name>_*` icons. The "amiibo" look and the test-play softlock weren't explained (no id
  or kind range checks found in the Customize set-up, `0x029BA004` / `0x029BA0C4` / `0x0301491C`).
- v1's melee.msbt was built on the unmodified text; v2 on the user's (with the stage names).

v2 in game (user): crashed on the character select. Found: `chara_layout.py` read the last frame's
children up to the sprite's end, so it also rewrote the sprite's keyframes (tag `0xF105`, after the
last frame: each frame's full state, what a goto shows; in the user's file every keyframe equals
its frame's simulated state). All 84 got `num_096`'s scaled placements, and the file grew 130 KB
(58-96 rewritten). v3: frames read by their tag counts, a rewritten frame's keyframe updated too
(checked: keyframes = frames, every other frame and keyframe unchanged), `--last 58` (+1.8 KB).
The customs cave's two functions were checked (callers keep nothing in the registers it uses).
Not confirmed as the crash: v3 ships a split test (no chara.lm / no chr_12 / an RPX without the
v2 code).

**The crash, found** (the user's Cemu log, resource file and `chr_10/packed`): `ResourceSystem:Reading`
died reading `data/ui/replace/chr/chr_10/packed` with a size of `0xFFE7B682`. The build's resource
table (`tools/rf_check.py`) had `chr_10_Supamario_01.nut` at offset 0 with flags `0xC05` (`0x400`: a
package of its own), a loose file inside the `chr_10` package, which the package file doesn't hold.
Sm4shExplorer gives a file the game doesn't have offset 0, and offset 0 on a file reads as "a package
of its own", so a new file in a packaged folder is built loose unless the folder is set to **Pack this
folder** (the user's other portrait folders were: their Supamario files are in their packages). Not
our files or code: Sm4shExplorer v5 (`tools/sm4shexplorer/`) puts such files in their package; with
an older one, set each packaged folder holding a new character's files to "Pack this folder".

Build (v2): `rpx_patch.py build/cross_f.rpx OUT.rpx` with `biome_select_cave`, `monster_roll_cave`,
`trait_badge_cave`, `kind_expand`, `base_effects_cave`, `base_customs_cave`; data
`add_fighter.py --param USER_PARAM --param VANILLA_PARAM --ui USER_UI --msbt USER_melee.msbt`, then
`add_fighter_customs.py --ui USER_UI --menu USER_menu.msbt --used-ui OUT/ui --used-ui USER_UI`,
then `chara_layout.py USER_chara.lm OUT/ui/lumen/chara/chara.lm`.

## Open items

- Save data keyed by character id (records, Classic clears): not traced. `record_vs_param.bin` (79
  rows) and `record_vs_param_cafe.bin` (75 rows) got no row.
- Effect IDs `0x341....` for the new kind: the copy's `effect.bin` uses them (as vanilla clones use
  their own kind), but the decoder wasn't found. If the effects are missing in game, rebuild with
  `--keep-effect-ids`.
- Resource ids `kind*9+n` / `kind*0x11+n` for kinds ≥ 0x41: collisions not checked (they're map keys,
  not indices).
- The `0x3KK…` effect-id decoder wasn't found (the field is 8 bits: room to 0xFF).
- 4 code sites to verify (kind-expansion-code.md); an array only cleared by a memset and indexed
  without a bound would slip past the RAM searches.
- A writable descriptor on a real console (the grown code space is writable on Cemu).

## Next

The first milestone (kind `0x41` = Supamario, a copy of Mario) is built on both sides: data
(`add_fighter.py`) and executable (`kind_expand.py`), unicorn-tested. Next: run it in Cemu (select
Supamario, a match against Mario, CPU Supamario), then swap in the new model, motions, ACMD, MSC and
params.
