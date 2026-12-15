# Stand Rush's start pause: what ASBR does, and how Smash 4 does it

The user, for Yuya (docs/yuya-moveset-plan.md, "Start pause"): starting a Stand Rush also briefly pauses the
rest of the game, as in ASBR. This page has two parts:

- **Part A** is what ASBR's Switch code does (`main`, read as data only).
- **Part B** is the design for the same thing in Smash 4 (written before it was built).
- **Part C** is what was built (Yuya phase 4): the command, the exe step, and how his side / down specials use it.

Each claim has a label:

- **read**: seen in the code, at the address given;
- **inferred**: follows from what was read, but was not seen directly;
- **open**: not known yet.

ASBR addresses are offsets in the decompressed exefs `main` (docs/asbr-stand-code.md has the layout: text at 0x0,
rodata at 0xAAF000, data at 0x13B1000). Smash 4 addresses are cross_f.rpx v288's, unless an executable is named.

## Summary

- **ASBR's pause** is the game's global hit-stop. Starting Stand Rush sets it to 15 logic ticks, and the game logic
  runs at 30 Hz, so the pause is **0.5 s, 30 frames at 60 fps**.
- **Who stops:** every character, Yuya and Highway Star included, and everything a character owns.
- **What plays:** a white tint on Yuya that fades, a common effect on his spine (most likely `ecmn_stand_rush00`),
  and sound 0x1043.
- **It is not "everyone but Yuya".** No exemption for the user exists in the code (part A.4). The user's wording
  ("everyone but Yuya and Highway Star") differs from ASBR here. The proposed command supports both, and the user
  should pick one.
- **The Smash 4 design** generalizes the world stop that Supamario's Ultra Instinct already ships (`ws_*` in
  `tools/supamario_ui_cave.py`, exe_v46z_ui10 on): no object steps on a stopped frame, and the owner can be let
  through.
