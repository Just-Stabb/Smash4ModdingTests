# Name tags and controls in netplay: research

Code reading of the game's executable for the rollback netplay room (`docs/room-design.md` 1.4: "Controls are still open"). It
covers where the name tags live, where the battle applies a player's control layout, how the real online mode handles remote
players, where names are drawn, when name data is written back to the save, and a design for our netplay.

Every address was read in vanilla v288 (`cross_f_v288.rpx`) and in the modpack's `be400445_got_hit.rpx`. Every function this
document names has the same code words in both, except where noted. The one difference is the input manager's two calls to the
mapping dispatcher (`0x030B9AB0` / `0x030B9B00`), which `tools/smash_button_cave.py` wraps in the modpack. The vtable slots named
here (`0x100A1AB4`, `0x1014B30C`) also hold the same words in both.

Confidence: **high** = read in the code, with a single reading; **medium** = read in the code, but the meaning comes from context;
**low** = inferred.

## The short answer

- **The controls key is not the name index (SEL `+1`).** The battle looks up the control layout by **PLAYERINFO `+0x26`**, a
  name-table id (0 - 0x77; 0x78 = none). It comes from **MODE `+0xB58 + slot x 0xC`, byte 1**: the pad entry, through PSEL `+0x121`.
  0148 sets SEL `+1` to 0 but moves the pad entries, byte 1 included. A named layout on either PC therefore still gives the two
  games different controls for that slot. See 6.1.
- **The layout is copied into the input manager once, at battle start** (and again if a controller is unplugged or plugged in).
  It is not looked up every frame. `0x030195F8(PLAYERINFO)` copies each human slot's 0x3C-byte record into the input manager
  (`[0x102F7038] + 0xC + slot x 0x3C`). Every frame the manager maps the raw pad through that copy. So a hook on the copy (or
  writing the copy) is enough, and the save is never touched.
- **The real online mode sends input frames that are already mapped**: 4 bytes a port (action bits and stick), written
  into the manager's frame array (`+0x314`). So each console applies its own player's layout before sending, and the remote layout
  is never needed. Our netplay sends raw pad records, so the remote player's layout must be sent once and installed on both PCs.
- **Names are text, not save indexes.** The name over the fighter and on the results screen comes from PLAYERINFO `+0xE8`. That
  field is copied from the D slot's SEL `+0x44` text. A name that isn't in this console's save already works by writing that text
  into the D slot, which is how With Friends does it with its synced D.
- **The save is written at the match end** (per-name records) only for slots whose PLAYERINFO `+0x26` is not 0x78. Keeping
  0x78 in both netplay slots' pad entries is the guard.

## 1. The name tags in memory

| what | where (confidence) |
|---|---|
| the table | **`T = [0x1048EC94]`**: the word at 0x10470D00 + 0x1B0CC + 0x2EC8, returned by `0x03008BD8()` (high) |
| set | `0x0300C428` (`stw r29, 0x2EC8(r12)`), from the save layout `0x030CA480`: **T = save buffer + 0x27388**. The next section starts at + 0x20EB88, which is exactly 120 x 0x4100 (high) |
| entries | **120 (0x78), 0x4100 bytes each**. Entry `id` = `T + id x 0x4100` (`0x030C8EA4`: `mulli r0, r4, 0x4100`). `0x0301AD74(id)` returns the entry, and `0x0301ADE0` checks `0 <= id < 0x78` (high) |
| none | **0x78**: the default in MODE's pad entries (`0x02FFB118`, `0x02FFC2E4`), and the test in `0x030195F8` / `0x030194E0` / the records code (high) |

**An entry** (`T + id x 0x4100`):

