"""(2.6) Stage gimmicks: on the tool's stage clones, the stage file's tagged elements become the game's own hazards
(ladders, springs, water) and spikes / lava / frostbite floors hurt with the attack the file sets. Everything is driven
by the game's own objects and calls, made the way the vanilla stages make them; the cave only reads the file and calls
them.

What the game does (v288, read in its code):

- The stage's lvd files stay loaded: stage +0x1D4 / +0x1D8 a vector of 0x9C-byte records, 0x0314C5B8(stage) their count,
  0x0314C5F0(stage, i) the i-th record's holder, holder +8 its parsed document. A document's general shapes: count
  +0x6C, array +0x70; general points: count +0x74, array +0x78; 0x10C bytes an element (0x0315E060 / 0x0315E088 index
  them), its subname (the tag, `_tag_LDR0001...`) at +0x40, its type at +0xEC (shapes: 1 point, 3 rectangle; points:
  4), its values at +0xF0 (a rectangle's left, right, bottom, top; a point's x, y, z). The game's own lookups compare
  the subname at +0x40 (0x03160DBC the Final Smash points, 0x023F0E90 Peach's Castle 64's points).
- Damage floors: the fighter's ground code (0x02C3895C) calls 0x03142764(stage, type, &attack); types 1-3 (spikes,
  lava, frostbite) call the stage's vtable +0x35C, StageBase's 0x0314C218 answering 0 (no hurt) on every class that
  doesn't override it, a new stage slot's (StageBaseCafe) included; type 4 (hurt) calls +0x364, StageBase's 0x0314C330
  filling a default attack (damage 25.0 at +0x1C, angle 361 at +0x24, growth 100 at +0x28, base 50 at +0x30) and
  answering 1. On a 1 the fighter copies the attack's 0x68 bytes from +4 into its own attack data (0x02C38968): so +0x1C
  is the attack data's damage (+0x18), +0x24 the angle (+0x20), +0x28 the growth (+0x24), +0x2C the set knockback
  (+0x28), +0x30 the base knockback (+0x2C), +0x47 the effect (+0x43). The stages that make these floors hurt override
  +0x35C with the same fill and their own values (My Stage 0x0264AF88, Mario Maker 0x024886B8 from its params).
- Ladders: GconEventLadder (0x02A878D4(0, model name or 0, 0), 0xD8 bytes, a GconArea). Angeland (0x02C91788) and 75m
  (0x0256FD58) make one, set its data with the class's vtable +0x94 (0x02A87E0C: an area {x 0, y 0, width, height, 0,
  0, 0, 0, 0x50000000, -1, 0, 0, 0x50000000}; it centres the area at y + height / 2 and makes it event 0x10), place it
  with 0x02A87C2C(ladder, &(x, y, z), 0, 0) (no model: its bottom is the place, its top the place + height), then
  0x03133DAC and 0x03133E4C(ladder, 0). The fighter climbs it through the gimmick module's event area (0x0313709C).
- Springs: GconEventSpring (0x0312B814(0, 0, 0, 0, 0): Windy Hill 0x02CE86F4 and Flat Zone X 0x0244E0B8 make theirs
  so, without a model). Data with vtable +0x94 = 0x0312BB48 (the same area; event 0xE; 13 x 7 when both are 0), place
  0x0312BACC(spring, &(x, y, z), f1 0.0, 0), its power at +0xAC (2.0 by default; Flat Zone X 3.5, Windy Hill its
  param), 0x03133E4C(spring, 0). The spring sends its power to whoever lands in it (0x0312BC98, event 0x1B).
- Water: a GconArea (0x031280C0(0, 0, 0)) whose data goes through 0x0312893C (the gimmick module's water area,
  0x03136BEC: shape group 0x1B, its params at module +0x1A0, read back by 0x03137064, which the fighter's swim code
  0x027F7388 reads): Delfino Plaza 0x02D06E80 / 0x02D06EDC: {x, y, width, height (the centre and size), short 1 (water
  on), 0.0, 0.0, byte 1}, then the area's vtable +0x8C (0x03128808) and 0x03133E4C(area, 0).
- A new stage slot (StageBaseCafe, StageBaseEnd for Omega) makes none of these: its setup 0x02D1C65C (vtable +0x1C;
  the stage classes call it first and make their gimmicks right after, Angeland 0x02C92238 -> 0x02C922FC) only loads.

The patch, for the tool's stage kinds (0x80 .. 0x80 + 2n - 1) only; vanilla stages run every hooked word as before:

- FLOOR: 0x03142764's `lwz r0, 0x35C(r12)` (0x0314279C, a branch hook; r11 / ctr are written before they are read
  after it, as Aroma's FunctionPatcher needs) -> for a stage clone with a general point `_tag_DMG000k` (k = 1 spikes,
  2 lava, 3 frostbite: x the damage, y the angle, z the knockback growth; and optionally `_tag_DMK000k`: x the base
  knockback, y the set knockback, z the effect) the attack is the generic stage's own one for these floors
  (0x0314C218's fill, which it answers 0 with; every other field the game's) with those values, the answer 1 (back
  into 0x03142764 after its call, 0x031427C0). Without the point, or on any other stage, the class's own answer as
  before (the displaced word, back to 0x031427A0).
- SETUP: the generic setup's epilogue (0x02D1CF64 `lmw r26, 0x240(r1)`, every path's; r30 the stage) -> for a stage
  clone, every general rectangle tagged `_tag_LDR` (ladder: its bottom centre the place, its width and height),
  `_tag_SPR` (spring: its centre the place, its size the area; a general point with the same tag sets the power, x)
  or `_tag_WTR` (water: the rectangle) is made as above, then the displaced word.

Calls below 0x03000000 (the ladder's) are out of a `bl`'s reach from the code space in the file: they go through ctr
(lis / addi / mtctr / bctrl, declared game addresses). No data, no state: the game owns the objects (they are deleted
with the stage, 0x03141020 -> 0x03134BCC).

(2.7) The stage file's other hazards (the code: stage_hazards_asm.py; the research summed up below and in the
README's "Stage hazards (2.7)"), again the game's own objects and calls:

- Conveyors and wind: the third area kind of the gimmick module (0x03136F24, group 0x1A, module +0x180: kind, speed,
  angle (0 / 180 from a byte), read by 0x03137008). Every battle object's area pass (0x02BFC1C8, the fighter's at
  fighter +0x6AC4) reads it through 0x020014A4 for a contact of its kind-0x19 area (a fighter's areas 9 / 10) and, for
  kinds other than 3, pushes it: its KineticModule (+0x34) vtable +0x104 (energy 2, speed x (cos a, sin a)). Mario
  Maker's conveyors (0x0248A630, kind 4, its speed param, a random direction), Peach's Castle 64's (0x023F1100, 0.5) and
  0x0246C4C4's (through GconArea's 0x03128A50) are kind 4; kind 2 is wind (the fighter also gives it to its wind
  effects, 0x02C66254), 3 a radial pull (not used here). `_tag_CNV` rectangle: GconArea + 0x03128A50 (kind 4, the
  settings point's x the speed: negative = to the left, 0.5 by default); `_tag_WND`: kind 2, x the strength, y the angle
  (written over the setter's 0 / 180 at module +0x188).
- Barrel cannons: Kongo Jungle 64's own class (GconArea subclass 0x023ED76C, vtable 0x100586DC: its event area 0xA
  takes the fighter (message 0xE asks, 2 holds: state +0x100 1), each frame it sends the fighter its place (message 9),
  it follows its models' joints (NAME_move_set the path, NAME_in_set, NAME_set drawn: 0x023EE39C), fires on the
  fighter's own message 3 or after its time (+0xCC) with message 4 carrying an attack (+0xDC damage, +0xE0 angle, +0xE4
  growth, +0xE8 set, +0xEC base: 0x023EDB68)). `_tag_BRL0001_NAME` rectangle: the class made as Kongo Jungle 64's setup
  makes it (0x023F01BC: its data 0x023EE9C4 with Kongo Jungle 64's values, the rectangle's capture area, x the angle,
  y the power = base knockback, z the auto-fire frames (0: the player's own)) when the three models are there.
- Damage shapes that hurt: `_tag_HRT0001_LINK` point: StageBase's own attacking gimmick for a link (0x03129A90, kind 0xD
  flags 4, as 0x03141D60 makes it for other stages) with the attack StageBase's +0x37C (0x0314C454) gives it, but the
  point's values (x damage, y angle, z growth; `_tag_HRK` x base, y set, z effect) in StageBase's own fill (0x0314C218).
- Damage shapes that take hits (`_tag_HIT0001_LINK` point: x life, y frames to come back, z a trigger: kind x 10000 +
  number), breaking platforms (`_tag_BRK0001_LINK` rectangle, hurt spheres along it: x damage life, y hits, z frames to
  come back): a gimmick taking hits (0x03133A8C(0, 0, 2, 1); the link's shapes 0x03134014 or spheres 0x03133FF0), its
  damage each frame (0x0313408C); at 0: 0x03133DFC, the link's grounds off (0x0315EDD8(list, 1)) and its model hidden
  (as setAllVisible 0x03159750), or the trigger; back: 0x03133DAC, 0x03133E4C, grounds on, model shown.
- Falling platforms (`_tag_FAL0001_LINK` rectangle: x delay, y frames to come back, z top speed): Mario Maker's donut
  block (0x0247D214 -> 0x0248AC4C, update 0x0248B000): the link's grounds get the donut's landing callback (handle
  +0x48 / +0x4C / +0x44, called by the ground's contact pass 0x02D5953C with event byte 0 for a landing), the delay
  shaking the model, the fall (0.1 a frame up to the top speed, the grounds moved with 0x02D59E40: the moving-ground
  carry), off at y -200 (0x1006451C), back after its frames.

A hook more: the generic update's epilogue (0x02D1D0E8 `mr r3, r31`, every path's; r30 the stage, f31 the frame rate)
-> TICK, which runs the per-frame part for the stage clones. The per-frame state of a hazard lives in its own lvd
element (+0x28..+0x3F, which the element's constructor 0x0316EE04 zeroes and nothing reads for a general shape; a
falling platform's rectangle values hold its rest once read): still no data in the code space.

(2.8) Stage animations' events (stage_anim_asm.py), still the game's own calls, in the same part after 2.7's code:

- A part's animation once / on an event: a general point `_tag_ANMnnnn_<folder>` (x the event: 0 the match's start, 1
  after y seconds, 2 a fighter touches area y, 3 a fighter lands on platform y, 4 the 1.8 hazard of code y set off, 5
  animation y ended; z 1 once). The model calls are Kongo Jungle 64's barrel's one-shot model's: at its set-up
  (0x023EEA78 - 0x023EEABC) 0x031593D8(m, 0) + 0x0315949C (its materials / bones stop at their end), 0x03159364 +
  0x03159458 (their loops off), and while it waits 0x03159060 (materials stopped) and model +0x118 |= 0x80000000 (the
  model's update 0x03158E24 skips it); when it fires (0x023EE8B0 - 0x023EE950) 0x0315871C(m, 1, 0.0) and
  0x031593FC(m, 1, 0.0) (materials' / bones' frame 0, posed), 0x031592B4 (materials played), +0x118 bit 31 cleared.
  A once animation has ended when the game's update stopped it at its end (0x03158E24: with 0x04000000 and the loop
  off, 0x03158D94 frame >= count - 1 -> +0x118 |= 0x80000000; a model without bones: 0x03159094 -> 0x03158FB0 ->
  0x03159060, +0x118 0x40000000).
- Areas: `_tag_AREnnnn` rectangles -> a GconArea with water data whose "on" short is 0 (Port Town Aero Dive's machines,
  0x02560BE4 - 0x02560C24), who touches it read as that stage does (0x03128B08: the gimmick module's contacts, +0x1FC /
  +0x208, filled by its contact pass 0x031369A0; 0x03128C0C: the i-th one's fighter entry or -1).
- Platforms: `_tag_STPnnnn_<link>` points -> the falling platform's landing callback on the link's grounds.
- Hazards: the hazard's state (non-0: landed on / broken) or its trigger flag; g_trig's kind 4 sets an animation's.
- The tick (2.7's hook 0x02D1D0E8) runs the waiting / once animations each frame; their state lives in their points'
  +0x28..+0x3F as 2.7's (the model +0x2C, the time waited +0x30, the trigger flag +0x3C).
- Falling platforms (t_fal) now do what Mario Maker's donut block's update 0x0248B000 does, with its own values
  (DONUT below: read from param/stage/MarioMaker_f_stdat.bin as the game reads it) where 2.7 approximated.

(2.9) Hyrule Castle 64's tornado, animation events that restart, the item area event (stage_extras_asm.py, at +0x2000
of the same part: 2.8 filled 0x1FB0 of its 0x2000 bytes, so the part grew to 0x3000 and kinds moved 0x1000; nothing of
2.6 - 2.8 moved):

- Hyrule Castle 64 (kind 0x74, class 0x023E7F20, 0x11F0 bytes, vtable 0x100581E8: setup 0x023E812C, update 0x023EAAD8,
  +0x74 0x023E95C0) keeps its tornado's params at stage +0x1144 (0xA4 bytes, 0x023E7DFC; its stdat
  `<folder>/param/<name>_stdat.bin`, "%s/param/%s_stdat.bin" 0x100CEC30, deserializer 0x023E7DA4: a list of 0x18-byte
  segments at +0x00 (count +0x08, data +0x0C), a list of 8-byte points at +0x14 (count +0x1C, data +0x20), 22 words at
  +0x28) and its manager at +0x1140 (0x023E9170(0, stage, params, [stage +0xFF0]), 0x64 bytes): the segments (up to
  4: x0 y0 x1 y1, a value x 0x1006818C, a value; each runs its own clock 0x023E9614: to its end at `speed`, still
  `still` frames, back...), the models dyr_twister_set / stc_twister_p_set / stc_twister_stone_set (names at
  0x102FB028; 0x023E8180, hidden until it comes), the twister 0x023E8C94 (a GimmickControllerBase kind 0xA flags 0x80,
  vtable 0x10058598, its event area of kind 0x1F: 0x03136E3C, the catch area the 3 points around it; messages
  0x023EB05C: 0x35 a held fighter asks its place (on a circle of `radius` round the tornado, `period` frames a turn,
  rising to `height` over `hold` frames, spun by `spin`), 0x37 its launch (0.0, 1.0, the 5 launch words), 0x38 it left;
  it sends 0x36 (released) after `hold` frames and when it leaves), its camera range (+0x40, 0x02AB867C).
  The update 0x023EA54C (from 0x023EAAD8): 0 waiting a random time in [wait_min, wait_max] (0x02AB9A60), then (no Final
  Smash playing: 0x023E9A64) a random segment (0x02AB9AA8), 1 its models appearing (to frame appear_end), 2 active a
  random time in [active_min, active_max] (still `still` frames at its start and end), 3 leaving (to leave_end), 0.
  Its destructor 0x023E7FD8 (from Hyrule's 0x023E80B8). The fighter's tornado status 0x02E59F40 (sends 0x35 / 0x37 /
  0x38) holds the fighter the Hyrule way only when the stage's kind is 0x74 (0x02E5A054, 0x02E5A6EC: status 0x2E
  there, else 0xD3, 0x02E5A878); the only event-0x1F area in the game is this twister's (0x03136E3C's only caller).
- 2.9: general points `_tag_TWV0001`..`_TWV0010` (the 22 words then the catch area's 6 values, x / y / z each, in
  that order: TORNADO, TORNADO_AREA) and `_tag_TWA000k` (x0, y0, its first value) / `_tag_TWB000k` (x1, y1, its
  second), k = 1..4: the setup (2.8's an_point -> xr_point) builds the params block (operator new 0x03374578, 0x140
  bytes) and Hyrule's manager with it; the tick (an_tk -> xr_tk) runs 0x023EA54C; StageBaseCafe's destructor
  (0x02D1A72C `mr r3, r31`, before StageBase's 0x03141020, the lvd files still loaded: a branch hook) deletes the
  manager (0x023E7FD8(m, 3)) and the params block (0x0337460C). The fighter's three reads of the stage's kind
  (0x02E5A044 `lwz r0, 0(r8)`, 0x02E5A6E0 `lwz r8, 0(r9)`, 0x02E5A86C `lwz r6, 0(r6)`: branch hooks; r11 / ctr written
  before they are read after each) give 0x74 for the tool's stage kinds. The models are the three parts by Hyrule's
  names (the editor copies them from Hyrule64_f).
- The Great Cave Offensive has no wind: its class (kind 0xA, 0x02CA3850, vtable 0x10110CDC) makes no area and its
  update (0x02CA4948) runs its trucks / treasure scheduler / sounds (0x023FBF90, 0x023FBA24, 0x023F6ACC) only; its
  `_tag_AIR000n` rectangles are read, as every stage's, by the game's entry code (tag id 0x014C8001 + n: the only two
  loads of it, 0x02DB0D10 / 0x02DB131C in 0x02DB0C6C / 0x02DB11EC, a random point in the area for a fighter whose
  entry is in the air; GND 0x07710001 the ground ones).
- Animations (t_anim2, replacing 2.8's t_anim through an_tk's `bl`): z bit 1 restarts (from frame 0 each time the
  event comes again: the condition turning true again, a hazard's trigger, every y seconds for a time); x 6: an item
  touches area y (a contact whose object id is of category 4, 0x03128B84 the contact's entry). A platform point's
  landing flag (+0x3C) is kept a frame in +0x3D (t_stp) so the condition is a level.

(2.10) The stage logic interpreter (stage_logic_asm.py, at +0x2800 of the same part: 2.9 filled it to 0x26D4, so the
part grew to 0x4000 and kinds moved 0x1000; nothing of 2.6 - 2.9 moved, six of their words changed):

- The stage's own rules as data: general points `_tag_LGC0001` (the header: x 1, y N <= 128) .. `_tag_LGCnnnn`, one
  after another in one lvd document's points (walked as an array). x op x 1000 + its variant, y / z its values, the
  text its name. Validated at the setup (xr_point -> lg_point -> lg_setup: tags, numbers, grammar, ops; references
  resolved, a missing one switches its rule off), run each frame (xr_tk -> lg_tk -> lg_run: one pass, no jumps).
- The game's calls: the battle's random numbers 0x02AB9AA8 (RNG instance 0, 0x105759C0), the battle settings
  0x02FFFF4C (+0x14 bit 0x00100000 sudden death: Mario Maker's 0x0247F248), a gimmick off / on 0x03133DFC / 0x03133DAC
  (Delfino Plaza's water's pair, 0x02D0A814), 2.7 / 2.8's model, visibility, link and trigger calls.
- The spring's, water's, conveyor / wind's and hurting shapes' gimmicks are kept in their elements (+0x2C) for the
  rules (their `bl START` -> lg_rs30 / lg_rs27).
"""
from . import _paths  # noqa: F401
from ppcasm import Asm  # noqa: E402

