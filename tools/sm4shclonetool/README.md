# Sm4shCloneTool

Clone Super Smash Bros. for Wii U fighters and stages into **new slots**, the way BrawlEx's Clone Engine does for
Brawl: pick a base, give the clone a name, choose its portraits and options, see where it lands on the character /
stage select, and build a package to install. A fighter clone is a real new fighter kind (0x41, 0x42, ...) with its
own character id, folder, parameters, names and portraits; a stage clone is a new stage kind with its own stage-select
slot, folder, icons and names. Nothing of the game is replaced.

**2.12.0: a stage clone's forms on a schedule.** A stage clone made from a transforming stage (Castle Siege, Mushroom
Kingdom U, Pokemon Stadium 2, Skyloft ...) can carry a **form schedule** (Sm4shEasyStageEditor 1.16's "Bake the stage's
code into the clone": general points `_tag_FRS` in its stage file): the executable patch switches the stage's live lvd
record on those frames with the game's own calls (that form's camera range, blast zone and collisions only), in step
with the baked parts' animations. See "Stage forms (2.12)". **Rebuild your project** to get it (patch file format 3, the
Aroma plugin `v2.12.0`); a project without a schedule builds exactly as with 2.11.

**2.11.0: enemies on the stage clones.** A stage clone's stage file can name **enemy spawns** (Sm4shEasyStageEditor
1.14's Stage > Add gimmick > Enemies: a point with its enemy's kind, where it appears, which way it faces, how often,
how many at once and when the first comes). The executable patch has the game's own enemy manager make them on that
stage, as Classic's Master Fortress and the stages with a boss do: the Master Fortress minions (Plasma Wisp, Darios,
Stalfos, Zima) or a stage boss (Yellow Devil, Ridley, Metal Face, Nabbit), one kind of the two a stage. See "Stage
enemies (2.11)". **Rebuild your project** to get it (patch file format 3, the Aroma plugin `v2.11.0`); a project without
enemy spawns builds exactly as with 2.10.

**2.10.0: the stage's own rules (codable hazards).** A stage clone can carry **rules** ("when ... do ..."), made in
Sm4shEasyStageEditor 1.11's Logic tab and written as data in its stage file: one interpreter in the executable patch
checks them when the stage is set up and runs them every frame. Conditions: the match time (or every n seconds), a
timer reaching 0, a fighter / item in an area, a fighter landing on a platform, a hazard set off or broken, an
animation ended or playing, a variable compared, a random chance (the battle's own random numbers, so a match stays
the same on every machine), sudden death; each can be negated. Actions: start / stop / restart an animation, show /
hide a part, switch a link's collision off / on, turn a conveyor / wind / hurting damage shape / spring / water off or
on, set its values (speed, direction, wind angle, damage, spring power), set / add / randomise a variable, start /
stop a timer, set off a 1.8 hazard or an animation. Rules run each time they become true, every frame while true, or
once a match. A program that isn't one the interpreter takes doesn't run; a rule naming something the stage hasn't is
switched off; a frame is one pass over at most 128 instructions. See "Stage logic (2.10)". **Rebuild your project** to
get it (patch file format 3, the Aroma plugin `v2.10.0`).

**2.9.0: Hyrule Castle 64's tornado on the stage clones, animations that restart, the item area event.** A stage
clone can have **Hyrule Castle 64's own tornado**: its manager and twister (the game's classes) made from general
points the stage file holds (its values as Hyrule Castle 64's stage parameters give them, and its path: up to four
segments), its models the three parts Sm4shEasyStageEditor 1.10 copies from Hyrule Castle 64 by their own names. It
waits a random time, comes along one of its segments at random, catches fighters in its area, spins them round and up,
lets them go with its launch, and leaves, as on Hyrule Castle 64 (the fighter's own tornado code treats the stage
clones as Hyrule Castle 64); it is deleted with the stage. A part's animation can now **restart** each time its event
comes again (a fighter touching the area again, a landing, the hazard, the other animation's end; a time: every that
many seconds), and wait for **an item** touching an area. The Great Cave Offensive turned out to have no wind: its
`_tag_AIR` rectangles are where fighters enter the stage from the air (the game's entry code, for every stage). See
"Stage extras (2.9)". **Rebuild your project** to get it (patch file format 3, the Aroma plugin `v2.9.0`).

**2.8.0: stage clones' animations play once or start on an event, and falling platforms fall as Mario Maker's donut
blocks.** A part's animation (a `dyr_` folder's `.omo`, its `model.mta`) can now **play once** (it holds its last
frame) or **wait for an event**: a time, a fighter touching an area, a fighter landing on a platform, a 2.7 hazard set
off (a falling platform landed on, a breaking platform or damage shape broken, or a damage shape's trigger
4 x 10000 + n), or another animation's end. The executable does it with the game's own model calls, the ones Kongo
Jungle 64's barrel uses for its one-shot model (its loop off, held stopped, started from frame 0 when it fires), **on
the tool's stage clones only**; the areas are the game's water area with its water off (Port Town Aero Dive's machines
tell who touches them so), the platforms the falling platform's landing callback. **Falling platforms** now do what
Mario Maker's donut block does, with its own values (read from `param/stage/MarioMaker_f_stdat.bin` as the game reads
it: a 60-frame delay while stood on, shaking 20 frames with a 4-frame period, a 10-frame pause, then a fall of 0.05 t^2
/ 2 up to 1.0 a frame); 2.7 approximated them. Sm4shEasyStageEditor 1.9 writes the tags. Tested in unicorn on the
game's own code on every output: see "Stage animations (2.8)". **Rebuild your project** to get it (patch file format 3,
as before); the plugin's only change is its version. The new code fits in the stage gimmicks part's 8 KB: no part moved.

**2.7.0: stage clones get conveyors, wind, barrel cannons, damage shapes and breaking / falling platforms.** Each is
made with the game's own objects and code, the way the stage that has it does, **on the tool's stage clones only**: a
**conveyor** or **wind** rectangle becomes the area Mario Maker's and Peach's Castle 64's treadmills use (every fighter's
and item's area pass reads it and pushes them: its speed and direction, or strength and angle, from the file); a
**barrel cannon** rectangle becomes Kongo Jungle 64's own barrel (its class: it takes a fighter, holds them and launches
them with the file's angle and power, by itself after its frames or when the player fires; its models and path the
three Kongo Jungle 64 parts the stage carries); a **damage shape** hurts with the file's attack (StageBase's own
attacking gimmick) or takes hits (a life; at 0 its part goes, or it sets off another hazard); **breaking platforms**
(hits or a damage total) and **falling platforms** (Mario Maker's donut blocks: the game's landing callback, a delay, a
fall that carries who stands on it) go and come back. A third hook runs the per-frame part at the end of the generic
stage's update; each hazard's state lives in its own collision-file element (no data in the code space). Tested in
unicorn on the game's own code on every output: see "Stage hazards (2.7)". **Rebuild your project** to get it (patch
file format 3, as before); the plugin's only change is its version. The code space's "stage gimmicks" part is 8 KB now
(2.6: 2 KB): the parts after it start 6 KB later than 2.6's.

**2.6.0: stage clones get the game's ladders, springs, water and damage floors.** A stage clone runs the game's
generic stage, which makes no gimmicks: every ladder, spring and water area of the game is made by its own stage's
code, and the generic stage gives spikes, lava and frostbite floors no attack (they don't hurt). 2.6's executable patch
reads the stage's collision file at the end of its setup, **on the tool's stage clones only**: each rectangle tagged as a
**ladder**, **spring** or **water** (Sm4shEasyStageEditor 1.7 makes them) becomes the game's own ladder (as on Angeland
and 75m), spring (as on Flat Zone X and Windy Hill: its power from the file) or water area (Delfino Plaza's water data),
made with the game's own functions and data the way those stages make theirs; and spikes / lava / frostbite floors hurt
with the attack the file sets (damage, angle, knockback growth, base and set knockback, effect). The Hurt floor (0x1F)
already hurt on a new stage (confirmed in the emulator: damage 25, angle 361). Tested in unicorn on the game's own code
(the floor call, the setup, the game's ladder / spring / area objects and their areas read back as the fighter reads
them), on every output: see "Stage gimmicks (2.6)". **Rebuild your project** to get it (patch file format 3, as before);
the plugin's only change is its version.

**2.5.0: stage clones' moving platforms move in game.** A stage clone runs the game's generic stage, whose update moves
no collision: a moving platform copied from another stage (Kongo Jungle 64's, made by Sm4shEasyStageEditor), or any
collision bound to an animated part, stayed at its start while the part's model moved. 2.5's executable patch makes
the generic stage's update move, **on the tool's stage clones only** (their kinds; every vanilla stage runs as before),
each collision bound to a part (the lvd's rig flag, its link naming the part's model folder) to the part's animated
bone every frame, the way the game binds collision to a model joint (the joint's world position, rotation and scale;
the game's own functions read and apply it), so the collision follows its model and the game's moving-ground carry
takes whoever stands on it along. It goes through all three outputs (the patched cross_f.rpx, the Aroma patch file,
the Cemu graphic pack) and merges with packs like every other part. Tested in unicorn on the game's own code (the
stage update, the link / model / skeleton lookups, the ground manager, a fighter's own collision step): see "Stage
motion (2.5)". **Rebuild your project** to get it (the patch files' format is unchanged: format 3); the plugin's only
change is its version (replace `sm4shclonetool.wps` to have the version shown right).

**2.0: the importer.** New animations (motion kinds with their script slots), effects, sounds and articles for any
fighter, a vanilla one or a clone the tool made, written so Sm4shCommand opens the result; and **article cloning**: a
copy of any fighter's article as a weapon kind of its own (its own model, motions, scripts, effects, sounds), owned
by a fighter you choose, spawned by a new article id. See "The importer (2.0)".

**2.1: FBX and COLLADA animations.** The importer also takes `.fbx` (binary or ASCII, FBX 7.x) and `.dae` (COLLADA)
animations of the fighter's skeleton, from Blender or any other tool: their convention (bone axes, up axis, unit) is
found from the file's rest pose, and they become the fighter's `.omo` files (its main and hand / part animations). See
"Animations from FBX and COLLADA files (2.1)".

**2.1.1: the Aroma plugin, fixed for Aroma's plugin loader.** The plugin shipped with 1.5 - 2.1 was refused by Aroma ("Failed to load plugin"):
its code section asked for an alignment the plugin loader does not give, and it was built for a WUPS version
(0.9.1) only the newest loaders accept. The plugin is now built for WUPS 0.8.1 (Aroma's plugin loader since May 2024),
is small (the code cave is no longer part of its code, see "Without a modified executable"), and the tests check the
shipped `.wps` as the loader reads it. Replace `sm4shclonetool.wps` on the SD card with this one; patch files are
unchanged.

**2.2.1: the Aroma plugin patches a console's update "v304".** 2.1.1 - 2.2.0's plugin loaded, then refused: "the
game's update is v304, the patch is for v288". A console can report the game's last update (the same cross_f.rpx as
Cemu's v288) as v304, so the update's number is no longer checked; the plugin still compares every word it changes with
the original first and refuses a different build or another mod. Replace `sm4shclonetool.wps` on the SD card; patch
files are unchanged.

**2.4.0: the Aroma plugin patches the game where a Wii U loads it.** 2.3.6's report from a Wii U showed that the
console loads Smash 4's code at 0x0C000000, not at 0x02000000 as Cemu does, and moves every address in it to match (the
executable's own relocation table). Every patch until now assumed Cemu's addresses, so on a console the plugin found
none of its words and patched nothing. 2.4's patch files record, for every word, which of the game's addresses it holds
and how the console's loader changes it; the plugin finds where the game's code and data really are when the game
starts (a signature of the game's own code, found at exactly one place, then words the loader moved, then a check of
the data), and moves the whole patch there before it checks and writes anything (still all or nothing). On Cemu
nothing moves. The tool finds the addresses by construction, not by guessing: the tables and code it copies from the
game are traced through a second run of its generators with the game moved, and the addresses it makes itself are
marked where they are made. The report on the SD card says where the game was found and how many words were moved.
The patched cross_f.rpx gets the same relocation entries for its own words, so its addresses are right where a
console loads it (but see "The patched rpx on a console": its code space is still in read-only memory there).
**Rebuild your project's patch files with 2.4** (the 2.4 plugin refuses 2.3's, "rebuild it with Sm4shCloneTool 2.4")
and replace `sm4shclonetool.wps` on the SD card. The Cemu graphic pack is unchanged (Cemu loads the game at its own
addresses). See `aroma/README.md`, "2.4: where the console puts the game".

**2.3.6: where the console puts the game's code.** 2.3.5's report from a Wii U: after 10 seconds nothing was mapped at
0x02000000 (where Cemu loads the executable) while 0x0C000000 - 0x0FFFFFFF was. 2.3.6 searches that area for the
patch's own original words and writes where the game's code really starts to the report (still patching nothing
there: the patch's addresses are Cemu's; moving them is the next step once the console's layout is confirmed).

**2.3.5: waiting for the game's code.** A Wii U's report showed that when Aroma started the plugin, none of Smash 4's
code was mapped yet ("not v288's" for every word, none of them readable). The plugin now checks that first; if the
code isn't there, it waits on a thread (2 ms steps, up to 10 seconds) and patches as soon as it is. The report adds
a map of the game's code area at the start and how long the plugin waited.

**2.3.4: a report on the SD card.** At every start of Smash 4 the plugin writes `sd:/wiiu/sm4shclonetool/report.txt`:
the plugin's version, the update, which patch file it read, the result and its message, the cave's address, and when
it refuses, how many of the game's words differ (by kind) with the first 16 of them (the game's word, the original
and the plugin's own). Send that file when the plugin refuses.

**2.3.3: Smash 4 restarting itself.** On a Wii U the plugin patched the game, Smash 4 restarted itself (as it does
while booting) with its code still loaded, and at that second start the plugin found its own words from the first and
refused ("N words not v288's ... a modified cross_f.rpx is in use"). Now the plugin accepts its own words from an
earlier start ("clone patch applied again"), and when the game ends it puts the game's own words back (the hooks were
already removed then). Replace `sm4shclonetool.wps`; patch files are unchanged.

**2.3.2: one route at a time.** When the game is already running the tool's patched `cross_f.rpx` (for example
loaded by SDCafiine) and the plugin is on too, the plugin now says so: "the clones are already in the game's executable
... use the plugin OR the patched cross_f.rpx, not both", writing nothing. Use the Aroma plugin with the game's own
executable, or the patched executable without the plugin.

**2.3.1: notifications you can read.** The plugin's error notification now stays on screen for 20 seconds (the
"clone patch applied" line 8 s), and when most of the game's words are not the originals it says what that means: a
modified `cross_f.rpx` is in use (a mod's executable, e.g. loaded by SDCafiine). The plugin patches the game's own
executable: to use it, run the game without that mod's `code/cross_f.rpx` (or build your clones into that mod's
executable instead, once merging onto a modified master is supported). Replace `sm4shclonetool.wps`; 2.3 patch files
work unchanged.

**2.3: the Aroma plugin's hooks go through Aroma's FunctionPatcher.** 2.2.1's plugin loaded on a Wii U, then refused:
"the plugin's memory (0x8...) is out of the game's branches' reach" (2.1.1 - 2.2.0's had the same check, after their
update-number refusal). It assumed Aroma gives a plugin's memory (its
`.bss`, where the code cave goes) from the module heap below `0x02000000`, which an absolute branch reaches from the
game's code; Aroma's plugin loader gives it the memory mapping module's memory instead (effective addresses from
`0x80000000`: executable, the plugin's own code runs there, and writable, but out of reach of the game's 24-bit
branches). The plugin now makes every hook into the cave through Aroma's own FunctionPatcher module (its jump stub,
`lis r11 / ori r11 / mtctr r11 / bctr`, sits in the module's memory, which the game's branches reach); r11 and ctr are
proven unused at every hook when the patch is made (the build stops otherwise); the hooks are removed when the game
ends, so no other game is patched. **Rebuild your project's patch files with 2.3** (their format changed: the 2.3
plugin refuses 2.2's, "rebuild it with Sm4shCloneTool 2.3") and replace `sm4shclonetool.wps` on the SD card. The
patched rpx and the Cemu graphic pack are unchanged. See `aroma/README.md`, "2.3: the hooks through FunctionPatcher".

