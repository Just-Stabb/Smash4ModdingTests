# ASBR's Stands, read from the Switch code

What ASBR (Switch, the user's own exefs `main`) does with a Stand, read from its ARM64 code as data (nothing in it is
run), for building Yuya Fungami and Highway Star faithfully. Companion to docs/yuya-moveset-plan.md ("How ASBR does
its Stand"), which read the same commands from the move data alone.

- Image: the decompressed `main` (text 0x0-0xAAEE20, rodata 0xAAF000, data 0x13B1000). Addresses below are image
  offsets. Data pointers are zero in the file until the RELATIVE relocations are applied.
- Tool: `tools/asbr_switch_re.py` (strings, ADRP+ADD/LDR references, callers, data pointers through the
  relocations, PLT symbol names, disassembly with capstone). The binary and any dumps stay out of the repository.
- Confidence: **read** = the instructions were followed; **inferred** = read as far as the evidence goes, with the
  meaning taken from names, call order or data; **open** = not traced.

## How the move data reaches the code

- **Dispatcher** (read): the motion-event loop around 0x406C0-0x40804 walks an entry's 0xC8-byte commands. For each
  one it reads the opcode (u16 at +0x34) and indexes a table of `{member-function pointer, adjust, ME_ name}` (stride
  0x18) at data 0x13B6498 (reached through the GOT word 0x151D178). Every opcode is a C++ virtual call on the object
  playing the motion (the player for Yuya's PRM, the Stand for Highway Star's); only 8/9 (BRAKE) go to a plain
  function. Handler arguments: `x1` = the command, `x2` = the next command.
- **Vtable slots** (read): opcode 0x36 ENTRY_SKILL_ANY = slot 0x400; DMGHIT_ON..RESET_OFFSET (0x5B-0x60) = slots
  0x528-0x550; STAND_DRAW_ON..BODYHIT_SEPARATE_OFF (0x8F-0xA0) = slots 0x6C8-0x750 (slot = 0x6C8 + 8 x (op - 0x8F)).
- **Classes** (read): Yuya's player class vptr 0x13FA4F8 (set at 0xDBA40 in its constructor, built on a "player with Stand" base,
  vptr 0x149F570, constructor 0x2A440C, the class `ccPlayer_StandStyle` by its name string at 0x2A9E38: inferred).
  Highway Star: vptr 0x13FBDF0 (constructor 0xDD81C), built on `ccCharacter_Stand` (vptr 0x13BC348, constructor
  0x64390); Highway Star overrides only 9 slots of it, so he is almost entirely the generic Stand.
- **Links** (read): the player holds its Stand at **player+0x25ED0**; the Stand holds its owner at **stand+0x25ED0**.

### Fields used below