FIRST_KIND = 0x80
FLOOR_HOOK = 0x0314279C          # 0x03142764: lwz r0, 0x35C(r12) (the vtable's spikes / lava / frostbite answer)
FLOOR_BACK = 0x031427A0          # mtctr r0 (the class's answer)
FLOOR_DONE = 0x031427C0          # after the call: r3 the answer
SETUP_HOOK = 0x02D1CF64          # StageBaseCafe's setup 0x02D1C65C: lmw r26, 0x240(r1) (its epilogue)
SETUP_BACK = 0x02D1CF68
UPDATE_HOOK = 0x02D1D0E8         # (2.7) StageBaseCafe's update 0x02D1CF9C: mr r3, r31 (its epilogue, every path's)
UPDATE_BACK = 0x02D1D0EC
ORIGINAL = ((FLOOR_HOOK, 'lwz r0, 0x35C(r12)'), (SETUP_HOOK, 'lmw r26, 0x240(r1)'), (UPDATE_HOOK, 'mr r3, r31'))
# (2.9) Hyrule Castle 64's tornado: StageBaseCafe's destructor (the manager deleted) and the fighter's tornado status's
# three reads of the stage's kind (stage_extras_asm.FK: the stage clones read as Hyrule Castle 64)
TD_HOOK = 0x02D1A72C
ORIGINAL_29 = ((TD_HOOK, 'mr r3, r31'), (0x02E5A044, 'lwz r0, 0(r8)'), (0x02E5A6E0, 'lwz r8, 0(r9)'),
               (0x02E5A86C, 'lwz r6, 0(r6)'))
