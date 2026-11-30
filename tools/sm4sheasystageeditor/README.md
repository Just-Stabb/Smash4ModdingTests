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
bound moving platform following its bone (1.4).

**1.4.0** (this release): **moving platforms move in game.** Collision bound to an animated part (the scene tree's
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
parts with keys in the timeline moves to **1.5** (see "Roadmap").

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

1. Unzip `Sm4shEasyStageEditor_v1_4.zip` anywhere.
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

## The window

| where | what |
|---|---|
| middle | the **viewport**: the stage's models, and on top of them the collision, ledges, spawns (numbered circles), respawns (diamonds, R1 ...), the camera box (dashed), the blast zone (dash-dot) and the item spawners (dotted, square points) |
| left | the **Scene** tree (1.3): every object of the stage as a hierarchy (tick to show / hide one in the viewport); drag one onto another to make it its child. See "The scene tree" |
| right | **Properties** of what is selected: everything can be typed in as numbers; beside it the **Settings** tab (below) |
| bottom | **Checks** (problems found, each with its severity in words; double-click one to select it) and the **Log** |
| top | the toolbars (icons with their names: file and view, the stage's tools), the snapping grid, the grid's size and the surface new collision gets; in a narrow window a toolbar that doesn't fit goes on a second row |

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
- The **filter** field keeps the rows whose name has its text (and their parents). F frames the selected row in the
  viewport, Del deletes it. Every change is one undo step (Ctrl+Z).
- The tree is saved with the stage, in the project's `sm4sheasystageeditor.json`. A stage saved before 1.3 (or a
  vanilla stage) opens flat, its moving platforms' collision already under their parts.

### What the game does with a link

The game has no scene tree: what a link becomes in the files is shown in the tree's **In game** column (and its
tooltip, and the top of Properties), so nothing is a surprise in game:

| link | In game | what is written |
|---|---|---|
| a collision under an **animated part** (a `dyr_` folder with a skeleton) | **bound (moves in game)** | the game's own moving-platform binding, as Kongo Jungle 64's: the rig flag, the part's folder as the collision's link (its subname), its points relative to the bone's rest position (use_start / start). Under a part with several bones, right-click > Follow the bone picks one (its name and index are written too; the game's own stages leave them empty). **In game it moves with that bone** (1.4, below) |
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
(drag to scrub; the frame and the time are shown beside it), **Loop** (on: each animation loops on its own length; off:
each stops on its last frame) and the **speed** (0.25x to 2x). The **Timeline** tab (below the viewport) lists every
element with its length, where it loops and its events, and follows the current frame (click it to go to a frame).

Played from the files:

| what | from | shown as |
|---|---|---|
| parts' bone animations (moving platforms, birds, clouds, backgrounds) | `animation/<part>/*.omo` | the models move; collision bound to a part follows its bone where the game puts it (1.4: place, rotation, scale) |
| material animations | `model/<part>/model.mta` | colour (`NU_finalColorGain`), fading in / out (`NU_effColorGain`: Battlefield's sunset), UV scrolling (`NU_colorSamplerUV`), texture swaps (texture patterns: the grass, Kongo Jungle 64's birds), meshes shown / hidden (visibility) |
| the lighting | `animation/light.bin` (Battlefield's day and night: 7203 frames, a light record every 3 frames); else `render/light_set_param.bin` (fixed) | each part lit by its light set (`model.xmb`) with that set's lights and ambient at the frame |
| ambient sounds | `sound/sequence.bin` (the frames sounds start on, its loop) | marks on the timeline (no sound is played) |

**Timing set by the game** (listed on the timeline as such, not guessed): when the animations start (a stage clone, the
game's generic stage, plays every animated part from the match's start and loops it; a vanilla stage's own code may
start some itself, e.g. Kongo Jungle 64's barrel), animated (`dyr_`) parts without an animation file (their stage's
code moves them), the stage's effects (`effect/`: placed and timed by code), the original stage's hazards and events
(`param/*_stdat.bin` holds their settings; their code is the stage's own).

Not played yet: `light.bin`'s five colour tracks (their use isn't known), the fog, bloom and colour settings of
`render/render_param.bin`, the second / third texture layers' scrolling of multi-texture materials, `param/light2.bin`
(one light: read, not used), sounds and effects.

## Collision

The game's collision is a set of **chains of points** on the z = 0 plane. Each line has a **normal** (the side it
faces: up for a floor), a **surface** (what it is made of) and flags. A solid shape is a closed outline (its first
point repeated at its end); a drop-through platform is usually a single line facing up.

- **Draw** (D): click points; **Enter** (or a double-click) finishes an open chain, **C** (or clicking the first
  point again) closes an outline, **Backspace** removes the last point, **Esc** cancels. **Shift+D** draws a
  **drop-through platform** instead. New lines get the surface chosen in the toolbar.
- **Points**: drag them; type their position (Properties); **Ctrl+arrows** nudge the selected one by a grid step;
  double-click a line (or Insert) to add a point there; Del removes the selected point (its two lines become one).