- **The new command** is `World_Stop(Frames, Keep)` in Sm4shCommand's "Time & stage" group. It goes in a new cave,
  region `world_stop` 0x04C2D000 - 0x04C2E000 (after the exe chain's yuya_weapons).
- **Where it hooks:**
  - the same three game words as the existing world stop, by chaining in front of it;
  - two new weapon hooks, only for "keep his articles moving";
  - the command tables' fallback chain;
  - the clear-all chain.
- **Rollback:** every hook site and its state passes the rollback constraints (part B.5).

## Part A: what ASBR does

### A.1 How the rush starts (read)

The start is the action class `ccPlAct_StandRush_Start`:

- Its class info is registered at 0x2A1D38 (the object at 0x15ADC00, class-info vtable 0x149EE30).
- Its constructor is 0x2A17EC. It sets the vptr from [0x1521EE0] + 0x10 and keeps the owner at +0x358.
- The constructor also reads the param `standRushGauge` into +0x360, from the player's param store at +0x7588.
  This is the gauge cost, not the pause length.

The entry function 0x2A1904 makes five calls, in this order (x19 is the action, [x19 + 8] is the player):

| Address | Call | What it does |
|---|---|---|
| 0x2A1918 - 0x2A1920 | `mov w1, #0xf; mov w2, wzr; bl 0x25F814` | Posts a delayed message of type 0x14 with argument 15 into the player's queue at player + 0x25DF0 (ccPlayerDelayedFunction.cpp). **This is the pause.** |
| 0x2A192C | vt slot 0x1878 = 0x2AA7BC | The rush set-up, detailed below. |
| 0x2A1954 - 0x2A196C | vt slot 0x17E0 | Plays motion 0x29 `PL_ANM_BAS_NUT` when [player + 0x70C] != 0 (inferred: on the ground), else 0x6E `PL_ANM_BAS_FALL`. |
| 0x2A1974 - 0x2A197C | `mov w1, #0x1043; bl 0x26DAAC` | Plays sound id 0x1043. That 0x26DAAC is a sound call is inferred: it sits in the sndsys.cpp region at 0x536AB0. |
| 0x2A1984 - 0x2A19A0 | vt slot 0xD50(6, -[+0x360]) | Spends the rush gauge. |

The rush set-up, slot 0x1878 = 0x2AA7BC (read):

- It sets the rush flag, player + 0x25EE0 = 1.
- It turns off the Stand's follow and motion-follow.
- `0x1E232C(player + 0x84C, slot 1, {mode 1, rgb 1 1 1, strength 0.8, step 0.02, 0, 0, 0.8})` starts a white body
  tint (read).
  - It fades out in mode 1: 0x1E211C lowers the strength by step x 30 / fps each frame.
  - So it lasts 0.8 / 0.02 = 40 logic frames, about 80 frames at 60 fps (inferred).
  - Whether the fade continues during the pause is open.
- `0x44D18(player + 0x918, 0x36, "DEF", "trall", "spine1", 1, 0, 0, -1)` starts a common effect:
  - 0x44D18 formats the id with "%08x" (0x44054), so it looks the id up as a common effect category (read).
  - Inferred: this is category 0x36 on the `trall` / `spine1` bone, most likely `ecmn_stand_rush00`. That name
    appears only in launch_eff/ecmn.xfbin (`e\cmn\anm\ecmn_stand_rush00.max`). It is in neither `main` nor any PRM.
  - Open: the name-to-category table was not decoded.
- docs/asbr-stand-code.md question 6 calls this call 'a "DEF" sphere set'. Given the "%08x" lookup, it is most
  likely the effect instead.

What the entry does not have (read):

- no camera move, zoom or screen flash;
- no ME command. Yuya's PRM 4fgm01prm and Highway Star's 4hws01prm have no `PL_ANM_*STANDRUSH*` entry. ASBR's
  PL_ANM name table at 0x14AA368 (672 names) has only `DMG_RUSH` (0xF0), `DMG_RUSHUP`, `DEM_RUSH_*` (0x211 - 0x214)
  and `DEM_R_RUSH_*`.
- None of the time ME commands appears in SPA_S_10 / SPA_S_12 (the two rush moves):
  - `ME_GAME_SPEED_CHANGE` / `_RESET` (0xA7 / 0xA8);
  - `ME_CTRL_STOP_ON` / `_OFF` (0xAD / 0xAE);
  - `ME_TIMESTOP_*` (0xE1 - 0xE5);
  - `ME_TIMER_COUNT_STOP` / `_START` (0x10D / 0x10E);
  - `ME_SKIP_ODD_FRAME` (0x111).

  The command table is dumped by `python3 -I tools/asbr_switch_re.py MAIN me`.

The length, 15, is a literal in the code (`mov w1, #0xf` at 0x2A1918), not data. Other details:

- The update function 0x2A19A8 calls 0x23F49C, inferred to end the action when its motion ends.
- The can-start check is 0x2A19E8.
- 0x2AA894 is a twin of slot 0x1878 that is not in Yuya's vtable.

### A.2 The pause is the global hit-stop (read)

How the message becomes a pause:

1. The queue processor 0x25F2A8 switches on the message type, through the byte table 0xF1315C.
2. Type 0x14 (0x25F50C) calls the player's vt slot 0x1160 with the message's two ints, (15, 0).
3. Slot 0x1160 is 0x272320, in the player's, Highway Star's (0x13FBDF0) and the generic Stand's (0x13BC348)
   vtables.
   - It returns without effect when Frames < 1, or when a debug flag lookup (0x80C8A0, hash 0x48DC46AD) answers
     non-zero. Inferred: that lookup always answers 0 in retail.
   - Otherwise it tail-calls `0x2E71C(DuelManager + 0x1B3F8, 15, 0)`.
4. DuelManager is [[0x151C998] + 0xE30]. DuelManager + 0x1B3F8 is `ccDuelTimerManager`, whose update is 0x2E564
   (profiled as "ccDuelTimerManager::Update" at 0x30A388).

0x2E71C(mgr, n, force) is the setter of **counter B**, a 32-bit int at mgr + 0x1C:

- When force != 0, it writes pending flag + 0x14 = 1 and pending value + 0x18 = n.
- When force == 0, it does nothing if B >= n or the pending value >= n. Otherwise it writes the pending value as
  above.
- So an ask never shortens a running stop.

The update 0x2E564 handles counter B like this:

- It runs only when 0x622C40 is true (0x2E574). That is every other frame at 60 fps: the logic frame, from the
  frame counter at DM + 0x1B434 and the fps byte that 0x6153F0 checks.
- On such a frame, a pending value is copied into B and the pending flag is cleared (0x2E584 - 0x2E598).
- Otherwise B is decremented (0x2E600 - 0x2E608).
- Counter A (+0x10; setter 0x2E6E8, slot 0x1148) works the same way.
- The global slow-motion's countdown (+0x34, the speed at [[0x151C998] + 4]) waits while A or B is above 0
  (0x2E5D0 - 0x2E5DC).

Counter B is the game's **hit-stop**. The other callers of slot 0x1160, found with `vcall 0x1160`, are:

- the hit code 0x257C8C and 0x258154, with the hit data's +0x94;
- 0x233B34, which asks for 10.

So the Stand Rush start is a 15-tick global hit-stop: **15 ticks x 2 frames = 30 frames = 0.5 s at 60 fps** (read).
Before it starts, there is up to one more tick while the pending value waits for the next logic frame, plus the
delay of the delayed message. When that queue is processed in the frame is open.

### A.3 Who stops (read for the checks)

These vtable slots are the same functions in the player's, Highway Star's and the Stand's vtables:

| Slot | What it is |
|---|---|
| 0x1170 | stopped = own stop (+0x25D80, slot 0x1198) OR B > 0 |
| 0x1188 | stopped = own stop OR A > 0 OR B > 0 |
| 0x1190 | DM + 0x1B400 OR pending B |
| 0x1150 | resets B |
| 0x1158 | reads B |
| 0x1140 | reads A |
| 0x1168 | tests A > 0 |

Where they are used:

- The player update 0x249360 skips the action update (the action manager 0x23D844) when slot 0x1170 answers true
  (0x249578, 0x2499AC).
- On slot 0x1188 it also skips 0x249AC8. Inferred: that is the motion and physics step.
- The Stand's update checks the same slots (0x67BF4, 0x67C90).
- Projectiles and skill objects ask their owner (+0x5D50) through slot 0x1188 (e.g. 0x4D5A0). That this covers
  every one of them is inferred.

### A.4 Yuya and Highway Star freeze too

- No caller of slot 0x1160 passes an owner, and none of the checks in A.3 compares against one (read).
- Nothing else exempts the user: inferred. Every character is checked against the same global counter, and the
  rush entry sets no exemption flag.
- So in ASBR, Yuya, Highway Star and everyone else hold still for 0.5 s.
- What plays during the pause is Yuya's start effect, his white tint (whether it fades during the pause is open)
  and sound 0x1043.
- What is open: whether the stage, the camera and the round timer stop (they are not characters, and their updates
  were not read), and whether effects keep animating.

## Part B: the Smash 4 design

### B.1 Mechanisms compared

| Mechanism | What stops | What keeps going | Verdict |
|---|---|---|---|
| The Final Smash start (0x02772658) | The stage (0x0316505C) and effects with key 0x01080000 / mask 0xFF080000 (read). | Every fighter, item and projectile (no fighter freeze there, read). | No |
| Hitstop on each other object (StopModule vt +0x8C -> 0x0200DDB4) | Each object given it. | Projectiles, items, enemies and the stage, unless each is given it in turn. | Only as a second lock |
| SlowModule / Target_Time_Scale | Nothing stops; objects only slow down. The stage has no SlowModule. | | No |
| Time_Scale (the global slow) | Nothing stops; it also slows the user. | | No |
| Stage_Freeze On 2 / 3 | The stage, with a white screen while it lasts (docs/native-notes.md, v13). | Everyone else. | No |
| **The world stop** (`ws_*`, Supamario's Ultra Instinct, exe_v46z_ui10 on) | No object steps. The fill answers a slowed frame with a 1/100 rate, so motions hold still. Object effects (key bit 0x8000) pause. The stage update stops (+0xD0, no flash). Hits can't land, because the collision phases are skipped. | Sounds, the camera (inferred), stage effects without the 0x8000 bit, the HUD. The match timer is open. | **Yes: generalize it** |

The world stop has already been tested in game: Secret Sensation v12 - v14 (docs/native-notes.md, "Ultra Instinct
v10 - v14"). Its hooks are in every executable of the chain since exe_v46z_ui10, which includes be400445 and
c5f30431.

### B.2 The command

```
World_Stop(Frames, Keep)
```

**Frames** is in screen frames:

- N stops the rest of the game for N frames.
- 0 ends a running stop now.
- A new ask while a stop runs keeps the longer of the two: frames = max(remaining, N), as ASBR's setter does.
  The owner stays the first asker.

**Keep** is bits: what goes on moving while everything else stops.

| Bit | Meaning |
|---|---|
| 0 | Nothing keeps moving, this fighter included. This is ASBR's behaviour. |
| 1 | This fighter keeps moving: his steps run on a normal frame. |
| 2 | His articles keep moving: Luma / Highway Star, his projectiles. |
| 4 | His effects keep playing even while he is stopped. This lets the start flash play over a frozen scene, as ASBR's does. |

Bits 1 and 2 also keep his effects playing, as part of his moving.

**How it ends:**

- by itself after Frames;
- at `World_Stop(0, 0)`;
- at match end, quit, restart or a training reset (the clear-all chain).

A KO doesn't end it: the frames run out.

**Yuya:** the game script of his Stand Rush start status calls it at frame 1. The two choices are:

- `World_Stop(Frames=30, Keep=4)`: ASBR as read. Everyone freezes for 0.5 s, and his start effect plays.
- `World_Stop(Frames=30, Keep=7)`: the user's wording. Everyone but Yuya and Highway Star freezes.

The user should pick one. The difference is the A.4 finding above.

**MSC route (optional).** A request variable could be added, as `ws_step` polls TIMER_6: the step hook would read a
fighter's variable. Calling the command from the start status's game script is enough for Yuya, so this is left
out unless a case needs it.

### B.3 How it works

A new cave holds `wst_*`, in region `world_stop` 0x04C2D000 - 0x04C2E000 in tools/exe_layout.py, after
`yuya_weapons` (0x04C25000 - 0x04C2D000 is taken on the exe chain by acmd_vars, trail_guard, line_guard, kind_spill
and yuya_weapons); the text grows to 0x04C2E000. It holds:

- its state, `wst_data`:
  - +0 frames left;
  - +4 the owner fighter;
  - +8 the owner's object id;
  - +0xC Keep;
  - +0x10 the battle it began in ([0x102F732C]);
  - +0x14 the count of paused effect instances;
  - +0x18 the list of paused instances, at most 100 words.
- the code below.

The cave does not edit Supamario's cave: it is chained in front of it, the way later caves chain in front of
got_hit's (mewtwo_cave's `without()` / `line_test_cave.find` patterns).

1. **The fill: `wst_fill`.** Hooked at the frame state fill 0x02BFB97C. In the chain exes that word is now
   `b ws_fill`, and the builder reads whatever the word holds and replays it.
   - It first calls the previous fill: Supamario's ws_fill, or the game's.
   - While frames > 0, it counts down by 1 and forges the stopped frame: frame state [0x102F6C04] +8 = 1, +0 = 1,
     +4 = 0.01, answer 0.
   - The fill runs once per battle object world step (0x02BF2544, through tsu_frame), so one frame is counted per
     simulated frame in every battle mode, training included.
   - At 0 it runs `wst_end`.
2. **The fighter step: `wst_step`.** Hooked at 0x02E40B90 (now `b ws_step` in the chain exes).
   - When a stop runs and r3 is the owner with Keep bit 1, it saves the frame state, writes the normal frame
     (+8 = 0, +0 = 0, +4 = 1.0), calls the previous step and puts the frame state back. This is ws_step's own
     pattern.
   - Otherwise it calls the previous step unchanged.
3. **The second update: `wst_post`.** Hooked at 0x02E22454 (now `b ws_post`). Same as `wst_step`, for the
   fighter's second update. On a slowed frame that update only plays the motion (docs/native-notes.md, v14).
4. **His articles: `wst_wstep` and `wst_wpost`.** These are new hooks, used only for Keep bit 2. Both are inferred:
   - The weapon update entry is 0x02B73A68 (`mflr r0`; weapon vtable 0x100F7ADC). r3 is the weapon.
     [weapon + 0x1BF8] is the owner's object id (0x50000000 = none).
   - The weapon kind switch, `cmplwi 0x184` in v288 and `0x1BF` in be400445 / c5f30431, sends each kind to a
     wrapper that tests the frame state, e.g. 0x02BAD8C8, 0x02BADC08, and Tico's case 0x9A -> 0x02B74954 ->
     0x02BB35EC.
   - The candidate for the weapon's second update is 0x02B6B790 (`mflr r0`, weapon vtable +0x1C, the analogue of
     0x02E22454).
   - For a weapon whose owner id matches, the same normal-frame wrap is applied.
   - Highway Star is the `tico` weapon in Yuya's own kind (docs/yuya-build-plan.md), so he goes through this hook.
5. **Begin: `wst_begin`, on the first ask.**
   - It records the owner, Keep and the battle.
   - It pauses effect instances the way `ws_begin` does: key bit 0x8000, not paused, not +0x1A4, +0x19E = 1, listed
     (100 at most).
   - It skips the owner's EffectModule key when Keep has 1 or 4, and his articles' keys when Keep has 2. The key is
     [EM + 0x10] | 0x8000 (0x02C27E88).
   - It stops the stage with +0xD0 only. That means no white screen and nothing called (native-notes v13).
6. **End: `wst_end`.**
   - It unpauses the listed instances whose +0x19E is still set.
   - It restarts the stage (+0xD0 = 0), but only if a world stop running in Supamario's cave doesn't hold the stage.
   - It clears `wst_data`.
7. **Reset: `wst_clear`.** Chained at the end of the clear-all chain (0x02FB3498 -> tsu_clear -> ... -> the last
   link before `b 0x02FB349C`, found with `outline_cave.clear_tail`). It runs at match start / end, quit, rematch
   and training reset.
   - It sets +0xD0 = 0 the way tsu_clear does and zeroes `wst_data`.
   - It does **not** touch the listed instances: they may be gone after the reset.
   - Every hook also drops the state, without touching instances, when [0x102F732C] is no longer the battle the
     stop began in.
8. **The command.** World_Stop is registered by CRC (zlib.crc32 of "World_Stop") and index 3200, through the
   command tables' fallbacks (`line_test_cave.find`), chained in front of the latest cave that adds commands.
   - The handler resolves the calling fighter (find_self) and writes `wst_data`.
   - Frames 0 runs `wst_end`.

**How it combines with Supamario's world stop.** Both forge the same frame state. When both run, the frame is
stopped, and each lets only its own owner through. During a World_Stop Supamario's step does not run, so he cannot
start his own stop (inferred).

**Gotchas to document:**

- No hit lands during the stop, not even the owner's (Keep 1): the collision phases are skipped (native-notes v13).
  Stand Rush's start has no hitbox in its first 30 frames, so this does not matter for Yuya.
- Fighters' hitlag, hitstun and invincibility counters don't move, because their steps don't run.

### B.4 Hook and call addresses in the three executables

Read with tools/rollback/rpx_disasm.py and rpx_reloc_at.py. The game's code at these words is identical in all
three: only the words that are already hooked differ.

| Use | Address | cross_f v288 | be400445 | c5f30431 (current) |
|---|---|---|---|---|
| Frame state fill (wst_fill) | 0x02BFB97C | `mflr r0` | `b 0x04BE8820` (ws_fill) | `b 0x04BE8820` |
| Fighter step (wst_step) | 0x02E40B90 | `mflr r0` | `b 0x04BE88B8` (ws_step) | `b 0x04BE88B8` |
| Fighter second update (wst_post) | 0x02E22454 | `stwu r1, -0x528(r1)` | `b 0x04BE8A10` (ws_post) | `b 0x04BE8A10` |
| Weapon update (wst_wstep, Keep 2) | 0x02B73A68 | `mflr r0` | `mflr r0` | `mflr r0` |
| Weapon second update (wst_wpost, Keep 2) | 0x02B6B790 | `mflr r0` | `mflr r0` | `mflr r0` |
| Fill caller (not hooked, reference) | 0x02BF2568 | `bl 0x02BFB97C` | `bl 0x04BD4A00` (tsu_frame) | `bl 0x04BD4A00` |
| Clear-all (chain end) | 0x02FB3498 -> last link | original | tsu_clear -> ... -> gk_clear | same; the end is found by `clear_tail` |
| Command lookup / size / fetch | `line_test_cave` LOOKUP_HOOK / SIZE1 / SIZE2 | (no ext commands) | the chain's fallbacks | the chain's fallbacks |

- v288 has none of the chain's caves, so a v288 build would replay the original words. The project's builds go
  through the chain, so the real targets are be400445 and later (c5f30431, and the newer 4edb0479, whose file was
  not at hand).
- The builder must read each hook word as the input executable has it, and never assume it.

### B.5 Rollback analysis

| Constraint | How the design meets it |
|---|---|
| Fully deterministic | The stop is started by a script command at a game frame and counted by the fill, which runs once per simulated battle step. It reads no clock, input or host state, and every decision comes from the game state. A resimulated frame makes the same calls. |
| No input delay or buffering | Input is not touched. The stop doesn't read or hold input: stopped fighters' steps don't run, as in a hitstop. |
| Writable state only in the snapshot regions | `wst_data` is in the cave's own text region (0x04C2D000+), inside the `cave` snapshot (0x04B77E20 to the text end, cemu/README.md), as `ws_data` and `ts_data` already are. The paused flags (+0x19E) are in the effect instances, in the `eft` heap (rewound). Stage +0xD0 is in the stage object (root heap). The frame state is in .data (`data`). Nothing else is written. |
| No hooked or read word moves | Nothing moves. Three hooks reuse words that are already hooked (only their branch target changes; the address stays). The two weapon hooks are function entry words (`mflr r0`) replayed in the cave. The cave is new code in a new region. |
| check_gameplay_sites clean | None of 0x02B73A68, 0x02B6B790, 0x02BFB97C, 0x02E40B90, 0x02E22454, 0x02BF2568, 0x02BAD8C8 or 0x02BB35EC is a checked site, and none is within 0x40 of one (checked against its 3488 sites). |
| check_loaded_words clean | No import relocation at any hook word (`rpx_reloc_at.py`, exit 0 on all five hooks, in all three exes). It must be re-run on the built exe with the Cemu patches. |
| No hook on an import relocation | As above. |

One more rollback point: after a restore, `wst_data` and the instances' +0x19E come back together, because both are
snapshotted. The list's pointers stay valid, because the effect heap is restored with them.

### B.6 Implementation steps and size

| # | Step | Size |
|---|---|---|
| 1 | `tools/world_stop_cave.py`: wst_fill, wst_step, wst_post, wst_wstep, wst_wpost, wst_begin, wst_end, wst_clear, the command handler and fallbacks, `wst_data`. About 350 instructions, within the 1024 words of a 0x1000 region. Builder with `--rpx IN`, `--labels`, the `without()` reading of hooked words. | about 700 lines of Python and assembly |
| 2 | Add the `world_stop` row 0x04C2D000 - 0x04C2E000 to `tools/exe_layout.py`. | 2 lines |
| 3 | `tools/world_stop_test.py`: unicorn, with the game's code around each hook. The fill forges and counts; the owner's step and second update run normal frames; a weapon with his id steps; Keep 0 stops all; frames max on a second ask; clear and battle change; World_Stop(0). | about 400 lines |
| 4 | Sm4shCommand: GROUP / HELP / EXAMPLES in `tools/acmd_ext_help.py` (B.7), the command's parameter tooltips in the cave's command list, regenerate Events.cfg, rebuild, check that each example compiles and round-trips. | about 120 lines plus a rebuild |
| 5 | Docs: docs/acmd-extra-commands.md (a "World_Stop" section and the group table row), docs/native-notes.md (the hooks and what keeps running), cemu/README.md if a region list names regions. | medium |
| 6 | Yuya: World_Stop at frame 1 of the Stand Rush start status's game script; script names in ModAnimNames.txt if new. | small, once his rush statuses exist |
| 7 | Rollback checks on the built exe: check_gameplay_sites, check_loaded_words, rpx_reloc_at on every hook. Then an in-game test: 30 frames, Keep 0 and 7, training reset during a stop, a KO during a stop, Supamario's stop at the same time. | test round |

It ships inside the larger build; the caller decides the order.

### B.7 The Sm4shCommand entry (text to add; not built this round)

GROUP: add `World_Stop` to `('Time & stage', ['Time_Scale', 'Target_Time_Scale', 'Stage_Freeze'])` in
tools/acmd_ext_help.py line 32. Add this sentence to `GROUP_HELP[NEW_GROUP + ' / Time & stage']`:

> World_Stop stops the rest of the game for a few frames: every fighter, article, item and enemy, and the stage,
> while the one who called it (and, if asked, his articles) goes on.

HELP['World_Stop']:

```
## How it works
World_Stop(Frames, Keep) stops the whole game for Frames screen frames: no fighter, projectile, item or enemy
steps, their motions hold still, their effects pause, and the stage stands still (no white screen). Sounds, the
camera and the stage's own effects go on. It is the game's way of stopping everything but one object (the same
frame state a hitstop between two steps uses), from Supamario's world stop.
- Keep chooses what goes on moving: 0 nothing (this fighter freezes too), 1 this fighter, 2 his articles (Luma,
  projectiles), 4 his effects even while he is stopped (his start flash plays over a frozen scene). Add them: 7 =
  he, his articles and his effects.
- A second World_Stop while one runs keeps the longer one; the first caller stays the one who moves.

## Parameters in practice
- Frames: 30 = half a second. 0 ends a running stop now (Keep is ignored).
- Keep: 0, 4 (everyone frozen, only his effects play: a JoJo stand-rush pause), 1, 3, 5, 7.

## Gotchas
- No hit lands while it runs, not even the caller's: the game's hit checks don't run on a stopped frame. Start
  hitboxes after it ends.
- Stopped fighters' hitlag, hitstun, invincibility and timers don't count down while it runs.
- A KO doesn't end it; the match's end, a restart and a training reset do.
- Online (rollback netplay) it is part of the match: both consoles run it the same way.

NOT_VIEWER
Needs world_stop (tools/world_stop_cave.py) or later.
```

EXAMPLES['World_Stop']:

```
// Example 1: Yuya's Stand Rush start, as ASBR: everyone, him included, frozen for half a second while his start
// flash plays
FRAME(Frames=1)
World_Stop(Frames=30, Keep=4)

// Example 2: everyone but this fighter and his articles frozen for half a second (he and Highway Star go on)
FRAME(Frames=1)
World_Stop(Frames=30, Keep=7)

// Example 3: a time stop that he walks through, ended early by the move itself
FRAME(Frames=10)
World_Stop(Frames=180, Keep=1)
FRAME(Frames=70)
World_Stop(Frames=0, Keep=0)
```

The parameter tooltips belong in the cave's command list (as `('Stage_Freeze', 'h_sfreeze', [...])` in
acmd_ext_cave.py):