**2.2: master executable and patch packs.** Put other people's clones into your project without overwriting
yours: the **master scan** shows what any executable already uses (a patched cross_f.rpx, or the game's with an SD
patch, an Aroma `.patch` or a Cemu graphic pack over it); **Export pack** turns a project into a `.s4pack` file to share;
**Merge** puts packs into your project in the order you choose, each moved to the next free ids with its files and
edits kept. See "Master executable and patch packs (2.2)".

![Fighters tab](screenshots/gui_fighters_vanilla_ui.png)

(Screenshots from a test setup whose UI folder has only a few portraits: the others are drawn as name tiles. With
your full UI every tile is its portrait. More in `screenshots/`: the stage tab, the character / stage select previews.)

## What you need

- **Windows with Python 3.9 or later** (python.org; tick "Add python.exe to PATH"). Tkinter comes with it.
  Linux / macOS work too (`python3 gui.py`; Tkinter from your package manager).
- Your game's **data folder** as you have it installed: `param/`, `ui/`, `fighter/`, `stage/`, `sound/` (dumped from
  the game, or your mod's `content/patch/data` merged over a dump). Vanilla or modded, both work. At least
  `param/ui/ui_character_db.bin` (fighters) or `param/ui/ui_stage_db.bin` (stages), `ui/message/melee.msbt` and the base's
  folder.
- Your **cross_f.rpx** (`code/cross_f.rpx`): the game's latest update (v288) unmodified (SHA-1
  `a4cc56d89726c480637c20bea992a9afe8ee9ad9` as Nintendo ships it; a decompressed copy is recognised by its contents),
  or one this tool patched before. New fighter / stage kinds need the patched executable; without one the tool only makes the data files.
- Optional: a **custom UI folder** (your own portraits, your own character-select layout `lumen/chara/chara.lm`).

## Install

1. Unzip `Sm4shCloneTool_v2_0.zip` anywhere.
2. Double-click **setup.bat** once (installs numpy and Pillow with pip).
3. Double-click **run.bat** (the window) or use **run_cli.bat** (the command line).

## The window

**Folders** (remembered between runs, in `%USERPROFILE%\.sm4shclonetool.json`):

| field | what |
|---|---|
| Game data folder | your data folder (see above) |
| Custom UI folder | optional: the `ui` folder your game shows, if it is not `data/ui` (a UI mod) |
| Current cross_f.rpx | the executable to patch; the label on the right says what it is (vanilla / patched by Sm4shCloneTool, with its clones / not vanilla) |
| Output / project folder | where the package and `sm4shclonetool_project.json` go; use the same folder for every clone of one project |
| Patch anyway | for an executable that is not vanilla because another mod uses the code space after the game's: the clone code then goes after that mod's code (see "The executable") |
| Executable output (1.5) | what the executable patch is written as: **patched cross_f.rpx** (default), **Aroma plugin patch file** (a Wii U with Aroma runs the game's own executable; the plugin patches it in memory), **Cemu graphic pack** (Cemu patches the game's own executable in memory), or all three. See "Without a modified executable". **Rebuild executable outputs** (beside it, 1.5.2) writes the project's clones again for the chosen output without adding a clone; the package keeps the outputs it has (see "Switching the executable output") |

Press **Load / refresh** after changing a folder.

### Fighters tab

Click a **base fighter** in the roster (icons from your UI's `chr_10`, else `chr_00` / `stock_90` / `chr_13`; a `*`
marks your clones, which can be bases too). Each click fills the internal name, Cap name, UI name and title from that
base (`<base>clone`, or `<base>clone2`, `3`, ... when taken; 1.5.2: picking another base replaces the names of the one
picked before). Then fill in:

| field | what | rules |
|---|---|---|
| Internal name | the folder and file name: `fighter/<name>/`, `fighter_param_vl_<name>.bin`, `<name>.mscsb` | lowercase letters / digits, 2-16, not taken |
| Cap name | the capitalised file name (`snd_se_<Cap>.nus3bank`, `Fin<Cap>` effects) | a capital, then letters / digits |
| UI name | portraits (`chr_00_<UiName>_01.nut`) and text labels (`MmelCharaN_01_<UiName>`) | a capital, then letters / digits, no spaces, not taken |
| Title | the name the game shows (the character select, results); capitals version made for you | any text |
| Title line | the line under the name (`MmelCharaA_NN_<UiName>`, every costume: the character select and the screens that show a fighter's title, the Boxing Ring's included as far as traced: the game builds this label from the UI name in one place, `0x10156228`); empty = the base's text | any text |
| Series icon id | the series emblem (the base's by default) | number |
| Costumes | how many costumes the character select offers (the base's by default) | 1-16 |
| Fighter kind / Character id | filled in: the next free kind (from 0x41) and id (from 59) | they must be consecutive; the tool checks every database, name table and label |
| CSS: place after | the character the clone comes after on the character select (name or id) | see "Character select placement" |
| CSS: or first sort key | the sort key itself, instead of "after" | 1-126 |

**Options**

- **Custom moves**: the clone owns its base's custom moves (the save data's owned-move bits are per character; the
  patch maps the clone's id to its base's), and gets the Customize menu's names / icons (`ui/message/menu.msbt`,
  `spi_10_<UiName>_*`) when your files have them.
- **Victory fanfare and KO voices**: the clone's records in `sound/config/bgm_fighter.fbb` and
  `commonsoundtable.csb` (the base's). Without them the clone has no fanfare and no KO scream.
- **Own articles**: select the base's articles (its projectiles and items, e.g. Fox's `blaster`) the clone should own
  as new weapon kinds (0x185 on): their files then load from the clone's own folder (`fighter/<name>/model/<article>`,
  `script/animcmd/weapon/<article>`, ...) so you can change them without changing the base's. Articles not selected
  keep loading from the base's folder.
- **Fully independent clone (recommended, on by default)**: turns on the three below, so the clone shares no
  file, bank or article with its base:
  - **Own sound bank**: its copies of the base's sound banks (`snd_se_<Cap>`, `snd_vc_<Cap>` ...) get their own
    bank ids and their own soundlabeltable rows (`sound/config/soundlabeltable.bin`), and every sound id in its
    ACMD scripts (body and own articles) moves to its rows: editing its banks changes only the clone. The sounds
    are byte-for-byte copies (nothing re-encoded). Sound ids inside MSC scripts are not moved (the tool can't read
    MSC): a clone whose MSC plays sounds by id keeps the base's for those.
  - **Own effect bank**: the clone's effects (`effect/<name>/`, ids `0x3KK....`) are its own and the base's bank is
    no longer loaded with it. Its own articles' effects move to its bank too; an article it doesn't own keeps the
    base's effects, which then only show when the base is in the match.
  - **Own articles (all)**: every article of the base (its article list) becomes the clone's own weapon kind, with
    its files under the clone's folder. Without an own sound bank the articles keep the base's sounds.
- **In the random select**: whether the character select's random pick can choose the clone (on by default).
- The announcer call, victory fanfare, Kirby's copy, name plates and languages: the **Fighter extras** tab (below).

### Fighter extras tab (1.3)

For the clone in the Fighters tab:

