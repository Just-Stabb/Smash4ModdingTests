# Sm4shCloneTool: internals

The tool for other creators (`tools/sm4shclonetool/`, user guide in its `README.md`): clones fighters and stages into
new slots on a **vanilla** game, BrawlEx-Clone-Engine style, and (2.0) imports animations, effects, sounds and articles
into any fighter (article cloning included: "2.0" near the end; FBX / COLLADA animations: "2.1" near the end; the Aroma plugin fixed for Aroma's loader: "2.1.1" at the end). It is built on the research generators in `tools/`
(kind expansion, weapon kinds, effect banks, custom moves, stage slots) but carries none of this repository's own
executable patches or fighters: it starts from the creator's own cross_f.rpx and data.

## Layout

```
tools/sm4shclonetool/
  cli.py, gui.py                 command line, Tkinter window (PNG -> tk.PhotoImage: no ImageTk needed)
  sm4shclonetool/
    _paths.py                    imports from ../vendor (in the repository too)
    rpx.py                       an RPX in memory: words by address, resize .text, relocations, save (rpx_patch / rpx_compact)
    exe.py                       detection, the marker, the vanilla view, running the generators, the patch
    roster.py                    fighters / stages from the databases, the CSS order, the project file
    fighter.py                   a fighter clone's data (add_fighter.py's functions), customs, sound config
    stage.py                     a stage clone's data (add_stage.py's helpers)
    textures.py                  .nut decode (nut.py), PNG -> portrait in a set's format, new NTWU icons
    preview.py                   CSS (chara.lm via chara_layout.py, or a grid) and SSS previews
    clone_extras.py              (1.3) the executable's sound aliases, results announcer call, Kirby copy hooks
    narration.py, music.py       (1.3) the clone's own announcer call / victory fanfare (data side)
    voices.py, audio.py          (1.3) every voice line by category, WAV replace; nus3bank tones, IDSP, WAV, preview
    plates.py, languages.py      (1.3) name plates in the game's style (fonts/), names in every region's melee.msbt
    kirby_copy.py                (1.4) Kirby's own copy scripts for a clone (motion.mtable entries, script copies, names file)
    patchset.py, ppcflow.py      (1.5) the patch as data: relocatable export, the Aroma patch file, the Cemu graphic pack
    importer.py, pac.py          (2.0) the importer's data side: motions (KCAP packs, motion.mtable, scripts, vl group 1),
                                 effects (emitter sets, .efc entries), sounds (the Sound Adder's rules), names / aliases
    anim_import.py               (2.1) FBX (binary / ASCII) and COLLADA animations -> the fighter's .omo files
    motion_exe.py                (2.0) the grown motion tables (the executable side of imported motions)
    articles.py                  (2.0) new articles / article clones: the files, the weapon_expand spec, the vl hooks
    session.py                   folders, registry, plan (Check), build (the package), post-build checks
  aroma/                         (1.5) the Aroma plugin: source, Makefile, the built sm4shclonetool.wps
  tests/                         repository-only: fixtures, the vanilla stand-in, run_all.py, repo_test.py
  make_vendor.py                 regenerates vendor/ (the tool's adapted copies of the research modules)
  make_package.py                the standalone zip
```

`vendor/` holds the tool's own copies of the research modules it runs on, made by `make_vendor.py` from `tools/`:
`rpx_patch`, `rpx_compact`, `ppcasm`, `kind_expand` (+ `kind_expand_ram.json`), `weapon_expand`, `base_effects_cave`,
`base_customs_cave`, `stage_slot_cave`, `s4param`, `msbt`, `add_fighter`, `add_stage`, `add_fighter_customs`, `acmd`
(+ `acmd_info.json`), `nut`, `chara_layout`, and (2.0) `ptcl`, `efc`. Adapted, not verbatim: comments and docstrings taken out (they described
this repository's builds and fighters; the tool's docs describe what it uses), a header of their own, the defaults
pointed at the tool's code space instead of `tools/extra_kinds.json` / `build/` and the research's dummy word, and the
parts written for this repository's own fighters taken out (below). `make_vendor.py` refuses a copy that still names
them. The repository's tool imports these copies too (`_paths.py`), so it runs the code it ships. Dependencies:
Python 3.9+, numpy (nut.py), Pillow, Tkinter.

What was specific to this repository's own mod in the code, and what the copies do instead:

| module | what | in the tool |
|---|---|---|
| `weapon_expand` | `kirby_copy()`: a brand-new article added to Kirby's copy-article lists (`KIRBY_COPY_TABLE`, `KIRBY_RESERVE`, `KIRBY_COPY_RES`, `extra_relocs`), written for one fighter's custom Kirby copy | removed with its spec key; Kirby's copy lists are untouched |
| `kind_expand`, `weapon_expand`, `base_effects_cave`, `base_customs_cave`, `stage_slot_cave` | defaults: `SPEC` = `tools/extra_kinds.json` (the repository's seven fighters), `RPX` = `build/...`, caves in the repository's layout (`0x04BA0000`, `0x04BB0000`, `0x04B88000`, `0x04B8A000`, `0x04B7C000`), relocation dummy `0x037EE73C` (a word of a function the repository's own caves reuse) | no default spec / RPX (the tool always passes them), caves = the tool's parts, the dummy = the tool's marker block |
| `acmd` | `_new_commands()` merged the repository's own new ACMD commands (`acmd_ext_cave.NEW_CMDS`, `New_Var`) into the table | removed; `acmd_info.json` without those 33 commands (602, the game's) |
| `chara_layout` | `user4` / `user5` / `relayout` / `sheet`: one creator's honeycomb select layout and its rewriting | removed (the tool only reads layouts) |
| `add_fighter` | `KINDS` from `fighter_param.py`, `load_records()` reading `extra_kinds.json` | removed (the tool builds the records) |
| `nut` | `np.pad(mode='edge')` | `mode='symmetric'` (the padding is outside the picture) |
| `kind_expand_ram.json` | its `about` named the repository's scanner | reworded; the 164 sites are the game's |

Nothing else in the code was specific to those fighters: kind_expand's `tail_vector` / `motions` / `motion_group2`
record keys and weapon_expand's brand-new-article keys (`on_hit`, `nop`, `modules`, `spawn_from`, `flags_set`) are
generic features the tool doesn't use (its records never set them). `tests/package_clean_test.py` fails the package if
any name of this repository's fighters (every name in `tools/extra_kinds.json`), its executable builds or caves, its
paths or its authors appears in it.

## The executable

### Code space

The game's `.text` ends at `0x04B77E1C`; its text region (RPL file info `textRegionSize` 0x2BB8670) reaches
`0x04BB8670`. The tool's code space starts at `0x04B78000` (`exe.PARTS`, offsets from the base; `exe.configure(base,
registry)` sets each generator's `CAVE` / `LIMIT`):

| part | offset | |
|---|---|---|
| marker | 0x0000-0x4000 | the registry and the originals; its last 8 bytes = the relocation dummy (`DUMMY_OFF`) |
| stage | 0x4000-0x5000 | `stage_slot_cave` |
| customs | 0x5000-0x6000 | `base_customs_cave` |
| effects | 0x6000-0x8000 | `base_effects_cave` (kept at v1's place: the game's calls to imported functions point into this space in the file, and a wrapper on one of those addresses would look like such a call to `import_call_check`) |
| random | 0x8000-0x8100 | `random_select.py` (the allow mask, the store stub) |
| extras (1.3) | after the weapons, `0x800 + 0x1C0` per fighter (rounded to 0x1000) | `clone_extras.py` |
| weapons | 0xA000- (past the file's import-call targets, which end at 0x04B811D0), 0x10000 + 0x1800 per own article | `weapon_expand` |
| imports, article hooks (2.0) | after the extras (empty without imports / cross-fighter articles) | `motion_exe`, `articles` |
| stage motion (2.5) | after them, 0x400 (empty without stage clones) | `stage_motion` |
| stage gimmicks (2.6 - 2.10) | after it, 0x4000 (2.6: 0x800, 2.7 / 2.8: 0x2000, 2.9: 0x3000; empty without stage clones) | `stage_gimmicks` (+ `stage_hazards_asm`, `stage_anim_asm`, `stage_extras_asm`, `stage_logic_asm`) |
| kinds | after the stage gimmicks, up to `MAX_SPACE` (2 MB from 2.2: the tool's reserved area; 3 MB before) | `kind_expand` (about 5-6 KB a fighter: descriptor, motion table, vl cases) |

The code section is grown to the last word written, at least to `0x04BB8000` (`SIZE`); past the text region's end
the region is raised (`textregion`). The marker records the end. `MAX_SPACE` keeps the copied vl load / unload cases'
calls into the game (`0x02EA....`) inside a branch's reach (the generators assert it). Moved relocations go to the
tool's own dummy word.

### Detection

`exe.inspect()`:
- **patched**: the marker (`b'Sm4shCloneTool\0\0'`, u32 format 1, u32 length, u32 CRC32, zlib(JSON)) found on a
  0x1000 boundary from `0x04B78000` up to the code section's end;
- **vanilla**: no marker, `.text` ends at or before `0x04B78000`, the text region at least the game's, and the
  generators' own checks pass in a dry run (`check_sites()`: a one-kind spec with a weapon and customs; every hooked
  word must hold the game's original: the six switch bounds, the 164 per-kind array sites, the table readers, the
  immediates, the AI guard, the 13 weapon switches and their dispatch, the weapon tables' relocated readers, the 13
  effect call sites, the two custom-move functions);
- **modified** otherwise. Hooked words that differ: refused. Only the code space in use: `--force` / "Patch anyway"
  puts the base at the next 64 KB after the code and raises the text region (`textregion`), the generators' text-end
  check pointed at that base.

The SHA-1 of the research's executable (`3b7e1b3f421f330e259a3200d391f47ee6b5931a`, docs/native-notes.md) is reported
when it matches but not required.

### Building (`exe.build`)

1. **Vanilla view** (`vanilla_view`): a patched input gets the marker's `orig` words written back, its moved
   relocations' `r_offset`s put back (section, entry offset, old offset), `.text` cut to the recorded end and the text
   region restored. A vanilla input is used as is. The view is saved to a temporary file (the generators read files).
2. The registry becomes the generators' spec (`kind_spec`): kinds 0x41.. in registry order, ui ids 59.., the native
   base (a vanilla kind: a clone of a clone keeps its source's base), weapon kinds numbered from 0x185 over the
   records' `weapons`, `ui.base_id` for customs.
3. `kind_expand.build`, `weapon_expand.build` (if any weapons), `base_effects_cave.build`, `base_customs_cave.build`
   (clones with customs), `stage_slot_cave.build` (stages) on the view. Two parts writing one word with different
   values is an error.
4. Every word outside the code space is recorded with the view's value (`orig`), the code section grown to the code
   space's end, the words written, the relocations moved (`reloc_args()` sites, the stage table sites, weapon_expand's
   `extra_relocs`) and recorded, `rpx_patch.reloc_clashes` checked, the marker written, the file saved
   (recompressed, CRCs, packed).

So the output depends only on the vanilla view and the registry: three builds one clone at a time give the same
memory image as one build of all three (files differ only in section placement), and patching again with the same
registry gives the same bytes.

The spec's capacity grows with the clones: kinds `max(0x60, 0x41 + n rounded up to 0x10)` (kind_expand's bound is
0x13F), weapon kinds `max(0x1C0, 0x185 + articles rounded up)`.

## The data side

`session.Session`: `data` (the creator's data), `ui` (their UI, default `data/ui`), `exe`, `out` (the project).
The newest copy of every file is read first from `out/INSTALL_TO_data`, then from the data / UI folders, and written
into `out/INSTALL_TO_data`; files equal to the data folder's are pruned at the end. So the package is cumulative and
installs over the creator's install whether or not an earlier package was installed.

**Registry**: the executable's marker when the input is patched (the source of truth), else the project's
`sm4shclonetool_project.json`. A fighter record: `kind, name, cap, ui_id, ui_name, title, base` (native vanilla
base), `source` / `source_kind` / `source_ui` (what was copied: a vanilla fighter or a clone), `base_ui_id`,
`weapons` (article names), `customs`, `fanfare`, `sort`, `series`, `costumes`, `subtitle`. A stage record: `name,
cosmetic, kind, source, source_cosmetic, title, series, page`.

**Fighter** (`fighter.build`): `add_fighter.edit_params` / `edit_msbt` / `copy_portraits` / `copy_folder` with a
record built here, so the source can be a clone (`bkind` = its kind, its rows, its folder, its effect bank
`0x3KK`); `add_fighter.UI_NAMES` extended with the clones' ids; `used_texture_ids` over the package and both UI
folders. Then imported PNGs (`textures.put_png`: the set's file of the base, else another character's, as the
format; new texture ids from `0x28010000 + 0x100 (id - 59) + 0x80`), custom-move labels / icons
(`add_fighter_customs.py` on a one-record spec), the fanfare (`bgm_fighter.fbb` record = kind, the source's row) and
the KO voices (`commonsoundtable.csb` record `0x3E + kind - 0x41`, the source's record found by its Capitalised name in
the executable's table `0x10340F8C`). add_fighter's checks run on every file (without the new rows, the input
byte for byte; melee.msbt the same).

**Placement**: the CSS order is `+0x20` (the first sort key; `0x030A0874` returns it for the list sort
`0x028BE798`), DLC entries after (`0x028BF6AC`). "After X" = X's key + 1; entries at or above it move up by one
(`_renumber`: only that key changes; the post-build check takes those back out).

**Stage** (`stage.build`): `ui_stage_db.bin` (the source's entry at position = cosmetic id, kinds `0x80 + 2i` /
`+1`, page byte, order after every other), `ui_sound_db.bin`, melee.msbt (`MmelStageN_` / `MmelStageG_`), the icon
sets (`stage_13` keeps its shared texture id), `stage/melee|end/<name>/` with names renamed. Stage kind names come
from the executable's table `0x1011D95C` (vanilla names for kinds up to 0x7F).

## Previews

`preview.render_css`: the entries in CSS order; with `<ui>/lumen/chara/chara.lm` the faces' places of frame
`num_<count>` (`chara_layout.Lm.simulate()` and `faces()`), checked for missing / overlapping faces; else a 12-column
grid. Icons: the profile's `grid_icon` sets (`chr_10`, `chr_00`, `chr_13`). `render_sss`: pages 1 / 2 by order, 8
columns, `stage_10` (page 2 `stage_13`). A UI profile `sm4shclonetool_ui.json` in the UI folder overrides the layout
path, icon sets and icon size.

## Tests (`tests/`)

1.3: `run_all.py WORK VANILLA.rpx VPARAM VUI VFIGHTER SOUND_CONFIG [CUSTOM_CHR]` takes the game's v288 executable (the
stand-in below only when given a modded one); new: `extras_test.py PATCHED VANILLA` (the results call for every kind /
costume against the game's own function, the bank aliases, Kirby's copy hooks: unicorn), `media_test.py VUI_CHR WORK`
(the DSP-ADPCM encoder against the C one, IDSP / WAV, the plates against the game's, fonts), run_all's 1.3 checks (the
call's tones / labels, the fanfare BGM, win cameras, Kirby's copy files, a voice replaced from a WAV, every language's
labels), `rpx_valid` on every build, gui_test's extras / voices tabs. Fixtures added by `make_fixtures.py`: the narration
bank (SOUND_CONFIG's `snd_se_narration_characall.nus3bank` or `S4CT_CHARACALL`), `bgm_property.mpb`, a synthetic
fanfare bank, synthetic win cameras / Kirby copy hats and motions, a `data(us_fr)` region beside the data folder.

No untouched v288 cross_f.rpx was available. `make_vanilla_standin.py` makes a stand-in from a modded executable:
`.text` cut to `0x04B77E1C`, the text region restored, every generator-hooked word restored to the generators' stated
originals (read like `kind_expand_incremental.py`), the weapon switches' dispatch rebuilt in the game's form, the
relocations other caves moved onto a dummy put back (RELA entries stay sorted, so a moved entry's site is the matching
`lis` / D-form instruction in the gap between its neighbours, the LO paired with its HA's register), the stage-slot
sites' game instructions, and two other mods' hooks the tests run through (`0x02D1FDD8`, the save-record getter's
`0x02A53C68` / `6C`) restored from the game's sibling code. Other mods' hooks elsewhere stay (the stand-in is for
tests only).

`run_all.py WORK MODDED VPARAM VUI VFIGHTER SOUND_CONFIG [CUSTOM_CHR]` (fixtures by `make_fixtures.py`: vanilla param,
melee.msbt and Zero Suit Samus's portraits, partial vanilla Fox / Zero Suit Samus folders, a synthetic BattleField_f
folder and icons, sound config cut to the game's record counts, a custom UI = modded portraits + a synthetic
honeycomb `chara.lm`): three builds into one project (Fox -> foxclone with an own article, customs, PNG portraits,
placed after Fox, + BattleField_f -> CloneField; Zero Suit Samus -> zssclone on build 1's executable; foxclone ->
foxtwo on build 2's), then: incremental = all at once, idempotent, byte-for-byte rebuild; every changed word in the
code space or recorded; every changed relocation recorded; `kind_expand_test`, `weapon_expand_test`,
`base_effects_test`, `stage_slot_test`, `import_call_check` through `repo_test.py` (the generators pointed at the
tool's layout); the custom-move mapping in unicorn; every database rebuilt without the new rows; names, folders,
effect ids, portraits, icons; CSS / SSS placement on the vanilla and the custom UI. GUI: `tests/gui_test.py PYTHON_WITH_TK
DATA CUSTOM_UI EXE OUT SHOTS` (`gui.py --screenshot` under Xvfb: the window built, roster icons, the previews, the
remembered folders). Package: `make_package.py OUT.zip --check-exe EXE` unpacks the zip and runs its CLI with `python -I`.

`many_clones_test.py WORK STANDIN FIXTURES` (v1.1): 40 fighter clones (8 vanilla bases, own articles, two left out of
random) + 8 stage clones (page 2) at once and as 20 + 20 (same memory image; code space to `0x04BD1000`, 356 KB), the
research tests on it (kind_expand_test 1428 checks), `random_select_test.py` (the refill `0x02FFB610` run with its
database calls stubbed: the pool holds the game's fighters and the random clones below id 96, nothing written outside
its 12 bytes, the saved registers restored; the remove `0x02FFC5BC` for ids 0-0xFF), and a 40-clone data build:
refused with the game's 96-place layout, built with a custom layout to `num_112` and previewed. With 40 new kinds
kind_expand_test's check of the unpatched game reading past its own 58-name fanfare table finds two stray matches in
the data after it: a property of the unpatched executable, read as such.

`weapon_expand_test` has one Mario-specific expectation (weapon 0x185 = the fireball's module row); with Fox's
blaster as 0x185 it fails by design and `run_all.py` reads it as such. `base_customs_test` is written for this
repository's own mapping and isn't run; `run_all.py`'s customs check replaces it.

## Limits (v1.1)

Every cap on the number of clones found, and what the tool does about it:

| cap | where | old | now |
|---|---|---|---|
| character ids looked up by position | `ui_character_db` accessors `0x0309FB94`-`0x030A0C58` (ids `<= 0xC7`; `>= 200` searched) | - | stays: 141 clones (ids 59-199) |
| kind tables / per-kind arrays | kind_expand's capacity (names, sizes, sound class, switches, the parameter manager's arrays `0x25B0 + cap * 0x48`, the equipment object `0x320 + 4 cap`, the bounds) | 0x60 (31 kinds) | sized to the clones; kind_expand's own bound 0x13F |
| random select pool | see "Random pools (1.2)" | v1: 15 clones; 1.1 said "the first 37" but the pick (`0x028E21B4`) still scanned 0x51 bits: only clones with ids below 81 (the first 22) were ever picked | 1.2: a 224-bit pool (ids 0-223) in the tool's space, every access replaced: every clone |
| character select places | `chara.lm` arrangements `num_%03d` (`0x028BEE20`) and faces bound in order (`0x028BE920`); the list builder `0x028BF6AC` uses a growable list | 96 (the game's file: `num_013`-`num_096`) | the UI's highest `num_NNN` (`preview.css_capacity`); a plan past it is refused |
| stage select | `0x0298D068` fills `img_01`-`img_48` of each of the 2 pages (`lumen/stage/stage.lm`) | page 1: 48 (47 used) | 48 a page checked; 41 clones (1 + 40). More pages: not researched |
| stage-select ids | positional `<= 0xC7` | | stays: 144 |
| random stage pools | `+0xA4` / `+0xB4` (refill `0x02FFB76C`) and `+0xC4` / `+0xD4` (refill `0x02FFB8CC`), 128 bits each, bound 0x63 (`0x02FFC5C4`-style removes `0x02FFC604` / `0x02FFC6D0`), getters `0x02FFC5EC` / `0x02FFC6B8` | | stays: every stage clone is below 0x63 (at most 41: 0x38-0x60); 1.2 adds the per-clone choice (a mask on each refill's store) and clamps the stage helper `0x0301CCB4` (16-byte local, one bit per stage database entry) to 128 entries |
| weapon kinds | weapon_expand's capacity | 0x1C0 (59 articles) | sized to the articles |
| effect banks | the 8-slot bank table (`0x030C1278`), per match | | stays (a clone without its base uses 2 slots) |
| effect ids | `0x3KK....` (8-bit kind) | | kinds up to 0xFF: not reached (0xCD) |
| resource ids | `kind * 0x11 + n`, `kind * 9 + n` (map keys, `0x030C010C` ...) | | not a cap; collisions for high kinds not checked |
| custom moves | owned-move bits `0x02A51368` (51 ids) | | mapped to the base (base_customs_cave; the table covers every new id) |
| save records | `0x02A53C54` | | the new ids' records in the code space (RAM only), one per clone |
| code space | `0x04B78000`-`0x04BB8000` | v1 fixed 256 KB (kinds part 160 KB: ~27 fighters) | grows with the clones (text region raised), up to 3 MB (2 MB from 2.2, its reserved area) |

## Random pools (1.2)

Every access to the character select's random-fighter pool found (static: every `bl` to the pool object's
functions, every `+0x98` / `+0x9C` / `+0xA0` access in the object's code and every reference to them as data; the
getter has one caller):

| address | what | 1.2 |
|---|---|---|
| `0x02FFB610` refill (from the set-up `0x02FFBB0C` and the count) | positions 0-0x50, available / not masked / not a Mii -> bit; random's id cleared; a 12-byte stack local copied to `+0x98` | replaced (`b`): the 224-bit pool of this object, positions 0 .. max(0x51, 59 + clones) - 1, the allow mask; `+0x98` gets ids 0-95 as a mirror |
| `0x02FFC4A8` count (from `0x03017BCC`, `0x03017E20`) | bits 0-0x50 of `+0x98`; under 8 -> refill; then the four stage pools | its loop (`0x02FFC4BC`) replaced: bits of the new pool |
| `0x02FFC5BC` remove (from `0x03017CFC`) | clears bit id (< 0x51) | replaced: the new pool and the mirror |
| `0x02FFC5B4` getter (from the pick only) | `+0x98` | kept (the mirror) |
| `0x028E21B4` pick (from `0x0290A454`, `0x0290A824`, `0x0290C5F0`) | copies the 12 bytes to the stack, counts 0x51 bits; for a player, a second copy without the other 7 players' ids (used with 7 or more left); xorshift (`0x105759D0`) % count, the n-th set bit -> id (a byte); none: `0x030A0F1C` (4) | replaced (a far jump: out of a `b`'s reach): the same with 7-word copies in a bigger frame, 224 bits |
| `0x0301CAE8` available-fighters helper (also `0x0290D960`, `0x029E6CE0`) | a bit per database entry in a 12-byte stack local: past 96 entries it writes over its frame (ids 128+ reach the saved registers: 1.1 with 70+ clones) | its count (`0x0301CB40`) clamped to 96 |

The new pool: 4 slots `{object, 7 words}` (an object not seen yet starts from its `+0x98` words), the allow mask
(7 words) and the stage allow mask (4 words), then the code, in the `random` part. Stage pools: the stores of the two
stage refills (`0x02FFB814`, `0x02FFB964`) ANDed with the stage mask.

`tests/random_select_test.py PATCHED [PICKS]` runs it in unicorn (database / availability / player calls stubbed):
the pool after a refill, a pick + remove cycle (every enabled id once), the count's refill, PICKS picks from the full
pool (every enabled id, none disabled, a chi-square test of uniformity), a player's pick without the other players' ids,
remove for ids 0-0xFF, the helper's loop with 200 entries, the stage refill with the mask; no write outside the pool,
its mirror, the random state, the lazy-init guard and the stack.

## Own sound banks and effects (1.2)

- Sound: `sm4shclonetool/sound.py`. The game loads a fighter's banks by file name with its Capitalised name (the
  clone's own: `snd_se_<Cap>.nus3bank` ...), each bank's id from its BINF; a sound id is `row << 16 | label` with
  the soundlabeltable row naming the bank id. The clone's banks get BINF names / ids of their own (the next free id
  in 2000-2999), rows of their own (the base's label lists, the last free row or a new one), and its ACMD sound ids
  (`sound.bin`: every int parameter; other scripts: SE / Sound commands) move to its rows. No executable change.
  MSC sound ids are not remapped.
- Effects: `"effects_base": false` in the generators' spec for a clone with its own effects: base_effects_cave then
  doesn't register the base's banks for it. Its effect ids are already its own (`0x3KK` / `0x4KK`, the folder copy).
- Results panel: `param/ui/result_param.bin` gets the clone's entry (the source's, by model name; vendor/result_param.py).
- Name plates (`chrn_*`): redrawn with the clone's title (`fighter.name_plates`), unless a PNG is imported for the set.
- Own articles default to all of the base's: its article list's entries before the special ones, named by the weapon
  name table (`exe.base_articles`, read through the descriptor switch's own jump table, which the kind expansion keeps).

## Not done / open

- Not done in 1.2 (asked for, not built): the clone's own CSS / results announcer call (a new label in the
  character-call narration bank: a TONE section append and a soundlabeltable label; the narration bank isn't in the
  test data), its own fanfare / results music track (new BGM entries and streams), Kirby copying clones with their own
  hats (copy_grant refuses kinds >= 0x3A; the copy tables, the ~22 copy-kind switches and the hat / motion loaders
  would need the new kinds: the research's Kirby copy work for added kinds is the reference), its own Final Smash
  cutscene / transformation kinds (camera/final and Fin<Cap> are copied by folder; the scene tables per kind and the
  transformation map 0x030BF9C0 / 0x030C1FDC were not extended), an own custom-move save bitfield, MSC sound-id
  remapping (needs an MSC reader), per-language msbt files, and a mode-by-mode emulated check (All-Star, Stadium,
  Smash Tour, Events, online, replays) with new kinds. Classic's save records, the random selects, the CPU AI files
  and amiibo rows are covered.

- In-game confirmation (nothing here ran in Cemu or on a console).
- Own sound banks (soundlabeltable rows), the announcer call, Kirby's copy: not offered (vanilla Kirby refuses new
  kinds).
- The game's character-select layout file is not read without a `chara.lm` in the UI folder; ties between equal sort
  keys are assumed to keep id order.
- Rewriting a custom `chara.lm` for a new count (only detected and reported).

## 1.3

### The game's own executable

1.3 was tested on the game's v288 `cross_f.rpx` (SHA-1 `a4cc56d89726c480637c20bea992a9afe8ee9ad9`, 37 of its 48
sections zlib-compressed; memory-image digest `57ea6573...`, `exe.V288_SHA1` / `V288_IMAGE`). Plainly decompressing it
does not give the research's `3b7e1b3f...` (that one's section layout differs), so that hash stays a "seen before" note.
The stand-in 1.1 / 1.2 were tested on (`tests/make_vanilla_standin.py`, from a modded executable) compared with it:
- memory: 1304 words differ in all, every one another mod's (hooks into the cut code space, data edits) that the
  stand-in left on purpose; none is a word the tool patches;
- the words the tool patches (445 for the run_all registry, every part): their recorded originals are identical except
  three: `0x030A926C` / `70` / `78`, the DLC unlock index (`0x030A9230`) that `stage_slot_cave` bounds. The game has
  `addic. r12, r28, -0x30` / `blt 0x030A92B0` / `addi r31, r12, 9` / `b 0x030A92B4` (no upper bound); the stand-in
  carried the research's bounded version (`cmplwi r12, 8` ...) as its "original". The patch written is the same; on
  the game's executable the marker now records the game's words (so un-patching restores the game exactly);
- relocations: the 124 the tool moves are identical; the stand-in still had 116 of other mods' relocations parked on
  the research's dummy word (none at a site the tool touches);
- the patched images from both are identical outside the code space except those 1304 words.
`run_all.py` takes the game's executable as its second argument (it makes a "modified" copy with one hooked word
changed for the refusal check); a modded executable still works the old way (stand-in). Every build is checked to be a
valid RPX (`rpx_valid`: each section's CRC, compressed sizes, the text region covering the code).

### Sounds (sound.py, clone_extras.py, voices.py)

- **Bank aliases.** A fighter's sound (row << 16 | label) plays only from that fighter's own bank handles: the finder
  `0x02C71898` matches the row's bank id with each handle's BINF id or the handle's alias (`+0x5C0` se, `+0x5C4` vc,
  `+0x5C8` cheer, `+0x580` the Final Smash's se_common), which the SoundModule set-up `0x02761C50` reads from
  `fightermodelbanktable.mtb` by the fighter's name (none for a new kind). With 1.2's own bank ids the base's ids the
  game plays from code (commonsoundtable.csb's KO / missfoot voices, the voice sequences, MSC scripts, the base's
  native code) found no bank for a clone. `clone_extras.py` gives a clone's handles its base's ids as aliases: hook
  SETUP `0x03127990` (`lwz r12, 0(r3)`, the sound manager's getter; acts only when called from `0x02761E44`, LR
  `0x02761E48`, after the MTB reads) and FS `0x03121FA8` (`lwz r3, 0(r3)`; from `0x02761598`, LR `0x0276159C`). The
  research's `sound_alias_cave.py` design, per clone kind (`rec["sound_alias"]`: the base's se / vc / cheer /
  se_common ids, from the banks' BINF before `own_banks` renumbers them). So **MSC sound ids** need no rewriting:
  they keep the base's ids and play from the clone's banks (item 12 of the 1.3 brief: documented instead of an MSC
  rewriter); the same for the soundseq `.sqb` and the csb records.
- **Kirby-copy voice bank** (`snd_se_vc_Kirby_copy_<Cap>`): Kirby's copy handles (`+0x5DC`, filled at `0x02761B00`
  from `0x02EFDE88`) have no alias, and Kirby plays it by the base's row: the clone's copy keeps the base's id (its own
  file / tones). nus3 loads one bank an id, so with the base and the clone in one match the later player's Kirby-copy
  bank is refused (only Kirby's copy voices of that player are affected).
- **Voices.** `voices.lines()` lists every tone of the clone's banks by category (the victory lines: the tones its
  `sound.bin` Win1 / Win2 / Win3 / ... scripts play through the soundlabeltable); `replace()` appends the WAV's
  DSP-ADPCM to PACK and points the tone at it (the TONE entry's group / volume kept). Replacing changes that line
  everywhere the game plays it for the clone (its own rows and, through the alias, the base's ids).
- **DSP-ADPCM**: `vendor/dspadpcm.py`, a port of jackoalan's grok.c (MIT); `media_test.py` checks it against the C
  encoder byte for byte (coefficients and frames).

### The announcer call (narration.py, clone_extras.py)

- Select: `0x0204CA14` -> `0x0294812C(the call database, character id, costume + 1)`, the only reader of
  `ui_sound_call_voice_db.bin` (searched by id; an id not in it would read entry -1: every clone has its row).
- Results ("... the winner is X") and three other callers: `0x02A65898(mode, kind, costume, flag)` (`play_result_characall_se`
  `0x030EECB4`, `0x02FE14A8`, `0x02FE1708`, `0x02FE1A28`): a switch on the kind (tables `0x100C870C`, `0x100C8640`,
  `0x100C8624`, the Koopalings' `0x02A65790` / `0x100C868C`, costume variants for Olimar / Alph, Wii Fit Trainer,
  Villager, Robin), kinds `0x3E`-`0x40` one call, **past 0x40 none** (a 1.2 clone was not called), then the region
  remap `0x02A657BC` (`0x10340CE4` pairs). `narration.results_calls` is the switch in Python (checked against the
  function for every kind and costume in `extras_test.py`).
- The hook: `0x02A65898`'s first four words become a far jump (the code space is out of a `b`'s reach); for a clone
  kind the function body runs with the base's kind and the result goes through the clone's `call_map` (base id ->
  its own label); other kinds replay the four words and jump back.
- Data: every base call id (16 select ids + results ids for costumes 0-15) gets a new tone in the main narration bank
  (a copy of the base's, from its DLC bank for a DLC base, or the creator's WAV) and a label appended to that bank's
  row (`sound.Table.set_row` rebuilds the label area; every other row keeps its list).

### The fanfare (music.py)

`bgm_fighter.fbb` record = kind (names `0x10340BBC`, kind order) -> BGM id -> `bgm_property.mpb` entry; the game's own
entries' names come from the executable's `(id, name)` table `0x100C7380` (593 pairs, filled at load by `0x02A640DC`
unless `0x02A7BA48` says the file's names stand), an added entry keeps its file name (`0x03116ECC`:
`%s/snd_bgm_%s.nus3bank`). A clone's own fanfare: the base's bank copied under `<name>_<Cap>` (BINF name / id 6400+
unused), a new entry (the lowest free id) copying the base's ints, the fbb record pointed at it. The results music after
the fanfare (`CRS24_VS_Result` ...) is per mode, not per fighter.

### Kirby (clone_extras.py, fighter.kirby_files)

Hooks (originals in the marker; the research's `kirby_copy_new_cave.py` design, generic): GRANT `0x02EFCDA4`
(`mr r28, r6`: a clone kind -> its base's: Kirby gets the base's ability, every copy table / switch the base's), RES
`0x030C46A8` / `0x030C5254` / `0x030C5BD0` (`mr r28|r16|r23, r4`: the copy resources' loader / helper / release; the
helper keeps the real kind), BODY `0x030C4710` (`lbz r10, 0(r7)`: motion folder `fighter/kirby/motion/<name>body`; not
`0x030C470C`, which carries a relocation) and HAT `0x030C4830` (`lwzx r7, r23, r21`: `fighter/kirby/model/<name>cap/cNN`)
for a clone with its own, VOICE `0x030C0FF8` (`cmplwi r29, 0x39`: the Kirby-copy voice bank loads for a clone that has
one). Kirby's copy ACMD is his own by motion name: the clone's copy motions run the base's copy scripts (own scripts
would need new motion names in Kirby's motion table: not built). Copy effects: Kirby's `effect.bin` calls the COPIED fighter's
bank (`0x3KK....`, KK = the copied kind: 54 / 56 / 41 ... for his copy scripts; read from a Kirby `effect.bin` of the
research repository's packages), not a sub-bank of his own; for a clone copied as its base those are the base's ids, so
they show only while the base's bank is loaded (the base in the match, or a clone without its own effect bank, whose
base banks load with it). Giving the copy the clone's own effects needs either Kirby scripts of its own (new motion
names) or an effect-id remap for Kirby while he holds a clone's copy: not built.

Kirby's copy sounds: his copy voices come from the copied player's Kirby-copy bank (the clone's own file, listed and
replaceable in the Voices tab); the copy's sound effects are labels of Kirby's own se bank played by his own copy
scripts (shared with the base's copy: separate labels would need separate scripts). The hat folder copy carries the
hat's own files (its model and material animations); the copy motions are the whole `<base>body` folder copied. No
Sm4shCommand names file is written: no new script slots exist (Kirby's scripts are shared). The window offers a hat
folder import; replacing single copy motions is done by putting .omo files in the clone's `motion/<name>body/`.

### Plates, fonts, languages

- `plates.py`: per set the text centre / width / line boxes / outline / shadow measured on the game's 66 plates;
  `media_test.py` compares 8 names a set (lines within 4 % of the height, centre within 4 %, width within 12 %).
- Fonts: bundled DFMincho-SU / DFGothic-SU (`fonts/`, FONTS_NOTICE.txt; package_clean_test allows exactly those two
  by name and SHA-256). The game's own fonts are Lumen `.brf` resources (`ui/font/resource/static/Gothic.brf`,
  `Folk.brf`, `ui/font/lumen/...`): bitmap fonts the tool does not draw with; "game" uses a TrueType font a UI mod put
  in `ui/font/`.
- Boxing Ring: `ui/info/aurora_punch_out/` (builder `0x026552B8`, from `0x02655434` / `0x02655F80`) reads
  `MmelCharaA_<costume>_<UI name>` through `0x030A02A4` (`0x0309FF74`: the db entry's per-costume label byte, by
  position for ids up to 0xC7): the clone's copies of its base's title-line labels.
- No other per-character text pictures are made by the tool: the Boxing Ring's title, the results screen's winner name
  (`ui/font/result_fgb/`) and the menus draw text with the game's fonts from `melee.msbt`.
- `languages.py`: `data(<region>)/ui/message/melee.msbt` beside the data folder, written to `INSTALL_TO_data(<region>)/`.

### Random stage switches

`0x02FFB76C` (the stage pool refill) keeps a stage when `0x0301BA8C(kind, 4)` (`0x0293FD40` on the type-1 checker,
vtable `0x100BAAFC`: +0x74 unlocked `0x026F2ED0`, +0x6C the switch `0x0293F298`, +0x4C) and the mask `0x02948858`
(an object never loaded in normal play: null -> allowed) pass. The switch: save `+0x38` (12 words, 5 bits a stage,
`0x02A517DC`, bounded) at the index `0x030A9230` returns (the switch screen's list `[0x102F7C38]`; DLC 0x30-0x37 ->
9-16): a stage clone has none (-1) -> always on, never written. No save layout change.

### Not built in 1.3 (researched; why)

- **Trophies**: `ui_figure_db.bin` (743 entries x 47 values), `ending_fig_get.bin` (Classic / All-Star awards), the
  trophy texts (not in the test data) and the save's trophy ownership (a bitfield sized to the game's 743 / 716 ids;
  not traced). Without the save's ownership layout traced, new ids can't be made safe; reusing unused ids was not
  researched far enough to name any. Not built.
- **Palutena's Guidance**: the conversation table is `ui_smashappeal_angeland.bin` (portraits `chr_14_<Name>_NN`,
  groups of 23 / 7 values), its voices and texts are not in the test data (no voice bank / msbt to copy), and the
  per-character lookup was not traced. Not built.
- **Smash Tour**: `param/worldsmash/*` (stat params, board data); its fighter pools / kind tables not traced. Not built.
- **amiibo**: `ui_nfp_db.bin` (66 entries x 5: the fighter's id ... amiibo character number, e.g. 58 -> 8453); writing a
  clone's id to a figure would put an id the unpatched game doesn't know on it: not built (no figure write traced, so
  none is done: the tool never touches figure data).
- **Final Smash**: transform kinds `0x3A`-`0x3D` map back to their base by `0x030BF9C0` / `0x030C1FDC` (fixed compares);
  a clone of Bowser / Wario / Little Mac / Lucario transforms into the base's transformed kind. Its own transformed kind
  (a kind cloned from 0x3A-0x3D, its resources by `kind * 9 + n`) and its own FS scene-table entries were not built.
- **Mode-by-mode emulation** (All-Star, Stadium, Trophy Rush, Events, Smash Tour, Records, replays, online): not done;
  the README's mode table says what was checked and how. `0x0290D960` (from the menus, `0x02178E24` -> `0x0290D708`)
  and `0x029E6CE0` (`0x029E6CC4`, from `0x029E7000` / `7118` / `76C8`) copy the 96-id available-fighters set (12 bytes)
  into structures at `+0x24` / `+0x30`; their readers were not traced (clones with ids 96+ are absent from them).
- **Base + clone in one match**: the per-kind state is per fighter; the shared things found are the kind's static
  specializer object (as for two players of one vanilla kind), the Kirby-copy voice bank id (above) and the Kirby
  loader's `res_kind` word (set at each helper call; the loader runs the match's fighters one after another).

## 1.4

### Kirby's own copy scripts, effects and voice bank (kirby_copy.py, clone_extras.py)

How a Kirby copy motion finds its scripts (traced): the MotionAnimcmdModule binds (`0x027606C0` sets 0-3, `0x027608DC`
the second layer, `0x02760CE8` the MSC rebind, vt +0x6C) ask `0x02E42518(mgr [0x102FF68C], kind, motion)` for the
script hash: the kind's entry (16 of 0x40 bytes) `+0xC` = its `motion.mtable` data, `lwzx` by motion, unbounded; the
hash is then looked up in game / effect / sound / expression.bin (`0x02E424D8`, `0x02BEE560`). Those three binds are
its only callers. The animation is the motion's own (Kirby's static table, descriptor `0x103829BC`: 1222 motions, the
copy packs `motion/<copy>body/` by file-name CRC). A copy's motions are the Kirby motions whose animations are in its
copy folder: e.g. Fox `0x31F-0x324`, Zero Suit Samus `0x3F9-0x3FF`; Dr. Mario / Lucina / Dark Pit copies share
Mario's / Marth's / Pit's folders with extra slots elsewhere (several runs). Kirby's copy effect scripts call the
copied kind's bank (`0x3KK....`, e.g. ZSS `0x3190005`), his copy sound scripts the copied fighter's se row (ZSS row 27,
bank 2028) and Kirby-copy row (132, bank 2098); some scripts `JUMP` to another copy script by hash.

The tool (data, `kirby_copy.own_scripts`): finds the base's copy runs (its copy folder's packs against Kirby's motion
table read from the executable), appends one `motion.mtable` entry per motion of the runs (the clone's own script
names: `<clone><tail of the animation name>` when Kirby's script name is `<copy><tail>`, else
`<clone>_kirbycopy_<motion>`), copies each script under the new hash with the base's effect ids moved to the clone's
kind (KK), the base's sound rows to the clone's own rows (sound.own_banks' map, the Kirby-copy row included) and
`JUMP` / `CALL` targets inside the runs to their copies; `rec["kirby_slots"] = [[lo, hi, newbase]]`. A rebuild finds
its entries again (same names, same place). `<out>/Sm4shCommand_names.txt` lists the names (one section per clone).

The executable (clone_extras.py, part "extras"):
- GRANT (1.3's hook, `0x02EFCDA4`) also records {Kirby's int array `[[[[fighter+0x726C]+8]+0]+0xC]`, the kind he was
  granted (the clone's own)} in KTAB (16 entries, round robin, RAM in the code space like the random pool), for the
  copies copy_grant accepts (not 8, below 0x3A after the clone -> base map). r8-r12 only (r0 holds copy_grant's LR
  until `0x02EFCDA8`);
- KMAP `0x02E42518` (`li r0, 0x10` / `li r12, 0` replayed, back at `+8` through ctr): kind 8 called from one of the
  three binds (return address `0x027607D0` / `0x027609F0` module r27, `0x02760D38` module r29), the module's
  accessor `+4` -> WorkModule `+0x28` -> the int array; its KTAB kind a clone whose base is the current copy (int
  0x100000A4, `+0x290`): a motion in one of the clone's runs becomes newbase + (motion - lo). Everything else: the
  game's lookup;
- COPYID `0x033EC060` (a bank handle's BINF id; `mflr r0` / `stwu` replayed): called from `0x027623F0` (the Kirby-copy
  handle finder vt +0x2EC `0x027623B4`, which compares with r28), a clone's own Kirby-copy bank id answers for the base's
  id. sound.own_banks now gives the clone's `snd_se_vc_Kirby_copy_<Cap>` its own BINF id and row
  (`rec["kirby_copy_bank"] = [own, base]`): nus3 loads one bank an id, so 1.3's shared id lost the later player's copy
  voices; now both load, Kirby's copy scripts of the clone play its own row, the base's ids it plays from code find it.

Tests: `extras_test.py` runs GRANT / KMAP (with the game's lookup after it) / COPYID in unicorn: KTAB contents, the runs
remapped for all three callers, other copies / kinds / callers untouched, the vanilla lookup's answers, 20 grants
writing only KTAB; the copy-handle finder answering for the base's id. `run_all.py`: Kirby's grown `motion.mtable`
(his 1222 entries unchanged), each new script = the base's copy script with only the clone's effect ids / sound rows /
own jump targets changed, the names file naming them all, the copy bank's own id. Kirby's vanilla ACMD and copy packs
come from the fighter dump (`VFIGHTER/kirby/script`, `motion/foxbody`, `motion/szerosuitbody`).

Not covered: a Kirby who swallows a Kirby holding the clone's copy gets the base's copy (copy_grant is given the base
kind: KTAB records the base); a clone of a clone copies its source's scripts with the vanilla base's rows (its rows
answer through the alias).

### The plates' weight and tone (plates.py)

Measured on 14 of the game's plates a set (`style_metrics`, numpy only): fill coverage, stroke thickness (twice the
mean distance to the edge), median stem run, rim coverage, raw channel values of the fill / rim cores, anti-aliased
edge pixels per edge pixel, top / bottom gradient. The game's plates: no gradient; chrn_11 / 40 fill R=G=255 and rim
R~29 G=255 B=0; chrn_12 fill 254.6, rim ~27 (block-compressed: 16-32), alpha 255. The rim is the fill dilated by a disc
(best fit of the game's own rim on its own fill, IoU 0.97 / 0.97 / 0.99: radius 3.5 / 5.5 / 9, shadow (3, 5) / (5, 9) /
(8, 15) for chrn_12 / 11 / 40). 1.3: square dilation 4.5 % of the cap height (fill +21-34 %, strokes +12-18 %), Lanczos
down-sampling (soft edges +0.15-0.19). 1.4: per set `bold` 0.4 / 0.4 / 0.35 % (a round dilation, fractional radii
blended), `crisp` (edge contrast) 1.0 / 1.1 / 1.1, box down-sampling; fill coverage x1.000-1.019, strokes x0.997-1.003 over the
names; the outline value the mean of the base plate's outline core. Other fonts: `font_weight` (stroke / cap height of
"HAMBURGEFONSTIV": DFMincho-SU 0.116, DFGothic-SU 0.153) and `WEIGHT_GAIN` 1.8 take them to the same weight (eroded
when heavier). `media_test.py` checks the metrics with tolerances (TOL) and draws 1.2 / 1.3 / 1.4 / game, raw and as
coloured on screen (`in_game`: an approximation of the screen's colouring of the channel plates).

### Online: the 96-id sets (random_select.py)

`0x0301CAE8` (a bit per available database entry, 96 at most since 1.1) is now called only from `0x0290D960`
(`0x0290D708`, from the menus `0x02178E24`) and `0x029E6CE0` (`0x029E6CC4`): both copy its 12 bytes to `+0x30` of the
object `0x029E2B84` returns (`[0x102F711C] + 0x2E00`: the 0x029E.... module, the online session's, whose code names
`ChainMapperLinkInfo`, match / disconnection counters...: the fighters this console announces to its peers). No
reader of those 12 bytes was found statically next to the 44 calls of `0x029E2B84` (the record is copied / sent
whole). 1.4 sets no clone's bit there (hook `0x0301CB78`, the bit set, skipping ids 59 .. 59 + clones - 1): a vanilla
peer is never told of a fighter id it doesn't have, for every clone id (1.3 announced ids 59-95). Not seen online.

### Researched in 1.4, not built (what was traced; what each still needs)

- **Trophies.** `ui_figure_db.bin` parsed to 0xB0-byte entries at `[db+0xC]` (count `+8`, `0x030A5C2C`); entry `+0x8B`
  the character id: `get_figure_id_from_chara_id` (xtal, `0x030ED814`) -> `0x030A5788(db, id, type 0, -1)`, a linear
  search over a category range (`0x030A135C`), -1 when none (a clone has no trophy: -1). Texts: labels `MmenFigN_%s`,
  `MfigI_%s`, `MfigD_%s`, `MfigR_%s` (`0x030A18B8` / `0x030A1934`) in `ui/message/figure.msbt`; models
  `model/figure/%s/body/c00/`. Ownership: the box screen's `box_data_%d_figure_get_state_%d` (xtal); the save's own
  storage was not found: no accessor bounded by 743 / 716 in the save accessors (`0x02A4F000-0x02A58000`, whose bounds
  are 0x60 / 0x63 / 0x3F / 0x139 / 0x264 / 0x270F), so neither the size of the ownership area nor an unused id that is
  never read or written can be named. New trophy ids are therefore not made (writing an id past the save's area would
  corrupt the save); reusing vanilla ids needs the ownership area traced (a write breakpoint on the save when a trophy
  is won, in Cemu).
- **Palutena's Guidance.** `ui_smashappeal_angeland.bin` = 120 groups: 60 pairs {lines: per line {number, 60, flag,
  3 speakers x 6 portrait names `chr_14_<Name>_NN`, 15, 0}, sequences of 7 ints}. The texts are
  `MmelAppeal_Angeland_<a>_<b>_<line>` (`0x0267DE68`: a = `[obj+0xB8]` + 1, b = `[obj+0x10C]` + 1), the voices
  `snd_vc_smashappeal_Angeland_<JP|EU|US>_%02d.nus3bank` (`0x0267DC10`, region by `+0xAC` 0xC / 0xF / 0x27, the number
  `[obj+0xB4]`), the param loaded by `0x026865D4`. Which index the character id selects was not found (`+0xB8` comes
  from a resource lookup in `0x02686970`, `+0xB4` from `0x0267CF40` / `0x0267D32C` / `0x026815A4`): the voice banks
  and `ui/message` for these texts are not in the test data either. Not built.
- **Smash Tour.** `param/worldsmash/*` (stat / event / item params), `WorldSmashManager` states (`0x10048DD8`...), the
  fighter models `worldsmash/model/fighter1-3`, `worldsmash/ui/lumen/ws_select_fighter`; its fighter pool reads the
  character database through the same accessors (positional ids up to 0xC7). Not traced further; no data written.
- **amiibo.** `ui_nfp_db.bin` (66 x 5) maps a fighter id to an amiibo character number; the figure writes go through
  `nn::nfp::WriteApplicationArea` (`NfpViewComWriteFigureScene`, `menu_nfp_begin_write_chara`). What is written for a
  kind / id was not traced, so no clone row is added and no amiibo can be assigned (the tool never touches figure data).
- **Final Smash.** `0x030BF9C0` / `0x030C1FDC` map the transformed kinds 0x3A-0x3D to their bases (Bowser 0xF, Wario
  0x16, Lucario 0x1E, Little Mac 0x29) for the Final Smash holder's resources (`0x030C2238`: `kind * 9 + 4 / + 6`);
  their callers are `0x030BFA90`, `0x030C0618`, `0x030C07A8`, `0x030C0C34`, `0x030C127C`, `0x030C2020`, `0x030C20F4`,
  `0x030C2238` (two). No table maps a base to its transformed kind (searched as words and bytes): the base's native
  Final Smash code names the transformed kind itself, so a clone of Bowser presumably becomes the vanilla Giga Bowser
  (0x3A). Open question (not run in game): if the holder's kind (`+0x20`) is the transformed kind when `0x030C2238`
  releases, it releases the base's ids (0xF * 9 + n), not the clone's own; when it is the clone's kind, its own.
  Not changed. New transformed kinds (cloned from 0x3A-0x3D) and a mapping in the tool's space need the
  transform's spawn traced. Not built.
- **Mode emulation.** Done for the online sets above, the random pools (1.2) and the results call (1.3); the other
  modes' set-up code was not emulated.
- **Base and clone in one match.** Per-kind arrays are per kind (kind_expand sizes them); a clone runs its base's
  specializer, whose statics are shared exactly as between two players of the base (a vanilla ditto). The tool's own
  globals: `res_kind` (the Kirby loader's, set per helper call, the loader runs players one after another), KTAB (per
  Kirby, by int array). None found that changes behaviour; not seen in game.

## 1.5: the executable patch as data (Aroma plugin, Cemu graphic pack)

The patched rpx ("route 1") needs the creator's players to install a modified `cross_f.rpx`. 1.5 adds two outputs that
patch the game's own executable in memory instead (`Session(exe_output=...)`, `cli.py --exe-output rpx|aroma|cemu|all`,
the window's "Executable output"): an Aroma plugin with a per-project patch file, and a Cemu graphic pack. The patched
rpx itself is unchanged (the same generators, byte for byte; only the marker's `tool` field says 1.5).

### Files

```
sm4shclonetool/patchset.py   export (relocation classification, veneers), apply (the plugin's algorithm in Python),
                             the plugin file (plugin_bytes / read_plugin), Cemu (cemu_patches / cemu_rules / cemu_hash)
sm4shclonetool/ppcflow.py    PowerPC register reads / writes (decode) and a forward liveness check (dead_at)
aroma/                       the plugin: src/patch_core.c (parse / check / apply, no Wii U calls), src/main.c (WUPS
                             hooks, MCP, KernelCopyData, notifications, the cave buffer sCave in .bss; 1.5 - 2.1:
                             src/cave.S in .text), Makefile (WUPS 0.8.1, 2.1.1), README.md (install, which Aroma,
                             the loader's errors, the file format, what is confirmed), sm4shclonetool.wps
tests/plugin_wps_test.py     (2.1.1) the shipped .wps as Aroma's plugin loader reads it
exe.generate(view, base, reg) the generators run at any base (exe.build = generate + the rpx writing, unchanged)
tests/patchset_test.py, tests/plugin_host.c   the checks below
```

### What the patched rpx changes beyond code words, and what the in-memory loaders do instead

| the patched rpx | why | Aroma plugin | Cemu graphic pack |
|---|---|---|---|
| `.text` grown from `0x04B77E1C` to the code space's end (at least `0x04BB8000`; the section's zlib size prefix and its compressed size) | room for the cave after the game's code | nothing can grow a loaded section: the cave goes into the plugin's own memory (2.1.1: a 512 KB + 64 KB block of its `.bss`; 1.5 - 2.1: of its `.text`), relocated | the cave goes into a Cemu code cave (Cemu allocates it, `codeCaveSize`), relocated |
| the RPL file info's `textSize` (+4) raised past `0x2BB8670` when the cave passes `0x04BB8670` (about 30+ fighters) | the loader maps the text region the file asks for | not needed (no part of the patch is in the game's region past its code); the limit is the plugin's buffer (`CAVE_KB`, 512 KB since 2.1.1, 1024 KB before: 40 fighters + 8 stages need 381 KB; the build warns past it) | not needed; Cemu's cave area is 4 MB for every pack |
| relocations at patched words moved to a dummy word in the marker block (`r_offset`; 124 for run_all's registry: HA16 / LO16 against the game's own sections) | so the loader does not write the original back over a patched word | not needed: the plugin writes after the loader. Its "original" check reads the loaded words; every relocation at a patched word resolves to the file's own word (the main executable loads at its link addresses; checked for all 124: `R_PPC_ADDR16_HA` / `LO` against `.text` / `.data` / `.rodata` symbols, the result = the file's word), so the file's originals are the loaded ones | the same: Cemu applies graphic packs after the module is loaded and relocated |
| the marker block at `0x04B78000` (registry, originals, moved relocations, zlib JSON) | incremental, idempotent re-patching | the patch file carries the originals (and a JSON summary: tool version, clones, the source's SHA-1); nothing in memory | the originals are not needed (Cemu matches the module checksum) |
| the CRC section, recompressed sections, the file's layout (`rpx_compact`) | a valid RPX | file only | file only |
| the cave's run-time data (the random pools, KTAB / knext / res_kind, the new characters' records) in the code region | (Cemu does not protect code) | in the plugin's memory, which the game can write (assumed, see below) | in Cemu's code cave (writable in Cemu) |

No data section, `.bss` size or import changes: every game word the patch writes is in `.text` (`0x021E6E30`-`0x033EC060`
for run_all's registry).

**The patched rpx on a console** therefore has two problems the tests can't show (they run in unicorn, which maps
everything writable, as Cemu does): the cave's run-time data sits in the code region, which Cafe OS maps read-only for
the game (the first write, e.g. the random pick's pool, would fault); and, past about 30 fighters, the raised text
region. Neither was tried on a console. The plugin avoids both.

### Making the patch relocatable (`patchset.export`)

The generators (`kind_expand`, `weapon_expand`, `base_effects_cave`, `base_customs_cave`, `stage_slot_cave`,
`clone_extras`, `random_select`) all take their part's address from `exe.configure(base)`. `export` runs them at the
tool's base `L = 0x04B78000` and at `L + 0x10000`, `L + 0x2000` and `L + 0x20000` (4 generations, about 35 s), on the
input's vanilla view, and requires the same set of written addresses (game words by address, cave words by offset).
Every word that differs between the builds is classified by how it differs:

| kind | +0x10000 | +0x2000 | where |
|---|---|---|---|
| ADDR32 | +0x10000 | +0x2000 | cave data (251 words for run_all's registry); none in the game |
| HA16 / HI16 | +1 in the low half | +0 / +1 | `lis` / `addis` (67 in the cave, 67 in the game) |
| LO16 | 0 | +0x2000 in the low half | `addi` / `addic` / `ori` / a load's displacement (68 / 67) |
| REL24 game -> cave | the branch +0x10000 | +0x2000 | the hooks (39) |
| REL24 cave -> game | the branch -0x10000 | -0x2000 | calls / jumps back into the game (72) |

Anything else fails the export (a word that would need another kind of fix-up). Then the table is checked against the
generators: applied with delta +0x20000 it must give the `L + 0x20000` build word for word, and the full targets
(below) must give the `L + 0x2000` build; every unclassified word must be equal in all four builds. Data words that
look like branches (strings, hashes with opcode 18) are left alone because they don't change.

**Full targets** (for Cemu, which places the cave at any 256-aligned address): every HA16 is paired with the LO16
words that use its register before it is redefined (`ppcflow.decode`), giving the address it builds; a LO16 without a
high half here is known modulo 0x10000, all it needs. A high half shared by low halves in different 256-byte blocks
would break at some Cemu address; none occurs (checked, `multi`).

**Veneers.** From the plugin's memory (under `0x02000000`) or Cemu's (`0x01800000` up) the game's code past
`0x03800000` is out of a branch's reach, so every cave -> game branch is replaced by a branch to a veneer appended to
the cave: `lis rN, t@h / ori rN, rN, t@l / mtctr rN / bctr`. It clobbers rN and ctr, so `ppcflow.dead_at` proves both
dead at the target: every path from there (followed through branches, into the cave's own hooks, with calls ending
the volatile registers and returns ending r0 / r5-r12 / ctr) writes them before reading them, on the patched image.
For a call (`bl`), the registers a callee leaves undefined anyway (r0 / r11 / r12, ctr) must be dead after the call
in the cave. r12 is preferred, r11 next (`0x03127994`, the SETUP hook's return, and `0x02EA8D50` / `0x02EA8D54` read
r12). An address without a free register fails the export. The 41 veneers of run_all's registry (63 for 40 + 8
clones) all found one. `ppcflow.decode` was checked against capstone's operands on 46,000 of the game's instructions
(paired-single opcodes left out: capstone decodes them as VSX).

**Game -> cave branches** become absolute (`ba` / `bla`): the plugin's and Cemu's caves are below `0x02000000`, which
an absolute branch reaches from anywhere. HA16 hooks (`lis` / `addic` pairs, the jump tables' bases) move with the
cave.

### The plugin's placement and file

The plugin puts the cave at `base = L (mod 0x10000)` in its buffer: then delta is a multiple of 0x10000, LO16 words
don't change, ADDR32 += delta, HA16 += delta >> 16, REL24 hooks become absolute. The file (format 1, `aroma/README.md`)
holds the game words (address, original, new at `L`, kind), the cave relocations (offset | kind << 28), the cave as at
`L` with its veneers, the title ids (`0005000010144F00`, `0005000010145000`, `0005000010110E00`), the game version (288)
and a CRC-32. The tool writes one file under each title id's name (`INSTALL_TO_sd/wiiu/sm4shclonetool/`).

The plugin (`ON_APPLICATION_START`, Smash 4 only): reads the file, checks it and the update's version
(`MCP_GetTitleInfo(0005000E-...)`), checks every original word, computes every new word (a hook that can't reach the
cave stops it), zeroes and fills the cave, relocates it, flushes it (DC flush / IC invalidate), then writes the game's
words with `KernelCopyData` (physical addresses from `OSEffectiveToPhysical`; the game's code is read-only to
applications) and flushes each. Nothing of the game is written before every check passes.

Where the cave lives (2.1.1): the plugin's `.bss` (`sCave` in `src/main.c`, `CAVE_KB` 512 KB + 64 KB: the 64 KB to
place it at `L` mod 0x10000; 64-byte aligned). It must be executable, writable (the game writes the cave's run-time
data) and below `0x02000000` (the absolute branches). From Aroma's source (WiiUPluginLoaderBackend
`PluginLinkInformationFactory::load`, WUMSLoader `RelocationUtils` / `defines.h`): the loader allocates a plugin's
`.text` and its `.data` / `.bss` with `new[]` in the loader (a WUMS module, whose default heap WUMSLoader points at its
module heap, `0x00800000`-`0x01000000`), so `.bss` is in the same memory as the plugin's own code: executable as far as
the code is, and below `0x02000000`. The plugin checks the address at run time and refuses past `0x02000000`, but
cannot test the permissions without risking a fault. If that memory turns out not to be writable from the game, the
cave's data part has to move to a writable block (the relocation table already tells data from code: ADDR32 / HA16
targets; not built). Not from `MEMAllocFromDefaultHeap(Ex)` at run time: in a plugin the loader relocates those
imports to the memory mapping module's `MEMAllocFromMappedMemory(Ex)` (`PluginManagement::doRelocation`,
`DefaultPluginHeapMemoryAllocator`), whose heaps are at effective `0x80000000` and up (MemoryMappingModule
`MEMORY_START_BASE`): out of the branches' reach. So the reserve's size is fixed at build time.

1.5 - 2.1 kept the cave in `.text` (`cave.S`: 1 MB + 64 KB of zeros, `.balign 256`). Aroma refused that plugin on a
console ("Failed to load plugin: <path>", reported before 2.1.1): the loader places `.text` in a buffer aligned to 0x40 only
(`HeapMemoryFixedSizePool`, `ROUNDUP(address, 0x40)` after `new[]`) and returns nothing for a section whose
`sh_addralign` that destination does not meet ("Address not aligned"); `.text` asked for 0x100. It was also built with
WUPS 0.9.1, which only loaders from April 2026 (v0.4.0) accept ("... Incompatible version." on any older one).

The plugin's build (2.1.1, `aroma/Makefile`): WUPS 0.8.1 (`wups=0.8.1`: accepted by `PluginMetaInformationFactory`
since 2024-05-05, loader v0.3.3, to the newest), wut / devkitPPC of May 2024 (the `ghcr.io/wiiu-env/devkitppc:20240505`
image), libkernel 20230621, libnotifications 20240426, linked with the C++ driver (libnotifications needs libstdc++).
The build date is pinned to the toolchain's (`SOURCE_DATE_EPOCH` 2024-05-05): loaders since v0.4.0 disable a WUPS
0.7.1 - 0.9.0 plugin whose `buildtimestamp` is on or after 2026-01-25 (`hasPossiblyReentBug`: newlib's reent with the
wut of 2026), which the plugin, built with the 2024 wut, is not. Every loaded section asks for at most 0x40; `.text` is
about 94 KB; imports: `coreinit` and `homebrew_kernel` (`KernelCopyData`) only (the notification module is found with
`OSDynLoad` at run time). `tests/plugin_wps_test.py` checks each of these on the shipped file (run_all runs it).

### Cemu (`cemu_patches`, `cemu_rules`)

`patches.txt` in the Cemuhook format, which Cemu's `ParseCemuhookPatchesTxtInternal` reads (Cemu prefers `patch_*.asm`
files when a pack has any; this pack has none): one group `[Sm4shCloneTool_v288]`, `moduleMatches`, `codeCaveSize`
(informational: Cemu takes the cave's size from its highest cave-relative address), `_cave = 0x00000000`, then one
`0xADDR = .int EXPR` line per word: cave words at their cave-relative offsets (an address up to 8 MB is relative to the
cave in Cemu's `_relocateAddress`), game words at their addresses (inside the module's sections). Expressions use only
`+`, numbers, `_cave` and the functions `ha()` / `lo()` (Cemu's `ExpressionParser` with the patch resolver's function
callback; not the `@ha` suffixes, whose meaning changed in Cemu 2.7). Every word a generator wrote is written (zeros
too: Cemu's cave memory may hold an earlier session's data), padding is not. `rules.txt`: `[Definition]`, the three
title ids, `path = "Super Smash Bros. for Wii U/Mods/Sm4shCloneTool_Clones"`, version 6.

`moduleMatches` is Cemu's module checksum (`RPLModule::patchCRC`, `RPLLoader_BeginCemuhookCRC` in Cemu's rpl.cpp):
CRC-32 over `\x7FRPX`, the section count and the symtab / strtab / shstrtab indices (little-endian ints), then per
section its name offset, type, flags, address, decompressed size and alignment (little-endian words) and its
decompressed data. For the v288 file as Nintendo ships it: `0x63FAA900` (`patchset.V288_CEMU_HASH`); a vanilla input
with another checksum (e.g. a decompressed copy) is listed too.

Cemu's format can express everything the patch needs: words at fixed module addresses, a relocated cave, symbolic
32-bit values and high / low halves of cave addresses. What it can't do is grow the module's sections or keep the cave
at `0x04B78000` (a fixed address outside the module's sections is refused), hence the relocation.

### Tests (`tests/patchset_test.py`, in run_all; `many_clones_test.py`)

- the patch set from the vanilla rpx = the one from the patched rpx (its vanilla view); its game words = the marker's;
- applied at `L` without veneers: the patched rpx's memory image byte for byte (every section, but the marker block);
  the same for 40 fighters + 8 stages (`many_clones_test.py`);
- the plugin file reads back; a damaged one is refused; its cave with the veneered branches made direct = the rpx's;
  every veneer is lis / ori / mtctr / bctr to its target;
- relocated as the plugin places it (`0x00908000`) and as Cemu would (`0x01800100`, evaluated from patches.txt): every
  hook branch absolute to the same offset, and `extras_test.py` (37 checks) and `random_select_test.py` (14) run on the
  relocated image through an overlay (`X.find_marker` / `Rpx` monkeypatched; the extras labels shifted), plus the
  custom-move map `0x02A4D40C` for ids 0-63, all as on the patched rpx;
- the plugin's `patch_core.c` compiled for the PC (`plugin_host.c`, `-Wall -Wextra -Werror`): the same game words (in
  order) and cave bytes as `patchset.apply` for two buffers; it refuses a changed word (rc 6), a damaged file (1),
  another title (3), update v272 (4), a buffer past `0x02000000` (5), writing nothing;
- patches.txt / rules.txt through a strict parser written from Cemu's (`cemu_parse`: groups, `moduleMatches`, symbol
  lines relocated as Cemu does, `.int` with one expression, cave-relative or in-section addresses, no word written
  twice); evaluated at `0x00908000` it equals the plugin's image;
- `ppcflow.decode` against capstone (above).
- run_all: a build with `--exe-output all` (the rpx = build 3's image, three identical patch files that read back, the
  plugin, the Cemu files, the README's three install paths), then `aroma` only (the other outputs removed).

Not covered: the research tests (`kind_expand_test`, `weapon_expand_test`, `base_effects_test`, `stage_slot_test`) on
a relocated image (they read the patched rpx's file; their parts are relocated by the same checked table), and of
course the console and Cemu themselves.

## 1.5.1: builds are all or nothing; Repair package

**The bug.** `Session.build` wrote into the package as it went (`fighter_param.bin` kind, `ui_character_db.bin` id,
`melee.msbt` labels, the other databases, files) and wrote the project file last. A build that raised part way left
those entries while the registry did not list the clone; `fighter.validate` reads the package first, so every later
clone (which takes the next kind / id, the same ones) was refused.

**Transactions** (`sm4shclonetool/rollback.py`). `Session._transaction` wraps the build's writes (and the repair):
- the output folder is mirrored into `.sm4shclonetool_rollback/tree/` with hard links (`os.link`; `copy2` where it
  fails) and a manifest of each file's size / mtime_ns; `state.json` says when the mirror is complete;
- while it runs, `builtins.open` / `io.open` are wrapped: a write-mode open (`w`, `a`, `x`, `+`) of a file inside the
  folder that still has another link is first replaced by its own copy (`copy2` + `os.replace`), so the snapshot's
  inode keeps the old data. `os.replace`, `os.remove`, `shutil.rmtree` only unlink names, and new files have one link.
  (`shutil.copyfile`, `pathlib.write_bytes`, PIL and `wave` all go through `open`; the tool has no `os.open` /
  `mmap` / numpy `tofile` writes);
- on an exception every top-level entry is moved back from the mirror (an entry already moved is skipped, so an
  interrupted restore can run again) and entries the build added are removed; a snapshot file whose size / mtime
  changed (written by something that bypassed `open`) is reported. On success the mirror is deleted;
- `Session.__init__` calls `rollback.recover`: a mirror left by a killed build is restored; a mirror whose state is
  not complete (killed while mirroring, nothing written yet) is just removed.

**Repair** (`Session.repair`, `cli.py repair`, the GUI's "Repair package"). Moves `INSTALL_TO_data*` and
`Sm4shCommand_names.txt` aside, then builds every registered clone again from the data folder in the batches the
project's `builds` list recorded (a fighter placed with `after` / `sort_key` gets its `renumber` shift recomputed
against the database before its batch, as `plan` did; `renumber` is dropped after each batch, as the next build found
the records, so the executable's marker is the same). Then, for each file of the old package: a file the data folder
has (a shared file) keeps the rebuilt version; any other file (a clone's own) is moved back over the rebuilt one, or
kept if the rebuild didn't make it, unless it names a clone the project doesn't list (`_stray_names`: melee.msbt
labels and fighter / stage folders in neither the data folder nor the registry, and their `snd_se_<Cap>` banks'
Cap names), which is dropped. `repair_problems` refuses a data folder that already has kinds >= 0x41 / ids 59-199
(a package installed in it) and lists missing WAVs / fonts / hat folders the records name.

**Tests** (`tests/rollback_test.py`, run by `run_all`): the transaction alone (truncate, `r+`, append, `copyfile`
over, pathlib, rmtree, new folders, `os.replace`; success; killed; killed while restoring; killed while mirroring);
on the fixtures with the game's v288 executable: a fighter build failing after its parameters / labels / portraits /
folder and one failing at the executable leave the package byte for byte as before (and the project file, and the next
kind 0x42 / id 60 free); a build killed with `os._exit` is undone when the project is opened; a package broken the 1.5
way (a failed build without the transaction) is refused with the Repair hint, repaired to exactly the files of the two
good builds (the custom PNG portrait and an edit to a clone's own file kept, the unfinished clone's 8 files dropped),
and then takes the same clone; a repair failing part way leaves the package as it was.

## 1.5.2: switching the executable output; names follow the base picked

**Outputs.** Before, `_build_exe` removed every output not chosen (`shutil.rmtree` of `INSTALL_TO_code` / `_sd` /
`_cemu`), and the GUI's Build always took the clone in the form, so a built project couldn't be written for another
output without adding a clone; with the package's own `INSTALL_TO_code/cross_f.rpx` as the executable read, choosing
the Aroma output deleted that file before reading it (1.5.1's transaction then put it back and the build failed).
Now `Session.outputs()` = the chosen outputs + `present_outputs()` (those the package has); `_build_exe`, `plan`
and `check_package` use it and nothing is removed. `Session.rebuild_outputs()` = `build([], [])` (refused with no
clones or no executable), the GUI's "Rebuild executable outputs" and `cli.py outputs`. The patch made from a patched
rpx is the one made from the game's (`vanilla_view`): the same sites, cave bytes and cave relocations; only the Aroma
file's `meta.source_sha1` (the input file's SHA-1, which the plugin does not read) records which file it came from.

**Names.** `App._pick_fighter` used to set the internal name only when it was empty, so picking another base kept
the first base's names. It now sets the internal name to `_free_name(base)` (`<base>clone`, `clone2`... when a clone
or a planned clone has the name, Cap or UI name; cut to 16 characters) and the Cap name, UI name and title to its
capitalised form.

**Tests.** `tests/outputs_test.py` (run by `run_all`): SD card -> Cemu -> rpx on a built project (the other outputs
kept and the same, the data and the clones untouched, the rpx = one built straight from the game's executable), the
package's own rpx as the executable for the SD output (kept; the patch the same as from the game's), then a clone added
with only the rpx chosen (the rpx, every Aroma file and the Cemu pack made for both clones). `gui_test`: fox, typed
name, then falco / fox (foxclone taken: foxclone2) / metaknight, and the "package has" label.

## 2.0: the importer, article cloning

The importer adds animations (motion kinds), effects, sounds and articles to a fighter, vanilla or a clone; article
cloning is the article part with any owner. Everything is data in the package plus (motions, articles) the executable
patch, through the same generate / patchset path as the clones (rpx, Aroma, Cemu). The registry gets
`imports = {motions: {fighter: [..]}, effects: {fighter: [..]}, sounds: {fighter: [..]}, articles: [..]}` (in the
project and the marker): a rebuild finds every item by name (same motion number, effect id, sound id, article id) and
`exe.generate` makes the tables from it. Without imports the layout and every generator's output are 1.5's.

### Files

```
sm4shclonetool/importer.py   Target (a vanilla fighter or a clone: folder, Cap name, kind), import_motions, copy_set /
                             import_effects, import_sounds (Sm4shCommand's SoundAdder ported: _template, make_entry,
                             bank_build), write_names (Sm4shCommand_names.txt sections), write_aliases, plan / preview /
                             run (the session's entry points)
sm4shclonetool/pac.py        KCAP packs: read / build (the game's packs byte for byte), anim_hash
sm4shclonetool/motion_exe.py the grown motion tables (part "imports")
sm4shclonetool/articles.py   the article records -> weapon_expand spec entries, the files, the vl load / unload hooks
                             (part "article_hooks")
vendor/ptcl.py, vendor/efc.py  (make_vendor.py) the research's ptcl / efc readers and writers
tools/weapon_expand.py       (and its vendored copy) two generic options: a brand-new article's "base" as
                             "<fighter>/<article>" (another fighter's), and the spec's "owners" (vanilla fighters with
                             brand-new articles); without them its output is unchanged
tests/import_test.py, import_exe_test.py, sm4shcommand_test.cs   (below)
```

### Motions: what bounds a motion number (traced on v288)

- Per kind a static descriptor (switch `0x02E43148`, getter `0x02E4313C`) `+4` -> motion info `{main table, count,
  part list, part count, ...}` (Fox `0x1037083C`: 0x2A9 motions, 5 parts; Zero Suit Samus `0x103FDFA4`: 0x25F, 6). The
  main table: `{animation hash, flags}` a motion (hash = `zlib.crc32(.omo name, 0xFFFFFFFF)`, the pack loader's key);
  a part table: a hash a motion (3 rhand, 4 lhand, 5 face, 6 `<name>pt1`, 7 `<name>sw1` / `pt2`; 0 = none).
- **The count is read twice**: `0x02EA9008` (from `0x02EA9064`, the run-time table getter, called once per kind from
  `0x02E12C74` at fighter creation) stores the table at descriptor `+0x1C` and copies vl group 1 (6 bytes a motion:
  byte 1 -> the entry's byte `+4`, byte 0 -> flag `0x80` in `+6`) into the table **in place** for `count` motions; and
  `0x0275BAB0` (the AI's attack_data check, `0x02DFC8C4`) returns it. Those are the only readers of descriptor `+4`
  among the getter's 16 callers.
- **Nothing bounds the number where it is used**: the 28 MotionModule accesses in `0x02C5B000-0x02C66000` read
  `[module + 0x1C] + 8 x motion` and check only `motion == -1` (then a static default entry `0x1049314C`); the script
  lookup `0x02E42518` reads `motion.mtable[motion]` unbounded; MSC / ACMD pass any int. The AI's attack index
  (`0x02DFC8CC`) has 0x611 slots. So a fighter can't play a new motion without the executable: a number past the count
  reads the `.data` after its table (Fox's main table is followed by his first part table). With no executable change
  the only option is to replace an existing motion's animation (its `.omo` under the same name) or its scripts.
- **The patch** (`motion_exe.build`): per fighter with imported motions, in part "imports" (after "extras", sized
  from the registry: 0 without imports): the main table copied (the game's entries; for a clone the base's, as
  kind_expand copies them) plus one entry per motion `{hash, flags}` (flags: the copied motion's static low 24 bits
  without 0x80, else 0: the high byte and 0x80 come from vl group 1 at run time), the part list and each part table
  copied and extended (the imported part's hash or 0), and the motion info's `+0` / `+4` / `+8` changed: in place for a
  vanilla fighter (`.data`; its ADDR32 relocations at `+0` / `+8` moved to dead `.data` words: the old main table's
  first hash and the old part list's first part id, which nothing reads once the motion info moves; an ADDR32 of
  `.rela.data` can't name a word of `.text` like the code-space dummy, the same rule weapon_expand's Kirby header
  follows), in kind_expand's own motion info copy for a clone (`exe.generate`'s `add(..., override=...)`: those three
  words only). The tables are written at run time (`0x02EA9008`, in place): the cave must be writable (as for the
  clones' own tables). In the patchset these are ADDR32 game sites (the plugin and Cemu handle them as the cave's).
- **The files** (`import_motions`): the `.omo` into `main.pac` (sorted by name as the game's packs; `pac.Pac`
  rebuilds the game's 26 packs of the test data byte for byte), part animations into their packs (`<prefix><Tag><code>
  <Name>.omo`, the tag read from the pack's own names), `motion.mtable` + the four scripts (empty or a deep copy of a
  motion's), vl group 1 grown (the vl file's first vector, `0x20` + count + 6 x `{type, byte}` a motion: the rest of the
  file untouched); `index = count + i`, checked against `motion.mtable` on a rebuild.

### Effects

`copy_set` (not ptcl.py's `import_set`, which drops key animations and leaves a child's shaders / textures pointing
into the source file): every emitter with all its shader slots (`Ptcl.shader_slots`: its own and its child's, each
source shader imported once), its shader-parameter range, its key animations (`key_anims` -> `set_key_anims`), its
texture slots and its child's (`CHILD_TEXRES`; each source texture copied once, at its format's alignment), its
primitive mesh; then `new_set`. The `.efc` entry copies the source's flags, model (its folder `model/<name>/` copied
when the target has none) and mesh-switch records. Id = `3 << 24 | kind << 16 | entry`. `Ptcl.validate()` must pass
before writing. A rebuild finds an item by (source file, entry).

### Sounds

`import_sounds` ports SoundAdder.cs: row = the bank's BINF id's soundlabeltable row (none: refused); labels =
row count + k, tone index = the largest tone count of the bank and its costume banks on the row (`snd_<se|vc>_<Cap>
[_common|_ouen]_cNN`) + k, padded with the bank's 12-byte stub; the TONE entry from `_template` (IDSP one-shots, the
tail's loop flag 0; `_Special_L01` first; stereo for stereo) through `make_entry` (MakeEntry: head, name, the 4 bytes
before the block, PACK offset / size, volume, the tail); PACK appended at 0x10; `bank_build` sizes JUNK as
Nus3Bank.Build(alignPack). Audio: `audio.read_wav` (resampled to 48 kHz), trimmed at -45 dBFS, peak -0.5 dBFS,
`audio.idsp_encode` (vendor/dspadpcm.py); an IDSP file as it is. A rebuild re-uses a tone (by bank and name) and leaves
it untouched when its audio, volume and loop flag are the same. Aliases: Sm4shCommand's `Aliases/sounds/<fighter>.txt`
(its WriteFile header, `0x%08X = name`), merged.

### Articles: weapon kinds and their limits (vanilla v288)

- **Weapon kinds**: 0x185 (389, `0x000`-`0x184`): four 389-pointer name tables (root `0x104189DC`, owner `0x10418FF0`,
  name `0x10419604`, folder `0x10419C18`, contiguous, so they move), three static tables (u32 `0x1018A1D4`, u8
  `0x1018A7E8`, u16 flags `0x1018A970`), the u32 / u8 accessors' bound `0x0320E5AC` (`addic r0, r4, -0x185`), 13
  switches `cmplwi k, 0x184` (descriptor getter `0x0320D934`, singleton getter `0x03210C30`, 11 weapon methods), the
  module rows (`0x103464A8`, 0x70 a row, 389 rows, read unbounded at `0x02BCB5C0`). weapon_expand moves / bounds all of
  them to its capacity (`max(0x1C0, 0x185 + every own / imported article, rounded to 0x10)`, at most 0x7FFF).
- **A fighter's article list** (its descriptor `+8` -> `{entries, count}`, 16 bytes an entry `{kind | bit 31 special,
  max count, spawner callback, extra}`): the article id is the position. The ArticleModule (`0x02C02614`) counts the
  entries before the first special one into its holder's `+0x110` and stores one pointer per instance (their max
  counts) from `+0x10` with no bound: **64 instances a fighter** (more overwrite `+0x110` / `+0x114`: a crash at the next
  lookup by id, native-notes "Article instance cap"). The game's lists: at most 34 entries (Kirby), 28 instances
  (Villager); Fox 5 entries / 10 instances, Zero Suit Samus 6 / 7. The tool refuses an import past 64.
- **An imported article** = a brand-new article of weapon_expand (`{"kind", "base", "max"}`): a copy of the source kind
  (descriptor copy: its motion info with the source's entries, `+0x14` sub-articles, `+0x1C`; every switch sends it to
  the source kind's case; its module row is the source's), its own name / folder strings, owner = the owner fighter,
  its list entry = the source's entry (spawner) with its own max. Numbered after every clone's own articles in registry
  order (`articles.spec_entries`): a kind may change when a clone with articles is added later; the article id does not
  (ids are positions, the imported ones after the owner's normal entries in registry order).
  - Owner a clone: in its record's `weapons` (weapon_expand builds its list, kind_expand points its descriptor copy at
    it). Source = an article of the clone's base: the param getters (`+0x18` / `+0x24`) are copied to read the clone's
    own vl slot (kind_expand's array): own params. Source of another fighter: `"base": "<fighter>/<article>"`; its getters
    are not copied (they read that fighter's slot).
  - Owner a vanilla fighter: the spec's `owners` (weapon_expand: a record of the fighter's own kind, `vanilla_owner`);
    its list copied to the cave with the new entries and its descriptor `+8` (`.data`) pointed at it, the ADDR32
    relocation moved to the old list's count; its getters are the source's (the owner's own vl when it is the source).
  - **The vl hooks** (`articles.build_exe`, part "article_hooks", only for an article of another fighter): the first
    word of `fighter_param_vl` load `0x02EA6BC4` (`stwu r1, -0x90(r1)`, only caller `0x02E11C8C`, fighter creation) and
    unload `0x02EA5D64` (`stwu r1, -0x28(r1)`, callers `0x02E1482C`, `0x02EA6B98`) become branches to wrappers that look
    the kind up in a `{owner kind, source kind}` table: load runs the function body (the replayed `stwu`, then the
    function from its second word) for each source, then for the owner (its return value returned); unload for the owner
    first (its value kept), then the sources. The game's reference count (`mgr + 0x1220`) keeps each file loaded once.
    kind_expand's clone load case calls `vl_load(mgr, base)` through the same entry, so a clone owner works the same.
- **The files** (`import_articles`): `model/`, `motion/`, `script/animcmd/weapon/`, `script/msc/` folders of the source
  (each from the package if it has it, else the data folder) copied under the new name (`<name>.mscsb` renamed); the
  scripts' effect ids moved: same bank -> nothing; the owner's bank a copy of the source's (a clone of it with its own
  effects) -> KK only; else `import_effects` of the referenced entries and their new ids. Sound ids: rows the same ->
  nothing; the owner's bank of that kind on rows with the same labels (a clone's copy) -> the row; else the tones
  (`bank.data_of`) copied into the owner's se bank with `import_sounds` (`<tone>_<Cap>_<article>`) and the new ids. An
  owner without an se bank in your files keeps the source's sound ids (logged).
- Sub-articles: an article that makes another (a weapon descriptor's `+0x14` list) keeps the source's kinds for those.
  In the vanilla lists, a fighter's projectiles are their own list entries made by the fighter's code (Zero Suit
  Samus's paralyzer and paralyzer_bullet are articles 0 and 1; no weapon of hers has a `+0x14` list), so copy each one
  you need.

### With 1.5.1 (rollback, repair)

`Session.build` runs `_write` inside 1.5.1's `_transaction`, and the importer (`importer.run`) is part of `_write`: an
import that fails part way leaves the package as it was, like a clone. `repair()`: after the shared files are rebuilt
and the clones' own files kept, `importer.replay` puts the imports back from the old package (`.sm4shclonetool_repair_old`)
before it is deleted: into a clone, its files were kept (only the shared soundlabeltable rows of its imported sounds
are grown again, label by label, checked against the recorded ids); into a vanilla fighter, each motion (its `.omo`,
part animations found by their recorded hashes, its scripts as they are in the package, its vl entry, its flags
source), effect (from the old bank's entry) and sound (its tone's IDSP from the old bank, its volume / loop flag) is
imported again, and every new number / id is compared with the recorded one (a difference is logged and returned in
the summary). Article records are kept (their folders are owner-own files, kept by the repair; their effects and sounds
are in the effect / sound records). import_test checks that a repair of the imported project gives the same package
files and the same executable (its memory image but the marker block; the marker's registry the same but the
`renumber` list 1.5's builds leave in it, which nothing reads).

### Sm4shCommand

How it opens a fighter (read for this): File > Open fighter = a folder, normally `fighter/<name>/script/animcmd/body`:
every `.bin` in it is an ACMD file (SALT `ACMDFile`) and `motion.mtable` beside them (SALT `MTable`), one tree node per
mtable entry then the unlisted scripts (`MainForm.OpenFighter` / `PopulateFighterScripts`); names from `ModAnimNames.txt`
then `AnimNames.txt` next to the exe (`Runtime.LoadAnimNameFile`: a name a line, `0xHASH = label`, `Name ->
folder/File.omo [+ held@Bone]`); the Hitbox Viewer (`FighterAssets.Load`) finds the fighter folder above the scripts,
`model/body/c00` and `motion/body/*.pac`, and maps a script to an animation by the file name's tail after
`[A-Z]NN` (and by the names files' viewer lines); the Sound Effect Viewer (`FighterSounds.Load`) lists the fighter's
banks through `sound/config/soundlabeltable.bin` above it; the effect library (`EffectLibrary`) reads
`effect/<folder>/<folder>.010d0000.efc / .ptcl` (a bank number past its kind list falls back to the fighter's own
folder, as for a clone). The importer's names: the tail of an imported animation's file name is its script name, so the
viewer plays it even without the names file.

### Tests

- `import_exe_test.py PATCHED VANILLA [WORK]` (unicorn, the game's own functions; with WORK also on the patch set applied
  at the Aroma plugin's base and evaluated from the Cemu patches.txt at a Cemu cave base): `0x02EA9064` builds the grown
  table (the old motions as the unpatched game gives them with the same vl group 1, the new ones' hashes / flags / vl
  bytes; only the table, `+0x1C` and the stack written), every other vanilla kind the game's table, `0x0275BAB0`'s count,
  the part tables; each owner's article list (the game's with the new entries at their ids and the source's spawners),
  the weapon descriptor getter (a copy of the source's; game kinds unchanged), the file-name lists `0x030BC8E4` (its own
  name / folder; game kinds unchanged), the vl hooks (the body run for the source(s) and the owner in order, once each,
  the return value, the stack and r14-r31 kept; other kinds only their own).
- `import_test.py WORK PROJECT DATA PATCHED VANILLA [SM4SHCOMMAND_RUN]` (run_all runs it on its project after the other
  checks): a fourth build with 12 imports (motions into vanilla Zero Suit Samus with a hand part animation and into
  zssclone, effects into vanilla Fox and foxclone, a mono WAV, a stereo WAV and an IDSP, articles for vanilla Fox (another
  fighter's: the vl hooks, its effects imported), zssclone (its base's) and vanilla Zero Suit Samus (her own)); the plan
  and its refusals; every round trip and old entry; the new data against the inputs (the .omo bytes, the copied scripts,
  key animations / textures / shaders / names, the decoded audio > 25 dB SNR, the IDSP as given); ids unique; nothing
  else in the package changed; a rebuild changes no byte; the executable valid, `import_exe_test` (patched rpx, Aroma,
  Cemu) and `weapon_expand_test` (repo_test); Sm4shCommand's loaders (`sm4shcommand_test.cs`, compiled against its built
  `SM4SHCommand.exe` / `SALT.dll` with the .NET SDK's csc, run with mono under xvfb-run because its Runtime makes the
  main window) on an installed view (data + package) of each fighter: SALT opens the four files (every script: the
  tool's count) and motion.mtable; each imported motion's mtable entry, scripts, its label and viewer line
  from the names file through `Runtime.LoadAnimNameFile`, the animation `FighterAssets` plays for it and its OMO;
  each imported sound in the Sound Effect Viewer's list by its id, decoded (`Idsp.Decode`) with its samples / channels;
  the aliases file; each imported effect through `EffectLibrary.AssetsFor` (its set name and emitter count). run_all
  finds a built Sm4shCommand in `$SM4SHCOMMAND_RUN` or `WORK/../../sm/run`; without one that part is reported skipped.
- `gui_test.py`: the import tab (a fighter's effect bank listed, the imported items shown).

Run for 2.0 (on the game's v288 executable, after merging 1.5.1 / 1.5.2): run_all 143 checks, 0 failed (import_test's
checks, import_exe_test 72 / 0, weapon_expand_test on build 4 142 ok with only its fireball-specific check failing,
sm4shcommand_test on 4 fighters 24 + 22 + 7 + 2 / 0, rollback_test 27 / 0, outputs_test 11 / 0, patchset_test 30 / 0,
kind_expand_test 171 / 0, extras_test 38 / 0); gui_test (python3.12) 8 ok; package_clean_test 0 hits.

Not covered: the game itself (nothing here ran in Cemu or on a console), a cross-fighter article's native behaviour for
its new owner, the effect memory of a match with imported effects, imported sounds through the game's sound engine.

## 2.1: FBX and COLLADA animations

The importer's motion items take `.fbx` (binary 7.x through `vendor/fbx_bin.py`, ASCII 7.x through the module's own
parser) and `.dae` (COLLADA 1.4) files besides `.omo`, wherever an `.omo` was accepted: the GUI's animation and part
animation fields (file picker: "Animations (OMO, FBX, COLLADA)", each type, all files), `cli.py import / check --motion`
and `importer.import_motions` items. Version 2.1.0.

### Files

```
sm4shclonetool/anim_import.py  the readers (read_fbx, fbx_ascii, read_dae -> a Scene of Nodes: names, parent, rest
                               local, bind world, local(times)), the curves (FbxCurve, DaeCurve), Skeleton (model.vbn +
                               the motion packs' layout), match_bones, fit (the convention), convert (-> Result: main /
                               parts / forced .omo bytes, the float locals, info, summary), _omo (the encoder)
sm4shclonetool/importer.py     skeleton(tgt), motion_data(tgt, item): an item's .omo bytes and part bytes (an .omo as
                               it is; a scene file converted, cached between Check and Build); plan() converts the
                               items too (errors and the conversion's report in the file list)
vendor/omo.py, vendor/fbx_bin.py   (make_vendor.py) clean copies of tools/omo.py and tools/fbx_bin.py (fbx_bin now
                               raises ValueError on a node that ends outside the file, nests deeper than 64 levels or a
                               short array, instead of asserting / looping)
tests/anim_import_test.py      (below; run_all runs it in WORK/anim)
```

### Reading

- FBX: `GlobalSettings` (UpAxis / sign, FrontAxis, UnitScaleFactor, TimeMode / CustomFrameRate), the `Model` property
  template (`Definitions`), each Model's `Lcl Translation / Rotation / Scaling`, `RotationOrder` (0 XYZ ... 5 ZYX,
  6 spheric = XYZ), `PreRotation`, `PostRotation`, `RotationOffset`, `RotationPivot`, `ScalingOffset`, `ScalingPivot`:
  local = T Roff Rp Rpre R Rpost^-1 Rp^-1 Soff Sp S Sp^-1 (the FBX SDK's order; pre / post rotations always applied, as
  Blender's and assimp's importers do; `InheritType` other than 1 is read as 1 and noted). Takes: the
  `AnimationStack`s (by name, any case; the first by default), the curve nodes of the stack's first `AnimationLayer`
  (more layers: noted), linked `OP` to a model's property (assimp's `Lcl Scale` read as `Lcl Scaling`); a curve's
  `KeyTime` (46186158000 a second), `KeyValueFloat`, `KeyAttrFlags` / `KeyAttrDataFloat` / `KeyAttrRefCount`:
  constant (0x02; 0x100 = the next key's value), linear (0x04), cubic (0x08): a Bezier in time from the right slope and
  the next key's left slope (per second) with the weights (`KeyAttrDataFloat[2]`: low / high 16 bits / 9999, when
  0x01000000 / 0x02000000 are set; else 1/3, the Hermite), TCB (0x200) from tension / continuity / bias
  (Kochanek-Bartels); before / after the keys the end values. The span: `LocalStart` / `LocalStop` (else Reference*,
  else the keys). The bind pose: `Pose` "BindPose" `PoseNode` matrices (column-major), used when every matched bone has
  one. FBX 6 and older are refused (no `Objects` / `Connections` scene).
- COLLADA: `asset/up_axis`, `unit/@meter`; the instanced visual scene's nodes (any type; `matrix`, `translate`,
  `rotate`, `scale`, `lookat` in order; `skew` skipped); `library_animations` (nested animations: a parent's id covers its
  children's channels) with `channel/@target` = `node/sid`, `node/sid.X|Y|Z|ANGLE`, `node/sid(i)`, `node/sid(r)(c)`;
  samplers' INPUT / OUTPUT / INTERPOLATION / IN_TANGENT / OUT_TANGENT (BEZIER: 2D control points; HERMITE: tangents / 3;
  1D tangents: at a third of the key gap); a whole-matrix channel is interpolated as translation / scale lerp and a
  rotation slerp between keys (an element lerp would shrink a bone between keys). `library_animation_clips`: a clip's
  instanced animations and its start / end. Skins: `INV_BIND_MATRIX` inverted = a bind pose.
- Malformed files (cut binary records, loops, nesting, short arrays, broken XML, FBX 6, no animation) are refused with a
  message (`AnimError` -> the plan's errors). The files are only read.

### The convention (`fit`)

Model: file world(b) = A * D * game world(b) * D^-1 * K, A = [alpha R_A | t_A] (the scene's axes, the scale of the
armature's ancestors, its placement; alpha < 0: mirrored), D = diag(s, s, s, 1) (positions in file units), K the
bone-axis correction (one rotation for every bone). From the rest pose (each matched bone's world: the static node
transforms chained, or the bind pose; the better fit is used): for each of the 24 axis-aligned rotations K, every bone
gives M_b = W_f(b)_lin K^T R_g(b)^-1 = alpha R_A; alpha_b = cbrt(det M_b); R_A = the rotation nearest the sum of
M_b / alpha_b (again over the bones within max(1 degree, 3 x the median) of it); the score is the median angle between
each M_b / alpha_b and R_A. Then positions: q_b = R_A^T p_f(b) = beta p_g(b) + c, least squares (beta = alpha s: the file
units a game unit; a given scale fixes beta = alpha / scale). Accepted when the median angle <= 0.5 degree, 90% of the
bones within 2 degrees and (no scale given) 90% within 1% of the skeleton's size in position; else refused with the best
fit's numbers. Ties: the game's axes first, then Blender's (K = [[0,1,0],[-1,0,0],[0,0,1]]: file local = K^-1 game
local K, the "game (x, y, z) = file (y, -x, z)" tools/fbx_anim.py found on a real Blender FBX).
Each frame: game world = R_A^T W_f K^T / alpha (rotation / scale), R_A^T (p_f - t_A) / beta (position); the fighter's
bones the file lacks: their parent's world x their VBN rest; game local = parent world^-1 world (the VBN's parents: a
missing bone between two present ones keeps its children's world transforms). Reported: the bone axes, where the game's
+Y / +Z are in the file (up / front), the file's declared up axis and unit, mirrored, the position scale, the rest
error (median / worst angle, worst position, with the bones).

### The split (`Skeleton.parts`, `convert`)

Each motion pack of the fighter (`motion/body/*.pac`, the package's first) gives its most common bone set (by the
`.omo` node hashes, mapped to VBN bones) and its most common `.omo` head (bytes 4-0x0E): main = 26 bones for every
fighter checked (TransN ... ThrowN); lhand / rhand the fingers; `<name>pt1` props; `<name>sw1` / `sw2` swing bones;
Bowser's `koopapt1` toes and tail, `koopapt2` his mouth. A bone goes to the first pack (main first) whose set has it.
Main is always written (its bones the file lacks at the rest pose) plus the bones the file moves that no pack has. A
part is written when the file moves one of its bones (a local matrix element > 1e-4 from the rest) or with
`parts=all` whenever it has them; `forced` keeps every part the file has (what a part-animation field uses). Frames:
`round((stop - start) x 60) + 1` from the take / clip span or the `frames` range (the file's frames / its frame rate;
COLLADA: 60), at most 65535; `ticks=N` divides the file's times by N (assimp's exporters write its ticks as times:
1000 a second from a COLLADA source, the frame rate from an FBX one).

### The .omo encoder (`_omo`)

Per bone position, rotation, scale tracks: constant (pos 0x20, rot 7, scale 0x201: 3 floats) when every frame is within
1e-6, else interpolated (pos 0x08, rot 5, scale 0x081: 6 floats min / range, 3 u16 a frame), the pack's head. Rotation:
x y z of the quaternion with w >= 0; the game rebuilds w = sqrt(1 - x^2 - y^2 - z^2), so plain rounding loses w near a
half turn (7e-3 on a vanilla swing bone at w = 0); the encoder picks, per frame, the floor / ceil combination of the three
u16 whose rebuilt quaternion is nearest (the worst then 9e-5).

### Tests (`tests/anim_import_test.py WORK DATA [VFIGHTER] [VANILLA.rpx] [EXTRA_FIGHTER_DIR ...]`)

- Round trips: each fighter with `model/body/c00/model.vbn` and motion packs in the fixtures (Zero Suit Samus: Attack11,
  Wait1, SpecialHi, with lhand / rhand / szerosuitpt1 / szerosuitsw1), Kirby's copy packs (`motion/foxbody`,
  `motion/szerosuitbody`, his VBN from VFIGHTER) and the extra folders (run_all: `$S4CT_ANIM_FIGHTERS`; run with Bowser
  and Zelda: four and five part packs): the vanilla motion's game locals (each bone from the first pack that animates
  it, the rest pose otherwise) written by the test's own writers (not the tool's code) in 7 forms: COLLADA matrix
  channels (game axes, Y-up, unit 1); COLLADA translate / rotateZ / rotateY / rotateX / scale channels, nested
  animations, BEZIER keys (tangents at thirds), two clips, Blender's bone axes, Z-up in an armature node, unit 0.01 m,
  `*_end` leaves; FBX binary, Blender's axes, Z-up in the root bone, UnitScaleFactor 100, `*_end` leaves; FBX ASCII,
  game axes, positions x100, cubic keys; FBX binary with PreRotation = the rest rotation, PostRotation on every third
  bone, RotationOrder ZXY, rotation pivots (translation compensated), TimeMode 30 fps, two takes, a BindPose; FBX ASCII,
  Blender's axes, Z-up and scale 0.01 in an armature node, positions x100, no property templates; FBX binary, a mirrored
  scene. Each is converted and compared with the vanilla `.omo` files frame by frame: the conversion's float locals
  (every bone a vanilla pack animates: < 1e-4; every bone's world: < 1e-3) and the written `.omo` files (local < 1e-3,
  world < 1e-2: 16-bit steps of each track, added up along a chain), every pack the motion has written or at the rest
  pose, the frame count, the convention reported (bone axes, up, mirrored, position scale).
- assimp (`apt install assimp-utils`, when on the path): for Attack11 of Zero Suit Samus and Bowser, the COLLADA matrix
  file exported by assimp to FBX binary, FBX ASCII and COLLADA, and the Blender-axes binary FBX to COLLADA and FBX binary:
  each imported (with `ticks` = 1000 / 60: assimp's exporters write its ticks as times) and compared as above (the
  conversion's local tolerance 1e-3 for assimp's FBX: single-precision Euler angles).
- Curves: FBX linear / constant / cubic (= the Hermite of the slopes) / weighted (= their Bezier, solved densely) / TCB
  (0, 0, 0 = Catmull-Rom); COLLADA BEZIER control points, STEP, a matrix channel between keys (slerp, no shrinking).
- Edge cases: missing bones (WaistN, LHaveN, RIndex2N: reported held, at the rest pose, WaistN's children's world kept);
  extra bones (reported skipped); a rest pose turned per bone (refused); Kirby's animation onto Zero Suit Samus
  (refused); a frame range (5-15), a frame range in a 30 fps file (its 2-6 = the game's 4-12), takes (unknown refused
  with the list, any case, the first by default), a COLLADA clip's span, a given scale, `parts=all / none`; malformed
  files (refused with a message).
- A build (its own project, the vanilla executable): an FBX (Blender's axes, Z-up, copy Attack11), a COLLADA file
  (TRS channels, Z-up, unit 0.01, loop, frames 2-12) and an `.omo` motion whose `lhand` part is an ASCII FBX, into
  vanilla Zero Suit Samus: the plan lists each conversion (format, convention, frames); a refused file and an unknown
  take are plan errors and a build with one leaves the project untouched; the packs hold the conversion's bytes (main
  and every moved part, their hashes in the records; the FBX part = that file's left-hand bones); the FBX motion equals
  vanilla Attack11; the log has each report; the inputs and the data folder unchanged and no temporary file left; the
  executable's marker has the motions with their part hashes, `import_exe_test` on it; a rebuild changes nothing;
  Sm4shCommand's loaders (`sm4shcommand_test.cs`) on the installed view.
- No real FBX / COLLADA export of a fighter (Blender, Maya, 3ds Max) was available here: the files are the tests'
  writers' and assimp's. The Blender convention is the one tools/fbx_anim.py found on a real Blender FBX of Bowser's
  Attack11 (matching vanilla to 0.003); that file was not available to run through this importer.

Run for 2.1 (the game's v288 executable; `S4CT_ANIM_FIGHTERS` = vanilla Bowser and Zelda folders; assimp 5.3.1 from
apt): run_all 259 checks, 0 failed (anim_import_test 116 of them: 5 fighters / 7 motions round-tripped in 7 forms each,
10 assimp files, curves, edge cases, the build: its `import_exe_test` 6 / 0 and Sm4shCommand opening the FBX / COLLADA
imports 25 / 0; the rest as 2.0: import_exe_test 72 / 0, sm4shcommand_test 24 + 22 + 7 + 2 / 0, kind_expand_test
171 / 0, extras_test 38 / 0, patchset_test 30 / 0, rollback_test 27 / 0, outputs_test 11 / 0, weapon_expand_test on
build 4 142 ok with only its fireball-specific check failing); gui_test (python3.12) 9 ok (the animation file picker:
.omo / .fbx / .dae listed, a .txt and a .vbn beside them not); package_clean_test 0 hits; make_package --check-exe ok
(the vendored omo / fbx_bin and anim_import load from the package alone; a binary FBX converted with `python -I`).
Precision: the conversion matches vanilla to 1e-8 - 3e-5 (local matrix elements; FBX keys are single precision), the
written .omo files to 5e-4 local / 5e-3 world (the format's 16-bit steps).

Not covered: the game (nothing ran in Cemu or on a console); a real Blender / Maya / 3ds Max export; FBX cubic slopes and
weights against the FBX SDK's own evaluation (slopes per second, the weights' 16-bit packing and the TCB formula are
taken from the SDK's documented key attributes, not checked against files the SDK wrote); InheritType 0 / 2 (read as 1);
COLLADA `skew`, `instance_node` and `library_nodes` skeletons; non-uniform per-bone axis corrections (a file whose bones
were re-oriented one by one, e.g. Blender's "automatic bone orientation" on import, is refused).

## 2.1.1: the Aroma plugin, fixed for Aroma's plugin loader

A console with Aroma refused 1.5 - 2.1's `sm4shclonetool.wps` ("Failed to load plugin: <path>", no "Incompatible
version"): its `.text` asked for 0x100 alignment (the cave's `.balign 256` in `cave.S`) and the plugin loader's buffers
are aligned to 0x40 only. 2.1.1: the cave is a `.bss` reserve (512 KB + 64 KB), nothing asks for more than 0x40, `.text`
is about 94 KB, and the plugin is built with WUPS 0.8.1 (every loader since May 2024) and a May 2024 build date (the
newest loaders' "reent bug" rule). Details and the sources each reason comes from: "The plugin's placement and file"
above, and `aroma/README.md` ("Which Aroma", "When Aroma does not load it", "Where the cave lives"). The tool warns
when a project's cave passes the plugin's reserve (`patchset.AROMA_CAVE_KB`); `tests/plugin_wps_test.py` checks the
shipped `.wps`: meta (`wups`, `name`, `version` = the tool's), every loaded section's alignment, `.text` size, the
cave reserve, the imports' modules, the build date.

## For Sm4shEasyStageEditor (no new clone-tool version)

Sm4shEasyStageEditor (`tools/sm4sheasystageeditor/`, `docs/sm4sheasystageeditor.md`) runs on this tool's core. Two additions, no
change to what a build writes: `Session.build(..., then=callback)` runs the callback inside the build's transaction once
the package is written (the editor writes its edited stage folder there: a new stage clone and its folder are one
all-or-nothing step), and `make_vendor.py` also vendors `lvd`, `nud`, `xmb` and `mta` (the stage formats the editor
reads). The editor's package includes this tool's `sm4shclonetool/`, `vendor/` and Aroma plugin as `clonetool/`.

## 2.2: master executable and patch packs (merging, phases 0 and 1)

Every tool that touches the executable is to let its user set a **master executable** and put other people's patches
onto it without overwriting their data, in a priority order the user sets, whatever the patch method (patched rpx, SD
patch, Cemu graphic pack, Aroma `.patch` file). 2.2 builds the first two phases of that: the master scan (read only,
any form) and patch packs merged onto a vanilla master, with the registry carried in every output; and the groundwork
for the shared standard (fixed reserved areas, the hook dispatcher). Sm4shEasyStageEditor has it through the shared
core (it builds through `Session`).

### Files

| file | what |
|---|---|
| `masterscan.py` | the master scan: `scan(master, patches, vanilla)` -> a report dict, `text(report)`, `summary(report)` |
| `sitecat.py` | the site catalogue: every game word the generators can write, with its part and shape (A-H) |
| `cemupack.py` | Cemu graphic packs as input: `rules.txt`, Cemuhook `patches.txt` evaluated at a cave base, the 2.2 json |
| `pack.py` | patch packs (`.s4pack`): `export(session, path)`, `read(path)`, `extract`, `text`; `rebuild` (the records alone) |
| `merge.py` | `plan(session, metas)`, `merge(session, paths)`: ids, refusals, the replay, own files 3-way, shared edits |
| `areas.py` | the shared standard 1: the reserved areas per route, the hub, the dispatcher's format (constants and readers) |
| `patchset.py` | (changed) the format-1 meta and the Cemu pack carry the registry; `read_plugin` takes any link base |
| `session.py` | (changed) `_build_batches` (repair / export / merge), `data_roots`; `renumber` out before the exe is built |
| `importer.py` | (changed) `replay(..., reset=False)`: a merge's per-pack replay adds to the registry |
| `tests/masterscan_test.py`, `tests/merge_test.py` | run by `run_all.py` (below) |

### Phase 0: the master scan (`masterscan.py`, `cli.py inspect-master`, the window's "Master & packs" tab)

The master in any form: an rpx (vanilla, this tool's, another tool's), or a vanilla rpx with an Aroma `.patch`, an SD
folder (`INSTALL_TO_sd/` or an SD root: `wiiu/sm4shclonetool/*.patch`, the three title files compared) or Cemu pack(s)
(a pack folder, a `graphicPacks` folder or `INSTALL_TO_cemu/`: every folder with a `rules.txt` under it) applied over
it. The patches are applied in memory: the `.patch` with its cave at its own link base (delta 0: its words read as the
patched rpx's), a Cemu group's cave at 0x01800000 (Cemu's code cave area, where its `ba` hooks reach), the next groups
after it 64 KB apart.

The vanilla reference: the file given (`--vanilla`; it must inspect as vanilla), else the master's own vanilla view
when this tool patched it (the marker's originals), else the master itself when it is vanilla; another tool's
executable needs `--vanilla`.

The report:
- **changed words** per loaded section (a 4 KB block compare, then words), and the `.text` ones classified: a branch
  into the game / into new code (past the game's `.text`, or below 0x02000000: a cave of the emulator / plugin), the same
  instruction with another immediate, a `lis` into new code, other; changed relocation entries; `.text` end and text
  region against the game's;
- **code areas**: nonzero words past the game's code (the grown `.text`, the patches' caves), by 64 KB block, each with
  the standard area it falls in (`areas.area_of`);
- **this tool's sites** (`sitecat.build`): for every catalogued word the master doesn't hold the game's word at, how
  (`b` / `bl` / `ba` / a far jump with its target, an immediate's value, changed) and whether it has this tool's shape
  there; per part, taken of total;
- **known expansions decoded** from the master's words (the generators' own sites): fighter kinds (the count from the
  first `count` immediate, the capacity from a `cap` one, the character rows from `CHR_COUNT_SITE`, the lower-name table
  from its reader pair and the added kinds' names from it, the save-record range from the far jump's target block),
  weapon kinds (the capacity from `BOUND`; the used ones from the owner table, found through the vanilla relocations to
  the game's owner table), stage kinds and cosmetic rows (`GROUPS['kinds'][0]`, `GROUPS['names'][1]`, the kind table's
  reader), the vanilla fighters' motion tables (motion info +0 / +4 changed); each with its next free id;
- **registries found**: the rpx marker, a 2.2 `.patch`'s meta, a 2.2 Cemu pack's `sm4shclonetool_pack.json`; a `.patch`
  made before 2.2 is noted (its clones known by name only).

The catalogue is made by the generators themselves: `exe.generate` on the vanilla view with a sample registry that
uses every part (two fighter clones, one with an article and custom moves, Kirby's copy with its own hat / motions /
scripts / voice bank, a stage clone, a cross-fighter article for a vanilla fighter: the vl hooks); every word written
outside the tool's space is a site (`generate` now records the part that wrote each word, `owners`, without changing
what it writes); the motion infos of the vanilla fighters (+0 / +4 / +8) are added per kind. Shapes: A branch hook,
B call hook, C call redirect (the game's word is a call too), D far jump (4 words), E immediate, F table pointer, G
block, H data. On v288: 614 words (A 18, B 8, C 13, D 14 + 42 tail words, E 212, F 112, G 29, H 166), 53 hooks. Cached
per memory image (about 6 s to make).

Measured [V]:
- vanilla v288: nothing (0 changed words, 0 hooks, no registry);
- every output route of a tool project (the patched rpx; vanilla + `INSTALL_TO_sd`; vanilla + one `.patch`; vanilla +
  `INSTALL_TO_cemu`): the same expansion decoded (kinds, next character id, stage kinds, next cosmetic id, the weapon
  kinds used = the registry's), the same hook sites, the registry found (`tests/masterscan_test.py`);
- a synthetic master (vanilla + `b` / `bl` at 5 catalogued sites, a bumped count, code past the game's): exactly those;
- a modified executable another tool made (repository test data, not shipped): 1765 changed words (314 branches, 175
  into new code), `.text` to 0x04BE2000, 240 relocations changed, code in all eight 64 KB blocks from 0x04B78000;
  kinds 0x48 of capacity 0x60 (next character id 66, save records for ids 59-65), weapon capacity 0x1C0 (28 used, next
  0x1A1), stage kinds 0x96 (11 stages added, next cosmetic 0x43); 38 of the 53 hooks taken: all the kind expansion's,
  the weapons', the base effects', the customs', the stage slots' and 8 of clone_extras' 15 (SETUP, FS, GRANT, RES x3,
  BODY, HAT), none of the random select's or the article vl hooks; no registry. These are the merge design's numbers.

### Patch packs (`pack.py`, `cli.py export-pack` / `packinfo`, the tab's "Export pack...")

A pack is a zip: `pack.json`, `files/<top>/<rel>` (package files: the clones' own files, the shared files edited by
hand, and the files of vanilla fighters that imports went into: the merge imports again from them), `base/<top>/<rel>`
(for each edited own file and each hand-edited shared file: the file as the records alone make it, the 3-way base),
`inputs/<n>/` (the files the records name by path: WAVs, fonts, a Kirby hat folder) and `raw/` (raw executable
segments: none yet, the format has the `raw` list for them). `pack.json` (format 1): `kind`, `tool`, `title`,
`creator`, `created`, `game`, `built_against` (`patchset.master_info`: the image digest of the vanilla view, v288 or
not, the input file's SHA-1 and state), `registry` (ids as authored), `builds`, `placement`, `ids` (kinds, character
ids, cosmetics, stage kinds, weapon kinds, imported motions / effects / sounds / articles, its own banks' BINF ids and
soundlabeltable rows, the texture ids of its `.nut` files), `fixed_ids` (false: decision 3's "fixed ids requested",
not used yet), `files` (role `own` / `shared_edit` / `replay`, SHA-1, size, `edited`, `base_sha1`, `kind` of merge for
a shared edit: `param`, `msbt`, `acmd`, `bytes`), `deleted` (own files the records make that the package doesn't
have), `inputs`, `raw`, `notes`. Zip entries carry a fixed date.

The export **rebuilds the project's records alone** into a temporary folder (`pack.rebuild`: Session's batches from
the data folder as a repair does, the imports replayed from the package, those into its clones too:
`importer.replay(..., clones=True)`) and compares the package with it file by
file: an own file equal to the rebuild's is the tool's (`edited` false: a merge makes it again at the new ids); one
that differs is its creator's (portraits from PNGs, voices replaced, files edited in Sm4shCommand, imported articles'
folders: the rebuild doesn't replay articles); a shared file that differs is a hand edit. The same rebuild gives the
**placement**: for each fighter with sort keys, the character-select entry whose first key was its own minus one
before its batch was built (`{"after": id or clone name}`), else `{"sort_key": n}`; a merge places it the same way in
the merged character select (the keys a build gives depend on what is already there).

`pack.read` checks `kind` and `format` (a newer format is refused: "update Sm4shCloneTool"), defaults every optional
part (an older or partial pack reads), refuses a pack whose listed files are missing ("damaged") and, for now, a pack
with raw segments (Phase 2).

### Phase 1: the merge on a vanilla master (`merge.py`, `cli.py merge`, the tab's "Merge")

Priority: the project's own clones first, then the packs in the order given. `plan`:
- refuses a foreign master (an executable another tool modified: Phase 3), a pack whose ids aren't 0x41... / 59... /
  0x38... in order (made on another master), a data folder with a package installed;
- refuses a taken name: a fighter's internal / Cap / UI name or a stage name the game, the project or a higher pack has,
  and an import into a vanilla fighter (motion name, sound bank + name, article name) a higher pack also makes, each
  with a free name suggested (`_free_name`: base + 2, 3...) to rename in that pack's project;
- shifts each pack's ids as blocks after the ones before it (kinds, character ids, cosmetic ids, stage kinds `0x80 +
  2i`), in the pack's own order; `source_kind` of a clone of the pack's own clone follows; weapon kinds are re-derived
  (`exe.weapon_kinds` over the union, as every build does);
- checks the limits on the union (141 fighters, 0xC7 cosmetics, the CSS layout's capacity, 48 stages a page).

`merge` runs in the session's transaction:
1. the packs are unzipped into `OUT/.sm4shclonetool_merge/` (inside the snapshot), the project's own package moved to
   `.sm4shclonetool_merge_old/`, and each pack's inputs put back where the records name them (kept where the same file
   is; else under `OUT/merged_inputs/<pack>/`, the records' paths rewritten);
2. the project's own batches are rebuilt from the data folder (recorded sort keys), its own files put back, its
   imports replayed (a repair);
3. per pack, in order: its batches rebuilt (`Session._build_batches` with its placement: the sort keys computed against
   the package before each batch, as the build that placed them did); the maps read off the rebuild: its own banks'
   new BINF ids (the rebuilt banks) and soundlabeltable rows (`row_of`); its article ids moved after the owner's
   articles of the packs before it; its imports
   replayed from its own copies (`importer.replay(..., reset=False, clones=True)`: its imports into vanilla fighters
   and into its clones made again, numbered after what is there; an effect a pack before it imported from the same
   source entry is shared, not imported twice, as a sequential build does; the authored -> new ids read back: motions
   and sounds by name, effects by source entry); then its own files: one the tool made is
   left as rebuilt; one its creator edited gets its ids moved (texture ids in the clone's character-id block
   `0x28010000 + 0x100 (id - 59)` or the stage's cosmetic block `0x2800FF00 + 0x10 (cos - 0x38)`; ACMD effect ids by
   kind and exactly for the vanilla imports' effects, sound ids by row and exactly; a bank's BINF id) and is merged
   3-way against its base (the creator's bytes where they differ from the authored rebuild, the merged rebuild's
   elsewhere: same size) or, with no base or another size, taken as the creator made it; files the creator deleted are
   deleted;
4. the packs' hand edits to shared files, in priority order, 3-way onto the merged file: per parameter entry field
   (`s4param`; an entry found by its key moved through the file's id space: kind for `fighter_param*`, the AI and
   simple / audience tables, character id for the ui databases, cosmetic for the stage databases; a vanilla entry by its
   place), per msbt label, per ACMD script, else per byte (same size only); a unit two packs edit differently is a
   conflict: refused, or with "the higher pack wins" (`--prefer-higher`) the first one's kept and reported;
5. the project file gets the packs' builds after its own (tagged with the pack), `packs` (name, tool, maps) and the
   executable outputs are made once over the union (`_finish`: every output the package has or is asked for);
   `merge_report.txt` / `.json` list every map, the own files' fate, the hand edits, and what isn't rewritten (MSC
   and CPU AI constants).

Two details made "a merge = a sequential build" exact: the build used to record each fighter's transient `renumber`
(the ids its placement shifted) in the executable's marker and the patch files' meta, a replay didn't: `_finish` now
drops it before the executable is built (no word of the patch changes; the marker's JSON of a placed clone does); and
the merge replays per pack (its clones, then its imports), as a sequential build of the packs does: the
soundlabeltable's label area and the names file depend on that order. Within one pack, its imports are replayed after
all its clones (a repair's order): a pack whose project imported before a later clone's build merges in that order.
The imports into a pack's clones are made again (not carried as the creator's files): a clone of a vanilla fighter
built after another pack imported into that fighter inherits that import (its bank has the extra tone, its effect
bank the extra entry), so its own imports come after it, as in a sequential build.

**Tested** (`tests/merge_test.py`, in run_all): project A (fox -> foxclone placed after Fox, a PNG portrait, a stage;
then a motion and a sound into vanilla Zero Suit Samus, an effect and an article into vanilla Fox) and project B
(szerosuit -> zssclone placed after Fox, a page-2 stage; then a motion and a sound into vanilla Zero Suit Samus, an
effect and an article into vanilla Fox, a sound and an effect into its own clone), B built by the previous release
(2.1.1's package, when found: a project of an older version exported by this one); both exported, merged into an empty
project in both orders: each equals the project that built both sets in that order with the command line, byte for
byte (every file of `INSTALL_TO_data*`, `Sm4shCommand_names.txt`, the aliases, the patched rpx, the three `.patch`
files, the Cemu pack with its json) and the registries are equal; B merged into project A itself is the same; the
`.patch` meta and the Cemu json carry the registry; a pack whose names are taken is refused with nothing written; a
merge that fails after the data replay, and one that fails at the executable, leave the project byte for byte as it
was; a damaged pack is refused.

### The registry in the outputs (decision 4)

From 2.2 the SD / Aroma patch file's format-1 meta (zlib JSON the plugin skips: `patch_core.c` reads `nmeta` and steps
over it, `o += nmeta + pad`) has `registry` (the whole registry, ids as built, data-only imports included), `master`
(`patchset.master_info`) and `standard` (`{version 1, area 1}`); the Cemu pack gets `sm4shclonetool_pack.json` beside
`rules.txt` (the same, plus its `moduleMatches`). Cemu reads a pack's `rules.txt`, its `patch_*.asm` files or else
`patches.txt` only (Cemu's `GraphicPack2Patches.cpp`, `LoadPatchFiles`): the json is never read by it. The plugin's C
code is unchanged; `tests/patchset_test.py` runs it (`plugin_host.c`) on the new files. The Aroma `.wps`'s code is
unchanged: its meta's `version=` string is the tool's (`plugin_wps_test.py` checks it), so 2.2.0's `.wps` is 2.1.1's
build with that string (same length) set to `v2.2.0` and the section's CRC updated; every other guard holds (wups 0.8.1,
loaded sections aligned to at most 0x40, the build date pinned to May 2024, the cave reserve, the imports).

### The shared standard (decisions 1 and 2: groundwork, `areas.py`)

**Reserved areas.** Each tool writes only inside its own area of the code space:

| id | owner | patched rpx / SD (absolute) | Aroma (one cave, `AROMA_ORDER`) | Cemu (one group each) |
|---|---|---|---|---|
| 1 | Sm4shCloneTool | `0x04B78000`, 2 MB (its code space: marker, parts) | first, from the link base | `Sm4shCloneTool_v288`, `_cave` |
| 2 | Sm4shEasyStageEditor | `0x04D78000`, 256 KB | next, 64 KB-aligned | `Sm4shEasyStageEditor_v288`, `_cave_sse` |
| 3 | spare | `0x04DB8000`, 128 KB | next | `S4Spare3_v288`, `_cave_spare3` |
| 4 | spare | `0x04DD8000`, 128 KB | next | `S4Spare4_v288`, `_cave_spare4` |
| 0 | master (its own changes, carried patches) | `0x04DF8000`, 512 KB | last | `S4Master_v288`, `_cave_master` |
| hub | the dispatchers | `0x04B811E0`, 3616 bytes, inside area 1 | inside area 1 | inside `_cave` (`+0x91E0`) |

The areas tile `0x04B78000-0x04E78000`, the 3 MB Sm4shCloneTool's space could grow to before 2.2: `exe.MAX_SPACE` is
now area 1's 2 MB (no project came near it: about 10 KB a fighter, 141 fighters at most), so nothing Sm4shCloneTool
writes moved or changed. In the Aroma cave each area starts 64 KB-aligned from the link base, so one delta relocates
them all and every LO16 word stays valid, and is sized to its need (`aroma_layout` refuses a set that passes the
plugin's `CAVE_KB`); an empty area takes no room. The hub is the hole between area 1's random-select part (`0x8000`)
and its weapons part (`0xA000`) past the file's last import-call target (`0x04B811D0`), which no part writes (the
catalogue test checks it). It is where dispatchers go because of the branch reach: a game hook is a relative `b` /
`bl` (32 MB); the lowest catalogued one is `0x02BCB5C0` (a weapons call hook), so only `0x04B78000-0x04BCB5C0` is in
every hook's reach. Areas 2-4 and 0 are out of the lowest hooks' reach; a handler there is reached from a hub slot
(`b handler` reaches the whole 3 MB window).

**The dispatcher** (`DISPATCH_*`, `dispatch_header`, `read_dispatch`). At a hook site H the first tool installs, in
the hub, a 0x80-byte block: an 8-word header before the entry E (`'S4DP'`, version 1 << 16 | call flag, H, the word H
held before, pre / post slot counts, the owner table's offset from E, 0, the CRC-32 of the 7 words), then at E 4 pre
slots, the displaced word relocated to run there, 4 post slots, the exit (`b H+4` for a branch hook; `blr` for a call
hook, entered by `bl E` so LR = H+4 throughout), the owner table (area id << 24 | the tool's tag, 0 free) and room for
a 4-word veneer when the displaced word is a branch out of the hub's reach. A slot is `nop` or `b handler`; a handler
is entered by `b` with the hooked code's registers and leaves with `b slot+4`, keeping every register its hook's
contract doesn't name; pre handlers run before the displaced word, post handlers after. Every Sm4shCloneTool hook
dispatches on its own kinds / ids and passes the others through, so its handlers commute with another tool's; the
order matters only for register-level dependencies (GRANT's `mr r28, r6`: a pre variant maps r6). Chaining stays the
fallback for a master made before the standard: the dispatcher's displaced word is then the master's own hook word,
relocated. Far-jump sites (shape D, 4 words) are not dispatched in standard 1 (Phase 3 decides: a far jump into a
dispatcher, or chaining).

### Also fixed in 2.2

- A fighter clone of a vanilla fighter that something had been imported into (a motion, an effect, a sound: the
  package holds a few of that fighter's files) was copied from the package's few files only, not the whole folder
  (`R.first` picked the package's partial folder): the clone had no model, effects, MSC... `fighter.build` now copies
  the installed view of the base (the data folder's folder with the package's files over it; `_installed_view`, links
  where the drive has them). Found by the merge test (a pack's clone built after another pack's imports).
- A placed fighter's `renumber` is no longer recorded in the executable's marker / the patch files' meta (above).

### What Phases 2-4 need (not built)

- **Phase 2, binary inputs and outputs**: segments from a `.patch` (format 1 relocations; `read_plugin` already takes
  any link base) and from Cemu packs (`cemupack`: add labels and Cemu's own `patch_*.asm` format; classify relocatable
  words by evaluating at two cave bases, `patchset._classify`'s rules); the 3-way word check (expected = the author's
  master, `built_against`); segments placed in all three outputs (rpx: after the tool's areas at their link residue;
  Aroma: in area 0 of the one cave; Cemu: their own groups); a `.patch` / Cemu pack with a 2.2 registry read as a
  semantic pack (its data files still needed: the registry alone can't make the clones' files); `pack.read` accepting
  `raw`.
- **Phase 3, a foreign master**: `Slots` (the first free ids from the scan's decode instead of 0x41 / 59 / 0x38 / 0x80 /
  0x185) through `fighter.next_slots`, `stage.next_slots`, `exe.kind_spec`, `kind_expand.OLD_N` / `FIRST_UI`,
  `stage_slot_cave.KIND_COUNT`, `weapon_expand.OLD_N`; every generator's site checks fed an expected-word map (the
  master's words) instead of the vanilla text; the hooks the master took: the dispatcher installed in the hub with the
  master's word as the displaced one (decision 2's fallback), or chained (pre / post variants per hook, the master's
  exit spliced for a post chain); filling the master's spare capacity (kinds: 24 left in the example; weapons) instead
  of re-laying out its tables, moving the tables it sized exactly (the character-name table, the stage-kind / cosmetic
  tables, the save-record range) after checking no other reader of the old address; the tool's base after the master's
  code where the master uses area 1 (the example does: 0x04B78000-0x04BE0C0C), with the hub then moved into reach.
- **Phase 4**: Cemu's `settings.xml` (which packs are enabled, a replace-packs report), an optional Aroma format 2
  (relocations with full targets, a segments table; a plugin rebuild), the master / packs panel shown by
  Sm4shEasyStageEditor too, fixed ids (reserved ranges with hidden placeholder entries) for creators who ask.

### Not verified

- Nothing of 2.2 ran in a game, Cemu or on a console (the outputs are byte for byte the ones a sequential build makes,
  which are tested as before).
- The 3-way merge of hand edits is tested on the units' logic only through the merge test's clean packs (no shared
  edits there); a pack with real parameter / msbt / script edits wasn't merged in a test.
- ACMD references to a moved article id, and MSC / CPU AI constants naming a moved kind, motion, article or sound, are
  not rewritten (listed in the report).
- A pack whose project imported into a vanilla fighter before a later clone's build merges in the repair's order (its
  clones first), which can differ from its own build's soundlabeltable layout.
- Cemu resolving a symbol across groups of one pack (the hub's `_cave` from another area's group) is from a comment in
  Cemu's source, not tried.

## 2.5: stage motion

`sm4shclonetool/stage_motion.py` (its docstring has the research): a call hook on StageBaseCafe's update
(`0x02D1CFDC`, `bl 0x031415C8` -> `bl motion`; StageBaseEnd's update calls the same function), the code in the code
space's `stage_motion` part (`exe.layout`: after `article_hooks`, before `kinds`, 0x400 bytes, empty without stage
clones so a registry without them lays out as 2.4). For the tool's stage kinds (0x80 .. 0x80 + 2n - 1) it walks the
link manager (`stage +0x1C8`, its links at `+4 / +8`), and for a link with grounds (`0x0315C7A4`) named after a model of
the stage (`0x03141D2C`) with a skeleton instance (`model +0xF4`) and the link's joint (`+0xA0`, -1 = 0) in range
(`0x0330A300`), it reads the joint's world matrix (`0x0330A380`) and moves the grounds with `0x0315F0A0(grounds, &(m03,
m13), &(|col0|, |col1|), atan2(m10, m00))` (sqrt `0x04ADEAB8`, atan2 `0x04ADF57C`): the game's joint-follow object
`0x0312CD5C` without its change cache (`0x02D59E40` skips equal values itself). No absolute game address, no data: it
classifies as every other part (cave -> game calls through veneers on Aroma, expressions on Cemu); the hook is a B shape
(call hook) in the site catalogue; FunctionPatcher's r11 / ctr are dead at it (the update writes both before reading).

Research notes: rigged lvd grounds get pivot = position = start at load (`0x03143078` / `0x03143090`), so their offsets
are the lvd's relative points and a later position / rotation / scale places them at pos + R S p (`0x02D5D964`,
`0x02D5CE2C`); no direct call path from StageBaseCafe's or Kongo Jungle 64's vtable functions reaches a ground mover
(`0x0315EF88`, `0x0315F0A0`, `0x02D59E40`) but the load (a 6-deep static call graph; virtual calls not followed), so
how vanilla Kongo Jungle 64 moves its platforms was not found. `tests/stage_motion_test.py` runs it all in unicorn
(the ground manager's environment as docs/runtime-collision.md's tests set it up; the ground's just-on flags `+0x77` /
`+0x78`, which make a move teleport, cleared as the next frame's object pass / manager update do).


## 2.6: stage gimmicks

`sm4shclonetool/stage_gimmicks.py` (its docstring has the research; the whole trace is docs/sm4sheasystageeditor.md
"Gimmicks in game (1.7)"): the stage file's ladders, springs and water made in game with the game's own gimmick objects,
and spikes / lava / frostbite floors hurting with the attack the file sets, on the tool's stage clones (kinds 0x80 ..
0x80 + 2n - 1; vanilla stages run every hooked word as before).

- **Two branch hooks** (shape A; both above `areas.LOWEST_HOOK`): `0x0314279C` (`lwz r0, 0x35C(r12)` in `0x03142764`,
  the fighter's floor call's dispatch to the class's spikes / lava / frostbite answer) -> `floor`; `0x02D1CF64` (`lmw
  r26, 0x240(r1)`, the generic setup `0x02D1C65C`'s epilogue, every path's) -> `setup`. FunctionPatcher's r11 / ctr
  are written before they are read on every path from both (the meta's liveness proof: 13 hooks for a stage-only
  registry, all proven). Neither displaced word holds an address (nothing for a console's loader to relocate).
- **floor**: for a stage clone, the stage's lvd general points (the records `stage +0x1D4`, `0x0314C5B8` /
  `0x0314C5F0`, the document's `+0x74` / `+0x78`) are searched for `_tag_DMG000k` (k = the type: x damage, y angle, z
  growth) and `_tag_DMK000k` (x base, y set knockback, z effect); with the first, the attack is StageBase's own fill
  (`0x0314C218`) with those values and 1 goes back after the call (`0x031427C0`); without it, the class's answer.
- **setup**: for a stage clone, every general rectangle (`+0x6C` / `+0x70`, type 3) tagged `_tag_LDR` -> GconEventLadder
  (`0x02A878D4`, data vtable `+0x94`, place `0x02A87C2C`, `0x03133DAC`, `0x03133E4C`), `_tag_SPR` -> GconEventSpring
  (`0x0312B814`, data `+0x94` with the size, place `0x0312BACC` with 0.0, power `+0xAC` from the general point with the
  same tag, `0x03133E4C`), `_tag_WTR` -> GconArea (`0x031280C0`) with Delfino Plaza's water data (`0x0312893C`), its
  place (`+0x8C`), `0x03133E4C`. Calls below 0x03000000 (the ladder's two) go through ctr (`lis / addi / mtctr / bctrl`,
  declared game addresses: relocated on a console like 2.4's other declared ones), the rest are `bl`.
- The part: `stage_gimmicks` in `exe.layout` (after `stage_motion`, 0x800 bytes, the code about 0x610), empty without
  stage clones, so a registry without them lays out as 2.5's; with them the `kinds` part starts 0x800 later than 2.5's
  (its words move with it: the word diff below). No state, no data: the game owns the objects (deleted with the stage).
- **Tests**: `tests/stage_gimmicks_test.py PATCHED.rpx` (run_all on build 3; patchset_test on every relocated image:
  the plugin through FunctionPatcher, a console's loader at 0x0C000000 with the data at 0x10000000 / 0x11004000, Cemu's
  0x01800100): 28 checks: the hooks, the part's room (in area 1, clear of the hub and the other parts), the floors
  (spikes / lava / frostbite / hurt, vanilla kinds, kinds past the tool's, a second lvd file), the setup (ladder, two
  springs, water; their objects, data, places, power, areas read back with the game's own getters `0x0313709C` /
  `0x03137064`; nothing for vanilla kinds, other tags, points / circles so tagged, a stage without lvd files). The
  machine is stage_motion_test's plus a stand-in battle object world (`0x02BF1E6C`, `0x0312E850`, `0x02BF21FC`,
  `0x02BF223C`, `0x02BFDD4C`, `0x02BFEA2C`).
- The Aroma plugin is unchanged but for its version (`v2.6.0`), the patch file format still 3.

Not done (traced as far as said in docs/sm4sheasystageeditor.md): conveyors (Mario Maker's are its own class's,
`0x0247D374`), Kongo Jungle 64's barrel (the capture is an event area, the launch its own code), breaking / falling
platforms and damage shapes that take hits (need per-frame state: planned, the calls known from Minecraft World v18),
damage shapes that hurt (the calls known, `0x031343CC` / `0x03134328`, not yet run in unicorn), wind, enemies.


## 2.7: stage hazards

`sm4shclonetool/stage_gimmicks.py` (2.6's module, its docstring extended) and `stage_hazards_asm.py` (the new
assembly): **conveyors, wind, barrel cannons, damage shapes that hurt / take hits, breaking and falling platforms** on
the tool's stage clones, each with the game's own objects and code (the trace: docs/sm4sheasystageeditor.md
"Gimmicks, part 3 (1.8)").

- **Setup** (2.6's hook `0x02D1CF64`): the shapes loop dispatches the new rectangles (`_tag_CNV`, `_tag_WND`,
  `_tag_BRL`, `_tag_BRK`, `_tag_FAL`: `hz_rect`), then a points loop the new points (`_tag_HRT`, `_tag_HIT`:
  `hz_point`). Conveyor / wind: GconArea + `0x03128A50` (kind 4 / 2; wind's angle written at module `+0x188`), its
  place, start. Barrel: Kongo Jungle 64's class `0x023ED76C(0, &names, [stage +0xFF0])` + `0x023EE9C4` (its data with the
  file's capture size, angle, power, auto-fire) + start, when the three models are there. Hurting shapes:
  `0x03129A90(0, link)` + `0x0314C218`'s attack with the file's values + `0x031343CC` + `0x03134328` + start. Damage
  shapes taking hits / breaking platforms: `0x03133A8C(0, 0, 2, 1)` + `0x03134014` (the link's shapes) / `0x03133FF0`
  (spheres along the rectangle) + start, their state. Falling platforms: the donut block's landing callback on each
  handle of the link (`+0x48` the part's `fl_cb`, `+0x4C` the element, `+0x44` 1), their state.
- **Per frame**: a third branch hook, `0x02D1D0E8` (`mr r3, r31` in StageBaseCafe's update `0x02D1CF9C`, its epilogue,
  every path's; r30 the stage, f31 the frame rate; r11 written right after it, ctr not read: the meta's liveness proof
  covers it) -> `tick`: for the stage clones, every lvd element with 2.7's state (`_tag_FAL` -> `t_fal`, `_tag_BRK` /
  `_tag_HIT` -> `t_brk`), then the displaced word.
- **State** in the elements themselves: `+0x28..+0x3F` of each (the element constructor `0x0316EE04` zeroes those 0x18
  bytes after the name; nothing reads them for a general shape), and a falling platform's rectangle values once read.
  No data in the code space: the part works where a console's loader keeps the code read-only, and nothing has to be
  reset between matches (the lvd files are loaded with each stage).
- **The part**: `stage_gimmicks` in `exe.layout` is **0x2000 bytes** (2.6: 0x800; the code is about 0x1940 bytes), still
  empty without stage clones (a registry without them lays out as 2.5's); with them the `kinds` part starts 0x1800
  later than 2.6's. Why it moved: no room is free elsewhere in the tool's area without another part's or the hub's (the
  random part's spare room and the space before the weapons are the file's import-call targets and the hook
  dispatchers' hub, `areas.HUB`), and the per-frame code needs 4.5 KB. Calls below 0x03000000 (the barrel's two, the
  ground mover `0x02D59E40`) go through ctr as declared game addresses; the callback's address is taken
  position-independently (`bl` / `mflr`), so it moves with the cave on every route.
- **Tests**: `tests/stage_hazards_test.py PATCHED.rpx` (34 checks; run_all on build 3; patchset_test on the plugin
  through FunctionPatcher, a console's loader at 0x0C000000 with the data at 0x10000000 / 0x11004000, Cemu's
  0x01800100): stage_gimmicks_test's machine plus the battle object lookups of the area reader, a recorder for the
  gimmick module's virtuals (shapes, damage, attack, off / on), the models' draw-side primitives and Kongo Jungle 64's
  barrel's model / sound calls; the stage update, link lookup, grounds, GconArea, GimmickControllerBase, StageBase's
  attacking gimmick and fill, and the barrel class run as the game's code.
- The Aroma plugin is unchanged but for its version (`v2.7.0`), the patch file format still 3.

Not done: the radial wind (kind 3), the Great Cave Offensive's own wind code, enemies.


## 2.8: stage animations' events, the donut block's values

`sm4shclonetool/stage_anim_asm.py` (new, its code appended to stage_gimmicks' part after 2.7's) and 2.7's
`stage_hazards_asm.py` (four words and its falling platform changed); `stage_gimmicks.py`'s docstring has the research,
docs/sm4sheasystageeditor.md "Motion, part 3 (1.9)" the whole trace.

- **Animations once / on an event** (`_tag_ANMnnnn_<folder>` points: x the event, y its value, z 1 once): at the setup
  the part's model (`0x03141D2C`) gets Kongo Jungle 64's barrel's one-shot calls (`0x031593D8(m, 0)`, `0x0315949C`,
  `0x03159364`, `0x03159458`) when it plays once, and is held when it waits (`0x03159060`, `+0x118 |= 0x80000000`: the
  model's update `0x03158E24` skips it); each frame (2.7's tick, `0x02D1D0E8`) a waiting one is started when its event
  comes (`0x0315871C(m, 1, 0.0)`, `0x031593FC(m, 1, 0.0)`, `0x031592B4`, bit 31 cleared), and a playing once one is
  marked ended when the game's update stopped it (bit 31; a model without bones: its materials' bit 30). Events: a
  time (its frames counted with the frame rate), an area (`_tag_ARE`: a GconArea with water data off, Port Town Aero
  Dive's `0x02560BE4`; `0x03128B08` / `0x03128C0C`), a platform (`_tag_STP`: the falling platform's landing callback on
  the link's grounds), a 1.8 hazard (its state non-0, or its trigger flag), another animation's end (its state 3).
  g_trig's kind 4 (a damage shape's trigger `4 x 10000 + n`) sets an animation's flag; its flag value for a set-off
  hazard is now 2 (a falling platform drops without its delay; the others test non-0).
- **The part's room**: 2.8's code fits the 8 KB 2.7 gave the part (0x1FB0 bytes used): **no part moved**. 2.7's words
  changed: `hz_rect`'s and `hz_point`'s last `blr` (-> `b an_rect` / `b an_point`), the tick's last `bne tk_l` (-> `bne
  an_tk`), g_trig's `bne tg_out` (-> `bne tg_an`) and its flag (`li r0, 2`), and `t_fal` (the part's last function,
  0xF0 bytes longer); every word before `t_fal` is 2.7's.
- **The donut's values** (the falling platform's): Mario Maker's donut (`0x0247D214` -> `0x0248AF08` ->
  `0x0248AC4C`) keeps a pointer to its param block at `+0x2C` (and as its `+0x4C` member's first word), the first word
  of the struct 0x0248AF08 is called with: built at `0x0247EF48` from the course manager's `+0` (`0x0247F1A8`'s r5),
  which Mario Maker's setup `0x02482310` sets to **stage `+0x1140`** (`0x02482500`). That block is filled at
  `0x0248233C`: `0x030BCF84` names the resource `param/stage/MarioMaker_f_stdat.bin` (`0x10158FDC`), `0x02494CCC` reads
  it with the reader at `+0x1344` (`0x033B4770`) whose deserializer (set at `0x02478318`) is `0x02477314`: its first
  call `0x033B5500(stream, +0, 0x10063D3C)` takes a nibble format (low 2 bits the size: 0 byte, 1 half, 2 word, 3 skip;
  high 2 bits the count - 1; 0xF the end): `EE EE EE EE EE EE FE` = 52 words, so the block's `+4i` is the file's value
  i for i < 52. The donut's update `0x0248B000` reads `+0x6C` (value 27: the delay, 60, counted with the frame rate
  only while stood on: the landing callback sets `+0x38`, cleared at the update's end, `0x0248B5A4`), `+0x70` (28: the
  acceleration, 0.05), `+0x74` (29: the top speed, 1.0), `+0x78` (30: a distance after which an effect plays, 20),
  `+0x7C` (31: the shake, 20 frames, started on a fresh landing and at the delay's end; the pause before the fall is
  half of it), `+0x80` (32: the shake's period, 4) and `+0x84` (33: its amplitude, 0.5, halved: `0x0248B484`, x offset
  `sin(2 pi fmod(20 - left, 4) / 4) x 0.25` with the game's `fmodf` `0x04ADE768` / `sinf` `0x033724E0`); the fall
  (`0x0248B1D4`): `t` += the frame rate, `d = a t^2 / 2` for `t <= top / a`, else `a T^2 / 2 + (t - T) top`; gone at y
  -200 (`0x1006451C`). The stage folder's `MarioMaker_f_stprm.bin` / `_Uki_stprm.bin` (78 values: the generic stage
  parameters StageBase parses to `stage +0x2F4`, `0x03144018` -> `0x03155D60`; their values 27-31 are 5.01, 300, 2660,
  2660, 15) and `MarioMaker_vadat.bin` (`stage +0x1368`, `0x023D4A60`) are not the source. 2.8's `t_fal` does the
  donut's steps with these values as its defaults (`stage_gimmicks.DONUT`, `DONUT_INDEX`); the element's x (delay), y
  (frames to come back: the donut's own return comes from another object, not traced) and z (top speed) override.
- **Tests**: `tests/stage_anim_test.py` (17 checks; run_all on build 3, patchset_test on every relocated image): the
  machine is stage_hazards_test's with the models' paired-single / draw-side primitives stood in for (the player's frame
  setter `0x0330A5F8`, its pose, its advance `0x03308ED0` with the game's loop rule, the draw model's material
  animation, the fighter manager's lookup `0x02E4F668`); the model calls, the model updates `0x031591DC` (and their
  stop at the end `0x03158D94` / `0x03158FB0`), GconArea's contact readers, the ground contact pass and the stage update
  run as the game's code. `tests/stage_hazards_test.py`'s falling platform now checks the donut's steps frame by frame
  and, with run_all's param folder (its argument 2), `stage_gimmicks.donut_from_stdat` of `MarioMaker_f_stdat.bin`
  against `DONUT` (skipped without it).
- The Aroma plugin is unchanged but for its version (`v2.8.0`), the patch file format still 3.

Not done: an animation started again by its event (each starts once a match), the area event for items, a donut's
own return (Mario Maker's course object; 2.8 keeps the element's frames).


## 2.9: Hyrule Castle 64's tornado, restarting animations, the item area event

`sm4shclonetool/stage_extras_asm.py` (new, at `+0x2000` of stage_gimmicks' part) and 2.8's `stage_anim_asm.py` (four
words); `stage_gimmicks.py`'s docstring has the research, docs/sm4sheasystageeditor.md "Ready-made hazards (1.10)" the
whole trace.

- **Hyrule Castle 64's tornado** (kind 0x74, class `0x023E7F20`): its own manager (`0x023E9170`, update `0x023EA54C`,
  destructor `0x023E7FD8`) and twister (`0x023E8C94`, event area 0x1F `0x03136E3C`, messages `0x023EB05C`), made from
  `_tag_TWV0001..0010` points (Hyrule's stdat values: the params block `0x023E7DFC` lays out, 0x140 bytes from operator
  new) and `_tag_TWA / TWB000k` points (its path, up to 4 segments) at the setup (2.8's `an_point` -> `xr_point`), run by
  the tick (`an_tk` -> `xr_tk` -> `t_tw`), deleted at StageBaseCafe's destructor (a new branch hook `0x02D1A72C` `mr r3,
  r31`). The fighter's tornado status (`0x02E59F40`) holds the fighter the Hyrule way only on kind 0x74 (`0x02E5A054`,
  `0x02E5A6EC`, `0x02E5A878`): three new branch hooks on the loads before them (`0x02E5A044`, `0x02E5A6E0`,
  `0x02E5A86C`) read the tool's stage kinds as 0x74. Every call below `0x03000000` goes through ctr.
- **Animations** (`t_anim2`, 2.8's `t_anim` with two additions, reached by `an_tk`'s `bl`): z bit 1 restarts (each time
  the event comes again: its condition turning true again, a hazard's trigger, every y seconds); x 6 an item touches
  area y (`0x03128B84`: a contact whose id is of category 4). `t_stp` keeps a platform point's landing flag a frame.
- **The Great Cave Offensive's wind**: none (its class makes no area and its update runs no push; its `_tag_AIR`
  rectangles are the generic entry code's air-entry areas, `0x02DB0C6C` / `0x02DB11EC`): nothing to make; 2.7's wind
  (the generic push) stays the one wind.
- **The part's room**: the stage gimmicks part is 12 KB (`0x3000`, 2.8: `0x2000`, full to `0x1FB0`); 2.9's code
  (`0x6D0` bytes) at `+0x2000`, so no word of 2.6 - 2.8 moved but the four that reach 2.9's (the rectangle / point
  dispatch's `blr`, `an_tk`'s `bne` and `bl`); the zero words between are not written. The `kinds` part starts 0x1000
  later (its words move). Why it grew: no free room elsewhere in the tool's area (as 2.7 found), and a part at the top
  of area 1 would make the patched file and the Aroma cave 2 MB.
- **Tests**: `tests/stage_extras_test.py PATCHED.rpx` (run_all on build 3; patchset_test on every relocated image):
  21 checks; the machine is stage_anim_test's with operator delete's frees, the memset / clear helpers, the OS mutex's thunks, the camera-range
  object, the sounds, the message delegate's registration, the models' world matrices and the game's random numbers
  stood in for.
- The Aroma plugin is unchanged but for its version (`v2.9.0`), the patch file format still 3.

Not done: other stages' hazards (traced to their classes only: the editor's internals doc has the table), a
tornado's place drawn from Hyrule's own segments (the editor gives one segment at the view's middle; Hyrule's own
segments are its stage's places), more than one tornado a stage (Hyrule's manager is one a stage).


## 2.10: the stage logic interpreter (codable hazards)

`sm4shclonetool/stage_logic_asm.py` (new, at `+0x2800` of stage_gimmicks' part; its docstring has the instruction
table), written by Sm4shEasyStageEditor 1.11's Logic tab (docs/sm4sheasystageeditor.md "Codable hazards (1.11)" has
the design and the editor's side).

- **The data**: general points `_tag_LGC0001`.. (`_tag_LGC0001` the header: x 1, y N <= 128), one after another in
  one lvd document's general points, so the interpreter walks them as an array (element k at the header + k x 0x10C)
  with no lookup a frame. Each: x op x 1000 + its variant, y / z its values, the text after the tag a rule's,
  variable's or part's name (`g_name`). Why there: the lvd files stay loaded for the match (stage `+0x1D4`), 2.6's setup
  already walks their points, each element has 0x18 bytes the game doesn't use for its state (`+0x28..+0x3F`, zeroed by
  the element constructor `0x0316EE04`), and every route the tool builds writes the stage file; a file of its own would
  need a loader in the game.
- **Setup** (`lg_setup`, from 2.9's `xr_point` for the point `_tag_LGC0001`, the stage clones only): the document that
  holds it found (`0x0314C5B8` / `0x0314C5F0`, its points' list), the header checked, pass 1: each point's tag and
  number in order, its instruction decoded (`+0x34`) and its y as a number (`+0x38`), the grammar (declarations, then
  rules: a rule, its conditions, its actions), each op and variant known (`lg_max`); any failure: the header's status
  0xFF and nothing runs. Pass 2 (`lg_ref`): every reference resolved into `+0x2C` (`a_find` for areas `_tag_ARE`,
  platforms `_tag_STP`, animations `_tag_ANM`; `lg_hz` for hazard codes, kinds 1-9; `lg_decl` for variables / timers;
  `0x03141D2C` and the link manager's lookup for a part's model and grounds); a missing one: that instruction 0xFF, its
  rule 2 (off). Variables start at their z, timers run from z seconds.
- **Each frame** (`lg_run`, from 2.9's `xr_tk` for the header, f1 the stage update's frame rate): the match time
  (`+0x30`, its last frame's at `+0x34`) advanced by the rate; one pass over the N instructions: a rule opens (its level
  true, or false when it is off), timers count down (`lg_timer`: running `+0x3C`, reached 0 this frame `+0x3D`), each
  condition (`lg_cond`) while the level is still true (NOT: variant + 500), at the rule's first action its mode decides
  whether its actions run (`lg_decide`: its level last frame `+0x3C`, fired once `+0x3D`), each action (`lg_act`).
  No jump backwards: the pass is bounded by N (an area's contacts by 32).
- **The game's calls** (all read in its code, v288): random `0x02AB9AA8(n)` (RNG instance 0 `0x105759C0` stepped as
  every battle draw, % n: Hyrule Castle 64's segment pick; docs/rollback-netplay.md: instance 0 is the battle's);
  sudden death `0x02FFFF4C()` (returns the battle settings `0x10470D30`: 926 callers) `+0x14` bit `0x00100000` (Mario
  Maker's course setup reads it at `0x0247F248` - `0x0247F25C` to pick `LandMisc_*_SuddenDeath`, `0x0247D684`;
  StageBase's `0x03147C24` and three other stages read the same bit); a hazard off / on `0x03133DFC` / `0x03133DAC`
  (GimmickControllerBase's deactivate / activate, both guarded by its `+0x14` byte: Delfino Plaza's water switches with
  them each frame, `0x02D0A814` - `0x02D0A828`); an animation's start / stop / restart as 2.8 (`0x031592B4` with bit 31
  cleared, `0x03159060` with bit 31 set, `0x0315871C` / `0x031593FC` at frame 0); a part shown / hidden as 2.7's `g_vis`
  (setAllVisible's way) and its link's grounds `0x0315EDD8`; a conveyor's / wind's speed and angle at its module's third
  area `+0x184` / `+0x188` (the module as 2.7 reaches it); a spring's power `+0xAC`; a hurting shape's damage: its
  attack as 2.7's hurter makes it (`0x0314C218`, the HRT / HRK points' values, the new damage), `0x031343CC` again;
  set off: 2.7 / 2.8's `g_trig`. Calls below `0x03000000` (`0x02AB9AA8`, `0x02FFFF4C`) go through ctr as declared game
  addresses.
- **2.6 - 2.9's words**: six changed, no other moved: `xr_point`'s `bnelr` (-> `bne lg_point`), `xt_tw`'s `bne tk_l`
  (-> `bne lg_tk`), the `bl 0x03133E4C` of `spring`, `water`, `third` and `hurter` (-> `bl lg_rs30` / `bl lg_rs27`:
  their gimmick stored at their element's `+0x2C` with the magic, then started as before). `lg_setup` frees r12 / ctr
  after its two long-running far calls (`li r12, 0; mtctr r12`) so the patch set's veneers find them dead (its liveness
  check: `ppcflow.dead_at`, 600 steps).
- **The part's room**: 2.9's code ends at `+0x26D4`; the interpreter (`0x1108` bytes) at `+0x2800`, so the part is
  **16 KB** (`0x4000`, 2.9: `0x3000`) and the `kinds` part starts 0x1000 later (its words move: the word diff). Why it
  grew: no free room elsewhere in the tool's area (as 2.7 and 2.9 found), and the interpreter is larger than the
  0x92C bytes left.
- **Not done**: stage sounds and effects (`0x0312539C(sound object, index, -1)` -> the stage class's own sound table
  `0x023A8914` (0xA0-byte entries, `0x03125BB8` bounds only the slot): a stage clone's sound object / bank weren't
  traced, an index past its table isn't safe).
- **Tests**: `tests/stage_logic_test.py PATCHED.rpx` (run_all on build 3; patchset_test on every relocated image): the
  part's room and the six words, a platform falling every 10 s (the falling platform set off at frames 600 / 1200 and
  back between), a lava floor (hurting shapes off and their part hidden at the start, on and shown when a fighter enters
  the area, not for an item), a switch (a variable counting frames in the area, a timer, an animation restarted and
  stopped), random numbers (the game's own generator on a seeded state: the same draws as its xorshift, the same twice),
  sudden death / NOT / collision off and on, hazards' values, the three modes, eight refused programs, missing
  references (their rules off, the others run), the 128-point program's frame (about 19,400 instructions in the part,
  the tick's walk over the elements included), vanilla kinds. The machine is stage_anim_test's with the battle settings'
  getter stood in for. (2.10) `tests/stage_extras_test.py` also runs the tornado with Hyrule Castle 64's own stdat
  when `$S4CT_HYRULE64` names its folder (the user's file: 4 segments, 3 points, 22 values in the params block).
- The Aroma plugin is unchanged but for its version (`v2.10.0`), the patch file format still 3.

## 2.11: stage enemies

The stage file's enemy spawns become the game's own enemies on the tool's stage clones, made by the game's EnemyManager
as Classic's Master Fortress and the four boss stages (Wily Castle 0x1C, Pyrosphere 8, Gaur Plain 0x13, Mushroom
Kingdom U 3) have it. `sm4shclonetool/stage_enemies.py`; the README's "Stage enemies (2.11)" has the user's side.

What the game does (v288, read in its code):

- `0x02D9E1F4` decides whether a battle gets the manager: Classic's boss rounds, the Crazy Hand event, then the stage
  kind `[+0x1810]` compared with 0x1C, 8, 0x13, 3 (`0x02D9E2C4` - `0x02D9E2E0`), yes at `0x02D9E2E4` (r3 1), no at
  `0x02D9E2FC`.
- `0x02D99FD4(mgr, category)` stores the category at `+0x5EC` (`0x02D99FF8`) and opens `param/enemy/<ml|sm|fs>` with it.
- `0x02D9A454` (the battle's load), category 1: the ml accessor (`0x02DC66D0(*(0x102F6C00), 0)`), then by the stage kind
  `0x02DAE314(mgr + 0x28, 0x5B / 0x5E / 0x60 / 0x5F)`; another kind leaves at `0x02D9A4D4` (`bne 0x02D9A56C`). Category
  2: the sm accessor (`0x02DC66D0(..., 2)` at `0x02D9A568`), no request.
- `0x02D9B554` (the manager's update): category 1 calls `0x02D9AEC8`, `0x02D9B1A8` (at `0x02D9B6C4`), `0x02D9B278`;
  category 2 `0x02D9AEC8`, `0x02D9B1A8` (at `0x02D9B6F8`).
- `0x02D9BCFC(mgr, &param)` makes an enemy (-1: not made); the param 0x3C bytes, as Pyrosphere fills it for Ridley at
  `0x024B41F4` - `0x024B425C`: +0 kind, +4 variation, +8 1.0, +0xC / +0x10 / +0x14 the place, +0x18 the facing, +0x20
  the placement (2: where given), the rest 0. Live counts by kind at `+0x52A + 2 x kind` (halfwords).
- The params: `param/enemy/ml/` has every kind 0x50-0x60 (the bosses, the Fortress, the minions), `param/enemy/sm/` only
  0x50-0x5A; the sm accessor reads the minions' (the ml accessor's switch `0x026AED18` has no case for them: their slots
  would stay empty), so the minions need category 2 and the bosses category 1.

The part (4 KB, after `stage_gimmicks`, only in a registry with enemy spawns: `size_for`; the stage records carry
`enemies`, read from the package's lvd files by `attach` before the patch set and the executable are made, so the
marker's registry has them too):

| hook | word (game's) | now | what it does |
|---|---|---|---|
| A `0x02D9E2DC` | `cmpwi r0, 3` | `b cave_a` | 3 or a clone kind with enemies (both forms) -> `0x02D9E2E4`, else `0x02D9E2FC` |
| B `0x02D99FF8` | `stw r31, 0x5EC(r3)` | `b cave_b` | on such a stage r31 = its category (1 / 2), the store, back at `0x02D99FFC` (r3 - r5 kept) |
| C1 `0x02D9A4D4` | `bne 0x02D9A56C` | `b cave_c1` | `eq` -> `0x02D9A4D8` (Wily's request) as before; a clone's ml kinds requested, its timers set, -> `0x02D9A56C` |
| C2 `0x02D9A568` | `bl 0x02DC66D0` | `bl cave_c2` | the accessor's set-up as before, then a clone's sm kinds requested, its timers set |
| D1 `0x02D9B6C4` / D2 `0x02D9B6F8` | `bl 0x02D9B1A8` | `bl cave_d` | the spawner, then `b 0x02D9B1A8` with r3 the manager |

The table: rows (stage kind, spawns, first spawn's index; -1 ends), spawn records (0x24 bytes: kind, placement, x, y, z,
facing, interval, at most, first delay), a timer word per spawn (the part's own words: set at the battle's load,
counted down each frame).

The word diff: a project without enemy spawns lays out and patches exactly as 2.10 (the part is 0 bytes); with them,
the `kinds` part starts 0x1000 later (its words move) and the six hook words above change. The patch set classifies the
six as `rel24_to_cave` sites like the earlier hooks; the Aroma plugin is unchanged but for its meta's version.

Tests: `tests/stage_enemies_test.py` on run_all's build 4 (24 checks, the boss path by the part made again for a
registry with a Ridley stage), in unicorn on the game's code around the hooks (`0x02D9E2C0` - `0x02D9E2F8`, `0x02D9A454`,
`0x02D9B554`); the enemies' own behaviours, the accessor set-up and the resource request are stood in for.

Not confirmed in game: everything above (emulator only); whether the bosses behave away from their stages.


## 2.12: a stage clone's form schedule

A stage clone made from a transforming stage carries, after Sm4shEasyStageEditor 1.16's bake, its parts' places and
visibility as animations and a **form schedule** in its collision file: general points `_tag_FRS0000` (x the cycle's
frames, y the count) and `_tag_FRS0001`.. (x the frame, y the lvd record). `sm4shclonetool/stage_forms.py` (its
docstring has the research) switches the live lvd record on those frames. The README's "Stage forms (2.12)" has the
user's side.

What the game does (v288, read in its code and run in Sm4shEasyStageEditor's emulator):

- The generic stage a clone runs (StageBaseCafe: constructor `0x02D1A660`, 0x1140 bytes from the factory
  `0x031648A0`; update `0x02D1CF9C`, vtable `0x1011D27C` +0x2C) loads every `*NN.lvd` of its folder as records (stage
  `+0x1D0`) and leaves every record's collisions on (a clone of Castle Siege: its three rooms' 11 grounds; the ground
  manager's per-ground flags at `+0x68`), with record 0's camera range and blast zone.
- StageBase's form calls work on it: `0x0314AF98(stage, n)` (blast zone `+0xE8..+0xF4`, camera range `+0xF8..+0x104`
  from record n), `0x0314BC84(stage, n)` (`0x0314B9D4(stage, 1 << n)` through the ground manager `[0x102F7DB4]`: only
  record n's grounds), `0x0314B054(stage, n)` (`+0x10D0`). Castle Siege's own swap `0x02D0B980` calls the three.
- Those calls change only the stage's own fields. The camera manager (`[0x10352470]`, vtable `0x1011E1C8`) keeps its
  own copies of the camera range (`+0x44C`, set through its `+0xEC`) and the blast zones (`+0x45C`, set through
  `+0x104`), and what reads them reads the manager: the camera's update its `+0xF4`, the out-of-bounds checks (42 call
  sites, items' and fighters') its `+0x10C`. Every vanilla swap therefore calls `0x03141FCC(stage)` after the three
  (Castle Siege `0x02D0BA7C`, Mushroom Kingdom U `0x02CB39E4`, Pokemon Stadium 2 `0x025C0208`, Pilotwings `0x02CCBC68`,
  Port Town `0x02D10324`, Delfino `0x02D06A8C`; the generic set-up `0x02D1C7EC` for record 0): it computes the scaled
  camera range (`+0x128`: the stage's vtable `+0x314`, `0x0314386C`) and hands it and the blast zone to the camera
  manager (its `+0xAC`, `+0xCC`, `+0xBC`, `+0xEC`, `+0x104` with zone 0). Without it the camera manager keeps record 0's
  boxes: in the emulator (Castle Siege's folder on the generic stage, a stand-in camera manager running its own code)
  the record switched at 201 and 401 while the manager's blast zone stayed record 0's; vanilla Castle Siege's own swap
  reached it at 303.

The part (4 KB after `stage_enemies`, only in a registry with a schedule: `size_for`; the stage records carry `forms`,
read from the package's lvd files by `attach` before the patch set and the executable are made):

| hook | word (game's) | now | what it does |
|---|---|---|---|
| U `0x02D1CFD4` | `fmr f31, f1` | `bl fm_tick` | on a stage kind with a schedule (`lwz 0(stage)`, both forms' kinds): the record of the last entry at or before its clock; when it differs from the live one, the three calls with it, then `0x03141FCC(stage)` (the push to the camera manager, as the vanilla swaps); the clock += f1 (the frame rate), wrapped at the cycle; then `fmr f31, f1` |
| C `0x02D1A6B8` | `li r12, 0` | `bl fm_reset` | every row's clock 0 and live record -1 (a new match), r12 = 0 |

Why there: the update's prologue `nop`-looking word `0x02D1CFAC` is the paired-single save `ps_merge10 f31, f31, f31`
(the editor's emulator shows it as a `nop`), and its epilogue (`0x02D1D0E8`) is 2.7's tick, whose words must stay 2.11's;
at `0x02D1CFD4` r3 is the stage, f1 the rate, the caller's LR saved, and r11 / ctr are dead (the patch set's Aroma
check: the first try kept r11 in the cave's frame, a read the check rightly refused). The table: rows (kind, cycle
(float), first entry, count, clock (float), live record; -1 ends), entries (frame (float), record).

The word diff (a vanilla v288 `cross_f.rpx` patched by the 2.11 tool (the repository's previous commit) and by 2.12,
the memory images compared word by word): with run_all's build 3 registry (three fighter clones, CloneField; no
schedule) **3 words** differ, all in the marker block (`0x04B78018` the tool's version, `0x04B79310` / `0x04B79318` the
version inside the marker's record); with build 4's (CloneField with an enemy spawn) **4 words**, the same marker words
(`0x04B79390..98`): the code space, the hooks and every game word are 2.11's. With a schedule (2.12 against itself, build
3's registry + a 600-frame schedule): the two hook words, the part's 810 words at `0x04BAA400`, the `kinds` part moved
0x1000 later (5,274 words) and the 21 game words that point into it (as with 2.11's enemies part), and the marker.
The push (`mr r3, r31` / `bl 0x03141FCC` at `0x04BAA4F0` / `0x04BAA4F4`, after the third call), against the same build
without it: 48 words, all in the part (`0x04BAA404..0x04BAA5B0`): the two, the rest of `fm_tick` and the table 8 bytes
later, and the five words that point past them (the table's two addresses in `fm_reset` / `fm_tick`, the entries'
address, two forward branches); the hooks, the `kinds` part, every game word and the marker are the same. Without a
schedule the push changes nothing (no part): 2.11 against 2.12 is still only the marker's 3 words (build 3's and build
4's registries).

Tests: `tests/stage_forms_test.py` on run_all's build 5 (CloneField with a 600-frame schedule: records 0, 1 at 200, 2 at
400; 12 checks): the layout, the two hooks, the game's own constructor through hook C, the game's own update through hook
U (the base update and the three calls stood in for: recorded, the first writing the record's stand-in boxes to the
stage) at the scheduled frames twice round, then the game's own `0x03141FCC` run with a stand-in camera manager (an
object with the game's vtable, so its setters and getters are the game's): after each switch its `+0xF4` / `+0x10C`
hold the record's camera range and blast zone; at half speed, for the Omega kind, nothing for other kinds, a new match
from the start; the patch set classifying both hooks. Run on a build without the push, 5 of the 12 fail (no push
recorded, the camera manager's boxes as they were). Sm4shEasyStageEditor 1.16's `v116_checks.py` GE runs the part
(assembled for a free page below the game's code, the emulator's import range covering the tool's code space) on the
generic stage with Castle Siege's folder
and a stand-in camera manager: each record's blast zone and only its grounds, on the schedule, through the game's own
calls, and the camera manager holding each record's blast zone and camera range (XEmblem0N.lvd's) after its switch,
twice round (failing without the push); vanilla Castle Siege with the part in swaps as before.

Not confirmed in game: emulator only (the push included: the camera manager there is a stand-in object running the
game's own setters and getters; how the camera moves to a new range and a KO at a switched blast zone are not seen); the
clock counts the generic update's calls from the stage's making, as the models' animations do (in step with the baked
parts in the emulator; whether the countdown before GO runs both is not seen).