- Frames: "Screen frames the rest of the game stops for. 0 ends a running stop."
- Keep: "What keeps moving: 0 nothing, 1 this fighter, 2 his articles, 4 his effects. Add them."

## Open

- ASBR:
  - Whether the stage, camera, round timer and effects stop during the pause (their updates were not read).
  - Whether Yuya's tint fades during it.
  - The effect id 0x36's name (`ecmn_stand_rush00` is inferred).
  - When in the frame the delayed message is processed (0 - 1 ticks of extra delay).
- Smash 4:
  - Whether the match timer counts during a world stop (not seen in the notes).
  - Whether 0x02B6B790 is the weapons' second update as the fighter's 0x02E22454 is (inferred from the vtable slot
    only).
  - Whether every one of Highway Star's updates goes through 0x02B73A68 (Yuya's tico kind through weapon_expand).
  - What happens to effects listed as paused when a training reset destroys them. The design never touches the list
    after a reset, so they are only dropped.
- **Decided: Keep 4** (ASBR as read: Yuya and Highway Star freeze too; the user chose it).

## Tools

`tools/asbr_switch_re.py` gained four read-only subcommands, used for part A:

- `slot VT OFF..`: a vtable slot's function;
- `vcall OFF..`: every `ldr xN, [xM, #OFF]`;
- `imm IMM`: every `movz` of a literal;
- `me`: the ME_ command table at 0x13B6498.