FLOOR_ENTRY = 0x03142764         # (stage, type, &attack) -> 1: hurt with it
BASE_FILL = 0x0314C218           # StageBase's +0x35C: the generic attack for these floors (answers 0)
HURT_FILL = 0x0314C330           # StageBase's +0x364: the hurt floor's attack, answers 1
LVD_COUNT = 0x0314C5B8           # (stage) -> its lvd records
LVD_HOLDER = 0x0314C5F0          # (stage, i) -> the i-th record's holder (+8 its document)
SHAPES, POINTS = 0x6C, 0x74      # a document's general shapes / points: count, array (0x10C bytes an element)
E_SIZE, E_TAG, E_TYPE, E_V = 0x10C, 0x40, 0xEC, 0xF0
LADDER = 0x02A878D4              # GconEventLadder (0, model name, 0)
LADDER_PLACE = 0x02A87C2C        # (ladder, &pos, 0, 0)
SPRING = 0x0312B814              # GconEventSpring (0, 0, 0, 0, 0)
SPRING_PLACE = 0x0312BACC        # (spring, &pos, f1, 0)
SPRING_POWER = 0xAC
AREA = 0x031280C0                # GconArea (0, 0, 0)
WATER = 0x0312893C               # (area, &water data, 0)
ACTIVATE = 0x03133DAC
START = 0x03133E4C               # (gimmick, 0)
V_DATA, V_APPLY = 0x94, 0x8C     # a gimmick class's vtable (+0x30): its data, the area's position
# (2.7) conveyors, wind, barrel cannons, damage shapes, breaking / falling platforms
AREA_THIRD = 0x03128A50          # GconArea's third area kind (area, &data, 0) -> 0x03136F24 (group 0x1A, module +0x180)
THIRD_GET = 0x03137008           # (module, &out): kind, speed, angle, ... (0x020014A4, read by 0x02BFC1C8)
GIM_NEW = 0x03133A8C             # GimmickControllerBase (w, kind, flags, groups)
GIM_SHAPE = 0x03133FF0           # (w, group, &shape (0x28 bytes), 0): a hurt shape
GIM_SHAPES = 0x03134014          # (w, group, damage shape list): a link's shapes that take hits
GIM_DAMAGE = 0x0313408C          # (w, group) -> f1 the damage it took this frame
GIM_OFF = 0x03133DFC             # its battle object removed (no hits); 0x03133DAC + START bring it back
LINK_FIND = 0x0315CFE0           # (link manager, name) -> link
LINK_ONOFF = 0x0315EDD8          # (ground list, off)
GROUND_PLACE = 0x02D59E40        # (handle, &pos, f1 rotation, f2 / f3 scale)
MODEL = 0x03141D2C               # (stage, folder name) -> its model or 0
MODEL_POS = 0x031592A4           # (model, f1 / f2 / f3): its place (+0xD0..+0xD8)
SCENE_ADD, SCENE_REMOVE = 0x03158994, 0x031589E0
IS_VISIBLE, SET_VISIBLE = 0x032FF668, 0x032FF68C
LINK_GIMMICK = 0x03129A90        # (0, link name): StageBase's attacking gimmick for a link (kind 0xD, flags 4)
SET_ATTACK = 0x031343CC          # as_set_attack_data (w, 0, &attack)
ATTACK_SHAPES = 0x03134328       # (w, attacking shape list, 0, 0)
BARREL = 0x023ED76C              # Kongo Jungle 64's barrel cannon (0, &{in, set, move model names}, sound object)
BARREL_DATA = 0x023EE9C4         # (barrel, &data: 0x5C bytes -> +0xA0)
LINKS, L_GROUNDS, L_DMGEE, L_DMGER = 0x1C8, 0xEC, 0x178, 0x17C
ST, ST_OBJ, ST_T, ST_V, ST_SET, ST_FLAG = 0x28, 0x2C, 0x30, 0x34, 0x38, 0x3C   # an element's state (its +0x28..+0x3F)
MAGIC = 0x53344800               # 'S4H' and the state
STAGE_SOUND = 0xFF0
# (2.8) Mario Maker's donut block's values: the stage's own param block (stage +0x1140, 0x0247F1A8's r5 -> the course
# manager +0 -> the donut +0x2C / its +0x4C member's +0), filled from param/stage/MarioMaker_f_stdat.bin (the resource
# 0x030BCF84 names, 0x10158FDC) by the reader at stage +0x1344 (0x02478318) with the deserializer 0x02477314, whose
# first format string (0x10063D3C: 13 nibbles 0xE = 4 words each, then 0xF the end) reads the file's first 52 values
# as words to +0x00..+0xCC: param +4i = value i. The donut reads +0x6C (27) its delay, +0x70 (28) its fall's
# acceleration, +0x74 (29) its top speed, +0x78 (30) a distance fallen (an effect), +0x7C (31) its shake (frames; the
# pause before the fall: x 0.5), +0x80 (32) the shake's period, +0x84 (33) its amplitude (x 0.5) (0x0248B000)
DONUT = {'delay': 60.0, 'accel': 0.05, 'topspeed': 1.0, 'fall_effect': 20.0, 'shake': 20.0, 'period': 4.0,
         'amplitude': 0.5}
