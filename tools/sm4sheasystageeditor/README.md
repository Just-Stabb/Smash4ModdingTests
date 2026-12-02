# Sm4shEasyStageEditor

A 3D stage editor for **Super Smash Bros. for Wii U** (v288), in the spirit of Reggie! for New Super Mario Bros. Wii:
open a stage, look at it in 3D or from the side, draw its collision, place its spawns and boxes, bring in your own
models and parts of other stages, and build it as a new stage slot of the game.

It works on **Sm4shCloneTool projects** (Sm4shCloneTool's core is included): a stage you make is a Sm4shCloneTool
stage clone (its own slot on the stage select, its own folder), and the build writes it the usual ways: the files for
your SD card / data folder, a patched `cross_f.rpx`, an Aroma plugin patch file or a Cemu graphic pack. Nothing of the
game is replaced, and the game's files are never changed.

![The window: Battlefield in 3D](screenshots/01_main_3d.png)

More pictures in `screenshots/`: the side view with collision, a model imported and its collision, parts taken from
another stage, the checks, high contrast and large text, the dialogs, the Settings tab, the scene tree, the grid, a
bound moving platform following its bone (1.4), the keys of an animated part in the Timeline tab (1.5), the gimmicks
(1.6), the hazards and the Damage floors dialog (1.7), (1.9) a part waiting for a trigger area, material keys, the Master &
packs tab and a skinned rigged part (1.9: `35_skinned_rigged_part.png`, frame 0 and a later one side by side), (1.10)
the Take parts preview, the tornado's path and labels off with groups hidden (`36`-`38`), (1.11) the Logic tab,
the models' gizmo, Kongo Jungle 64's hazards' shapes and paths, Mario Maker's one course (`44`-`47`), (1.12) Take parts' paired gimmick, the ladder copied, the template dialog and the Miiverse template with its platform up and down (`48`-`52`), (1.13) an animated import (`54`, `55`), a box
selection being drawn with the selection outlined (`56`), a collision attached to a model moving with it (`57`), the
rotation sphere (`58`), 75m before / after (`59`, `60`), (1.14) 75m moved by its own code with its lifts' collisions
(`61`), Kalos's hall platforms rising (`62`), the gimmick look dialog (`63`), gimmicks with looks (`64`), an enemy spawn's
Properties (`65`) and the enemy checks (`66`), (1.15) the Stage Builder palette (`67`), drawn ground and lava (`68`), the
builder's parts in 3D (`69`), an item's Properties (`70`), the Scene tree's Stage Builder rows (`71`), the viewport's
menu on an item (`72`), the checks (`73`), the Space set's looks (`74`), the stage opened again (`75`) and the pen
drawing (`76`), (1.16) Castle Siege in each of its forms (`77` - `79`) and changing (`80`), the Forms panel with a form
switched off (`81`), Mushroom Kingdom U in the middle of an area change (`82`) and Kalos with one event forced (`83`),
(1.17) the Parts palette (`84`), a part following the mouse in the side view and in 3D (`85`, `86`), an imported model
following the mouse (`87`), the stage picker's template button (`88`), Blank Stage A (`89`), one layer shown (`90`) and
a model dragged onto a layer (`91`).

**1.17.0** (this release, on **Sm4shCloneTool 2.12**, unchanged): **placing parts the Super Mario Maker way, templates
where you start, layers.**

![The Parts palette](screenshots/84_parts_palette.png)

- **The Parts palette** (Stage > Take parts, Ctrl+Shift+C, the toolbar's Take parts): the parts you used lately, each
  with a picture of its model. **Click one and it follows the mouse** in the view, see-through and tinted, with its
  collision drawn dashed, snapped to the grid like a move; **each left click places one** (click again for another);
  **right click or Esc stops**; Ctrl+Z takes the last one back (each placement is one undo step). A line at the bottom
  of the view says so while you place. **More parts...** (always at the top of the palette) opens the full browser
  (any stage, any part, paired gimmicks, other collisions): what you pick there follows the mouse the same way and goes
  into the palette. **Import a model...** too: after its options the model follows the mouse until you click. Gimmicks
  with a look (Stage > Add gimmick > Ladder / Spring / Water) are placed the same way. The list keeps 24 parts, the most
  recent first; **Pin** keeps one at the top for good, **Remove** / **Clear list** tidy it (pinned ones stay). It is kept
  in the settings; the pictures are drawn once and kept in a folder beside the settings file.
- A placement gives exactly what a click gave in 1.11 - 1.16 at that spot (checked byte for byte): moving platforms
  keep their place, paired gimmicks come along, rigged animated parts move whole (1.16's fix).
- **Where you pick a stage to start from** (File > Open stage, and after opening a project) there is a **Start from a
  template...** button, and the templates are listed first.
- **New template "Blank Stage A"**: Miiverse's ground and three platforms with its collision, spawns, respawns, item
  spawner, camera and blast zone, a plain even light, and nothing else (no background, no decoration): a clean stage to
  build on.
- **Layers** (the toolbar's **Layer**, with Previous / Next, or [ and ]): show the models of one layer only (the stage,
  the near background, the far background, ...), **All layers** being the default; the view says which layer alone is
  shown, so nothing looks deleted. **Move a model to another layer**: drop it on a layer in the Scene tree's **Layers**
  rows, right-click > Move to layer, or Properties > Layer; one undo step, written into its model.xmb when you save, and
  what it changes in game is said (a far background is drawn behind the whole stage; a model with collision moved
  there still has its collision where fighters play).

**1.16.0** (on **Sm4shCloneTool 2.12**): **transforming and travelling stages, one form at a time.**

- **A transforming stage plays as in game.** Castle Siege, Kalos Pokemon League, Mushroom Kingdom U, Pokemon Stadium 2,
  Skyloft, Port Town Aero Dive and the other stages that change form run their own code for a **whole cycle** now
  (1.14 stopped at 60 s, before most of them change): Castle Siege 11,000 frames (all three forms and back), Kalos,
  Mushroom Kingdom U, Pokemon Stadium 2 and Skyloft 36,000 (every room / area / type and, with the seed, every
  legendary and sub-event). The view draws **one form at a time** (no more stacked rooms, areas or Pokemon), with each
  change as the game makes it (the old form sinking and the new one rising, Kamek and the white-out, the way to Kalos's
  rooms, the big screen's announcement). What made 1.14 miss them, found in the game's code: the stages' random
  numbers were never seeded (every pick the first), the battle's GO never came (Mushroom Kingdom U waits for it), no
  model played its animation (Kamek and Kalos's Dragon room wait for theirs), and parts taken out of the scene were
  still drawn. All four are stood in for now (the internals notes have the addresses).
- **The Forms panel** (Stage > Forms and events): each form, area, room and event of the stage by name (Castle Siege's
  exterior, throne room and lava room; Kalos's hall, four rooms, each room's trainer's team and legendary; Mushroom
  Kingdom U's four areas, Kamek and its five sub-events; Pokemon Stadium 2's Normal and four types; one per layout on
  the others), where the stage's code has it, its collision file, and:
  - **Shown**: untick it and its parts aren't drawn; a form's frames are left out of the playback (the cycle plays on
    without it);
  - **Go to**: the playback to where it first comes;
  - **Preview alone**: its state forced (a few words written into the stage's own state, then a short run of its code):
    the form or event comes in a few hundred frames whatever the random order (Kalos's Dragon room at frame 330 and
    Rayquaza at 771, Mushroom Kingdom U's S03 at 373);
  - **Play the cycle**, **Full cycle**.
  The timeline shows the forms and events as labelled spans.
- **The live collision file follows the form**: the record the stage's code has live at the frame (its camera range,
  blast zone and collisions: Castle Siege's `XEmblem01.lvd` in the throne room ...) is named over the view and drawn
  dashed when it isn't the one you edit (View > Layout edits it).
- **Parts at the origin, and parts shown only at some times**: every part the code places is drawn where it puts it and
  only while it shows it (Mushroom Kingdom U's Kamek, blocks, icicles, beanstalk; Kalos's Pokemon, Ho-Oh, Wailord, the
  fire pillars, the walkways, the hanging platforms, the lit pillars).
- **In game: Bake the stage's code into the clone** (Stage menu, or the panel's button). A stage clone runs the game's
  generic stage, which has none of these forms: on its own it draws every form at once (as you saw). Baked, each part
  the code moves or shows gets its place as keys (or, with an animation of its own, one .omo merging the two) and when it
  is shown as visibility keys, over one cycle (Castle Siege's 8,308 frames), the forms you switched off left out; the
  copies the code makes become folders of their own; and the collision file gets the cycle's **form schedule**, which
  **Sm4shCloneTool 2.12** switches in game with the game's own calls (that form's camera range, blast zone and
  collisions only: a clone of Castle Siege otherwise has all three rooms' collisions at once). What works in game per
  stage, and what stays view-only, is in "Transforming stages in game" below.
- **The "its place in game can't be resolved from the files" warnings**: on the game's stages the track places them;
  render helpers and Smashville's guests of other sets are notes now, not warnings; on a clone the bake places them.
  Over every vanilla folder: 199 (a clone's view in 1.15) / 97 (the vanilla stages with 1.14's track) before, **19** on
  the vanilla stages and **34** on baked clones now; each one left has its reason (per stage: the internals notes,
  1.16).
- **Fixed: copied animated parts stretched** (Take parts with a click, e.g. Kalos's Pokemon into Smashville): moving a
  rigged, animated part moved its vertices but not its skeleton and animation, so every bone's turn swung the moved
  vertices about the old joints. Now the skeleton's root and its .omo files move with it, in the view and in the files
  written (checked: every posed vertex where the source stage poses it, plus the move).

### Transforming stages in game (1.16)

| stage | forms / events | in the view | in game on a clone (baked) |
|---|---|---|---|
| Castle Siege (XEmblem) | exterior, throne room, lava room; the connecting platform | each form, the changes, its lvd file | the cycle with any form left out; the schedule switches camera / blast zone / collisions; the statues' breaking, the lava's damage and the effects are not baked |
| Kalos (Kalos) | hall, Fire / Water / Steel / Dragon rooms, each room's team and legendary, the way | each room and event; Preview alone forces any | one recorded order (the seed's: Fire, Dragon, Water, Steel, Dragon) with rooms / events left out; the order isn't random, the Pokemon stand in their rest pose where their code puts them unless they have an animation of their own; no lvd switch (Kalos keeps record 0) |
| Mushroom Kingdom U (MarioU) | 4 areas, Kamek, 5 sub-events | each area / event, the changes | one recorded order; the copies (24 blocks, the icicles, urchins) as folders; Kamek has no attack; the schedule switches the camera / blast zone |
| Pokemon Stadium 2 (XStadium) | Normal, Electric, Flying, Ice, Ground; the screen | each type, the change | one recorded order with types left out; the schedule switches camera / blast zone / collisions; the conveyor / ice / wind effects on fighters are not baked |
| Skyloft, Port Town, Pilotwings, Mario Circuit ... | one entry per layout (lvd record) | each layout | the platform's path (its stops) and the schedule; no random route |
| Delfino Plaza | none found | its first state | not baked: its code follows its own animated models' joints, which the stand-in doesn't pose yet |
| Super Mario Maker | none found | one course (1.11) | not baked |

The vanilla stages themselves can't carry these choices: the editor saves a stage as a new stage clone (it never
changes the game's own stages), and a clone runs the generic stage. The forms' order on a clone is the recorded one; a
random order, Kalos's legendary chance, hazards that hurt (Castle Siege's lava, Kalos's flames) and the stage's
effects stay the vanilla stage's own.

**1.15.0** (on **Sm4shCloneTool 2.11**, unchanged): **Stage Builder parts, as the game's own Stage Builder
makes them.**

- **Stage > Stage Builder parts (B)** opens a palette with the parts of Smash 4's own Stage Builder (the StageEdit stage):
  **ground** drawn with a pen in its 5 looks (their textures from your `stage/other/StageEdit` folder, per background
  set), **lava**, the **eraser**, **moving floors** (small 30 wide, big 100 wide: drag from where it starts to where it
  goes), **springs** (power 5.0 / 6.5) and **cannons** (drag the way they shoot), the background **set** and the stage
  **size** (its camera box, blast zone and respawns), snapped to the builder's grid.
- **They work as the game's builder makes them**, read in the game's code and checked against it run in the emulator
  on your executable: a ground's collision is what the builder's own outline code makes of it (its corners' pieces, its
  1-unit steps, its short lines gone; compared on 17 shapes), a moving floor steps 0.2 / 0.15 a frame and turns back as
  the game's does (compared frame by frame), a spring sends the same spring event with the builder's power, the ledges
  go where the builder lists them.
- **On a stage clone** they become the clone tool's own pieces: closed collisions with ledges, lava floors with the
  builder's lava attack (damage 10), a moving platform keyed back and forth with its floor bound to it, GconEventSpring
  with the builder's power, Kongo Jungle 64's barrel cannon with the builder's cannon model, and a model of each look:
  Build, Save as clone and the checks treat them like any part. The strokes stay editable: every change makes them
  again (one undo step), saved with the project, listed in the Scene tree, edited in Properties, right-click menus,
  Delete.
- **Stage Builder blocks**: the game's format for a built stage is read and written (Save block... / Open block...;
  the game's own reader loads the editor's blocks). Your console's Stage Builder save files: their container wasn't
  traced, so a save file can't be opened directly yet (README "What is not confirmed in game").
- StageEdit itself now opens with its own code run for its preview (1.14 couldn't).

**1.14.0** (on **Sm4shCloneTool 2.11**): **parts moved by a stage's code move as in game, enemies, gimmick
looks.**


- **A game stage's code-moved parts act as in game in the viewport.** When you open one of the game's stages, the editor
  runs that stage's own code (its class in your cross_f.rpx: its set-up and every frame) in a CPU emulator for 60
  seconds of game time, against a small stand-in for the rest of the game, and records what the code does to each model
  (where it puts it, whether it shows it, the copies it makes) and the collision it makes. That **preview track** is
  what the view draws: the timeline plays and scrubs it (it loops after 60 s). 75m's six lifts, its fire, its score digits
  and Donkey Kong, Kalos's hall platforms rising after 10 s and coming back, Palutena's Temple's spring and ladder, Duck
  Hunt's dog and ducks, Flat Zone X's actors and platforms, Pyrosphere's UFOs ... (86 of the game's stage folders: the
  internals notes list every one, with what each still lacks).
  The collision a stage's code makes (75m's lift floors) is drawn moving with them (View > Hide by group: "Collision the
  stage's code makes"). It runs **once a stage**, on your machine, from your own files, with its progress shown
  (Cancel: 1.13's view); the track is kept in a cache beside the settings file, made again when the stage's files or the
  executable change. Settings > Playback > **Run the stages' own code** (on by default) switches it; it needs the
  `unicorn` module (setup.bat installs it) and a cross_f.rpx (the project's, or Settings > Paths). The battle's random
  numbers start from a **fixed seed**, and there are **no fighters, items or enemies** on the stage: a stage whose code
  rolls dice or reacts to fighters does what it would with that seed and nobody there (Properties says so). Parts the
  emulation doesn't move stay hidden as in 1.13 (never stacked at the origin). A stage clone runs the game's generic
  stage: its parts stay where their files put them, as before.
- **Checked against the hand-traced numbers**: Kalos's platforms rise and come down exactly as 1.12 traced them (they
  stay up 2257 frames with the seed, not 1800 as 1.12 approximated); 75m's lifts are where 1.13's simulation put them
  on every frame; Palutena's Temple's spring and ladder where 1.12 read them; Donkey Kong at z -36 (1.13: -9).
- **Enemies** (Stage > Add gimmick > **Enemies**, stage clones): an enemy spawn (a point: where it appears) with its
  kind, its facing, its interval, how many at most at once and its first delay (Properties). Sm4shCloneTool 2.11 has the
  game's own enemy manager make them on the stage clone: the **Master Fortress minions** (Plasma Wisp, Darios, Stalfos,
  Zima) or a **stage boss** (Yellow Devil, Ridley, Metal Face, Nabbit), one kind of the two a stage (the checks say
  why). Master Hand / Crazy Hand / Master Core, Smash Run's enemies and the stages' own enemies (PAC-LAND's ghosts ...)
  can't be made this way: the internals notes say what each would need.
- **Gimmick looks**: Stage > Add gimmick > **Ladder / Spring / Water** (and Hazards > Conveyor on a floor line) asks for
  its look first: **No model (gimmick only)** at the top and chosen (as before), or a stage's own model of that gimmick
  (75m's, Palutena's Temple's or Wrecking Crew's ladder; Palutena's Temple's, Windy Hill's or PAC-LAND's spring; Delfino
  Plaza's sea; Mario Maker's conveyor), previewed fitted to the gimmick with its box drawn over it. The model comes with
  its textures and animation, fitted to the gimmick, the gimmick attached to it (moved, turned and deleted with it), one
  undo step.

**1.13.0** (on **Sm4shCloneTool 2.10**: no executable change): **animated imports, the selection
outlined, box selection, attaching to a model, a rotation sphere, depth picking, 75m as its code places it.**

- **Imported models keep their skeleton and animation clips** (FBX, COLLADA, glTF): the part becomes a `dyr_` folder on
  its own bones (the file's moving nodes, its skin's joints, with a root bone that carries where you put it), its
  skinned meshes weighted to them (up to 4 bones a vertex), a mesh on an animated node on that node's bone, and the clip
  you pick written as its **.omo** with Sm4shCloneTool's converter's readers and writer: it plays in the view and in game,
  as the game's own animated parts do. The import dialog lists the clips (**Clip that plays**, **Loop**; off: once,
  holding its last frame); **Properties > Animation clips** switches later (the others stay with the project). A clip
  whose last frame isn't its first gets its first frame again at its end, so the game's loop shows every frame.
  **Collision from it** cuts it at rest bone by bone and binds each outline to its bone: it follows it in game (1.4).
  Moving, turning or scaling it moves its skeleton (an uneven scale is refused). A folder with several .omo (a copied
  part) can pick its clip too: the game's generic stage plays only **one** .omo of a folder, the one whose name has the
  smallest CRC-32 (traced: 1.12 showed the one named after the folder).
- **The selection is outlined** in light blue (Settings > Look > Selection outline colour): a ring around a selected
  model's silhouette with a dark rim (it reads on light and dark pictures), selected collision lines, points, shapes and
  boxes in it; every selected object; wider in high contrast.
- **Box selection**: drag on empty space (or over a background layer): left to right takes what is wholly inside the box,
  right to left what it touches; Shift adds, Ctrl takes out. Collisions, spawns, item spawners, shapes and points, and the
  models on the stage's own layers (draw range 0, 1, 3, 4: never the background layers); hidden and locked ones never.
  **Several selected** move together: drag one of them, W / A / S / D, Q / E (about their shared middle), Properties'
  summary (Move by, Turn by, Delete), one undo step each.
- **Attach to a model** (the magnet): Properties' **Attach to model...** / **Detach**, the view's right-click menu, the
  scene tree's menu (or drag onto the model there): a collision, a point or a shape moves, nudges and turns with the model
  (a magnet in the scene tree). On a still model it is an editor-time link (written where it is: "baked"); on an animated
  part with a skeleton a collision is bound to its bone instead, and follows it in game. **Gimmicks attach the same way**
  (a spring, a ladder, water, a conveyor, damage shapes, wind ...: a custom spring model with its spring): they move,
  turn and are deleted with the model (Delete asks), are built where the model put them, and Take parts' paired gimmicks
  (1.12: 75m's ladders ...) come attached to their copied model. A gimmick doesn't follow an animated model in game
  (Sm4shCloneTool 2.10 makes its gimmicks once, where they are written): Properties says so.
- **The rotation sphere** (Models mode, T): three rings, X red, Y green, Z blue, their back halves dimmed, the one under
  the mouse bright, the angle shown while dragging, Properties' Rotate fields following; the outer ring turns about the
  view axis, inside the sphere turns freely; Shift: 15 degree steps; several selected turn about their middle. Collision
  is 2D in game: what is attached to a model tipped forward / back keeps its shape (it follows the model's place and its
  turn about the view axis; the log says so). The side view turns about the view axis only.
- **Clicking picks what is seen**, whatever its layer: the pick draws the layers as the view does (the far layer first,
  then the stage over it; see-through parts only where they are seen). **Alt+click** picks the one behind. The cause
  (1.12): the pick drew every layer in one depth pass, so a far layer's geometry in front of the stage (Battlefield's sky
  dome) took clicks meant for what was drawn over it.
- **Ctrl+Home** resets the camera (View > Reset the camera). **Properties' drawing settings apply at once** (each its own
  undo step; the Layer shows the part's own): the fix of "the layer doesn't change and isn't saved": 1.12 showed
  "(keep its own)" whatever the layer was, waited for a button for the other fields, and drew a stage part moved to a
  background layer in the stage's pass; a part whose layer you set is drawn on it (and kept with the project).
- **75m**: its ten ladders, Donkey Kong and its six lifts where its code puts them, the lifts moving as its code moves
  them (traced: 0.3 a frame, the stdat's; up the left rail, down the right; a period of 506 frames); what its code places
  that isn't traced yet (the fire, the score digits) is hidden instead of stacked at the origin, as is any still model a
  stage's code places at the origin (Duck Hunt's ducks, Game & Watch's actors...): **View > Show > Show code-placed parts
  at their origin** shows them. **Rotation fields** for collisions and shapes (Turn by, in Properties). The 1.12 audit's
  leftovers: no false "texture id names 2 pictures" error on the game's own folders (Omega forms ...), a toggle for the
  general shapes' labels (View > Show), other/StageEdit's sets (s01 - s05, View > Layout).

Not confirmed in game: an imported model's skeleton, skin and .omo in a match (the files are what the game's readers take,
read back by the clone tool's and Sm4shCommand's readers; not loaded in the game yet), the selection's behaviour on
stages not tried. Not traced yet: 75m's fire, most stages' code-moved parts (1.14: the stages' own code run in an
emulator for the preview).

![An imported rigged model, its clips in the import dialog](screenshots/54_import_animation.png)

**1.12.0** (on **Sm4shCloneTool 2.10**: no executable change): **paired gimmicks, a stage template, and
the fixes of a check of every vanilla stage.**

- **Take parts: "Also add its gimmick"**. Click a part its stage's own code pairs with a gimmick and a check box shows
  what comes with it and where that was read: 75m's ladders (`stc_HASIGO_01_set` .. `_10_set`), Palutena's Temple's
  ladder and spring, Wrecking Crew's ladder tiles, Delfino Plaza's sea (water), Kongo Jungle 64's barrel cannon, Hyrule
  Castle 64's tornado, the Great Cave Offensive's trucks (damage shapes that hurt), Castle Siege's statues (damage shapes
  that take hits), Mario Maker's conveyor pieces. Ticked, the part comes with the clone-side gimmick (a `_tag_LDR`
  ladder rectangle at the ladder's place and size ...), placed with the part (to the spot clicked too). Parts with no
  pair show no check box. Every place and size is the game's code's (constants, the stage's own stdat file, its
  collision file): the internals notes' "Paired gimmicks (1.12)" has the table with its addresses.
- **File > New from template** (Ctrl+Alt+N): **"Miiverse, neutral lighting, rising top platform"**, built from your own
  Miiverse folder: its main stage and platforms (its posts, which only its own code places, left out), a plain even
  light (white from the front and above, mid ambient, no tint), and its top platform rising up and coming back down
  now and then the way Kalos Pokemon League's hall platforms do, with Kalos's own timing and motion read in its code:
  10 s down, up 200 in 2.6 s (accelerating), away for 30 s (the rides there and back and a room's 25 s), back down in
  1.8 s (slowing), no warning first, and again every 44.5 s. It uses the editor's own systems (the platform's keys with
  its collision bound, played once, started by a Logic rule with a timer), so it works on the stage clone in game;
  save it as a new stage clone.
- **A check of every vanilla stage folder (138) found display problems; 1.12 fixes them**: Town and City drew nothing
  (a guest skinned to a bone scaled to 0: one part can no longer blank the view); draw ranges follow the game's render
  layers (read in its code): only draw ranges 2 / 5 that are far by their geometry are the far layer, so Battlefield's
  ring neon and grass, glows and effects on the stage are drawn with the stage again; parts that are **states** of one
  thing (Gamer's doors and poses, Flat Zone X's screens, Final Destination's forms, Wily's A / B ...) show one at a
  time (**View > Layout > States** picks which; the checks warn that a stage clone draws every state); render helpers
  (draw range 6, blend buffers) are never drawn; event overlays (fades, white-outs) and animated joints at the origin
  are hidden by default; bound collision is drawn where its bone puts it at frame 0 too, and the stages' own link names
  (`NAME__TAG__`, `__BoneNN__`) resolve; F frames the play area (the camera range); the .omo named after its folder is
  played; a missing texture is grey; an empty folder says so.

- **Editing**: an **imported model is always seen**: its middle goes to the spot clicked (a model whose own origin is
  far from its geometry used to land out of view: the cause of "it only shows when it is Battlefield's size"), the view
  frames it and selects it, and a model far from the stage's size (centimetres, 100 x) gets a question with **Fit to
  stage** (80 % of its width). **W / A / S / D** in the view move the selection (a model, a collision, a point, a
  spawn, a gimmick) by the nudge distance (Settings; the snapping grid's step by default; Shift 10 x, Alt 0.1 x) and,
  with nothing selected, the camera (Settings > Camera step); **Q / E** (and Stage > Rotate the selection) turn a
  model, a collision or a gimmick shape about its middle by the rotate step (15 degrees; Shift 90), what is under it in
  the scene tree with it; each an undo step. The mode keys moved to make room: **1** select, **2** draw collision,
  **3** draw a drop-through platform. **Spawns, respawns, item spawners and Final Smash points are hidden by default**
  on a stage opened without a saved view (View > Hide by group; one selected in the scene tree is still drawn;
  Settings > View restores the old default).
- Not in 1.12 (asked during it; 1.13): imported models' own skeletons and animation clips as the part's .omo (the clone
  tool's 2.0 converter, for stage parts); rotation fields in Properties for collisions and gimmick shapes (models have
  theirs; Q / E turn all three).

Not confirmed in game: the template's platform and rule on a stage clone (the editor's preview runs them; the
interpreter is 2.10's, run in an emulator), the paired gimmicks' fighter side (as 1.7 - 1.10). Not seen beside the
game's own picture: Battlefield's night neon, the Omega skies, Boxing Ring's darkness, the stages' starting states.

![Take parts: a paired part and its gimmick](screenshots/48_take_parts_paired_gimmick.png)

**1.11.0** (on **Sm4shCloneTool 2.10**): **codable hazards: your own stage logic, one layout at a time,
the hazards' shapes and paths, a models gizmo, click to place.** The **Logic tab** (Stage > Logic, Ctrl+Shift+L, or the
bottom panel's tab) holds the stage's own **rules**: *when* (the match time or every n seconds, a timer reaching 0, a
fighter / item in a trigger area, a landing on a trigger platform, a hazard set off, an animation ended or playing, a
variable compared, a random chance, sudden death; each can be "not") *do* (start / stop / restart an animation, show /
hide a part, switch its collision off / on, turn a conveyor / wind / hurting damage shape / spring / water off or on or
set its speed, direction, angle, damage or power, set / add a variable, start a timer, set off another hazard), each
rule running each time it becomes true, every frame while true, or once a match, chosen from lists, with **three
presets** (a platform that falls every 10 seconds, a lava floor switched on when someone enters an area, a switch that
plays an animation). They are written into the stage file and run in game by Sm4shCloneTool 2.10's interpreter on the
stage clones (checked when the stage loads, one bounded pass a frame, the battle's own random numbers); the timeline's
playback shows what the editor can simulate. **View > Layout**: one collision file / course / guest set at a time
(Mario Maker's course pieces no longer drawn all at once; **Smashville's guest set** chosen there); **background
layers** drawn behind the stage; **labels** laid out without overlaps; the **hazards' hit / hurt shapes and paths**
from the stages' code (Smashville's balloons, Kongo Jungle 64's barrel, Hyrule Castle 64's tornado, moving platforms,
conveyors), each a group of Hide by group; **Select and move models** (T: a gizmo with axes, a plane, a ring and a
scale box); **Import** and **Take parts** ask for a click where they go first; the Take parts preview finds textures
kept in other parts. See "Codable hazards (1.11)" and "The view and the window (1.11)". Run on the game's code in an
emulator, not seen in a match yet. Build your project again (with the new `.wps` on Aroma).

![The Logic tab: a preset's rule and a sudden death rule](screenshots/44_logic_tab.png)

**1.10.0** (on **Sm4shCloneTool 2.9**): **ready-made hazards from other stages, animations that
restart, Smashville's guests where the game puts them, a preview in Take parts, labels and groups you can hide.**
Stage > Add gimmick > Hazards > **Tornado (from Hyrule Castle 64)** copies Hyrule Castle 64's tornado (its three model
parts by their own names) and its values from that stage's own parameters, with a **path** across the view (Tornado
path segment adds more, up to 4): on a stage clone Sm4shCloneTool 2.9 makes it with Hyrule Castle 64's own code. It
waits, comes along one of its segments, catches fighters, spins them up and launches them, then leaves; its timing,
speed, catch area and launch are in the path points' Properties. The Timeline's Starts row has **Restarts** (the
animation starts again each time its event comes again; a time: every that many seconds) and **When an item touches
area n**. The Great Cave Offensive turned out to have **no wind** (its "Wind" areas are where fighters enter from the
air): the 1.8 wind stays the one. **Smashville's guests** are drawn at their places behind the stage, posed with their
shared animations (one set of the stage's 25; the others hidden): see "Ready-made hazards (1.10)". **Take parts from
another stage**: click a part's name to see it in a preview beside the list (the viewport's renderer, game or simple
view, at its place in game; drag to turn it, Play, its bound collision). **View > Show > Labels** (Ctrl+L) and the
labels of each kind; **View > Hide by group** switches whole groups off (spawns, respawns, item spawners, points,
boxes, each collision kind, ledges, each hazard kind, models by layer or prefix; Show all), kept with the project and
never written to the stage. Build your project again (with the new `.wps` on Aroma). Not seen in a match yet.

![Take parts from another stage: a part's preview](screenshots/36_take_parts_preview.png)

**1.9.0** (on **Sm4shCloneTool 2.8**): **animations that play once or start on an event, material
colour / visibility keys, the Master & packs tab, rigged meshes skinned.** In the Timeline tab a keyed part now
**Plays: Once** (it holds its last frame) and **Starts**: at the match's start, after a time, when a fighter touches a
**trigger area** or lands on a **trigger platform** (Stage > Add gimmick > Animation triggers), when a 1.8 hazard is
set off (its code: kind x 10000 + number; a damage shape's trigger 4 x 10000 + n starts animation n), or when another
animation ends; an event the editor can't see plays in the preview at the frame you give it. **Keys of** picks a bone,
a **material** (its colour gain and effect gain: red, green, blue, alpha) or the meshes' **visibility**; they are
written as the part's `model.mta`, the material animation the game plays. In game, Sm4shCloneTool 2.8 plays them with
the game's own model calls (Kongo Jungle 64's barrel's one-shot model): see "Animations on events (1.9)". **File >
Master & packs** brings Sm4shCloneTool's master executable scan, patch pack export and merge into this window. Meshes
skinned to several bones (Gaur Plain's rings) now move with their bones in both views. And the **falling platform**
falls as Mario Maker's donut block does, with its own values (60 frames stood on, a shake, then 0.05 a frame faster up
to 1.0: read from the game's `MarioMaker_f_stdat.bin`); in 1.8 they were approximated. Run on the game's code in an
emulator, not seen in a match yet. Build your project again (with the new `.wps` on Aroma). **Fixed**: parts that only
the stage's own code places and poses (Smashville's guests: skinned characters with no animation of their own, posed
from the stage's shared `dys_common_set` animations) were drawn in their rest pose at the stage's origin, all stacked;
they are now hidden by default, marked "stage code only" in the scene tree with the reason, and the checks warn that a
stage clone would draw them there in game (delete them, or animate them with keys). Stage > Add gimmick > Hazards from a
selected collision works from the window again.

![A part waiting for a trigger area, playing once: its Starts row in the Timeline tab](screenshots/32_anim_events.png)

**1.8.0** (on **Sm4shCloneTool 2.7**): **conveyors, wind, barrel cannons, damage shapes and breaking /
falling platforms that work in game.** Stage > Add gimmick > **Hazards**: wind (a strength and an angle), a selected floor
line made a conveyor (a speed), a selected collision or part made a breaking platform (its life or hits, coming back
after a time) or a falling platform (Mario Maker's donut blocks: a delay, a top speed, coming back), Kongo Jungle 64's
barrel cannon copied with its own class doing the work (a launch angle and power, auto-fire or the player's own), and a
selected damage shape made to hurt (an attack) or to take hits (a life; breaking its part or setting off another
hazard). Sm4shCloneTool 2.7's executable patch makes each with the game's own objects and code, the way the stage that
has it does, and runs the platforms and the damage shapes each frame: see "Hazards in game, part 2 (1.8)". All of it run
on the game's own code in an emulator; not seen in a match yet. Build your project again (with the new `.wps` on Aroma).

**1.7.0** (on **Sm4shCloneTool 2.6**): **ladders, springs, water and damage floors that work in game.**
Stage > Add gimmick > **Ladder**, **Spring**, **Water** put the game's own hazards on your stage clone: Sm4shCloneTool
2.6's executable patch makes them in game with the game's own objects (the ladder of Angeland and 75m, the spring of
Flat Zone X and Windy Hill, Delfino Plaza's water) from the rectangles the editor writes, the way those stages make
theirs. A spring's **Power** is typed in Properties. Stage > **Damage floors** gives spikes, lava and frostbite lines an
attack (damage, angle, knockback, effect): in a new stage slot they now hurt. Run on the game's code in an emulator,
not yet in a match. Other stages' own hazards (Kongo Jungle 64's barrels, Mario Maker's conveyors, breaking platforms,
wind, enemies) are their stages' code: what was traced and why they aren't in this release is in "Hazards in game
(1.7)".

![Hazards: a ladder, a spring (its power on its page) and water on a Battlefield clone](screenshots/28_hazards.png)

Also in 1.7: **the game view** (View > Game view, V; on by default). The stage is drawn the way the game's own
shaders draw it: per-vertex lighting from the stage's light sets (their angles now read from the game's code), the
light sets' fog colours changing over the day, each material's fog, layers, colour gains, reflection and UV scrolling
as its shader uses them, the stage's always-on effects (Battlefield's leaves), and glare. The simple view is the
toggle. Not yet set side by side with the game's own picture; what it approximates is in "The game view".

**1.6.0**: **gimmicks: the collision file's gimmick sections, and what the game does with each.** Water,
lava, ladders, trampolines and enemies were looked for in the game's code and in every one of its collision files
(all 207): what a new stage slot (the game's generic stage) does on its own and what only a stage's own code does is
now said in the editor, and everything the files hold for it can be edited:

- **Damage floors work in a new stage with the Hurt surface** (0x1F): the game asks the stage for a damage floor's
  attack, and the generic stage answers for Hurt lines (its own default attack) but not for **spikes, lava or
  frostbite** (0x12-0x14), which hurt only on stages whose own code gives them an attack (Mario Maker, Orbital Gate,
  the Great Cave Offensive, My Stage). The surface list says which is which, and the checks warn about a spikes /
  lava / frostbite line ("use Hurt").
- **Final Smash points** (the general points every stage has: where Olimar's, Ike's, Ness's and Pit's Final Smashes
  happen) are read by every stage, a new one too: they are in the scene tree (**live (works in game)**), drawn in the
  viewport, dragged or typed; Stage > Add gimmick > Add Final Smash points adds the ones a stage lacks.
- **Damage shapes** (spheres / capsules that hurt or take hits: the Great Cave Offensive's trucks, Luigi's Mansion's
  pillars), **general shapes** (rectangles, circles, paths, points: wind areas, hiding places, floors' paths) and the
  other **general points** (barrel cannons, treasure chests) are read only by a stage's own code: they are kept, shown
  (**stage code only**), and editable (drag the middle, a corner, an end, the radius; type their values; rename, add
  from Stage > Add gimmick, delete), written as the game's own (the editor's rebuild the game's entries byte for
  byte), but a new stage slot doesn't use them.
- **Water, ladders, springs (trampolines) and the stages' enemies aren't in the collision files at all**: they are
  objects each stage's own code makes, with their places in that code (the game's ladder, spring and area objects are
  known: see "Gimmicks (1.6)"); the only enemy generators are the Master Core battle's. Making them on a new stage slot
  needs an executable part like 1.4's stage motion: that is **1.7** (above: ladders, springs and water). Enemy generators are read (and
  kept byte for byte) so that every collision file of the game now reads whole.

1.6's projects, saving and building were unchanged (Sm4shCloneTool's core 2.5.0); 1.7 includes Sm4shCloneTool 2.6.0, 1.8
Sm4shCloneTool 2.7.0.

**1.5.0**: **animate your own parts with keys.** Select a model you imported (or a part taken from
another stage, or one of the stage's own) and **Animate with keys** (its Properties, or Stage > Animate part with keys):
it becomes an animated part the way the game's own are (a `dyr_` folder with a skeleton: a still model gets one bone at
its middle, or at the pivot you type, and its meshes are put on that bone without moving), and the collision under it
in the scene tree is bound to it. Then key its **position, rotation and scale** (its root bone, or any bone of a
skeleton) in the **Timeline tab**: **K** keys the bone at the frame shown, a double-click on a lane adds a key there,
click / Ctrl+click selects, a drag moves keys (whole frames, on a snap of 1 to 60 frames), Del, Ctrl+C / Ctrl+V, the
value fields, the **easing** of each segment (linear, ease in, ease out, ease in-out, step), the **length** in frames
and the **play mode** (Loop, Ping-pong). The viewport plays it at once (Space, or scrub), the bound collision drawn
where the game puts it; every change is one undo step; the keys are saved in the project (an older project opens as
before). It is written as the part's **`.omo`**, the animation the game plays for a model folder, laid out as the
game's own animated stage parts', and read back frame by frame by the editor's reader and by Sm4shCommand's. **In
game** the part plays it through the game's own animation of its folder, and Sm4shCloneTool 2.5's stage motion (no new
executable patch) moves the bound collision with it: checked on the game's code in an emulator, not yet in a game.
**The game loops every stage animation** (read in its code: nothing in the files picks once or ping-pong), so
Ping-pong is written into the frames (there and back) and **Once can't be done** (listed, not selectable; "Animating
your own parts (1.5)" has a way to hold a pose). Also read in its code: the game loops an animation every frame count
- 1 frames (its last frame never shows: the game's own looping parts repeat their first frame there), so the editor
now plays the stage's animations that way (Kongo Jungle 64's platform: a 499-frame loop; 1.4 played 500).
Sm4shCloneTool's core is 2.5.0 as in 1.4: building is unchanged.

**1.4.0**: **moving platforms move in game.** Collision bound to an animated part (the scene tree's
"bound" links: a moving platform copied from another stage, such as Kongo Jungle 64's, or your own collision under a
`dyr_` part) now follows that part's bone in game, and carries whoever stands on it: the editor is built on
**Sm4shCloneTool 2.5.0**, whose executable patch (stage motion) makes the game's generic stage, which every new stage
slot runs, move a stage clone's bound collision every frame the way the game binds collision to a model joint (the
bone's place, rotation and scale). It is part of every executable output a build makes (the patched `cross_f.rpx`, the
Aroma patch file, the Cemu graphic pack): **build your project again** and install its new executable output. In the
editor, the scene tree says **bound (moves in game)**, and while the stage's animations play the bound collision is
drawn where the game puts it (rotation and scale too; a bone whose rest is turned or scaled is said in the row's
tooltip). Checked on the game's own code (in an emulator: the stage's update, the patch, the game's ground manager and
a fighter standing on the platform), not yet in a game: see "Moving platforms in game (1.4)". Animating your own
parts with keys in the timeline moved to **1.5** (done: above).

**1.3.0**: a **scene tree** (the Scene panel, left, in place of the Stage list) listing every object of
the stage, Godot-style: the model parts, the collisions (their lines under them), spawns, respawns, the camera box,
the blast zone, the item spawners, and groups of your own. **Drag** one onto another to make it its child (a
collision of a model, a model of a collision, a spawn of a model ...), between two to put it there, onto the empty
space to take it out; it keeps its place and moves with its parent from then on (in Move mode, M, a collision can now
be dragged whole too). Rename (F2), hide (H), lock (L), group (Ctrl+G), several selected (in the tree and with
Ctrl+click in the viewport, in step both ways), a menu, undo / redo for all of it; saved in the project, an older
project opens flat. **What the game does with each link is said in the tree** (its "In game" column and tooltip):
a collision under an animated part is written as the game's own moving-platform binding (**bound**: Kongo Jungle
64's file comes out of the editor byte for byte), but **it doesn't move in game yet**: a new stage slot runs the
game's generic stage, which moves no rigged collision (found in its code: see "The scene tree"); the other links are
**baked** (written where they are) and groups are **editor only**. A **grid** over the stage in the 3D view and the
side view (the fighters' plane), under the collision, with major lines, fading with the distance in 3D: G or View >
Show > Grid, its size in the toolbar (as the snapping grid's, or its own) and in the Settings tab's new **Grid** group
(with its reset); snapping still uses the snapping grid. The Settings screenshots show example paths now.
**Motion** (moving platforms whose collision follows them in game, your own parts animated with keys) moves to
**1.4**: see "Roadmap". Sm4shCloneTool's core is 2.4.0 as in 1.2: projects, saving and building are unchanged.

**1.2.0**: a **Settings tab** (beside Properties; Edit > Settings, Ctrl+,) showing every setting the
editor remembers, grouped (folders and files, look, 3D view, editing, playback and lighting, recent projects, window),
each with its control and a line saying what it does; a change takes effect and is saved at once, as the menus' and
the toolbar's own. **Reset all settings to defaults** (it asks first and says what you lose: the remembered folders,
the recent list, the window's layout), a reset button per group, **Clear recent list** (also in File > Recent
projects), and the settings file's place with an Open folder button: see "Settings" and "How do I reset the
settings?" below. The editor now also remembers the View > Show choices, snapping to points, the surface of new lines,
loop and speed, the window's size and panels; and three settings are new: the 3D view's field of view, opening
stages in the side view, and one plain light instead of the stage's lighting. **Layout**: the window and its dialogs
were checked at 1280x720, 1366x768 and 1920x1080, with normal and with large text / high contrast, and fixed where
text was cut off or things didn't fit (the toolbar's hidden tools, the Properties panel wider than itself, squeezed
panels, check boxes that didn't show in the dark and high-contrast themes, a dialog taller than the screen: "Layout
fixes in 1.2" below, with before / after pictures in `screenshots/layout_1_2/`); the look is otherwise the same.
View > Panels brings back a panel you closed. Sm4shCloneTool's core is 2.4.0 as in 1.1.2: projects, saving and
building are unchanged.

**1.1.2**: built on Sm4shCloneTool 2.4.0's core. Its Aroma output now works where a real Wii U loads
the game: the console puts Smash 4's code at 0x0C000000 (not at 0x02000000, where Cemu puts it) and moves every address
in it, so the 2.3 plugin found none of the words it patches there. The 2.4 plugin finds where the game's code and data
are when the game starts and moves the whole patch with them; on Cemu nothing moves. The Aroma patch files it builds
are format 3: **build your project again** and copy both the new `.wps` and the new `.patch` files to the SD card (the
2.4 plugin refuses an older patch, "rebuild it with Sm4shCloneTool 2.4"). The patched `cross_f.rpx` also carries
relocation entries for its own words now. Nothing else changed. See `clonetool/aroma/README.md`, "2.4: where the
console puts the game".

**1.1.1**: built on Sm4shCloneTool 2.3.0's core. Its Aroma output works on a real Wii U: the plugin
(`clonetool/aroma/sm4shclonetool.wps`) makes its hooks through Aroma's FunctionPatcher, because Aroma puts a plugin's
memory at `0x80000000` and up, out of reach of the game's branches (the 2.2 plugin refused there: "the plugin's memory
(0x8...) is out of the game's branches' reach"). The Aroma patch files it builds are format 2 (their hooks checked for
FunctionPatcher): **build your project again** and copy both the new `.wps` and the new `.patch` files to the SD card
(the 2.3 plugin refuses an older patch, "rebuild it with Sm4shCloneTool 2.3"). Nothing else changed. See
`clonetool/aroma/README.md`.

**1.1.0**: built on Sm4shCloneTool 2.2.0's core (`clonetool/` in the package): its builds now drop a
placed clone's transient sort shifts from the executable's marker, carry the clone list in the SD / Aroma patch file
and the Cemu pack, and a clone of a vanilla fighter something was imported into gets that fighter's whole folder. A
project the editor builds can be exported as a patch pack and merged in Sm4shCloneTool ("Master executable and patch
packs (2.2)" in its README); the stages it saved are the pack's own files, merged with their new ids.

**1.0**: the 3D viewer with playback of the stage's animations and lighting, the collision editor (with spawns, respawns, camera box, blast zone and item
spawners), model import (OBJ, FBX, COLLADA, glTF), background layers, parts from other stages, save and build through
Sm4shCloneTool. See "Roadmap" for what comes next.

## What you need

- **Windows with Python 3.9 or later** (python.org; tick "Add python.exe to PATH"). Linux and macOS work too
  (`python3 editor.py`).
- A graphics card with **OpenGL 3.3** (any from the last ten years).
- Your game's **data folder** as installed (dumped, or a mod's data folder): `param/`, `ui/`, `stage/`. The stages you
  start from are its `stage/melee/<Name>/` (the normal form) and `stage/end/<Name>/` (Omega) folders.
- To make a new stage load in the game: your **cross_f.rpx** (the game's v288 executable, or one Sm4shCloneTool
  patched). Without it only the data files are made.

## Install

1. Unzip `Sm4shEasyStageEditor_v1_17.zip` anywhere.
2. Double-click **setup.bat** once (installs PySide6, moderngl, numpy and Pillow with pip).
3. Double-click **run.bat** (the window) or use **run_cli.bat** (the command line).

## Getting started

1. **File > Open project** (Ctrl+O). Pick a Sm4shCloneTool project folder (its output folder: the one with
   `sm4shclonetool_project.json`), or a new empty folder plus your game's data folder (and `cross_f.rpx`) to start a
   project. The recent projects are listed there and under File > Recent projects.
2. **Pick the stage** (File > Open stage, Ctrl+Shift+O): one of the project's stage clones, or a **vanilla stage** of
   your data folder as the base of a new one. Choose the normal form (stage/melee) or Omega (stage/end).
3. Edit (below). **Ctrl+S** saves. A vanilla stage is saved as a **new stage clone** (File > Save as new stage clone,
   Ctrl+Shift+S): give it a folder name (`MyStage`), the name the stage select shows, the stage select page (page 2
   has room for 40 new stages) and the series line. Sm4shCloneTool makes the slot (the stage-select entry, names,
   icons, the executable's new stage kind) and the editor writes your stage as its folder, in one go.
4. **Build** (Ctrl+B) writes the project's package again (the executable outputs too). Install it as Sm4shCloneTool's
   README says (`INSTALL_TO_data/` over your data folder, and one executable output).

From then on, open the clone (not the vanilla stage) to keep working on it: Save writes into it.

**Never made a stage before?** In step 2 press **Start from a template...** and pick **Blank Stage A**: a plain stage
with ground, three platforms, spawns and a camera already right. Then add parts (below), move them, and save it as a
new stage clone (Ctrl+Shift+S).

## Placing parts (1.17)

![A part following the mouse](screenshots/85_ghost_part_side_view.png)

1. Press **Take parts** (toolbar, or Ctrl+Shift+C). The **Parts** panel opens on the right with the parts you used
   lately. The first time it is empty: the browser opens by itself.
2. In the browser (**More parts...** later), choose a stage, tick the parts you want (click a name to see it) and press
   **Pick them up**.
3. The part now **follows your mouse** in the view, see-through. Move it where you want it and **left click**: it is
   placed there. Click again to place another one.
4. **Right click** or **Esc** when you are done (or **Stop placing** in the panel). **Ctrl+Z** takes back the last one.
5. Next time, the part is waiting in the Parts panel: click its picture and place it again.

Your own models work the same way: **Import a model...** (in the Parts panel, or Ctrl+I), choose the file and its
options, then click where it goes. Ladders, springs and water with a stage's look (Stage > Add gimmick) too.

Tips: the grid's **Snap** (toolbar) decides how the part snaps as it follows the mouse; the side view (Tab) is the
easiest place to put things exactly; **Pin** keeps a favourite part at the top of the list.

## The window

| where | what |
|---|---|
| middle | the **viewport**: the stage's models, and on top of them the collision, ledges, spawns (numbered circles), respawns (diamonds, R1 ...), the camera box (dashed), the blast zone (dash-dot) and the item spawners (dotted, square points) |
| left | the **Scene** tree (1.3): every object of the stage as a hierarchy (tick to show / hide one in the viewport); drag one onto another to make it its child. See "The scene tree" |
| right | **Properties** of what is selected: everything can be typed in as numbers; beside it the **Settings** tab (below) and (1.17) the **Parts** palette ("Placing parts") |
| bottom | **Checks** (problems found, each with its severity in words; double-click one to select it), the **Log** and the **Timeline** (what plays over time; (1.5) the selected part's keys on top) |
| top | the toolbars (icons with their names: file and view, the stage's tools), the snapping grid, the grid's size and the surface new collision gets, (1.17) the **Layer** shown (All layers, or one alone); in a narrow window a toolbar that doesn't fit goes on a second row |

**Views**: 3D (orbit with the right mouse button or the arrow keys, pan with the middle button or Shift+arrows, zoom
with the wheel or + / -), and the **side view** (Tab): looking straight at the plane the fighters play on (z = 0),
without perspective, which is the easiest way to edit collision. **F** frames the stage. **Space** plays the stage's
animations (below); View > Show turns the grid (G), models, background layers, collision, normals, spawns, boxes, item
spawners and labels on and off.

**Selecting**: click a collision point, line, ledge, spawn, box side or item spawner point (they are picked before the
models), or a model; Ctrl+click adds one more (or takes it out). Drag a point, a line, a spawn or a box side to move it;
in Move mode (M) drag a model, or a whole collision by one of its lines. Esc selects nothing.

**Accessibility**: every action has a menu entry, a keyboard shortcut (Help > Keyboard shortcuts, F1) and a tooltip;
nothing is shown by colour only (floors are solid lines, walls dash-dot, ceilings dotted, drop-through platforms
dashed with little down arrows; ledges are hooks labelled L / R; the legend is in the viewport's corner); **text size**
Ctrl+= / Ctrl+- / Ctrl+0 (the viewport's lines and labels follow); **High contrast** (Ctrl+H: black and white with bright,
thicker lines) and a light theme in the View menu. The panels are docks: drag them elsewhere, or close one; View >
Panels shows it again (and Reset the panels puts them all back).

## The scene tree

![The Scene panel: Kongo Jungle 64's moving platforms bound, a group, models and collision linked](screenshots/23_scene_tree.png)

The **Scene** panel (left; View > Panels brings it back) lists every object of the stage as a tree, the way Godot's
scene dock does: the model parts, the collisions (their lines under them: select one to edit it), the spawns and
respawns, the camera box, the blast zone, the item spawners, and **groups** of your own. The stage's lights are not
in it: the editor plays them but doesn't edit them.

- **Parent and child**: drag one row (or several) **onto** another to make them its children, **between** two rows to
  put them there, onto the **empty space** below the rows to take them back to the top level. Or right-click > Make a
  child of, Ctrl+Right (a child of the row above), Ctrl+Left (out of its parent, one level). A child **keeps its
  place** when it gets its parent, and **moves with its parent** from then on: moving or turning a model (Move mode,
  or Properties > Move / rotate / scale, "What is under it moves too") or moving a collision (Move mode: drag it by a
  line, or Properties > Move by) moves everything under it, children of children too.
- What can be under what: models, collisions and groups can have children; models, collisions, spawns, respawns,
  item spawners and groups can be children. The camera box and the blast zone belong to the whole stage (they stay at
  the top level). Something can't go under itself or its own children. A refused drop says why in the log.
- **Rename** (F2, or click the selected row's name): a model renames its folder, a collision its name; a group, a
  spawn or a box gets a name in the editor only (the game's own names of spawns and boxes are kept).
- **Hide** (the row's tick box, or H) and **lock** (L): hidden objects aren't drawn in the viewport, locked ones can't
  be picked or dragged there (they can still be selected in the tree); both count for the children too.
- **Several selected**: Ctrl / Shift+click in the tree, Ctrl+click in the viewport; the two show the same selection.
  Properties shows the first (and says how many more).
- **Groups**: Ctrl+G (or the Group button) puts the selected in a new group; deleting a group (Del) puts its objects
  back where the group was.
- (1.5) A part **animated with keys** has a key icon and says **keys (plays in game)**; collision under it is **bound
  (moves in game)** (see "Animating your own parts (1.5)").
- (1.6) The collision file's **gimmicks** (damage shapes, general shapes and points) are rows too: **live (works in
  game)** for the Final Smash points, **stage code only** for the rest (see "Gimmicks (1.6)"). They can be put under a
  model or a collision (they move with it in the editor and are written where they are).
- The **filter** field keeps the rows whose name has its text (and their parents). F frames the selected row in the
  viewport, Del deletes it. Every change is one undo step (Ctrl+Z).
- The tree is saved with the stage, in the project's `sm4sheasystageeditor.json`. A stage saved before 1.3 (or a
  vanilla stage) opens flat, its moving platforms' collision already under their parts.

### What the game does with a link

The game has no scene tree: what a link becomes in the files is shown in the tree's **In game** column (and its
tooltip, and the top of Properties), so nothing is a surprise in game:

| link | In game | what is written |
|---|---|---|
| a collision under an **animated part** (a `dyr_` folder with a skeleton; (1.5) a part you animated with keys) | **bound (moves in game)** | the game's own moving-platform binding, as Kongo Jungle 64's: the rig flag, the part's folder as the collision's link (its subname), its points relative to the bone's rest position (use_start / start). Under a part with several bones, right-click > Follow the bone picks one (its name and index are written too; the game's own stages leave them empty). **In game it moves with that bone** (1.4, below) |
| a collision under a **still model** or under another collision | **baked** | its points where they are (the editor moved it with its parent) |
| a **model** under a model or a collision | **baked** | its vertices where they are: the stage's model list has no parent, so in game it is a model of its own. Under an animated part it doesn't follow that part's animation |
| a **spawn**, respawn or item spawner under a model or a collision | **baked** | its point where it is: spawns are fixed points in game, under a moving model too |
| a **group**, a name given in the editor, hidden, locked | **editor only** | nothing in the stage's files (only in `sm4sheasystageeditor.json`); an object in a group is written where it is |
| no parent | (blank) | written as it is |

### Moving platforms in game (1.4)

![Kongo Jungle 64's moving platform a quarter into its loop: its collision drawn where the game puts it](screenshots/25_bound_platform_moving.png)

In Smash 4 a stage's own code moves its rigged collision; a new stage slot runs the game's **generic stage class**
(StageBaseCafe; StageBaseEnd for Omega), whose update moved none, so until 1.4 a bound collision stayed where it was
saved while its model moved. **1.4 is built on Sm4shCloneTool 2.5**, whose executable patch (its README's "Stage motion
(2.5)") adds that to the generic stage's update, for the project's stage clones only (every vanilla stage runs as
before):

- each frame, a collision **bound** to a part (the rig flag, its link naming the part's folder: what the scene tree
  writes, and what a copied moving platform has) is moved to the part's bone (the first, or the one Follow the bone
  picked: the joint index written for it) the way the game binds collision to a model joint: the bone's place, its
  rotation about the fighters' axis and its scale, given to the collision's ground by the game's own functions;
- the game's ground manager then places every point at the bone's place + rotation x (scale x point), after keeping
  its previous place: the game's moving-ground carry, so **a fighter standing on it rides it**;
- it is in every executable output a build makes (patched `cross_f.rpx`, Aroma patch file, Cemu graphic pack): **build
  the project again** (Ctrl+B) and install the new output once; the stage's own files don't change.

In the editor, while the animations play (or at any frame but 0) a bound collision is drawn where the game puts it
(position, rotation, scale), so what you see is what the game does. Its points are the bone's local space: written
relative to the bone's rest place, as Kongo Jungle 64's are. A bone whose rest is turned (about the fighters' axis)
or scaled turns / scales its collision in game too: the scene tree's tooltip says so (the bones of the game's moving
platforms and of imported parts have no such rest).

## Animating your own parts (1.5)

![An imported island animated with keys: its keys in the Timeline tab, its bound collision moving with it](screenshots/26_keyframes_timeline.png)

**Animate with keys** (the part's Properties, Stage > Animate part with keys) makes a part ready for keys the way the
game's own animated parts are made, in one undo step:

- its folder becomes a **`dyr_` folder** (`stc_island_set` -> `dyr_island_set`): every animated part of the game's
  stages is one (the game's links to animated models, and Sm4shCloneTool 2.5's stage motion, find them by that name);
- it gets a **skeleton** if its model isn't on one: an imported model (its meshes on no bone) gets a one-bone skeleton,
  the bone at its **pivot** (the model's middle, or the x, y, z you type in Properties first) and its meshes put on that
  bone (bind 8, their vertices in the bone's space: the model doesn't move), as Kongo Jungle 64's platforms are; a part
  on bones already (a copied moving platform, Yoshi's Island's blocks) keeps its skeleton, its first bone the pivot;
- the **collision under it** in the scene tree is **bound** to it: **bound (moves in game)**, as in 1.4;
- its keys start empty: a part with an animation of its own (copied from another stage) plays it until its first key,
  which replaces it.

The scene tree shows it with a **key icon** and **keys (plays in game)** (its tooltip: how many keys, the length, the
mode). Then its keys, in the **Timeline tab** (Properties > Edit keys raises it, taller): the bone picked (an imported
model has one; any bone of a skeleton can be keyed), its **length** in frames (60 a second), how it **plays**, the
**snap** for dragged and added keys, and a lane each for **position**, **rotation** and **scale**:

| what | how |
|---|---|
| add keys | **K** (or Add key): position, rotation and scale of the bone at the frame shown, each at its value there now (the motion doesn't change until you change the key); a double-click on a lane: that channel there |
| select | click a key; Ctrl+click one more; Ctrl+A all of the bone's |
| move | drag (whole frames, on the snap's step; the selected keys together, kept inside the length) |
| values | the value fields (the selected keys of one channel: each field sets that axis of every one): position in units, added to the bone's rest; rotation in degrees about x, y, z (turned in that order, after the rest's); scale times the rest's |
| easing | of the segment from a key to the next: **linear**, **ease in** (slow start), **ease out** (slow end), **ease in-out**, **step** (the value held, then a jump); the key's shape says which (diamond linear, circle with a tick on the eased side, square step: not colour only) |
| delete, copy, paste | Del; Ctrl+C; Ctrl+V at the frame shown (each key at its distance from the first) |
| go to | click / drag the ruler or a lane; Left / Right (Alt+, / Alt+. anywhere): the previous / next key |
| length, play mode | **Loop**: from frame 0 to the length, again and again (the last key eases on to the first key one length later, so it joins up); **Ping-pong**: there and back; **Once**: (1.9) to the length, then it holds its last frame |

Every change is one undo step (Ctrl+Z / Ctrl+Y); the viewport shows it at once, playing (Space) or at the frame shown,
the bound collision where the game puts it. Stop animating (Properties) removes the keys and the animation (the part
stays a `dyr_` part with its skeleton, at rest). The keys are saved in the project's `sm4sheasystageeditor.json`, with
the stage; a project from before 1.5 opens as it did (its parts' `.omo` files play as they are).

**What is written**: the part's animation, `animation/<folder>/<folder>.omo`, which the game plays for that model
folder, in the layout of the game's own animated stage parts (Battlefield's kind of node: position, rotation and scale
tracks, 16 bits over their range, a constant track where nothing moves); the skeleton (`model.vbn`), the model on its
bone (`model.nud`) and the collision's binding as above. A key's frame is a whole frame; an animation of L frames is
written as L + 1 frames, its last one a copy of its first, as the game's looping parts are (the game never shows that
frame: below). The checks (F7) say when a keyed part has no key yet, or keys on bones its skeleton doesn't have.

**Loop, ping-pong, once in game** (1.5; (1.9) Once now works on the stage clones: "Animations on events (1.9)"): the
game turns looping on for every stage model's animation when it loads it, and
only a stage's own code ever turns it off; the generic stage a new stage slot runs never does (its code, read through:
"How the editor reads the files"). Nothing in the stage's files picks it. So every animation loops: **Ping-pong** is
written into the frames (forward, then back: 2L + 1 frames) and plays the same in game; **Once** can't be written (it
is listed but can't be picked). To hold a pose, make the animation long (up to 65534 frames, about 18 minutes) with
its last key early: the part holds it until the loop's end.

## Gimmicks (1.6)

![A Battlefield clone in the side view: its Final Smash points (live), an area and a damage shape added (stage code only)](screenshots/27_gimmicks.png)

A stage's collision file holds, besides its collision, spawns and boxes, **gimmick sections**: damage shapes, general
shapes and general points (and, on one stage, enemy generators). The game's own stages use them from their own code;
a new stage slot runs the game's generic stage, so what each does there was read in the game's code (v288):

| what | where in the game | in a new stage slot | in the editor |
|---|---|---|---|
| **Hurt** surface (0x1F) | the Great Cave Offensive's danger zones, Master Core's arena | **hurts** (the generic stage's own attack) | a surface kind of any line |
| **Spikes / Lava / Frostbite** surfaces (0x12-0x14) | Mario Maker, Orbital Gate | **don't hurt** (only some stages' code gives them an attack); **1.7: hurt on the stage clones with Stage > Damage floors' attack** | a surface kind; Stage > Damage floors; the checks warn when a type has no attack |
| **Final Smash points** (general points `_tag____0000_Kirifuda...`) | every stage (Pikmin, Ike1, Ness) | **live**: read by every stage | drawn (a triangle, solid), dragged / typed; Stage > Add gimmick > Add Final Smash points |
| **damage shapes** (sphere, capsule; Damager hurts, Damagee takes hits) | the Great Cave Offensive's trucks, Luigi's Mansion's pillars, Castle Siege's statues, Master Core | kept, not used (stage code only) | drawn dashed, dragged (middle, capsule end, radius), typed, renamed, added, deleted |
| **general shapes** (rectangle, circle, path, point) | the Great Cave Offensive's wind areas, Gamer's hiding places, Wrecking Crew's floors, Flat Zone X's fire steps | kept, not used | drawn dashed (filled lightly), dragged (middle, corners, radius, path points), typed, added |
| **other general points** | barrel cannons, treasure chests, pillar places | kept, not used | as the Final Smash points |
| **enemy generators** | the Master Core battle's own files | (not a stage's main file) | read and kept byte for byte (not shown) |
| **water, ladders, springs / trampolines** | Delfino Plaza, Wuhu Island; 75m, Wrecking Crew; Windy Hill, PAC-LAND, Flat Zone X | not in the files: each stage's own code makes them; **1.7: made on the stage clones** (Sm4shCloneTool 2.6) from tagged rectangles | Stage > Add gimmick > Ladder / Spring / Water ("Hazards in game (1.7)") |
| **conveyors, wind, barrel cannons, breaking / falling platforms, damage shapes** | Mario Maker, Peach's Castle 64; the Great Cave Offensive; Kongo Jungle 64; Pyrosphere, Wrecking Crew; Luigi's Mansion | each stage's own code; **1.8: made on the stage clones** (Sm4shCloneTool 2.7) | Stage > Add gimmick > Hazards ("Hazards in game, part 2 (1.8)") |
| **stage enemies** | PAC-LAND, Wrecking Crew, the Master Core battle | each stage's own code | not done ("Hazards in game (1.7)") |

- **Add one**: Stage > Add gimmick (at the view's middle): Add Final Smash points; Damage shape: hurts (sphere) /
  takes hits (capsule); Area (rectangle / circle); Path; Point. It is selected: drag it in the viewport, or type its
  values in Properties (x, y of its middle, width / height, radius, a capsule's length along x / y, z for a point) and
  its **name** (its tag: a stage's own code finds it by it).
- **Select and drag**: click its middle, a handle (a corner, an end, the radius) or inside an area; the selected one
  shows its handles. Del deletes it. Every change is one undo step. View > Show > Gimmicks hides them all (the Settings
  tab has it too); the scene tree hides / locks one.
- **The checks** (F7): a gimmick outside the blast zone, an empty rectangle or a radius of 0, a Final Smash point the
  game can't read (not a 3D point) or far from the stage, a missing Final Smash point (info), spikes / lava / frostbite
  lines (warning: they don't hurt in a new stage), Hurt lines (info), and how many gimmicks only a stage's own code
  would use (info).
- The game's own names are kept; new ones are named as the game names them (`GeneralRect__tag_EDT0001_00_Area`,
  `DamagerSphere_00_EditSphere01`, its tag's id worked out the game's way).

**Other stages' hazards** (Kongo Jungle 64's barrel, Peach's Castle 64's and Mario Maker's conveyors, Pyrosphere's
and Wrecking Crew's breaking platforms, the Great Cave Offensive's wind, Halberd's cannon, Norfair's lava...): every
one of them is its own stage's code (surveyed class by class in the game's code: which of the game's gimmick
functions each stage's code calls): a new stage slot runs none, and Take parts from another stage brings a hazard's models,
animations and moving collision but not what it does. Moving platforms are the exception (1.4 / 1.5). The others need
an executable part each and are planned with the ladders and springs (Roadmap).

## Hazards in game (1.7)

![Stage > Damage floors](screenshots/29_damage_floors.png)

On a **stage clone** built with Sm4shCloneTool 2.6, these work in game (its executable patch makes them at the end of
the stage's setup, with the game's own objects and data, as the stages that have them do; on the tool's stage clones
only):

| what | how to add it | what the game gets |
|---|---|---|
| **Ladder** | Stage > Add gimmick > Ladder (a 10 x 60 rectangle from the view's middle up) | the game's ladder (GconEventLadder, as Angeland's and 75m's): from the rectangle's bottom to its top, climbable across its width |
| **Spring** | Stage > Add gimmick > Spring (24 x 8, Flat Zone X's size); **Power** in Properties | the game's spring (GconEventSpring, as Flat Zone X's and Windy Hill's): its area the rectangle, its power the one you type (the game's own 2.0 by default; Flat Zone X's 3.5) |
| **Water** | Stage > Add gimmick > Water (160 x 40) | a water area with the game's water data (Delfino Plaza's): fighters swim in the rectangle |
| **Spikes / lava / frostbite floors** | give a line the surface (Properties), then Stage > **Damage floors**: tick the type, set its damage, angle, knockback growth, base and set knockback, effect | the generic stage's floor attack with your values when a fighter touches the line (untick: no attack, the line doesn't hurt) |

- They are tagged rectangles in the collision file (`_tag_LDR0001_Ladder`, `_tag_SPR0001_Spring`, `_tag_WTR0001_Water`;
  a spring's power and each floor type's attack are general points with the same tag: `_tag_SPR0001_Power`,
  `_tag_DMG0001_Spikes` / `_tag_DMK0001_Spikes`), drawn with rungs / a coil / waves, **live (works in game)** in the
  scene tree. Drag and resize them like any area; the settings points aren't drawn. Deleting a spring deletes its power.
- The checks (F7) say which damage floor types have an attack (info) and warn about lines of a type without one, an
  attack no line uses, a power point with no spring.
- Built for your stage clones only: a vanilla stage, or a stage opened in another tool, keeps the tags but the game
  ignores them there.

**Other stages' hazards**: 1.8 makes conveyors, wind, barrel cannons, damage shapes and breaking / falling platforms
work too ("Hazards in game, part 2 (1.8)" below). **Enemies**: only the Master Core battle has enemy generators, read
by its own code; not feasible yet.

## Hazards in game, part 2 (1.8)

![Wind, a conveyor, breaking and falling platforms](screenshots/30_hazards_platforms.png)

On a **stage clone** built with **Sm4shCloneTool 2.7**, these work in game too: its executable patch makes each one
with the game's own objects and code, the way the stage that has it does (on the tool's stage clones only), and runs
the ones that change over time each frame. Stage > Add gimmick > **Hazards (stage clones, 1.8)**:

| what | how to add it | its values (Properties) | what the game gets |
|---|---|---|---|
| **Wind** | Wind (a 120 x 80 rectangle at the view's middle) | Strength (a frame), Angle (degrees: 0 right, 90 up) | the game's own directional push (the area kind every fighter's and item's area pass reads): who is in the rectangle is pushed its way |
| **Conveyor** | select a floor line, then Conveyor on the selected line (a rectangle over it, 2 below to 12 above) | Speed (a frame; negative: to the left; Peach's Castle 64's 0.5 by default) | the area Mario Maker's treadmills and Peach's Castle 64's use: fighters (and items) on the line are carried |
| **Breaking platform** | select a collision (or one of its lines), or a model part with its bound collision, then Breaking platform | Life (damage before it breaks; 0: count hits), Hits, Return (frames until it comes back; 0 never) | it takes hits (hurt spheres along the rectangle, as Minecraft World's blocks / Luigi's Mansion's pillars) and, out of life, its collision goes and its model is hidden; back after Return |
| **Falling platform** | as a breaking platform, Falling platform | Delay (frames it must be stood on; (1.9) the donut's 60), Return, Top speed ((1.9) the donut's 1.0) | Mario Maker's donut block: stood on for its delay it shakes, then (a pause) falls 0.05 a frame faster up to its top speed (carrying who stands on it) and is gone below y -200; back after Return. (1.9) Its steps and values are the donut's own (Sm4shCloneTool 2.8) |
| **Barrel cannon** | Barrel cannon (from Kongo Jungle 64): its three parts are copied (`dyr_Barrel_in_set`, `_set`, `_move_set`; a second barrel `dyr_Barrel2_*`) and its capture rectangle added | Angle (the launch, Kongo Jungle 64's 80), Power (the launch's base knockback, 100), Auto (frames until it fires by itself, 240; 0: only the player fires it) | Kongo Jungle 64's own barrel (its class): it takes a fighter that touches it, holds them, and launches them with your angle and power; it goes where its `_move_set` part's animation takes it (Kongo Jungle 64's own path, or your keys: Animate part with keys) |
| **Damage shapes that hurt** | select a Damager damage shape, then Selected damage shape works in game | Damage, Angle, Growth, Base, Set (knockback), Effect | the generic stage's own attacking gimmick for its shapes (StageBase's), with your attack |
| **Damage shapes that take hits** | select a Damagee, then the same | Life, Return, Trigger | they take hits; out of life their part goes (the collision and model named as the shape), or, with a Trigger, they set off another hazard instead: kind x 10000 + number (10002: falling platform 2, 20001: breaking platform 1, 30001: damage shapes 1) |

- In the collision file: rectangles `_tag_WND0001_Wind`, `_tag_CNV0001_Belt`, `_tag_BRK0001_<link>`,
  `_tag_FAL0001_<link>`, `_tag_BRL0001_dyr_Barrel`; points `_tag_HRT0001_<shape>`, `_tag_HIT0001_<shape>`; the values in
  general points with the same tag (`_tag_CNV0001_Settings`, `_tag_HRK0001_Knockback`), not drawn. A platform's
  collision becomes a **link** of its own (the game turns a link's collision off and on): a plain collision gets the rig
  flag and its own name, its points kept where they are; a bound part's collision already is one.
- Drawn with what they do (arrows for the wind / belt / launch, a crack, a falling arrow), **live (works in game)** in
  the scene tree. Deleting one deletes its values point.
- **The checks** (F7) warn about a platform whose link has no collision, a barrel whose parts aren't in the stage, a
  damage shape hazard naming no Damager / Damagee, a Trigger naming no hazard.

![A barrel cannon from Kongo Jungle 64](screenshots/31_barrel_cannon.png)

## Animations on events (1.9)

![Material keys: the colour gain and effect gain lanes of a material](screenshots/33_material_keys.png)

A keyed part's animation (Animate with keys) gets, in the **Timeline tab**:

| what | how | in game (Sm4shCloneTool 2.8, on the stage clones) |
|---|---|---|
| **Plays: Once** | the play mode | its bones' and materials' loop off; the game stops it at its last frame (the animation is written L + 1 frames, its last the keys' value at L) |
| **Starts** | at the match's start; after a time (seconds); when a fighter touches area n; when a fighter lands on platform n; when a 1.8 hazard is set off (its code); when animation n ends | held at its first frame until then, then played from frame 0 (each starts once a match) |
| **Preview at frame** | for an area, a platform or a hazard (the editor can't see a fighter or a hazard) | (the editor's playback only) |
| **Keys of: a material** | lanes **Colour gain** and **Effect gain** (r, g, b, a: four value fields); K keys both | its `model.mta` (NU_finalColorGain, NU_effColorGain), on the bones' clock |
| **Keys of: Visibility** | a lane per mesh; a double-click there hides / shows the mesh from that frame (a step key) | its `model.mta`'s visibility tracks |

- **Trigger areas and platforms**: Stage > Add gimmick > **Animation triggers (stage clones, 1.9)** > **Trigger area**
  (a rectangle `_tag_AREnnnn_Area` at the view's middle: drag / resize it) or **Trigger platform** (the selected
  collision, or a part's bound collision: made a link of its own and given a point `_tag_STPnnnn_<link>`). Live in the
  scene tree.
- **Animation numbers**: each keyed part has one (shown in the Starts line); "when animation n ends" needs n to play once.
- **What is written**: the part's play settings, a general point `_tag_ANMnnnn_<folder>` (x the event, y its value, z 1
  once), whenever it plays once or doesn't start with the match; the material keys as its `model.mta` (the first
  material key replaces a copied part's own, as the first bone key replaces its `.omo`). Animate with keys gives each
  material of an import its own hash, so a material key changes that material only. Colour gain shows on the materials
  the game's shaders apply it to (unlit and glowing; effect gain on effect models), as the game view draws them.
- **The preview** plays each part on its own clock: its first frame until it starts, then its frames; once held at its
  end. The checks (F7) warn about an event naming an area / platform / hazard / animation the stage hasn't, or
  waiting for a looping animation's end.
- Undo / redo, saving in the project (`sm4sheasystageeditor.json`'s keys) as every key.

## Master & packs (1.9)

![File > Master & packs: a scan of the project's executable](screenshots/34_master_packs.png)

**File > Master & packs** (a tab of the bottom panel, beside Checks, Log and Timeline) is Sm4shCloneTool's own master
executable and patch pack panel (its README, "Master executable and patch packs (2.2)"), on the open project:

- **Master scan**: any `cross_f.rpx` (vanilla, Sm4shCloneTool's, another tool's), with an Aroma `.patch`, an SD folder
  or a Cemu pack folder applied over it (and the vanilla v288 rpx for another tool's): what it already uses (changed
  words, code areas, the clone tool's sites, the expansions decoded, the registries). "Use the project's executable"
  takes its build when it has one.
- **Export pack**: the project as a `.s4pack` (its stage clones, your edits included, with its fighters and imports).
- **Merge**: packs in priority order (Up / Down), **Check merge** (the ids each pack gets, what would refuse it),
  **Merge** (the package and the executable outputs made again with every clone; all or nothing), "Higher pack wins on
  an edit clash". The project is opened again after it.

## Ready-made hazards (1.10)

![The tornado's path: its start selected, its values in Properties](screenshots/37_tornado.png)

On a **stage clone** built with **Sm4shCloneTool 2.9**:

| what | how to add it | its values (Properties of a path point) | what the game gets |
|---|---|---|---|
| **Tornado** (Hyrule Castle 64's) | Stage > Add gimmick > Hazards > Tornado (from Hyrule Castle 64): its parts `dyr_twister_set`, `stc_twister_p_set`, `stc_twister_stone_set` copied (one tornado a stage), its values read from Hyrule Castle 64's `param/Hyrule64_f_stdat.bin`, a path segment across the view's middle | wait (least / most frames before it comes), active (least / most it stays), speed, still (frames it stands at its ends), hold (frames it holds a fighter), offset y, spin, period, radius, height (the circle a held fighter goes round and up), five launch values, its models' animation frames; its catch area's 3 points; a segment's own value | Hyrule Castle 64's own tornado (its classes): after a random wait it comes along a segment picked at random, goes back and forth on it, catches fighters in its area, spins them round and up, lets them go with its launch, then leaves; the fighters' own tornado code as on Hyrule Castle 64 |
| **Tornado path segment** | Stage > Add gimmick > Hazards > Tornado path segment (up to 4) | its start and end (drag them), its value | one more segment it may pick |

- In the collision file: points `_tag_TWV0001`..`_TWV0010` (the values, not drawn) and `_tag_TWA000k` /
  `_tag_TWB000k` (a segment's start and end). Drawn: an arrow from start to end and its catch triangle at the start.
- **The values are Hyrule Castle 64's own**, read from your game's file when you add it (the editor refuses without
  it). Its own path segments are its stage's places: the editor gives one segment at the view's middle instead.
- **The checks** (F7): no path, a segment's lone end, missing parts, a time's most below its least, a speed of 0.
- **The Great Cave Offensive's wind**: there is none in its code. Its four `_tag_AIR` rectangles ("Wind01".."Wind04")
  are where fighters whose entry is in the air come in (the game's entry code reads them on every stage); the 1.8 wind
  (Stage > Add gimmick > Hazards > Wind) is the game's only area push.
- **Other stages' hazards** (Wrecking Crew's bombs, Norfair's lava waves, Halberd's cannon, Pyrosphere's Ridley, ...):
  each is its stage's own class; the internals doc's "Other stages' hazards" has what was looked at and why they
  aren't in this release.

### Animations: restarts and the item event (1.10)

In the Timeline tab's **Starts** row: **Restarts** (shown for every event but the match's start): the animation starts
again from frame 0 each time its event comes again (a fighter touches the area again after leaving it, lands again,
the hazard is set off again, the other animation ends again; a time: every that many seconds). **When an item touches
area n**: as the area event, for items. Written in the part's `_tag_ANM` point (z + 2; x 6). The preview restarts a
time event; the others it shows their first time.

### Smashville's guests (1.10)

Opening Smashville (stage/melee/XVillage), its guests stand where its code puts them: the 8 places of its stage
parameters (`param/XVillage_stdat.bin`, behind the stage), posed with their first motion of the shared
`animation/dys_common_set` (their own when they have one), one set of the stage's 25 (the first: a match shows one);
the guests of the other sets are hidden ("stage code only"). They are stage parts on the stage's layer (draw range 0),
behind the fighters by their depth. Its balloons (hidden until they fly), taxis and lights (by the clock), UFO and Mr.
Resetti (events) have their own animations and are drawn where those put them.

## Codable hazards (1.11)

The **Logic tab** (Stage > Logic, Ctrl+Shift+L) is your stage's own logic, as rules: **when** all of a rule's
conditions hold, **do** its actions. On a **stage clone** built with **Sm4shCloneTool 2.10**, the game runs them.

| | what you choose (lists) |
|---|---|
| **a rule** | its name; it runs: each time it becomes true / every frame while true / once a match |
| **conditions** (each can be "not") | Time (the match time is at least n s; every n s), Timer (reached 0; is running), Area (a fighter / an item / anything is in trigger area n), Platform (a fighter lands on trigger platform n), Hazard (a 1.8 falling / breaking platform or damage shape set off or broken), Animation (a part's ended; is playing), Variable (=, !=, <, <=, >, >= a value), Random (a chance in percent: the battle's own random numbers), Match (sudden death) |
| **actions** | Animation (start, stop, restart a part's), Part (hide, show, collision off / on, both), Hazard on / off (a conveyor, wind, hurting damage shapes, a spring, water), Hazard value (a conveyor's speed and direction, the wind's strength and angle, hurting shapes' damage, a spring's power), Variable (set, add, a random whole number), Timer (start for n s, stop), Set off (a 1.8 trigger code, or an animation) |
| **variables, timers** | Add variable (a number, a name, a first value), Add timer (a name, n seconds it runs from the start, 0 not) |

- **Add rule** makes one (when the match time is at least 0 s); its name, mode, conditions and actions are edited in
  place; **Add a preset** adds a ready-made set on the stage's own hazards: *a platform that falls every 10 seconds*
  (falling platform 1), *a lava floor that switches on when someone enters an area* (hurting damage shapes, off and
  hidden until a fighter enters area 1; the area is made if the stage has none), *a switch* (stand in area 1 for 2
  seconds: the first animated part plays for 3 seconds). Up / Down orders the rules (the game runs them in that order
  each frame); every change is one undo step.
- **The problems line** (and the checks, F7) names what a rule refers to that the stage hasn't (an area, platform,
  animation, hazard, variable, timer, part): in game that rule is switched off, the others run. A stage's rules take
  at most 128 points of its file (the line under the buttons counts them).
- **A part the rules start**: in the Timeline tab its Starts can be **When the Logic tab's rules start it** (it waits);
  any animated part (`dyr_`) can be started, stopped and restarted by a rule.
- **The preview** (the timeline's playback) runs the rules with what the editor can see: the time, timers, variables,
  random numbers (a fixed seed: in a match they are the battle's), animations' ends; areas, platforms, hazards and
  sudden death count as false (no fighter in the editor). Parts the rules hide aren't drawn, parts they start play.
- **In the stage file**: general points `_tag_LGC0001`.. (one after another, written whole on every change; the editor
  reads the rules back from them). Built for your stage clones only.
- Sounds and effects aren't actions yet (the game's stage sound call isn't safe for a stage clone: see the internals).

## The view and the window (1.11)

![Kongo Jungle 64's barrel path and capture area, its moving platforms' paths](screenshots/46_hazard_shapes_paths.png)

- **View > Layout**: a stage whose folder has several collision files (Mario Maker) shows the one the game makes its
  first; the others can be chosen there. **Mario Maker**'s file holds every course's pieces: one **course** is shown
  (Island 00 by default; the others in the menu), the other pieces and the blocks / floats its code places are hidden.
  **Smashville's guests**: which of its 25 sets is shown. All of it is your view (kept with the project), never the
  stage's files.
![Mario Maker's collision file with one course shown (its other courses' pieces and its blocks hidden), labels laid out](screenshots/47_mario_maker_one_course.png)

- **Background layers** (the models of draw range 2 and up) are drawn behind the stage's own layer, however near their
  models are, as the game does (a stage's huge background model no longer covers it).
- **Labels** are laid out so the view stays readable: the selected / hovered one first; one that would overlap another
  moves below or left of its point or is left out; the same text at most 3 times; at most 40.
- **The hazards' shapes and paths** from the stages' own code: Smashville's balloons (their flight path, the sphere
  they take hits with), Kongo Jungle 64's barrels (their path, their capture area), Hyrule Castle 64's tornado (its
  path segments and catch area, from its own file), moving platforms (their path), Mario Maker's conveyors (both ways).
  View > Hide by group > **Hazards: hit / hurt shapes**, **Hazards: paths**.
- **Select and move models** (Stage, T): click a model, then drag its gizmo: an arrow moves it along X, Y or Z only,
  the square in X and Y, the ring turns it, the corner box scales it; snapping as set; one undo step each; its bound
  collision (what is under it in the scene tree) follows with Move collision too.

![The models' gizmo](screenshots/45_models_gizmo.png)

- **Click to place**: Import model and Take parts from another stage first ask for a click in the view (snapped when
  snapping is on), then open; the model / parts go to that spot. Take parts has **Keep them where they are on their
  stage**; parts whose collision follows their animation (moving platforms) always keep their place.
- **Take parts' preview** draws parts whose textures their stage keeps in another part (it showed them untextured /
  black before).

## The Take parts preview, labels and groups (1.10)

![Labels off and groups hidden](screenshots/38_labels_off_groups_hidden.png)

- **Take parts from another stage**: click a part's name (its check box still ticks it): it is drawn beside the lists
  as the viewport draws it (the game view or the simple view, as the window shows the stage), at its place and pose in
  game, framed to fit. Drag to turn it, the wheel zooms; **Play** plays its animation; **Collision** draws the
  collision bound to it (a moving platform's). It loads on its own (the list stays usable); the last parts shown are
  kept. The splitter between the lists and the preview can be dragged.
- **Labels**: View > Show > Labels (Ctrl+L) turns the names in the viewport off; under it, each kind (camera and blast
  zone, item spawners, collision and ledges, gimmicks and hazards). The selected object, and the one under the mouse,
  keep their label. Saved in the settings (the Settings tab has them).
- **Hide by group**: View > Hide by group ticks whole groups off: spawns, respawns, item spawners, Final Smash points,
  other general points, the camera box, the blast zone, collision floors / walls / ceilings / drop-through, ledges,
  gimmicks, each hazard kind the stage has, models by layer (the stage, near, far backgrounds...) and by prefix
  (`stc_`, `dyr_`, `dys_`). A hidden group isn't drawn (both views) and can't be picked; **Show all** brings them back.
  It is kept with the stage's scene tree in the project and never changes the stage's files or the build. The scene
  tree's own check boxes work alongside it.

## The grid

![The grid in the side view: 5 units, a major line every 4 cells](screenshots/24_grid_side_view.png)

A grid drawn over the stage on the fighters' plane (z = 0), in the 3D view and the side view: thin lines every cell,
brighter **major lines** every so many cells, the lines through x = 0 and y = 0 brighter still. It is drawn under the
collision, the spawns and the boxes (they are never hidden by it), in each theme's own colours (high contrast:
grey and light grey); in 3D it fades out with the distance from the view's centre. Zoomed far out, the cells smaller
than a few pixels are left out (the HUD says which lines are drawn).

- **On / off**: G, View > Show > Grid, or the toolbar's Grid button.
- **Size**: the toolbar's **Grid** field: "as Snap" (the default: the snapping grid's size, following it) or a size of
  its own in game units (Battlefield's main platform is about 156 wide). The Settings tab's **Grid** group has the same
  with any size, the link to the snapping grid, and the major lines (every 10 cells by default); its Reset button puts
  them back. Points still snap to the **snapping grid** (Snap), whatever the grid shows.

## Settings

**Edit > Settings** (or File > Settings; the keys: Ctrl and comma) raises the **Settings** tab beside Properties.
It shows everything the editor remembers between runs, in groups, each setting with its control and a line saying
what it does. A change takes effect at once and is saved at once (as the menus' and the toolbar's own: they and the
tab always agree).

| group | settings |
|---|---|
| Folders and files | the project folder, game data folder and cross_f.rpx the Open project window starts with (the last ones you opened). Builds go into the project folder (INSTALL_TO_data/ and the executable outputs): the editor keeps no other output, Cemu or SD card folder |
| Look | dark or light theme, high contrast, text size (75 % to 250 %) |
| 3D view | the camera's field of view (default 30 degrees), open stages in the side view, what View > Show draws (models, background layers, collision, normals, spawns, boxes, item spawners, labels) |
| Grid (1.3) | the grid shown or not, its size the same as the snapping grid's (default) or its own, its own size in units (default 10), a major line every so many cells (default 10) |
| Editing | snap to grid (the toolbar's Snap), snap to points nearby, the surface of new collision lines (the toolbar's Surface) |
| Playback and lighting | loop, speed, stage lighting (off: one plain light for every part, handy to see dark parts) |
| Recent projects | the last 10 projects opened: remove some, or **Clear recent list** |
| Window | the window's size and place and where its panels are, saved when you quit; **Put the panels back now** |

Each group has its own **Reset** button (that group back to its defaults, nothing else). **Reset all settings to
defaults...** asks first and says what is lost: the remembered folders, the recent projects list, the look, the view,
grid, snapping and playback choices, and the window's size and panels. Neither touches your projects, stages or game
files: open a project again with File > Open project. **Clear recent list** (in the tab and in File > Recent projects)
empties the list; the projects stay where they are.

**The settings file** is named in the tab ("Settings file: ...", with an **Open folder** button). It is one JSON file
in your home folder:

| system | the file |
|---|---|
| Windows | `C:\Users\<you>\.sm4sheasystageeditor.json` |
| Linux | `/home/<you>/.sm4sheasystageeditor.json` (`~/.sm4sheasystageeditor.json`) |
| macOS | `/Users/<you>/.sm4sheasystageeditor.json` |

(The environment variable `SM4SHEASYSTAGEEDITOR_SETTINGS`, if set, names another file.) A setting missing from it or
not valid gets its default; a file that can't be read gives the defaults.

### How do I reset the settings?

- In the editor: **Edit > Settings** (Ctrl+,), then **Reset all settings to defaults...** at the bottom of the tab
  (or a group's own Reset button for just that group). It asks first.
- By hand: quit the editor, delete the settings file (above; the tab's **Open folder** shows it), and start the
  editor again: it starts with the defaults. Quit first, or the editor writes its settings again when you quit.

Either way your projects, stages and game files are not touched.

### Layout fixes in 1.2

The window and its dialogs were checked at 1280x720, 1366x768 and 1920x1080, with normal and with large text and high
contrast (the screenshot run's layout check: text cut off, widgets overlapping, outside their window or bigger than
the screen, toolbar buttons hidden, tab order). Before / after pictures are in `screenshots/layout_1_2/`.

- **Toolbar**: at 1280 and 1366 wide the Snap and Surface fields, and with large text Cut model, Spawn and Check too,
  were hidden in the toolbar's overflow menu. Now three toolbars (file and view, the stage's tools, drawing): one that
  doesn't fit goes on a second row, and Snap / Surface stand one above the other when that saves a row.
- **Properties**: at 1280x720 its contents were wider than the panel (a sideways scroll bar; the part's name, Apply
  and the right of the fields cut off). Now long names wrap, a field goes under its label when there is no room beside
  it, rows of buttons wrap, and the rows of number fields fit.
- **Panels squeezed**: with large text the Stage and Properties panels were squeezed to about 120 pixels (the play
  bar's single row held the middle wide). The panels now get sizes that fit the window on a first start, wider with
  large text (View > Panels > Reset the panels gives them again).
- **Play bar**: with large text the frame counter was cut off. Its text now has room at any text size; in a narrow
  middle the slider and the frame go on a second row, and narrower still the step buttons show their icons (their
  names in their tooltips).
- **Check boxes**: an empty check box hardly showed in the dark theme and not at all in high contrast (the lists of
  Take parts from another stage, Import's "Two-sided faces"). They are now an outlined box in every theme, filled and
  ticked when on, and grow with the text.
- **High contrast**: the frame slider's groove was black on black; now white.
- **Dialogs**: Take parts from another stage opened taller than a 1280x720 screen with large text (its buttons under
  the taskbar). Every dialog now opens no bigger than the screen and on it, and the minimum sizes are smaller (Open a
  stage, Take parts, Keyboard shortcuts).
- **Window size**: the window opened at 1500x920 whatever the screen; now at most the screen's free area.
- **Forms**: fields beside a group box's labels came out a few pixels narrower than their text (the group boxes'
  side padding); the padding is now the layout's own.
- **Open project**: long recent paths were cut at the end; now shortened in the middle, whole in a tooltip.
- **Tab order**: Tab went from the play bar back up to the toolbar's Snap field; now Snap, Surface, the viewport, the
  play bar, in the order they are shown (in the play bar's two-row form too).
- **Menus**: no way to bring back a closed panel (now View > Panels); High contrast / Light theme weren't ticked at
  start when the saved theme was one of them; Edit > Snapping's "snap to points" answer was lost when you opened
  another stage (now kept, and saved).

## Playing the stage's animations

The bar under the viewport plays everything the stage's files animate, together and in step at the game's 60 frames a
second: **Play / Pause** (Space), **Step back / forward** one frame (, and .), **Frame 0** (Home), the **frame slider**
(drag to scrub; the frame and the time are shown beside it), **Loop** (on: each animation loops on its own length, a
bone animation every frame count - 1 frames as the game loops it (1.5); off:
each stops on its last frame) and the **speed** (0.25x to 2x). The **Timeline** tab (below the viewport) lists every
element with its length, where it loops and its events, and follows the current frame (click it to go to a frame).

Played from the files:

| what | from | shown as |
|---|---|---|
| parts' bone animations (moving platforms, birds, clouds, backgrounds; (1.5) your keys) | `animation/<part>/*.omo` | the models move, (1.5) looping every frame count - 1 frames as the game does (its last frame, a copy of the first, never shows); collision bound to a part follows its bone where the game puts it (1.4: place, rotation, scale) |
| material animations | `model/<part>/model.mta` | colour (`NU_finalColorGain`), fading in / out (`NU_effColorGain`: Battlefield's sunset), UV scrolling (`NU_colorSamplerUV`), texture swaps (texture patterns: the grass, Kongo Jungle 64's birds), meshes shown / hidden (visibility) |
| the lighting | `animation/light.bin` (Battlefield's day and night: 7203 frames, a light record every 3 frames); else `render/light_set_param.bin` (fixed) | each part lit by its light set (`model.xmb`) with that set's lights and ambient at the frame |
| ambient sounds | `sound/sequence.bin` (the frames sounds start on, its loop) | marks on the timeline (no sound is played) |

**Timing set by the game** (listed on the timeline as such, not guessed): when the animations start (a stage clone, the
game's generic stage, plays every animated part from the match's start and loops it; a vanilla stage's own code may
start some itself, e.g. Kongo Jungle 64's barrel), animated (`dyr_`) parts without an animation file (their stage's
code moves them), the stage's effects (`effect/`: placed and timed by code), the original stage's hazards and events
(`param/*_stdat.bin` holds their settings; their code is the stage's own).

Not played yet: `light.bin`'s five colour tracks (their use isn't known), the glare and colour settings of
`render/render_param.bin`, `param/light2.bin` (one light: read, not used), sounds, and the effects the stage's code
starts. (The fog, the material layers' own UV scrolling and the always-on effects: the game view, below.)

## The game view

**View > Game view** (V; on by default, also in the Settings tab) draws the stage as Smash 4 draws it; off, the
simple view of earlier releases (one lambert light per part, no fog). Everything it does was read from the game: its
model shaders (`shader/texas_cross.nsh`, the 620 programs a NUD material's flags pick; every stage shader's maths
worked out from its compiled code) and its executable (how a light set becomes a model's lights):

- **Lighting per vertex**, as the game's programs do: the part's light set (`model.xmb`) gives three directional lights
  and an ambient (`light.bin` over the day, or `light_set_param.bin`, its angles turned as the game's own code turns
  them); light 1 + ambient + lights 2-3, each `sat(N . -direction)`. Which materials are lit, fogged and use their
  vertex colour comes from their flags, as their shaders do (checked on all 430 stage shaders: one exception each).
- **Fog per vertex**: each material's `NU_fogParams` (start, end, the least and the most fog), a smoothstep between
  start and end clamped to those two; its colour is the light set's (light.bin's per-set fog colour, changing over the
  day, or light_set_param's fog colours), not the material's `NU_fogColor`.
- **Materials**: `NU_diffuseColor`, vertex colours at 2x, colour gains (`NU_finalColorGain` on the unlit and glowing
  materials, `NU_effColorGain` on effect models), texture layers (sky domes and ruins: up to three textures over each
  other by their alphas and `NU_finalColorGain2` / `3`), the grass's two textures, the ring's reflection (a screen blend
  of its cube map's colour by `NU_reflectionParams`), UVs as each shader reads them (`NU_colorSamplerUV`'s offset only
  where the shader adds it; a scrolling material's offset x seconds), blending, alpha test and culling.
- **The stage's effects**: the particle effects its `effect/effect_locator.xmb` plays by themselves (type 1:
  Battlefield's leaves and grass blowing over the stage) at their places, with their own textures, colours, alpha and
  size over their life, emission and motion from the `.ptcl`; the ones the stage's code starts (Kongo Jungle 64's
  barrel smoke, Gaur Plain's fireflies) are listed in the log, not drawn.
- **Glare**: the over-bright parts (brighter than white, which the game's picture keeps) glow.

Selection, collision, points and boxes are drawn over it as before, so editing reads the same. Pictures:
`screenshots/40_game_view_day.png`, `41_game_view_night.png`, `42_simple_view_day.png` (the simple view, the same
frame), `43_game_view_side_collision.png`.

**Approximated** (not read from the game, or not the whole of it): the glare's strength and threshold (the game's
values in `render_param.bin` aren't mapped); the reflection cube taken as its average colour; normal, sphere, light
and ambient-occlusion maps not used (their materials are drawn with their colour texture); blending factors
(Smash Forge's table; sources 3 and 4 as "one"); the characters' shadows on the stage (no characters); effects:
emission and motion in closed form, no key animations, fields, child emitters or flipbook playback (each particle shows
its texture's first cell), and the colour as colour x texture; event animations of a stage (Gaur Plain's revival
flash) loop like every other animation.

## Collision

The game's collision is a set of **chains of points** on the z = 0 plane. Each line has a **normal** (the side it
faces: up for a floor), a **surface** (what it is made of) and flags. A solid shape is a closed outline (its first
point repeated at its end); a drop-through platform is usually a single line facing up.

- **Draw** (D): click points; **Enter** (or a double-click) finishes an open chain, **C** (or clicking the first
  point again) closes an outline, **Backspace** removes the last point, **Esc** cancels. **3** ((1.12); Shift+D before) draws a
  **drop-through platform** instead. New lines get the surface chosen in the toolbar.
- **Points**: drag them; type their position (Properties); **Ctrl+arrows** nudge the selected one by a grid step;
  double-click a line (or Insert) to add a point there; Del removes the selected point (its two lines become one).
- **Lines**: select one to set its **surface** (rock, grass, wood, metal, ice, snow, water, sand, ...: the game's
  kinds, named as the community's parameter sheets name them; (1.6) the damage floors say what they do in a new stage:
  Hurt hurts, spikes / lava / frostbite don't: "Gimmicks (1.6)"), **ledges** at its left / right end (L / R), **no wall
  jump**, its normal (**Flip normal**: N, or typed in). Dragging a line moves its two points. Del removes a line (an
  outline is opened there; a chain splits in two).
- **A whole collision**: its name, **drop-through** on / off, one surface for every line, **Auto normals** (worked out
  from the points: out of a closed outline, up for an open chain), **Flip all**, **Close outline**, delete.
- **Normals are worked out for you** as you draw and move points: each line keeps the side it faced.
- **Snapping**: to a grid (the toolbar's Snap: off, 0.25 ... 10 units) and to other points nearby (Edit > Snapping).
- **Floor, wall, ceiling** are the editor's names by the normal's direction (within 50 degrees of up: a floor; of
  down: a ceiling). Slopes at any angle work: the game decides by the normal too.

**Checks** (F7, and after every edit): an outline with walls left open (fighters could get inside), a normal pointing
into its shape or not at right angles to its line, a drop-through platform facing down, zero-length lines, a ledge on
a wall or ceiling, a ledge that isn't at its line's end, a ledge that isn't on a corner (the line beyond it is a floor,
or another shape's floor carries on there), ledge flags without a ledge point, unknown surfaces, spawns not over a
floor or outside the blast zone, fewer than 4 spawns, an empty camera box or blast zone, the camera box reaching past
the blast zone, two different textures with one id. Errors ask before saving.

## Spawns, respawns, boxes, item spawners

- **Spawns** (where the fighters start: 8, the first 4 for a 4-player match) and **respawns** (where they come back):
  drag them, or type x / y. P / Shift+P adds one at the view's centre.
- **Camera box** and **blast zone**: drag a side, or type left / right / top / bottom.
- **Item spawners**: lines along which items appear: drag their points; Stage > Add item spawner line adds one.

## Importing your own model

**Stage > Import model** (Ctrl+I) takes **OBJ** (+ its MTL), **FBX** (binary or ASCII, FBX 7), **COLLADA** (.dae) or
**glTF 2.0** (.gltf / .glb), with its textures (**PNG, TGA, DDS, JPG, BMP**: found where the file says, or beside it).
The model's own axes (Y-up or Z-up), its node placement and its materials are read; the dialog shows its size.

- **Name**: the new part's folder, `model/stc_<name>_set/`.
- **Layer**: the stage itself (where the fighters are), a near background, a far background, or the sky / farthest
  layer (see below).
- **Materials**: Automatic picks, for each material, lit on the stage layer and unlit in the background, solid,
  cut-out (alpha test: leaves, fences) or see-through (blending) from its texture's alpha. Or choose one for all: lit,
  lit cut-out, lit see-through, unlit, unlit cut-out, unlit see-through, glow (additive). Each is a material setup the
  game's own stage models use (shader flags, blending, alpha test, culling), with no fog of its own.
- **Scale / rotate / move**: Smash 4's units: Battlefield's main platform is about 156 units wide ("Fit to
  Battlefield size" scales the model to 160). Most tools' texture V points up: "Flip texture V" (on) turns it the game's
  way. "Two-sided faces" adds the back faces.
- **Also make collision from it**: its cut at z = 0 becomes collision (below).

What is written: `model.nud` (triangle lists; positions, normals, vertex colours, one UV set), `model.nut` (one
texture per material: power-of-two sizes from 64 to 2048, BC1 without alpha, BC3 with; texture ids new to the stage),
a one-bone `model.vbn`, and `model.xmb` (taken from a part of the stage on the same layer: its light set, draw range and
drawing order). Untextured materials get a small texture of their colour. Meshes bigger than a polygon can hold
(65535 vertices) are split. (1.5) To make it move, **Animate with keys** (see "Animating your own parts (1.5)"): its
meshes are put on that bone, at the pivot you choose, and it becomes a `dyr_` folder.

**(1.13) A model with a skeleton and animations** (FBX, COLLADA or glTF with joints, a skin or animated nodes): the
dialog's **Animation** box lists its bones and clips. **Keep its skeleton and animations** (on) makes the part a `dyr_`
folder on the file's own bones (its first bone carries the import's place and turn), its skinned meshes weighted to
them, and the **clip that plays** its `animation/<folder>/<folder>.omo`, the animation the game plays for a stage part
(only one: the game's generic stage plays one .omo a folder); **Loop** off plays it once and holds its last frame
(Sm4shCloneTool 2.8's play settings point). Properties > **Animation clips** picks another clip later. Its collision
(Ctrl+K) is cut at rest and bound to its bones: it follows them in game. Off: imported still, in its rest pose.

**Placing it afterwards**: select the part, then **Move mode** (M) and drag it (Shift+drag: towards / away from you),
or type a move, rotation (degrees) and scale in Properties and **Apply transform** (its collision, if rigged to it,
moves too). It is one undo step each time.

**Collision from a model** (select a part, Ctrl+K, "Cut model" in the toolbar): the model's triangles cut by the z = 0
plane, joined into outlines, straight runs merged, normals outward, ledges at each outline's top corners. A starting
point: check the ledges (where two shapes touch, the checks say so), make the thin ones drop-through platforms, set the
surfaces.

## Background layers

**(1.17) Layers in short**: a layer is how far away the game draws a model: the **Stage** layer is drawn with the
fighters, the **Near background** just behind it, the **Far background** first of all (a far background never covers
the stage, however near its model is), each lit and fogged by its layer's light set. The toolbar's **Layer** shows one
layer alone (All layers by default; [ and ] step through them); the collision, spawns and points stay drawn, faded, when
a background layer is shown alone, and can't be clicked then (they are on the fighters' plane: they belong to the Stage
layer). **Move a model to another layer** by dropping it on a row of the Scene tree's **Layers** group, with
right-click > Move to layer (in the view or the Scene tree), or Properties > Layer: it takes that layer's light set and
drawing order (as the other models there), it is one undo step, and the log and status bar say what it does in game.

![One layer shown](screenshots/90_layer_shown_far_background.png)

Each model folder has a `model.xmb`: its **light set** (which of the stage's lights light it), its **draw range** (0
the stage, 1 near, 2 the far backgrounds and sky: Battlefield draws its sky dome to about 85000 units with it, 4 for
things within about 27000 units) and its **drawing order** (far to near). Select a part to change them (Properties >
Drawing), or pick a ready layer. **Stage > Copy part as background** makes a copy of a part on a background layer (with
its own texture ids). Imported models choose their layer in the import dialog.

## Taking parts from another stage

(1.17) **Stage > Take parts** (Ctrl+Shift+C) opens the Parts palette ("Placing parts" above); its **More parts...** is
the browser below. After it, the parts follow the mouse until you click (Put them where they are on their stage: at
once, no click).

**The browser** (1.16 and before: Stage > Take parts from another stage): pick a stage (a vanilla one or a clone of the project), tick
its model parts: each comes with its textures, skeleton, material animation and **its animation folder**, and (ticked
by default) **the collision that belongs to it**: a moving platform's collision is rigged to its part (its subname names
the folder). Tick other collisions of that stage to copy them too.

- A stage folder's **texture ids must be unique**: a copied texture whose id the stage already uses for another
  picture is renumbered (its `.nut`, the model's materials and its material animation's texture patterns follow). The
  game's own stages share an id between folders when the picture is the same, and so does the editor.
- A folder or collision **name** the stage already has gets a number (`dyr_MovePlate_01_2`); the collision rigged to a
  renamed folder follows it.
- (1.3) A copied moving platform's collision is under its part in the scene tree, **bound (moves in game)**: (1.4) it
  moves with its part in game, carrying whoever stands on it (see "Moving platforms in game (1.4)").
- (1.5) A copied part can be animated with your own keys too: its first key replaces the animation it came with (undo
  brings it back).
- (1.12) **Also add its gimmick**: a part its stage's code pairs with a gimmick (a ladder, a spring, water, a barrel
  cannon, the tornado, damage shapes, a conveyor: the table in the internals notes, "Paired gimmicks (1.12)") shows a
  check box under the list saying what comes and where its place and size were read; ticked, the gimmick Sm4shCloneTool
  makes on a stage clone comes with the part, placed with it (a model the stage's code draws at the gimmick's place,
  as 75m's ladders, is moved there first; then both go to the spot clicked). One undo step.

## Saving and building

- **Save** (Ctrl+S) writes the stage into the project's package (`INSTALL_TO_data/stage/<form>/<Name>/`). It is all or
  nothing: the project folder is snapshotted first (Sm4shCloneTool's rollback: hard links, no extra disk space), and if
  anything fails it is put back exactly as it was.
- **Save as new stage clone** (Ctrl+Shift+S): Sm4shCloneTool's build of a new stage slot and the editor's save, in one
  transaction. Works from a vanilla stage or from a clone (a clone of the clone).
- **Build** (Ctrl+B): Sm4shCloneTool's build of the whole project (the executable outputs the project has: patched rpx,
  Aroma, Cemu), with the stage saved in the same transaction.
- **Undo / redo** (Ctrl+Z / Ctrl+Y) for every edit, as far back as 200 steps.
- Files you didn't change are written **byte for byte as they were**; the collision file is rewritten by a writer that
  gives the game's files back byte for byte when nothing changed.
- **A part you delete from a clone you saved before** stays in the package as a **hidden model** (its triangles
  removed, its files kept): installing over an earlier build can't delete its folder, which would otherwise still be
  drawn. The project's `sm4sheasystageeditor.json` remembers it, so the editor doesn't list it.
- **The scene tree** (1.3) is saved in the same `sm4sheasystageeditor.json`, under the stage: parents, groups, names
  given in the editor, hidden and locked. What it means in the stage's files is written in them at once (see "What the
  game does with a link"): the notes only keep the tree. A project saved before 1.3 opens with a flat tree.
- (1.5) **Keys**: a keyed part's keys are saved in the same file (its `.omo`, written from them, is in the stage's
  folder); a project saved before 1.5 has none there and opens as it was.

## Keyboard shortcuts

| keys | what |
|---|---|
| Ctrl+O / Ctrl+Shift+O | open a project / a stage |
| Ctrl+S / Ctrl+Shift+S / Ctrl+B | save / save as a new stage clone / build |
| Ctrl+Z / Ctrl+Y (Ctrl+Shift+Z) | undo / redo |
| 1 / 2 / 3 / M | (1.12) select / draw collision / draw a drop-through platform; move a part or a collision |
| W / A / S / D | (1.12) move the selection by the nudge distance (Shift 10 x, Alt 0.1 x); nothing selected: the camera |
| Q / E | (1.12) turn the selection by the rotate step (Shift: 90 degrees) |
| Ctrl+Alt+N | (1.12) File > New from template |
| Enter / C / Backspace / Esc | finish the chain / close the outline / remove the last point / cancel |
| Del / Insert / N / L / R | delete / split the line / flip its normal / left / right ledge |
| Ctrl+arrows | nudge the selected point one grid step |
| Tab / F / G | side view / frame the stage / the grid on or off |
| Ctrl+Home | (1.13) reset the camera: the angle, zoom and framing the stage opened with (side view: its pan and zoom) |
| drag on empty space (Shift / Ctrl) | (1.13) box selection: left to right wholly inside, right to left touching (add / take out) |
| drag one of several selected | (1.13) move the whole selection (W / A / S / D and Q / E work on it too) |
| Alt+click | (1.13) the model behind the one under the cursor (again: the next one behind) |
| right-click (no drag) | (1.13) the view's menu: attach to a model, detach, turn, delete, frame, reset the camera |
| T, then the rotation sphere | (1.13) a ring turns about X (red) / Y (green) / Z (blue), the outer ring about the view, inside it freely; Shift: 15 degree steps |
| V | the game view on or off |
| Ctrl+click | one more selected (or one less), in the viewport and the scene tree |
| scene tree: drag onto / between / below the rows | make a child of it / put it there / back to the top level |
| scene tree: F2 / H / L / Ctrl+G | rename / hide or show / lock or unlock / group the selected |
| scene tree: Ctrl+Right / Ctrl+Left / F / Del | a child of the row above / out of its parent / frame it / delete |
| Space / , / . / Home | play or pause / a frame back / a frame forward / frame 0 |
| K / Alt+, / Alt+. | (1.5) key the selected part's bone at the frame shown / its previous / next key |
| key lanes: click, Ctrl+click, drag / double-click | (1.5) select a key, one more, move them / add a key there |
| key lanes: Del / Ctrl+C / Ctrl+V / Left / Right | (1.5) delete / copy / paste at the frame shown / previous / next key |
| right-drag, arrows / middle-drag, Shift+arrows / wheel, + - | orbit / pan / zoom |
| Ctrl+I / Ctrl+Shift+C / Ctrl+K | import a model / (1.17) the Parts palette (Take parts) / collision from a model |
| while placing: left click / right click, Esc | (1.17) place one more / stop placing (Ctrl+Z: the last one back) |
| [ / ] | (1.17) show only the previous / next layer of models (All layers comes round too) |
| P / Shift+P / F7 | add a spawn / respawn / check the stage |
| Ctrl+= / Ctrl+- / Ctrl+0 / Ctrl+H / F1 | text size / high contrast / the shortcuts |
| Ctrl+, | the Settings tab |
| Ctrl+L | (1.10) the viewport's labels on or off (View > Show has each kind; View > Hide by group the groups) |
| B / Esc | (1.15) the Stage Builder palette / put the builder's tool down |

## Command line

```
python cli.py info   --stage DATA/stage/melee/BattleField_f
python cli.py check  --project OUT --clone MyStage
python cli.py import --project OUT --clone MyStage --model island.fbx --name island --move 0,40,0 --collision --save
python cli.py copy   --project OUT --vanilla BattleField_f --from DATA/stage/melee/64Jungle --parts dyr_MovePlate_01 --new-clone MyStage --title "My Stage"
python cli.py slice  --stage FOLDER --part stc_island_set --out FOLDER2
python cli.py build  --project OUT --clone MyStage
python cli.py render --stage FOLDER --png view.png --side
```

`python cli.py --help` lists every option.

## How the editor reads the files

- The stage folder is read whole and every file kept as its bytes; the model folders (`model/<part>/`: `model.nud`,
  `model.nut`, `model.vbn`, `model.xmb`, `model.mta`) are the parts, with their animation folders
  (`animation/<part>/*.omo`); the collision file is `param/<Name>00.lvd` (or `_00.lvd`). (1.6) Every section of it is
  read (the enemy generators too: all 206 of the game's current-layout collision files read whole and write back byte
  for byte); a section it couldn't read would be kept as bytes, as before.
- Moving a model rewrites only its vertices (positions, normals, tangents) and bounding spheres; renumbering textures
  only their ids; everything else in those files stays as it was.
- (1.5) How the game plays a stage part's animation (read in its v288 code;
  keyframes.py's docstring has the addresses): every model of the stage gets its folder's `animation/<folder>/` .omo and a player that loops it (the
  loop is switched on for every model when it is loaded; only a stage's own code switches it off, and the generic stage
  of a new slot has none that does); each frame adds 1 to the frame and, at the frame count - 1, goes back to 0. The
  editor plays the stage's bone animations that way and writes keys for it.
- The viewer draws meshes on their bones (the skeleton's rest pose, or the animation at the current frame), the
  textures, vertex colours, blending and alpha tests, the material animations (see "Playing"), lit by each part's
  light set (directional lights and ambient; no specular, fog, shadows or bloom: not the game's shaders).

## What is not confirmed in game

- (1.17) Blank Stage A: what the game draws behind the stage with no background model (the editor's view shows its
  own background colour; the game is expected to show its clear colour, not checked in a match). Moving a model to the
  glow / effects (3) or detail (4) layer: those layers' passes are the renderer's (render layers 12 / 13, not traced
  further), the editor draws them with the stage. The placing itself writes nothing new: each click is the edit 1.16
  made (Take parts, import, gimmick looks), so what was confirmed for those holds.
- (1.15) The Stage Builder parts were checked against the game's own builder code run in the emulator, not in a match.
  Not confirmed: the ledges at a ground's corners (the game lists them, the flag that makes them wasn't seen set), the
  moving floor's line read as drop-through, where the game applies the lava attack, the looks' meshes (the game draws its
  own: depth, texture scale and the rim strip are approximations), a cannon (Kongo Jungle 64's barrel launches: its
  damage 4 and growth 100 stay, the builder's big cannon has 8 and 80), the pens' widths (the game's weren't found).
  Opening a console's Stage Builder save: its file's container wasn't traced and no save was at hand.

Nothing this release writes has been run in the game yet. What the tests check (on the game's own stage files) is that
every file reads back as written, that unchanged files stay byte for byte, that the new files are laid out as the
game's own (and Sm4shCommand's model loaders open them), and that Sm4shCloneTool's build and rollback work with them.
Not confirmed:

- (1.14) The preview tracks are the stages' own code run in an emulator with a stand-in for the rest of the game: where
  the stand-in differs from the game (no fighters, a fixed seed, no animation players, effects, sounds or links), a stage
  can do something else in game. Checked against the hand-traced numbers on three stages (Kalos, 75m, Palutena's
  Temple), not against the game's own picture.
- (1.14) Enemy spawns on a stage clone (Sm4shCloneTool 2.11) were made and counted in the emulator on the game's own
  enemy manager code, not in a match: the bosses' behaviour away from their own stages is unknown.
- (1.14) A gimmick look's model is fitted to the gimmick in the editor; a skinned look (Windy Hill's, Palutena's Temple's
  springs) is scaled in its model space, so its own animation moves it at its own size.

- **Imported models in game**: the material setups (shader flags, blending, alpha test), the vertex layout, the
  single-mip textures and new model folders are those of the game's own stage models and were seen loading in an
  earlier stage conversion by the same authors, but an imported model from this editor has not been loaded. The glow
  preset (additive) was not among those.
- **Collision**: new collisions are written as the game's (the same writer rebuilds the game's files byte for byte),
  but drawn collision, ledges, drop-through platforms, the surface kinds and their names (spikes / lava / hurt damage
  kinds especially, and "no wall jump", whose meaning is Smash Forge's) were not tried in game.
- **Copied parts**: a copied part's model and animation should play as in its stage (the game plays any `dyr_`
  folder's animation). (1.4) A copied moving platform's collision moves with it through Sm4shCloneTool 2.5's stage
  motion (below).
- **Moving platforms in game (1.4)**: Sm4shCloneTool 2.5's stage motion was run on the game's own code in an emulator
  (the generic stage's update with the patch, the game's link / model / skeleton lookups, its ground manager placing
  the platform, a fighter's own collision step riding it; the build's executable putting Kongo Jungle 64's copied
  platform where the editor's preview does over its whole loop), not in a game. Not confirmed: that the bone matrix
  the patch reads (the model's skeleton, as the game's own joint-follow object reads it) is that frame's (a frame of
  lag is possible), the ride in a real match, Omega forms, and how Kongo Jungle 64's own stage moves its platforms (it
  wasn't found in its code; the patch does what the game's joint-follow object does).
- **Keyed parts in game (1.5)**: the `.omo` written for your keys is laid out as the game's own stage parts' (its
  header, node table and track types are the ones the game's reader takes: read in its code, not run, its track decoder
  being paired-single maths the emulator doesn't have) and Sm4shCommand's reader (Smash Forge's layout) reads it frame
  by frame as the editor does; the keyed platform's bound collision was put where the editor draws it by the game's
  own stage motion code in an emulator, the bone's matrix taken from the written file. Not seen in a game: the part
  playing its keys, its collision riding along, a fighter on it. Not settled: whether the game would play the animation
  of a folder that isn't named `dyr_` (its loader reads every folder's; the editor names keyed parts `dyr_` as every
  animated part of the game is, so it doesn't matter for them); that the loop's length (frame count - 1, read in the
  game's code and seen in its files) shows as such in a match.
- Hazards and gimmicks of a copied stage part (anything its stage's code does) don't come with it.
- **Codable hazards (1.11)**: Sm4shCloneTool 2.10's interpreter was run on the game's code in an emulator (the example
  rule sets, the battle's random numbers, sudden death's bit, hazards switched and set, collision off / on, programs
  refused), not in a match: a rule seen working in a match, sudden death setting the bit the rules read, a hazard
  switched off and on again mid-match, hurting shapes' damage changed while active, random rules online.
- **The view (1.11)**: Mario Maker's course as the game assembles it (the editor's choice is a view); the balloons' hurt
  sphere's place on them (drawn at the root bone + 10 up); the background order beside the game's own picture; Mario
  Maker's tiles in the preview (its files weren't available: the fix is the textures other parts keep).
- **Ready-made hazards (1.10)**: Sm4shCloneTool 2.9's tornado (Hyrule Castle 64's own manager and twister) was run on
  the game's code in an emulator (its states over a whole cycle, its path, a held fighter's place, its launch values,
  its deletion with the stage, the fighter's code reading a stage clone as Hyrule Castle 64), with its camera range,
  sounds, models' matrices and random numbers stood in for. Not seen in a match: a fighter caught, spun and launched;
  how its models look; (1.11) Hyrule Castle 64's own values were read from the game's file (and checked against the
  executable's own formats; the internals list them), not seen in a match. Restarts
  and the item event: emulated, not seen; whether items' areas meet the area event's area is not confirmed.
- **Smashville's guests (1.10)**: their places, poses and set are its code's and its file's (read, not run); not set
  beside the game's own picture.
- **Animations on events (1.9)**: Sm4shCloneTool 2.8's once / waiting / started parts were run on the game's own code in
  an emulator (its model calls, the model's own update stopping a once animation at its end, the area's contact readers,
  the platform's landing callback, the hazards' states, the build's stage clone as the editor wrote it), with the
  model's paired-single maths (its frame setter, its pose) and the draw model's material calls stood in for. Not seen
  in a match: a part held and then playing, its material animation in step with its bones (and the MTA's loop length),
  a fighter touching the area or landing on the platform, a material key matching its material in game (by its hash,
  Smash Forge's rule). The falling platform's donut values were read in the game's code and its file.
- **Rigged meshes (1.9)**: the skinning is the usual one (each vertex at its bones' world x inverse rest, weighted);
  not set beside the game's own picture.
- **Hazards in game, part 2 (1.8)**: Sm4shCloneTool 2.7's conveyors, wind, barrel cannons, damage shapes and platforms
  were run on the game's own code in an emulator: the conveyor and the wind through the game's own area reader (the
  push it gives a fighter's area), Kongo Jungle 64's barrel class taking a fighter and sending the launch with your
  angle and power, StageBase's attacking gimmick with your attack, the platforms breaking / falling / coming back frame
  by frame through the generic stage's update with the game's grounds, the landing told through the game's own contact
  pass; the battle object system, the gimmick module's hit detection and the models' drawing were stood in for. Not
  seen in a match: a fighter carried by a belt or blown by the wind (and how fast a speed is), held and launched by a
  barrel (and its path from its part), hit by or hitting a damage shape, a platform breaking or falling under a fighter.
- **Hazards in game (1.7)**: Sm4shCloneTool 2.6's ladders, springs, water and damage floor attacks were run on the
  game's own code in an emulator (the floor call, the setup making the game's own objects with the data the vanilla
  stages give, their areas read back with the game's own functions as a fighter reads them), with the battle object
  system under the objects stood in for; the project build's stage clone was checked so. Not seen in a match: a fighter
  climbing the ladder, bouncing off the spring (how high a power is), swimming in the water, hurt by the floors as set;
  the **effect** value's meaning (the hitbox's effect field by the attack data's layout; the community sheet's ids).
- **Gimmicks (1.6)**: what a new stage slot does with each gimmick section was read in the game's code (and the words
  it rests on are checked in the executable by the tests), not seen in a game: that **Hurt lines hurt** on a new stage
  (and how much: the generic stage's default attack, 25.0 in its damage field by the attack data's layout as read
  elsewhere, angle 361, knockback 100 / 50), that **spikes / lava / frostbite lines don't**, and that the **Final Smash
  points** are where those Final Smashes happen (which Final Smash uses which point is by the points' names). The
  editor's gimmicks are written as the game's (its rectangles, circles, paths and Final Smash points rebuild the game's
  entries byte for byte); new damage shapes and areas are kept by the game but unused on a new stage slot.
- **The scene tree's links** (1.3): a bound collision is written as the game's own (Kongo Jungle 64's file comes out
  of the editor byte for byte), and that the generic stage moves none was read in the game's code (its update never
  moves a link, nor does anything it calls directly); 1.4's patch moving it is emulated, not seen in a game. A bound
  collision's **bone name and joint index** (written for a part's second and later bones) are fields the game's stages
  leave empty: the game files the joint index in the link (+0xA0) and 1.4's patch follows that joint (the bone name
  isn't read by it). Baked links and groups change nothing the game reads but the places they write.
- **The grid** is the editor's only (nothing of it is written).
- **The game view** follows the game's shaders and code as read (and the tests hold its programs to that maths), but
  it hasn't been set beside the game's own picture yet; what it approximates is listed under "The game view".
- **Background layers**: what the draw ranges and light sets mean is read from the game's stages, not documented;
  light set numbers are the stage's own (another stage's part may be lit differently).
- **Removed parts kept hidden**: hidden models (no triangles) were seen loading in an earlier stage conversion, not
  made by this editor.
- The editor's floor / wall / ceiling labels and its "corner" rule for ledges are its own.
- Omega forms: editable like the normal form, not tried in game.
- Everything Sm4shCloneTool's README lists as not confirmed for stage clones (the executable outputs, a clone of a
  stage with native code).
- **The 1.2 layout** (and 1.3's Scene panel and toolbar) was checked on Linux (Qt's Fusion style, 96 dpi) on a virtual screen, the window sized to each
  screen's room less a title bar and taskbar (70 pixels); Windows' and macOS's own styles and display scaling (125 %,
  150 %) were not looked at, and large text was checked at 140 % (the screenshots' size: at 200 % and more on a
  1280x720 screen the window is crowded).

## Roadmap

Later releases, designed for in this one (the stage document keeps every file and lvd section it doesn't edit, parts
keep their animations and rigged collision, and builds go through Sm4shCloneTool's code route):

- **Motion, part 1 (done in 1.4)**: moving platforms with their collision following them in game (Sm4shCloneTool
  2.5's stage motion, an executable patch on the generic stage's update through its three build routes), which makes
  the scene tree's **bound** links move: copied moving platforms and your own collision under an animated part.
- **Motion, part 2 (done in 1.5)**: animating your own parts: position / rotation / scale keys per part (any bone) in
  the Timeline tab, loop or ping-pong (once isn't possible in game: it loops every stage animation), linear / ease in /
  out / in-out / step, written as the part's `.omo` (the `dyr_` folder animation the game already plays), the bound
  collision following it in the preview and in game (1.4's patch, unchanged), with undo / redo and saving.
- **Motion, part 3 (done in 1.9)**: animations that play once or start on an event (a time, a fighter touching an
  area or landing on a platform, a 1.8 hazard, another animation's end: Sm4shCloneTool 2.8 with the game's own model
  calls), material colour / visibility keys (the part's model.mta).
- **Master executable and patch packs in the editor (done in 1.9)**: Sm4shCloneTool 2.2's scan, export and merge.
- **Water, lava, ladders, trampolines, enemies, part 1 (done in 1.6)**: the research (what the collision files hold,
  what the game's generic stage reads, which gimmicks are stage code: "Gimmicks (1.6)"), the gimmick sections edited
  (damage shapes, general shapes and points, the Final Smash points, which work in game), the damage floors said and
  checked (Hurt works in a new stage; spikes / lava / frostbite don't).
- **Gimmicks, part 2 (done in 1.7)**: **ladders**, **springs** and **water** (the game's own objects, made by
  Sm4shCloneTool 2.6 on the stage clones from rectangles the editor tags) and **spikes / lava / frostbite floors** with
  an attack you set, run on the game's code in an emulator.
- **Gimmicks, part 3 (done in 1.8)**: breaking / falling platforms and damage shapes that take hits (Sm4shCloneTool
  2.7's per-frame part), damage shapes that hurt, conveyors and wind (the game's own area push, traced), Kongo Jungle
  64's barrel cannon (its own class).
- **Gimmicks, part 4**: a barrel's path drawn in the editor (now: its part's keys), ((1.10) Hyrule Castle 64's
  tornado is done, with its own classes; the Great Cave Offensive has no wind). **Enemies (done in 1.14)**: the Master
  Fortress minions and the stage bosses on stage clones (Sm4shCloneTool 2.11, the game's own enemy manager); gimmick
  looks (a stage's model fitted to a ladder, spring, water or conveyor).
- **The game view (done in 1.7)**: stages lit, fogged and shaded as the game's shaders do; the always-on effects.
- **Ready-made hazards, part 1 (done in 1.10)**: Hyrule Castle 64's tornado (its own classes), the Great Cave
  Offensive's wind (none: proven); next: Wrecking Crew's bombs (not in 1.11: the internals say why), Norfair's lava
  waves (each its own class).
- **Codable hazards (done in 1.11)**: your own stage logic: rules with conditions, actions, variables and timers,
  presets, run by Sm4shCloneTool 2.10's interpreter. Next: stage sounds and effects as actions (the game's stage sound
  call for a stage clone, traced first).
- **The view (done in 1.11)**: one layout / course / guest set at a time, background layers behind the stage, readable
  labels, the hazards' shapes and paths, a models gizmo, click to place.
- **Animated imports and editing (done in 1.13)**: imported skeletons and clips, the selection outlined, box selection,
  attaching to a model, a rotation sphere, depth picking.
- **Code-moved parts as in game (done in 1.14)**: each game stage's own code run in an emulator (a preview track, cached).
  Next: the stages it can't run yet (the internals notes' table: each with its blocker), links (the stage's own collision
  its code moves), the animation players (which animation its code plays, material frames as 75m's digits).

- **Stage Builder parts (done in 1.15)**: the game's builder's ground, lava, moving floors, springs and cannons, their
  collision and motion as its code makes them. Next (1.18): each look given textures of your own, to "draw" your own
  stage parts; the save file's container (your own builder stages from a console save).
- **Placing and starting (done in 1.17)**: parts placed the Super Mario Maker way (the Parts palette, a part following
  the mouse), templates where you start (Blank Stage A), one layer shown at a time and models moved between layers.

## Limits and known issues

- The viewer needs OpenGL 3.3. Remote desktops without it can still use the command line.
- (1.9) Rigged meshes (skinned to several bones, as Gaur Plain's rings) are skinned in both views on the CPU: a very
  large rigged part playing costs a moment a frame.
- The simple view's lighting uses the stage's light sets but not the game's shaders (the game view does: "The game
  view").
- (1.10) Smashville's guests: one set of its 25 is shown ((1.11) chosen in View > Layout). Its clock's parts (skies,
  taxis, lights) are all drawn at once.
- (1.11) A stage's rules take at most 128 points (the interpreter's bound); 16 variables, 8 timers. Mario Maker: one
  course number for its three sections (the game picks its own).
- (1.10) One tornado a stage (Hyrule Castle 64's manager is the stage's); its parts keep their own names.
- An FBX file older than FBX 7 is refused: export as FBX 7.4 or 7.5.
- The collision from a model joins the shapes it cuts as they are: overlapping objects give overlapping outlines.