Run them with `python3 -I`; they only read the image.

## Checked on the exe chain (review note)

The five hook words are the same on the current exe chain's output (39fa2062, Yuya phase 1) as on c5f30431:
0x02BFB97C `b` (0x49FECEA4), 0x02E40B90 `b` (0x49DA7D28), 0x02E22454 `b` (0x49DC65BC), 0x02B73A68 and 0x02B6B790
`mflr r0`. The region moved to 0x04C2D000 - 0x04C2E000: 0x04C25000 - 0x04C2D000 is taken on the chain.

## Part C: what was built (Yuya phase 4)

### C.1 The command and the exe step

- `World_Stop(Frames, Keep)` is in Sm4shCommand v1.7.47 (New Commands > Time & stage), with its help and three
  examples (each compiles and round-trips; `tools/acmd_ext_help.py`, Events.cfg regenerated).
- The cave is `tools/world_stop_cave.py`, exe chain step `world_stop` after `yuya_motions` (3b7c9f9c -> d88cfdda),
  region 0x04C2D000 - 0x04C2E000, trampolines 0x037EE4E0 - 0x037EE4F4; `tools/world_stop_test.py OUT IN`. The step
  after it, `yuya_stats`, gives d376fd4c (the executable phase 4 ships).
- Rollback, on d376fd4c: `check_gameplay_sites` 0 of 3597 sites differ, `check_loaded_words` 0 ERROR,
  `rpx_reloc_at` exits 0 at every hook and changed word (the five hooks above, 0x02F1DBE4, the trampolines,
  the four command-table fallbacks 0x04B90034 / 64 / 90 / B4, 0x04C1A074) in v288, be400445 and d376fd4c. The
  chain built twice gives the same bytes.