- **Lines**: select one to set its **surface** (rock, grass, wood, metal, ice, snow, water, sand, ...: the game's
  kinds, named as the community's parameter sheets name them), **ledges** at its left / right end (L / R), **no wall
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
(65535 vertices) are split.

**Placing it afterwards**: select the part, then **Move mode** (M) and drag it (Shift+drag: towards / away from you),
or type a move, rotation (degrees) and scale in Properties and **Apply transform** (its collision, if rigged to it,
moves too). It is one undo step each time.

**Collision from a model** (select a part, Ctrl+K, "Cut model" in the toolbar): the model's triangles cut by the z = 0
plane, joined into outlines, straight runs merged, normals outward, ledges at each outline's top corners. A starting
point: check the ledges (where two shapes touch, the checks say so), make the thin ones drop-through platforms, set the
surfaces.

## Background layers

Each model folder has a `model.xmb`: its **light set** (which of the stage's lights light it), its **draw range** (0
the stage, 1 near, 2 the far backgrounds and sky: Battlefield draws its sky dome to about 85000 units with it, 4 for
things within about 27000 units) and its **drawing order** (far to near). Select a part to change them (Properties >
Drawing), or pick a ready layer. **Stage > Copy part as background** makes a copy of a part on a background layer (with
its own texture ids). Imported models choose their layer in the import dialog.

## Taking parts from another stage

**Stage > Take parts from another stage** (Ctrl+Shift+C): pick a stage (a vanilla one or a clone of the project), tick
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

## Keyboard shortcuts

| keys | what |
|---|---|
| Ctrl+O / Ctrl+Shift+O | open a project / a stage |
| Ctrl+S / Ctrl+Shift+S / Ctrl+B | save / save as a new stage clone / build |
| Ctrl+Z / Ctrl+Y (Ctrl+Shift+Z) | undo / redo |
| S / D / Shift+D / M | select / draw collision / draw a drop-through platform / move a part or a collision |
| Enter / C / Backspace / Esc | finish the chain / close the outline / remove the last point / cancel |
| Del / Insert / N / L / R | delete / split the line / flip its normal / left / right ledge |
| Ctrl+arrows | nudge the selected point one grid step |
| Tab / F / G | side view / frame the stage / the grid on or off |
| Ctrl+click | one more selected (or one less), in the viewport and the scene tree |
| scene tree: drag onto / between / below the rows | make a child of it / put it there / back to the top level |
| scene tree: F2 / H / L / Ctrl+G | rename / hide or show / lock or unlock / group the selected |
| scene tree: Ctrl+Right / Ctrl+Left / F / Del | a child of the row above / out of its parent / frame it / delete |
| Space / , / . / Home | play or pause / a frame back / a frame forward / frame 0 |
| right-drag, arrows / middle-drag, Shift+arrows / wheel, + - | orbit / pan / zoom |
| Ctrl+I / Ctrl+Shift+C / Ctrl+K | import a model / take parts from another stage / collision from a model |
| P / Shift+P / F7 | add a spawn / respawn / check the stage |
| Ctrl+= / Ctrl+- / Ctrl+0 / Ctrl+H / F1 | text size / high contrast / the shortcuts |
| Ctrl+, | the Settings tab |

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
  (`animation/<part>/*.omo`); the collision file is `param/<Name>00.lvd` (or `_00.lvd`). Sections of it the editor
  doesn't read are kept as bytes.
- Moving a model rewrites only its vertices (positions, normals, tangents) and bounding spheres; renumbering textures
  only their ids; everything else in those files stays as it was.
- The viewer draws meshes on their bones (the skeleton's rest pose, or the animation at the current frame), the
  textures, vertex colours, blending and alpha tests, the material animations (see "Playing"), lit by each part's
  light set (directional lights and ambient; no specular, fog, shadows or bloom: not the game's shaders).

## What is not confirmed in game

Nothing this release writes has been run in the game yet. What the tests check (on the game's own stage files) is that
every file reads back as written, that unchanged files stay byte for byte, that the new files are laid out as the
game's own (and Sm4shCommand's model loaders open them), and that Sm4shCloneTool's build and rollback work with them.
Not confirmed:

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
- Hazards and gimmicks of a copied stage part (anything its stage's code does) don't come with it.
- **The scene tree's links** (1.3): a bound collision is written as the game's own (Kongo Jungle 64's file comes out
  of the editor byte for byte), and that the generic stage moves none was read in the game's code (its update never
  moves a link, nor does anything it calls directly); 1.4's patch moving it is emulated, not seen in a game. A bound
  collision's **bone name and joint index** (written for a part's second and later bones) are fields the game's stages
  leave empty: the game files the joint index in the link (+0xA0) and 1.4's patch follows that joint (the bone name
  isn't read by it). Baked links and groups change nothing the game reads but the places they write.
- **The grid** is the editor's only (nothing of it is written).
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
- **Motion, part 2 (1.5)**: animating your own parts: position / rotation / scale keys per part in the Timeline tab,
  loop, ping-pong or once, linear or ease in-out, written as the part's `.omo` (the `dyr_` folder animation the game
  already plays), the bound collision following it in the preview and in game (1.4's patch), with undo / redo and
  saving. Moved from 1.4 so that the executable patch got its own release and tests first.
- **Water, lava, ladders, trampolines, enemies** (their lvd sections and the game's gimmick objects).
- **Ready-made hazards** taken from other stages (with what makes them work).
- **Codable hazards**: your own stage logic.

## Limits and known issues

- The viewer needs OpenGL 3.3. Remote desktops without it can still use the command line.
- Rigged meshes (skinned to several bones) are drawn in their rest pose.
- The viewer's lighting uses the stage's light sets but not the game's shaders; `light_set_param.bin`'s light
  directions are read with an angle convention that isn't confirmed.
- An FBX file older than FBX 7 is refused: export as FBX 7.4 or 7.5.
- The collision from a model joins the shapes it cuts as they are: overlapping objects give overlapping outlines.