| section | what | default |
|---|---|---|
| Announcer call | the character select's call and the results screen's "... <name>!": **own copy** of the base's call (new tones and labels in `sound/se/snd_se_narration_characall.nus3bank`, its 16 ids in `ui_sound_call_voice_db.bin`, and the executable's results call for its kind), **share** the base's, or **import WAV** (encoded to the game's DSP-ADPCM by the tool). **Preview** plays the WAV or the base's call | own |
| Victory fanfare | **own copy** of the base's fanfare (a new BGM: `sound/bgm/snd_bgm_<base fanfare>_<Cap>.nus3bank`, a `bgm_property.mpb` entry, its `bgm_fighter.fbb` record), **share**, or **import WAV** (stereo, the BGM rate). The music after the fanfare is the mode's, the same for every fighter | own |
| Kirby's copy | **Kirby copies the clone** with its base's copy ability (on), with its **own hat and copy motions** (`fighter/kirby/model/<name>cap/`, `motion/<name>body/`: copies of the base's, so you can change them; or the base's), or **import a hat model folder**. **Show hat** names the base's hat / motion folders and whether your data has them. **Own copy scripts** (1.4): Kirby's copy of the clone runs scripts of its own (new entries in Kirby's `motion.mtable`, copies of the base's copy scripts with the clone's effects and sounds; their names in `Sm4shCommand_names.txt`). Kirby's copy voices come from the clone's own `snd_se_vc_Kirby_copy_<Cap>` bank (1.4: its own bank id, so base and clone copy voices both load in one match) | on, own, own scripts |
| Names in every language | the clone's title and title line (the character select, results, the Boxing Ring's screen) in each language your data has (`data/ui/message/melee.msbt` and the region folders beside it, `data(us_fr)/` ...): the typed ones, or a language's own (select it, type, **Set**) | the typed title |
| Name plates | the plates' text (default the title; `\n` for your own line break) and lines (auto: two from 12 characters with a space, as the game does), the **font** for each text type (name plates, titles, other text pictures): the bundled DFMincho-SU / DFGothic-SU, a font in your data's `ui/font/` ("game": a UI mod's .ttf), or **Choose font file...**. The preview draws chrn_40 / 11 / 12 as the game's plates look (small capitals, outline, drop shadow, the base plate's colours) | bundled Mincho |

### Voices tab (1.3)

For a clone already built in the project: every line of its own banks by category (taunt, victory (the lines its
win poses' scripts play), hurt, KO, attack, special, jump, ledge, cheer, Kirby copy, other), **Preview**,
**Replace with WAV...** (the selected lines), **Import a folder of WAVs** (each WAV named like a tone: the full name,
`snd_vc_<Cap>_appeal01.wav`, or the part after the bank's name, `appeal01.wav`). The tones are written into the clone's
own banks in the package (the base's files are never touched). Lines the game plays from its code by the base's ids
(KO screams, damage voices, MSC scripts, the voice sequences) play these same tones: the clone's banks answer for the
base's ids (see "The executable").

**Portraits**: by default the clone gets every portrait the base has in your UI (`chr_00`, `chr_10`, `chr_11`,
`chr_12`, `chr_13`, `chr_40`, `chr_70`, `chr_90`, `chrn_11`, `chrn_12`, `chrn_40`, `chrn_41`, `stock_90`), renamed and
with **new texture ids** (the game shows a texture id once). To use your own art, pick the set and the costume number
and **Import PNG...**: the picture is resized to that set's size and encoded in its format (the base's file, or
another character's file of that set when the base has none). One-file sets (`chr_10`, `chrn_*`) use costume 01.

**Character select preview**: the select screen drawn from your files with every clone and the planned one
(highlighted): your portraits, and your UI's layout when it has `lumen/chara/chara.lm` (see "Custom UIs").
The line under it says the clone's slot ("slot 30 of 62") and any layout problem.

### Stages tab

Click a **base stage**, then:

| field | what |
|---|---|
| Folder name | `stage/melee/<Name>/`, `stage/end/<Name>/` (the Omega form), the icons `stage_10_<Name>.nut` ...; a capital, letters / digits / `_` |
| Title | `MmelStageN_<Name>` (the shown name) |
| Series line | `MmelStageG_<Name>` (empty: the base's) |
| Stage select page | 1, or 2 (the DLC page). Page 1 has 48 slots and 47 stages: room for one clone; more go on page 2 |
| Cosmetic id | filled in: the next free stage-select id (from 0x38) |

**Stage icons**: the base's (`stage_00`, `stage_10`, `stage_11`, `stage_12`, `stage_30` ..., page 2's
`append/stage/stage_13`) with new texture ids, or **Import PNG...** per set. The song list (My Music) is the base's.

**Stage select preview**: pages 1 and 2 in stage-select order with the icons you have, the clone highlighted.

### Import tab (2.0)

![Import tab](screenshots/gui_import.png)

Pick the **fighter to import into** (a vanilla fighter by its folder name, or a clone of the project), then add items
to the import list; **Check** / **Build** (below) build them with the clones (the package and the executable patch):

| section | what you give | what it makes |
|---|---|---|
| Animation | a name (its script name), an `.omo`, `.fbx` or `.dae` file, optionally a motion to copy the scripts from (its number `0x50` or its script name `Attack11`), "loops", a part animation (`lhand`, `rhand`, `<name>pt1` ...: an `.omo`, or that part's bones of an `.fbx` / `.dae`); for an FBX / COLLADA file its take / clip, a frame range and a scale (all optional). **Check file** shows what the conversion finds | a new motion kind (printed: the fighter's motion count + n): the animation in its `motion/body/main.pac`, an entry in `motion.mtable`, a script in game / effect / sound / expression.bin (empty, or the copied motion's), its vl group 1 entry, its names for Sm4shCommand; the executable's motion table grows |
| Effects | a source fighter (**List** shows its bank's entries) or any `.efc` file, the entries to copy, a new name | the emitter sets (with their textures, shaders, key animations, meshes, effect models) in the fighter's bank, one `.efc` entry each: new effect ids `0x3KK0nnnn` (printed) |
| Sounds | a WAV (or an IDSP), the bank (`se` / `vc` / a bank file), a tone name, an alias, the volume, "loops" | a new tone of the bank (and its costume banks), a new label of its soundlabeltable row: a new sound id (printed), the alias in Sm4shCommand's aliases file |
| Article | a new name, the article it copies (any fighter's: pick the fighter, then its article), its max instances | a new weapon kind owned by the fighter, its files copied under the new name, its effects / sounds moved to the fighter's banks: a new article id (printed) |

The right side lists what is waiting to be built and what was imported into that fighter so far (with the ids).

The animation file picker (2.1) lists `.omo`, `.fbx` and `.dae` files (its other choices: each type alone, all files):

![Animation file picker](screenshots/gui_import_picker.png)

### Plan, Check, Build

- **Add to plan** queues the clone (several fighters and stages build together); what is in the form is included too.
- **Check** validates everything (names, ids, kinds, labels, the executable) and lists the files it will write and the
  executable patches. Nothing is written.
- **Build** writes the package (log below), then checks it: new texture ids unique against your UI, portraits
  decodable, the executable re-read.
- **Open output** opens the output folder.

## The package and how to install it

The output folder holds:

```
INSTALL_TO_data/     every file the project's clones add or change, laid out like data/
INSTALL_TO_code/     cross_f.rpx (output "patched cross_f.rpx", the default)
INSTALL_TO_sd/       (1.5, output "Aroma") for the Wii U's SD card: the plugin and this project's patch file
INSTALL_TO_cemu/     (1.5, output "Cemu") graphicPacks/Sm4shCloneTool_Clones/: rules.txt, patches.txt
README.txt           what is in it and how to install it
sm4shclonetool_project.json   the project (keep it to add more clones later)
```

1. Copy the contents of `INSTALL_TO_data/` over your data folder (or add them to your mod with Sm4shExplorer). In
   Sm4shExplorer, set every packaged folder that gets a new file (`ui/replace/chr/chr_*`, `ui/replace/stage/stage_*`)
   to **Pack this folder** before rebuilding the patch, or the game reads past the pack and crashes on the select
   screen.
2. The executable, one of:
   - **patched rpx**: replace `code/cross_f.rpx` with `INSTALL_TO_code/cross_f.rpx`. Keep a copy of the old one.
   - **Aroma** (a Wii U running Aroma): copy the contents of `INSTALL_TO_sd/` to the root of the SD card
     (`wiiu/environments/aroma/plugins/sm4shclonetool.wps` and `wiiu/sm4shclonetool/<title id>.patch`). Keep the
     game's own cross_f.rpx.
   - **Cemu**: copy `INSTALL_TO_cemu/graphicPacks/Sm4shCloneTool_Clones/` into Cemu's `graphicPacks` folder and enable it
     (Options > Graphic packs > Super Smash Bros. for Wii U > Mods). Keep the game's own cross_f.rpx.

The package is **cumulative**: each build of a project holds all of its clones and only files that differ from your
data folder, so it installs over your current install whether or not you installed an earlier one. To add another
clone later, use the same output folder and give the tool your **current** (patched) cross_f.rpx: it adds the new
clone to the ones already there.

## The executable

- **What is patched** (only what new slots need; nothing else of the game changes):
  - fighter kinds: the per-kind tables (names, sizes, sound classes), the six fighter-kind switches, the per-kind arrays
    of the parameter manager (moved to a larger copy), the kind-count bounds (random pick, sound banks, AI files,
    resource holders), the character-name table, the save's per-character records for the new ids, the victory
    fanfare / KO voice name tables; each clone gets its base's native code (specials, articles) and its own descriptor;
  - the base's effect banks load with the clone (its articles' effects use the base's ids);
  - own articles: new weapon kinds (tables, switches, descriptors, the clone's article list);
  - custom moves: the clone's id owns its base's moves;
  - stages: the stage-kind table (new kinds 0x80 + 2i / 0x81 + 2i), the stage-select names, the page-2 checks;
  - (1.3) sound: the clone's own banks answer for its base's bank ids (the SoundModule set-up's aliases, so sounds the
    game plays from code by the base's ids play the clone's tones); the results screen's announcer call for its kind;
    Kirby: a clone is copied as its base's kind, with its own hat / copy-motion folder names and Kirby-copy voice bank.
  - (2.5) stage motion: on the stage clones' kinds, the generic stage's update moves each collision bound to an
    animated part with its bone (see "Stage motion (2.5)");
  - (1.4) Kirby's copy scripts: the per-kind script lookup (`0x02E42518`) gives Kirby, while he holds a clone's copy,
    the clone's own `motion.mtable` entries for the copy's motions; the clone's own Kirby-copy bank id answers for the
    base's (`0x033EC060` from Kirby's copy-handle finder); the online session's announced-fighters set leaves the clones
    out (`0x0301CB78`).
- All of it lives in the free code space after the game's code (`0x04B78000`-`0x04BB8000`, inside the game's own code
  region), plus the words it hooks in place.
- **How the tool knows your executable**: before patching it checks every word it will hook against the game's
  original (several hundred words: switch bounds, table readers, counts, call sites) and that the code space after
  the game's code is free. That is "vanilla" for the tool. Its SHA-1 is shown too: the game's v288 file is
  `a4cc56d89726c480637c20bea992a9afe8ee9ad9` (tested on it in 1.3; 1.1 / 1.2 were tested on a stand-in rebuilt from a
  modded executable).
- **The marker**: a patched executable carries a block at `0x04B78000` starting `Sm4shCloneTool` with the list of
  clones and the original of every word the tool changed. Given that executable again, the tool puts the originals
  back in memory, adds the new clones to the list and patches from scratch: cloning again **adds** to the clones and
  never stacks patches; patching with the same clones twice gives the same file. Old clones keep their kinds and ids.
- **Another mod's executable**: if one of the words the tool hooks was changed by another mod, the tool refuses (the
  two patches would collide). If only the code space after the game's code is in use, **Patch anyway** puts the
  clone code after that mod's code (and grows the code region): use it only if you know that mod.

## Without a modified executable (1.5): the Aroma plugin and Cemu graphic packs

The same patch the tool writes into cross_f.rpx can be given to a loader that patches the game **in memory** when it
starts, so the game's own executable stays installed:

- **Aroma plugin** (a Wii U with the Aroma environment): `sm4shclonetool.wps` (in the tool's `aroma/` folder, with its
  source; one binary for every project) reads this project's patch file from `sd:/wiiu/sm4shclonetool/<title id>.patch`
  at every start of Smash 4, checks that the game is v288 and that every word the patch changes holds the game's
  original (one difference and it patches nothing: another mod, or the patched rpx installed as well), copies the code
  into its own memory (a 512 KB + 64 KB reserve in its `.bss`, which Aroma allocates when it loads the plugin: about
  50 fighter clones; a project whose cave is bigger gets a warning at build time, and the plugin can be rebuilt with
  more), makes the hooks through Aroma's FunctionPatcher module (2.3: the plugin's memory is out of the game's
  branches' reach) and writes the other words through Aroma's kernel access. A notification says "clone patch applied"
  or why not. `python cli.py patchinfo --patch FILE.patch --exe cross_f.rpx` says what a patch file holds and whether
  that executable matches it. Details, the file format, building the plugin: `aroma/README.md`.
  **Needs Aroma with a plugin loader (WiiUPluginLoaderBackend) from May 2024 or later** (v0.3.3 on; the plugin is
  WUPS 0.8.1). If Aroma shows "Failed to load plugin: .../sm4shclonetool.wps", read the end of the line: "...
  Incompatible version." means the loader is older than that (update Aroma); the bare message means the loader could
  not place the plugin in memory (out of plugin memory: remove some plugins; or a plugin older than 2.1.1). See
  `aroma/README.md`, "When Aroma does not load it".
- **Cemu graphic pack**: `patches.txt` (Cemu's Cemuhook-style patch format, which Cemu reads) and `rules.txt`;
  `moduleMatches` is Cemu's checksum of the v288 executable as Nintendo ships it (`0x63FAA900`; also the given
  executable's when it is another vanilla copy, e.g. decompressed). Cemu places the code cave; every word that depends
  on where is written as an expression of the cave's symbol.

How: the patch is made **relocatable**. The tool's code normally sits at `0x04B78000` after the game's code, where
neither loader can put it (the console maps the code region the executable asked for, read-only to the game; the
patched rpx asks for more). The tool generates the patch at its base and at probe bases and classifies every word that
changes with the base (a cave address as data, the high / low half of one, a branch between the game and the cave):
anything else, or a table that does not predict the generators' own output at another base, stops the export. The
cave's calls and jumps back into the game go through small veneers whose scratch register is checked to be free at
the target. The game's hooks into the cave: in Cemu absolute branches (Cemu's cave is below `0x02000000`); with the
Aroma plugin (2.3) FunctionPatcher hooks (its memory is at `0x80000000` and up), whose jump stub clobbers r11 and ctr:
the tool proves both unused at every hook (a `b` hook: written before they are read from its target on; a `bl` hook:
the same from the hook, the cave code followed and back into the game; a `b` hook on a called function's first word:
by the ABI) and stops the build if one is not.

What is verified (tests on the game's v288 executable): applied at the tool's own base, the patch set gives the patched
rpx's memory image byte for byte; relocated where the plugin puts it (2.3: at `0x8xxxxxxx`, every hook through a
stand-in of FunctionPatcher's jump stub) and where Cemu would (any 256-byte-aligned address), the tool's emulations of
the hooks (the results announcer call, the sound aliases, Kirby's copy, the random select, the online helper, the
stage random, the custom moves) behave as on the patched rpx; the plugin's own C code, built for a PC with a stand-in
FunctionPatcher, writes the same words, hooks and cave and refuses a changed word, a damaged file, another title or
update, a 2.2 patch file, a hook FunctionPatcher refuses (removing the ones added); the Cemu
files pass a strict parser of the syntax Cemu's parser accepts. (2.4) With the game's code at 0x0C000000 and its data
moved as well, every relocation of the executable applied as the console's loader applies it: the plugin's search finds
the game (and refuses when it is missing, found twice, or its moved words disagree), the plugin's C code writes the
same words, hooks and cave as the Python reference there, and the emulations (the extras, the random select, the
custom moves, the importer's tables, articles and vl hooks) behave as at the link addresses; the same for the patched
rpx moved by its own relocation entries. **Not confirmed on a console or in Cemu** (see "What is not confirmed in
game").

**The patched rpx on a console.** The tool's code space holds data the game writes while it runs (the character
select's random pools, Kirby's copy table, the new characters' records). In the patched rpx that data is in the code
region, which the Wii U maps read-only for the game (Cemu does not enforce it): on a console the patched rpx would
likely fault at the first such write (e.g. the character select's random pick); not tested. The Aroma plugin keeps
the whole code space in its own memory instead. Use the patched rpx with Cemu, the Aroma plugin on a console.
(2.4) The other half of the problem is fixed: a console loads the code at 0x0C000000 and moves every address the
executable's relocation table names, which until 2.3.6 did not include the tool's own words (its code space's
addresses, its copies of the game's tables, its jumps into the game). 2.4 adds a relocation entry for each of them
(and grows the file info's tempSize, the loader's room for the relocation tables, by as much): the tests move the
patched rpx with its relocation table as the loader does and run the emulations on it. The read-only code region is
still the reason it is for Cemu; a console's loader has not loaded a 2.4 patched rpx yet (its relocation entries and
tempSize are not confirmed in game).

### Switching the executable output (1.5.2)

A project built for one way of running the clones can be built for another at any time: e.g. built for the SD card
(Aroma) and later for Cemu, or as a patched `cross_f.rpx`. Choose the output and press **Rebuild executable outputs**
(`python cli.py outputs --data DATA --out OUT --exe EXE --exe-output cemu`); the project's clones are written again for
it, no clone is added. The package **keeps** the outputs it already has, and every build (a new clone too) makes each
of them again, so none is left with an older set of clones. To drop one, delete its `INSTALL_TO_code`, `INSTALL_TO_sd`
or `INSTALL_TO_cemu` folder. The executable read can be the game's own or the one this tool patched (also the package's
own `INSTALL_TO_code/cross_f.rpx`, which a switch no longer deletes); the outputs are the same either way. Install only
one of them in the game.

## Stage motion (2.5)

A stage clone is the game's generic stage (StageBaseCafe; StageBaseEnd for Omega): its own models, collision and
parameters, none of the original stage's code. The game plays any animated (`dyr_`) part's animation there, but only a
stage's own code moved collision, so a moving platform's collision stayed put. 2.5 adds that to the generic stage's
update, for the tool's stage clones:

- **Which collision moves**: a collision with the lvd's rig flag (it is filed in a *link* named by its subname when the
  stage loads) whose link names a model folder of the stage (`dyr_MovePlate_01`), when that model has a skeleton
  instance. It follows the model's first bone, or the bone the collision's joint index names (the lvd entry's `unk3`;
  Sm4shEasyStageEditor writes it for a part's second and later bones). Its points are that bone's local space: the
  lvd's points relative to the entry's start (use_start), the start being the bone's rest place. That is how Kongo
  Jungle 64's moving platforms are written, so a copied one now moves with its model.
- **How**: every frame, after the base update (which plays the models' animations), for each such link: the bone's world
  matrix (the skeleton's own), then its translation, rotation (atan2 of its first column) and scale (its first two
  columns' lengths) given to the link's grounds through the game's own function (`0x0315F0A0`), as the game's object
  that binds collision to a model joint (`0x0312CD5C`) does. The ground manager places every vertex at position +
  rotation x (scale x point), copying its previous place first: the moving-ground carry, so a fighter standing on it
  rides it.
- **What doesn't move**: vanilla stages (the same update; the patch checks the stage's kind first), a collision whose link
  names no model of the stage (Battlefield's Omega `Ring`, a collision nobody bound), a model without a skeleton
  instance, a joint index the skeleton doesn't have.
- **The hook**: StageBaseCafe's update `0x02D1CF9C` calls the base update with `bl 0x031415C8` at `0x02D1CFDC` (Omega's
  update `0x0264CEBC` calls `0x02D1CF9C`); that call goes to the patch's code, which makes it and returns its result. It
  is checked to be the game's word (the tool refuses another mod's executable that changed it), lives in the code
  space's "stage motion" part (1 KB, only when the project has stage clones), keeps no state, and is in every output.

Tested (`tests/stage_motion_test.py`, in unicorn on the game's v288 code; also on the patch relocated as the Aroma plugin
and Cemu place it, and with the console's addresses, `tests/patchset_test.py`): a bound line built by the game's ground
maker and placed as the stage load places a rigged collision follows its bone each frame through the generic update
itself (a 40-frame circle, a rotation and a scale, a second bone), a fighter's own collision step lands it on the
platform and the platform carries it, a vanilla stage's update moves nothing, a stage clone without bound collision is
unaffected. Not seen in a game yet (see "What is not confirmed in game").

## Stage gimmicks (2.6)

The game's stages make their hazards in their own code; a stage clone (the generic stage) had none of them. 2.6 makes
the ones whose workings are the game's generic objects, from the stage's collision file (`param/*.lvd`), on the tool's
stage clones:

- **Ladders**: a general rectangle tagged `_tag_LDRnnnn...`: the game's GconEventLadder, its bottom at the rectangle's
  bottom centre, its top at its top, the climbable area the rectangle (as Angeland and 75m set theirs up: its data,
  place, activation).
- **Springs**: a general rectangle tagged `_tag_SPRnnnn...`: the game's GconEventSpring at its centre, the rectangle its
  area (Flat Zone X's is 24 x 8); its **power** is the x of a general point with the same tag (`_tag_SPRnnnn`), the
  game's own 2.0 without one (Flat Zone X sets 3.5).
- **Water**: a general rectangle tagged `_tag_WTRnnnn...`: a GconArea with the game's water data (Delfino Plaza's:
  "water on", static), the rectangle the water.
- **Spikes / lava / frostbite floors** (surface kinds 0x12 / 0x13 / 0x14): the game asks the stage for their attack when
  a fighter touches one; the generic stage has none (they don't hurt). On a stage clone whose file has a general point
  `_tag_DMG000k` (k = 1 spikes, 2 lava, 3 frostbite; x = damage, y = angle, z = knockback growth) and optionally
  `_tag_DMK000k` (x = base knockback, y = set knockback, z = effect), that type hurts with the generic stage's own
  attack (its default floor attack) carrying those values. Without them, as before.
- **How**: two hooks, checked to be the game's words: the floor call's dispatch (`0x0314279C`) and the end of the
  generic stage's setup (`0x02D1CF64`, every stage class calls that setup first, then makes its own gimmicks: the same
  moment). Both act only on the tool's stage kinds; the code lives in the code space's "stage gimmicks" part (2 KB,
  only with stage clones; the parts after it start 2 KB later than 2.5's), keeps no state (the game owns and deletes
  the objects), and is in every output.

Sm4shEasyStageEditor 1.7 writes all of these (Stage > Add gimmick > Ladder / Spring / Water, a spring's Power, Stage >
Damage floors). Tested (`tests/stage_gimmicks_test.py`, in unicorn on the game's v288 code, and relocated as the plugin,
a console and Cemu place it, `tests/patchset_test.py`): the floor answers through the fighter's call, the setup making
the game's own objects with the vanilla stages' data, their areas read back with the game's own getters as a fighter
reads them; vanilla stages untouched. Only the battle object system under the objects was stood in for. Not seen in a
game yet (see "What is not confirmed in game"). Not done: other stages' own hazards (conveyors, barrel cannons,
breaking platforms, wind, enemies): each is its own stage's code (Sm4shEasyStageEditor's README, "Hazards in game").

## Stage hazards (2.7)

The rest of the hazards a stage clone can have, from its collision file, each the game's own code (the trace with
every address: Sm4shEasyStageEditor's internals doc, "Gimmicks, part 3 (1.8)"):

| tag (general rectangle / point) | in game | its values (a general point with the same 12-character tag: x / y / z) |
|---|---|---|
| `_tag_CNVnnnn` rectangle | a conveyor: a GconArea with the gimmick module's third area kind, kind 4 (Mario Maker's, Peach's Castle 64's) | speed (a frame; negative: to the left; 0.5) |
| `_tag_WNDnnnn` rectangle | wind: the same with kind 2 (a directional push the fighter also takes as wind), any angle | strength; angle (degrees) |
| `_tag_BRLnnnn_NAME` rectangle | Kongo Jungle 64's barrel cannon class (`0x023ED76C`, its data `0x023EE9C4`), its models `NAME_in_set` / `NAME_set` / `NAME_move_set` (made only when the three are on the stage); its capture area the rectangle's size | launch angle (80); power = the launch's base knockback (100); frames to auto-fire (240; 0: the player's own) |
| `_tag_HRTnnnn_LINK` point | the link's attacking damage shapes hurt: StageBase's own attacking gimmick (`0x03129A90`) with the attack | damage; angle; growth (and `_tag_HRKnnnn`: base, set knockback, effect) |
| `_tag_HITnnnn_LINK` point | the link's damage shapes take hits (`0x03133A8C(0, 0, 2, 1)`, `0x03134014`): out of life, the link's collision off and its model hidden, or a trigger | life; frames to come back (0 never); trigger: kind x 10000 + number (1 falling, 2 breaking platform, 3 these) |
| `_tag_BRKnnnn_LINK` rectangle | a breaking platform: hurt spheres along the rectangle; out of life or hits, the link's collision off and its model hidden | life (damage; 0: hits); hits; frames to come back |
| `_tag_FALnnnn_LINK` rectangle | a falling platform: Mario Maker's donut block's landing callback on the link's grounds; it shakes, falls (0.1 faster a frame, carrying its riders), is gone at y -200, comes back | delay; frames to come back (300); top speed (3) |

- **How**: the setup hook (2.6's, `0x02D1CF64`) makes them; a third hook, the generic stage's update's epilogue
  (`0x02D1D0E8`, `mr r3, r31`, checked to be the game's word), runs the platforms and damage shapes each frame. On the
  tool's stage kinds only. Each one's state is kept in its own lvd element (bytes the game leaves unused); the part
  is still free of data, so it works where a console's loader keeps the code read-only.
- **Tests**: `tests/stage_hazards_test.py` (run_all on build 3, and patchset_test on every relocated image): the
  conveyor and the wind made with the file's values and pushing a fighter's area through the game's own reader
  (`0x02BFC1C8` -> `0x020014A4` -> `0x03137008`: its KineticModule told energy 2 and the vector); the barrel made by
  Kongo Jungle 64's class with the models, data and event 0xA, taking a fighter (its message 2) and launching with the
  file's angle and power (message 4's attack); the hurting gimmick's attack (every byte but the file's values
  StageBase's own); damage shapes and platforms breaking at their life / hits, a trigger, coming back after their
  frames through the stage's update; the falling platform's callback told through the game's own contact pass, its
  delay, fall, end at y -200 and return; vanilla kinds and kinds past the tool's untouched.

Not done: the radial wind (kind 3: Hyrule Castle 64's tornado), the Great Cave Offensive's own wind code, enemies.

(2.8) The falling platform row now reads: Mario Maker's donut block's own steps (`0x0248B000`) and values: stood on
for its delay (60) while it shakes, a pause of 10, then `0.05 t^2 / 2` up to its top speed (1.0), then that speed a
frame; delay, frames to come back (300), top speed. "Stage animations (2.8)" below has where the values come from.

## Stage animations (2.8)

A stage part's animation (what the game plays for a model folder: its `.omo`, and its `model.mta`) once, or from an
event, on the tool's stage clones (the trace: Sm4shEasyStageEditor's internals doc, "Motion, part 3 (1.9)"):

| tag | in game | its values |
|---|---|---|
| `_tag_ANMnnnn_<folder>` point | the part's animation: once (its bones' and materials' loop off, stopped at their end by the game's own update: `0x0315949C`, `0x03159458`, `0x031593D8`, `0x03159364`), and / or held at frame 0 until its event (`0x03159060`, model `+0x118` bit 31), then started (`0x0315871C`, `0x031593FC`, `0x031592B4`): Kongo Jungle 64's barrel's own sequence | x the event (0 the match's start, 1 after y seconds, 2 a fighter touches area y, 3 a fighter lands on platform y, 4 the 1.8 hazard of code y is set off, 5 animation y ends); y its value; z 1 once |
| `_tag_AREnnnn` rectangle | an area that tells who touches it: a GconArea with water data that is off (Port Town Aero Dive's machines); who is in it read with `0x03128B08` / `0x03128C0C` (a fighter's entry, not an item) | |
| `_tag_STPnnnn_LINK` point | the link's grounds call back when a fighter lands on them (the falling platform's callback: Mario Maker's donut block's) | |

- **How**: in the stage gimmicks part after 2.7's code; 2.7's code reaches it through four words (the setup's
  rectangle / point dispatch, the tick's and the trigger's last branches) and its falling platform was rewritten (it
  is the part's last function). Each animation's state is in its point's unused bytes, as 2.7's hazards'. A damage
  shape's trigger `4 x 10000 + n` starts animation n.
- **The donut's values**: the donut reads Mario Maker's own param block (stage `+0x1140`, handed to every course object
  as `0x0247F1A8`'s r5), which the stage fills from `param/stage/MarioMaker_f_stdat.bin` (`0x030BCF84`, name at
  `0x10158FDC`) with its deserializer `0x02477314`: its first format string (`0x10063D3C`) reads the file's first 52
  values as words to `+0x00..+0xCC`, so the block's `+4i` is the file's value i. The donut's `+0x6C` .. `+0x84` are
  values 27-33: delay 60, acceleration 0.05, top speed 1.0, an effect's distance 20, shake 20 frames (its pause before
  the fall half that), the shake's period 4 and amplitude 0.5 (x 0.5). The stage folder's `MarioMaker_f_stprm.bin`,
  `_Uki_stprm.bin` (the generic stage parameters, `stage +0x2F4`) and `MarioMaker_vadat.bin` (`stage +0x1368`) are not
  where they come from. They are the executable's defaults; a falling platform's own x / y / z still override the
  delay, the return and the top speed.
- **Tests**: `tests/stage_anim_test.py` (run_all on build 3, and patchset_test on every relocated image): once (stopped
  by the game's own model update at its end), a wait of 2 seconds, another animation's end, an area (no fighter, an
  item, a fighter), a platform (the landing callback), a 1.8 hazard (a falling platform landed on, a damage shape's
  trigger), a model without bones (its materials once), vanilla kinds untouched; `tests/stage_hazards_test.py`'s
  falling platform: its delay counted only while stood on, its shake, pause and the donut's fall curve frame by frame,
  and (with the data's param folder) the values against `MarioMaker_f_stdat.bin`.

## Stage extras (2.9)

On the tool's stage clones (the trace: Sm4shEasyStageEditor's internals doc, "Ready-made hazards (1.10)"):

| tag | in game | its values |
|---|---|---|
| `_tag_TWV0001`..`_TWV0010` points | Hyrule Castle 64's tornado: its params block (the stage's `+0x1144` on Hyrule Castle 64, `0x023E7DFC`) built from them, then its manager `0x023E9170` (path, models `dyr_twister_set` / `stc_twister_p_set` / `stc_twister_stone_set`, twister `0x023E8C94` with its event area 0x1F), run each frame (`0x023EA54C`) and deleted with the stage (`0x023E7FD8`) | x / y / z in order: Hyrule's 22 stdat words (wait min / max, active min / max, speed, still, hold, offset, spin, period, radius, height, 5 launch values, 5 model-animation frames), then the catch area's 3 points |
| `_tag_TWA000k` / `_tag_TWB000k` points (k 1-4) | a segment of its path (it picks one at random each time it comes, goes back and forth along it) | the start's x, y and first value / the end's x, y and second value |
| `_tag_ANM` point, z bit 1 | (2.8's animation) restarts from frame 0 each time its event comes again | z 2 + 1 once |
| `_tag_ANM` point, x 6 | starts when an item touches area y (a contact of category 4) | |

- **How**: 2.8 filled the stage gimmicks part's 8 KB to 0x1FB0 bytes, so the part grew to **12 KB** (`0x3000`) and
  2.9's code starts at its `+0x2000`: every word of 2.6 - 2.8 stays where it was, the `kinds` part starts 0x1000
  later (its words move: the word diff). 2.8's code reaches 2.9's through four words (the rectangle and point
  dispatch's last `blr`, the tick's `bne` and its `bl t_anim`, now `bl t_anim2`). New hooks: StageBaseCafe's destructor
  (`0x02D1A72C`: the tornado deleted before StageBase's own clean-up) and the fighter's tornado status's three reads of
  the stage's kind (`0x02E5A044`, `0x02E5A6E0`, `0x02E5A86C`: the stage clones read as Hyrule Castle 64, kind 0x74; it
  holds fighters the Hyrule way only there). The tornado's params block is the game's heap's (operator new), freed with
  the stage; its state is in its first values point.
- **Tests**: `tests/stage_extras_test.py` (run_all on build 3, and patchset_test on every relocated image): the part's
  room, the hooks, the fighter's three reads (clone kinds -> 0x74, others unchanged), the tornado's setup (params as
  Hyrule's stdat makes them, its manager, twister, event area 0x1F), its states over 1300 frames (wait, come, active,
  leave, wait), its movement along the picked segment, a held fighter's place and the launch (its messages 0x35 /
  0x37), the destructor, no path / vanilla kinds; restarts (an area touched again, every 0.5 s), the item area event.

## Stage logic (2.10)

On the tool's stage clones (the design and the trace: Sm4shEasyStageEditor's internals doc, "Codable hazards (1.11)";
the internals notes, "2.10"):

| tag | what | its values |
|---|---|---|
| `_tag_LGC0001[_name]` point | the program's header | x 1 (the format), y N (its points, at most 128) |
| `_tag_LGC000n[_text]` points (n 2..N, one after another in one collision file's general points) | the instructions: variables and timers first, then the rules (a rule, its conditions, its actions) | x op x 1000 + its variant (+500: NOT, for a condition), y and z its values, the text a rule's / variable's / part's name |

- **Instructions** (stage_logic_asm.py has the whole table): 1 a rule (variant: 0 each time it becomes true, 1 every
  frame while true, 2 once a match), 2 a variable (y its number 1-16, z its first value), 3 a timer (y 1-8, z seconds
  it runs from, 0 not); conditions 10 time (0 at least y s, 1 every y s), 11 timer y (0 reached 0, 1 running), 12 area
  y (0 a fighter, 1 an item, 2 anything), 13 platform y, 14 hazard y set off (kind x 10000 + n: 1-3), 15 animation y (0
  ended, 1 playing), 16 variable y compared with z (= != < <= > >=), 17 a chance of y percent, 18 sudden death; actions
  30 animation y (0 start, 1 stop, 2 restart), 31 part (0 hide, 1 show, 2 collision off, 3 on, 4 both off, 5 both on),
  32 hazard y off / on (kinds 5 conveyor, 6 wind, 7 hurting damage shapes, 8 spring, 9 water), 33 its value z (0
  speed / strength, 1 direction / angle, 2 damage, 3 spring power), 34 variable y (0 set z, 1 add z, 2 a random whole
  number below z), 35 timer y (0 start at z s, 1 stop), 36 set off y (1.8's trigger codes).
- **The game's calls**: the random numbers are the battle's (`0x02AB9AA8(n)`: RNG instance 0 at `0x105759C0` % n, the
  call Hyrule Castle 64 picks its segments with); sudden death is the battle settings' bit (`0x02FFFF4C()` +0x14
  `0x00100000`: Mario Maker's course setup picks its SuddenDeath pieces with it, `0x0247F248`); a hazard off / on is
  Delfino Plaza's water's pair (`0x03133DFC` / `0x03133DAC`, `0x02D0A814` - `0x02D0A828`); the animations', parts' and
  collision's calls are 2.7 / 2.8's (the model calls, setAllVisible's way, `0x0315EDD8`); a hurting shape's damage is
  its attack set again (StageBase's fill `0x0314C218`, `0x031343CC`); a conveyor's / wind's values are its third area's
  (`+0x184` speed, `+0x188` angle, as 2.7 writes the wind's).
- **Safety**: the setup (2.6's setup hook, the stage clones only) validates the whole program first: each point's tag
  and number in order inside one collision file's list, N within 128, the grammar, every instruction and variant known;
  it resolves every reference (an area, platform, animation, hazard, variable, timer, part / link) and switches off
  an instruction whose reference is missing, with its rule. Each frame (2.7's tick) is one forward pass, no jumps; a
  rule's conditions stop at the first false one (no random number drawn after it); an area's contacts are looked at
  up to 32. It reads only the battle's own state (the stage update's frame rate, the battle's random numbers, the
  battle settings), never the host's time. State: the program's own points (`+0x28..+0x3F` of each element, as 2.7 - 2.9).
- **How**: 2.9's code ended at `+0x26D4` of the part; the interpreter (0x1108 bytes) starts at `+0x2800`, so the part
  grew to **16 KB** (`0x4000`) and the `kinds` part starts 0x1000 later (its words move: the word diff). Six words of
  2.6 - 2.9 changed: the setup's point dispatch (`xr_point`'s `bnelr` -> `bne lg_point`), the tick's (`bne tk_l` ->
  `bne lg_tk`), and four `bl 0x03133E4C` (the spring's, the water's, the conveyor / wind's, the hurting shapes') now
  `bl lg_rs30` / `lg_rs27`, which keep the gimmick in its element (+0x2C) before starting it, so a rule can reach it. No
  new hook.
- **Not done**: playing a stage sound or effect (the stage sound call `0x0312539C(sound object, index, -1)` indexes
  each stage class's own table, `0x023A8914`, and a stage clone's sound object and bank weren't traced: an index past
  the table isn't safe; effects likewise).
- **Tests**: `tests/stage_logic_test.py` (run_all on build 3, and patchset_test on every relocated image): example rule
  sets (a platform that falls every 10 seconds, a lava floor switched on when someone enters an area, a switch with a
  variable, a timer and an animation), the battle's random numbers stepped as the game steps them (and the same twice
  from one seed), sudden death and NOT, collision off / on, hazards' values, the three modes, programs refused, missing
  references, a bounded frame (a 128-point program: about 19,400 instructions in the part), vanilla kinds untouched.
  `tests/stage_extras_test.py` also runs the tornado with Hyrule Castle 64's own values when `$S4CT_HYRULE64` names its
  folder (the user's file).

## Stage enemies (2.11)

The stage file's enemy spawns (general points `_tag_ENMnnnn_<Kind>` at the place, z below 0: facing left; and
`_tag_ENSnnnn`: x the interval in frames, y at most this many of the kind alive, z the first delay; written by
Sm4shEasyStageEditor 1.14) are read **when the executable is built** (`stage_enemies.attach`: the package's
`stage/melee/<name>/param/*.lvd`) into a table in the code space, so the battle's load already knows them. Traced in v288
(the internals notes, "2.11"):

- **The manager**: the EnemyManager (`*(0x102F98A0)`) is made for a battle only when `0x02D9E1F4` says so (Classic's
  boss rounds, the Crazy Hand event, the boss stages 0x1C / 8 / 0x13 / 3: its last test `0x02D9E2DC` `cmpwi r0, 3`).
  Hook A answers yes for the clones' kinds with enemies too.
- **Its category** (`0x02D99FF8` `stw r31, 0x5EC(r3)`, then used to open `param/enemy/<it>`): hook B makes it the
  stage's: **ml** (1) for the bosses, **sm** (2) for the minions (the sm accessor only has the Fortress kinds 0x50-0x5A,
  the ml one 0x50-0x60).
- **Their resources** at the battle's load (`0x02D9A454`): category 1 requests the boss of the stage kind (`0x02DAE314(mgr
  + 0x28, kind)`: model, motion, animcmd, sound, effect, weapons); hook C1 (`0x02D9A4D4`, the `bne` past the four boss
  stages, now a `b` that keeps its `eq` path) requests the clone's kinds; category 2 only sets up the sm accessor:
  hook C2 (`0x02D9A568`, that call) makes it, then requests the clone's kinds. Both set the spawns' timers to their
  first delay.
- **Spawning**: each frame the manager's update calls its step `0x02D9B1A8` (category 1 at `0x02D9B6C4`, 2 at
  `0x02D9B6F8`); hooks D1 / D2 run the spawner first: a spawn whose timer has run out makes its enemy while fewer than
  its "at most" of that kind live (the manager's own counts, `+0x52A + 2 x kind`), then waits its interval:
  `0x02D9BCFC(mgr, &EnemyCreateParam)`, the param as Pyrosphere makes Ridley (`0x024B4248`): kind, variation 0, 1.0,
  the place, the facing (+0x18: 1.0 right, -1.0 left), the placement (+0x20: 1 dropped to the ground for Stalfos, Zima,
  Nabbit; 2 where given for the others).
- **The kinds**: Plasma Wisp 0x57, Darios 0x58, Stalfos 0x59, Zima 0x5A (sm); Yellow Devil 0x5B, Ridley 0x5E, Metal
  Face 0x5F, Nabbit 0x60 (ml). A stage mixing the two is refused (a battle's manager has one category). At most 32 spawns
  a stage.
- **Not offered**: Master Hand, Crazy Hand and the Master Core forms (0x50-0x56: their battles' own sequences make and
  end them); the Smash Run kinds (below 0x50: the behaviour factory `0x02DB94CC` has no case for them); the stages' own
  enemies (PAC-LAND's ghosts, Wrecking Crew's ...: their stage classes' code, which a clone, running the generic stage,
  doesn't have).
- **How**: a new part `stage_enemies` (4 KB) after `stage_gimmicks`, only when a stage has enemy spawns (the `kinds`
  part then starts 0x1000 later: its words move, the word diff); six new branch hooks (A, B, C1, C2, D1, D2), each a
  plain branch the patch set classifies as before (`rel24_to_cave`).
- **Tests**: `tests/stage_enemies_test.py` (run_all's build 4: CloneField with a Stalfos and a Plasma Wisp spawn): the
  game's own test answering for the clone's kinds (and still for the boss stages, and not for others), the category,
  the battle's load (the game's `0x02D9A454`) setting up the accessor and requesting the kinds, the manager's update
  (the game's `0x02D9B554`) making the enemies at their first delay and interval, never more than "at most", with
  their create param; a boss stage (Ridley, category ml) through the same functions.
- **Not confirmed in game**: the enemies were made and run in the emulator only (the game's manager functions around
  the hooks; the enemies' own behaviours not run). Whether a stage boss behaves away from its own stage (its AI's
  idea of the stage's size, Yellow Devil's and Metal Face's entrances) is unknown.

## Stage forms (2.12)

A stage clone runs the game's generic stage (StageBaseCafe), whose set-up loads every `*NN.lvd` of the folder and leaves
**every one's collisions on at once**, with the first one's camera range and blast zone: a clone of Castle Siege has its
three rooms' floors together. The transforming stages' own classes switch a form through their base class, and those
calls work on the generic stage too (run in the emulator on a clone's folder): `0x0314AF98(stage, n)` the camera range
and blast zone from record n, `0x0314BC84(stage, n)` only record n's collisions on, `0x0314B054(stage, n)` the area
index (Castle Siege's swap `0x02D0B980` calls the three).

- **The schedule** is read **when the executable is built** (`stage_forms.attach`: the package's
  `stage/melee|end/<name>/` lvd files, `param/` first): `_tag_FRS0000` (x the cycle's frames, y the count) and
  `_tag_FRS0001`.. (x the frame, y the record), written by Sm4shEasyStageEditor 1.16's bake.
- **Hook U** (`0x02D1CFD4`, the generic update's `fmr f31, f1`): `bl fm_tick`: on a stage kind with a schedule its
  clock advances by the frame rate (the models' animations advance the same way in the same update, so the schedule
  stays with the baked parts), wraps at the cycle, and when the scheduled record changes the three calls switch to it
  (at the first frame too: only the first record's collisions on) and `0x03141FCC(stage)` hands its camera range and
  blast zone to the camera manager, as the game's own swaps do (the camera and the out-of-bounds checks read the
  manager's copies, not the stage's); then `fmr f31, f1` as the game's word.
- **Hook C** (`0x02D1A6B8`, the generic constructor's `li r12, 0`): `bl fm_reset`: every schedule from its start (a
  new match), then r12 = 0.
- **How**: a new part `stage_forms` (4 KB) after `stage_enemies`, only when a stage has a schedule (the `kinds` part
  then starts 0x1000 later: its words move); the two hooks are `bl` hooks the patch set classifies as before
  (`rel24_to_cave`; r11 / ctr dead at both, as the Aroma plugin's FunctionPatcher needs).
- **Tests**: `tests/stage_forms_test.py` (run_all's build 5: CloneField with a 600-frame schedule): the game's own
  constructor through hook C, the game's own update through hook U making the three calls with the scheduled record
  at its frames, then the game's push, after which a stand-in camera manager (the game's own setters and getters)
  holds the record's camera range and blast zone, twice round, at half speed, for the Omega kind, and nothing for other
  kinds; Sm4shEasyStageEditor 1.16's `v116_checks.py` runs the generic stage on Castle Siege's folder with the part in
  (the game's own lvd calls: each record's blast zone and grounds alone, and the camera manager holding each record's
  boxes).
- **Not confirmed in game**: emulator only (the push too: how the camera moves to a new range, and a KO at a switched
  blast zone, aren't seen). The schedule's clock counts the generic update's calls from the stage's making (the baked
  animations' clock does too); whether the countdown before GO runs them in step wasn't seen.

## What a clone owns, and what it shares

A fully independent clone owns: its fighter kind and character id; every database row (fighter / AI / amiibo /
Classic / crowd cheer params, character, layout, custom-move, announcer rows); its names; its portraits, stock icon
and name plates (new texture ids); its whole fighter folder (model, motions incl. its victory poses, ACMD, MSC,
AI scripts, sounds, effects, cameras) under its own name; its own sound banks and rows, effect bank and articles
(above); its victory fanfare and KO-voice records; its results-screen loser panel (`param/ui/result_param.bin`,
keyed by its name); its own random-select bit.

Name plates (`chrn_11`, `chrn_12`, `chrn_40`, `chrn_41`: the name drawn as a picture) are drawn with the clone's
plate text in the game's plate style, measured on the game's own plates: small capitals (a capital at full height, a
lowercase letter as a smaller capital; chrn_11 all full capitals) in DFMincho-SU's wide serif capitals, the game's line
split (two lines from 12 characters with a space: "Captain / Falcon"), each line squeezed to the plate's text width,
an outline and a drop shadow, in the base plate's own colours / channels (chrn_11 / 40: yellow letters, green outline
on black; chrn_12: white letters, dark outline), each plate's size and format. Import your own PNG per plate set for
another look. The name text itself (`MmelChara*`) goes into every language's `melee.msbt` your data has (the region
folders `data(xx_yy)/` beside your data folder too; their copies are written to `INSTALL_TO_data(xx_yy)/`).

**Weight and tone (1.4)**, measured on 14 of the game's plates a set: the letters are as heavy as the game's (1.3's were
12-18 % thicker strokes, 21-34 % more fill: a square dilation of 4.5 % of the cap height; now a round one of 0.35-0.4 %,
over the names fill coverage and stroke thickness within 2 % of the game's), the edges as crisp (box-averaged, not
Lanczos-smoothed, which had added a soft halo), the outline round-cornered like the game's (3.5 / 5.5 / 9 pixels for
chrn_12 / 11 / 40) with the game's shadow offsets, the fill / outline in the base plate's raw channel values (the mean
of its block-compressed outline, within 3 of 255 levels; no gradient: the game's letters have none). Another font is
taken to the same weight (DFGothic-SU, much heavier as drawn, is thinned). `screenshots/plates_chrn_12.png` /
`plates_chrn_40.png`: 1.2 / 1.3 / 1.4 / the game, raw channels and as the screen colours them.

Also its own (1.3): the announcer call (select and results), the victory fanfare, its win cameras
(`motion/camera/result/<name>/`), Kirby's copy hat / motions / copy voices, every voice line (its banks answer for the
base's ids the game plays from code), its names in every language, name plates in the game's style.

And (1.4): **Kirby's copy scripts** (game / effect / sound / expression: Kirby plays his copy of the clone from new
`motion.mtable` entries whose scripts are copies of the base's copy scripts, with the clone's own effect ids and sound
rows, so editing them changes only the clone's copy; the executable picks them while that Kirby holds the clone's copy),
hence **Kirby's copy effects** (its scripts call the clone's own effect bank, which is loaded whenever Kirby can copy
the clone: the clone is in the match), and **its own Kirby-copy voice bank id** (both the base's and the clone's copy
voices load in one match; the clone's answers for the base's id too).

**`Sm4shCommand_names.txt`** (in the output folder): the names of the scripts the tool adds (Kirby's copy scripts of
each clone, `<clone><Move>` e.g. `zsscloneSpecialNStart`), in Sm4shCommand's `AnimNames.txt` format: paste the lines
at the end of Sm4shCommand's `AnimNames.txt` to see them by name (the `Name -> folder/File.omo` lines let its Hitbox
Viewer play the copy's animation).

Shared with the base, because that is how a Smash 4 clone works:
- **the base's native code**: special moves, status logic, articles' behaviour, anything the game does for that
  kind in code. The clone's files decide what it looks and sounds like and its ACMD / MSC / params, but its moveset
  structure is the base's. A clone and its base in one match behave like two copies of the base (each fighter keeps
  its state in itself; the kind's static specializer object is shared between every fighter of a kind already);
- **Kirby's copy, as code**: his copy of the clone is granted as the base's copy ability (the base's native copy code:
  the same moves); the files are the clone's (above). With "Own copy scripts" off, his copy of the clone runs the
  base's copy scripts (the base's effects, which show only while the base's effect bank is loaded);
- its Final Smash cutscene assets the game finds by kind (its `camera/final/` and `effect/Fin<Cap>/` are copied and
  renamed; the scene tables per kind are the base's), and a transformation (a clone of Bowser, Wario, Little Mac or
  Lucario transforms into the base's transformed kind);
- the custom moves' unlock bits (the clone owns what its base owns: the save has no room for new characters);
- the stage clones' random switches (see "Game modes").

Not in this version (researched in 1.4, not built: the internals doc says what was traced and what each still needs):
trophies of its own, Palutena's Guidance conversations, Smash Tour data of its own, amiibo rows / assignment, its own
Final Smash scene-table entries and transformed kinds, the mode-by-mode emulation of every mode's set-up.

## Character select placement

The character select lists the characters by their **first sort key** (`ui_character_db.bin`), the DLC characters
after the others, and places them on the layout's faces in that order: the layout file `lumen/chara/chara.lm` has an
arrangement for each count (`num_058`, `num_059`, ...) and the game shows the one for your count. A clone added
"after Fox" gets Fox's key + 1 and every later character's key moves up by one (only that key: the other two sort
keys order other menus and put the clone last). Without "after", the clone goes after every other non-DLC character.

## Game modes

| mode | with clones | how it was checked |
|---|---|---|
| Smash, Special Smash, Training | selectable on the character select, random included; the announcer calls the clone's own call (`0x0294812C`, by character id) | emulated: the random pools (`random_select_test.py`), the results call (`extras_test.py`) |
| results screen | winner call `0x02A65898` by kind: the clone's own (before 1.3 a clone had none), its fanfare record, win cameras by its name, loser panel (`result_param.bin`) | emulated (the call); traced (fanfare, cameras) |
| Classic | its row in `simple_character_db_cafe.bin`; its save records (per character, in memory only) | traced (1.1) |
| amiibo | its learning row (`fighter_ai_nfp_learning_param.bin`); no amiibo can be assigned to it | traced |
| CPU AI | its AI params row and its own AI files | traced (1.1) |
| Boxing Ring | its title line on the ring's screen: `ui/info/aurora_punch_out/`'s builder `0x026552B8` reads `MmelCharaA_<costume>_<UI name>` through `0x030A02A4` (character id, costume): the clone's labels, every costume and language | traced |
| random stage switches | saved: 5 bits a stage at save `+0x38` (12 words, `0x02A517DC`), by the index `0x030A9230` gives a stage (the switch screen's list, DLC stages 9-16); a stage clone has no index (-1): it is always on, and never written to the save. Its "In the random stage select" option is its switch | traced |
| online | (1.4) the two copies of the 96-id available-fighters set (`0x0290D960`, `0x029E6CE0`, the helper `0x0301CAE8`) go into the online session's player record (the network module's object `[0x102F711C] + 0x2E00`, `+0x30`: the fighters this console announces): no clone id is put in it any more (1.3 put ids 59-95 there), so a vanilla peer is never told of a fighter it doesn't have. Whether the online character select then refuses a clone was not seen | emulated (the helper: `random_select_test.py`); traced (the record) |
| All-Star, Stadium (Multi-Man, Target Blast, Home-Run), Trophy Rush, Events, Smash Tour, Records / Vault, replays | **not checked**: their set-up code was not emulated with new kinds (see the internals doc, 1.4). Test in Cemu first; please report any crash with the mode and what you selected | - |

## Custom UIs

Point **Custom UI folder** at your UI (the folder with `message/`, `replace/`, `lumen/`). The tool then:

- copies the base's portraits **from your UI** (a vanilla portrait in a modded select looks out of place), and checks
  texture ids against all of your UI's textures;
- draws the preview with your portraits and, if you have one, your `lumen/chara/chara.lm`: for the new count it reads
  that arrangement's face places. If your layout has no arrangement for the new count, or two faces share a place
  (some custom layouts are only clean up to their own count), the preview and the log say so: add or fix that
  arrangement in your layout before installing (the tool does not rewrite your layout).
- A UI with different files can say so in `sm4shclonetool_ui.json` in the UI folder:

```json
{"css_layout": "lumen/chara/chara.lm", "grid_icon": ["chr_10", "chr_00"], "icon_size": [116, 116],
 "stage_icon": ["stage_10"]}
```

Without a `chara.lm` the preview approximates the grid (the game's own layout file isn't shipped with the tool).

## The importer (2.0)

Everything is written into the package, never into your data folder, and recorded in the project (and the patched
executable's marker), so a rebuild finds each imported item again (same slot, same id) and the package stays
cumulative. A fighter you import into can be a vanilla one (its changed files go into the package: install them like
the clones' files) or a clone of the project.

### Animations: new motion kinds

A fighter's motions are numbered (Zero Suit Samus: 0x000-0x25E; the first 0x211 are every fighter's common ones). Each
motion kind has **an animation** (the executable's motion table for that fighter: the hash of an `.omo` name in
`motion/body/main.pac`), **scripts** (`motion.mtable`: the hash of a script name in game / effect / sound /
expression.bin) and **a vl group 1 entry** (`fighter_param_vl_<name>.bin`, 6 bytes a motion: flags, the cancel frame,
the intangible window). An imported animation gets all three:

- its `.omo` goes into `main.pac` as `<the pack's prefix>Main<code><Name>.omo` (`FitSZerosuitBodyMainZ00NewSpin.omo`:
  the code is the file's own `[A-Z]NN` when its name has one, else `Z00`), a part animation into its pack
  (`FitSZerosuitBodyLhandZ00NewSpin.omo` in `lhand.pac`);
- its motion kind is the next number (printed, and in README.txt); `motion.mtable` gets the hash of `Name`, each of the
  four script files a script `Name`: empty (`Script_End`), or a copy of the motion you named (its hitboxes, effects,
  sounds: a starting point to edit in Sm4shCommand);
- its vl group 1 entry is the copied motion's (or zeros; "loops" sets byte 1 to 6, the looping motions' flags byte);
- **the executable**: a new motion can't play without it. The game never checks a motion number against the
  fighter's count (MotionModule reads `table + 8 x motion` for any number but -1; `motion.mtable` is read the same way),
  so a number past the count would read whatever follows the fighter's table: the tool gives the fighter a grown copy
  of its motion table (and of each hand / prop part table) in its code space and points the fighter's motion info at
  it. Through the patched rpx, the Aroma plugin and the Cemu graphic pack alike.

**Playing it**: the game plays a motion when something asks for it by its number: the fighter's MSC (`MotionModule`
change motion, your MSC edit) or a status the base's native code runs (which only knows the game's own numbers). The
CPU's attack table (`script/ai/attack_data.bin`) has room for motions below 0x611.

### Animations from FBX and COLLADA files (2.1)

An animation made in Blender, Maya, 3ds Max or any other tool can be imported as it is exported: **FBX** (binary or
ASCII, FBX 7.x: 7.0 to 7.7) or **COLLADA** (`.dae`). It must animate the fighter's own skeleton (its
`model/body/c00/model.vbn`, e.g. the fighter's model imported into your tool with its bones): the tool matches the bones
by name, converts the animation and imports it like an `.omo` (a new motion kind, its scripts, names, the executable's
tables). The conversion happens in memory during the build; the files you give are only read.

- **Bones**: by name (FBX: the node's name; COLLADA: its `name`, `sid` or `id`, also `<armature>_<bone>`). Bones in the
  file the fighter doesn't have (Blender's `*_end` leaves, helper bones) are listed and skipped. The fighter's bones the
  file doesn't have keep their rest pose (and a bone's children keep where the file puts them).
- **The convention is detected, not assumed**: the file's rest pose (its bones' static transforms, or its bind pose) is
  compared with the fighter's, and the tool uses the bone-axis correction (the game's own axes; Blender's, whose bones
  are turned 90 degrees about Z; or any other axis-aligned turn) and the scene's axes, unit and placement (Y-up, Z-up,
  centimetres / metres, an armature object's rotation and scale, even a mirrored scene) that fit it. Check / the log show
  what was found and the rest-pose error left (e.g. `convention: Blender's bone axes ..., scene up +Z / front -Y (file
  says up +Z, unit 1 m), positions x1 (fitted); rest pose error: median 0.0000 deg ...`). A file whose rest pose fits
  no convention (another fighter's skeleton, a rest pose that isn't the model's) is refused, with the best fit's errors.
- **Animation**: FBX: the take's Lcl Translation / Rotation / Scaling curves (constant, linear and cubic keys), each
  node's rotation order, pre / post rotation and pivots, the file's frame rate and the take's start / stop; COLLADA:
  channels on a node's `matrix` or its `translate` / `rotate` / `scale` elements (LINEAR, STEP, BEZIER keys), nested
  animations, animation clips. It is sampled at the game's 60 frames a second: 1 second of the file is 60 frames.
- **Options** (Import tab or the command line): **take** (an FBX take / COLLADA clip by name; default the first), **frames**
  (`A-B`: the file's frames A to B at its frame rate; COLLADA keeps seconds only, so there frames count 60 a second;
  default the take's whole span), **scale** (positions times this; default fitted from the rest pose), and on the
  command line `ticks=N` (files written by assimp keep its internal ticks as their times: N = 1000 for one made from a
  COLLADA file, the frame rate for one made from an FBX) and `parts=moved|all|none`.
- **The split**: the main animation gets the bones the fighter's own main-pack animations have (its most common bone
  set: `TransN`, `RotN`, `HipN` ... 26 for most fighters), and each part pack (`lhand.pac`, `rhand.pac`, `<name>pt1.pac`,
  swing bones ...) its own bones, as the vanilla motions are split. A part animation is written when the file moves its
  bones away from the rest pose (`parts=all`: whenever the file has them; `none`: the main one only). A bone no vanilla
  animation has that the file moves goes into the main animation (listed). A part animation you give yourself replaces
  the converted one.
- **The .omo**: per bone a constant or a 16-bit interpolated track (as the game's), each frame's quaternion rounded so
  that the game's rebuilt `w` stays right near half turns.

**In Sm4shCommand**: open `fighter/<name>/script/animcmd/body` as usual: the new motions are listed by their number
with their scripts. Paste `Sm4shCommand_names.txt` (output folder; a section per fighter) at the end of Sm4shCommand's
`AnimNames.txt` to see their names and let its Hitbox Viewer play their animation (`Name -> body/<file>.omo`; the viewer
also finds it by the file name itself).

### Effects

Copied from another bank: any fighter's (`effects --source <fighter>` lists the entries: number, emitter set, model) or
any `.efc` / `.ptcl` pair you have. Each entry's emitter set is copied whole (every emitter, its shaders and its child's,
shader parameters, key animations, its textures and its child's, its mesh), its effect model folder (`model/<name>/`)
too, and gets a new `.efc` entry: its effect id is `0x3KK0nnnn` (KK the fighter's kind in hex, nnnn the entry), for
ACMD's effect commands (`External_Graphic_Effect` ...). The bank's own entries keep their numbers. No executable change
(the game reads a bank's entries from its files).

### Sounds

Added as Sm4shCommand's **Sound Adder** adds them (its rules, ported to the tool): the WAV is read (8 / 16 / 24 / 32-bit,
float, mono or stereo), resampled to 48 kHz, leading / trailing silence under -45 dBFS trimmed, the peak set to -0.5
dBFS (both can be turned off), encoded to DSP-ADPCM; the tone's TONE entry is a copy of a one-shot of the same bank (its
`_Special_L01` if it has one; a stereo sound copies a stereo one), its audio appended to PACK at a 0x10 boundary, JUNK
sized so PACK starts at one. The tone gets the next label of its bank's soundlabeltable row: **sound id = row << 16 |
label**, an id no other sound has; the fighter's costume banks on that row (`snd_se_<Cap>_cNN`) get the same tone at the
same index (padded with empty slots when they have fewer). An IDSP file is added as it is. Aliases go to
`Sm4shCommand/Aliases/sounds/<fighter>.txt` in the output folder (Sm4shCommand's Sound Effect Viewer format: copy it
into Sm4shCommand's `Aliases/sounds/`). A clone with its own banks gets the sounds on its own rows. No executable change.

### Articles and article cloning

A new article is a copy of an existing article of **any** fighter (its weapon kind: its native code), owned by the
fighter you import into, under a name of its own:

- **its own weapon kind** (0x185 and up, after the clones' own articles): the weapon tables, the 13 weapon-kind switches
  and the module rows grow to it (the same patch as a clone's own articles); its name and folder are the new name, its
  owner the fighter, so its files load from `fighter/<owner>/model/<name>/`, `motion/<name>/`,
  `script/animcmd/weapon/<name>/` and `script/msc/<name>/<name>.mscsb`: the source's folders, copied there;
- **its article id**: the owner's article list gets it after its normal articles, before its special entries (the game
  makes instances only for the entries before those): printed, e.g. Fox's list has 5 articles, so his first new article
  is id 5. The owner's MSC (`ArticleModule` generate) makes it by that id, and its ACMD article commands
  (`Set_Anchored_Article_Action`, `Remove_Article` ...) name it by that id; its max count is how many can exist at once
  (a fighter pools 64 instances in all);
- **its params**: an article reads its params from its owner's `fighter_param_vl` file (the article's block in it):
  for an article copied from the owner itself, or from the base of a clone that owns it, its own copy of the getter
  reads the owner's file (a clone: its own vl file, so params of its own); for **another fighter's** article it reads
  that fighter's params, which the tool's two vl hooks load and release with the owner (the game's reference count
  keeps each loaded once);
- **its effects**: its scripts' effect ids are moved to the owner's bank (the same entries when the owner's bank is a
  copy of the source's, e.g. a clone of the source fighter; otherwise those effects are imported into the owner's bank
  as above and the new ids used). **Its sounds**: to the owner's rows (the same labels when the owner's banks are copies
  of the source's; otherwise the tones are copied into the owner's se bank as new sounds and the new ids used).

So **cloning an article** for the fighter itself (a second blaster with its own model and scripts) or for another fighter
(Zero Suit Samus's whip on a Fox clone) is the same thing: pick the article, name the copy, choose the owner.

## Master executable and patch packs (2.2)

![Master & packs tab](screenshots/gui_master.png)

The **Master & packs** tab (and the command line below). Everything here works on a project whose executable is the
game's own v288 `cross_f.rpx` or one this tool patched; an executable another tool modified can be scanned, not merged
onto yet.

### Master scan: what an executable already uses

Pick the master `cross_f.rpx` (or press "Use the Executable field"), optionally a patch applied over it (an Aroma
`.patch` file, an SD folder such as `INSTALL_TO_sd/`, or a Cemu graphic pack folder), and press **Scan**. It changes
nothing. For an executable another tool made, also give the game's own v288 `cross_f.rpx` (the reference). The report:

- how many words differ from the game's, by section, and what kind (branches into new code, changed counts...);
- the code past the game's, by 64 KB block, and which reserved area it is in;
- which of this tool's hook points are already taken, and how (a branch / call, its target);
- the expansions it found: fighter kinds (how many, the room left, the next free kind and character id), weapon kinds,
  stage kinds and stage-select ids, grown motion tables;
- this tool's records found in it (a patched rpx's marker; a 2.2 SD / Aroma patch or Cemu pack carries its clone list).

The game's own executable gives "Nothing: every word is the game's".

### Export a patch pack

**Export pack...** writes your project as one `.s4pack` file: its clones and stages, what you imported, the files
they own (with your edits: portraits, voices, scripts edited in Sm4shCommand...), your hand edits to the shared files
(parameters, `melee.msbt`, scripts of vanilla fighters) and the WAVs / fonts its clones were made with. Title and
creator are shown to whoever merges it. The export rebuilds your clones once in a temporary folder to tell your edits
apart from what the tool made (it takes about as long as a build). Your project is not changed.

### Merge patch packs

Add packs to the list, order them with **Up** / **Down** (the first has the highest priority), **Check merge** shows the
ids each one gets, **Merge** does it. Your project's own clones keep everything; each pack goes after them in the
order of the list:

- its fighter kinds, character ids, stage-select ids and stage kinds move to the next free ones (as a block, in its own
  order); its weapon kinds are numbered again; what it imported into a vanilla fighter is numbered after what the packs
  before it imported there;
- its files are made again at the new ids, and its creator's edits are put back on top (texture ids, effect ids, sound
  ids moved with them);
- its hand edits to shared files are applied on top of yours; if two packs change the same parameter, label or script
  differently, the merge stops (or, with "Higher pack wins", keeps the first one's);
- the executable outputs (patched rpx, SD / Aroma, Cemu) are made again for everything.

A name that is taken (a clone, a stage, or an import into the same vanilla fighter) is refused with the name and a
free one to use: rename it in that pack's project and export it again. Merging is all or nothing: if anything fails,
the project is left exactly as it was. `merge_report.txt` in the project lists every id that moved; scripts outside
ACMD (MSC, CPU AI) keep the numbers they were written with, so check those of a moved clone.

Merging pack A then pack B gives exactly what building A's clones and then B's in one project gives.

From 2.2 the SD / Aroma patch file and the Cemu pack also carry the project's clone list (the plugin and Cemu ignore
it), so later versions can renumber them too. Packs made on an executable another tool modified, raw executable
patches and fixed ids are not merged yet.

## Command line

```
python cli.py info   --exe cross_f.rpx
python cli.py roster --data DATA [--exe EXE]
python cli.py check  --data DATA --out OUT --exe EXE --fighter fox:wolf:title=Wolf,after=Falco,weapons=blaster+illusion
python cli.py build  --data DATA --out OUT --exe EXE --fighter fox:wolf:title=Wolf --portrait wolf:chr_00:01=wolf1.png
python cli.py build  --data DATA --out OUT --exe EXE --stage BattleField_f:Skyworld:title=Skyworld,page=2
python cli.py css    --data DATA --out OUT [--ui UI] --fighter fox:wolf --png preview.png
python cli.py build  --data DATA --out OUT --exe EXE --fighter "fox:wolf:title=Wolf,call=wolf.wav,music=own,title@us_fr=Loup"
python cli.py voices --data DATA --out OUT --name wolf --replace snd_vc_Wolf_appeal01=howl.wav --import-folder wavs
python cli.py plate  --text "Fox Clone" --set chrn_40 --png plate.png
python cli.py build  --data DATA --out OUT --exe EXE --fighter fox:wolf --exe-output aroma      (or cemu, all, rpx,cemu)
python cli.py patchinfo --patch OUT/INSTALL_TO_sd/wiiu/sm4shclonetool/0005000010144F00.patch --exe cross_f.rpx
python cli.py repair --data DATA --out OUT --exe EXE      (1.5.1: rebuild a package a stopped build left broken)
python cli.py outputs --data DATA --out OUT --exe EXE --exe-output cemu   (1.5.2: the clones for another output)
python cli.py import --data DATA --out OUT --exe EXE --motion szerosuit:NewSpin=spin.omo,copy=Attack11,part=lhand@spin_lhand.omo
python cli.py import --data DATA --out OUT --exe EXE --motion koopa:NewKick=kick.fbx,copy=AttackLw3,take=Kick,frames=0-40
python cli.py check  --data DATA --out OUT --exe EXE --motion zelda:Twirl=twirl.dae      (2.1: what the conversion finds)
python cli.py import --data DATA --out OUT --exe EXE --effect fox:szerosuit:5 --effect-file wolf:other.010d0000.efc:3,name=PtcWolfBurst
python cli.py import --data DATA --out OUT --exe EXE --sound wolf:howl.wav,alias=Howl,bank=vc --sound fox:click.idsp
python cli.py import --data DATA --out OUT --exe EXE --article fox:blaster2=fox/blaster --article wolf:whip=szerosuit/whip,max=1
python cli.py effects --data DATA --source szerosuit
python cli.py inspect-master --exe cross_f.rpx [--patch INSTALL_TO_sd | --patch X.patch | --patch PACKFOLDER] [--vanilla v288.rpx] [--json]
python cli.py export-pack --out OUT --to mine.s4pack --title "My clones" --creator me      (2.2)
python cli.py packinfo --pack theirs.s4pack
python cli.py merge --data DATA --out OUT --exe EXE --exe-output all --pack a.s4pack --pack b.s4pack [--check] [--prefer-higher]
```

`python cli.py --help` lists every key.

## Limits

The window shows the current counts and limits under the plan ("Fighter clones: 3 of 37 ...").

| limit | how many | why |
|---|---|---|
| fighter clones on the character select | **37** with the game's layout; more with a layout that has more places | the select shows arrangement `num_<count>` of `lumen/chara/chara.lm` and binds `face_001` ... in order; the game's file has arrangements up to `num_096` (96 entries: 59 are the game's). A UI whose `chara.lm` has more arrangements and faces raises it: the tool reads its highest `num_NNN` |
| fighter clones in all | **141** | character ids up to 199 are found by their place in the character database (59-199 are free); kinds 0x41-0xCD fit the kind tables (the tool sizes them to the clones) |
| clones the character select's random pick can choose | **every clone** (up to the 141) | the game's 96-bit pool is replaced by one of 224 bits in the tool's space (refill, count, remove and pick replaced); any clone can be left out with "In the random select" off |
| own articles (weapon kinds) | grows with them (0x185 on) | the weapon tables are sized to the articles |
| stage clones | **41**: 1 on page 1, 40 on page 2 | the stage select has 48 slots a page (`img_01`-`img_48`) and 2 pages; the game has 47 + 8 stages. More pages are not supported |
| stage clones in random stage select | **every stage clone** (the 41) | the random stage pools cover ids below 0x63, which every stage clone has (0x38-0x60); any can be left out with "In the random stage select" off |
| stage-select ids | 0x38-0xC7 | ids up to 0xC7 are found by position |
| code space | grows with the clones (about 6.5 KB a fighter, more with articles), at most 2 MB (2.2: the tool's reserved area) | from `0x04B78000`; past `0x04BB8000` the executable's code region is enlarged (as other code mods do; tested on Cemu by such mods, not on a console) |
| effect banks in one match | 8 | the game's bank slot table; a clone whose base isn't in the match uses two. A per-match limit, not a clone count |
| (2.0) imported motions | up to 0x610 for the CPU to use them; the motion number is otherwise unbounded | the AI's attack table index has 0x611 slots (`0x02DFC8CC`); the grown tables take the code space (8 + 4 a part bytes a motion) |
| (2.0) imported effects | 65535 entries a bank | `.efc` entry counts are 16-bit; the game's effect memory for a match is fixed (not measured with imported effects) |
| (2.0) imported sounds | 65536 labels a soundlabeltable row | a sound id's label is its low 16 bits (`0x0311EDC4` checks label < the row's count) |
| (2.0) new articles / article clones | weapon kinds up to 0x7FFF in all | weapon_expand's tables (the game: 389 kinds, 0x000-0x184, 13 switches bounded at 0x184); a fighter pools at most **64 article instances** (the max counts of its list's normal entries: the ArticleModule's holder has 64 places and stores them with no bound check, `0x02C02614`): the tool refuses an article that would pass it (the game's largest: Villager 28, Mega Man 19; Fox 10) |

## When a build fails (1.5.1)

A build is all or nothing. Before it writes anything, the project folder is snapshotted
(`<output>/.sm4shclonetool_rollback/`, hard links: no extra disk space; a plain copy on a drive without hard links). If
any step fails, the folder is put back exactly as it was: no labels, parameter rows, kind or character id of the
unfinished clone are left, and the same clone (or any other) can be built again. If the tool is closed or crashes in
the middle of a build, the folder is put back the next time the project is opened (the log says so).

**Repair package** (button beside Build; `cli.py repair --data ... --exe ... --out ...`) fixes a package an earlier
version left broken (before 1.5.1 a failed build left the new clone's kind / id / labels behind, and every later clone
was refused as "already in ui_character_db.bin" / "fighter_param.bin already has kind" / "melee.msbt already has
labels"; Check now points to Repair when it sees that). It rebuilds the package from the project's clone list: the
shared files (parameters, labels, databases, sound tables, Kirby's files, the executable outputs) are made again from
the data folder; each listed clone's own files (its fighter / stage folders, portraits, icons, plates, sounds, and any
edits you made to them in the package) are kept as they were; the unfinished clone's files are dropped (the log lists
them). Data must be your data folder without this project's package installed, and the WAVs / fonts the clones were
built with must still be where they were (Repair says which are missing). If the repair itself fails, the package is
left as it was. Edits made by hand to the package's shared files (e.g. `fighter_param.bin`) are not kept.

**Imports (2.0)** are a build like any other (all or nothing), and Repair keeps them: what was imported into a clone is
the clone's own files (kept); what was imported into a vanilla fighter (its shared files, made again from the data
folder) is imported again from the broken package's own copies (the same motion numbers, effect ids and sound ids;
your edits to the imported scripts kept), and every imported sound's soundlabeltable label is added again. Articles'
folders are their owner's own files (kept). If an id comes out different (the data folder changed since), the log says
which.

## What is not confirmed in game

- **Tested by emulating the patched code** (the game's own functions run on the patched executable), not yet in a
  game: please report what you see. 1.3's tests run on the game's own v288 executable (the stand-in 1.1 / 1.2 were
  tested on differed from it, at the words the tool patches, only in the originals of three words it records, which
  the stand-in carried pre-patched).
- 1.3's new parts not seen in a game: the announcer's results call, the bank aliases (the base's ids played from the
  clone's banks), Kirby copying a clone (hat / motions / voices), the own fanfare BGM, region-folder names.
- 2.10's not seen in a game: the rules as a whole (the interpreter was run on the game's code in an emulator, its
  model / gimmick / ground calls the game's or recorded as in 2.7 - 2.9's tests); that a match's sudden death sets the
  battle settings' bit the rules read (Mario Maker's course reads it at its setup); a hazard switched off and on again
  during a match (Delfino Plaza does it each frame with its water; conveyors, wind, springs and hurting shapes not
  seen); a hurting shape's attack set again while active; random rules in an online match.
- 2.9's not seen in a game: the tornado as a whole (its manager and twister were run on the game's code in an
  emulator, with the camera-range object, the sounds, the models' matrices and the random numbers stood in for): a
  fighter caught (the event area 0x1F and the fighter's status 0x02E59F40 entering it: not run), spun and launched
  (the launch's speed from the 0x37 values and the fighter's damage: read, not run), the models' animation frames, what
  each of Hyrule's 22 values looks like in a match (they come from the user's Hyrule64_f_stdat.bin through the
  editor); that an item's areas pair with the area event's water-off area (the item event); a restart seen in a match.
- 2.8's not seen in a game: a part's animation held, started and stopped by the model calls (the frame and pose set
  by `0x031593FC` and the draw model's material calls ran as stand-ins: their paired-single maths isn't in unicorn), the
  material animation (model.mta) following the bones' clock and its loop length, a fighter touching an area (the
  gimmick module's contact pass that fills the list was stood in for: its pairing of a water area with a fighter's
  areas is Port Town Aero Dive's, read not run), a fighter landing on a platform, the donut's shake drawn, the fall felt
  in a match.
- 2.7's not seen in a game: the stage hazards (a fighter carried by a conveyor or blown by wind and how fast a speed
  is, caught, held and launched by a barrel and the barrel's path from its parts, the player's own fire, hit by / hitting
  a damage shape, a platform breaking or falling under a fighter). Emulated on the game's own code (the battle object
  system, the gimmick module's hit detection and the models' drawing stood in for), at the link addresses, relocated as
  the Aroma plugin and Cemu place it and with the console's addresses.