DONUT_INDEX = {'delay': 27, 'accel': 28, 'topspeed': 29, 'fall_effect': 30, 'shake': 31, 'period': 32, 'amplitude': 33}


def donut_from_stdat(data):
    """(2.8) {name: value} of the donut's values in a MarioMaker_f_stdat.bin (its typed values: a type byte, then 4
    bytes for an int / float, as the game's reader takes them; value i at the param block's +4i for i < 52)"""
    import struct
    o, vals = 8, []
    while len(vals) < 52 and o + 5 <= len(data):
        t = data[o]
        if t not in (5, 6, 7):
            raise ValueError('value %d: type %d (not a word)' % (len(vals), t))
        vals.append(struct.unpack('>f' if t == 7 else '>i', data[o + 1:o + 5])[0])
        o += 5
    return {k: round(float(vals[i]), 6) for k, i in DONUT_INDEX.items()}


SIZE = 0x4000                    # the part's room in the code space (2.6's code about 0x610 bytes, 2.7's about 0x1400,
                                 # 2.8's to 0x1FB0; (2.9) 2.9's code at +0x2000, EXTRAS_AT, to 0x26D4; (2.10) the logic
                                 # interpreter at +0x2800, LOGIC_AT, to 0x3908: the part grew 0x3000 -> 0x4000)