| Field | Meaning | Evidence |
|---|---|---|
| player+0x25EDC | **Stand out** (the Stand mode flag) | set by the summon 0x2AA4D8, cleared by the dismiss 0x2AA5B8; player slot 0x1830 (0x2AA948) returns it; the toggle reads it to pick IN or OUT (read) |
| player+0x25EE0 | **Stand Rush active** | set by player slot 0x1878 (0x2AA7BC), cleared with +0x25EDC by slot 0x1880 (0x2AA938) (read; name inferred) |
| player+0x25EE4 | Stand-out **saved** across a damage action | slot 0x1898 (0x2A64BC) copies +0x25EDC into it; slot 0x1890 (0x2A65A0) restores from it (read) |
| player+0x263F4 | BODYHIT separate | see question 4 |
| stand+0x25F10 / +0x25F40 | current / pending Stand state name | read |
| stand+0x25F80 | MOT_FOLLOW (play the owner's motions) | read |
| stand+0x25F84 | FOLLOW (placed at the owner + offset every frame) | read |
| stand+0x25F88 | linked to the owner (Appear / Disappear go through the owner) | constructor sets 1 (read) |
| stand+0x25F8C | go-back start position; +0x25F98 / +0x25F9C go-back total / remaining frames (+0x25FA0 as float) | read |
| stand+0x25FA8 | ACTION flag | read |
| stand+0x25FAC / +0x25FE4 | STAND_MODE offset (live / default), 0x38 bytes each | read |
| stand+0x2601C / +0x26054 | NO_STAND_MODE offset (live / default) | read |
| stand+0x260D4 | "vanished, come back when possible" | set by stand slot 0x1870 (read; meaning inferred) |

### The Stand's states

A string-keyed state machine (`ccStateManager`, stand+0x25ED8; request 0x6DB54, immediate change 0x6DADC). Names are
global strings built at 0x641E0-0x64368: **NoDisp, In, Out, Nut, Dmg, Atk, SpecialMove, GoBack, None**. Each state
is a pair of Stand vtable slots registered at 0x64538 on (enter / update): NoDisp 0x18D0 / 0x1910 (Highway Star
overrides the update: 0xDD8F4), In 0x18D8 / 0x1918, Out 0x18E0 / 0x1920, Nut 0x18E8 / 0x18C8, Dmg 0x18F0 / 0x1928,
Atk 0x18F8 / 0x1930, GoBack 0x1900 / 0x1938, SpecialMove 0x1908 / 0x1940 (read).

## 1. Hits on Highway Star

- **The user takes them** (read, with the last step inferred). The Stand registers its damage spheres in 0x65F68
  (slot 0x17D0): the group at stand+0x3C0 is created by 0x664A4 with its **owner = stand+0x25ED0, the player**
  (0x660D4 `ldr x1, [owner field]`; the group keeps the owner at +0x10, 0x664F4). Its attack spheres (+0x308,
  `characterStand::m_attackHitSphere`) are owned by the Stand itself, and the player's own damage spheres
  (`player::m_damageHitSphere`, 0x269D94) by the player. So a hit on a Stand damage sphere is a hit on Yuya: his
  damage, hitstun and knockback, once. That the collision code charges the group's owner is the inference; the
  hit-resolution path itself was not followed.
- **Scaling: none found.** The registration passes no rate (owner, sphere count and collision flags only); the hit
  path itself was not followed, so a rate applied there cannot be ruled out. A guard-only rate exists
  (`damageRateInGuardStand`), not traced. Treat as unscaled.
- **The Stand's own hit reaction** (read): when the player is hit, player slot 0x1650 (0x2A5D04, reached from Yuya's
  override 0xDCC30) runs, for a linked Stand: it ends Stand Rush if active (slot 0x1880), ends a SpecialMove state,
  turns follow back on, then, if the Stand is out, has the Stand play a damage motion chosen from the player's damage
  record (Stand slot 0x11C8, 0x2A5F38) and switches it at once to **Dmg** (0x2A5F74); else it sends it to NoDisp.
  Highway Star's DMG_S_* entries (4hws01) then begin with STAND_DISAPPEARANCE (1, 0), which for a linked Stand goes to
  the owner (0x6D130 -> player slot 0x1818): the Stand vanishes and Stand-out is cleared. So the DMG_S_* entry is
  started, but the Stand is hidden on its first frame: **in practice any hit while he is out makes him vanish**
  (inferred from the data + code; that the entry's Start commands run on that frame is not traced).

## 2. Disappearance and return

- **STAND_DISAPPEARANCE**, player side (0x2AA0D8): args +0x38 (`> 0`: with effect / now) and +0x3C (keep). Yuya's data
  always has +0x3C = 0, which calls player slot 0x1818 (0x2AA698): **Stand-out = 0**, clears the Stand's come-back
  flag, then the Stand's Disappear (0x6A9EC): with arg 1, two Stand slots (0x18B8, 0x1890), hide the model (slot 0xEA8)
  and switch to **NoDisp** at once. With +0x3C != 0 it would go through slot 0x1828 -> Stand 0x1820: hide and set
  the come-back flag instead, keeping Stand-out. (read)
- **Hurtbox:** Disappear does not switch spheres itself (read: no DMGHIT call in 0x6A9EC); the Stand's spheres are
  off in its idle anyway (the PRM switches them per move).
- **Follow while hidden:** Disappear leaves the follow flags alone, so the placement (0x692A8) keeps him on his
  offset while hidden wherever it is called (inferred; not every caller traced).
- **Return** (read): Stand characters' damage actions save and restore it. On entering one (action slot 0x18, e.g.
  0x29AD64) the player's slot 0x1898 (0x2A64BC) copies Stand-out into +0x25EE4 and resets the NO_STAND_MODE offset;
  on leaving it (action slot 0x20: 0x29ADB0, 0x29A904) slot 0x1890 (0x2A65A0) runs: if the saved flag is set and the
  Stand is not out, **Appear(1)** (player slot 0x1810: Stand-out = 1, the Stand redrawn, placed by the owner and
  switched NoDisp -> Nut, 0x6A7B0); if not, the Stand is hidden. Follow is turned back on either way. 0x29ADB0 skips
  this when the next action is id 0x7D. The action classes holding these slots (vtables 0x1412918, 0x142B6C8,
  0x149D2A8, 0x1412790, 0x144E2D0, 0x145B140, 0x149D120) lie in the code of `ccPlAct_Dmg_Blown_Spin_Stand` /
  `ccPlAct_Dmg_DownLand_Stand` (0x2998F8, 0x299DC8), so they are the Stand characters' damage and knockdown actions
  (inferred: the class names could not be tied to the vtables).