- 2.6's not seen in a game: the stage gimmicks (a fighter climbing the ladders, bouncing off the springs and how high,
  swimming in the water, hurt by the floors with the attack set; the effect value's meaning). Emulated on the game's
  own code (with the battle object system under the gimmicks stood in for), at the link addresses, relocated as the
  Aroma plugin and Cemu place it and with the console's addresses.
- 2.5's not seen in a game: stage motion (a stage clone's bound collision following its bone, its riders carried; see
  "Stage motion (2.5)" and "Stages" below). Emulated on the game's own code at the link addresses, relocated as the
  Aroma plugin and Cemu place it and with the console's addresses.
- 1.4's not seen in a game: Kirby's own copy scripts (the script lookup hook, his grown `motion.mtable`), the clone's
  own Kirby-copy bank id, the online set without clones, the plates' new weight.
- 1.5 (the executable outputs), not seen on a console or in Cemu:
  - **the Aroma plugin** has been built (2.1.1: devkitPPC, wut, WUPS 0.8.1; 2.3: with libfunctionpatcher) and checked
    as Aroma's loader reads it (version, section alignment, size, imports). 2.2.1's loaded on a Wii U and refused to
    patch (its memory was at `0x8...`, out of the branches' reach: 2.3's fix); 2.3's has not been run on one. Not
    confirmed: that Aroma's application-start hook comes after the game's executable is loaded and before it runs;
    that the plugin's memory (where the code cave goes) is executable and writable by the game (Aroma runs the plugin's
    code from the same kind of memory, so it should be; if it isn't writable, the game would fault at its first write
    there, e.g. the character select's random pick); that FunctionPatcher makes the hooks as its source says (its
    `ba` to its jump stub, `lis r11 / ori r11 / mtctr r11 / bctr`, nothing else touched) and removes them when the game
    ends; the EUR / JPN v288 executables being the USA one (any difference: the plugin refuses);
  - **the Cemu graphic pack**: parsed by a checker written from Cemu's parser (its syntax and expression rules) and
    evaluated in the emulations, not loaded by Cemu; its `moduleMatches` checksum is computed as Cemu computes it,
    not read from Cemu's log;
  - **the patched rpx on a console** (any version): likely to fault where the game writes into the tool's code space
    (see "Without a modified executable"); the patched rpx is for Cemu. (2.4: its addresses are moved with the game
    by its own relocation entries; that a console's loader accepts the added entries is not confirmed.)
- 1.5 changes nothing in the patched rpx itself: it is made by the same generators, byte for byte as 1.4 made it (the
  marker names 1.5).
- **2.0 (the importer, article cloning), not seen in a game.** Verified by the tests (on the game's v288 executable and
  vanilla files): every file round-trips and keeps its old entries byte for byte, the new ids are unique; the
  executable's new motion tables, article lists, weapon descriptors, file names and vl hooks run in emulation (the
  game's own functions) on the patched rpx and relocated as the Aroma plugin and Cemu place them; Sm4shCommand's own
  loaders open the imported fighters (scripts, motion.mtable, names, Hitbox Viewer animations, sounds and aliases,
  effects). Not confirmed:
  - an imported motion playing in game: its animation found by the pack loader (the `.omo` hash), its scripts run, its
    vl flags; the motion tables are written by the game at run time (0x02EA9008), so they must be writable where the
    loader puts them (as the clones' tables already are);
  - imported effects drawing in game (each emitter's data is the source's, its shaders / textures copied with it; the
    game's effect memory per match was not measured with added emitters);
  - imported sounds in game (the encoder is tested against the reference encoder, the bank layout against
    Sm4shCommand's rules);
  - articles: a copied article runs its source kind's native code for its new owner. Code that reads its owner as the
    source fighter (its specializer, its statuses, bones by number, an owner's article by id) may misbehave on another
    fighter: an article from another fighter is the least certain case. Its spawner (callback / extra of the article
    list entry) is the source's, which may place it on a bone of the source's skeleton. The vl hooks (another
    fighter's params loaded with the owner) were emulated, not run;
  - a clone made from a fighter after motions were imported into it inherits the files but not the motion table
    entries (import into the clone too).
- **2.1 (FBX / COLLADA animations), not seen in a game.** Verified by the tests: vanilla motions of several fighters
  (Zero Suit Samus with her hand, prop and swing packs, Kirby's copy motions, and Bowser / Zelda when their files are
  given) written as COLLADA (matrix channels; translate / rotate / scale channels) and FBX (binary and ASCII; Blender's
  bone axes and the game's own; Y-up, Z-up; several unit scales; pre / post rotations, a rotation order, pivots; linear,
  constant and cubic keys) by the tests' own small writers, and by assimp (an independent writer), import back equal to
  the vanilla `.omo` files frame by frame (every bone's local and world transform); the imported motions build, their
  executable tables run in emulation and Sm4shCommand opens them. Not confirmed:
  - an animation from a real Blender, Maya or 3ds Max export: no such file was available to the tests (the convention
    detection covers Blender's bone axes as they were found on a real Blender export of a fighter's motion while the
    format was researched, but this tool's import of such a file was not run);
  - FBX cubic keys' slopes are read as values per second (the FBX SDK's derivatives), their weights and TCB keys as the
    SDK documents them: checked against the tool's own formulas only; FBX InheritType other than the default (RSrs) and
    COLLADA `<skew>` are read as the default (noted in the report);
  - in game: part animations written for bones the vanilla motions also animate (hands, props, swing bones at the rest
    pose when the file has them there and `parts=all`) were not watched playing; a bone no vanilla animation moves, put
    in the main animation, may be driven by something else in the game (physics, helper bones).
- Many clones: 40 fighter and 8 stage clones were built and emulated; the enlarged code region (to about 0x04BD1000,
  356 KB, for 40 fighters and 8 stages), high kinds' resource ids (`kind * 0x11 + n`, map keys) and a select screen with 99 entries were not
  seen in a game.
- A clone shares its base's **native code**: special moves, articles and anything the game does for that kind
  in code. What is in its files (model, motions, ACMD, MSC, params, effects, sounds) is its own to change.
- **Sounds**: the clone's banks have ids of their own (1.2) and answer for the base's ids through the executable's alias
  (1.3); the Kirby-copy voice bank keeps the base's id (see "What a clone owns").
- **Records / Classic mode**: the new characters' records live in memory only (the save file has no room for them).
- **Stages**: a clone is the base's folder renamed; the game builds it as a generic stage (its own models, collision
  and parameters). Stages whose behaviour is native code (hazards, gimmicks) don't come with it. (2.5) Moving
  platforms whose collision is bound to their model's bone (Kongo Jungle 64's) move with it: emulated on the game's
  code, not seen in a game: the joint's matrix being the one the model is drawn with that frame (read from the
  skeleton's matrices as the game's own joint-follow object reads them; a frame's lag is possible), the carry of a
  fighter standing on it in a match, and how Kongo Jungle 64's own class moves its platforms (no call to the game's
  link moves was found in it: it may not be this way).
- Mii Fighters, transformations and Mii enemies are not offered as bases.
- The character-select preview approximates the game's layout when your UI folder has no `chara.lm`, and the
  stage-select grid; ties between equal sort keys are drawn in id order (the game's order for ties is not known).
- **Merged packs (2.2)**: a merge gives exactly the files and executable outputs a build of the same clones in the
  same order gives (tested); MSC scripts and CPU AI files keep the numbers they were written with (a moved kind,
  motion, article or sound id there is not rewritten: `merge_report.txt` lists what moved), and hand edits to shared
  files are merged per parameter field, text label or script (other files only when they keep their size).
