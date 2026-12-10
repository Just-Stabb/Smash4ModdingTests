# The room: hosting / joining on the local Smash menus (design, 2026-12-09)

**The user's decision (2026-12-09).** Design (c) of `docs/online-menus-research.md`, with With Friends' rules and no console
online files ever. Our own room runs on top of the local Smash mode menus:
- the room's creator sets the first match's rules; after that, the last-placed player sets the next match's rules;
- every player picks their own fighter, costume, name (with its control settings) and custom set, on their own screen;
- each player picks a stage, and the stage is drawn from the players' picks with a shared seed;
- each player sees the others' picks and ready states;
- when everyone has confirmed, the match starts on both sides (through 0145's hold and the frame-0 barrier);
- after the match everyone goes back to the room's character select;
- 2 players first, built so that 4 can come later.

Also required (the user, 2026-12-09): **on the results screen after a netplay match, each player confirms only for
themselves, never for the opponent.** This is the first piece, **Rres**. It doesn't depend on the room and goes into the friend
test kit first.

This is research and design only; no Cemu patch is in this commit.

**Sources.**
- The vanilla executable `cross_f_v288.rpx`, disassembled here (capstone, our scratch tools), and the modpack's executable
  `be400445_got_hit.rpx`, compared word for word at every address this document relies on (see "Checked against the modpack's
  executable").
- Our own notes: `docs/online-menus-research.md`, `docs/rollback-phase3.md`, `cemu/README.md` (0004, 0125 - 0127, 0145),
  `docs/stage-expansion.md`, `docs/minecraft-world.md` (the pad manager), `docs/new-fighter-slot.md`.
- Cemu at our base `29f2f1f` (read-only): `src/Cafe/HW/Latte/Core/LatteOverlay.cpp`, `LatteRenderTarget.cpp`.

No game run was made. Every "confirmed" below means confirmed in the code, statically. Confidence is high, medium or low.
Each item says what still needs the game, and the cheapest probe.

Conventions:
- An address is the executable's (code `0x02xxxxxx` - `0x04xxxxxx`, data `0x10xxxxxx`).
- A function is named by its first instruction.
- `X+0x10` is a byte offset into the object or record X.
- The game's static singletons are lazy getters. Each takes `r3 = 0x104D162C` and ignores it, and returns a fixed address in the
  static block at `0x10470D00`, so the addresses below are fixed for the whole run.

## 1. The game side

### 1.1 The objects (all static)

| name here | address | getter | size | what (confidence) |
|---|---|---|---|---|
| BATTLE | `0x10470D00` | `0x02FFFB4C` | | the battle singleton's static block (high) |
| SETTINGS | `0x10470D30` | `0x02FFFF4C` | `0x23C` | the match settings: rules, stage switches, item switches, the seed (high) |
| STAGESET | `0x10470F6C` | `0x0300034C` | | the stage settings; `+0x1810` (`0x1047277C`) the battle's stage id, `+0x1918` / `+0x1919` its form bytes (medium) |
| PLAYERINFO | `0x10472888` | `0x0300074C` | 8 x `0x3A0` | the 8 player slots of the match (a 9th entry at `0x10474588`); the battle and the results screen read these (high) |
| RESULT | `0x10475A18` | `0x0300134C` | | the match's results: per-slot records at `+0x28 + slot x 0x24CC` (medium) |
| MODE | `0x10488240` | `0x0300174C` | | the menu mode block: `+0x68` the menu mode (`0x31` Smash, `0x32` 8-Player Smash), `+0xB58 + slot x 0xC` the per-slot pad entries (`0x10488D98`) (high) |
| MENUSAVE | `0x1048BDCC` | `0x0300266C` | | the menus' set-up block (save-backed); `0x02868080(MENUSAVE)` returns **D** (high) |
| D | `0x1048BDCC` offline | `0x02868080` | `0x490` | the character select's and rules' state. Online (With Friends) it is a synced copy at `0x104FC094` (high) |

The research doc called the PLAYERINFO block "8 player slots of 0x1D00 bytes". That is the whole block: 8 x `0x3A0` = `0x1D00`.

### 1.2 The match set-up and the structures it fills

**The match set-up is not `0x02FF69AC`.** `0x02FF69A8` (the research doc's `0x02FF69AC` is its second instruction) is a method of
the battle object (`0x380` bytes, ctor `0x02FF0018`, vtable `0x1014E440` with its pointer at `+0x37C`). It copies SETTINGS
`+0xA8` (the seed, which the object holds at `+0x1E4`, from its SETTINGS copy at `+0x13C`) to `+0x24`, and seeds RNG instance 0
through `0x02D87E00`. By then PLAYERINFO, SETTINGS and the stage are all built, so it is too late to change players there (high).

The local Smash flow is **MeleeLocalSequenceScene**:
- factory `0x02A6CB60`, create `0x02A6CAE0`, ctor `0x021766F0`, `0xF4` bytes, vtable `0x10020DB0`;
- its state machine at `+0xA0`;
- update `0x02176C80`;
- the child scene's result read by `0x030CB3C8(scene + 0x8C)`.

| state | entered by (`0x02177468`'s cases) | results (update `0x02176C80`) |
|---|---|---|
| 1 character select | `0x02176FAC`: "CharacterSelectNormalScene" (ctor `0x0204681C`), or the 8-player one | read at `0x02176D0C`: 1 → leave; 2 (confirmed) → `0x02176C04`, then state 2; 3 (the Rules button, `0x02049DF0`) → state 6; 4 → state 7; 5 → state 8 |
| 2 | `0x02176FF0`: when `0x0301B858()` (the stage choice rule) says so, "StageSelectScene" (ctor `0x0223FC8C`); else a random / ordered pick on RNG instance 1, written by `0x0290D1DC` | read at `0x02176DBC`: 1 → back to state 1; 2 → state 3 |
| 3 | `0x0217721C`: `0x03014638(mode)`, then **`0x03014E28`** (the stage), then "MeleeScene" and "SystemIngameCallScene" | |
| 4 | MeleeUnlockSequenceScene (`0x021775D4`) | |
| 5 | `0x021773A8`, after the battle: `0x030087D0` (records), back to state 1 (`+0xE8 = 3`) | |
| 6 | RuleSequenceScene (ctor `0x021F0CDC`; `0x0217760C`: parameter 1, the name at `0x10020D20`) | its update `0x02176E64` pops back to state 1 (`+0xE8 = 2`) |
| 7 / 8 | CharaMakeSequenceScene (`0x02177638` / `0x02177644`) | |
| 9 | RuleViewRuleSpScene (`0x02177674`) | |
| 10 / 11 | SystemHandleErrorScene (`0x021776E8`) | |
| 12 | MeleeViewNfpTransitionScene (`0x02177710`) | |
| 13 | `0x02177748` (amiibo) | |

(0163 corrected this table: the states are `0x021774BC`'s case table, 0 - 13; it had state 2 and 3 merged and every later state one
higher, and the select's results 3 / 4 as leave / rules: 1 is the leave, 3 the rules.) |

Confidence: high for states 1 and 4 and their calls; medium for what states 2 and 3 split between them.

**`0x02176C04`, run once when the character select is confirmed (high).** This is the real match set-up:
1. It builds the rule object on the stack with `0x030144E4` and `0x0301347C`, from D `+0x458`.
2. `0x03013858(battle_mode, &rule)` builds SETTINGS. The battle mode, 5 (Smash) or 6 (8-Player), comes from `0x02176BB4`.
3. It calls `0x030133FC`.
4. It calls **`0x03014D3C(0)`**: for each slot 0 - 7, `0x0301491C(slot, &psel)` builds a PSEL record from D, then
   **`0x03012D34(slot, &psel)` builds PLAYERINFO[slot]**, then `0x03014584`.
5. It calls `0x03014C34`.

PLAYERINFO is built from D here and nowhere else in the local flow. The character select reads and writes D, never PLAYERINFO.
But PLAYERINFO outlives the battle and feeds the input manager ([0x102F7038]) (0161, run 99): its slot -> pad table (+0x2F4 + slot x 4,
written only by `0x030B96A8` at `0x030B96DC`) is built from PLAYERINFO `+2` / `+9` at the battle's start (`0x0290FEA0` -> `0x0290FEB0`),
in `0x0222E5B8` -> `0x0222E5C4` and by `0x030195F8` (`0x0301964C` -> `0x030196EC bl 0x030B976C`, which installs the slot's controls
too); the manager's update `0x030B9428` reads PLAYERINFO `+0x54` bit 31 and `+2` with it (`0x030B94D0` - `0x030B94F0`) and builds it
again from PLAYERINFO (`0x030B956C`); a slot's pad / controller are read from it by `0x030BA1F8` (23 callers) and `0x030B9A28` (high:
the words; which of them the select's cursor goes through: not pinned). A PLAYERINFO left in another layout after the battle (the
netplay match's merged one) leaves a select slot on another pad: 0161 puts PLAYERINFO `[0, 0x60)` and the manager's per-slot state back
with 0152's snapshot at the select's entry.
The stage is set later, at state 4, by `0x03014E28` from D `+0x470`.

**D, the character select's state (offline `0x1048BDCC`).** Per slot, `D + slot x 0x80`:
- `+0x00` - `+0x17` the PSEL head;
- `+0x18` - `+0x73` SEL (`0x5C` bytes), at `D + slot x 0x80 + 0x18`:

| SEL | what (confidence) |
|---|---|
| `+0x00` | handicap index (table `0x100B0258`: 0, 10, 20, 30, 40, 50, 60, 80, 100, 125, 150, 200, 300) (high) |
| `+0x01` | name index (→ MODE `0x02FFC8E4` → PLAYERINFO `+0x2E`) (high) |
| `+0x05` | team (table `0x100B0290`) (high) |
| `+0x06` | player type: 0 CPU, 1 none, 2 human, 3 amiibo; `0x100B028C` maps it to PLAYERINFO `+2` (high) |
| `+0x07` | UI character id, `0xFF` none (high) |
| `+0x08` | costume (high) |
| `+0x09` | **the slot's player-number key** (D slot `+0x21`; not a custom preset: corrected by 0152): the D init gives slot s the key s (`0x02867B30`); `0x02909BB4` reads MENUSAVE `+0x490` [key] → PSEL `+0x98` → PLAYERINFO `+3` (the player's number: HUD and results panel) and, free-for-all, PSEL `+0x9B` → PLAYERINFO `+0xC` (the colour); the game's record move `0x02C8F524` keeps each destination slot's key (`0x02C8F698` / `0x02C8F6DC`). A record copied into another slot must keep the slot's key (run 92) (high) |
| `+0x0C` - `+0x0F` | the four specials' variants (medium) |
| `+0x1A`, `+0x1C` (u16), `+0x1E` | equipment (medium) |
| `+0x20` | the Mii fighter's name (medium) |
| `+0x44` | name tag (→ PSEL `+0x5C`) (medium) |

The rest of D:

| D | what (confidence) |
|---|---|
| `+0x404` | a byte (low) |
| `+0x448 + slot x 2` | u16 → PSEL `+0x8C` (low) |
| `+0x458` | the rules, `0x18` bytes; `+0x45B` the rule type (high) |
| `+0x464` | the stage choice mode (1 / 3 / 6 ...: choose, random, ordered, loser's pick paths) (medium) |
| `+0x470` | the stage pick: `+1` the stage UI pick (compared with the random index at `0x030A9B54`), `+2` a flag, `+8` (s8) the form; `0x03019780` converts it to a stage id (medium) |
| `+0x478` | passed to `0x03014700` (low) |
| `+0x48C` | the seed source (→ rule `+0x1C` → SETTINGS `+0xA8`) (high) |
| MENUSAVE `+0x490` | the player-number table, 8 bytes (key → number; s → s from the D init `0x02867B48`, rewritten only online by `0x02868E0C` after `0x029094DC`) (high, 0152); the block `0x224` bytes from here is copied by `0x02869044` (medium) |

**PSEL** (`0x128` bytes, built by `0x0301491C(slot, &psel)`):
- `+0x74` = D `+0x458`;
- `+0x98` = `0x02909BB4(slot)`;
- `+0x9C` = **MODE `+0xB58 + slot x 0xC`, byte 0: the slot's pad index**;
- `+0x121` = that MODE entry's byte 1;
- `+0x124` = 1 (becomes PLAYERINFO `+0x54` bit 31, see 1.6); `+0x125` = 0;
- `+0xA0` the display name; `+0x127` = MODE `0x02FFC430`.

(high)

**PLAYERINFO[slot]** (`0x10472888 + slot x 0x3A0`, built by `0x03012D34`):

| offset | what (confidence) |
|---|---|
| `+0x00` | UI character id (high) |
| `+0x01` | fighter kind (`0x028E1F98` maps UI id → kind; -1 none) (high) |
| `+0x02` | player kind: 0 human, 1 CPU, 2 none (high) |
| `+0x03` | PSEL `+0x98` (the panel order on the results screen) (medium) |
| `+0x04`, `+0x0A` | the slot (high) |
| `+0x05` | team (high) |
| `+0x06`, `+0x08` | costume (high) |
| `+0x07` | PSEL `+0x122` (low) |
| `+0x09`, `+0x50` | **the pad index** (PSEL `+0x9C`); -1 for a CPU (PSEL `+0x125`) (high) |
| `+0x0C` | team colour (medium) |
| `+0x26` | PSEL `+0x121` (low) |
| `+0x2E` | the name index; copied into each fighter's set-up at `0x02FE4000` (in `0x02FE3F18`, which builds the fighters' entries from PLAYERINFO) (medium) |
| `+0x32` - `+0x36` | handicap (medium) |
| `+0x54` | bitfield; **bit 31 = PSEL `+0x124`**: on the results screen, "this player confirms here" (see 1.6) (high for the results screen's use) |
| `+0x65` | custom flag (medium) |
| `+0x66` | the character's display name, `0x40` bytes (high) |
| `+0xE8` | the player's name, `0x40` bytes: the name tag, else "MmelChara_45" / "MmelChara_47" plus a number (high) |
| `+0x168` | `0x60` bytes (low) |
| `+0x1C8` | `0x0309EFF8(slot)` (low) |
| `+0x1CA` / `+0x1CC` / `+0x1CE` | equipment (medium) |
| `+0x1D0` - `+0x1D3` | specials (medium) |
| `+0x1D4` - `+0x1D6` | `0xFF` by default (low) |
| `+0x1D8` - `+0x29C` | the custom stat floats: computed by `0x03012270` from `fighter_param_etc.bin`, or reset by `0x03012BE0` (medium) |
| `+0x2C0` | bit 31: an amiibo (high) |
| `+0x2CC` | the amiibo's name (medium) |

**SETTINGS** (`0x10470D30`, built by `0x03013858(battle_mode, &rule)`):

| offset | what (confidence) |
|---|---|
| `+0x00` | the mode's type word (0 for Smash) (medium) |
| `+0x08` | the rule type (rule `+0`) (high) |
| `+0x14` | the battle mode byte (5 Smash, 6 8-Player) and bitfields; bit 22 (`(+0x14 >> 22) & 1`, read by `0x02FFA5B0`) turns every results panel's pad off (low: what sets it) |
| `+0x5C` | = 8 (high) |
| `+0x5D` | = rule `+0x10` (high) |
| `+0x5E` | = `0x78` (high) |
| `+0x60` | the time in frames (minutes x `0xE10`) (high) |
| `+0x64` | the stock count (high) |
| `+0x6C` | the item frequency: copied from **this console's save** (save `+0xE4`, the Smash rules' item block: `0x030138B0` `bl 0x02FFB53C`, `0x03013A98` / `0x03013AA0`), so it differs between two PCs unless copied; an item spawner tests it before an RNG instance 0 draw (`0x02CC4854`). Run 98's desyncs; 0159 copies it with every other byte (high) |
| `+0x70` | the stage-switch bitset, 6 words (medium) |
| `+0x88` | the item-switch bitset, 6 words (`0x030135E0`) (medium) |
| `+0xA0` / `+0xA4` | floats, 1.0 (medium) |
| `+0xA8` | the seed: from rule `+0x1C` (D `+0x48C`), set again at `0x02832234`, `0x0285BD48`, `0x02C65CCC`, `0x031647FC` (high) |

For netplay the only per-side bytes are the seed's (`+0xA8` - `+0xAB`: netplay's own seed on both). Every other byte is a rule or
built from one, so 0159 makes the guest's SETTINGS the host's byte for byte but those, and the first frame's descriptor compares a
hash of `+0x00` - `+0xB3` (`rules=`, the item frequency named).

**The stage (state 4).**
1. `0x03014E28` reads D `+0x470` and converts it through `0x0301480C`.
2. It calls **`0x03014700(id, D[0x472], D[0x471], D[0x478])`**. In there:
   - `0x03014720`: `cmplwi r31, kinds; blt; li r25, 1; li r31, 0` turns a kind past the table into Battlefield. Vanilla's limit
     is `0x80`; the modpack's is `0x96` (its stage expansion, `docs/stage-expansion.md`). This is the one word that differs
     between the two executables in everything this document uses.
   - `0x64` is a custom stage.
   - `0x0315800C` sets STAGESET `+0x1810` (the stage id) and `+0x1918` / `+0x1919`.

(high for the call chain; medium for the arguments' meanings)

**With Friends for comparison.** MeleeFriendSequenceScene (ctor `0x021761A0`) builds PLAYERINFO from the synced D copy
(`0x104FC094`) with `0x03015844`, for each slot that takes part (`0x02909B18`), then the stage with the same `0x03014700`. So the
online mode fills the same structures from a D that the network wrote. Our room does the same with our own messages.

### 1.3 Where each piece of the set-up comes from

| what | the character select / menus keep it in | it reaches the match through |
|---|---|---|
| fighter, costume, player type, team, handicap | D slot SEL `+7`, `+8`, `+6`, `+5`, `+0` | `0x03012D34` → PLAYERINFO `+1`, `+6`, `+2`, `+5`, `+0x32` |
| pad | MODE `+0xB58 + slot x 0xC` byte 0 | PSEL `+0x9C` → PLAYERINFO `+9` / `+0x50` |
| name tag and its controls | SEL `+1` (an index into this console's save name list), SEL `+0x44` | PLAYERINFO `+0x2E` (index), `+0xE8` (text); the battle looks the controls up by the index (where: not found yet) |
| player number (HUD / results panel, the free-for-all colour) | SEL `+9` = D slot `+0x21`, the slot's key, through MENUSAVE `+0x490` (0152) | PLAYERINFO `+3`, `+0xC` |
| custom set | `+0xC` - `+0x1E` | PLAYERINFO `+0x1CA` - `+0x1D3`, `+0x1D8` - `+0x29C` (resolved floats) |
| rules | D `+0x458` (`0x18` bytes), MODE `+0x0A` (8 bytes) and `+0x12` (9 bytes) | the rule object (`0x0301347C`) → SETTINGS (`0x03013858`) |
| stage | the stage select scene (its pick at scene `+0x1A0`; `0xFE` may be random, low) → D `+0x470` | `0x03014E28` → `0x03014700` → STAGESET `+0x1810` |
| seeds | D `+0x48C` | SETTINGS `+0xA8` → battle object `+0x24` → RNG 0 (`0x02FF69A8`) |
| ready / confirm | the character select scene's own state; it ends with result 2 | MeleeLocal's state 1 read at `0x02176D0C` |

**The flow:** CSS (state 1) → stage select (states 2 / 3) → battle (state 4) → unlocks (5) → records (6) → CSS (state 1).
D survives the whole loop; PLAYERINFO and SETTINGS are rebuilt at each CSS confirm. So the room's character select after a
match is simply state 1 again, with every slot as it was - unless something wrote D or the pad entries for the match: 0148's copy
moved the guest's pad entries into the host's slots and the select found its pad in another slot (run 92: a new panel). 0152 puts
the select's own bytes back at state 1's entry (`0x0217750C`).

### 1.4 Filling the other player's slot from outside

**Where:** at the entry of `0x02176C04` (state 1, result 2: the local player confirmed), write the slots into D. Then the game's
own `0x03014D3C` builds PLAYERINFO from them, with every derived field (kind from the UI id, names, the custom stats from the same
gameplay files on both sides) made by the game itself (high).

**What, on both sides the same:**
- slot 0 = the host's player; slot 1 = the guest's player; slots 2 - 7 type 1 (none);
- each player's record is their own game's D slot (`0x80` bytes), sent verbatim, with these changed:
  - SEL `+1` (the name index) set to "no name" (it indexes the sender's own save);
  - SEL `+9` (the custom preset index) set to "default" (the same reason; R3 sends the resolved custom set);
- the pad entry MODE `+0xB58 + slot x 0xC`: byte 0 = the game's pad index for the pad that player's hello names.

The hello already makes both games read port 1's records on the host's pad and port 2's on the guest's, so the same pad index
must be in the same slot on both sides.

**Pad index mapping.** The pad manager's slots are listed at `0x1057581C` (`docs/minecraft-world.md`): 0 the GamePad, 1 a dummy,
2 - 8 Wii Remotes / Pro Controllers, 9 - 16 the GameCube adapter, 17 - 24 3DS / network. So 0127's `vpad0` → 0 and `kpadN` → 2 + N
(medium: needs a log line, see the probes).

**The other player's slot shown in the character select.** The character select keeps its own per-slot UI state and writes D. A
write under it might be overwritten, or not shown. So in R1 the other slot is only written at the confirm, and the player fills it
with anything (for example a CPU) so that the select's "ready to fight" banner appears; the write replaces it. Showing the remote's
pick live in the select is R4 (low: the select's internal slot state isn't mapped yet).

**Skipping the guest's stage select:** not needed. Each player picks a stage on their own screen (the room's rule), so both run
their own stage select. The draw is written into D `+0x470` before state 4's `0x03014E28` (R2). If a skip is ever wanted, D
`+0x464` set to a non-choose mode makes `0x0301B858` / `0x02176FF0` pick without the scene. The game's pick then runs on the
clock-seeded RNG instance 1, so its result must be overwritten too.

**Name, controls and custom set without touching the save.** PLAYERINFO `+0xE8` (the name text) and `+0x1CA` - `+0x29C` (the
equipment, specials and resolved custom stats) can be written after `0x03014D3C` returns, for the remote slot, from the sender's
own PLAYERINFO. Nothing goes into the save (MENUSAVE / D's name list), so a later save can't keep them (medium).

The controls are the open item. The battle receives only the name index (PLAYERINFO `+0x2E` → the fighter set-up `+0xC` at
`0x02FE4000`), and looks the layout up in this console's save name list. Until that lookup is found, **both slots must play with no
name (default controls) on both sides**. Otherwise the same raw pad record means different actions on the two sides: a desync that
today's descriptor doesn't name (see 3).

### 1.5 The results screen: who finished last, and back to the character select

**Last place.** The RESULT records (`0x10475A18 + 0x28 + slot x 0x24CC`) are read by the results screen's builder `0x02180C54`
(its slot loop `0x02181030` - `0x021819E0`, with PLAYERINFO and the RESULT record stepped together):
- record `+0x14` is the rank, 0-based; the panel shows rank + 1;
- `+8` is the team;
- in team battles (results `+0x172` == 1) the rank comes from RESULT `+0x12688 + team x 0x34 + 0x30`.

The last-placed human is the one with the largest rank (medium). The room reads it at the results screen (or at state 5), and
breaks ties with the shared seed.

**Back to the character select:** state 5 (`0x021773A8`) returns to state 1 by itself after the results. Nothing to do (high).

### 1.6 How the results screen waits (the Rres piece's ground)

MeleeViewResultScene (factory `0x02A6D12C`, ctor `0x021803EC`, `0x328` bytes, vtable `0x10022994`). Its set-up calls the panel
builder `0x02180C54` (from `0x021823F0`), then the pad list `0x02181DCC` (from `0x021823F8`).

**A panel per entrant:**
- panels at results `+0x158`, stride `0x384`, count at `+0x178` (`0x02FFD69C`: the entries whose kind isn't "none");
- each panel's state handler at `+0x378` (called with the panel index by the per-frame loop at `0x02187324`);
- its state at `+0x34C`; the frames in that state at `+0x348`;
- its pad at `+0x344`; its pad reader at `+0x340`.

**Who must confirm (all high, read in the code):**
1. The builder writes, at `0x0218117C` - `0x021811AC`:
   - **panel `+0x2C`** = 1 for a CPU; for a human, PLAYERINFO `+0x54` bit 31;
   - **panel `+0x344`** = PLAYERINFO `+9` (the pad) when `+0x2C` is set and results `+0x150` (SETTINGS `+0x14` bit 22) is 0; else -1.
2. `0x02181DCC` makes a pad reader (`0x02180244`) for each panel whose `+0x344` isn't -1, and lists it at results `+0x300`. With no
   human at all (`0x02181D68`), it lists all 26 pads.
3. A panel's waiting handler is **`0x02187B8C`**. It confirms (`r31` = 1 → `0x021858D8`, state 3, handler `0x02188FCC`) when
   `0x0218577C(results, panel, 2)` sees the decide button:
   - `0x02185630`: for a human panel, it reads **only that panel's own reader** (`+0x340`);
   - with a panel pad of -1, button 2 counts as pressed (`0x0218575C`);
   - **a reader whose pads haven't been valid for 30 frames also counts as pressed** (`0x02185748`). The reader's `+3` is
     "connected": `0x03098498` sets it from the pad wrapper's `+0x87`, with a 30-frame grace counted at `+4`.
   - `0x02187B8C` also forces a confirm (`r31` = 7) when results `+0x2A0` is set or `0x021869D4` is 0.
4. A CPU panel follows the humans (`0x021873E4` - `0x021874FC`).
5. `0x02186950(results, 3)` is true when **every human panel with a pad** (`0x02181D30`: `+0x2C` set and kind 0; `+0x344` != -1)
   is in state 3.
6. **`0x02187144`**: the screen moves on (`0x021875BC`: handler `0x02187620`) when **every panel with `+0x2C` set has been in
   state 3 for 60 frames** (`+0x348 >= 0x3C`). There is no timer that moves on without the presses.

So today, on each side, the remote player's panel is a human with a pad (the remote's pad index) that this Cemu has live again
after the session. Nobody here presses it, so the user had to press A on it. If that pad reads as unplugged here, it would confirm
itself after 30 frames (rule 3), which fits the report only if the pad read as connected (for example the GamePad channel, which
Cemu always has).

**Rres, the fix (no room needed).** When a netplay session that started has ended (the match's end, a desync or the other side
leaving), the probe clears **PLAYERINFO[slot] `+0x54` bit 31** (the top bit of byte `+0x54`; the word is big-endian) for the remote
player's slot: the human entry (`+2` == 0) whose pad `+9` is the remote's pad index. The results builder then:
- gives that panel `+0x2C` = 0 and pad -1, so `0x02186950` and `0x02187144` don't wait for it;
- makes no reader for that pad, so the remote's pad can't confirm anything on this side either;
- leaves the local player's panel waiting for the local pad only.

Each side confirms for itself: exactly the requirement.

| point | why it's safe |
|---|---|
| the write comes after the session | the session has ended at the match's end, and the results scene is built later (scene change). PLAYERINFO isn't rebuilt between the battle and the results (only at a CSS confirm), so the bit stays until the results builder reads it (high) |
| nothing else in the session reads it | the write comes after the last synced frame, so a battle-time reader of bit 31 (if any) can't make the sides differ (high) |
| it comes back for the next match | the next CSS confirm rebuilds PLAYERINFO with the bit set (`0x0301491C` writes PSEL `+0x124` = 1) (high) |
| what it may change | after the battle, other code may read bit 31: the records saved at state 5 (`0x030087D0`), the unlocks. In the worst case the remote player's stats aren't counted in this console's records, which is right anyway (low: the readers of `+0x54` after the battle aren't all read) |

The fallback, with no game write: from the session's end until the results scene ends, the remote's pad reads as "no
controller" (a KPAD channel with no controller, as 0127 already does for other pads; for the GamePad, `VPADRead`'s "no controller"
error). After 30 frames the panel confirms itself (rule 3). It is slower (half a second), and depends on how the game takes an
unplugged pad outside a battle (a "controller disconnected" prompt isn't expected there, but isn't checked).

**The cheapest probe (no build, one Cemu, a local 2-player match):**
1. Start a 1-stock match with two controllers (P1, P2).
2. During the battle, in Cemu's debugger memory view, change the byte at **`0x104728DC`** (PLAYERINFO slot 0 `+0x54`) or
   **`0x10472C7C`** (slot 1 `+0x54`) from `0x80`-or-more to itself AND `0x7F`.
3. Finish the match.

The results screen should move on with only the other player's A. That panel should show no OK prompt, and its controller's A
should do nothing. A second run with the debugger's "pad unplugged" (the fallback): unplug P2's controller in Cemu's input
settings during the results screen, and wait about half a second.

### 1.7 Ready / confirm and the holds without blocking

**Ready states and the go.** The character select ends with result 2 when the local player confirms. To hold until both sides
have confirmed without blocking the game thread (which would freeze the overlay too: it is drawn only when the game presents), the
probe hooks the result read in state 1 (the call `0x030CB3C8` at `0x02176D0C`). While the other side hasn't confirmed, it returns
0 ("nothing yet") and keeps the 2 pending; it gives the 2 when both have. The same at `0x02176DBC` for the stage pick (result 2)
until both stage picks are in.

(medium: the child scene must keep its result readable across frames, and must not tear itself down at its first answer;
`0x030CB3C8` may consume the result. The probe below checks it.)

The fallback, if the read consumes it: hold at the entry of `0x02176C04` with the scene left as it is, or hold in the
character select's own "ready to fight" state (that needs the select's RE).

**The rules hand-over.** Result 4 in state 1 opens the rules (state 7). For the player who doesn't set the rules, the hook turns
a 4 into 0, so they can't open them (medium). The rule setter's D `+0x458` (`0x18` bytes), MODE `+0x0A` / `+0x12`, and their stage
and item switches are sent. The other side writes them into its D / MODE at its `0x02176C04` entry (before `0x0301347C` reads
them), or overwrites SETTINGS's rule fields after `0x03013858`. The seed always stays the netplay's: today's seed hooks and the
hello's seeds.

### 1.8 Checked against the modpack's executable

Every address above was compared word for word between `cross_f_v288.rpx` and `be400445_got_hit.rpx` (the static data tables
`0x100B0258`, `0x100B028C`, `0x100B0290`, the scene table `0x100CBD64` and the vtables too).

All identical over at least `0x100` bytes from each function's start, and over the whole function or more for:

| function | bytes compared |
|---|---|
| `0x02176C80` | `0x800` |
| `0x03012D34` | `0x1000` |
| `0x0301491C` | `0x400` |
| `0x03014E28` | `0x200` |
| `0x021803EC` | `0x400` |
| `0x02181DCC` | `0x300` |
| `0x02187B8C` | `0x800` |
| `0x02177468` | `0x600` |
| `0x03015844` | `0x400` |
| `0x02FF69A8` | `0x200` |

All the functions compared:
- `0x02176C04`, `0x03014D3C`, `0x03013858`, `0x0301347C`, `0x03014700`, `0x02868080`;
- the getters `0x0300074C`, `0x02FFFF4C`, `0x0300034C`, `0x0300174C`, `0x0300266C`, `0x02FFFB4C`;
- the results screen: `0x021858D8`, `0x0218577C`, `0x02185630`, `0x02180244`, `0x02181D30`, `0x02181D68`, `0x02187804`,
  `0x02180608`;
- the CSS and stage functions: `0x0301480C`, `0x0315800C`, `0x02909BB4`, `0x028E1F98`, `0x0204681C`, `0x0223FC8C`,
  `0x0203F4B8`, `0x021761A0`, `0x03014584`, `0x03014C34`, `0x030133FC`, `0x030144E4`, `0x03012270`, `0x03012BE0`,
  `0x0301B858`, `0x0301A5F8`;
- the pad reader: `0x0309810C`, `0x03097F28`;
- the rest: `0x02FFD69C`, `0x030CB3C8`, `0x02176FF0`, `0x0217721C`, `0x021773A8`, `0x021766F0`, `0x02FFB46C`.

The one difference is `0x03014720` (the stage-kind limit, `0x80` → `0x96`). The room's draw must use the modpack's kinds.

### 1.9 The character select's panel state (partial, 0152)

What the select reads and writes outside its own scene object, as far as mapped (for the route where the other player's panel lives in
the select itself, driven from the match link, with no stand-in and no late merge):

| state | where | known |
|---|---|---|
| a panel's join / player type | D slot `+0x1E` (SEL `+6`: 0 CPU, 1 none, 2 human, 3 amiibo) | high |
| fighter, costume, team, handicap | D slot `+0x1F`, `+0x20`, `+0x1D`, `+0x18` | high |
| name tag | D slot `+0x19` (this console's name list), `+0x5C` (its text, 0x16 bytes) | high |
| the panel's pad | MODE `+0xB58 + slot x 0xC`: byte 0 the pad index, byte 1 the name's controls id, `+8` an amiibo's id; reset by `0x02FFB118` | high |
| the player number | D slot `+0x21` (the key) → MENUSAVE `+0x490` | high (0152) |
| the stage select's memory | the chooser slot's `+0x74` (12 bytes, copied to D `+0x470` by `0x03014638` at state 3's entry); the chooser `0x029094E8` (0 offline) | high |
| other per-slot bytes | MENUSAVE `+0x499 + s` (0), `+0x4A4 + s` (-1), `+0x4AC + s` (-1), `+0x4B4 + s` (`0xFF`), `+0x4BC + s` (-1) from the D init; `+0x4A4 + i` written by `0x028B2200` (= `0x0290953C(...)`) and `0x028B1D20` (-1) through the block copy `0x02869044` | low: what they mean |
| ready / confirm | the select scene's own state (created at `0x02177534`, `0x030CB3A8` with MeleeLocal `+0xE8`); it ends with result 2, read at `0x02176D0C` | medium |

Not mapped: the select scene's panel objects (made from D and the pad entries when the scene starts; whether a write into D or a pad
entry while the scene runs is shown, kept or overwritten), what the start check counts (the "ready to fight" banner), and how a
panel is created for a pad's first press. The next reads: a write watch on D `+0x9E` / `+0x9F` (P2's type / fighter) and MODE
`+0xB64` (P2's pad entry) while P2 joins and picks in the select, to find the panel object's code; then whether setting a panel's
fighter / costume / name from outside (the remote's pick, live) is drawn and counted. Until then the stand-in (Controller 2) stays.

**Mapped since (0155, read in the code):**

| what | where | known |
|---|---|---|
| the select's scene | CharacterSelectNormalScene: factory `0x02A6D5FC`, create `0x02A6D57C`, ctor `0x0204681C` (base `0x02047594`), size `0x3C8`, vtable `0x100088B8` at +0x54; the Friend scene's ctor `0x0203F4B8` (`0x3D4`) | high |
| its start | init `0x020469A0`: reads MODE and D's rules, then `0x02047658`, `0x020479C4`, `0x02048054`, `0x02048A78`, `0x0204959C` | medium |
| the panel objects | an array of per-slot panels at scene `+0x3B4` (`0x02047538`: `lwz r12, 0x3b4(r30)`, `slwi slot, 2`, `lwzx`); `0x0204D0FC` (from there) reads D slot `+0x1E` / `+0x1A` / `+0x1C` and calls the panel's vt `+0x10C`: a panel built from D | medium |
| a slot's join / pick | `0x0204C188` (scene, a player object (+0xB its slot), the pick, the costume, a marker, ..., a make-human flag), from the human joins `0x0204CB30` (thunks `0x02046B38` / `0x0204CC00`), `0x0204CC08`, `0x0204CD10` and the amiibo join `0x0204CE5C` (via `0x0204CFF4`: a "none" slot first, then a CPU's); its write `0x0204C450 bl 0x0290ADA4` | high |
| the slot write | `0x0290ADA4` (slot, the 0x5C-byte SEL): copies D, sets the slot's SEL, Random resolved (`0x030A0EFC`), SEL +7 = SEL +2 and SEL +8 from SEL +4 (`0x0290AF38` / `0x0290AF48`); online it sends (`0x029E813C`), offline it writes D through `0x02868FB4` (MENUSAVE, &D, 2, 0: a 0x490-byte copy, then one listener at MENUSAVE +0x6B8 notified) | high |
| the player objects | a global manager `[0x102F72C4]` (+0x34 + i x 4, the count at scene +0x158, each +0xB its slot): they outlive the scene (run 92's extra panel: a pad entry left in another slot) | medium |
| D's readers in the select | `lwzu` copies of D +0x18 at `0x0204C264` (in 0x0204C188), `0x0204CDD8`, `0x0205016C` (0x0204FD7C, from the Normal and Friend scenes), `0x02052B28` | high |
| a CPU's level | D slot +0x19 (SEL +1: the name index for a human) -> `0x03014A7C` -> `0x028E26F8(PSEL, 0xB, level)`; the D init's 3 | high |
| the menu mode | MODE +0x68 (word): `0x02176B60` through `0x02FFB52C`; 0x32 8-Player, 0x31 -> battle mode 5 (`0x02176BB4`); 0156: the Smash menu's select is **0x1** (run 96), not 0x31 | high |

Driving a panel from outside means calling `0x0204C188` with the select's own player objects and scene: not checkable without the
game, and a wrong object leaves a panel the select keeps. 0155 takes the route that calls nothing in the select: at its entry (0152's
hook, `0x0217750C`) the other player's place is written into D as a **CPU** (`+0x1E` = 0, its latest pick as `+0x1A` / `+0x1F`,
`+0x1C` / `+0x20`), the state the game keeps between matches when a CPU took part; one human then confirms with two entrants, and
the merge writes P2 as before. The live part is the lobby's notifications ('L'), not the panel. The stand-in's second job (the KPAD
channel the other player's records are read on) goes to a Pro Controller Cemu makes with no device (the game reads only a channel its
connect callback `0x033712E0` marked connected, `0x03371CF4`). So Controller 2 is no longer needed (`cemu/README.md`, "0155").

**Mapped since (0156, read in the code; run 96: the placeholder was never written, the menu mode check wrong):**

| what | where | known |
|---|---|---|
| the scene state 1 makes | `0x02176FAC`: CharacterSelectMelee8Scene when MODE +0x68 is 0x32, else CharacterSelectNormalScene; the hook `0x0217750C` is the Smash sequence's own state 1 (vtable entry `0x10020E0C` = `0x02177468`) | high |
| a panel object | class vtable `0x100AE6A8` (at the panel's +0x14), ctor `0x028BAF80` (size 0x74): +0x18 its slot, +0x48 / +0x4C / +0x50 its layout panes (`nothing_mc/ctr_mc`, `prg_mc`), +0x54 the type it shows (-1 at its making, `0x028BB0CC`) | high |
| its refresh | vtable +0x24 = `0x028BBDE0`: the slot's D record (`0x028B91F8` -> `0x028CA114`), +0x1E (`0x028BBE10`) against +0x54, five handlers run with (type, changed), +0x54 set (`0x028BBF08`) | high |
| who calls it | the scene's running state `0x030AD118` (vtable +0xFC) = `0x02053988` for the select scenes: each panel in the scene's lists (+0x340 / +0x344, +0x180 / +0x184) | high (per update: medium) |
| the type button | vtable +0x8C = `0x028BB95C` (callers through `[panel+0x14]+0x8C`: `0x028A39EC`, `0x028A6480`, `0x028A8924`, `0x028B8A08`): amiibo -> none; none -> human when a player object with a controller is on the panel (`0x0289E68C`), else CPU; CPU -> none | high |
| the game's CPU fields | SEL +0 = `[0x103393F0]` (0), SEL +1 = `[0x103393EC]` (3), MODE +0xDDC + slot x 4 (`0x02FFC950`) = `[0x103393F4]` (150); with no pick `0x028BB88C`: SEL +0x40 = -1, SEL +3 = 0xFF, SEL +0x38 = -1, a pick (random when `[0x103393F8]`); then `0x0290ADA4` | high |
| D's write and listener | `0x0290ADA4` offline: the whole D copied, the slot's SEL set, each non-none slot's costume made unique (`0x0290A05C`), then `0x02868FB4` (copy back; `0x02868AE4`: D's listener at +0x6B8, vtable +0x1C, event 2) | high |
| a controller's join | `0x0289EF8C` (offline): the first panel, in order, whose D type isn't 3 (amiibo) and that has no player on it, through `0x0289EC94` (its reserved pad +0x150[i] -1 or this pad; SEL +6 = 2, SEL +3 the slot) | medium |
| the select's start | `0x0204FD7C` (the select scenes' set-up): `0x02867FD0`, `0x02868B4C`, `0x0290B744` (a slot whose pick is the "random" id gets SEL +7 = 0xFF), `0x0286827C` (each picked slot's colours / names refreshed; types kept) | medium |

So a CPU in D needs no call into the select: its panels redraw from D +0x1E on their own. 0156 writes the placeholder with the CPU
path's fields in the Smash sequence's select in any menu mode, and a watch logs what the select does with it afterwards (and puts it
back once if the select's start clears it within about 5 s) (`cemu/README.md`, "0156").

### 1.10 The online select scenes offline (the shortcut)

The question (2026-12-10): the Online menu needs a login offline ("Connect to Nintendo Network?", then Error Code 102-1021, see
`docs/with-friends-piggyback.md` 4.1). Can our Smash flow open one of the online character selects directly, skipping the Online
menu and its login, so that each PC shows only its own player the way the game's online selects do? Code reading only, no game run.
Every code and data word quoted here was compared between `cross_f_v288.rpx` and `be400445_got_hit.rpx` (about 11,500 words over
the functions, vtables, scene table entries and strings below): **all identical**. Confidence: [high] read in the code, [medium]
inferred from the code's structure, [low] a guess that needs the game.

**Verdict.**

| option | what | feasible | size | risk |
|---|---|---|---|---|
| A | open **CharacterSelect1on1Scene** (or CharacterSelectInternetScene) from MeleeLocal's state 1 instead of the Normal select | **yes**, as a select that runs offline and hands back to our flow; **our stage select and draw still follow** (the stage select is MeleeLocal's state 2, not the scene's), and **the host's rules (0148's copy) are kept**: MeleeLocal writes the rules before the select and the scene never touches them; only the top bar's look may not follow them (1on1) | probe: half a day; usable select with our hooks: 3-6 days; the remote player drawn as the online "remote" panel (Mii plate, name, Choosing / Ready): +1-2 weeks | medium; high for the remote panel |
| B | open **CharacterSelectFriendScene** | **no** (not without the With Friends route) | weeks (it is piggyback W3/W4) | high |
| C(a) | the online look with the local scene's logic, by pointing the Normal scene at the online scene's layout files | moot: **both scenes load the same layout files**; the differences are code | - | - |
| C(b) | the online scene's own code with its online reads faked | = A with the stub list below | as A | as A |
| C(c) | the Normal scene cut to one local panel and two places | yes, but it rebuilds what the 1on1 scene already is | 1-3 days | medium |

The short answer: **the select scenes themselves have no login, no lib::net task, no NEX / Pia call and no nn_act / nn_fp read.**
The login gate lives before them, in the Online menu flow. The 1on1 and Internet scenes are the Normal scene's base class with
different numbers (panel count, layout type) and three online touches, all inert offline: a net-error watchdog flag, a "which slot
is mine" test against NETROOM's station tables, and the D getter's online branch. So the shortcut can open them. What it can't
get for free is the online **remote player panel** (the blue P2 plate with the Mii, the name, "Choosing fighter..." and "Ready!").
That panel exists in the shared panel code, but it is driven by NETROOM's station tables and records. Feeding it from our link is
the costly part.

#### The scenes and how they differ [high]

All the selects are built by name. The scene table entry (`0x100CBD64`) is a one-word "factory" that returns a creator object; the
creator's vtable holds `create`. MeleeLocal's state 1 entry asks `0x02176FAC` for the name ("CharacterSelectNormalScene", or
"CharacterSelectMelee8Scene" when MODE +0x68 is 0x32), and pushes it with `0x033BA034(manager, name)` at `0x02177560` after handing
the scene its parameter block (`0x030CB3A8(r30, MeleeLocal +0xE8)` at `0x02177534`). The With Friends / With Anyone sequences push
their select the same way (`0x021797C8` / `0x021799EC`, name from `+0xB8`), with the name chosen by MODE +0x68 in `0x02178B80`:
1 or 0x33 Normal; 0x17 / 0x18 Friend; 0x19 - 0x1B, 0x1D - 0x1F Internet; **0x1C 1on1** (For Glory 1-on-1); 0x36 Community.

| scene | name string | factory / create | ctor, size | vtable (+0x54) | own code |
|---|---|---|---|---|---|
| CharacterSelectNormalScene | `0x10020C8C` | `0x02A6D5FC` / `0x02A6D57C` | `0x0204681C`, 0x3C8 | `0x100088B8` | `0x02046744` - `0x02046B30` |
| CharacterSelectInternetScene | `0x10020F34` | `0x02A6DD8C` / `0x02A6DD0C` | `0x02040A28`, 0x3CC | `0x10007D60` | `0x020409E0` - `0x02040EB0` |
| CharacterSelect1on1Scene | `0x10020F54` | `0x02A6DE3C` / `0x02A6DDBC` | `0x02034A78`, 0x3CC | `0x100053E4` | `0x02034A30` - `0x02034C70` |
| CharacterSelectFriendScene | `0x10020F18` | `0x02A6DCDC` / `0x02A6DC5C` | `0x0203F4B8`, 0x3D4 | `0x10007350` | `0x0203F404` - `0x0203FA20` |

All four call the same base ctor `0x02047594` and share every vtable slot but about 20 (ctor / dtor, the init at +0x2C, the start
at +0xEC, the per-frame at +0xDC, the exit at +0xE4, and empty hooks). Their own code is tiny (Internet 0x4D0 bytes, 1on1 0x240).

| | Normal | Internet | 1on1 | Friend |
|---|---|---|---|---|
| local panels (+0x154) | 4 (ctor) | by MODE +0x68 in its init `0x02040AE4`: 1 (0x19, 0x1A, 0x1C - 0x1E, 0x36, 0x37), 2 (0x1B, 0x1F), else 4 | **1** (ctor) | `0x0203F44C`: 2 if MODE +0x68 = 0x18, 1 if 0x17, **else 0** |
| player places (+0x158) | 4 | 4 (2 for 0x1C) | **2** (ctor) | 4 |
| layout type (place count) | `0x0204959C` "type_1" (4) | "type_1" (4) | **`0x0204964C` "type_3" (2 places)** | "type_1" (4) |
| title-bar set-up | `0x02047658`, `0x020479C4`, `0x02048054`, `0x02048A78` | `0x0204772C` (only when MODE +0x68 is in its table `0x10007D30`), `0x02047C54`, `0x02048330` | `0x0204772C(1)`, `0x02047C54`, `0x02048330`, `0x020499B0` | `0x02047800`, `0x02047D18`, `0x02048B3C`, `0x0204856C` |
| title text (+0x3C4) | 0x370003 / 0x37000D / table | from `0x10007D30` by mode, else none | 0x37003F | 0x370021 / table |
| "Start in N" countdown | no | yes | yes | no |
| net watchdog flag (`0x02ABA960`) | no | yes (`0x02040D20` / `0x02040D58`) | yes (`0x02034B9C`) | yes (`0x0203F6F8`) |
| per-frame extra | - | Mii icon loop over the places (`0x02040D70` -> `0x028BB65C`) | none (plain `0x020532A4`) | Mii loop, voice chat (`0x029C54D0`), station icons |

So **the place count is the layout type the start method picks**: `0x0204907C(scene, n, n, ...)` after `0x0204947C(scene, "type_N")`
(`0x0204959C` type_1 = 4, `0x020495F4` / `0x020496A4` type_2 = 1, `0x0204964C` type_3 = 2, type_4 = 3; `0x02049754` picks by +0x158).
The 1on1 scene doesn't read anything to choose it: its ctor stores +0x154 = 1 and +0x158 = 2 (`0x02034AE0`, `0x02034B00`) and its
start calls type_3 (`0x02034B84`). The Internet scene picks by MODE +0x68 (`0x02040B60` - `0x02040BDC`, `0x02040C94` - `0x02040D2C`),
which in our Smash flow is 0x31: no table match, so 4 local panels, 4 places, no title text. **For our 2-player netplay the 1on1 scene
is the closest fit and the one to try first** (the user's For Glory 1-on-1 screenshots are this scene).

**The layout files are the same in all of them [high].** The base ctor loads `ui/lumen/chara` (`0x020475C4`), the shared init
`0x0204FD7C` loads `ui/lumen/chara_base` (or `chara_base_8`), `com_bg02` and `chara_ready` (`0x0204FEBC` - `0x0204FF34`), and the
countdown object `com_limit` (`0x0299BC0C`, made when scene +0x360 is set: Internet and 1on1 ctors). No Xtal script is named for any
select (the executable's `ui/script/app/...xtal` list has none). Only the Friend scene adds a `voicechat` layout (`0x0203F5AC`). So
option C(a) has nothing to redirect: the online look is the same files driven by different code.

#### Q1: what the scenes read that is online [high unless marked]

Found by walking every call from each scene's own methods and its shared vtable methods (six levels, about 4,000 functions) and
listing each read of NETROOM `[0x102F711C]`, NetSystem `[0x104292E8]`, the net session `[0x104292F0]`, the popups `[0x102F707C]`, and
each call into lib::net `0x03384000-0x033B0000`, the game Pia wrapper, NEX / Pia, or NETROOM code `0x029D8000-0x029F6000`; then
diffed against the Normal scene's walk. Everything below except the first three rows is shared with the Normal scene, which runs
offline every day, so it is safe by construction when the same flags are off.

| read | where | what offline |
|---|---|---|
| MODE +0x68 (the menu mode) | Internet init `0x02040AE4` (`0x02FFB474`), start `0x02040C50`; Friend `0x0203F44C`, `0x0203F730` | a plain read. Internet: 4 / 4 and no title. Friend: **0 local panels** unless 0x17 / 0x18 |
| net watchdog: `0x02ABA960` sets scene +0x80 | Internet `0x02040D20` / `0x02040D58`, 1on1 `0x02034B9C`, Friend `0x0203F6F8` | the shared update `0x02ABAED0` then, each frame, reads the **net error manager `[0x103408F4]`** (+8 error count `0x029ED138`, +4 / +0xC / +0x18 the error) and shows popup 3 with the error when the count passes scene +0x60. The manager is created at boot right after NETROOM (`0x029ECCEC` from `0x023A784C`), and nothing posts an error offline, so nothing happens [medium-high]. It also calls popup 3's vt +0x1C / +0x24 each frame by +0x80 (`0x02ABAF88` - `0x02ABAFE4`) [low: what popup 3 draws] |
| "is this slot mine": `0x029095EC(slot)` = NETROOM +0x49 (the local station) == R +0xE867 + slot (the slot's station) | the per-place Mii loader `0x028BB65C` -> `0x028BB4E4` (Internet `0x02040DB8`, Friend `0x0203F880`), the plate's state handler `0x028BC518` (below) | **not gated by the online byte.** The slot map is reset to 0xFF (`0x029E297C`); with the local station 0xFF too, every slot reads as "mine", so no place takes the remote look [medium: the local station's idle value isn't read] |
| the D getter `0x02868080` | Internet `0x02040CD0`, Friend `0x0203F794`, and the shared code | offline (`0x029094DC` = 0) returns MENUSAVE's D |
| the local slot / chooser `0x029094E8(0)` | 1on1 `0x02034B58` (result unused), Internet / Friend via `0x0290E3E4` | 0 offline |
| the slot write `0x0290ADA4` | every join / pick (shared) | offline writes D through `0x02868FB4`; online it sends (`0x029E813C`) |
| the confirm `0x02051D90` -> `0x02868124` -> result 2 | shared | `0x02868124` checks NETROOM +0x1379C only when online; offline it commits D |
| the back path `0x020514C8` (when +0x1F6): NETROOM `0x029EB7FC`, waits `0x029EE270` == 1, result 1 (`0x02051650`) | shared | already the Normal scene's path |
| the tournament / DataStore / NEX paths (`0x02051738` -> `0x02A19840`; `0x02869680` -> `0x02A1A494` -> NEX `0x03A6C4xx`) | shared update `0x020532A4` | gated by scene +0x394 (Tourney, "MmenPopup_Compe_15") or the back path: not reached |
| Friend only: voice chat `0x029C5F90` (+0x3CC), `0x029C54D0` per frame; station icons `0x028ADD74` -> `0x0290967C` | Friend init / update | reads NETROOM station records (`0x02A5D43C` -> `0x029E4C38`) and, when a station passes `0x02A1DAE8`, lib::net `[0x10340A10]` (`0x033AFCD0`, set in the NetSystem code `0x0339BF60`) with **no null check** (`0x02A1DBB0`) [medium] |

Not found in any select scene's call graph: the Login request (`0x0338B9C0`, `0x0338B8B4`, NETROOM's `0x029ED408`), InetStart,
matching / search / referee requests, NetSystem +0x108 / +0xF0 / +0xF4, the session object, nn_act / nn_fp imports, the game Pia
wrapper. The only lib::net calls reached are constructors run by the menu getters (`0x03384DFC` from MODE / SETTINGS / PLAYERINFO's
first use, which local play already runs).

#### Q2: where the login gate is [medium-high]

Not in the select scenes (above), and **not in the net sequences either**: the sequence base shared by With Friends and With
Anyone (`0x021778D0` - `0x02179B80`) calls NETROOM's room functions (`0x029EB78C` join / create, `0x029EF2A8` all-ready, the online byte
`0x029EDF70` at enter / exit) and popups, but no login request. The Login task is requested through NETROOM's `0x029ED408`
(-> `0x0338B9C0` at `0x029ED518`), whose callers are a menu scene's state function `0x022BDCB4` (reached through a pointer, in the
`0x022BC000` - `0x022BE200` class whose vtable is at `0x1003E3C4`) and the app-level update `0x029ED988` (from `0x023A7D98`), plus
`0x02A0D22C` (-> `0x0338B8B4`). So the connect / login is done when the Online menu is entered, before either sequence starts, which
matches P1 (the error comes right after Online on the main menu) [medium-high; which menu class `0x022BDCB4` belongs to is not named].
Skipping the Online menu skips it.

#### Q3: opening the 1on1 / Internet scene from our Smash flow

**The scene change [high].** One word: `0x02176FC0` `addi r31, r31, 0xc8c` (`3BFF0C8C`) in `0x02176FAC` becomes
`addi r31, r31, 0xf54` (`3BFF0F54`, "CharacterSelect1on1Scene" at `0x10020F54`) or `0xf34` (`3BFF0F34`, the Internet scene at
`0x10020F34`). The word is identical in both exes. `0x02176FAC` is used at state 1's entry (`0x02177538`) and at `0x021776B0` /
`0x0217783C` (the same push from other paths), so all three follow. As a Cemu hook (code-word checked like ours) it can be gated on
netplay mode and MODE +0x68 = 0x31, so the 8-Player select (0x32) and every other mode keep theirs.

**What follows [medium-high].** MeleeLocal's state machine is unchanged. The scene ends with the same result codes through the same
parameter block (MeleeLocal +0x8C, read by `0x030CB3C8` at `0x02176D0C`): 2 confirm (`0x02051D90`, after D is committed), 3 back
(`0x02049DF0`), 1 after the back path's room wait (`0x02051650`), 7 from a join (`0x0204C188`). There is no rules button in the 1on1 /
Internet title bar (no `btn_07`), so result 4 doesn't come. On 2, MeleeLocal calls **our set-up hook `0x02176C04`** (`0x02176D90`) and
goes to state 2, **"StageSelectScene"** (preloaded at `0x021775A4`), then state 4's battle: nothing hands off to an online sequence. Our
hooks at `0x0217750C` (0152's put-back, 0155's placeholder: it runs before the push at `0x02177534`), `0x02176C04`, `0x02176C60` and
`0x03014E68` all stay on the path.

**What the scene writes [high].** The same as the Normal select, because the pick and confirm code is shared: each join / pick goes
through `0x0204C188` -> `0x0290ADA4` -> D (`0x1048BDCC`, the slot's SEL, through `0x02868FB4`); the pad entries in MODE +0xB58; MODE
+0x68 is only read. Nothing writes PLAYERINFO before our `0x02176C04` builds it. Name tags: the same `0x0204C188` path (D slot +0x19 /
+0x5C). Neither scene writes NETROOM records offline (the online send `0x029E813C` is behind the online byte).

**Minimal stubs (the C(b) list).**

| item | default offline | needed? |
|---|---|---|
| the login, NetSystem, the session | not read | nothing |
| the online byte `NETROOM +0x137B3` | 0 (MeleeLocal doesn't set it) | **keep 0**: every shared online branch (85 callers of `0x029094DC`) then takes the local path |
| the net watchdog (+0x80) | inert (error count 0) | optional: nop `bl 0x2aba960` at `0x02034B9C` (1on1) to keep the scene out of it |
| the countdown | 45 s: `0x02054410(scene, 0xA8C)` (2,700 frames; 1on1 `0x02034B48`, Internet `0x02040C14`) sets scene +0x210 / +0x214 and the on flag +0x218; the shared update ticks it (`0x02053314` - `0x02053400`, the number drawn into `title_group/remain_mc` through `0x0309A6A4`), local, no net read; at 0 `0x02051CD0` forces the remaining picks | decide: keep it (the online look; it then needs the same value on both PCs, e.g. reset when the link sees both in the select), or nop the call to have no timer (the `remain_mc` box is shown by `0x02049A60` regardless) |
| MODE +0x68 | 0x31 | keep: the 1on1 scene doesn't read it; the Internet scene then uses 4 / 4 (why 1on1 is preferred) |
| the second place | built from D slot 1 like the Normal select (`0x0204D0FC`) | our 0155 placeholder (a CPU in D) would show as a CPU place [medium]; the remote look needs the next part |
| one local panel | +0x154 = 1 | whether the local player is always slot 0 when joining with one panel, and whether "READY TO FIGHT" needs a second entrant, need the game [low] |

#### The remote player's panel (the look the user is after)

What the screenshots show (For Glory 1-on-1): the remote place is blue, with a Mii icon and the Mii name, "Choosing fighter..." over a
pink progress bar, then "Ready!", and the fighter hidden. In the code [medium]:

- **The plate.** Each place has a name-plate object made by the layout-type set-up (`0x0204907C` -> `0x028B985C` -> `0x028BAF80`).
  Its layout parts include `wifi_col_bg`, `wifi_name` (`0x028BB1CC`, `0x028BB2B4`), `prg_mc` / `prg_mc/progress` (the bar, at plate
  +0x4C / +0x50, `0x028BB080` / `0x028BB0B0`), `wait_mc`, and the ready marks; +0x54 is its state (-1 at start), +0x73 its slot, +0x18
  its index, +0x68 "Mii to load".
- **The remote kind is not a player type in D.** When a plate's state becomes 2, `0x028BC518` plays **`in_wifi`** if
  `0x029095EC(slot)` says the slot is **not** this PC's station, else the normal animation; leaving plays `out_wifi`. The wifi look
  then loads the Mii: `res_chara_sel_mii_%d` / `chara_mii_rep_%02d`, `friend_mc`, and `0x028BB4E4` -> `0x0290BB6C`, which reads the
  slot's station (`0x029EE94C`) and that station's record (`0x029EF350` -> R +0x2E00 record) for the Mii; with none it shows
  `no_mii_icon`.
- **The per-frame data** comes from the player manager's sync `0x0289FBD4` (from `0x020536B0`), which reads D and, behind the online
  byte (`0x0289FD4C`, `0x0289FD80`, `0x0289FE54`, `0x0289FE74`), the room: `0x029095EC`, the host test `0x0290967C` (1 offline),
  `0x02909640` (slot has a station). The remote's fighter, ready state and name come from the room's station records (piggyback 4.4:
  4 records of 0x3A18 bytes at R + 4, ready mask +0x138), filled by Pia, not from D [medium].
- **The bar ("Choosing fighter...")**: not traced to its source. It is the plate's `prg_mc/progress`; the plate's per-frame code
  (`0x028BC840` - `0x028BC8E0`, `ctr_1` / `ctr_2` / `ctr_3` from plate +0x5C) and the station record are the candidates [low]. A
  write watch on plate +0x50's frame during an online 1-on-1 settles it.
- **The countdown** is local (above), not the room's.

**Feeding it from our link [low-medium].** Cheapest route, without making the game "online": (1) a hook on `0x029095EC` that returns 0
for the other player's slot while our select runs (one function, code-word checked; it has 19 callers, all panel / player code);
(2) the plate then plays `in_wifi` and asks `0x0290BB6C` for a Mii: hook that to return 0 (shows `no_mii_icon`) or our own Mii data
if the format is known; (3) the name, Choosing / Ready and the hidden fighter come from paths behind the online byte, so either the
online byte is set while the select runs (then **every** online branch of the shared code runs: D's frozen copy, the slot write's
send `0x029E813C`, the record readers, which need the NETROOM station records to exist: piggyback W3 / W4 territory), or each of the
plate's state changes is driven by hand from our 'L' lobby state (needs the plate's state machine mapped first). Either way this is
the +1-2 weeks, high-risk part. A middle step: the 1on1 scene with the other player as our 0155 CPU place and the remote's state in
Cemu's notifications, as today.

#### The stage: who picks it after each select [high unless marked]

**The stage select belongs to the sequence, not to the select scene.** The select only ends with a result code; what comes next is
the running sequence's choice:

- **Our shortcut (MeleeLocal):** state 1's result 2 goes to state 2, "StageSelectScene", whatever select ran (the state machine reads
  only the result, `0x02176D0C`). So **each side's stage pick, 0152's state-3 step and the draw at the `0x02177298` hook
  (`bl 0x03014E28` in state 4's entry `0x0217721C`) all run unchanged**: we keep With Friends-style stage selection and supply nothing.
- **With Anyone (For Fun / For Glory):** the sequence base records a different next phase for these selects: `0x02178B80` stores
  +0x90 = 1 for Normal / Friend and **0xB for Internet / 1on1 / Community** (`0x02178C3C` / `0x02178C58`), and the phase after the
  select comes from +0x90 (`0x02179B40` / `0x02179B58`), so their flow doesn't go through the stage-select phase [medium: phase 0xB's
  body not read]. Its stage comes from the room (the host's pick or draw replicated through NETROOM, as the With Friends set-up does
  on the host with `0x0290D594`) [low]. None of that runs in our shortcut.
- **With Friends:** keeps its stage select (phase 5: "StageSelectScene" at `0x02179A4C`, or "StageSelectCommunityScene" at `0x02179A2C`
  when `0x02FFCEF0` says MODE +0x68 is 0x36 / 0x38), each player picking on their own screen.

So the shortcut gives the online select's look with **our** stage flow; the For Fun / For Glory "no stage pick" is a property of their
sequence that we don't run.

#### The rules: whose rules the match gets [high unless marked]

For Fun (Time, 2 minutes, items) and For Glory (Stock 2, no items, Omega forms) look like fixed rules, and they are: **they come
from the With Anyone sequence's own rule build, not from the select scene.** The With Anyone sequence calls the rule builder
`0x03014540(type)` with a constant battle type: `li r3, 0xF` / `bl 0x03014540` at `0x02174724` / `0x02174728`, and `li r3, 0x21` /
`bl 0x03014540` at `0x02174CB0` / `0x02174CB8` [high for the calls; medium for which constant is For Fun and which For Glory].
`0x03014540` is `0x030144E4` (a blank rule object) + `0x0301347C` (filled from the menu's rules, D `+0x458` and MODE `+0x0A` /
`+0x12`) + `0x03013858(type, &rule)`, and `0x03013858` switches on the battle type through a jump table in code (`cmplwi r31, 0x24` /
`bctr` at `0x03013BF4` - `0x03013C0C`), so each online type's fixed values (time / stock, items) are **a table in the code**, applied
by type over whatever the menu held [medium: the per-type cases were not each read]. No param file and no matchmaking data is
involved in choosing them [medium].

**In the shortcut, none of that runs.** MeleeLocal builds the match's rules itself before the select opens, exactly as with the
Normal select: `0x02176C04` makes the rule object (`0x030144E4`, `0x0301347C` at `0x02176C14` / `0x02176C1C`), takes the battle type
from `0x02176BB4` (5 for Smash, 6 for 8-Player) and writes SETTINGS with `0x03013858` at `0x02176C5C`. **The select scenes never touch
the rules:** no function in the select code (`0x02034000` - `0x02056000`) calls `0x03014540`, `0x030144E4`, `0x0301347C`,
`0x03013858` or `0x030133FC` (checked over the whole dump). The nearest other caller of `0x03014540`, `0x020576E4` (type 8), sits in a function called only from `0x020579C4`, outside the
select scenes. So **the host's rules copy (0148: D `+0x458` - `+0x46F`, MODE `+0x0A` /
`+0x12`) survives the 1on1 / Internet select unchanged**, and the match runs With Friends-style on the host's own rules. The
battle type stays 5 (Smash), so the results stay the local kind (see the results section below).

**The top bar is the weak point [low].** Each scene builds its own top bar: the Normal scene's interactive rules bar is
`0x020478D4` / `0x02047F90` / `0x0204883C` / `0x02048C00` (called at `0x0203D008` - `0x0203D02C`); the 1on1 and Internet scenes
build a different, display-only set: `0x0204772C` ("title_group/btn_02", with an argument), `0x02047C54` ("title_group/btn_03") and
`0x02048330` ("title_group" with btn_04 - btn_06), called at `0x02034B68` - `0x02034B78` (1on1) and `0x02040CEC` - `0x02040D04`
(Internet). None of these builders reads D or SETTINGS. The only rule read is btn_02's argument: the Internet scene passes 1 when the
byte D `+0x458` is 0 and 2 otherwise (`0x02040CD4` - `0x02040CEC`), which looks like the Time / Stock choice; **the 1on1 scene
passes a constant 1** (`li r4, 1` at `0x02034B60`). Where the numbers in the bar (the "2" in Smash | Stock | 2) are filled in was
not traced. So with the Internet scene the bar should at least follow the host's Time / Stock choice [low]; with the 1on1 scene it
may show the For Glory look whatever the rules are [low]. Either way it is display only: the match uses SETTINGS as MeleeLocal
wrote it. If the bar is wrong, the fix is cosmetic (the btn_02 argument, one word at `0x02034B60`, or the bar's text) and doesn't
change the verdict. The probe below shows it in one run.

Every word quoted in this section (515 words: `0x021746D0` - `0x0217472C`, `0x02174C98` - `0x02174CBC`, `0x03013858` - `0x03013C0C`,
`0x030144E4` - `0x03014580`, `0x0301347C` - `0x030134EC`, `0x02176C04` - `0x02176CAC`, `0x0204772C` - `0x020477FC`, `0x028AD73C` -
`0x028ADA8C` in part, `0x020576C8` - `0x020576EC`) is the same in both exes.

#### Q4: the Friend scene

Effectively part of the With Friends route [medium-high]: its local panel count is **0 unless MODE +0x68 is 0x17 / 0x18**
(`0x0203F44C`), and setting MODE +0x68 to a With Friends value would change what our Smash sequence builds (`0x02176B60` /
`0x02176BB4` map only 0x31 / 0x32 to battle modes 5 / 6). It also builds the voice chat controller over the room's station records,
touches lib::net `[0x10340A10]` without a null check once a station passes, and loads popups 1 and 2 by mode (`0x0203F754` - `0x0203F76C`).
It shows the same plates as the 1on1 scene and nothing the 1on1 scene lacks for 2 players. Not worth it.

#### The online results screen (For Glory's two cards, "Left: N")

It is **the same MeleeViewResultScene** (`0x021803EC`) with another layout kind [high]. Its set-up chooses the kind at scene +0x170
from **SETTINGS +0 (the battle type)** read at `0x02180D90` (`+7` for a replay, `0x02FFA5B0`): types 0x16 - 0x1F and 0x28 - 0x2A give
kind 3, whose layout is **`wifi` / `wifi_stock` / `wifi_coin`** (`0x02182854` - `0x02182884`, by +0x171 the rule); 0x13 gives kind 2;
the sub-kind +0x14C (0, 2, 9, 0xA, 0xB, 0xC, 0xD) also comes from the type. Offline our battles are type 0 (Smash), so kind 0/1
(`melee` / `melee_stock`). Its own online reads: `0x02184DAC` and `0x02186914` call NETROOM (`0x029EB79C` / `0x029EB7A8`, and
`0x029EB730(r, -1003, 2)`, a room error) only when `0x02FFA61C` says the battle is a net type; Mii icons through `0x029EE94C`
(`0x02186238`).

Using it offline: SETTINGS +0 can't be made a net type for our battles (it turns on the lockstep input mode at `0x02FF2990`, and the
results' own check would then post a room error). A results-only hook in the kind switch (`0x02180D88` - `0x02180F68`: force +0x170 = 3
and a sub-kind) would pick the wifi layout while SETTINGS stays local [medium]. What the "Left: N" countdown reads and does at 0, and
whether the wifi kind still waits for each panel's A press (1.6) or only times out, were not traced [low]. If it moves on by its own
timer, it fits the "each player confirms only for himself" rule with no Rres write. Probe: the same one-word style as below, at the kind
switch.

#### The cheapest probe

A logging build is not needed for the first look. **P-1on1** (one PC, offline, any build with 0152's hook site intact): replace the
word at `0x02176FC0` (`3BFF0C8C` -> `3BFF0F54`) through a Cemu graphic-pack patch or a code-word-checked hook, then Smash -> the
select. Check: the 1on1 select comes up with two places and the countdown; one controller joins as P1; what P2 shows (none, or
0155's CPU placeholder); whether "READY TO FIGHT" appears; whether a popup ever appears (the watchdog); that confirm reaches the stage
select and a normal battle; what happens at the countdown's 0. A second run with `3BFF0F34` (the Internet scene: 4 places, no title).
The logging version, if the first look passes: log the result code at `0x02176D10`, every `0x02A5E100` (popup) call, `[0x103408F4]`
+8, scene +0x154 / +0x158 / +0x80, and each `0x029095EC` return. Then P-remote: the same with `0x029095EC` returning 0 for slot 1, to
see the `in_wifi` plate offline.

Not covered: the 3DS / Community / Tournament selects; the Xtal-less menu class that issues the login (`0x022BDCB4`); the plate's
full state machine and its bar.

### 1.11 The Online button into our netplay flow (0157), the Smash button left local

The user (2026-12-10): "make the Online mode button skip to a different screen so that offline play is intact". 0157 does it as a
Cemu runtime hook (no rpx change), with `CEMU_SMASH4_NET_ENTRY=online` (the F3 bats). Every word below is the same in
`cross_f_v288.rpx` and `be400445_got_hit.rpx` (`tools/rollback/check_gameplay_sites.py`'s 0157 sites). [high] read in the code;
[low] needs the game.

**The main menu's buttons [high].** The main menu is MenuButtonSequenceScene's page 0 (MenuViewMainScene). Its results go through
0x0218AAA0. Online (result 4) -> 0x0218ABD8 `li r5, 0; li r4, 9; mr r3, r31; bl 0x029ACFC0`: the key 9 posted to the root. The
Smash page's result 3 posts the key 3 the same way (0x0218AD78 `li r4, 3`). Prior art: `docs/games-and-more-menu.md` ("Native")
and `tools/smashrun_menu.py` post keys through the same machinery.

**The root and its launcher [high].** The root maps key 3 -> state 0x23 (0x02C8648C) and key 9 -> state 0x2A (0x02C8752C). Its
launcher starts 0x23 as menu mode 1 (0x02C884FC: MODE +0x68 = 1), MENUSAVE +9 = 0, then MeleeLocalSequenceScene (0x02C8856C). It
starts 0x2A as WifiViewTopScene: the "Connect to Nintendo Network?" prompt, then the login. Nothing else is read between the key and
the Smash sequence's start, so the Online path posting the key 3 runs the Smash sequence exactly as the Smash button does: menu mode 1,
the D init (0x02176908 -> 0x02867A74), the rules page, the select, the stage select, the draw, the battle.

**The select's name [high].** 0x02176FAC names the select (called only by MeleeLocalSequenceScene: state 1's entry, state 9's
preload, 0x0217783C). Its `addi r31, r31, 0xc8c` at 0x02176FC0 picks CharacterSelectNormalScene (0x10020C8C; 0x10020C70 Melee8 for
mode 0x32). The other names: CharacterSelect1on1Scene 0x10020F54, CharacterSelectInternetScene 0x10020F34.

**The back [high].** Backing out of the select ends the sequence; the root's 0x02C87D30 `li r9, 3` then shows the Smash page. The
Online menu's own back is 0x02C87E98 `li r0, 2`, the main menu (state 2).

**What 0157 hooks.**

| site | displaced word | on the Online path | otherwise |
|---|---|---|---|
| 0x0218ABDC | `li r4, 9` | r4 = 3, the "from Online" flag set | (never: the Online button only) |
| 0x02176FC0 | `addi r31, r31, 0xc8c` | r31 points at the 1on1 name (`CEMU_SMASH4_NET_CSS`: internet / normal) | the word's own |
| 0x02C87D30 | `li r9, 3` | r9 = 2: back to the main menu, the flag cleared | r9 = 3 (the Smash page) |
| 0x02189EEC | `mflr r0` (the menu's init) | the flag cleared, F2's state left (the mark, the panel, the lobby) | the same (a no-op) |
| 0x02047C54 | `mflr r0` (the select's btn_03 builder) | the top bar's inputs logged (optional) | the same |

**Only the Online path's battles are netplay matches.** 0153's mark is set only when the set-up ran from the Online path; on the Smash
button's path every F2 hook runs its displaced word only (no placeholder, merge, lobby, session) and 0153's note for such a battle
names the Online button. MODE +0x68 stays Smash's (1) on both paths.

**The top bar [high].** btn_02's refresh (0x028AD950) reads D +0x458 itself: mode_2 when it is set (Stock), else mode_<argument> (the
1on1 scene passes 1). So it follows the host's rules toggle with no change; 0157 only logs it at the select's start, with the scene's
+0x154 / +0x158 and D +0x6BC.

**The placeholder [high].** The select's start check (0x0290CDFC) reads D (MENUSAVE 0x1048BDCC) +0x6BC: when 0, the select needs two
entrants. MeleeLocal's start runs the D init (0x02176908 -> 0x02867ACC stores 0 there and resets every slot, +0x458 too), and the
1on1 scene never writes +0x6BC. So with one human on each PC the second place must be filled: `CEMU_SMASH4_NET_OTHER_PANEL` defaults
to `cpu` with ENTRY=online (0156's CPU panel; `off` still turns it off).

**Another exe, or no 0153 mark:** 40 code words and the three names are checked at the install. A mismatch means no redirect: the
Online button stays the game's own (logged `NO REDIRECT (...)` and shown: "the Online button can't be used for netplay ...").

**Needs the game [low].** That the 1on1 scene runs in MeleeLocal's sequence like the Normal one (its confirm and back codes, the
"Left: N" countdown and what it does at 0, any popup watchdog: 1.10's probe list), and the stage select and draw after it.

### 1.12 Sudden Death (0158)

The user (run 97): "Sudden Death doesn't allow players to move because netplay ends with the timer". Read in both exes (the same words;
`check_gameplay_sites.py`'s 0158 sites) [high unless marked]:
- The session's end is the first frame whose end finds the FighterManager's game-set byte (`[0x102F7024] +0xA8`) set. A tie at
  time-up sets it too (0x02E4FC4C, stb at 0x02E4FC60; called from 0x02860AD8, 0x02FD6444 and the battle object's game set 0x02FF86BC).
- The game then goes into Sudden Death **in the same battle**: no new battle seed (0x02D87E00 / 0x02FF69A8 not reached), so before 0158
  no new session: the pads read as Cemu has them, the other player's stand-in reads nothing and nobody could move.
- The battle's sequence runs its states from tables of (enter, update, exit) member functions at 0x1014B344 .. and 0x1014B964 ...
  **State 3's enter is 0x02FB8C30** (its only references: the data words 0x1014B38C / 0x1014B9AC). It calls 0x02FB8604: SETTINGS
  (0x23C bytes) copied to the sequence +0x13C, **SETTINGS +0x14 |= 0x00100000** (the Sudden Death bit; 0x02FB8760 - 0x02FB876C), each
  fighter re-made at 300 % (0x02FB8884 `li r22, 0x12c`); then 0x02FB89DC. Every way into Sudden Death passes here, whatever the rules
  (a Time tie, a timed Stock tie, a simultaneous last KO if the game sends that there [low: that route not read]): 0158 keys on it.
- The game-set byte's only clear, 0x02E4FC8C (+0xA7 / +0xA8 / +0xA9; callers 0x025ED088, 0x025ED130, 0x0282764C, 0x0285C410), isn't
  reached from state 3's enter, update or exit, and nothing else stores FM +0xA8 [medium: the byte may stay set into Sudden Death].
- Two other setters of the same bit (0x024214E4, 0x02422054) belong to another object, not the battle sequence.

0158: at that enter, after a netplay match's session ended at its end, a new netplay session starts (the next logic step; the hello and
barrier again); no free countdown, its rollback window from `CEMU_SMASH4_NET_SD_FROM` (60); its end a game set seen after the byte
cleared. `docs/rollback-phase3.md`, "Run 98".

## 2. The Cemu side

**The overlay (Cemu at `29f2f1f`).**
- `LatteOverlay_pushNotification` (`LatteOverlay.cpp:51`) is today's way to put a line on screen (0125's "Netplay: DESYNC").
- `LatteOverlay_render` (`LatteOverlay.cpp:517`) draws Cemu's ImGui overlay. It is called from the scan-buffer copy
  (`LatteRenderTarget.cpp:974`), next to swkbd's and ErrEula's renders, so an ImGui window drawn there shows over the game.
- It is drawn only when the game presents a frame. So **the game thread must never block for the room** (hence the holds of 1.7,
  which return "nothing yet" and let the game run).

The room window: a small ImGui panel drawn from `LatteOverlay_render`, from a snapshot that the network thread fills under a
mutex:
- each slot's player name, fighter and costume (name strings from a table built from the UI id), ready / not;
- each player's stage pick, then the drawn stage;
- who sets the rules next;
- the ping;
- a line for each refusal or loss of the other side.

**How room messages travel.** Today the `Link` (UDP, S4NC control messages resent every 100 ms until acked; 0145's 'P' / 'Q'
pings and 'R' / 'S' / 's' start agreement) is opened at the first battle boundary. The room needs it from the moment Cemu starts:
- **The room link:** opened when `CEMU_SMASH4_NET=host` / `join` is set and the game is running. The hello is exchanged then (the
  hashes, read once per run, move from the first barrier to here), and 'P' / 'Q' pings run every second (the overlay's ping, and a
  lost peer after 10 s).
- The battle session then takes the same socket and peer (GekkoNet's adapter on the same Link), so nothing new is forwarded.
- New S4NC messages, each acked and resent like today's, each with a room sequence number so that a resent or late one is dropped:

| message | carries |
|---|---|
| room hello | the protocol, the slot (host 0, guest 1), the display name |
| slot pick | the D slot record (`0x80` bytes), the pad index, later R3's resolved block (PLAYERINFO `+0xE8` name, `+0x1CA` - `+0x29C`) and the controls |
| stage pick | D `+0x470` (12 bytes) |
| ready / not ready | a flag, the slot |
| rules | D `+0x458` (`0x18` bytes), MODE `+0x0A` (8) and `+0x12` (9), the stage and item switch bitsets |
| results | the ranks read at the results screen (both sides compute them; a difference is logged) |
| go | both ready, the shared seed for the stage draw |

- 4 players later: the same messages with a slot field and every pair connected (or through the relay); none of the message
  formats assumes 2.

**What the launcher hands Cemu.** The same environment the .bat files set today:
- `CEMU_SMASH4_NET=host` / `join`, `CEMU_SMASH4_NET_PEER`, `CEMU_SMASH4_NET_PORT` (the friends beta's milestone 4);
- new: `CEMU_SMASH4_ROOM=on` (the room; off keeps today's by-hand set-up) and `CEMU_SMASH4_ROOM_NAME` (the name the overlay shows
  to the other player; typed by the user, sent only to the peer);
- `CEMU_SMASH4_NET_RESULTS` (Rres: `auto` by default for host / join, `off`).

## 3. The start check (the descriptor)

**Today** (`docs/rollback-phase3.md`, Stage 2; `cemu/README.md` 0004 and 0125 - 0127):
- **The hello**, compared at the barrier: the protocol, the patch list, the build, GekkoNet's commit, the hashes of `/vol/code`
  and `/vol/content/patch`, the window, the input size, both seeds, the role and the pad (two sides on one pad refused). Shown but
  not compared: the pad's device type, the delay, the link settings, the input's source.
- **The match descriptor**: the G checksum at save point F0, every field it folds, and the fighters' kinds.
  - `rng`: the 4 RNG instances;
  - `speed`;
  - per fighter `f<i>`: kind, status, motion and frame, position, facing, kinetic energies, damage, shield;
  - `fighters` (the count);
  - `wp`, `c2`, `c3`, `it`: weapons, other objects, items;
  - `ground`: the stage's moving collision.
- **A mismatch** ends the session before GekkoNet starts, with every key that differs:
  - the log: "this side refused the other's: ..." / "the other side refused this one's: ...";
  - `smash4_net_result.txt`: "not started (refused and why)";
  - an on-screen notification.

**What it doesn't name today:**
- the costumes (only where they change a G field);
- which pad plays which slot;
- the name tag and its controls (a different layout for one slot is the same at F0 and desyncs at the first press);
- the custom sets (the stat floats change nothing at F0 until used);
- the rules that don't show at F0 (time vs stock, items' switches, handicap);
- the stage's form.

**Proposed (R1 onwards):** an explicit "match" key list in the descriptor, read at F0 from the structures of 1.2, so that a
mismatch says what differs in words. Per slot, from PLAYERINFO:

| field | offset |
|---|---|
| player kind | `+2` |
| UI id | `+0` |
| fighter kind | `+1` |
| costume | `+6` |
| team | `+5` |
| pad | `+9` |
| name index | `+0x2E`, and the control layout once found |
| custom flag | `+0x65` |
| equipment / specials | `+0x1CA` - `+0x1D3` |
| custom block | a hash of `+0x1D8` - `+0x29C` |

From SETTINGS: `+0x08`, `+0x14` (the mode byte), `+0x5C` - `+0x6C`, the bitsets `+0x70` and `+0x88`, and `+0xA8`.
From STAGESET: `+0x1810`, `+0x1918`, `+0x1919`.

The refusal prints, for example, `slot 1 costume: here 3, there 0`. In the room these can't differ unless a message was lost or
a write missed, so a refusal there is a bug report with its cause.

## 4. The plan, piece by piece

Each piece is one patch (or two), tested before the next. Tests:
- the Linux harnesses in `cemu/tests/`: `net_mapping_test.cpp` (Smash4Net alone, two sessions over loopback) and
  `rollback_store_test.cpp` (the probe with fake guest memory, two processes);
- two Cemus on one PC;
- then the user's runs.

### Rres: the results screen confirms only the local player (standalone; friend kit first)

- **What:** at a started session's end, clear PLAYERINFO `+0x54` bit 31 of the remote player's slot (1.6).
  - `CEMU_SMASH4_NET_RESULTS=auto` (the default for host / join) / `off`.
  - Not in replay or stress.
  - Not when the session was refused at the barrier (nothing was played).
  - One log line: `[net] results: slot N (pad P, the other side's) confirms by itself`. With it, a line listing PLAYERINFO slots
    0 - 7's `+2`, `+9` and `+0x54`, and each side's pad name, which settles the pad index mapping (1.4).
- **Proves:** each player confirms only themselves; the mapping `vpad0` → 0, `kpadN` → 2 + N.
- **Tests:**
  - `rollback_store_test.cpp`: fake PLAYERINFO entries. Only the remote human's bit is cleared; a CPU's and the local
    player's are left; nothing happens with `off`, in replay, or after a refused barrier.
  - The debugger probe of 1.6 first (no build).
  - Two Cemus: each results screen moves on with its own A only.
- **Risks:** a post-battle reader of bit 31 (records); a pad index that doesn't match the mapping (the log line shows it; the
  fallback is "every human whose pad isn't this side's own"). The fallback method (the pad unplugged) is kept as a setting value
  `unplug` if the write misbehaves.

### R1: the other player's slot written from a message

- **What:**
  - the room link (2) with the room hello and the slot-pick message;
  - the write at `0x02176C04`'s entry (1.4): slot 0 the host, slot 1 the guest, the rest none, pad entries from the hellos;
  - names and custom presets forced to none / default on both slots;
  - the descriptor's explicit key list (3).
  - Each player picks only their own fighter and puts anything in the other slot. If the other side's pick hasn't arrived at the
    confirm, the confirm is held (1.7's hook) or, in the first version, refused with a notification.
- **Proves:** the battle loads each side's own picks on both games (models, sounds, the results screen's panels), and the
  descriptor agrees. (This is the research doc's "first step", at the right address.)
- **Tests:**
  - `net_mapping_test.cpp`: the new messages over loopback with loss (acked, resent, late duplicates dropped);
  - `rollback_store_test.cpp`: D in fake memory; after the hook, slots 0 / 1 / 2-7 as specified on both sides from different
    local D's;
  - two Cemus: Mario (host) against Link (guest), each choosing only their own, three matches with rematches.
- **Risks:**
  - the hook address taken while D is being written (it is read only by the set-up; low);
  - the guest having joined the select from P1's position (the write moves records by owner, not position);
  - the select's banner needing the second slot filled (the user fills it).

### R2: the stage draw

- **What:** each side's stage pick (the stage select's result, D `+0x470` after state 2 / 3) is sent; the go's shared seed
  picks one of the picks (modulo the number of picks, the modpack's kinds up to `0x96`); the result is written into D `+0x470`
  on both sides before state 4's `0x03014E28`. The state-2 hold (1.7) waits for both picks.
- **Proves:** both games build the same stage (STAGESET `+0x1810`, the form, in the descriptor).
- **Tests:** the harness (draw determinism from the seed; both sides agree); two Cemus with different picks, ten matches, both
  stages drawn.
- **Risks:** "random" picks (`0xFE` / random index `0x030A9B54`): resolved to a stage on the picker's side before sending; custom
  stages (`0x64`) refused in the room; the form byte D `+0x478`.

### R3: names, controls and custom sets

- **What:**
  - the resolved block (PLAYERINFO `+0xE8` name, `+0x1CA` - `+0x29C`, `+0x65`) sent and written over the remote slot after
    `0x03014D3C` returns;
  - the controls after RE: who reads the name index from the fighter set-up (`+0xC`, from `0x02FE4000`), and where the layout
    lives. Then the layout is sent and the lookup made to return the sent layout for the remote slot.
- **Proves:** a player with a custom layout and a custom set plays them on both sides with no desync.
- **Tests:** the descriptor's keys equal; two Cemus with a jump-on-X layout and custom moves, the G lines equal through a match.
- **Risks:** the controls' lookup is not found yet (RE first; the probe: a Cemu memory-read breakpoint on a name entry's layout
  bytes during a battle); custom stats read from elsewhere than PLAYERINFO (the G lines catch it).

### R4: ready states, the overlay and the non-blocking holds

- **What:** the ImGui room window (2); ready / not ready from the select's confirm and back; the state-1 and state-2 holds
  (1.7); the other slot shown live in the select (after RE of the select's slot UI state, else only in the overlay).
- **Proves:** nobody starts alone; the screens never freeze while waiting.
- **Tests:** the harness (the ready / go exchange with loss and a side that leaves mid-select); the store test's hook returns 0
  until the go; two Cemus, one side waiting a minute in the select (the overlay keeps updating, the ping shows).
- **Risks:** `0x030CB3C8` consuming the result (the cheapest probe: a Cemu breakpoint at `0x02176D10` with `r3` = 2, skipped so
  that the function runs again next frame; does it return 2 again?); the select's input after its confirm.

### R5: the rules hand-over

- **What:** the creator is the rule setter for the first match; after each match, the last-placed human (1.5; ties by the
  seed). Only the setter can open the rules (state 1 result 4 turned to 0 for the other); their rules are sent and written
  (1.7) on the other side before the set-up.
- **Proves:** both sides play the setter's rules (SETTINGS keys in the descriptor).
- **Tests:** the harness (who sets next from given ranks); two Cemus: a time match set by the host, the guest loses, the guest's
  stock rules next.
- **Risks:** the item-switch bitset's source for `0x030135E0` (if not in D / MODE, SETTINGS `+0x88` is overwritten after
  `0x03013858` instead); the rules scene writing the save (it is the setter's own save, as in With Friends).

### R6: the rematch loop

- **What:** after the results, both sides are back in state 1 (the game's own path, `0x021773A8`); the room clears the ready
  states, keeps the picks, and announces the next rule setter. The room link stays up between matches; a lost peer ends the room
  with a notification.
- **Proves:** ten matches in a row without restarting Cemu.
- **Tests:** two Cemus, ten matches; the harness for a peer lost between matches.
- **Risks:** a session's teardown leaving the link in a state the next hello doesn't expect (the room sequence numbers reset per
  match).

### R7: connecting without a VPN and without servers (after the friends beta; with the lobby)

The user's requirements (2026-12-10): no VPN or LAN-type link, no servers of ours, and no IPs that are easy to see or that
players have to share openly. The IP doesn't have to be fully hidden: as in Smash 4's own online, each PC's network
connection has the other's address.

- **Invite codes:** the host's Cemu makes a short code holding its addresses (public IPv4 + port, IPv6 if any), scrambled
  (not plain text) and with a checksum, copied to the clipboard (e.g. `SM4-K7QX-M2PA-9TRD-H4WE`). The guest pastes it;
  usually that's enough. Only when the host's port didn't open does the guest's window give a reply code (its own
  addresses) for the host to paste, for the simultaneous send below. A code is valid only while that room is open (a room
  id in the code; a new one each time you host). No IP is ever shown in the UI or logs; they only say "host" and
  "guest". The first version uses a small Cemu window for the codes; an in-game screen can come with the lobby.
- **Router port opening:** UPnP-IGD (miniupnpc, BSD), with NAT-PMP / PCP as a fallback. It maps UDP 7000 (GekkoNet)
  and 7002/7003 (match link), reads the external IPv4 from the router, and removes the mappings when the room closes.
- **IPv6:** when both sides have a global address, both send to each other at once (the address of each is in the codes),
  which gets through stateful home firewalls with no server. The same simultaneous send is tried for IPv4 when the router
  won't map but both NATs keep the port.
- **Fallback:** when nothing connects (CGNAT on both sides, UPnP off), a plain message says so: swap host, or use Radmin.
- **Not in scope:** a relay (the only way to hide the IP fully) brings servers back; left out unless asked for.
- **Check first:** the host must reply to the source address and port the guest's packets come from, not the address in
  the code (also needed for manual port forwarding).
- **Estimate:** about a week.

**Decision (2026-12-10): build R7 on iroh, as SF4 Ember Netplay does** (n0's QUIC peer-to-peer library, MIT / Apache-2.0).
The invite code carries the host's iroh node ID (a public key), not an address; iroh finds the peer, hole-punches, and falls back
to n0's free public relays (rate limited under heavy use; ours is light), which also hides the IPs. That replaces the UPnP /
IPv6 / simultaneous-send pieces above; the code UI, the per-room codes and the "no IP in the UI or logs" rule stay. Plan: a
Rust staticlib with a small C API (open a room, connect with a code, send / receive datagrams) linked into Cemu; a
GekkoNet `GekkoNetAdapter` and the match link over it. First a stand-alone test (no game, its own workflow):
`docs/iroh-spike.md`. Estimate with the test: about two weeks, after the friends beta.

## 5. What needs the game, and the cheapest probes

| question | probe (cheapest first) |
|---|---|
| Rres works (bit 31 → the remote panel doesn't wait) | Cemu's debugger: clear the top bit of `0x104728DC` / `0x10472C7C` during a local 2-player match; the results need one A (1.6) |
| the pad index mapping (`vpad0` → 0, `kpadN` → 2 + N) | the same session: read PLAYERINFO `+9` (`0x10472891`, `0x10472C31`) with P1 on the GamePad and P2 on a Pro Controller |
| a D write at `0x02176C04` loads the written fighters | Cemu's debugger: a breakpoint at `0x02176C04`, change D slot 1's SEL `+7` (`0x1048BDCC + 0x80 + 0x18 + 7` = `0x1048BE6B`) to another UI id, continue; the battle has that fighter |
| the CSS result can be held | a breakpoint at `0x02176D10` with `r3` = 2: set `r3` to 0 once, continue; next frame, does `0x030CB3C8` return 2 again? |
| last place | after a 1-stock match, read `0x10475A18 + 0x28 + 0x14` and `+ 0x24CC + 0x14` (the two ranks) |
| the stage pick's encoding | a breakpoint at `0x03014E28`: read D `+0x470` - `+0x47B` after picking Battlefield, Omega, random |
| the controls' lookup | a name with a swapped layout; a read breakpoint on that name entry's layout bytes during a battle |