- **So:** the Stand vanishes on the hit, Stand mode is off while Yuya is in his damage actions, and when he leaves
  them (can act again) the Stand reappears with Stand mode back on, **if it was on when the damage action began**.
  Open: whether Stand-out is already cleared by the time the save runs (the hit handler of question 1 runs first; if
  the Stand's DMG_S Start command clears it before the action is entered, the restore would see "off"). A hit during
  Stand Rush clears Stand-out in the hit handler itself (slot 0x1880), so Stand Rush ends with the Stand put away
  (inferred).
- **STAND_APPEARANCE** (0x2AA08C): the mirror: +0x3C = 0 -> slot 0x1810 (Appear), else slot 0x1820 -> Stand 0x1818
  (comes back only if its come-back flag is set, playing motion 0x217 = summon when asked, else 0x33, then Nut).

## 3. Following

- **STAND_FOLLOW_ON / OFF** (Stand 0x6CBE0 / 0x6CBF8): stand+0x25F84 = 1 / 0. **On the player they do nothing**
  (0x3050E4.., `return 1`); every use is in Highway Star's PRM. (read)
- **STAND_MOT_FOLLOW_ON / OFF** (0x6CC0C / 0x6CC24): stand+0x25F80. While set (and linked), the Stand forwards the
  owner's motion calls (Stand slots 0x1840 / 0x1848 -> its slots 0x200 / 0x208, "play motion by id"): Highway Star
  plays his entry of the same id as Yuya. Default on (base constructor, 0x643FC). (read)
- **Placement** (0x692A8, read): each frame, if linked, follow on and not in Stand Rush (owner+0x25EE0 = 0), the
  Stand is put at the **target** (slot 0x1858 = 0x69570) and turned to the owner's facing (copied from owner+0x100).
  **No easing while following: it snaps** to the target every frame. The target is the owner's position plus the
  live offset of the mode: STAND_MODE (+0x25FAC) while Stand-out, else NO_STAND_MODE (+0x2601C) (0x69820). The
  offset's first value scales the owner's facing vector, its second a vector at 90 degrees to it (pi/2 rotation,
  0x6973C), its third is added to the position's third axis (inferred: forward, sideways, up). Its fourth value is
  written to the Stand's +0x770 every frame (0x3F560) (meaning open: probably a scale).
- **STAND_GOBACK** (0x6D194, read): arg +0x38 = frames (anm frames at 30 fps; converted to game frames with the
  game's frame rate byte, i.e. x2 at 60 fps: inferred) into total / remaining, then the **GoBack** state. On its first
  frame the start position is saved (0x69504); each frame, remaining counts down and the Stand is put at
  `lerp(target, start, f)` with **f = (remaining / total)^3.32** (powf at 0x6935C; the exponent is the float
  0x40547CCC): a strong ease-out, fast at first and settling onto the target (the lerp's argument order is inferred).
  Yuya's data uses 5, 6, 7 and 9 anm frames.
- **STAND_RESET_POS** (player 0x2AA1C8 -> 0x693E8(stand, 1); Stand 0x6D628): zero the go-back counters and place
  him on the target at once. (read)
- **STAND_OFFSET_SET** (0x6D290, read): the command's name (+0x08) must be `STAND_MODE` or `NO_STAND_MODE` (else
  ignored). +0x38 / +0x3C / +0x40 = the offset (ints, used as floats), +0x4C = the fourth value (float; **negative
  means 1.1**), +0x48 = frames to reach it (`<= 0`: at once; else the struct keeps from / to / frames for a blend:
  the blend's curve is open). On the player it is forwarded to the Stand (0x2AA168). **STAND_OFFSET_RESET**
  (0x6D450) restores the live offset from the default copy (+0x25FE4 / +0x26054), with +0x48 frames as above.
- **The presets' values are in code, not data** (read): Highway Star's constructor (0xDD828-0xDD8A8) writes
  **STAND_MODE = (40, 50, 10), fourth value 1.1, no blend** into both the default and the live STAND_MODE offset. The
  generic constructor (0x64390) sets up NO_STAND_MODE (+0x2601C), whose values were not read (open). Player slot
  0x1898 also copies the NO_STAND_MODE default back into the live one at each damage action.

## 4. STAND_BODYHIT_SEPARATE_ON / OFF

- Both the player (0x2AA1F4 / 0x2AA20C) and the Stand (0x6D6A0 / 0x6D6C8, forwarding to the owner) set
  **player+0x263F4** = 1 / 0. The generic Stand code also sets it when a Stand special move starts (0x5CBC0) and
  clears it on leaving that state (0x5CB78, 0x5F4C0). (read)
- It is read only through player slot 0x17E8 (0x9CB3C), called from 14 places (0x69CB4 and 0x6BEA8 in the Stand's
  code among them) not followed. "Bodyhit" is ASBR's body collision (the ME_BODHIT_* commands), i.e. the pushbox;
  "separate" is read as letting the Stand's body collide on its own instead of as part of Yuya's (inferred; open).

## 5. ATTACK_START / END, ACTION_ON / OFF, DRAW_ON / OFF

- **STAND_ATTACK_START** (0x6CC38): requests the **Atk** state; if the Stand was in SpecialMove, ends that first
  (stand slot 0x17F8). **STAND_ATTACK_END** (0x6CDCC): unless the Stand is (or is going) in Dmg, SpecialMove or
  NoDisp, returns it to idle (slot 0x1878, 0x6DD08: **Nut** if Stand-out and not Stand Rush, else NoDisp). No-ops
  on the player. (read)
- **STAND_ACTION_ON / OFF** (player 0x2AA11C / 0x2AA144, Stand 0x6D264 / 0x6D27C): stand+0x25FA8 = 1 / 0, read back
  by Stand slot 0x1800 (0x6AE74) and player slot 0x18A8 (0x2A6684). Default 1; cleared when a Stand special move
  starts, set when it ends (0x6AC8C / 0x6AD08). Meaning: probably "the Stand may act on its own" (inferred, open).
- **STAND_DRAW_ON / OFF** (player 0x2AA034 / 0x2AA060 forward to the Stand; Stand 0x6CBA0 / 0x6CBC0): the generic
  character show / hide (slots 0xEA0 = 0x272864, 0xEA8 = 0x2728B8): **model visibility only**, no state, follow or
  hurtbox change. (read)

## 6. Stand Rush

- **Mode flags** (read): player slot 0x1878 (0x2AA7BC) starts it: player+0x25EE0 = 1, the Stand's follow and
  motion-follow off, a camera / parameter block (+0x84C) set, and the Stand Rush effect spawned on Yuya at
  `trall` / `spine1` (0x44D18, effect id 0x36 = `ecmn_stand_rush00`, in the effect group "DEF"; see
  docs/asbr-stand-effects.md). Slot 0x1880 (0x2AA938) ends it by zeroing +0x25EDC **and** +0x25EE0. While it is on, the Stand is not
  placed by follow (0x692A8) and several player checks refuse (e.g. 0x2A7610).
- **Being hit** (read): the hit handler (question 1) calls slot 0x1880 first: **Stand Rush ends, Stand-out is
  cleared**, then the Stand goes to Dmg (and vanishes) or NoDisp.
- **Inputs and timing are data**, read by name from each move's action parameters (0x399090 looks a name up in a
  data node): `standRushReserveTimeCount` (0x62B5C, default 3.0), `disbaleStandRush` (0x62C34 -> action +0x3D4),
  `StandRushForcedActID` (0x62714 -> +0x40C), `StandRushDelayActID` (0x62734), `connectStandRushActID` (0x613C8),
  `touchStandRushActID` (0x63AF0), in the `ccPlAct_SPMD_*_Stand` action commands (0x61748-0x63758). Their values
  live in the character's action data files, not in `main` (open: that file is not decoded). The rush's own action is
  `ccPlAct_StandRush_Start` (name at 0x2A1D38; `PL_ACT_STANDRUSH_START` at 0x2742B8).

## 7. The Stand toggle

- The toggle action (constructor 0x2A1E4C, owner at +0x358; inferred to be `ccPlAct_Style_Stand`, whose name is
  registered beside it at 0x2A2238): on entry (0x2A1E84), if Stand-out, it plays motion **0x218** and calls the
  dismiss (slot 0x1808: Stand-out = 0, the Stand to Out); else motion **0x217** and the summon (slot 0x1800:
  Stand-out = 1, the Stand to In, a `SCM_STAND_ON` message). 0x217 / 0x218 are `PL_ANM_STY_S_IN` / `_OUT` (inferred:
  0x217 is also the Stand's summon motion in 0x6A650). Its update (0x2A1F28) ends the action when the motion ends.
  (read)
- **Startup and end lag = the STY_S_IN / STY_S_OUT entries** (their length, speed changes and cancel masks in the
  PRM); no cooldown or extra timer in this action. The Stand appears on the IN entry's STAND_DRAW_ON (Yuya: frame 1)
  and goes when OUT's STAND_DRAW_OFF fires (Highway Star: End).
- **What blocks it** (0x2A1F88, read): it can run only while player+0x70C is non-zero and player slot 0x1888 returns
  0 (Yuya: 0x813E8). What +0x70C means (grounded, free to act ...) was not traced: whether it works in the air or in
  hitstun is **open**; the action table (which states may start it) is in the action data. A quick variant exists
  (`ccPlAct_Quick_Stand_On`, `quickStandOnCoolTimeCount`), not traced.

## 8. DMGHIT_SET_SIZE / SET_OFFSET: the command layout

Generic player handlers (Highway Star uses the same, overriding only DMGHIT_OFF with 0x6B88C), read:

| Opcode | Handler | Reads |
|---|---|---|
| 0x5B DMGHIT_ON | 0x3046DC | name at +0x08; enables (slot 0x140) |
| 0x5C DMGHIT_OFF | 0x30474C | name at +0x08 |
| 0x5D DMGHIT_SET_SIZE | 0x3047B4 -> 0x3E2B4 | name +0x08; **a = s32 +0x38, b = s32 +0x3C, c = s32 +0x40 (c < 1 -> c = a)**, as floats; the sphere's size is set to **(a, c, b)** (0x7B158 -> 0x8152AC) |
| 0x5E DMGHIT_RESET_SIZE | 0x304858 | name +0x08 (slot 0x148) |
| 0x5F DMGHIT_SET_OFFSET | 0x3048C8 -> 0x3E7DC | name +0x08; **x = s32 +0x38, y = s32 +0x3C, z = s32 +0x40**, as floats |
| 0x60 DMGHIT_RESET_OFFSET | 0x304960 -> 0x3EA5C | name +0x08 |

- The name picks which of the character's three damage spheres (the three names stored in its character data at
  +0xA8, +0xD0, +0xF8, reached through slot 0x78; for Highway Star presumably `trall`, `neck`, `spine`, the names his
  PRM uses) is changed; **an empty name changes all three**
  (0x3E2F8-0x3E424). (read)
- The size goes to an OBB group element (`ccHitObbGroup`): the three values are its extents along the sphere's
  axes (inferred: which axis is which, and half or full size, are open; the attack boxes' +0x38 is a half-length,
  see tools/asbr_prm.py).

## Still open

- The hit-resolution path that charges the group owner (question 1's last step).
- Whether Stand-out is cleared before the damage action saves it (question 2's timing).
- The NO_STAND_MODE preset values, the offset blend curve, the meaning of the offset's fourth value (+0x770).
- What reads the BODYHIT-separate flag (slot 0x17E8) and the ACTION flag.
- The toggle's block condition (+0x70C) and the Stand Rush parameter values (action data files).