EXTRAS_AT = 0x2000               # (2.9) where 2.9's code starts in the part (2.6 - 2.8 keep their words)
LOGIC_AT = 0x2800                # (2.10) where 2.10's logic interpreter starts (2.9's code ends at +0x26D4)
# (2.9) the tornado's values: Hyrule Castle 64's params block (0x023E7DFC: its stdat's words at +0x28 + 4 i, read by
# its manager / twister; stage_extras_asm.py) and the catch area's three points (its stdat's second list)
TORNADO = ['wait_min', 'wait_max', 'active_min', 'active_max', 'speed', 'still', 'hold', 'offset_y', 'spin', 'period',
           'radius', 'height', 'launch_a', 'launch_b', 'launch_c', 'launch_d', 'launch_e', 'unused', 'appear_end',
           'loop_start', 'loop_end', 'leave_end']
TORNADO_AREA = ['area_x0', 'area_y0', 'area_x1', 'area_y1', 'area_x2', 'area_y2']


def word(s):
    return int.from_bytes(s.encode(), 'big')


TAG = word('_tag')
CODES = {'ladder': '_LDR', 'spring': '_SPR', 'water': '_WTR', 'floor': '_DMG', 'floor2': '_DMK',
         'cnv': '_CNV', 'wnd': '_WND', 'brl': '_BRL', 'brk': '_BRK', 'fal': '_FAL', 'hrt': '_HRT', 'hrk': '_HRK',
         'hit': '_HIT', 'anm': '_ANM', 'are': '_ARE', 'stp': '_STP',
         'twv': '_TWV', 'twa': '_TWA', 'twb': '_TWB'}


def one(addr, text):
    a = Asm(addr)
    a.asm(text)
    return a.words()[0]


def call(addr):
    """a call into the game: bl when it is past 0x03000000 (in reach from the code space), else through ctr"""
    if addr >= 0x03000000:
        return 'bl 0x%08X' % addr
    return 'lis r12, 0x%08X@ha\n        addi r12, r12, 0x%08X@l\n        mtctr r12\n        bctrl' % (addr, addr)


def hi(v):
    return (v >> 16) & 0xFFFF


def lo(v):
    return v & 0xFFFF