| offset | field (confidence) |
|---|---|
| `+0x0000` | **the name**: UTF-16BE, at most 10 characters plus the terminator, 0x16 bytes. `0x0301ADE0` copies 0x16 bytes, and the setter `0x030C8C04` refuses more than 10 characters. An empty name (`lhz == 0`) means the slot is unused (high) |
| `+0x0016` | 10 u16 counters, incremented with saturation by `0x030C8C7C(i)`. The match-end records increment the counter of the pad's type (pad state `+0x7C`): the games played per controller type (medium) |
| `+0x002C` | 0x51 (81) records of 0xCC bytes, one per fighter (`0x030C8CB4`, used by the match-end records). 0x2C + 81 x 0xCC = 0x40B8 (medium) |
| `+0x40B8` | **the controls, 0x3C bytes** (`0x030C8CFC`). The record laid out in `docs/native-notes.md` "Controls settings": GC `+0x00` (12 bytes, Tap Jump at `+0x0B`), REMOTE `+0x0C`, FREE_STYLE `+0x14`, STANDARD `+0x21` (Tap Jump / the modpack's stick clicks at `+0x2D`), CTR `+0x2E` (Tap Jump `+0x3A`), A+B smash flags and the modpack's Stick Smash bits at `+0x3B` (high) |
| `+0x40F4` | flag word: **rumble per pad type**: bit 15 GC (`0x030C8D2C`), 14 REMOTE (`0x030C8D50`), 13 FREE_STYLE (`0x030C8D74`), 12 STANDARD (`0x030C8D98`), 11 CTR (`0x030C8DBC`), with setters next to each getter. `0x03021790(id, pad type)` picks the bit: type 1 / 9 → CTR, 2 / 6 → STANDARD, 3 → REMOTE, 4 → FREE_STYLE, 7 → GC (medium: rumble is the likely meaning; the bits feed PLAYERINFO `+0x28` bit 22, which `0x03019594` hands to the pads) |
| `+0x40F8` - `+0x40FF` | not read here (low) |

**The default record** (the "no name" layout, `0x1014F2C0`, 0x3C bytes, the same in both exes; `0x03021154` copies it):
`03 03 04 0a 0b 0c 00 01 05 02 02 01 | 01 00 05 09 03 04 02 04 | 0a 0c 0b 00 01 04 03 02 02 04 03 00 01 | 03 03 04 04 0a 0b 0c 00 01 05 02 02 01 | 04 03 03 04 0a 0b 0c 00 01 05 02 02 01 f0`
(Tap Jump on, A+B smash on for every type) (high).

**How a slot picks an entry.** Two indexes are involved, and only one of them selects the controls:

| index | path | used for (confidence) |
|---|---|---|
| **MODE `+0xB58 + slot x 0xC` byte 1** (the pad entry; byte 0 is the pad index) | `0x0301491C`: → PSEL `+0x121` → `0x03012D34`: → **PLAYERINFO `+0x26`** | **the control layout** (2.), the rumble bit (`0x030194E0`), the match-end per-name records (5.) (high). Reset to 0x78 by `0x02FFC2E4`. On a controller join, `0x02FFC30C(MODE, slot)` sets it from MODE `+0xDBC + slot x 4` (callers `0x0290C798`, `0x029E4050`) (medium: which character select step writes it when a name is picked was not traced; probe P2) |
| D SEL `+1` (1-based; 0 = none) | `0x028E20C0` → `0x02FFC8E4(MODE, n)` = byte `[MODE+0xB2C][n - 1]` (count MODE `+0xB28`; the table is built by `0x027FAEF4`) → PLAYERINFO `+0x2E` | copied into the fighter's set-up (`0x02FE4000` → `+0xC`) and the fighter creation parameters (`0x02FCCB70` / `0x02FCCD4C`, next to `+0x2D`). Not the controls (medium); its use in the fighter was not found (low) |
| D SEL `+0x44` (the name **text**, UTF-16) | → PSEL `+0x5C` → PLAYERINFO `+0xE8` (`0x03013164` - `0x0301317C`) | the name drawn (4.) (high) |

## 2. Where the battle applies the layout

**The input manager** is `[0x102F7038]`:
- `+0x00`: the mode (0 = map local pads; set by `0x030BA1C8`);
- `+0x0C`: the per-port config, **8 records of 0x3C bytes**, port = PLAYERINFO slot;
- `+0x0C + 0x1E0`: the mapping state, 9 bytes a port;
- `+0x0C + 0x2C8 + port x 4`: a word derived from each record;
- `+0x2F4 + port x 4`: the pad id;
- `+0x314 + port x 4`: the frame's 4-byte input (u16 action bits, s8 stick X / Y).

Fighters read only that input frame (pad source `0x02C1B80C` → `0x030BA208`). (high)

**Every frame** (`0x030B9A38`, mode 0): for each port, `0x030B8F08(mgr + 0xC, port, mgr + 0x314 + port x 4, pad, ...)` maps the
pad state through the **copy** at `mgr + 0xC + port x 0x3C`. Nothing per frame reads the save table (high).

**The copy is made by `0x030195F8(PLAYERINFO)`** (high):
1. `0x030B6AF8(mgr + 0xC)`: every port's record is set to the default.
2. For slot 0 - 7, if PLAYERINFO `+2` is 0 (human), or 1 (CPU) with a particular fighter status (0x1E; not relevant here):
   - `+0x26 != 0x78` → `0x0302278C(id)` = `T + id x 0x4100 + 0x40B8`;
   - `+0x26 == 0x78` and the pad index (`+9`) is 0x11 - 0x18 (3DS) → `MODE + 0xBBE + (pad - 0x11) x 0x3C` (`0x02FFB5D8`);
   - otherwise the default.
   Then **`0x030B976C(mgr, slot, pad, record)`**:
   - `0x030B96A8` sets the port's pad (`+0x2F4`);
   - **`bl 0x030B6B74` at `0x030B97A0`** with `r3 = mgr + 0xC`, `r4 = slot`, `r5 = record` copies the 0x3C bytes to
     `r3 + slot x 0x3C`, then computes the word `r3 + 0x2C8 + slot x 4` from the REMOTE taunt bytes `+0xC` - `+0x13`;
   - other slots: `0x030B96A8(mgr, slot, -1)`.

**When it runs** (high for the calls; medium for "battle start"):
- **At the battle's start**: the battle mode's vtable slot 73 (`0x02FF6A28`; in `0x100A1AB4` and 23 other mode vtables) →
  `0x02FC2348` → `0x030195F8` (`bl` at `0x02FC23C0`). This is after PLAYERINFO is built (`0x02176C04` → `0x03014D3C`) and
  after `0x03014E28`.
- **Again on a controller change during the battle**:
  - per frame, `0x02FF853C` → `0x030B998C` (when mgr `+0x47F`; mode `+0x484` = 1 → `0x030B9428`, 2 → `0x030B97C0`);
  - `0x030B9428` checks each human slot with PLAYERINFO `+0x54` bit 31;
  - when a pad's state changed, it calls `0x0301972C` → `0x030194E0` (rumble bit) + `0x03019594` + **`0x030195F8`** again.
  - It is skipped when SETTINGS `0x02FFA5B0` or `0x02FFA9F8` say so (the replay flag at SETTINGS `+0x14`, or mode type 0x24).
- Also called from the Controls menu (`0x021B65F8`) and `0x0222E650`. Neither is in the battle.

So **the best case holds**: the layout is copied into a per-slot battle struct (the input manager's config) when the match is set
up. Installing the other player's record there, through the same copy, is enough. Neither the save nor PLAYERINFO needs the layout.

## 3. How the real online mode handles remote players

- **Inputs:** the online mode receives **mapped** frames.
  - `0x030B9F6C` (the manager's update): mode 0 maps the local pads (`0x030B9A38`); mode 2 is a single fixed port
    (`0x030B9B74`); other modes read per-port queues of 4-byte frames (`0x030B9C10`, mgr `+0x334 + port x 0x24`).
  - Then the net-sync object (`[0x102FDCFC]`, code `0x02A48xxx` - `0x02A4Axxx`; mgr `+0x46C`) runs: `0x030B9D54` → `0x02A49194`
    writes the received frames (a port bitmask plus 4 bytes per port) **straight into mgr `+0x314`**.
  - So each console maps its own player's pad with its own name's layout and sends the 4-byte result. The remote's layout is never
    needed on the receiving console. Smash replays store the same frames (`tools/smash_button_cave.py`: "the setting is part of
    the input frame, so replays and online inputs stay as played").
  - (medium-high: the receive path is read; the send side and the mode values are read from the update's structure, not traced.)
- **Names:** With Friends builds PLAYERINFO with the same `0x0301491C` / `0x03012D34` (`0x03015844`, from the network-synced D
  copy at `0x104FC094`). So a remote player's name is **the text in their D slot's SEL `+0x44`**, carried in the synced D record.
  The receiving console doesn't look it up in its own save. (high for the path; medium that the synced D carries the sender's
  text.)
  - With Friends also copies four 0x2A-byte strings into PLAYERINFO `+0x2F6` / `+0x320` / `+0x34A` / `+0x374`, from a
    profile object (`0x030C73F0`; getters `0x030C64A4` / `0x030C64D0` / `0x030C6528` / `0x030C64FC`). This is done for the local
    slot and the slots `0x02909B18` names. These are probably the account / Mii strings (low). We don't need them.
  - The battle's name getter returns an empty name when SETTINGS `0x02FFA5B0` (the replay flag) or `0x02FFAAE8` (mode type 0x27)
    is set. This is likely how With Anyone hides names (low).

**So the game's path for "a name tag that isn't in my save" is the D slot's text. For controls it has no path at all, because the
online mode never needs the remote's layout.**

## 4. Where the name is drawn

| where | reads (confidence) |
|---|---|
| over the fighter (`ui/info/name/`, `0x02675A14`: vtable `0x10087EF0` slot 4 → `0x02675C60`) | `0x02FFD9F8(_, slot)`: PLAYERINFO `+0xE8` when `+0xE6` (has a name) is set, else an empty string (`0x1014EA50`); empty in replays / mode 0x27 (high for the getter; medium for which UI element it is) |
| the results screen's panels (`0x02180C54`, call at `0x021811C8`) | `0x02FFD994(_, slot)` = PLAYERINFO `+0xE8` (high) |
| the RESULT records (`0x02FD3508`, at match start) | PLAYERINFO `+0x54`, and a word from `+0xE8` (`0x02FD36DC`: `addi r7, r29, 0xE8`; its use not followed) (low) |

PLAYERINFO `+0xE8` is a 0x40-character (0x80-byte) UTF-16 buffer: the next field is at `+0x168`, and `0x0337A6C4` is a
wide-character copy with a count of 0x40. room-design's "0x40 bytes" should read "0x40 characters" (high).

`0x03012D34` fills `+0xE8` / `+0xE6` like this:

| player | `+0xE8` | `+0xE6` |
|---|---|---|
| human (SEL `+6` = 2) with a name | PSEL `+0x5C` | 1 |
| human without a name | "MmelChara_47" + number | from `0x02FFA69C` |
| CPU | "MmelChara_45" + number | 0 |
| amiibo | the amiibo's name | 0 |

(high)

The damage panel's name element was not traced separately (low). Probe P6 shows whether it follows `+0xE8`.

## 5. When the game writes name-tag data back to the save

- **At the match end**:
  - the battle mode's vtable slot 150 (`0x02FBB8C8`, in `0x1014B30C`) → `0x02FBB544` → `0x02875124`;
  - → `0x02874004` / `0x02874134` → **`0x02873BD0`** (and `0x028754F8` from slot 150 of two other mode vtables).
  - For each RESULT record (`0x10475A18 + 0x28 + slot x 0x24CC`) that is human, played, and has **RESULT `+7` != 0x78**:
    entry = `0x0301AD74(RESULT +7)`, the pad-type counter `+0x16 + type x 2` is incremented (`0x02873EA0`), and the fighter
    record at `+0x2C` is updated (`0x02873EA8`).
  - **RESULT `+7` = PLAYERINFO `+0x26`**, copied at the match start by `0x02FD3508` (`0x02FD361C` / `0x02FD3624`).
  - (high for the gate and the copy; medium for "match end".)
- These writes go into the save buffer in memory, which the game later writes to disk with its normal save (when the save
  happens was not traced: low).
- The Controls menu's save natives (`save_parameter_*`, `0x021B53DC` / `0x021B5568` / `0x021B56F4` / `0x021B588C`) write the
  table, but only from that menu.
- **Guard:** if both netplay slots' PLAYERINFO `+0x26` is 0x78, nothing at the match end touches the name table, on either PC.
  The design below never writes the table. It only reads its own player's entry, on the sender's own PC.

## 6. A design for our netplay

### 6.1 What 0148 does today, and the gap

0148 (`RbF2Write`) copies the host's D slots with SEL `+1` (D slot byte `0x19`) set to 0, and moves the guest's own pad entries
(MODE `+0xB58`, all 0xC bytes) into the host's slots. **Byte 1 of a pad entry (the controls id) moves with it:**
- On the guest, the guest's slot gets the guest's own name id. On the host, that slot gets whatever the host's stand-in entry holds.
- The same holds the other way for the host's slot.
- If either player picked a name with a non-default layout (or Tap Jump off), the two games map that slot's raw pad differently
  from frame 0.
- The descriptor won't name the cause: the first press diverges.

(medium-high: read from the code paths above and 0148's source; not seen in a run.)

Until 6.3 is built, **0148 should also write MODE `+0xB58 + s x 0xC + 1` = 0x78 for every netplay slot on both sides**. That is
today's "no name, default controls" rule made real.

### 6.2 The two options

- **A (fits today's raw pad records):** send each player's 0x3C-byte record and name once, before the battle, and install both
  records in both games' input managers through the game's own copy. Both games then map both raw pads the same way.
- **B (the real online mode's way):** send the mapped 4-byte input frames (mgr `+0x314 + port x 4`) instead of the 32-byte raw pad
  records. Each side maps its own pad with its own save, and no layout is exchanged. But GekkoNet's input, the pad virtualization
  (0126 / 0127) and the tape / replay format all change, and the manager's queue mode would be driven by hand. That is too big for
  this build.

**A** is recommended.

### 6.3 Design A, step by step

**Each side's own block (the "N" message on 0148's match link, sent at this side's `0x02176C04` entry, resent until acknowledged):**

| field | size | source on the sender's PC |
|---|---|---|
| slot | 1 | this side's player slot (host 0, guest 1) |
| controls id | 1 | MODE `+0xB58 + ownSlot x 0xC + 1` (0x10488240 + 0xB59 + ...), read at the `0x02176C04` entry before 0148 writes anything |
| controls record | 0x3C | the record `0x030195F8` would install for this slot: id < 0x78 → `T + id x 0x4100 + 0x40B8` (T = `[0x1048EC94]`); else the default at `0x1014F2C0`. A 3DS pad (index 0x11 - 0x18) → MODE `+0xBBE + (pad - 0x11) x 0x3C` |
| rumble flag | 1 | `T + id x 0x4100 + 0x40F4`, the bit for this side's pad type (optional, display only; see below) |
| name | 0x18 | this side's D slot SEL `+0x44` (D `0x1048BDCC + ownSlot x 0x80 + 0x5C`), UTF-16, at most 10 characters |
| hash | 4 | of the above, for the descriptor |

**Writes, on both sides, the same values:**

1. **At `0x02176C60`** (after `0x030133FC`; before `0x03014C34` / `0x03014D3C` build PSEL and PLAYERINFO). 0148's host already
   holds here, and the guest is past its own hold. Wait (bounded, as 0148's hold) for the other side's N, then for each netplay
   slot s:
   - D `0x1048BDCC + s x 0x80 + 0x5C`, 0x18 bytes = that player's name. → PSEL `+0x5C` → PLAYERINFO `+0xE8`, `+0xE6` = 1: the
     name over the fighter and on the results, from the game's own copy.
   - D slot byte `0x19` (SEL `+1`) = 0, as 0148 does now (PLAYERINFO `+0x2E` = 0 on both sides).
   - **MODE `0x10488240 + 0xB58 + s x 0xC + 1` = 0x78.** → PLAYERINFO `+0x26` = 0x78 on both sides. With it:
     - `0x030195F8` installs the default record, unless the hook below takes over;
     - RESULT `+7` = 0x78, so the match end writes no name record into either save;
     - the rumble bit (PLAYERINFO `+0x28` bit 22) is the default on both sides.
   - No deadlock: the guest sends its N at its `0x02176C04` entry, before it holds for the host's M; the host waits for that N
     here, before it sends M.
2. **The install hook at `0x030B97A0`** (`bl 0x030B6B74` in `0x030B976C`; r3 = mgr + 0xC, r4 = slot, r5 = record):
   - in a netplay battle and r4 = a netplay slot, Cemu writes that slot's exchanged 0x3C bytes to `r3 + r4 x 0x3C` and sets
     `r5 = r3 + r4 x 0x3C`;
   - `0x030B6B74`'s copy is then a self-copy, and it computes the derived word (`+0x2C8 + slot x 4`) from the installed record;
   - this covers the battle start (`0x02FC23C0`) and every reinstall on a controller change (`0x030B9428`), with no scratch memory.
   - Keep the hook's 34-word check style. The words from `0x030B976C` to `0x030B97BC` and from `0x030B6B74` to `0x030B6C50` are the
     same in both exes.
   - An entry hook at `0x030B976C` that replaces r6 is equivalent, but it needs a guest buffer.
   - Without a code hook, write the record at `[0x102F7038] + 0xC + s x 0x3C` after `0x02FC23C0` returns and recompute the word.
     A controller change mid-battle would then revert it, so the hook is preferred.
3. **The check:** add a descriptor key "controls". At F0, hash the input manager's config for the netplay ports:
   - `[0x102F7038] + 0xC + s x 0x3C`, 0x3C bytes;
   - `[0x102F7038] + 0xC + 0x2C8 + s x 4`;
   - PLAYERINFO `+0x26` (must be 0x78) and `+0x2E`.

   A side without the hook, or with another record, is refused before GekkoNet starts, with "controls differ: P1 / P2". The names
   (PLAYERINFO `+0xE8`) can go in as an information-only key (they are display only).

**What the players get:**
- each player's own buttons, Tap Jump, A+B smash and the modpack's Stick Smash / stick-click settings: every one is in the
  0x3C-byte record, and the modpack's mapping code is the same on both PCs (the hello's exe hash);
- their name over their fighter and on the results on both PCs;
- the cost: no per-name records, counters, or rumble preference for netplay matches.

Rumble only drives the local pad. If wanted, each side could later set its own slot's PLAYERINFO `+0x28` bit 22 from its own
name. That is only safe if PLAYERINFO isn't in a compared region, so it is left out.

**The save is never written:**
- the table is only read, by the sender, for its own entry;
- both PCs keep 0x78 in the netplay slots (no match-end record);
- the name text goes into D, which is the character select's RAM state, not the save.

Whether D's slot text is kept into a later save, as the character select's remembered picks, was not traced (low). Probe P8
checks it.

## 7. Probes (Cemu debugger)

| # | what to confirm | how |
|---|---|---|
| P1 | the table and its layout (1.) | At the main menu, read `[0x1048EC94]` = T. T + 0 shows a name in UTF-16BE, and T + n x 0x4100 the n-th name. Change one button of that name in Controls and save. Exactly one byte in T + n x 0x4100 + 0x40B8 ... + 0x40F3 changes (GC A = byte +0x00 ... ) |
| P2 | the pad entry's byte 1 is the picked name | In the character select, pick name n for P1: `0x10488240 + 0xB59` becomes n's table id (T + id x 0x4100 holds that name). No name: 0x78. P1's byte is `0x10488D99`, P2's `0x10488DA5` (+0xC a slot). A write breakpoint on `0x10488D99` shows which code writes it on a pick |
| P3 | PLAYERINFO `+0x26` (2.) | In the battle, `0x10472888 + 0x26` (P1) = the id from P2 |
| P4 | the install (2.) | Breakpoint at `0x030B97A0` at the battle start: r4 = slot, r5 = T + id x 0x4100 + 0x40B8 (named) or a stack copy of the default. Unplug and replug a controller mid-battle: it hits again |
| P5 | the manager's copy | `[0x102F7038] + 0xC + slot x 0x3C` equals the record during the battle. Changing one byte there by hand (e.g. GC A → 1, special) changes that button in game at once |
| P6 | names | In a netplay match with 6.3's writes, the other player's name shows over their fighter, on the damage panel (if that panel shows names), and on the results screen |
| P7 | no save write | `0x10475A18 + 0x28 + s x 0x24CC + 7` = 0x78 for both netplay slots. A breakpoint at `0x02873E44` (`bl 0x0301AD74` in the records) isn't hit for them at the match end |
| P8 | D's text isn't saved | After a netplay match and a normal save, the local name list (T) and its entries' counters are unchanged, and the next local character select doesn't show the remote name on a slot |
| P9 | the online mode sends mapped frames (3.) | Optional: in a With Friends / replay match, a write breakpoint on `[0x102F7038] + 0x314` shows `0x02A49194` writing it |

## Addresses (both exes)

| | |
|---|---|
| name table | `[0x1048EC94]`, 120 x 0x4100; name `+0`, controls `+0x40B8`, flags `+0x40F4` |
| default record | `0x1014F2C0` (0x3C bytes) |
| input manager | `[0x102F7038]`: config `+0xC` (8 x 0x3C), mask words `+0xC + 0x2C8`, pad ids `+0x2F4`, frames `+0x314` |
| controls key | MODE `0x10488240 + 0xB58 + slot x 0xC + 1` → PSEL `+0x121` → PLAYERINFO `+0x26` |
| install | `0x030195F8` → `0x030B976C` → `bl 0x030B6B74` at **`0x030B97A0`** |
| battle start | mode vt 73 `0x02FF6A28` → `0x02FC2348` → `0x030195F8` (`0x02FC23C0`) |
| reinstall | `0x02FF853C` → `0x030B998C` → `0x030B9428` → `0x0301972C` → `0x030195F8` |
| name text | D slot `+0x5C` (SEL `+0x44`) → PSEL `+0x5C` → PLAYERINFO `+0xE8` (`+0xE6` flag) |
| name readers | `0x02FFD9F8` (over the fighter, `0x02675B9C`), `0x02FFD994` (results, `0x021811C8`) |
| save writes at the end | mode vt 150 `0x02FBB8C8` → `0x02FBB544` → `0x02875124` → `0x02873BD0`; gate RESULT `+7` (= PLAYERINFO `+0x26`) != 0x78 |
| online frames | `0x030B9D54` → `0x02A49194` → mgr `+0x314` |