### C.2 How Yuya's specials use it

Yuya's side (SPA_S_10) and down (SPA_S_12) specials, Stand on, split Yuya and Highway Star when shield is pressed in
the Stand Rush window (anm 11 - 26 / 11 - 22: game 18 - 44.29 / 26.5 - 53.19, the last frame in):

1. Yuya's MSC (`fighters/yuya/yuya.c` `yy_rush_check`) sets VAR_30 = -1 (the cue) and VAR_31 = 1 (Highway Star goes
   on alone).
2. His game script (`tools/yuya_specials_acmd.py`: a `Float_Var_Compare(VAR_30, ==, -1)` block on every frame of the
   window, ground and air) answers: `World_Stop(Frames=30, Keep=4)` (everyone frozen, him included, his effects
   playing: ASBR's pause, part A) and VAR_30 = 1.
3. His effect script, on VAR_30 1, plays the start flash (the common smash flash 0x1000010 on his spine, joint 12: a
   placeholder for ASBR's `ecmn_stand_rush00`, effect 0x36) and sets VAR_30 = 2.
4. Yuya's MSC sees 2 (or waits 3 frames for it) and asks Wait / Fall: from then on he moves only (walk, run, jump,
   dodge, shield; the attack / special / grab / throw transition groups off) while Highway Star, held where he was
   (`weapons/tico.c` `yy_split`), finishes his attack with its own hitboxes and a hurtbox.
5. His attack's end (VAR_31 2) puts Yuya in Stand off. A hit on Yuya during it, or on Highway Star (his damage goes to
   Yuya, `DamageModule(9)`), does the same at once.

### C.3 Open

- The flash is a stand-in (ASBR's effect 0x36 and the white tint are not ported), and sound 0x1043 is not played.
- The game and effect scripts run in the order the game runs them: if the effect script ran before the game
  script on the answering frame, the flash would show after the pause rather than during it (not seen in game yet).
- `Keep=4` freezes Yuya too, as ASBR does; `Keep=7` would let him and Highway Star move through it.