def source(n_kinds):
    d = dict(first=FIRST_KIND, n=n_kinds, back=FLOOR_BACK, done=FLOOR_DONE, sback=SETUP_BACK, fill=BASE_FILL,
             count=LVD_COUNT, holder=LVD_HOLDER, shapes=SHAPES, points=POINTS, esize=E_SIZE, etag=E_TAG,
             etype=E_TYPE, ev=E_V, act=ACTIVATE, start=START, vdata=V_DATA, vapply=V_APPLY, power=SPRING_POWER,
             taghi=hi(TAG), taglo=lo(TAG), place_ladder=call(LADDER_PLACE), ladder=call(LADDER), spring=call(SPRING),
             place_spring=call(SPRING_PLACE), area=call(AREA), water=call(WATER),
             ev4=E_V + 4, ev8=E_V + 8, ev12=E_V + 12, etag4=E_TAG + 4, etag8=E_TAG + 8)
    for k, c in CODES.items():
        d[k + '_hi'], d[k + '_lo'] = hi(word(c)), lo(word(c))
    from . import stage_hazards_asm as HZ
    d.update(etag12=E_TAG + 12, etag13=E_TAG + 13, links=LINKS, link_find=LINK_FIND, l_grounds=L_GROUNDS,
             l_dmgee=L_DMGEE, l_dmger=L_DMGER, isvis=IS_VISIBLE, setvis=SET_VISIBLE, scene_add=SCENE_ADD,
             scene_remove=SCENE_REMOVE, onoff=LINK_ONOFF, model=MODEL, model_pos=MODEL_POS,
             ground_place=call(GROUND_PLACE), area_third=AREA_THIRD, gim_new=GIM_NEW, gim_shape=GIM_SHAPE,
             gim_shapes=GIM_SHAPES, gim_damage=GIM_DAMAGE, gim_off=GIM_OFF, link_gimmick=LINK_GIMMICK,
             set_attack=SET_ATTACK, attack_shapes=ATTACK_SHAPES, barrel_new=call(BARREL), barrel_data=call(BARREL_DATA),
             sound=STAGE_SOUND, st=ST, st_obj=ST_OBJ, st_t=ST_T, st_v=ST_V, st_set=ST_SET, st_flag=ST_FLAG,
             st_flag1=ST_FLAG + 1, st_state=ST + 3, magic_hi=hi(MAGIC), magic_lo=lo(MAGIC), magic8_hi=hi(MAGIC >> 8),
             magic8_lo=lo(MAGIC >> 8), uback=UPDATE_BACK)
    HZ.params(d)
    from . import stage_anim_asm as AN
    AN.params(d)
    from . import stage_extras_asm as EX
    EX.params(d)
    from . import stage_logic_asm as LG
    LG.params(d)
    return _pad('''
floor:                                  # b from 0x0314279C: r3 the stage, r4 the type (1-3), r5 the attack, r12 its vtable
        lwz r11, 0(r3)                  # the stage's kind
        addi r11, r11, -0x%(first)X
        cmplwi r11, %(n)d
        blt f_clone
f_game: lwz r0, 0x35C(r12)              # the displaced word: the class's answer
        b 0x%(back)08X
f_clone: stwu r1, -0x60(r1)
        mflr r0
        stw r0, 0x64(r1)
        stmw r24, 0x40(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        mr r28, r12
        stw r31, 0x10(r1)               # an iterator over the stage's lvd general points
        li r0, 0x%(points)X
        stw r0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        lis r27, 0x3030                 # '000k', k the type
        ori r27, r27, 0x3030
        add r27, r27, r30
        addi r3, r1, 0x10
        lis r4, 0x%(floor_hi)04X
        ori r4, r4, 0x%(floor_lo)04X
        mr r5, r27
        bl g_next
        cmpwi r3, 0
        beq f_none
        mr r26, r3
        mr r3, r31
        addi r4, r30, -1
        mr r5, r29
        bl 0x%(fill)08X                 # the generic stage's own attack for these floors: every field the game's
        lfs f0, 0x%(ev)X(r26)           # x: the damage
        stfs f0, 0x1C(r29)
        lfs f0, 0x%(ev4)X(r26)         # y: the angle
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x24(r29)
        lfs f0, 0x%(ev8)X(r26)         # z: the knockback growth
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x28(r29)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        addi r3, r1, 0x10
        lis r4, 0x%(floor2_hi)04X
        ori r4, r4, 0x%(floor2_lo)04X
        mr r5, r27
        bl g_next
        cmpwi r3, 0
        beq f_one
        lfs f0, 0x%(ev)X(r3)            # x: the base knockback
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x30(r29)
        lfs f0, 0x%(ev4)X(r3)          # y: the set knockback
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x2C(r29)
        lfs f0, 0x%(ev8)X(r3)          # z: the effect
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stb r0, 0x47(r29)
f_one:  li r3, 1
        lmw r24, 0x40(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        b 0x%(done)08X
f_none: mr r3, r31                      # no settings for this floor: the class's answer, as before
        mr r4, r30
        mr r5, r29
        mr r12, r28
        lmw r24, 0x40(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        b f_game

g_next:                                 # (iterator: stage, list offset, record, element; r4 '_XYZ' or 0 any, r5 'nnnn' or 0 any)
        stwu r1, -0x30(r1)              # -> r3 the next element whose tag matches, or 0
        mflr r0
        stw r0, 0x34(r1)
        stmw r26, 0x18(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
gn_rec: lwz r3, 0(r31)
        bl 0x%(count)08X
        lwz r28, 8(r31)
        cmplw r28, r3
        bge gn_none
        lwz r3, 0(r31)
        mr r4, r28
        bl 0x%(holder)08X
        lwz r3, 8(r3)                   # its document
        cmpwi r3, 0
        beq gn_nrec
        lwz r4, 4(r31)
        add r27, r3, r4                 # the list: count, array
gn_el:  lwz r26, 0xC(r31)
        lwz r0, 0(r27)
        cmplw r26, r0
        bge gn_nrec
        addi r0, r26, 1
        stw r0, 0xC(r31)
        mulli r0, r26, 0x%(esize)X
        lwz r3, 4(r27)
        add r3, r3, r0
        lwz r0, 0x%(etag)X(r3)
        lis r12, 0x%(taghi)04X
        ori r12, r12, 0x%(taglo)04X
        cmplw r0, r12
        bne gn_el
        cmpwi r30, 0
        beq gn_w3
        lwz r0, 0x%(etag4)X(r3)
        cmplw r0, r30
        bne gn_el
gn_w3:  cmpwi r29, 0
        beq gn_out
        lwz r0, 0x%(etag8)X(r3)
        cmplw r0, r29
        bne gn_el
        b gn_out
gn_nrec: addi r28, r28, 1
        stw r28, 8(r31)
        li r0, 0
        stw r0, 0xC(r31)
        b gn_rec
gn_none: li r3, 0
gn_out: lmw r26, 0x18(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

setup:                                  # b from 0x02D1CF64: r30 the stage, r3 the setup's result
        lwz r11, 0(r30)
        addi r11, r11, -0x%(first)X
        cmplwi r11, %(n)d
        bge s_out
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        stw r3, 0x20(r1)
        stmw r29, 0x34(r1)
        mr r31, r30
        stw r31, 0x10(r1)               # an iterator over the stage's lvd general shapes
        li r0, 0x%(shapes)X
        stw r0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
s_loop: addi r3, r1, 0x10
        li r4, 0
        li r5, 0
        bl g_next
        cmpwi r3, 0
        beq s_done
        mr r30, r3
        lwz r0, 0x%(etype)X(r30)
        cmpwi r0, 3                     # rectangles
        bne s_loop
        lwz r29, 0x%(etag4)X(r30)
        lis r12, 0x%(ladder_hi)04X
        ori r12, r12, 0x%(ladder_lo)04X
        cmplw r29, r12
        bne s_spr
        mr r3, r30
        bl ladder
        b s_loop
s_spr:  lis r12, 0x%(spring_hi)04X
        ori r12, r12, 0x%(spring_lo)04X
        cmplw r29, r12
        bne s_wtr
        mr r3, r30
        mr r4, r31
        bl spring
        b s_loop
s_wtr:  lis r12, 0x%(water_hi)04X
        ori r12, r12, 0x%(water_lo)04X
        cmplw r29, r12
        bne s_more
        mr r3, r30
        bl water
        b s_loop
s_more: mr r3, r30                      # (2.7) conveyors, wind, barrel cannons, breaking / falling platforms
        mr r4, r31
        bl hz_rect
        b s_loop
s_done: stw r31, 0x10(r1)               # (2.7) then the general points: damage shapes that hurt / take hits
        li r0, 0x%(points)X
        stw r0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
s_pts:  addi r3, r1, 0x10
        li r4, 0
        li r5, 0
        bl g_next
        cmpwi r3, 0
        beq s_end
        lwz r0, 0x%(etype)X(r3)
        cmpwi r0, 4
        bne s_pts
        mr r4, r31
        bl hz_point
        b s_pts
s_end:  lwz r3, 0x20(r1)
        mr r30, r31
        lmw r29, 0x34(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
s_out:  lmw r26, 0x240(r1)              # the displaced word
        b 0x%(sback)08X

area:                                   # (rectangle element, data): the event area every ladder / spring gets
        lfs f0, 0x%(ev)X(r3)            # the width: right - left
        lfs f12, 0x%(ev4)X(r3)
        fsubs f12, f12, f0
        stfs f12, 8(r4)
        lfs f0, 0x%(ev8)X(r3)          # the height: top - bottom
        lfs f12, 0x%(ev12)X(r3)
        fsubs f12, f12, f0
        stfs f12, 0xC(r4)
        li r0, 0
        stw r0, 0(r4)
        stw r0, 4(r4)
        stw r0, 0x10(r4)
        stw r0, 0x14(r4)
        stw r0, 0x20(r4)
        stw r0, 0x24(r4)
        lis r0, 0x5000
        stw r0, 0x18(r4)
        stw r0, 0x28(r4)
        li r0, -1
        stw r0, 0x1C(r4)
        blr

place:                                  # (rectangle element, &pos, r5 1: its centre, 0: its bottom centre)
        lis r0, 0x3F00                  # 0.5
        stw r0, 0(r4)
        lfs f13, 0(r4)
        lfs f0, 0x%(ev)X(r3)
        lfs f12, 0x%(ev4)X(r3)
        fadds f0, f0, f12
        fmuls f0, f0, f13
        stfs f0, 0(r4)
        lfs f0, 0x%(ev8)X(r3)
        cmpwi r5, 0
        beq p_y
        lfs f12, 0x%(ev12)X(r3)
        fadds f0, f0, f12
        fmuls f0, f0, f13
p_y:    stfs f0, 4(r4)
        li r0, 0
        stw r0, 8(r4)
        blr

ladder:                                 # (rectangle element): GconEventLadder as Angeland / 75m make theirs
        stwu r1, -0x70(r1)
        mflr r0
        stw r0, 0x74(r1)
        stmw r30, 0x68(r1)
        mr r31, r3
        addi r4, r1, 0x10
        bl area
        mr r3, r31
        addi r4, r1, 0x50
        li r5, 0
        bl place
        li r3, 0
        li r4, 0
        li r5, 0
        %(ladder)s
        mr. r30, r3
        beq l_out
        lwz r12, 0x30(r30)              # its data (vtable +0x94, 0x02A87E0C)
        lwz r12, 0x%(vdata)X(r12)
        mtctr r12
        mr r3, r30
        addi r4, r1, 0x10
        bctrl
        mr r3, r30
        addi r4, r1, 0x50
        li r5, 0
        li r6, 0
        %(place_ladder)s
        mr r3, r30
        bl 0x%(act)08X
        mr r3, r30
        li r4, 0
        bl 0x%(start)08X
l_out:  lmw r30, 0x68(r1)
        lwz r0, 0x74(r1)
        mtlr r0
        addi r1, r1, 0x70
        blr

spring:                                 # (rectangle element, stage): GconEventSpring as Flat Zone X / Windy Hill make theirs
        stwu r1, -0x80(r1)
        mflr r0
        stw r0, 0x84(r1)
        stmw r29, 0x74(r1)
        mr r31, r3
        mr r29, r4
        addi r4, r1, 0x10
        bl area
        mr r3, r31
        addi r4, r1, 0x50
        li r5, 1
        bl place
        li r3, 0
        li r4, 0
        li r5, 0
        li r6, 0
        li r7, 0
        %(spring)s
        mr. r30, r3
        beq sp_out
        lwz r12, 0x30(r30)              # its data (vtable +0x94, 0x0312BB48), the size given (r5 1)
        lwz r12, 0x%(vdata)X(r12)
        mtctr r12
        mr r3, r30
        addi r4, r1, 0x10
        li r5, 1
        bctrl
        li r0, 0                        # f1 0.0 (Flat Zone X's)
        stw r0, 0x40(r1)
        lfs f1, 0x40(r1)
        mr r3, r30
        addi r4, r1, 0x50
        li r5, 0
        %(place_spring)s
        stw r29, 0x60(r1)               # its power: a general point with the same tag (x)
        li r0, 0x%(points)X
        stw r0, 0x64(r1)
        li r0, 0
        stw r0, 0x68(r1)
        stw r0, 0x6C(r1)
        addi r3, r1, 0x60
        lwz r4, 0x%(etag4)X(r31)
        lwz r5, 0x%(etag8)X(r31)
        bl g_next
        cmpwi r3, 0
        beq sp_go
        lfs f0, 0x%(ev)X(r3)
        stfs f0, 0x%(power)X(r30)
sp_go:  mr r3, r30
        li r4, 0
        bl lg_rs30                      # (2.10) kept for the logic, then started
sp_out: lmw r29, 0x74(r1)
        lwz r0, 0x84(r1)
        mtlr r0
        addi r1, r1, 0x80
        blr

water:                                  # (rectangle element): a GconArea with water data, as Delfino Plaza's
        stwu r1, -0x50(r1)
        mflr r0
        stw r0, 0x54(r1)
        stmw r30, 0x48(r1)
        mr r31, r3
        addi r4, r1, 0x10
        li r5, 1
        bl place                        # its centre: x, y (z 0)
        lfs f0, 0x%(ev)X(r31)           # its size
        lfs f12, 0x%(ev4)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x18(r1)
        lfs f0, 0x%(ev8)X(r31)
        lfs f12, 0x%(ev12)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x1C(r1)
        li r0, 1
        sth r0, 0x20(r1)                # water on
        li r0, 0
        sth r0, 0x22(r1)
        stw r0, 0x24(r1)
        stw r0, 0x28(r1)
        li r0, 1
        stb r0, 0x2C(r1)
        li r0, 0
        stb r0, 0x2D(r1)
        sth r0, 0x2E(r1)
        li r3, 0
        li r4, 0
        li r5, 0
        %(area)s
        mr. r30, r3
        beq w_out
        addi r4, r1, 0x10
        li r5, 0
        %(water)s
        lwz r12, 0x30(r30)              # its position (vtable +0x8C, 0x03128808)
        lwz r12, 0x%(vapply)X(r12)
        mtctr r12
        mr r3, r30
        bctrl
        mr r3, r30
        li r4, 0
        bl lg_rs30                      # (2.10) kept for the logic, then started
w_out:  lmw r30, 0x48(r1)
        lwz r0, 0x54(r1)
        mtlr r0
        addi r1, r1, 0x50
        blr
''' % d + HZ.SOURCE % d + AN.SOURCE % d, EX.SOURCE % d, LG.SOURCE % d)


