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
| 1 character select | `0x02176FAC`: "CharacterSelectNormalScene" (ctor `0x0204681C`), or the 8-player one | read at `0x02176D0C`: 2 (confirmed) → `0x02176C04`, then state 2; 3 → leave; 4 → state 7 (rules); 5 → state 8 |
| 2 | "StageSelectScene" (ctor `0x0223FC8C`) | read at `0x02176DBC`: 1 → back to state 1; 2 → state 3 |
| 3 | `0x02176FF0`: when `0x0301B858()` (the stage choice rule) says so, "StageSelectScene" again; else a random / ordered pick on RNG instance 1, written by `0x0290D1DC` | |
| 4 | `0x0217721C`: `0x03014638(mode)`, then **`0x03014E28`** (the stage), then "MeleeScene" and "SystemIngameCallScene" | |
| 5 | MeleeUnlockSequenceScene | |
| 6 | `0x021773A8`, after the battle: `0x030087D0` (records), back to state 1 (`+0xE8 = 3`) | |
| 7 | RuleSequenceScene (ctor `0x021F0CDC`) | |
| 8 / 9 | CharaMake | |
| 10 | RuleViewRuleSp | |
| 11 / 12 | SystemHandleError | |
| 13 | NfpViewComWriteFigure | |

Confidence: high for states 1 and 4 and their calls; medium for what states 2 and 3 split between them.

**`0x02176C04`, run once when the character select is confirmed (high).** This is the real match set-up:
1. It builds the rule object on the stack with `0x030144E4` and `0x0301347C`, from D `+0x458`.
2. `0x03013858(battle_mode, &rule)` builds SETTINGS. The battle mode, 5 (Smash) or 6 (8-Player), comes from `0x02176BB4`.
3. It calls `0x030133FC`.
4. It calls **`0x03014D3C(0)`**: for each slot 0 - 7, `0x0301491C(slot, &psel)` builds a PSEL record from D, then
   **`0x03012D34(slot, &psel)` builds PLAYERINFO[slot]**, then `0x03014584`.
5. It calls `0x03014C34`.

PLAYERINFO is built from D here and nowhere else in the local flow. The character select reads and writes D, never PLAYERINFO.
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
| `+0x6C` | the item frequency (high) |
| `+0x70` | the stage-switch bitset, 6 words (medium) |
| `+0x88` | the item-switch bitset, 6 words (`0x030135E0`) (medium) |
| `+0xA0` / `+0xA4` | floats, 1.0 (medium) |
| `+0xA8` | the seed: from rule `+0x1C` (D `+0x48C`), set again at `0x02832234`, `0x0285BD48`, `0x02C65CCC`, `0x031647FC` (high) |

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

The last-placed human is the one with the largest rank (medium). The room reads it at the results screen (or at state 6), and
breaks ties with the shared seed.

**Back to the character select:** state 6 (`0x021773A8`) returns to state 1 by itself after the results. Nothing to do (high).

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
| what it may change | after the battle, other code may read bit 31: the records saved at state 6 (`0x030087D0`), the unlocks. In the worst case the remote player's stats aren't counted in this console's records, which is right anyway (low: the readers of `+0x54` after the battle aren't all read) |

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
| the menu mode | MODE +0x68 (word): `0x02176B60` through `0x02FFB52C`; 0x31 Smash, 0x32 8-Player (`0x02176BB4` -> battle modes 5 / 6) | high |

Driving a panel from outside means calling `0x0204C188` with the select's own player objects and scene: not checkable without the
game, and a wrong object leaves a panel the select keeps. 0155 takes the route that calls nothing in the select: at its entry (0152's
hook, `0x0217750C`) the other player's place is written into D as a **CPU** (`+0x1E` = 0, its latest pick as `+0x1A` / `+0x1F`,
`+0x1C` / `+0x20`), the state the game keeps between matches when a CPU took part; one human then confirms with two entrants, and
the merge writes P2 as before. The live part is the lobby's notifications ('L'), not the panel. The stand-in's second job (the KPAD
channel the other player's records are read on) goes to a Pro Controller Cemu makes with no device (the game reads only a channel its
connect callback `0x033712E0` marked connected, `0x03371CF4`). So Controller 2 is no longer needed (`cemu/README.md`, "0155").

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