def _pad(first, extras, logic):
    """(2.9) 2.6 - 2.8's code, `.word 0` up to EXTRAS_AT (not written: build() leaves them out), then 2.9's, in one
    assembly (their labels shared); (2.10) then `.word 0` up to LOGIC_AT and 2.10's logic interpreter"""
    from ppcasm import Asm as _A
    a = _A(0)
    a.asm(first)
    n = len(a.items)
    assert 4 * n <= EXTRAS_AT, "2.8's code past 0x%X" % EXTRAS_AT
    a.asm('\n        .word 0' * (EXTRAS_AT // 4 - n) + '\n' + extras)
    m = len(a.items)
    assert 4 * m <= LOGIC_AT, "2.9's code past 0x%X" % LOGIC_AT
    return (first + '\npad_from:' + '\n        .word 0' * (EXTRAS_AT // 4 - n) + '\nextras:\n' + extras +
            '\npad2_from:' + '\n        .word 0' * (LOGIC_AT // 4 - m) + '\nlogic:\n' + logic)


def check(read):
    """the hooked words are the game's"""
    for a, t in ORIGINAL + ORIGINAL_29:
        if read(a) != one(a, t):
            raise AssertionError('stage gimmicks: 0x%08X is 0x%08X, expected 0x%08X (%s)' % (a, read(a), one(a, t), t))


def build(read, stages, cave, limit):
    """({address: word}, info) for the registry's stage clones (none: nothing); read(addr) -> the view's word"""
    if not stages:
        return {}, {'labels': {}}
    check(read)
    a = Asm(cave)
    a.asm(source(2 * len(stages)))
    cw = a.words()
    assert cave + 4 * len(cw) <= limit, 'stage gimmicks part full (%d bytes)' % (4 * len(cw))
    p0, p1 = (a.labels['pad_from'] - cave) // 4, (a.labels['extras'] - cave) // 4
    q0, q1 = (a.labels['pad2_from'] - cave) // 4, (a.labels['logic'] - cave) // 4    # (2.10)
    words = {cave + 4 * i: w for i, w in enumerate(cw) if not (p0 <= i < p1 or q0 <= i < q1)}
    words[FLOOR_HOOK] = one(FLOOR_HOOK, 'b 0x%08X' % a.labels['floor'])
    words[SETUP_HOOK] = one(SETUP_HOOK, 'b 0x%08X' % a.labels['setup'])
    words[UPDATE_HOOK] = one(UPDATE_HOOK, 'b 0x%08X' % a.labels['tick'])            # (2.7) the hazards each frame
    words[TD_HOOK] = one(TD_HOOK, 'b 0x%08X' % a.labels['teardown'])                # (2.9) the tornado deleted
    from . import stage_extras_asm as EX
    for h, _t, lab in EX.FK:                                                         # (2.9) the fighter's tornado
        words[h] = one(h, 'b 0x%08X' % a.labels[lab])
    return words, {'labels': dict(a.labels), 'kinds': (FIRST_KIND, FIRST_KIND + 2 * len(stages))}


def size_for(reg):
    return SIZE if (reg or {}).get('stages') else 0
