# With Friends piggyback: using the game's own room menus for rollback sessions

Research note (code reading only; nothing here is implemented). Question: can host / guest sessions use the game's
own **Online -> With Friends** flow (Create Room / Join a Friend's Room -> online character select -> stage select ->
waiting stage "Waiting for player..." -> match) while the battle itself stays our rollback (GekkoNet over our UDP
link, Radmin VPN), **without any player needing console-dumped online files** (otp.bin, seeprom.bin, certificates,
keys) and without Nintendo / Pretendo servers?

Main line (from the coordinator): do **not** emulate NEX / Pia / servers. Make the game's own checks and jobs succeed
at the highest level possible (task results, "is online / logged in" checks), and write the room's per-slot state
(the other player, fighter, costume, name, ready, stage) straight into the game's lobby structures from our UDP link.

Exes: every address below is from the vanilla v288 exe (`cross_f_v288.rpx`) and was compared with the modpack exe
(`keep/exes/be400445_got_hit.rpx`). **All the code words at every address quoted here are identical in both.** Whole
regions compared word for word: friend sequence `0x02174000-0x0217A400`, NETROOM / room code `0x029D8000-0x029F6000`,
lib::net `0x03384000-0x033B0000`, game Pia wrapper `0x0345E000-0x0345F000`, NEX + Pia libraries
`0x03A20000-0x03B30000`, D getter `0x02868080`, net-sync `0x02A48000-0x02A4C000`: zero differences. Differences found
nearby (modpack's own patches, not in the With Friends path): `0x02FF4DF8/0x02FF4F18/0x02FF5118`, `0x03014720`
(stage-count limit `cmplwi r31,0x80` -> `0x96`), `0x030B9AB0/0x030B9B00/0x030BA2B0/0x030BA300` (input-manager calls
into a code cave: the nametag-controls remap).

Confidence tags: **[high]** read directly from code / Cemu source; **[medium]** inferred from code structure, not run;
**[low]** educated guess, needs a probe.

---

## 1. Short answer

* The user's With Friends screenshots were taken on the user's main Cemu through **Pretendo with their own console
  files**. They show the online flow, not what an offline Cemu does.
* **Offline, the game most likely stops at the login step** when entering Online / With Friends **[medium-high]**:
  Cemu's nn_ac says "connected", nn_fp's `LoginAsync` returns OK, but NEX login needs a NEX service token and Cemu's
  nn_act refuses it (`ACTResult_NotANetworkAccount`, principal id 0) when no online files are present. The game's
  Login task then ends with result 2 (error) and shows its own error popup.
* Getting **past login** is cheap: one branch in the game's Login task (section 4.1) or a small Cemu HLE change.
* Getting **through the room** is not cheap. The room is a real replicated state machine (NETROOM, 0x137D0 bytes, with
  four station records of 0x3A18 bytes each) fed by lib::net "station" objects that come from a Pia session. We can
  short-circuit the jobs and write the records ourselves, but the record layouts, who fills which fields, and which
  Pia objects later code dereferences are unknown until probed. Rough size: **3-6 weeks of focused work with several
  probe rounds, medium-high risk**, against **days** for finishing the local-menu route (F2/F3 kit + live remote
  panel) that already runs real rollback matches.
* The **battle hand-off** is the easy part: With Friends launches the **same `MeleeScene`** as local play (phase 9 of
  the friend sequence). Online-ness of the battle is three things: NETROOM online byte, the SETTINGS battle type, and
  input-manager mode 1 set at `0x02FF2990`. Clearing those around phase 9 and running our existing rollback (option b)
  is far safer than rollback inside the game's own net battle (option a).
* The **waiting stage** is a local practice battle (`PracticeScene` + `SystemIngameCallScene`, phase 7); it needs no
  network by itself. Leaving it needs the room's all-ready gate (phase 8) to pass, which reads the host's station
  record.

Recommendation: keep the local-menu route as the release path; treat With Friends as an optional "authentic lobby"
layer and run the four probes in section 8 before committing any engineering time to it. Probe P2 (the user's own
Pretendo session recorded with Cemu logging, research only) is the single most valuable step: it turns most [low] /
[medium] items below into facts.

---

## 2. Layer map (who does what)

| Layer | Where | What it is | Conf. |
|---|---|---|---|
| Cemu HLE services | nn_act, nn_fp, nn_ac, nsysnet | account, friends, connection, sockets | high |
| lib::net wrappers | `0x03384xxx` (nn_ac wrapper, object `[0x102F79E0]`, getter `0x0338D108`), `0x03385xxx` (nn_fp wrapper, getter `0x0338D130`) | game-side service wrappers | high |
| NetSystem | singleton `[0x104292E8]` / `[0x104292EC]`; `+0x108` NEX login state (0 idle, 1/2/3 busy, **6 logged in**); `+0xF0` NEX-side manager; `+0xF4` Pia manager | owns NEX and Pia | medium-high |
| lib::net session object | `[0x104292F0]` (getter `0x0338D0FC`); `+0` state (`0x0339AD6C`: ==1 "in session"); station objects: `+4` byte (`0x0339AD80`), `+0xC` id (`0x0339AD88`) | current matchmaking session / stations | medium |
| lib::net tasks | ctor base `0x033A8A80`; vtable at `+0x70` = [dtor, start, update, ?, ?, ...]; **result `+0x74`: 0 running, 1 success, 2 error** (error info copied to `+0x44..+0x58`) | InetStart, Login, Logout, Matching, Referee, Search, TerminateStart, Update, Cleanup, DataStore | high |
| NEX 3.6.0 | `0x03A2xxxx-0x03A7xxxx` | static NEX library (token at `0x03A25E78`) | high |
| Pia | `0x03AD0000-0x03B30000` | NexFacade, NatDetecter, NatTraverser, NexConnectStationJob, CreateSessionJob, JoinSessionJob, SessionClock, Send/Receive threads | high (strings) |
| Game Pia wrapper | `0x0345E2F0-0x0345E960` | calls NexFacade `0x03ADBxxx`, transport `0x03B0Bxxx`, session jobs `0x03AF4xxx`, session `0x03B01xxx` | medium |
| NETROOM | `[0x102F711C]`, 0x137D0 bytes, created `0x023A7840` (ctor `0x029EC8E4`), destroyed `0x023A7B1C` | the room: stations, slots, ready, seed, stage | high |
| Room record block | `NETROOM+0x2E00` (ctor `0x029E23D0`) | 4 station records, slot map, ready masks | medium |
| Matching controller | `0x029D8xxx-0x029DAxxx` (ctor `0x029D8488`, at `NETROOM+0x13238+0x90`) | issues the lib::net task requests | high |
| Friend sequence | `MeleeFriendSequenceScene` (ctor `0x021761A0`) | screen flow, phase `+0x8C` 0..0xE | high |
| Popups | `[0x102F707C]` (ctor `0x02A5DD80`; show `0x02A5E100`, busy `0x02A5E0C0`) | game-drawn error / info popups (no erreula import) | medium-high |

There are **no Xtal UI scripts** (`ui/script/app/wifi/*.xtal`) in the repo, so the friend-list and room-menu button
logic inside the UI scripts is not covered here; only native code is.

---

## 3. What Cemu does offline (no online files)

From the Cemu source (commit 29f2f1f) **[high]**:

| Call | Offline result in Cemu | Game import site(s) |
|---|---|---|
| nn_act account data | `isNetworkAccount = false`, principal id 0, account id empty | GetPrincipalId `0x033F2208`, `0x03A22508`, `0x03A22738` |
| nn_act `AcquireNexServiceToken` | `ACTResult_NotANetworkAccount` (before any network request) | `0x03A25EAC` in `0x03A25E78` (NEX) |
| nn_act `HasNfsAccount` | always 1 | `0x03A231FC` |
| nn_ac Initialize / ConnectAsync / IsApplicationConnected / GetConnectStatus | success / TRUE / OK, last error 0 | `0x0338471C`, `0x033846AC`, `0x03384B30`, `0x03384B6C`, `0x0338496C` |
| nn_ac `GetAssignedAddress` | the host PC's local IP (not the Radmin address) | `0x03A71F00` (NEX) |
| nn_fp `LoginAsync` | returns OK at once, callback gets success ("Splatoon expects this"), but no session starts | `0x03385B24` in `0x03385ABC` |
| nn_fp `HasLoggedIn` / `IsOnline` | 0 / 0 | `0x0338583C`, `0x03385AE0` |
| nn_fp `GetMyPrincipalId` | 0 | 6 sites, incl. the thunk `0x0339747C` used by NETROOM's station code |
| nn_fp `GetFriendList` / `GetFriendPresence` | empty list | `0x033852A8`, `0x03384EEC` |
| nn_fp `UpdateGameMode` | `FPResult_RequestFailed` (no friend session) | `0x033861CC` |
| nsysnet sockets | real host sockets | NEX: socket `0x03A5CE94`, bind `0x03A5D0B4`, recvfrom `0x03A5D1B4`, sendto `0x03A5D2E8`; Pia: socket `0x03AE104C`, bind `0x03AE1878`, recvfrom `0x03AE1DB0`, sendto `0x03AE2184`, getaddrinfo `0x03AE2A5C` |

Consequence for the Login task (section 4.1): AC step passes, FP step passes, **NEX step fails** -> task result 2.

---

## 4. Screen by screen: what it needs, where it stops offline, minimal trick

### 4.1 Entering Online / With Friends: the Login task

Login task: ctor `0x033AA3D4`, update `0x033AA6F8` (state `+0x78`, 10 states via jump table at `0x033AA748`), request
API `0x0338B9C0` (called by NETROOM at `0x029ED518`) and `0x0338B8B4` (from `0x02A0D33C`). **[high]**

```
state 0  (0x033AA7C8): nn_ac connected? (0x03384C90)
           yes: login type +0x7C == 0 -> SUCCESS (0x033AA97C)     <- AC-only login
                type == 1  -> state 8
                else       -> state 1/2 (nn_fp login 0x03385ABC, callback 0x033859F8)
           no : ConnectAsync (0x03384C20) or error 2
state 2  (0x033AA86C): nn_fp login done? -> state 4 (or 3)
state 4  (0x033AA8E8): NetSystem+0x108 == 6 ? -> state 6 : start NEX login 0x0339713C -> state 5,
                       failure -> result 2, error info from NetSystem+0x10C..
state 6  (0x033AA974): bl 0x0338D148; bl 0x03381930; result = 1
```

Offline: state 4 starts NEX login; the token request fails; result 2 -> error popup. **[medium-high]**

**P1 result (the user's offline Cemu with the modpack, 2026-12-10):** Online on the main menu -> the game's own
"Connect to Nintendo Network?" (No / OK) -> OK -> the system's error viewer: **Error Code 102-1021**, "Use of this
feature requires a linked Nintendo Network ID. You can link an ID from User Settings." So the game stops at the first
online step, the account login, before any room screen, as predicted. 102-xxxx is the account (nn_act) family and the
text matches `ACTResult_NotANetworkAccount`. Still open: which call's result raises it (the NEX token in state 4, or an
earlier account check before the Login task); a logging build at the error viewer's call answers that, and tells whether
T1 alone is enough or the account check needs its own trick.

Minimal tricks (pick one):

| Trick | Patch | Effect | Risk |
|---|---|---|---|
| T1 "AC-only login" | `0x033AA7E0`: `4182019C` (`beq 0x033AA97C`) -> `4800019C` (`b 0x033AA97C`) | every Login request succeeds as soon as nn_ac is connected (always, in Cemu). Skips nn_fp login, NEX login and the post-login calls `0x0338D148` / `0x03381930` | NetSystem+0x108 stays 0; later code that checks "NEX logged in" may start another login or error out. medium |
| T2 "NEX already logged in" | `0x033AA8FC`: `41820014` (`beq 0x033AA910`) -> `60000000` (nop) | state 4 goes straight to state 6; post-login calls still run | `0x03381930` may touch NEX objects that were never created. medium-low |
| T3 Cemu HLE | write `NetSystem+0x108 = 6` once at boot (Cemu-side, code-word checked) | same as T2 but also satisfies any other "logged in" reader | same as T2 |

T1 is the smallest. Both words verified identical on the two exes. Every Cemu-side hook in our tree already checks a
code word before patching; these would do the same.

Also cheap and useful at the Cemu HLE level (no files needed): make `nn_fp::GetMyPrincipalId` and
`nn_act::GetPrincipalId` return a **fake non-zero principal id** offline (derived from our link config, different on
host and guest). NETROOM's station code uses the PID (`0x029EBE94` -> `0x0339747C` = `GetMyPrincipalId`), and two
stations with PID 0 would collide. **[medium]**

### 4.2 Friend list (`WifiViewFriendListScene`) and the Create / Join choice

The friend sequence (section 5) first pushes `WifiViewFriendListScene` (name at `+0xB4`) and preloads
`CharacterSelectFriendScene` (`+0xB8`). The friend list is drawn from nn_fp `GetFriendList` / `GetFriendPresence`
(`0x03385278` / `0x03384E88`) **[medium]**. Offline both are empty, so "Join a Friend's Room" has nothing to join.
"Create Room" probably still works from this screen **[low]** (the button may be handled in a Xtal script we do not
have).

Options:

* **Host side:** Create Room needs no friend data; it issues a matching task (4.3).
* **Guest side, option G1 (cheap):** our tool tells the guest's game to "join" directly: call the same request API the
  join button uses with a fabricated gathering, or set the friend sequence's state as if the join job had completed.
  Requires knowing which matching request is "join" (probe P2: one of `0x0338C044` / `0x0338C270` / `0x0338C61C`).
* **Guest side, option G2 (authentic):** Cemu HLE returns one fake friend (the host, with its fake PID, name from our
  link) and a presence with a "joinable game" gathering id. Small Cemu change (fixed answer, no server), but the
  presence struct layout (game mode, join flags, gathering id) must match what the game checks. **[medium]** that it
  is enough; **[low]** on the exact fields.

### 4.3 Create Room / Join: the matching task

Matching task: ctor `0x033AAC78`, start `0x033AADE0`, update `0x033AB79C`; helpers `0x033AAF1C`, `0x033AB298`,
`0x033AB530` drive NetSystem+0xF0 vtable `+0x2C/+0x3C/+0x4C` (NEX matchmaking) and the Pia wrapper `0x0345E8E8`,
`0x0345E83C`, `0x0345E890` (Pia session create / join), plus `0x033977B8`, `0x03397A08`, `0x03397984`, `0x03397C24`.
Request APIs (all from the matching controller): `0x0338C044` (from `0x029D9D50`, `0x029D9E78`), `0x0338C270`
(`0x029D9454`, `0x029D95EC`), `0x0338C61C` (`0x029D994C`). Each request takes an 8-byte completion delegate (vtables
e.g. `0x100C0480`, `0x100C0440`) that calls back into NETROOM methods `0x029EFxxx`. **[high]** for the addresses,
**[medium]** for which request is create vs join.

Other requests on the same path: InetStart `0x0338BBDC` (from `0x029D9258`), Search `0x0338BDFC` (`0x029D9780`),
Referee `0x0338BF18` (`0x029D9B8C`), Update `0x0338C8E8` (`0x029D9EDC`), Cleanup `0x0338C7E4` (`0x029D9F2C`),
TerminateStart `0x0338BCF8` (`0x029D9F7C`), Logout `0x0338BAD0` (`0x029ED70C`).

Trick, highest level: make the request APIs complete at once with result 1 (either a hook at the task's update that
writes `+0x74 = 1`, or a hook at the request API that invokes the completion delegate with success). What the game
then expects to exist (and what we must fake) **[medium]**:

1. **lib::net session object** `[0x104292F0]`: `+0` == 1 ("in session", read by `0x029ED284` -> `0x0339AD6C`, used
   by NETROOM's host-station logic `0x029EE590`).
2. **NETROOM station table** at `NETROOM+0x48` (local station index = byte `NETROOM+0x49`, read by `0x029EBBC0`):
   filled by the game's own handlers `0x029EBE54` ("add own station", called from `0x029D9FD4` and `0x029EC06C`;
   reads the session object, `GetMyPrincipalId`, and station fields `+4` / `+0xC`) and `0x029EBD0C` ("add remote
   station", reached via `0x029EE420`). Both end in `0x029EBBC8`, which copies the station info and sets its state
   to 2, then registers it with the record block (`0x029E6F18`).
   **The cleanest injection is to call these two handlers ourselves with fabricated lib::net station objects** (the
   object needs `+4` byte, `+0xC` id; any other fields read later are unknown), instead of writing the table bytes.
3. **Host station**: `0x029EE590` returns `0x029EC350(NETROOM+0x48)`, or, when that is `0xFF` and the record block
   says so (`0x029E4164`), a byte from the record block (`0x029E9018`, `-0x179F`). "Am I host" = `0x029EE638`.
4. Anything that later asks Pia for the session (SessionClock, station list, keep-alive, migration) finds nothing.
   This is the main crash risk (section 6).

### 4.4 Online character select (`CharacterSelectFriendScene`) and the room records

The room's lobby state lives in the record block `R = NETROOM+0x2E00` **[medium]**:

* **4 station records**, `R + 4 + station*0x3A18` (`0x029E2C08`; zeroed / constructed at `0x029E265C`, `0x029E2910`,
  allocated with the same size at `0x029EB260`). Fields seen: `+0` byte, `+1` byte (`0xFF` = empty), `+4` state
  (**2 = present**; `0x029E4C68` tests it), `+8`, `+9`, `+0xC` a 0x658-byte sub-object, `+0x664` another sub-object,
  **`+0x138` u16 ready mask** (read by the all-ready check `0x029E5868`).
* `0x029E2DE4` = record of the **host** station, `0x029E2E1C` = record of the **local** station.
* **Slot -> station map**: bytes at `R + 0xE867 + slot` and `R + 0xE86B + slot` (slot < 4, `0x029E3148`, wrapped by
  NETROOM `0x029EE7F0`).
* A second 4 x 0x51C array at `R + 0xED18` (constructed at `0x029E2620`) and a byte `R + 0xED14` (read by the D
  getter).
* NETROOM methods on top: local slot `0x029EEBDC(r,0)` (0xFF if none), station of slot `0x029EE94C(slot)`, slot
  participates `0x02909B18(slot)`, seed write `0x029EEEE4`, all-ready `0x029EF2A8`, phase-0xC checks
  `0x029EE23C` / `0x029EE270`.

**D and PLAYERINFO in online mode [high]:** the D getter `0x02868080(MENUSAVE)` returns a **frozen copy of the local
D** at `0x104FC094` while online and both the host and local records exist (`0x029E2DE4 && 0x029E2E1C`), else the
copy when `R+0xED14` is set, else MENUSAVE's D. This corrects `docs/room-design.md`: `0x104FC094` is not a synced
copy of everyone's choices. PLAYERINFO is built by `0x03015844(localSlot, 0x62, 1)`: for each slot, if online and the
slot participates, `0x0301491C` (fighter / costume from D) + `0x029EE7F0` (station data) + `0x03012D34`; else
`0x030132B4`. **Where the remote player's fighter / costume / name enter D or PLAYERINFO is still open** (best guess
**[low]**: inside the remote station record's 0x658-byte sub-object, copied out by the CSS scene). Probe P2 answers
it with one write watchpoint on the D slot 1 area while the guest picks a fighter.

**Trick:** both sides send **their own local station record** (0x3A18 bytes; send on change, or the changed ranges)
over our UDP link; the receiver writes it into the remote station's record slot and sets the slot map. If the game
really replicates whole per-station records (which the layout suggests), this reproduces what Pia would have
delivered without knowing every field. **[medium]** that records are replicated this way; the alternative (records
built from smaller Pia messages) makes the trick a message-level one instead.

### 4.5 Stage select

Phase 5 of the friend sequence pushes `StageSelectScene` or `StageSelectCommunityScene` (names at `0x02179A2C` /
`0x02179A4C`). Stage-select online readers: `0x0223FC8C` (StageSelectScene ctor), `0x0301B798`, `0x0301B858`,
`0x0301B9D0`. The host picks the stage; the friend sequence's set-up `0x02176380` writes the seed (xorshift
`0x105759C0` -> `0x029EEEE4`) and stage (`0x0290D594`) on the host. The guest receives them via the host record
**[medium]**, so the record-copy trick covers this if the stage / seed live in the host record. Probe P2.

0188 (cemu/README.md "0188"): the ctor's online lock (`0x0223FCD0`, NETROOM's online byte -> +0x249 cleared: Miiverse's panel locked),
the random pickers' six online gates and the bags' Miiverse clears (`0x02177E10` / `0x03014F48`) are answered as offline while the
bridge's block is on, so Miiverse can be picked in the room (its posts stay off: `0x0264FFAC` / `0x024EA08C`). Minecraft World's biome
is decided by the room's host at its resolution (`0x029EA3FC` / `0x029EA418`, the winning block and its station's held-button
request) and sent on the room link ('b' the guest's request, 'd' the host's decision), so both PCs load the same folder.

### 4.6 The waiting stage ("Waiting for player...")

**[high]** Phase 7 (`0x02178E10`) launches `PracticeScene` plus `SystemIngameCallScene` (`0x02178ED8`) and calls the
sequence's vtable `+0xCC`: the waiting stage is a **local practice battle**. It does not need the network to run.

Leaving it: phase 8 (`0x02178F48`) waits for `NETROOM 0x029EF2A8(r, 0x80, 1)`:

```
0x029EF2A8: if record-block state of local station (0x029E4C38(R, 0x029EBBC0())) != 2 -> 0
            else 0x029E5868(R, 0x80|1): host record (0x029E2DE4) +0x138 & mask == mask ? 1 : 0
```

So the gate opens when the **host's record** shows ready bits `0x81`. With the record-copy trick the guest sees the
host's record; on the host, its own record is local. A non-host also copies the `D+0x404` block in phase 8. Then
phase 9.

Cheapest fallback if the record copy is not ready yet: force `0x029EF2A8` to return 1 when our link says both sides
are ready (one hook, code-word checked: `0x029EF2DC` = `2C030002`).

### 4.7 Phase list of the friend sequence (for reference) [high]

`MeleeFriendSequenceScene`: ctor `0x021761A0` -> base ctor `0x021778D0` (shared by four net sequences, callers
`0x021745DC`, `0x02174AAC`, `0x02175B98`, `0x021761CC`); size 0xC0; vtable at `+0x54` = `0x10020B90` (base
`0x10021000`); child state machine `+0xA0`; **phase `+0x8C`**, dispatch `0x021795DC` (jump table `0x02179670`).
Base enter `0x02177A70` sets the NETROOM online byte (`0x02177AA8`), exit `0x02177C48` clears it (`0x02177CA0`).
Friend overrides: enter `0x02176258`, exit `0x021762E4`, set-up `0x02176380` (rule build `0x03014540(0xD)`,
PLAYERINFO `0x03015844`, host seed / stage), `0x02176590`, `0x021766E8` (returns 1).

| Phase | Function | What |
|---|---|---|
| 0 | dispatch | popup busy `0x02A5E0C0`, popup 3, NETROOM `0x029ECCE0` |
| 1 | (set by enter) | push friend list, preload CSS |
| 2 | `0x021788C8` -> `0x02178A54` | -> 3 |
| 3 | `0x029EB78C`, `0x02178AF0`, `0x029EEEF4` | -> 4, or `0x02178B3C` -> 0xB |
| 4 | `0x02178B80`, `0x02178C78`, `0x02178CF0` | character select, rules -> 7 |
| 5 | | stage select |
| 6 | | RuleSequenceScene |
| 7 | `0x02178E10` | waiting stage (PracticeScene) |
| 8 | `0x02178F48` | all-ready gate `0x029EF2A8` |
| 9 | `0x021791A4` | **MeleeScene** (`0x02179424`) + SystemIngameCallScene |
| 0xA | `0x02179494` | after battle: -> 4, back to the room's character select (+0xBC 3; corrected in 20.5) |
| 0xB | `0x02179508` | the leave: Cleanup (from 7's 4 / 6 / 0xA results) |
| 0xC | | wait `0x029EE23C` / `0x029EE270` == 1 -> 0: TerminateStart, out of the room (the leave; corrected in 20.5) |
| 0xD / 0xE | `0x02179B18` / `0x02179B48` | exit paths |

---

## 5. Battle hand-off

What makes a battle "online" **[medium-high]**:

1. NETROOM online byte `NETROOM+0x137B3` (getter `0x029EDF64`, setter `0x029EDF70`; wrapper `0x029094DC`, 85
   callers). Battle-side readers are few: `0x02FAA644`, `0x02FAA900`, `0x02FD88E0`, `0x02FF31A4`, `0x02FD9F88`.
2. SETTINGS battle type `SETTINGS+0x00`; `0x02FFA5BC` "is net type" = 0x12, 0x13, 0x17, 0x18, 0x1B, 0x1C, 0x1F,
   0x28-0x2A; `0x02FFA61C` = net type and not replay (`0x02FFA5B0`, `SETTINGS+0x14` bit 22). The friend set-up builds
   SETTINGS with `0x03014540(0xD)`; read the resulting type at run time (probe P3).
3. Battle method `0x02FF2868`: for a net type it checks `NETROOM 0x029EF648 == 4`, calls `0x02FFA6E8` and
   `0x029F340C`, then **sets input-manager mode 1 at `0x02FF2990`** (`bl 0x030BA1C8`, word `480C7839`, with
   `li r4,1` at `0x02FF298C`, word `38800001`). Mode 1 = net-synced input through the sync object (`mgr+0x46C`,
   singleton `[0x102FDCFC]`; `0x030BA1C8` also resets it via `0x02A4AE40`); received frames are written by
   `0x02A49194`.

**Option (a), rollback inside the game's net battle.** Mode 1 is lockstep: the game waits for remote frames from its
own sync object, which Pia would feed. Our rollback runs with local pads (mode 0) and virtualizes the remote pad. So
(a) still needs mode 0 forced at `0x02FF298C` and every net-type branch in battle checked for Pia use (results
reporting, Referee task, disconnection checks). It saves nothing over (b) and keeps more unknowns. **Not
recommended.**

**Option (b), local battle built from the room's selections, then back to the room.** Phase 9 launches the same
`MeleeScene` as local play. At the hand-off:

* clear the online byte and give SETTINGS a local type just before phase 9's scene push (or patch `0x02FF298C` to
  `li r4,0` and skip the `0x029EF648` check); keep PLAYERINFO as the friend set-up built it (fighters, costumes,
  names, seed, stage already agreed);
* our rollback starts as for a local match. **The F2 kit's hooks sit on the local sequence's set-up (`0x02176C04`,
  `0x02176C60`, `0x03014E68`), not on the friend set-up `0x02176380`**, so the kit needs a second entry point there;
* after the battle, restore the online byte and type so phases 0xA-0xC run their room-return path. Phase 0xC waits
  for `0x029EE23C` / `0x029EE270`, which read room state: the record copy must keep running, or those two are forced.

**[medium]** that (b) is a handful of hooks once the room itself works.

---

## 6. What the game would still send / wait for, and the half-initialised-object risk

Pia is never started in the trick route, so nothing goes on the wire from the game itself. Pia already uses Cemu's
real host sockets (`sendto` `0x03AE2184`, `recvfrom` `0x03AE1DB0`); the "replace Pia's transport with our UDP" idea
is not needed for the trick route, and for a real-Pia route the hard part is not the socket but the station addresses,
which come from NEX matchmaking and NAT traversal (and `GetAssignedAddress` reports the LAN IP, not the Radmin one).

Things that would wait or poll and must be answered **[medium / low]**:

| Item | Where | Handling |
|---|---|---|
| Room ready / phase checks | `0x029EF2A8`, `0x029EE23C`, `0x029EE270`, `0x029EF648`, `0x029EF5C4` | record copy, or force from our link |
| Station leave / timeout | NETROOM station table, session object `+0` | keep session state 1; our link's own timeout drives a clean exit |
| Matching follow-ups | Update `0x0338C8E8`, Referee `0x0338BF18`, Search `0x0338BDFC`, Cleanup `0x0338C7E4`, TerminateStart `0x0338BCF8`, Logout `0x0338BAD0` | complete immediately with result 1 |
| Friend presence | `UpdateGameMode` `0x033861CC` (fails offline) | check the game ignores the failure; else return OK in HLE |
| Recent players | `AddRecentPlayRecord` `0x03B02AE4` (Pia region) | likely never reached without Pia |
| Error popups | `[0x102F707C]`, `0x02A5E100(mgr, idx, ...)` | log every call during probes; each one marks an unanswered wait |
| Pia session queries (SessionClock, station list, migration) | game Pia wrapper `0x0345E2F0-0x0345E960`, NetSystem+0xF4 | **main crash risk**: wrapper calls on objects never created. Log (P3), then stub per call site |
| NEX objects after T1 | NetSystem+0xF0 vtable calls | same: log, stub per call site |

---

## 7. Plan, sizes and risks (trick route)

| Step | Work | Size | Risk |
|---|---|---|---|
| W0 | Probes P1-P4 (section 8) | 2-4 days (user runs P1/P2) | low |
| W1 | Login pass: T1 + fake PID in Cemu HLE | 1 day | low-medium (later "logged in" readers) |
| W2 | Friend list: host Create Room; guest join via G1 (or G2 fake friend + presence) | 2-5 days | medium (Xtal button logic unseen) |
| W3 | Matching short-circuit + session object + calling `0x029EBE54` / `0x029EBD0C` with fake stations | 4-8 days | **high** (unknown station fields, Pia wrapper calls) |
| W4 | Record copy over our UDP (both directions), slot map, name / fighter / costume showing on CSS | 5-10 days | **high** (record layout, where remote D comes from) |
| W5 | Stage select / seed / waiting stage gate | 2-3 days | medium |
| W6 | Battle hand-off (b): second F2 entry at `0x02176380`, clear / restore online-ness, room return | 3-5 days | medium |
| W7 | Stubs found by P3 logging, disconnect / timeout path, repeat matches | 3-7 days | medium-high |

Total roughly **3-6 weeks**, with the high-risk parts (W3, W4) also the ones the probes can de-risk most.

**Comparison with the local-menu route.** The local route (F2/F3 kit + live remote panel) already reaches real
rollback matches through the local CSS / stage select; its remaining work is UI polish (showing the remote player's
choices live, which the remote panel does) and robustness. It touches no online code, so no half-initialised
NEX / Pia risk. The With Friends route gives the authentic room (friend list, names, waiting stage, room return) but
costs weeks and stays fragile across every online-flag branch the game has (85 callers of the online-byte wrapper).
Honest verdict: **local-menu route for the friends beta; With Friends only if P2 shows whole-record replication**
(which would make W4 mostly a memcpy) **and the user wants the authentic lobby enough to pay for W3**.

A middle path worth considering: reuse only the **waiting stage**. It is a local `PracticeScene` and could be pushed
from our local flow while the link waits for the other side, giving "Waiting for player..." without any online code.
**[medium]**, needs a look at how `0x02178E10` passes the practice settings.

---

## 8. Probes (cheapest first)

* **P1, offline run (anyone, 5 minutes).** Cemu without online files: Online -> With Friends. Note the screen and the
  error code. Confirms section 3 / 4.1. **Done 2026-12-10: "Connect to Nintendo Network?" then Error Code 102-1021
  (linked Nintendo Network ID needed), see 4.1.**
* **P2, ground truth from the user's own Pretendo session (research only; players never need it).** The user runs
  Create Room / Join with a second instance or a friend, with a logging build. Log: task requests and results
  (`0x0338B9C0`, `0x0338C044`, `0x0338C270`, `0x0338C61C`, task `+0x74` writes), friend-sequence phase `+0x8C`
  changes, popup calls `0x02A5E100`, and **dumps of NETROOM (`[0x102F711C]`, 0x137D0 bytes) at each phase**, plus a
  write watchpoint on MENUSAVE D slot 1 and on `R + 4 + 1*0x3A18` while the guest picks a fighter. Answers: create vs
  join request, station fields, record layout, where remote D comes from, whether records are replicated whole.
* **P3, logging-only Cemu build offline with T1.** Code-word-checked hooks that only log: every call into the game Pia
  wrapper `0x0345E2F0-0x0345E960`, NetSystem+0xF0 / +0xF4 vtable calls, popup calls. Shows what breaks first after
  login passes.
* **P3 as built: patch 0168's probe** (`F5_probe.bat`, section 10). Pass 1 logs the offline run of P1 in full (the
  call behind 102-1021, the Login task's states); pass 2 adds T1 and logs how far the friend list, Create Room / Join
  and the friend select get. It doesn't hook the Pia wrapper or NetSystem's +0xF0 / +0xF4 calls: at level 2 the tasks
  that would reach them are stopped before their start.
* **P4, kill test of the waiting stage.** Offline, push phase 7 by hand (set `+0x8C = 7` on a friend sequence) and see
  whether `PracticeScene` runs; then force `0x029EF2A8` to 1 and see whether phase 9 launches `MeleeScene` with the
  local PLAYERINFO. Validates sections 4.6 and 5 without any room work.

---

## 9. Open questions

1. Which matching request is Create Room and which is Join (P2).
2. Full layout of the 0x3A18 station record and the 0x51C entries at `R+0xED18`; whether the game replicates
   records whole (P2).
3. Where the remote player's fighter / costume / name are written into D or PLAYERINFO (P2 watchpoint).
4. Which Pia / NEX objects are dereferenced after login when no session exists (P3).
5. Friend-list and join-button logic in the Xtal UI scripts (not in the repo).
6. SETTINGS type produced by `0x03014540(0xD)` (P3 / P4).
7. Whether phase 7's practice battle can be reused from the local flow (P4).

---

## 10. The probe (patch 0168, `F5_probe.bat`)

A probe only, for the choice between (a) the game's real With Friends screens over our link and (b) our own With
Friends-style room on the Online select. Nothing is made to work, nothing is emulated (no NEX, no Pia, no server), and
nothing reaches any server. The user runs it on one PC with no second player (`docs/rollback-phase3.md`, "The With
Friends probe (0168)"); the details are in `cemu/README.md`, "0168".

**Levels** (`CEMU_SMASH4_NET_FRIENDS_PROBE`, read from the environment only, so Cemu is offline from its start):

* **1 (pass 1): logging only.** Netplay isn't started. The main menu's Online press is the game's own (key 9 ->
  `WifiViewTopScene`; 0157 / 0164's redirect isn't placed). The only change to the game's behaviour is the watchdog: a
  lib::net task still running after 45 s (`CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT`) ends with result 2, the game's own
  error path, so the probe never waits for ever.
* **2 (pass 2): pass 1 + T1** (4.1: `0x033AA7E0` `beq` -> `b`). While NEX isn't logged in (`NetSystem+0x108 != 6`),
  every other task is stopped before its start (no NEX / Pia object that was never made is used). Logout, TaskCleanup and
  TerminateStart end with 1 (nothing to tear down); every other task ends with 2 (the game's error path), and the stop
  is logged and shown on screen. `CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS=run` lets them run (a riskier third pass, with
  only the watchdog).

**The offline guard.** Cemu's online mode is off (`ActiveSettings::IsOnlineEnabled` false: no account token, no friend
server, no BOSS). The game's nsysnet `connect` is refused; `send` / `sendto` / `sendto_multi` are dropped (reported as
sent); `gethostbyname` / `getaddrinfo` find nothing; nlibcurl's `curl_easy_perform` fails. Each refusal is logged with a
port, a host name or a size, never an address.

**What each log line answers** (all start with `[fp] 0168`, in `smash4_probe.log`; the summary is in
`smash4_friends_probe.txt`):

| Log line | What it tells us | Question |
|---|---|---|
| `call nn_act.GetErrorCode(...) from 0x... -> ...: error code 102-1021 (the result 0x...)` | which call raises 102-1021: the caller's address shows whether it is the Login task (state 4's NEX token) or an earlier account check | 4.1's open point (does T1 alone get past it?) |
| `call nn_act.* / nn_fp.* / nn_ac.* (...) from 0x... -> ...` (the first 6 of each, then each new caller / result) | what the game asks the account, friend and network libraries before and after the Login task, and what offline Cemu answers (the principal id 0, the friend list empty, `IsApplicationConnected`) | 4.1, 4.2 (the fake PID / friend ideas) |
| `task Login (...) state N: ...` and `task Login ... ended: 1 / 2 ...; its error info +0x44: ...` | how far the Login task gets (its 10 states), and its error words | 4.1 (does it get to state 4? does T1 succeed at once?) |
| `scene push / change <name> (sequence ..., from 0x...)` | every screen the game requests, in order, and who requested it: shows whether the friend list (`WifiViewFriendListScene`) and the friend character select (`CharacterSelectFriendScene`) are reached at all | 4.2, 4.4, 5 (the Xtal button logic, from the scenes it leads to) |
| `lib::net request Matching A / B / C (..., from 0x...)` | which matching request Create Room makes and which Join makes (the caller is the controller's site: `0x029D9D50` / `0x029D9454` / `0x029D994C` ...) | **9.1** |
| `task <name> ... starts`, `... ended: 2, error ...; its error info`, `level 2: ... not run` | which lib::net task runs after login (InetStart, TaskMatching, Search ...) and the first one that needs NEX / Pia | **9.4** (with T1), 4.3 |
| `net sequence 0x... (WifiViewFriendListScene / CharacterSelectFriendScene: With Friends): phase A -> B` | how far `MeleeFriendSequenceScene` gets through its 15 phases (4.7), and where it falls back | 4.7, **9.6**, **9.7** |
| `the room state at ...: the session object ...; the online byte ...; station record i touched: state ..., ready ...; the slot -> station maps ...; NETROOM's other bytes touched` | which NETROOM / station records the game itself writes offline, at which phase or task (no second player, so a write is the game's own set-up, not a remote's) | **9.2** (partly: which record is the local one), 4.3 point 2, 4.4 |
| `popup N shown (... from 0x...; after <the last event>)` | every popup the game shows and what came just before it (the error that follows a task's failure) | 4.1 - 4.3 (where each error comes from) |
| `nsysnet sendto / getaddrinfo ...: refused (the probe's offline guard ...)` | what the game would have sent or looked up (the host names, the sizes, the ports), proving nothing left the PC | 6 |
| `STOPPED at ...` and the on-screen `Friends probe: back at the main menu: got as far as ...; stopped at ...` | the furthest step on the ladder (the Online press, the Online menu, the Login task, its success, the With Friends sequence, the friend list, a matching request, the friend select, the stage select, the waiting stage, the battle) and where it stopped | the choice between (a) and (b) |

Questions 9.3 (where the remote player's pick lands) and 9.5 (the Xtal button logic) need a second player or the
scripts; the probe answers only what one PC can show.

### Probe results

Run 106 (2026-12-11, the 0169 - 0171 build, one PC, the user's two passes; run 104's passes had logged nothing, 0169):

* **Pass 1 (level 1, logging only):** Online press -> `WifiViewTopScene` -> the game's `Login` request (NETROOM's, from
  0x029ED518) -> the Login task's states 0 (nn_ac connected: yes, Cemu says connected), 2 (`nn_fp.LoginAsync` -> 0: Cemu's offline
  friend service accepts it; `nn_fp.GetFriendList` -> 0 friends), 3, 4 (NEX's login: `nn_act.AcquireNexServiceToken` from 0x03A25EAC
  -> 0xA071FE80) -> `nn_act.GetErrorCode` from 0x03A2395C -> **102-1021** -> the task ends with 2 -> popup 3 (the error) -> the
  game's `Logout` task (ends with 2) -> back to the main menu after 23 s. **So 102-1021 is the NEX service token**, not the account
  or the friend service: everything up to NEX's login passes in an offline Cemu with no online files. No network call reached the
  probe's guard (0 refused): the game stopped before any socket was used.
* **Pass 2 (level 2, T1):** the Login task succeeds at once (T1); then the game starts `TaskConfig` and `TaskProfile` (both need
  NEX: the probe stopped each with result 2) and then **waits on `WifiViewTopScene` for ever** ("loading"; no popup, no scene
  change, no other task, no watchdog case since no task was running): unlike the Login task's error, these two tasks' errors have no
  error path back to the menu. Got as far as: the Login task's success; stopped at: TaskConfig / TaskProfile. No matching request,
  no friend list scene, no station record touched.
* **What it means:** after the account and friend-service checks (which Cemu's offline stubs pass), every step of the game's own
  Online path is a NEX task: the config and profile fetches, then the matchmaking requests (Matching A / B / C), then Pia's session.
  Using the game's With Friends screens would need Cemu to answer those NEX tasks (or skip each with a made-up result the next step
  accepts) and Pia's session set-up, and to give nn_fp a friend list (it returns 0 friends offline, so With Friends' list is empty and
  Join has nothing to pick). That is section 7's trick route, now known to start at TaskConfig, with no log past it.
* **Decision:** the user's (offered: the own room on the Online select, which already has the room window, the host's rules and the
  match link; or a third probe pass that fakes TaskConfig / TaskProfile's success to see the next screen).

## 11. Pass 3 (patch 0172, `F5_probe.bat` 3)

Pass 3 goes past where pass 2 stopped (the user's decision after run 106: "a third probe pass"). It is level 2 (T1; Cemu offline;
every nsysnet / nlibcurl call refused and logged; nothing contacted; no online files; no netplay) plus the results below, a made-up
profile for this player and a made-up friend. Addresses are cross_f v288's; every word the probe hooks or relies on reads the same
in be400445 (`check_gameplay_sites.py`'s 0172 sites; the probe checks them at its install and hooks nothing at level 3 if one
differs). "Read" = from the code; "inferred" = what the code suggests, for pass 3's log to confirm.

### Why pass 2 hung (read)

A lib::net task's result reaches the game through the delegate caller 0x033A8DFC (called each frame from 0x0339C29C): if the task
has a delegate (+0x68), it calls the task's vtable +0x34, the result getter `lwz r3, 0x74(r3); blr`, and passes it as r5 with the
error info (+0x44) as r6. The getter returns +0x74, which a task's own update writes. 0168 forced the result in r3 at the task step's
read (0x033A8F44) only, so the state went to 5 but +0x74 stayed 0. `TaskProfile`'s delegate 0x022BF26C sets the scene's +0x154 to 1 on
1, 2 on 2 / 3 and does nothing on anything else: +0x154 stayed 3 and WifiViewTopScene's step 0x022BE278 waited for ever (no task
running, so no watchdog). `TaskConfig`'s handler 0x02A336DC took r5 = 0 as a success (it copied its client's config area, never filled, into the holder
and marked it received).
Pass 3 writes +0x74 with the result it gives, once the getter reads as above.

### WifiViewTopScene's init chain (read up to 0x022BE878)

The scene runs member-function steps (+0x14C / +0x14E / +0x150; the game writes 0 / -1 / the function). Pass 3 logs each step change.

| step | what it does | what pass 3 gives |
| --- | --- | --- |
| 0x022BDDA4 | waits for NETROOM's login state (0x029EE2A4): 1 -> `0x030CB500([scene], 2)` (the parent's result 2), the friend room list (0x029D0030), the next step; 2 -> the **login error exit** (0x022BDE04 - 0x022BDE38) | T1: the Login task succeeds; the stall guard's exit reuses the error exit |
| 0x022BDEC8 | `TaskConfig`'s request (0x02A30504, at most once an hour: +0x28), then on at once to 0x022BDF18 (it doesn't wait) | `TaskConfig` 2 |
| 0x022BDF18 | 0x02A2E6B8 / 0x02A2E9EC (no task), then 0x022BE11C | - |
| 0x022BE11C | GetMyPrincipalId (0x0339747C, at 0x022BE1C4: **reads the made-up principal id**), `TaskProfile`'s request (0x02A2E770, delegate 0x022BF26C), +0x154 = 3 | `TaskProfile` 2 |
| 0x022BE278 | waits while +0x154 == 3; 1: the local save's updates, then 0x022BE32C; 2: 0x022BE32C | +0x154 = 2: on |
| 0x022BE32C / 0x022BE38C | `TaskWFP`'s request (0x02A2FD2C: GameNet +3 = 1); waits for GameNet +3 == 0 | `TaskWFP` 2: its handler 0x02A33778 clears +3 first |
| 0x022BE73C / 0x022BE798 | the friends' `TaskWFP` (0x022BE3E8 -> 0x02A2FBE8, callback 0x022BF298); waits while +0x158 == 3 | 2: +0x158 = 2, on |
| 0x022BE7C8 / 0x022BE81C | `TaskReport`'s request (0x02A302A0: GameNet +0x38 = 0); waits for +0x38 != 0 | `TaskReport` 2: its handler 0x02A338D0 stores 2 at +0x38 |
| 0x022BE878 | an async call (0x029FD544, callback 0x022BF354), then 0x022BEA80 | (not read further) |
| 0x022BEA80 ... 0x022BF1FC | not read | pass 3's log names each one reached |

### Each task (read; ctors and handlers)

| task | what it does | what it fills | pass 3 | evidence |
| --- | --- | --- | --- | --- |
| `TaskConfig` (ctor 0x02A44FC8, vtable 0x100C2FD4) | fetches the game server's settings through the NEX client (its update's state 2 calls 0x02A2CAE4, 0 without a client) | on success its client's +0xE0, which the handler copies (0x9C bytes) into the holder 0x1048C490 (+0x4C received, +0x50 the values: read by 0x02818EF0, 0x02FBBB40, 0x022BE3E8, ...) | **2**: the handler only clears GameNet +2; the built-in values stay, nothing is marked received | 0x02A336DC; 0x028695AC |
| `TaskProfile` (0x02A45290, 0x100C3018) | this player's profile (0x02A2E770, 0xE8 bytes) or a principal id list's (0x02A2E8AC) from NEX | on 1 its consumer 0x02A33FE8 parses it; the scene writes the local save | **2**: the scene goes on without the save update | 0x022BF26C, 0x022BE278 - 0x022BE310 |
| `TaskWFP` (0x02A46F2C, 0x100C3188) | NEX (its update not read) | on 1 the handler parses | **2**: GameNet +3 cleared, +0x158 = 2 | 0x02A33778, 0x022BF298 - 0x022BF33C |
| `TaskReport` (0x02A45AC4) | NEX (not read) | GameNet +0x38 = the result | **2** | 0x02A338D0 - 0x02A33934 |
| `TaskCommunity` / `TaskReplay` / `TaskShared` / `TaskTournament` (0x02A4476C / 0x02A4561C / 0x02A45E0C / 0x02A4658C) | NEX (handlers not read) | ? | **2** (the game's error path) | inferred |
| `Logout` / `TaskCleanup` / `TerminateStart` | teardowns | - | **1** (nothing was set up) | as level 2 |
| `InetStart` (start 0x033AA144) | starts Pia's transport through the game's Pia wrapper (0x0345E2F0 - 0x0345E700 on NetSystem +0xF4, 0x03394D20 / 0x03395E9C); its update polls NetSystem +0xF0's vt +0x5C | Pia's transport | **stopped** (2): a success would leave Pia unstarted for the matching after it | read |
| `TaskMatching`, `Search`, `Referee`, `Update`, `DataStore` | NEX matchmaking / gathering search / result report / gathering update / DataStore | a gathering, a Pia session, results | **stopped** (2) | inferred from what they name; TaskMatching's request is Matching A / B / C (section 4.3) |

Requests are logged at lib::net's queue (0x033AC4D0 in 0x033AC48C, which 0x0338B764 calls from every request API; the request's
own call is read from the two frames: e.g. 0x02A30700 is `TaskConfig`'s 0x02A30504).

### The made-up profiles (where the game reads them)

- **This player** (Cemu's nn_act, read by nn_fp too): principal id `0x7Exxxxxx` from a random value in `smash4_net_fake_id.txt` next to
  Cemu's settings (one per PC: a later step can give each player their own and hand it to the other side over the iroh link), account
  id `npxxxxxx`, screen name `CEMU_SMASH4_NET_NAME` if set (else the account's own Mii name; `Player` if it has none). Read by the game:
  nn_fp's GetMyPrincipalId at 0x022BE1C4 (for `TaskProfile`'s request; read); the rest through the nn_act / nn_fp calls the trace logs
  (which ones and from where: pass 3's log). The Mii data isn't changed, so a name the game takes from the Mii stays the Mii's.
- **The friend** (Cemu's nn_fp while it has no friend server session): `0x7FF00001`, `NetplayFriend`, `Net friend`. The game's friend
  cache (lib::net +0xC, 0x1754 bytes) is filled by GetFriendList (0x03385278 -> 0x033852A8, up to 100) and kept by the per-entry
  update 0x03384E88: GetFriendRelationship (0x03384EC8: +2 = relationship 3), GetFriendPresence (0x03384EEC; only if isValid, 0x03384EF0):
  +1 isOnline, +8 joinFlagMask, +0xC matchmakeType, +0x10 joinGameId, +0x14 joinGameMode, +0x18 hostPid, +0x1C groupId, +0x20
  appSpecificData. The list's rows (0x029CF990) are classified by 0x029CED14 (row +0x14): not valid / not online 0xE, not a friend 0xF,
  no game 0xD, another game 0xC (joinGameId against lib::net +0x24, 0x0338B07C), no gathering 0xA / 0xB, mode & 0xF == 1 with a host
  that is a valid, online friend (0x029CF31C): appSpecificData [0] / [4] under 4 -> ([1] >> 1) & 1, else 2 / 3; modes 5 / 6 / 8 -> 7,
  others 8. The friend's presence (online, this game, mode 1, its own host, gathering 0x7FF0A001, data {1, 0, 0, 0, 1}) gives **status
  0**, which reads as a room to join (inferred: [0] / [4] look like a player count and its limit, [1] bit 1 a closed flag).
- The game's own presence (UpdateGameMode, what Create Room tells friends) is accepted and logged, sent nowhere: pass 3's log shows
  the values a real room carries.

### The stall guard (how it never hangs)

No event (scene, task start / end, popup, request, phase, the root's state, the scene's step) for `CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE`
seconds (30) after the press, while something is pending:
1. a task running: it ends with 2 and its handler gets 2 (+0x74): the game's own error path (read: 0x033A8DFC);
2. else WifiViewTopScene in one of the read waits above: its step goes back to 0x022BDDA4 and the NETROOM read there (0x022BDDC0,
   hooked) gives 2 once: the game's own login error exit (NETROOM's teardown 0x022BCD74, `0x030CB500([scene], 1)`, the step 0x022BDE54).
   The root's state 0x2A takes a child result 1 to the main menu (0x02C87AC0 - 0x02C87ACC -> 0x02C87E98, read), and pass 1 came back
   to the main menu this way from the login step. **From a later step it is not proven**: the scene already gave its parent 2 at the
   login's success (0x022BDDDC; if that parent is the root, its state 0x2A takes 2 to its state 4, whose result map, 0x02C876E4's
   generic path, isn't read), so whether 1 then reaches the main menu is pass 3's log's to say (`the root sequence ...: state ...`,
   `back at the main menu: the stall guard's exit ... came back`).
3. else (taken already, still stalled): "no safe exit proven: quit Cemu", said on screen and in the summary.
Idle with nothing pending (a task-free screen such as the friend list) is only said (`idle at ...`), so browsing isn't cut short.

### What pass 3's log will answer

| log line | answers |
| --- | --- |
| `WifiViewTopScene ...: step ...` after `TaskReport` | how the Online menu's init goes on past 0x022BE878 and whether it reaches its menu (the scenes after it) |
| `call nn_fp.GetFriendList ... -> ...: 1 friends`, `Cemu's nn_fp GetFriendPresence faked` | whether the game's friend cache takes the made-up friend (when it asks) |
| `scene push WifiViewFriendListScene`, the net sequence's phases | whether With Friends' list opens and shows "Net friend" (a clip helps) |
| `lib::net request Matching A / B / C (... from ...)`, `task TaskMatching ... STOPPED` | what Create Room and Join request (9.1) and that TaskMatching is the next wall |
| `Cemu's nn_fp UpdateGameMode faked: the game's own presence ...` | the presence a room carries (the values a real friend's must have) |
| `call nn_act.* / nn_fp.GetMy*` | which made-up profile values the game reads, from where |
| `STALLED at ...`, `back at the main menu: the stall guard's exit ... came back` | where it waits next and whether the exit is safe from there |

### Run 109: pass 3 stood down (0174)

Pass 3's install refused: 0x03384EC8 / 0x03384EEC (the friend cache's calls into nn_fp) read as Cemu's loader leaves them (an
absolute `bla` to a trampoline, the import out of a bl's reach), not as the exe file holds them, so nothing was hooked and the game's
own Online press gave 102-1021. Cemu's half (the made-up profile `0x7E......` and the friend 0x7FF00001) was given: the game read the
made-up principal id (`nn_fp.GetMyPrincipalId` from 0x02A5ABB0) and the friend list, relationship and presence at boot, before the
press (the log's "0 friends" was the trace reading the count's stack address as 0, fixed in 0174). 0174 fixes the check (cemu/README.md "0174"); the table above is still what the next pass 3 log answers.

### Run 111: past the login, waiting on TaskConfig / TaskProfile's results (0175)

Pass 3 hooked. After T1's login the Online menu asked for TaskConfig, then TaskProfile twice, each given 2, and then waited: the
result wasn't written to +0x74 (the probe misread the tasks' getters 0x02A451F0 / 0x02A4557C, which are `lwz r3, 0x74(r3); blr` in
both exes, because its reader skipped code), and the stall guard didn't run (it hung off the root's update, which stops after the
press). 0175 fixes both (cemu/README.md "0175"). The next run should show the steps after TaskProfile's wait (0x022BE32C on).


## 12. Pass 4 (patch 0176, `F5_probe.bat` 4)

Run 113 (the 0175 kit, pass 3, three tries, the same each time): WifiViewTopScene's whole init chain ran, the Online menu opened, With
Friends pushed `MeleeFriendSequenceScene` (from 0x02C887CC) and `WifiViewFriendListScene` (the made-up friend's Mii and name read),
then the list asked for `InetStart` (lib::net's 0x0338BBDC from 0x029D9258), pass 3 stopped it with 2 as designed, and the game took
its own error path: popup 3 (0x02A5E100 from 0x02ABB1D8), `Cleanup` and `TerminateStart` (given 1), popup 1 (from 0x02177C78),
`MenuButtonSequenceScene`. So InetStart is the wall pass 3 left, and pass 4 gives it 1. The run also showed the probe's "back at the
main menu" at +16.0 was the Online menu (below). Everything here was read in both exes (cross_f v288, be400445): every word named is
the same in both.

### InetStart (read)

- **Its start 0x033AA144** (vtable +0x14; the task +0 is NetSystem): copies the 0x50-byte parameters at task +0xC to task +0x7C and
  into NetSystem +0x18 on; NetSystem +0x68 byte = 0; r31 = the Pia manager `[NetSystem +0xF4]` (0x033AA1AC); 0x03397018 (which
  tail-calls the Pia library set-up 0x0345E260 with NetSystem +0x1A8 / +0x1AC); the Pia wrapper's 0x0345E2F0, 0x0345E340, 0x0345E518,
  0x0345E6A0 (each with task +0x7C's parameters) and 0x0345E700 (0x033AA1B8 - 0x033AA1E4); `[0x103408D8]` byte 0 = 1, +4 = NetSystem;
  0x03394D20([0x104292E8], 0); 0x03395E9C(NetSystem) (the backend: 0x0338EE3C's result or [NetSystem +0xEC]) and its vtable (at +0x5C)
  +0x24; 0x033934BC(NetSystem +0x100). **It makes Pia's objects**: 0x0345E2F0 creates NexFacade (0x03ADB298 - 0x03ADB4BC; read as
  `[0x104501F8]` by 0x0345E700 / 0x0345E8E8 / +0xF0's +0x1C), 0x0345E340 / 0x0345E518 the transport (`[0x10450294]`, read unchecked
  at 0x0345E3B8 / 0x0345E598). Pass 4 doesn't run it, so these stay unmade (logged at the press and at InetStart).
- **Its update 0x033AA24C** (state +0x78): r30 = `[NetSystem +0xF0]` (0x033AA270), its vtable at +0x5C (0x033AA284); state 0 calls
  vtable +0x1C (0x033AA288): 0 -> the error (2, the error info from the object's +0x30 - +0x44), else state 1; state 1 calls +0x24
  (0x033AA2B4): its result to +0x74 (0x033AA2CC). (Pass 3's "+0xF0's vtable +0x5C" meant the vtable at +0x5C, its methods +0x1C / +0x24.)
  Its result getter 0x033AA334 is `lwz r3, 0x74(r3); blr` (run 113 wrote +0x74 through it).
- **The request**: the room controller (NETROOM +0x132C8, 0x02294A38) sends a request with 0x029D8EE8(controller, kind): refused while
  NETROOM +0x137B0 is set (a request busy: 0x029EB730, -0x3EC), else +0x44C = 0, +0x137B0 = 1 and the kind's case (jump table 0x029D8FB4):
  0 a no-op 0x0338BBD4, **1 InetStart** (0x029D9148: its delegate the member function 0x029DBE68, 0x029D9190 / 0x029D919C; the request
  at 0x029D9258), 2 0x029D92B0, 3 Matching B, 4 Search (0x029D9780), 5 Matching C, 6 0x029D9AC4 (Referee at 0x029D9B8C), 7 Matching A, 8
  Update, 9 Cleanup (0x029D9F2C), 0xA TerminateStart (0x029D9F7C). Kind 1 comes from 0x029DAA68(controller, r4): when the controller
  is idle (0x029DAA10: NETROOM not busy, +0x451 0) it calls 0x029ECC98, 0x0290C258, 0x02A1584C, sets +0x452 = r4, requests kind 1 and
  sets +0x451 = 1 (0x029DAAC4). Its callers: the friend list's state 1 (0x0229577C -> 0x02295788, and 0x02296050) and a net scene's
  init step (0x0217A2BC).
- **Its handler 0x029DBE68** (controller, -, r5 the result, r6 the error info), **proven**: on **1** `0x029EE0DC(NETROOM, 2)`
  (NETROOM +0x1379C = 2, 0x029EE0E0), NETROOM +0x137B0 = 0 (0x029DBEAC), the controller's +0x44C = 1 (0x029DBEB0); on **2**
  `0x029EB9D0(NETROOM, error info, 0)` (NETROOM's error: run 113's popup 3 and teardown), +0x137B0 = 0, +0x44C = 2; else +0x137B0 = 0,
  +0x44C = r5. So the game's own handler writes everything its next step reads; **pass 4 writes nothing else** (the task's +0x74 = 1,
  as pass 3 writes 2).
- **What comes after it (read up to here)**: the controller's update 0x029DA120 (while +0x451) waits while NETROOM +0x137B0 is set
  (0x029DA188), then dispatches on its state +0x444 (0x029DA198; table 0x029DA1C8) with r5 = NETROOM +0x1379C (0x029DA1A8). In state 0:
  the host flag +0x344 (set by 0x029DACE0, from 0x0217F024) with the inet state 1 -> kind 2, state 2; the join flag +0x3E8 (0x029DAD74,
  a Join) with the inet state 2 -> kind 6, state 4; +0x441 with 2 -> kind 6, else kind 5, state 3; else the +0x3FE countdown / +0x400
  (0x029DA888) -> kind 4, Search. States 2 / 3 / 6 on +0x44C == 1 -> 0x029D9FA0 (0x029EBE54, the own station added, state 7); state 9 ->
  Cleanup, 0xA -> TerminateStart, 0xB -> off. With none of the flags set after InetStart's 1 the controller **stays in state 0**
  (proven); the friend list's state 1 doesn't wait for InetStart (on the request taken it goes to its state 2, the list, 0x022957C0;
  refused: NETROOM's error state 8, 0x029EB7FC). Join (0x02295C04 -> 0x029DAD74) or Create Room (0x029DACE0) is the player's, and the
  next request is then kind 6 / 5 (Referee / Matching C) or kind 2 / 4 (Matching / Search), each stopped with 2 as pass 3
  (**inferred**: which one each button takes, and what the list does while the controller idles, is what the run shows).

### The Pia wrapper and NetSystem +0xF0 (read)

The Pia manager is a 0x4C-byte object (ctor 0x0345DF14, no vtable; +0 NetSystem, +4 a byte (0x0345E83C: set -> 0x0345E7C8, clear
-> the session's create 0x0345E7D0; a join, inferred), +0x20 an embedded Pia object), made at lib::net's init (0x03396EF0, from 0x0339BA54) and kept at NetSystem +0xF4 (0x03396F4C). NetSystem +0xF0 is a 0x68-byte
object (ctor 0x033981AC; vtable 0x1019B0F8 at its +0x5C, 0x033981E8 - 0x033981F8; +0 NetSystem; +0x60 the Pia manager, set by its
+0x2C at 0x03398E20), stored at 0x03396F28. Both exist without InetStart; Pia's singletons (`[0x104501F8]` NexFacade, `[0x10450290]` the
session, `[0x10450294]` the transport) are what InetStart (and the matching) would make. The wrapper is called only by direct `bl`
(no pointers to it): InetStart's start, TaskMatching's helpers (0x033AB34C -> 0x0345E8E8, 0x033AB354 -> 0x0345E83C, 0x033AB5CC ->
0x0345E890), Cleanup's update (0x033A9378 -> 0x0345E890), +0xF0's +0x4C (0x03399164 -> 0x0345E944), and 0x03397028's `b` to
0x0345E260.

| hooked entry | what it is | its failure return (read) | pass 4 on a null / unmapped object |
| --- | --- | --- | --- |
| 0x0345E260 | Pia's library set-up | none (1 on every path) | logged, runs |
| 0x0345E2F0 | NexFacade's create | none (1) | logged, runs |
| 0x0345E340 | the transport's set-up (`[0x10450294]` +0x28 unchecked) | none (1) | logged ("UNGUARDED"), runs |
| 0x0345E518 | the transport's buffers (r4 the parameters) | **0** (0x0345E55C: parameters +0x48 == 0) | r3, r4, or (+0x48 set) `[0x10450294]` -> **0** |
| 0x0345E6A0 | the session's jobs (reads [r4]) | none (1) | logged, runs |
| 0x0345E700 | NexFacade +0x64's vtable +0xC (`[0x104501F8]` unchecked) | none (1) | logged ("UNGUARDED"), runs |
| 0x0345E74C | the session's settings from [r3] | none (void) | logged, runs |
| 0x0345E7C8 | `li r3, 0; blr` (0x0345E83C's when the manager +4 is set: a join, inferred) | always 0 | logged, runs |
| 0x0345E7D0 | the session's create (0x03B015E0 on `[0x10450290]`; [r3] +0x6C) | **0** (0x0345E80C - 0x0345E824: 0x03B015E0 < 0) | r3, [r3] or `[0x10450290]` -> **0** |
| 0x0345E83C | create or join (0x0345E74C on [r3], then 0x0345E7C8 / 0x0345E7D0) | **0** (its callees') | r3 or [r3] -> **0** |
| 0x0345E890 | the session's end (checks `[0x10450290]`; [r3] unchecked) | none (1) | logged ("UNGUARDED" for [r3]), runs |
| 0x0345E8E8 | NexFacade's 0x03ADC3BC / 0x03ADBADC | none (1) | logged, runs |
| 0x0345E944 | 0x03ADB9E8(r5 + 8) when the manager +4 is 0 | **0** (0x0345E980; 0x03ADB9E8 < 0) | r3, or (+4 clear) r5 -> **0** |
| +0x14 0x033982C8 | an update (only when +4 == 2) | not read | logged, runs |
| +0x1C 0x033987E0 | InetStart's update state 0 | **0** (0x0339881C: NexFacade null) | r3 -> **0** |
| +0x24 0x03398B74 | InetStart's update state 1 | not read | logged, runs |
| +0x2C 0x03398DCC | the set-up (+0x60 = the Pia manager) | not read | logged, runs |
| +0x34 0x03398E84 | a stop (`[0x10450290]` checked; its vtable +0x74) | none (1) | logged, runs |
| +0x3C 0x03398EF0 | (session) | **0** (0x03398F2C: the session null) | r3 -> **0** |
| +0x44 0x0339900C | | not read | logged, runs |
| +0x4C 0x03399134 | 0x0345E944 on +0x60 | **0** (0x033991D0) | r3 or +0x60 -> **0** |
| +0x54 0x033991EC | | not read | logged, runs |
| +0x5C 0x03399BC4 | (+4 = 7; session) | **0** (0x03399C00: the session null) | r3 -> **0** |
| +0x64 0x03399C98 | | not read | logged, runs |
| +0x6C 0x03399CE0 | (`[0x10450290]` unchecked; `[0x103408D8]`) | none (void) | logged ("UNGUARDED"), runs |
| +0x74 0x03399D80 | (`[0x103408D8]`) | none (void) | logged, runs |

The vtable's +0xC (0x03399DD0) is the destructor (`cmpwi r3, 0`), not hooked. Where a function has no failure return of its own the
hook **doesn't make one up**: it logs the call (with which object is null or unmapped: "UNGUARDED, it runs") and runs it. So a null
read there is the game's own (its crash, if any, is the next wall, named in the log line just before it). Every call is logged with
the function, its caller (LR - 4), r3 - r6, r3 as mapped / null / unmapped (and whether it is NetSystem +0xF0 or the Pia manager), and
Pia's three singletons; per function the first 8 calls, then the 16th, 32nd, ... (a guarded or unguarded-null call up to 64).

### The main menu vs the Online menu (read; the fix)

Both are `MenuButtonSequenceScene`, so its init (0x02189EEC, the probe's "main menu" hook since 0168) runs for both. The root's state
enter 0x02C881D4 (r31 the root, 0x02C881E0) reads its state +0x8C (0x02C881F8) and, for 1 - 0x22 (0x02C84170), changes to
`MenuButtonSequenceScene` (its name 0x1010DB68, the change at 0x02C88288); r31 is still the root at the change request's entry
(0x033BA034). The state 0x2A (WifiViewTopScene) takes its child's result 1 to the state 2 (the main menu, 0x02C87E98) and 2 to the state
4 (0x02C87AD0 / 0x02C87AD4 -> 0x02C87AFC / 0x02C87B04): **the Online menu** (run 113: 0x2 -> 0x2A, the child's result 2, the change
from 0x02C88288 at +16.0). The probe now takes the root's state at that change (levels 3 and 4): the state 2 (or a state not seen:
the old rule) is the main menu; any other is said ("MenuButtonSequenceScene's init ... for the root's state 0x4 (the game's Online
menu ...): not the main menu") and the run, the scene trail and pass 3's state go on. WifiViewTopScene is marked ended there (its last
step kept for the summary, no longer read by the step watch or the stall guard). Its 10 words are checked at levels 3 and 4; not as
read: the old rule, said.

### What pass 4 does

- Everything pass 3 does (level 4 is level 3 plus this), with the main menu fix above.
- **InetStart given 1**: its start and update not run, +0x74 = 1 through its getter; the game's handler then writes the controller's
  state. Nothing else is written, nothing is started: Cemu stays offline (no Pia, no NEX, no socket; the game's network calls still
  refused). TaskMatching / Search / Referee / Update / DataStore stay stopped with 2.
- **Hooks**: the 13 Pia wrapper entries, the 13 +0xF0 methods and the handler 0x029DBE68 (27). **All or none**: 70 words (the proof
  above: the request, the handler, the controller's reads, InetStart's start / update calls, NetSystem's stores, the failure exits),
  the 26 entries and the 13 vtable slots (data, checked at the install); one not as read places none of pass 4, and InetStart stays
  stopped (pass 3), said in the log and on screen. `check_gameplay_sites.py` carries the 106 code words; `check_loaded_words.py`
  checks them as Cemu's loader leaves them.
- **Watched each frame**: the room controller (+0x444 state, +0x44C result, +0x451 on, +0x344 host, +0x3E8 join, +0x441) and NETROOM
  +0x1379C / +0x137B0, a line when they change (an event for the stall guard). The stall guard covers pass 4 (it runs at level >= 3).
- **The summary** (`smash4_friends_probe.txt`): the Online menu's count next to the main menu's; "pass 4 (0176): InetStart given 1
  ...: N; the game's InetStart handler 0x029DBE68 called: N"; the Pia wrapper's calls and +0xF0's with their counts; the guarded calls
  (the last reason each); the screens after the friend list; the controller's last state.

### What pass 4's log will answer

| log line | answers |
| --- | --- |
| `the game's InetStart handler 0x029DBE68 ...: the result 1`, `the room controller ...: ... +0x1379C (the inet state) 2` | that the game takes InetStart's 1 (no popup 3, no Cleanup) |
| `screens after the friend list`, the net sequence's phases | whether the list stays open and what Join / Create Room open |
| `lib::net request ...` after it, `task ... STOPPED` | which request each button makes next (kind 6 / 5 / 2 / 4) and that it is the next wall |
| `the Pia wrapper's 0x...`, `NetSystem +0xF0's +0x..` (and `GUARDED` / `UNGUARDED`) | which Pia calls the game makes without InetStart's objects, from where, and which the guard answered |
| `MenuButtonSequenceScene's init ... not the main menu` | the Online menu counted right (run 113's "back at the main menu" at +16.0) |

## 13. Pass 5 (patch 0179, `F5_probe.bat` 5)

### Pass 4 in the field (run 116, F5L4)

Two tries (`F5_probe.bat` 4, the 0175 kit plus 0176), the same both times:

- Online pressed once; the Online menu shown 3 times (counted right now: "back at the main menu: 0"); With Friends opened
  `MeleeFriendSequenceScene` and `WifiViewFriendListScene` each time. The stall guard saw no stall.
- **InetStart given 1** (x2) and the game's handler 0x029DBE68 ran (x2): NETROOM +0x1379C = 2, the controller's +0x44C = 1, no popup.
  Pass 4's question 1 answered: **the game takes InetStart's 1**.
- **The Pia wrapper: no call.** NetSystem +0xF0: only +0x14 (0x033982C8, 27382 calls, the per-frame one). **Guarded: none.** So
  without InetStart's objects, nothing on the way to the next wall touches Pia.
- The next request: **Referee** (kind 6, from 0x029D9B8C, lib::net 0x0338BF18), stopped with 2 at +0x74; the probe's note said its
  getter doesn't read +0x74. The controller then stayed in its **state 4** (+0x44C 0) until **popup 3, about 60 s later** (at +83.5
  after +23.6 and at +152.5 after +92.6), then `Cleanup`, `TerminateStart` (given 1) and the Online menu. The controller's flags: the
  first try +0x441, the second +0x3E8 ("join" in pass 4's watch).
- Tasks: 14 started and ended; results given InetStart 1 x2, Referee 2 x2, Cleanup 1 x2, TerminateStart 1 x2, TaskConfig / Profile /
  Report / WFP 2; network calls refused: 0.

So the wall is Referee, and the reason it didn't move was the probe's own: its answer went to the wrong field.

### Referee's result field (read; proven)

Read in both exes (cross_f v288, be400445; every word the same):

- **The getter** (vtable 0x1019BC28 +0x34) is 0x033ACB08: `lwz r3, 0x80(r3); blr`. Its name is at 0x1019BC20; its ctor is called at
  0x033AC604.
- **+0x74 is not a result here**: the ctor builds its own completion delegate there (0x033AC60C `addic. r3, r31, 0x74`, 0x033AC638
  `stw r31, 0(r3)`), then +0x80 = 0 (0x033AC640) and its state +0x84 = 1 (0x033AC648).
- **+0x80 is the result**: the update 0x033AC828 returns it (0x033ACA74); its success callback writes 1 (0x033ACA90 / 0x033ACA94), its
  error path 2 (0x033AC904 / 0x033AC908); 3 when NetSystem +0x100 is null.
- So pass 4's 2 at +0x74 overwrote the delegate and left +0x80 = 0: the delegate caller 0x033A8DFC read 0 ("running") and the
  controller waited (run 116's state 4) until its own timer (below).

**Every other task reads +0x74.** All 18 task classes (the callers of the base ctor 0x033A8A80, each class's vtable +0x34):

| task | vtable | getter | reads |
| --- | --- | --- | --- |
| TaskCommunity | 0x100C2F90 | 0x02A44F28 | +0x74 |
| TaskConfig | 0x100C2FD4 | 0x02A451F0 | +0x74 |
| TaskProfile | 0x100C3018 | 0x02A4557C | +0x74 |
| TaskReplay | 0x100C3064 | 0x02A45A24 | +0x74 |
| TaskReport | 0x100C30A8 | 0x02A45D6C | +0x74 |
| TaskShared | 0x100C30F4 | 0x02A464EC | +0x74 |
| TaskTournament | 0x100C3148 | 0x02A46E8C | +0x74 |
| TaskWFP | 0x100C3188 | 0x02A471E0 | +0x74 |
| TaskCleanup | 0x1019BA84 | 0x033A95CC | +0x74 |
| DataStore | 0x1019BAC8 | 0x033A9FA4 | +0x74 |
| InetStart | 0x1019BB20 | 0x033AA334 | +0x74 |
| Login | 0x1019BB60 | 0x033AAA00 | +0x74 |
| Logout | 0x1019BBA0 | 0x033AABD8 | +0x74 |
| TaskMatching | 0x1019BBE8 | 0x033AC148 | +0x74 |
| **Referee** | 0x1019BC28 | 0x033ACB08 | **+0x80** |
| Search | 0x1019BC68 | 0x033ACDA8 | +0x74 |
| TerminateStart | 0x1019BCB0 | 0x033ACF9C | +0x74 |
| Update | 0x1019BCF0 | 0x033AD230 | +0x74 |

### What the game does with Referee's result (read)

- **The request**: the room controller (NETROOM `[0x102F711C]` +0x132C8) asks through 0x029D8EE8 (its kinds' table 0x029D8FB4; 14
  callers, each a kind: 0x029DA06C 7, 0x029DA090 3, 0x029DA0C4 5, 0x029DA214 2, 0x029DA2B8 6, 0x029DA354 6, 0x029DA390 5,
  0x029DA3E4 4, 0x029DA450 0, 0x029DA77C 9, 0x029DA7E0 10, 0x029DA9C4 0, 0x029DAABC 1, 0x029DB12C 8). Kind 6 (0x029D9AC4) builds the
  delegate with the handler **0x029DBD34** and calls lib::net 0x0338BF18 at 0x029D9B8C. The handler only writes NETROOM +0x137B0 = 0
  and the controller's +0x44C = the result.
- **The controller's update** 0x029DA120 (its jump table 0x029DA1C8), **state 4** (0x029DA4B4):
  - +0x44C **0**: waits (run 116).
  - **1**: state 5 (0x029DA4F4): 0x033931CC, 0x0338B590 (copies NetSystem +0x100's +0xA8 record: the one Referee fetches, never
    fetched here), then 0x02A16714 (the save data 0x0300B404(0x104D162C) and its save calls; nonzero -> NETROOM error -0x3EF).
  - **anything else**: 0x029DA52C -> **0x029DA030, the next matching request**: +0x3E8 set -> 0x029DA020 (+0x348 == 1) picks
    TaskMatching **kind 7** (state 6) or **kind 3** (state 2); else +0x441 set -> **kind 5** (state 3); neither -> NETROOM error
    -0x3EC (0x029DA0E8).
- **Chosen: 2.** It is Referee's own error value; the game reads it as "no referee data" and goes on to the matching request,
  without the record 1 would copy or the save write 1 would make. Proven from the code; what the run does next is the field's answer.

### The tasks after Referee (read)

- **TaskMatching** (vtable 0x1019BBE8, getter +0x74): kind 7 (0x029D9BE4), kind 3 (0x029D94AC -> 0x0338C270 at 0x029D95EC), kind 2
  (0x029D92B0, 0x0338C270 at 0x029D9454) with the handler **0x029DBCB0**, kind 5 (0x029D97D8: 0x0338C61C at 0x029D994C, or
  0x0338C5F4 -> 0x0338C438 at 0x029D9A6C) with **0x029DBD50**. On 2 / 3 the handlers write +0x458 = 2 and call NETROOM's error
  0x029EB9D0 (0x029DBD04 / 0x029DBDA4); the states 2 / 3 / 6 then go to the state 0 (0x029DA5D4, 0x029D87A8). On **1** they go to
  0x029D9FA0: the controller makes its own station through the lib::net session object (0x029EBE54), state 7 (0x029D8470), and waits
  up to 0x708 frames for the join state NETROOM +0x11B10 == 2, else -0x3EC (this section first said NETROOM +0x2E00, which is R +0,
  another field: 15.1). That needs a real NEX / Pia session (the matchmake session and its
  station): **no local answer gets further, so TaskMatching stays stopped with 2** (as passes 3 and 4) and is logged.
- **Cleanup** (kind 9) and **TerminateStart** (kind 10): the teardown after an error, given 1 (pass 3's rule).
- **Search** (kind 4) and **Update** (kind 8): not on this path; stopped with 2.

### The 60 s popup (read; proven)

The flags come with a timer: 0x029DAD74 (from the friend list 0x02295C04, which copies 0xA0 bytes to +0x348 and sets +0x348 = 1)
sets +0x3E8; 0x029DAEB8 (from 0x0217F114) and 0x029DAF4C (from 0x02295F48 / 0x02295F74; the list entry +0x988, words to +0x404 /
+0x408) set +0x441 (+0x440 0 / 1). Each starts 0x029DAC78 (+0x46C = 1, +0x474 = 0xE10 frames, +0x470 = 0). 0x029DB378, called
from NETROOM's 0x029ED1D8, counts it; at the limit NETROOM's error -0x3EB (0x029ED1EC / 0x029ED1F4): **run 116's popup 3, 60 s
after the flag**. Which button sets which flag is **inferred** (pass 4 called +0x3E8 "join"; the friend list's entry route makes
+0x441 look like joining the friend's room, the 0xA0-byte copy like a room's settings).

### What pass 5 does

- Everything pass 4 does (level 5 is level 4 plus this).
- **Referee given 2 at +0x80**, the field its getter reads: its start and update not run, its +0x74 delegate left alone. The probe's
  result writer now writes each task's getter field (the 18-entry table above; only Referee's isn't +0x74). Nothing else is written,
  nothing started: Cemu stays offline (no Nintendo or Pretendo connection, no NEX or Pia object made or faked, no online files).
- **Logged from Referee on**: each task's start ("[fp] 0179 ... task NAME: vtable, its result getter reads +0x..; asked by: ..."),
  the request's kind and site and the caller's lr (a back-chain walk, at most 8 frames), the request at lib::net's queue, the game's
  Referee handler 0x029DBD34 and the matching handlers 0x029DBCB0 / 0x029DBD50 (the controller, the result, its state). The watch
  line adds +0x348, +0x440, +0x458, the timer (+0x46C, its limit +0x474) and NETROOM +0x2E00 (R +0, not the join state; 0180's watch
  line reads the join state NETROOM +0x11B10 instead: 15.1).
- **3 hooks, all or none**: 86 code words (Referee's ctor / update / getter, the request, the kinds' builders, the handlers, the
  controller's state 4 / 5 and 0x029DA030, the timer, the flag setters), the 18 getters (slot and word) and the 14 request sites,
  checked at the install. One not as read: "pass 5 NOT placed", Referee stopped as pass 4. `check_gameplay_sites.py` carries the 134.
- **TaskMatching stays stopped with 2**: the game then takes its error path (+0x458 = 2, NETROOM's error), which is what the log
  should show.

### What pass 5's log will answer

| log line | answers |
| --- | --- |
| `task Referee ... reads +0x80`, `Referee given 2 through its getter's +0x80` | the answer reached the field the game reads |
| `the game's Referee handler 0x029DBD34 ...: the result 2` | the game took it (+0x44C = 2) |
| `task TaskMatching ...: asked by: ... the kind 7 / 3 / 5 ...` | which matching request each button makes (+0x3E8 or +0x441, +0x348) |
| `the game's matching handler 0x029DBCB0 / 0x029DBD50 ...: the result 2`, the watch's +0x458 | the matching wall and the game's error path after it |
| the popup's time against the flag's, the watch's timer | whether the 60 s timer or the matching error ends the try |
| `tasks after Referee` | anything the reading missed (a task not in the table, a request site not in the 14) |

## 14. Pass 5 in the field (run 122, F5L5)

One PC, the 0177 - 0179 kit (Actions run 48927717522), `F5_probe.bat` 5; Create Room pressed twice, Join twice.

- **The 60 s wait is gone.** Each press: Referee given 2 through +0x80, the game's Referee handler 0x029DBD34 wrote the controller's
  +0x44C = 2, and state 4 went on to its matching request in the same frame (+79.9 s, +86.5 s, +98.1 s, +134.0 s).
- **Create Room asks for TaskMatching kind 3** (0x029D8EE8 from 0x029DA090: lib::net 0x0338C41C, the controller's 0x029D95EC), handled
  by 0x029DBCB0. **Join asks for kind 5** (from 0x029DA0C4: lib::net 0x0338C7C8, the controller's 0x029D994C), handled by 0x029DBD50.
  Both callers come from the controller's update 0x029DA530 (the room scene 0x029ED318 < 0x029EDCD0). Kind 7 was not seen.
- **TaskMatching stopped with 2:** the handler called NETROOM's error 0x029EB9D0, +0x458 = 2, +0x44C = 2, the controller's state back
  to 0; popup 3 at once (0x02A5E100 from 0x02ABB1D8): "Unable to start game." for Create Room, "Unable to join room." for Join.
- **Then the teardown:** TaskCleanup (kind 9, from 0x029DA77C) and TerminateStart (kind 10, from 0x029DA7E0) given 1; popup 1
  (from 0x02177C78) about 1.2 - 7 s later; the game went back to the With Friends screen (MenuButtonSequenceScene >
  MeleeFriendSequenceScene > WifiViewFriendListScene) and asked for InetStart again (kind 1, from 0x029DAABC), given 1.
- No Pia wrapper call, nothing guarded, no network call refused, no error code. NETROOM +0x2E00 (R +0, the word 0179's watch read)
  stayed 0xFFFFFFFF; the word the controller waits on is the join state NETROOM +0x11B10 (15.1), which 0179 didn't watch.
- **The next wall:** TaskMatching's success. On 1 the controller makes its own station through the lib::net session (0x029EBE54) and
  waits up to 0x708 frames for the join state NETROOM +0x11B10 == 2 (15.1); that needs a match session the probe can't fake. This is where the bridge to our
  own netplay link starts (made-up profiles for each player, Cemu still offline).

## 15. The room bridge: design

Design only (nothing here is implemented). The question: what TaskMatching's success needs, what the room needs after it, and the
smallest set of Cemu-side stand-ins that lets Create Room / Join reach the game's own room (the With Friends character select) with
our iroh link carrying the room in place of Nintendo's servers. The user's constraints hold throughout: no online files, Cemu never
contacts Nintendo or Pretendo, made-up profiles per player are fine, Cemu runtime hooks only (no new rpx), and the battle stays our
rollback (the F2 - F4 path: the host's match copied to the guest).

Every address is cross_f v288's. **Both exes agree word for word** over every range read for this section (compared again for it):
the room code `0x029D8000-0x029F6000`, lib::net `0x03384000-0x033B0000`, the game's Pia wrapper `0x0345E000-0x0345F000`, the event
hub `0x030B6300-0x030B6A00`, the friend sequence's phases 2 - 4 `0x021788C8-0x02178C80`, and the data at `0x10156F18` (the hub's
vtable) and `0x104188D8` (the message type -> channel table): zero differences. Tags: **proven** = read in the code; **inferred** =
what the code suggests, for a run to confirm.

### 15.1 A correction: the controller waits for NETROOM +0x11B10, not +0x2E00 (proven)

The controller's update 0x029DA120 sets `r6 = 0xED10` before its jump table (0x029DA17C `lis r6, 1` / 0x029DA180 `addi r6, r6,
-0x12f0`; the table's entries are `b` words, state i at 0x029DA1C8 + 4i). State 7 (0x029DA5FC) does `add r6, r31, r6` (r31 =
NETROOM) and `lwz r10, 0x2e00(r6)`: the word it waits on is **NETROOM +0x11B10 = R +0xED10**, R being the record block at NETROOM
+0x2E00. Sections 13 / 14 first said +0x2E00 (corrected there with 0180) and 0179's watch line read R +0, which is another field;
that is why run 122 saw +0x2E00 stay 0xFFFFFFFF (0180's watch line reads +0x11B10).
Call R +0xED10 **the join state**. State 7 (counter +0x468, limit 0x708 frames):

| join state | the controller does |
| --- | --- |
| 2 | **success**: state 8, +0x454 = 1, +0x458 = 1, +0x44C = 1, `0x029ED8C0(NETROOM, 2)` (NETROOM +0x1378C = 2: the room's main state machine at NETROOM +0x13788 is asked to go on) |
| 3 | +0x458 / +0x44C = 2, state 0 (0x029D87A8), NETROOM's error -0x3EC (0x029EB730) |
| 4 | the same error, state 3 |
| 0 / 1 | waits; after 0x708 frames the same error |

Who writes the join state (proven; every store to R +0xED10 in the room code):

| writer | value | when |
| --- | --- | --- |
| 0x029E6F18 (R's "take a record for my station", from 0x029EBE54) | **1** | the lib::net session says this PC is not the host (0x029EE838 -> session +4 == 0) |
| | **2** | the host: a free station record found (0x029E4DD4), filled (+4 = 1, +9 = 1, +0x148 bit 0x8000), R +0xED14 = 1 |
| | **3** | no record free (room full) |
| 0x029E7964 (the setter), reached only from the type 0x8F message's handler 0x029EE4E4 | the message's word | a refusal from the host (0x029EBD0C sends 0x8F with 4) |

**Open (the one gap in the reading):** on a guest the join state goes to 1 and no store of 2 was found: the host's answer 0x8E
(below) is taken by 0x029EE424 -> R 0x029E763C, which sets R +0xED14 = 1 and the slot bytes but not +0xED10. Either a store reached
indirectly was missed, or the guest's state 7 leaves another way. Stage 0183's reading answered it (section 18.1: R's per-frame 0x029E62B4 stores 2 at 0x029E65A4);
the fallback planned here was to write 2 through the game's own setter 0x029E7964 once 0x029EE424 has taken the host's record (section 15.6).

### 15.2 TaskMatching's success path (kinds 3 and 5)

- **The handlers on 1 write almost nothing (proven).** 0x029DBCB0 (kinds 2 / 3 / 7) and 0x029DBD50 (kind 5): on 1 only NETROOM
  +0x137B0 = 0 (the request no longer busy) and the controller's +0x44C = 1; on 2 / 3 also +0x458 = 2 and NETROOM's error 0x029EB9D0.
- **The controller then (proven):** states 2 / 3 / 6 (0x029DA594) see +0x44C == 1 and call 0x029D9FA0: unless already in state 7,
  `0x029EBE54(NETROOM)` (the own station), state 7, the timer cleared (0x029D8470), +0x468 = 0.
- **0x029EBE54, the own station (proven):** reads the lib::net session object `[0x104292F0]` (0x0338D0FC ignores its argument and
  returns that word): its +0xC (0x0339AD88, this PC's **station id**), +4 (0x0339AD80, **is host**), and nn_fp `GetMyPrincipalId`
  (0x0339747C). It does nothing if the join state is already set. Then:
  - **host** (+4 set): `0x029EBBC8(NETROOM +0x48, info)` puts the station in NETROOM's station table (4 entries of 0x14 bytes at
    NETROOM +0x60: +0 station id (0xFF empty), +4 principal id, +8, +0xC state 2, +0x10 the host byte; table +0 the host's index,
    +1 the local index), then `0x029E6F18(R, index, NETROOM +0xB0, [NETROOM +0x1C4])`: join state 2 (above). NETROOM +0xB0 is this
    PC's 0x120-byte player block (+0x114 = the number of players on this PC: 0x029E6F18 takes a record for each, inferred).
  - **guest** (+4 clear): sends room message **0x8D** "to the host" (dest -1) with the 0x14-byte station info and the 0x120-byte
    player block, then 0x029E6F18 with no station: join state 1.
- **What TaskMatching itself would have made** (its helpers 0x033AAF1C / 0x033AB298 / 0x033AB530, section 4.3): the NEX gathering
  (NetSystem +0xF0's +0x2C / +0x3C / +0x4C) and the Pia session (0x0345E83C / 0x0345E8E8). The room code never reads either
  directly (below): it reads the lib::net session object and talks through lib::net's messages. That is what makes a bridge small.

### 15.3 What the room code uses of lib::net (proven: every call from 0x029D8000-0x029F6000 into lib::net / Pia)

| what | where | count |
| --- | --- | --- |
| the session object `[0x104292F0]` | getter 0x0338D0FC; +0 == 1 "in session" (0x0339AD6C, NETROOM's update 0x029ED284); +4 host (0x0339AD80); +0xC own station id (0x0339AD88); a member's round trip (0x0339AD90, 0x029EEAF0); a member lookup (0x0339B150, 0x029E6318) | 19 |
| **send a message** | to a station 0x0338CE60 / 0x0338CF50, "to the host" 0x0338CEB0, "to all" 0x0338CF00 / 0x0338CF9C: all four end in **0x033949DC** (lib::net's send queue) | 5 |
| the listener | register 0x0338D030 (from 0x029ED258, NETROOM's state 1 at login) / unregister 0x0338D084 | 2 |
| the requests | InetStart, Referee, TaskMatching, Search, Update, Cleanup, TerminateStart, Login, Logout (0x0338B9C0 - 0x0338C8E8) | 13 |
| other | the session clock word 0x03395250 (via 0x0338CFE8), 0x0338D000 (Pia call guarded by null), timers 0x0339D154 / 0x0339D188 / 0x0339D1E8 (OSGetTime only), 0x0338B100 x5, 0x0338B5xx (the Referee record), 0x03A58250 x1 (0x029EFF60, not read) | |

**The session object is refreshed every frame (proven).** lib::net's update 0x0339C1F8 calls `0x0345EA18([0x103408D8])` (which, only
when the context's byte 0 and +4 are set, fills the context's +8 block from NetSystem +0xF0 / Pia: 0x0339B228) and then **copies
0x158 bytes from the context +8 into `[0x104292F0]`** (0x0339AE2C at 0x0339C258). InetStart's start is what sets the context's byte
0 and +4 (pass 4 doesn't run it), so offline the copy is of an empty block every frame. Its layout (0x0339B228, 0x0339B388, 0x0339AEC4,
0x0339B0F4): +0 state (1 when NetSystem +0xF0's +4 == 2), +4 host, +8 own member index, +0xC own station id, +0x14, **16 members of
0x14 bytes at +0x18** (+0 1 present / 2 acknowledged, +4 station id or -1 free, +8 a second id, +0xC / +0x10 the round trip as
floats). The host broadcasts the member list as lib::net's own message type 4 when it changes, and answers a new member with types
0xE / 0x11 (0x0339B2A0 - 0x0339B470): lib::net's membership protocol runs on its own message layer.

### 15.4 The message layer (proven unless marked)

- **Send:** 0x033949DC(NetSystem, header, data, length) copies a 0x14-byte header (+0 type, +4 a 16-bit sequence from `[0x104292F4]`,
  +8 the station id, +0x10 flags: bit 1 / 2 / 4 = reliable / to the host / to all, inferred from the four callers) and the data into
  a ring at NetSystem +0 .. +0x10 (records of 0x1C + length, rounded to 8). The flush 0x03394E80 (from 0x0339BB7C) hands them to Pia's
  protocols; it does nothing while NetSystem +0xA986C is 0, which only InetStart's start sets (0x03394D20, from 0x033AA20C).
- **Receive:** Pia's two protocols are read by 0x03395530 / 0x033957D8 (from 0x03395094, only while Pia's session `[0x10450290]`
  exists and its +0x58 == 1): a message of type < 0x7F goes straight to lib::net's own listener (NetSystem +0xA9870: the membership
  above), one of 0x7F and up into a ring (NetSystem +0x418 capacity, +0x41C count, +0x420 / +0x424 head / tail, +0x428 records).
  **0x033948B8** (each frame from 0x0339C268) drains that ring, while the enable byte NetSystem +0xA9C7C is set (0x03394D20 again),
  calling the game's listener `[NetSystem +0xA9874]`'s vtable +0x14 (listener, source station id = record +0xC, type = record +0,
  record). The listener is NETROOM (its event hub, ctor 0x030B64C0, vtable 0x10156F24; +0x14 = 0x030B68B8).
- **The hub (0x030B68B8):** maps the type to a channel with the table at 0x104188D8 (channel 0: 0x80 - 0x83, 1: 0x84 - 0x85, 2:
  0x86 - 0x8C, **3: 0x8D - 0xA0, the room**, 4: 0xA1 - 0xA3, 5: 0xA4 - 0xA5, 6: 0xA6), wraps it with the station's index
  (0x029EEB0C) and calls the channel's listeners. Channel 3's listener is NETROOM +0x1D0's 0x029E1EB4 (registered by 0x029E18E0 at
  login); channel 6's is 0x029EC8A0 (a station index < 4 -> 0x029EC6D0: a station leaving, inferred).
- **The room's messages (channel 3).** The messenger at NETROOM +0x1D0 (begin 0x029E1D74 / 0x029E1CE8, append 0x029E1DF0, send
  0x029E1C34) puts a **CRC-32 of the payload in its first word**; 0x029E1EB4 checks it, takes only 0x8E / 0x8F until this PC has a
  room record (0x029E2BD0), and dispatches on type - 0x8D (table 0x029E1F78):

| type | sent by (size, to) | handled by | what (inferred from the code around it) |
| --- | --- | --- | --- |
| 0x8D | 0x029EBF60 (0x14 + 0x120, to the host) | 0x029EE40C -> 0x029EBD0C | **join request**: the host adds the station (0x029EBBC8), takes it a record (0x029E7304) |
| 0x8E | 0x029EBDBC (0x68 + 0x658, to all) | 0x029EE424 | **joined**: the host's station table and the new station's record |
| 0x8F | 0x029EBE18 (4, to all) | 0x029EE4E4 | **refused**: the join state = the word (4) |
| 0x90 / 0x91 | 0x029F4E84 (0x18) / 0x029F4B4C (0x60) | NETROOM +0x13238's 0x029F5654 / 0x029F56E4 | the room object's own sync (not read) |
| 0x92 | 0x029E4A94 (a station record's **0x658-byte part at +0xC**, via 0x029E3898 -> 0x029E1CE8) | R 0x029E73DC | **a station's record update**: section 4.4's "records replicated whole" is how the game does it (the same part 0x8E carries) |
| 0x93 / 0x94 / 0x9A | 0x029E810C / 0x029E5A08 / 0x029E3958 | R 0x029EAFAC / 0x029EB114 / 0x029E97A8 | record parts (not read) |
| 0x95 / 0x96 | 0x029E1660 / 0x029E67BC (2, to all) | R 0x029E84EC / 0x029EAE90 | (not read) |
| 0x97 | | NETROOM 0x029EFFA4 | (not read) |

Channels 0 - 2 carry types 0x81 - 0x83 / 0x88 sent from 0x029F15E0 - 0x029F3EF8 (NETROOM +0x13238's in-match side, inferred) and are
not needed for the room.

### 15.5 After the success: the room screen, the start, the battle

- **The room is the With Friends character select.** NETROOM +0x1378C = 2 moves NETROOM's main state machine (+0x13788, jump table
  0x029EDA9C); the friend sequence's phase 3 tests the record block (0x029EEEF4 -> R 0x029E5810) and goes to phase 4
  (`CharacterSelectFriendScene`, rules), then 5 / 6 (stage select, rules), 7 (the waiting stage), 8 (the all-ready gate on the host
  record's ready mask +0x138), 9 (`MeleeScene`), 0xA (back to the room's select, phase 4; 0xB / 0xC are the leave: 20.5): section 4.7. **Proven** for the phases' code;
  **inferred** that phase 3 waits for exactly this.
- **What it needs to show the other player:** the station table (NETROOM +0x48, from 0x8D / 0x8E), the other station's record (the
  0x8E answer, then 0x92 updates: its fighter, costume, ready bits), and its player block (the 0x120 bytes in 0x8D: name, Mii and
  the PC's player count, inferred). **All of it is the other PC's own game state, serialized by its own game.** The host's rules and
  stage pick travel the same way (the host's record; section 4.5, inferred). The friend list row needs the other player as a friend
  with a joinable presence (section 11's made-up friend, now fed from the link).
- **Pia / NEX calls on the way (proven for what the room code calls):** none directly. From the room on, the controller asks only for
  Update (kind 8, a NEX gathering update, 0x0338C8E8 from 0x029D9EDC: when the room changes, inferred), and at the end Cleanup /
  TerminateStart; nn_fp `UpdateGameMode` (the presence). Everything else is lib::net messages.
- **The battle** is section 5's option (b): at phase 9 the online byte, the SETTINGS net type and input mode 1 (0x02FF298C) are put
  to local for the battle, the F2 kit's match copy runs from a second entry at the friend set-up 0x02176380, the rollback plays, and
  phase 0xA takes everyone back to the room (20.5). The game's own in-match messages (channels 0 - 2, lockstep input) are never used.

### 15.6 Where the stand-ins go: three approaches

| | **A. Answer the room's state** | **B. Real Pia over our socket** | **C. Bridge lib::net's message layer (recommended)** |
| --- | --- | --- | --- |
| idea | hooks answer every lib::net / Pia call and **write NETROOM's records, station table, slot map and ready masks** from our link (section 4's trick route) | run InetStart's start, TaskMatching, Pia's session for real; replace nsysnet / Pia's transport with the iroh link | answer TaskMatching with 1, **fake only the lib::net session object**, and carry **the game's own room messages** (0x033949DC out, 0x033948B8 in) over iroh |
| what must really exist | nothing of Pia / NEX; our own copy of every record layout | NexFacade, a NEX gathering (CreateMatchmakeSession / JoinMatchmakeSession), NEX login (the 102-1021 token), NAT detection, Pia session keys and station URLs from NEX | NETROOM and its messenger (the game's, already alive offline: the listener is registered at login), the session block (0x158 bytes we write) |
| what we must know | the 0x3A18 records, the 0x658 room state, the slot map, every field each screen reads | NEX's and Pia's protocols, i.e. **a NEX server in Cemu**, which the main line excludes ("do not emulate NEX / Pia / servers") | the session block (read, 15.3), the message record (read, 15.4), the member list; **not** the record layouts: the game serializes them |
| hooks | many, one per field and per screen | few in the game, but a server emulator outside it | ~6 (15.7) |
| risk | high: every missed field is a wrong screen or a desync | very high, and against the constraints (B can't start without NEX login: no online files) | medium: the open points in 15.8 |
| 3-4 players | per-record work again | (as the game) | routing by station id over the 0173 mesh |

**Recommendation: C.** It is A done at the right height: the game keeps doing all of its own room logic on both PCs (join, record
assignment, picks, ready, host migration), the bytes on the link are the game's own messages with their own CRC, and Cemu fakes only
what TaskMatching and Pia would have left behind: one result, one 0x158-byte block per frame, and a message pipe. B is rejected: it
needs the NEX login this whole route exists to avoid, or a NEX server in Cemu.

### 15.7 Approach C in detail (hooks in Cemu, code-word checked as 0168 - 0179; inferred until each stage's run)

1. **The results** (pass 5's writer by getter field): TaskMatching kind 3 (Create Room) and kind 5 (Join) given **1** at +0x74 when the
   bridge says so (the host: always; a guest: once the link says the host's room is open, else 2: the game's own "Unable to join room.").
   Update (kind 8) given 1; Referee stays 2 (pass 5); Cleanup / TerminateStart 1; Search / DataStore stay 2.
2. **The session block**, at 0x0339C258 (`bl 0x0339AE2C`): instead of the copy, write `[0x104292F0]` from the bridge: +0 = 1, +4 = host,
   +8 = own member index, +0xC = own station id, a member per player in the room (+0 = 2, +4 station id, +8 its principal id), the rest
   +4 = -1. **Station id = the player's made-up principal id** (0x7E......, pass 3's `smash4_net_fake_id.txt`): unique per PC, the same
   on every PC, and already what `GetMyPrincipalId` returns. The context `[0x103408D8]` byte 0 stays 0, so 0x0339B228 (Pia) never runs.
3. **Send**, at 0x033949DC's entry: take (type, station id, flags, data, length), forward types 0x7F and up on a new mux channel
   **CH_ROOM = 4** of the existing iroh connection (reliable, ordered; channels 0 - 3 are taken), return what the function returns (the
   next sequence, 0x033949B4's rule) and queue nothing (the flush stays idle: NetSystem +0xA986C 0). Types below 0x7F (lib::net's
   membership) are logged and dropped: the bridge's member list replaces them.
4. **Receive**, before 0x033948B8 runs: write each message from the link as a lib::net record (0x1C header: +0 type, +0xC the sender's
   station id, +0x14 length, +0x18 the data pointer; data after it) into the receive ring at NetSystem +0x418, and set the enable byte
   NetSystem +0xA9C7C; the game's own drain then delivers it to NETROOM. (Alternative if the ring isn't usable without InetStart: call
   the listener's +0x14 directly from the hook.) Routing: "to a station" -> that player's link; "to the host" -> the host; "to all" ->
   every link.
5. **The friend row** (Cemu's nn_fp, pass 3's made-up friend replaced): the other player as the one friend, from the link's hello
   (its made-up principal id, its name, its account's Mii data: Cemu's own account files, not online files), online, in this game,
   and with the host's own presence: the host's `UpdateGameMode` values (gathering id, mode, its principal id; logged since pass 3)
   relayed to the guest. A guest's own presence stays local.
6. **Leaving**: a link that drops becomes the game's "station left" (a type 0xA6 message to channel 6's 0x029EC8A0, inferred), so the
   game's own leave / host-migration code (0x029EBFC4 -> 0x029E79DC, 0x029EBE54 again) runs; for two players the host's loss ends the
   room with the game's popup.

### 15.8 Risks of C (honest)

- **The guest's join state** (15.1's open point): the fallback (the setter 0x029E7964 with 2 after 0x029EE424) is one hook, but it
  means a store the game would do is not understood; the run's log must say which (0183 found the store: 18.1).
- **lib::net's own messages** (types < 0x7F: membership 4 / 0xE / 0x11, maybe keep-alives and the session clock): dropped by design.
  If the room reads something they would have set (a member's +0 = 2, the round trips at +0xC / +0x10, the clock word 0x03395250),
  the bridge writes it into the session block instead. Not seen until the room runs.
- **What TaskMatching / Pia leave that the room reads indirectly** (NetSystem +0xF0's state +4, the gathering id for presence and
  Update, Pia's SessionClock for shared countdowns): pass 4's logging of the Pia wrapper and +0xF0 stays on for every stage; each
  call there names the next stand-in.
- **The receive ring** may need InetStart's set-up (its capacity, buffer and the bump pointer reset by the drain): read in 0180, or
  the direct-call alternative.
- **The battle hand-off**: the 85 readers of the online byte and the in-match net paths (section 5); the room's messages during the
  battle (kept flowing, outside the rollback's snapshot, or paused at phase 9 and resumed at 0xA).
- **Slots**: the room assigns stations to records and slots itself (R +0xE867 / +0xE86B); the rollback's slots (host 0, guests by
  join order, 0173) must follow the room's slot map, not the other way round.

### 15.9 Stages (one field run each at least; every run logs the 0168 - 0179 trail plus the new lines)

| patch | what | visible result | the run's logs must show | estimate |
| --- | --- | --- | --- | --- |
| **0180** | one PC, host only: TaskMatching kind 3 given 1, the session block (host, one member), the send hook (log only, no peer), the join-state watch corrected to NETROOM +0x11B10 | **Create Room shows the room (With Friends character select) with only you in it**; backing out gives Cleanup / TerminateStart, no popup 3 | kind 3 given 1; 0x029EBE54 called; NETROOM +0x11B10 0 -> 2; the controller 7 -> 8, +0x458 1; NETROOM +0x1378C 2; phase 3 -> 4; `CharacterSelectFriendScene`; every message the game tried to send (types, sizes, routing); any Pia / +0xF0 call | 3 - 5 days |
| **0181** | two PCs over iroh: CH_ROOM, the receive path, the guest's session block, the host as the guest's friend with its presence, kind 5 given 1 when the host's room is open; the guest's +0x11B10 write watch, its fallback behind a switch | **the guest sees the host's Mii and name in its friend list; Join lands in the host's room, both panels on both screens** | 0x8D sent / received, 0x029EBD0C on the host, 0x8E to the guest, 0x029EE424; the guest's join state and who wrote it; the station tables on both | 5 - 8 days, 2 - 3 runs |
| **0182** | the room's traffic both ways (0x92 records, 0x90 - 0x9A), Update 1, the host's rules, ready, the stage select, the waiting stage | **each sees the other's fighter / costume change live, the host's rules on both; the host's Start takes both to the stage select and "Waiting for player..."** | every room message and handler; the ready masks (+0x138); phases 4 -> 8 on both | 4 - 8 days, 2 - 3 runs |
| **0183** | the hand-off: the F2 kit's entry at 0x02176380, the online-ness put to local for the battle and back, the rollback over the room's slots, the host's set-up still authoritative (compared with the room's PLAYERINFO) | **the host's Start goes to the match on both, played over rollback, then back to the room** | phase 9 on both, the set-up's copy and compare, the rollback's usual lines, phases 0xA - 0xC | 5 - 8 days, 2 - 3 runs |
| **0184** | leaving and errors: a guest's leave, the host's leave, link loss mid-room and mid-match, the 0x708-frame and 60 s timers, rooms and rematches in a row | **leaving shows the game's own popups and returns cleanly; a rematch from the room works** | the station-left path, Cleanup / TerminateStart, no stall | 3 - 6 days, 1 - 2 runs |
| **0185** | 3 - 4 players: station ids per slot over the 0173 mesh, routing per destination, the session block of N, rollback-4p stage 2 fed by the room | **a room of 3, then 4, to a match** | the station tables of N, every route | 6 - 10 days, 2 - 4 runs |

**Renumbered (2026-12):** 0181 and 0182 went to fixes from runs 123 / 124 (the music compare, the scene instances), so the
two-PC row above is **0183** (section 18) and the rows after it move up by two (the room's traffic 0184, the hand-off 0185, ...).

**Estimate:** two players (0180 - 0184) about **4 - 7 weeks** with 8 - 13 field runs; 3 - 4 players (0185) **1 - 2 weeks** more. The
range is mostly 15.8's unknowns: each one found costs a run. 0180 is the cheap test of the whole idea: if the host's own room opens
with only the session block and one result, the design holds; if it needs Pia objects, the log names them before any link work.

### 15.10 Proven vs inferred

**Proven (read in both exes):** the handlers' writes on 1; 0x029D9FA0 and state 7 (the join state at NETROOM +0x11B10, its values and
the 0x708-frame limit); 0x029EBE54's host / guest paths, the station table, 0x029E6F18's writes of 1 / 2 / 3 and the setter from 0x8F;
the session object getter, its per-frame 0x158-byte copy from `[0x103408D8]` +8 and the block's layout as far as 15.3 says; every call
the room code makes into lib::net (15.3's table); the send path into 0x033949DC and the flush's and drain's gates (NetSystem +0xA986C,
+0xA9C7C, both set only by InetStart's start); the drain to the listener's +0x14, the hub, the type -> channel table; the room
messenger's CRC, the channel 3 dispatch, the senders of 0x8D / 0x8E / 0x8F / 0x92 and their sizes.

**Inferred:** the flag bits' meaning (to the host / to all); the type names in 15.4's last column beyond 0x8D - 0x8F / 0x92; how the
guest's join state reaches 2 (open); channel 6 as "station left"; the player block's contents (name, Mii, player count); that phase 3
waits for the room; that the room needs nothing from lib::net's own messages or from Pia's clock; that the receive ring works without
InetStart; everything about the battle hand-off past section 5's reading; all estimates.

## 16. Stage 0180 (`F5_probe.bat` 6)

The first stage of 15.9: **one PC, the host alone.** Create Room should open the game's own room (the With Friends character select,
`CharacterSelectFriendScene`) with only this player in it. Nothing is connected: no iroh traffic (0183), no Nintendo or Pretendo server,
no NEX or Pia object made, no online files. Level 6 of `CEMU_SMASH4_NET_FRIENDS_PROBE` (also `room`) is level 5 plus this.

### 16.1 What the reading added beyond section 15 (proven: read in cross_f v288 and be400445, the 95 words the same in both)

- **The room also reads the context's +8 block itself, not only the session object.** R's per-frame 0x029E62B4 (called from NETROOM's
  update 0x029ED2C0 at 0x029ED308, before the controller's update at 0x029ED318), while the block says "in session" and R +0xED14 is 0
  (0x029E62FC), looks the host's member up in `[0x103408D8]` +8 (0x029E6310 / 0x029E6314; 0x0339B150 at 0x029E6318, keyed on the
  block's +0x10, the host's station id, 0x0339B15C; a member is valid when its +0 is nonzero, 0x0339B074) and, when that member's
  station isn't R +0 (and R +0 isn't the reset value), writes the join state 3 (0x029E6364). So 15.7's "write the session object
  instead of the copy" isn't enough: **the bridge's block goes into the context's +8 (the copy's source) and the session object**,
  first when Create Room's result is given and again after each frame's copy (0x0339C25C, after `bl 0x0339AE2C` at 0x0339C258).
- **The block's layout as the real host leaves it.** NetSystem +0xF0's +0x6C (0x03399CE0) writes the block's +0xC (its station id,
  0x03399D20), +0x10 (the host's, 0x03399D28) and +4 (own == host, 0x03399D38); lib::net's add 0x0339B388 makes the member {+0 2
  (0x0339B43C), +4 the station id (0x0339AED0), +8 GetMyPrincipalId's (0x0339AEC8, 0x03399D48)}. The reset 0x0339AF58: +4 0, +8 /
  +0xC / +0x10 / +0x14 -1 (0x0339AF60 - 0x0339AF70); the members (16 of 0x14 bytes at +0x18, 0x0339B0F4 / 0x0339B0FC) +0 0, +4 -1
  (0x0339AE9C). The block's mutex sits at +0x158, outside the 0x158 bytes copied (0x0339AE2C: 0x2B x 8).
- **The context's fill from Pia** (0x0345EA18 from 0x0339C248) runs 0x0339B228 only when the context's byte 0 and +4 are both set
  (0x0345EA2C / 0x0345EA38 / 0x0345EA48). Offline both are 0 (run 122: byte 0 is 0); the bridge refuses to write if they are set.
- **The own station 0x029EBE54** reads the session object (0x0338D0FC at 0x029EBE78): +0xC (0x029EBE8C), GetMyPrincipalId
  (0x029EBE94), +4 (0x029EBEA0). Not the host (0x029EBEAC): the guest's 0x8D (0x029EBF3C), the join state 1 (0x029E7198). The host:
  nothing if the join state is already set (0x029EBEB8); else the station table NETROOM +0x48 (0x029EBBC8: the first entry with +0xC
  0, 0x029EBBF4; +0 the station id, +4 the principal id, +0xC 2 (0x029EBC40), +0x10 the host byte; table +0 the host's index, +1 this
  PC's when the id is the session's +0xC, 0x029EBC68), then 0x029E6F18 with NETROOM +0x1C4 players (0x029EBD04): the join state 2 and R
  +0xED14 = 1 (0x029E7028 / 0x029E7030; one player 0x029E7138 / 0x029E7140); no record: 3 (0x029E71A4).
- **NETROOM +0x1C4** (this PC's players) is set by 0x029EE3B8 (the 0x120-byte player block copied to NETROOM +0xB0; +0x1C4 = 1 unless
  it is 1 / 2), called from the friend list (0x022954A8) and 0x0217A4CC / 0x0217A52C / 0x0217EEB4. The bridge logs it; 0 would make
  0x029E6F18 write 3.
- **The join state is reset to 0 before each InetStart request** (0x029DAA98 -> 0x029ECC98 -> 0x029ECC24: the station table cleared
  0x029ECC40 / 0x029EC0FC, R's init 0x029E2AB4 via 0x029ECC58, `stw r29, 0x368(r31)` at 0x029E2B04 = R +0xED10 = 0), so each Create
  Room starts from 0.
- **The state 7** (0x029DA5FC; r6 = 0xED10 from 0x029DA17C / 0x029DA180, `lwz r10, 0x2e00(r6)` at 0x029DA60C): 2 -> the state 8
  (0x029DA670), +0x458 = 1 (0x029DA684), NETROOM +0x1378C = 2 (0x029DA690 -> 0x029ED8C0, 0x029ED8C4); 0x029D9FA0 calls 0x029EBE54 at
  0x029D9FD4 and sets the state 7 at 0x029D9FD8.
- **The friend sequence's phase 3** (0x02179848): waits while `[0x103408F4]` +0 is set; else, online (seq +0x9C) and 0x029EE7F8 (R's
  0x029E5E14 == 1: R +0xE878 0, this PC's record, R +0xE883 < 2, the record's +0x60 slot 1; 0x0217988C / 0x02178B18) or 0x029EEEF4
  (R's 0x029E5810: the host record's +0xE 5 or 9; 0x0217989C) -> the phase 4 (0x021798C8: CharacterSelectFriendScene).
- **The Update request (kind 8) is gated on the context's +0x192** (0x029EE874 -> 0x0339AD5C; 0x029DB0FC / 0x029DB12C; 0x02A2A8E8
  reads +0x192 / +0x194). Offline it is 0, so no Update is asked for in 0180; 15.7's "Update given 1" is 0182's.
- **The send path**: the senders 0x0338CE60 (to a station: flags | 1, 0x0338CE90), 0x0338CEB0 (to the host: | 3, 0x0338CEE0, then |
  2 at 0x03394B80) and 0x0338CF00 (to all: | 1, 0x0338CF30, then | 4 at 0x03394BE0) return early while the message system
  `[0x104292E8]` is null (0x0338CE70). 0x033949DC (r3 the message system, r4 the 0x14-byte header: +0 the type (0x03394B78 /
  0x03394C40), +8 the station id (0x03394C38), +0x10 the flags; r5 the data, r6 its length) queues a record (0x03394A98) and returns
  the next sequence (0x033949B4 at 0x03394AAC: `[0x104292F4]` +1, 0 -> 1; returned at 0x03394B50).

### 16.2 What 0180 does (pass 6)

- **TaskMatching kind 3 (Create Room, from 0x029DA090) given 1** at its getter's +0x74, its start and update not run, after the
  bridge's block is written; Referee stays 2 (pass 5); every other task as pass 5.
- **The bridge's block** (a snapshot of the context's +8 with): +0 1 (in session), +4 1 (the host), +8 0 (its member), +0xC / +0x10
  the made-up principal id (pass 3's `smash4_net_fake_id.txt`, 0x7E......: this player's station id and the host's), +0x14 -1, member
  0 {2, the id, the id} (its round-trip words kept), members 1 - 15 {0, -1}. Written into the context's +8 and the session object,
  then after every frame's copy (a change by something else is logged, at most 8 times, and written over). Guards: a made-up id; the
  context and the session object mapped (0x158 bytes); the context's byte 0 and +4 not both set (Pia's fill would run); the two not
  overlapping; after the start, the same context and session object as at the start (else the block is given up and said, nothing
  written). If a guard fails Create Room stays stopped with 2 as pass 5 and the log names the guard.
- **Put back** at the room's teardown: TaskCleanup, TerminateStart or InetStart requested, the main menu, a new Online press (the
  context's +8 and the session object get the snapshot back: not in session).
- **Every message the game sends is logged and swallowed at 0x033949DC** (nothing queued, nothing sent): the type and its channel
  (15.4's table), the length, the route (to a station / the host / all, from the flags), the sequence, the caller and its back chain,
  the first 16 bytes; lib::net's own types (below 0x7F: 4 the member list, 0xE a member added, 0x11) are dropped. The sequence moves as
  the game's (0x033949B4's rule) and is returned, so the senders see what they expect.
- **Logged**: the own station 0x029EBE54 at its entry (the session's fields, nn_fp's id, the join state, NETROOM +0x1C4, the table,
  the path it will take) and after it (0x029D9FD8: the join state, R +0xED14, the table); the watch line now reads **NETROOM +0x11B10
  (the join state)** (0179's read +0x2E00) and adds R +0xED14, +0x454, NETROOM +0x13788 / +0x1378C / +0x1C4, the table and the session's
  +0 / +4 / +0xC; the controller's states, the join state and the With Friends phases as trails; the popups.
- **4 hooks, all or none** (0x0339C25C `lwz r3, 0x484(r30)`, 0x033949DC `stwu r1, -0x20(r1)`, 0x029EBE54 `mflr r0`, 0x029D9FD8 `li
  r11, 7`), with the 95 words of 16.1 checked at the install, and only on pass 5. One not as read: "[fp] 0180: pass 6 NOT placed (..):
  Create Room stays stopped as pass 5". `check_gameplay_sites.py` carries the 95.

### 16.3 Join (kind 5) stays stopped with 2

On one PC there is no host. Given 1, Join would take the guest's path: its 0x8D to a host that isn't there (swallowed), the join
state 1, the state 7 counting 0x708 frames and then NETROOM's -0x3EC, the same popup only later; and while it waits, R's per-frame
0x029E62B4 reads the host's member from the context's +8 block, which on a guest only Pia (or the 0183 bridge with the host's real
station) fills, so the bridge would have to invent a host. That is 0183's work (section 18; 15.1's open point: how the guest's join state reaches
2). Pass 6 logs each kind 5 request and keeps the game's own "Unable to join room." path.

### 16.4 What the run must show (15.9's checklist: the summary's "pass 6 checklist" line)

| summary / log | answers |
| --- | --- |
| `Create Room's TaskMatching ... given 1`, `the bridge's session block on` | kind 3 given 1, the block written (the guards passed) |
| `the own station 0x029EBE54 ...: the host: its station into the table ...` | 0x029EBE54 called, the host's path taken |
| `after the own station ...: NETROOM +0x11B10 (the join state) 2` and the trail `0 > 2` | the join state 0 -> 2 |
| the controller's trail `... 7 > 8`, the checklist's +0x458 / +0x1378C | the state 8, +0x458 1, NETROOM +0x1378C 2 |
| the phases' trail `3 > 4`, `CharacterSelectFriendScene` in the scenes | the room's character select reached |
| `a message swallowed ...`, the summary's message kinds | every message the room tried to send: types, sizes, routes |
| the checklist's Pia / +0xF0 count, pass 4's lines | any Pia / NetSystem +0xF0 call the room makes (the next stand-in) |
| `the context's +8 block was changed by something else` | whether lib::net writes the block while the room runs |
| `the bridge's session block off (the request of TaskCleanup ...)`, popups | backing out: Cleanup / TerminateStart, no popup 3 |

### 16.5 Proven vs inferred

**Proven (read):** everything in 16.1; that the block written is what the host path and R's per-frame check read; the send path's
return and sequence; Join's guest path.
**Inferred until the run:** that nothing else in the room needs Pia or lib::net's own messages before the character select (pass 4's
logging is on to show it); that phase 3's tests (0x029EE7F8 / 0x029EEEF4) pass once 0x029E6F18 has made the host's record (the fields
0x029E5E14 reads are not all traced to their writers); that the room shows this player's panel from the player block at NETROOM +0xB0;
that backing out goes through the game's own Cleanup / TerminateStart without a popup.

### 16.6 Checked here

`rollback_store_test.cpp` `TestFriendsProbe0180`: the setting, the install (a word not as read, pass 5 not placed, level 5: none of
pass 6), Create Room given 1 with the block in the context's +8 and the session object, the copy and the write-over, a model of the
game (the own station's host path, the controller 4 -> 2 -> 7 -> 8, +0x458, NETROOM +0x1378C, the phases 3 -> 4, the character
select), the send hook (the sequence, lib::net's own dropped), the teardown's put-back, Join stopped, the guards, the summary's
checklist. **Without the fix**: with the kind 3 -> 1 rule taken out 43 checks fail (stopped with 2, no block, the join state never 2,
no state 8, the checklist); with 1 given but the block not written 21 fail (the own station takes the guest's path: the 0x8D, the
join state 1, the state 7 never 8).

## 17. Stage 0180 in the field (run 126, F5L6)

One PC, the 0180 - 0182 kit (Actions run 48943922343), `F5_probe.bat` 6. **Create Room opened the game's own With Friends room**
(CharacterSelectFriendScene): this player's panel in P1, the three other slots "None / Waiting...", the room's rules bar (Smash, Stock
3, items on) and its Rules screen (RuleViewRuleScene / RuleViewItemSwitchScene) worked and came back to the room.

- The checklist (15.9) all yes: kind 3 given 1; 0x029EBE54 called; NETROOM +0x11B10 0 -> 2; the controller 7 -> 8, +0x458 1; NETROOM
  +0x1378C 2; the friend sequence's phase 3 -> 4; CharacterSelectFriendScene reached. The controller: 0 > 4 > 2 > 7 > 8 > 9 > 10 > 11
  (the room, then leaving it). The station table: [0] station 0x7e9a4d0c (the made-up principal id), state 2, host 1.
- The session block was written once and held for 2848 frames' copies, changed by nothing else; put back at TaskCleanup when the
  player left. No Pia wrapper call, no NetSystem +0xF0 call but +0x14's per frame, no network call refused.
- **The room's messages (all swallowed, none of lib::net's own):** 23: 0x92 (a station's record, 1632 bytes, to all) x14; 0x95 (the
  room, to all) 236 bytes x1, 30 x1, 54 x3, 76 x4. These are what stage 0183 (two PCs) carries over the link.
- Leaving the room: TaskCleanup / TerminateStart, back to the With Friends screen with no error popup. Join (kind 5, still stopped
  with 2) showed "Unable to join room." as expected.
- **Wrong:** the panel's name reads おなまえ (the game's placeholder "name"): the made-up profile gives no name where this screen reads
  it. Stage 0183 gives each player a name: one per-PC setting, PLAYER when none is set (18.3).

## 18. Stage 0183 (two PCs; `F6_host.bat` / `F6_join.bat`)

The second stage of 15.9 (renumbered: 15.9's "0181" row): **two PCs in one room.** The guest sees the host in its With Friends list
(the host's name and Mii), Join puts it in the host's room, and each PC shows both panels with each player's own name. The two Cemus
talk over the iroh link of the F4 bats (an invite code; direct when the routers allow it, else n0's public relay); Cemu stays
offline (no Nintendo or Pretendo server, no NEX or Pia object, no online files); every change is a runtime hook. Level 7 of
`CEMU_SMASH4_NET_FRIENDS_PROBE` (also `rooms`) is level 6 plus this, with `CEMU_SMASH4_NET_FRIENDS_ROLE=host` / `join`.

### 18.1 What the reading added beyond section 15 (proven: read in cross_f v288 and be400445, the 71 words the same in both)

- **The guest's join state reaches 2 through the game's own store** (15.1's open point). R's per-frame 0x029E62B4 (r28 = R +0xED10,
  0x029E6304) takes the guest's branch at 0x029E63A4 -> 0x029E656C: when the join state is 1 and 0x029E5C48 says joined (it reads
  R +0xED14, which the host's 0x8E sets through 0x029EE424 -> 0x029E763C at 0x029E76A8), it stores **2 at 0x029E65A4** and calls
  0x029E5ADC. So the guest needs only the host's 0x8E delivered: no setter call, no write watch, no fallback.
- **The receive path.** lib::net's drain 0x033948B8 reads the listener `[NetSystem +0xA9874]` (registered at 0x0338D064 - 0x0338D06C),
  gated on the enable byte +0xA9C7C (0x033948E0), and calls its vtable +0x14 (0x03394958 - 0x0339496C) with (the listener, the sender's
  station, the type, the record). The record is lib::net's (0x0339571C - 0x03395728): +0 the type, +4 the sequence, +8 the
  destination, +0xC the sender, +0x10 the flags, +0x14 the length, +0x18 a pointer to the data at +0x1C. The vtable's +0x14 is the
  event hub **0x030B68B8**: the type's channel (0x030B63D8), the event (0x030B6418), the channel's listeners (0x030B67DC), the
  event's station index (0x029EEB0C). Channel 3's 0x029E1ED4 reads the record (+0x10, +0x14, +0, +0x18), checks the data's CRC
  (0x029E1BF0), takes only 0x8E / 0x8F before this PC's own record exists, and dispatches through the table 0x029E1F78: 0x8D's handler
  0x029EE40C -> the host's join 0x029EBD0C (the station added 0x029EBBC8, its record 0x029E7304, 0x8E joined / 0x8F refused);
  0x8E's handler 0x029EE444 (the session object, the id in the table, the merge 0x029EC1A4, each record 0x029E763C).
- **The leave.** NETROOM's "station left" 0x029EBFC4(NETROOM, station): its index (0x029EBA50), out of the table (0x029EBB68), its
  record freed (0x029E79DC); a station not in the table gets the error (0x029EC058); it is what NETROOM's own event path (0x029EC090 ->
  0x029EC09C) runs. NETROOM's network error 0x029EB730 (`lis r3, 0x1034`, `li r7, 9`, `b 0x029CEA34`: the popup).
- **The name.** The friend list builds the player block at 0x02295308 (the name's 0x16 bytes, 11 units at 0x0229534C, from the Mii
  database's 0x0309EEFC: `[0x102F7350]`, FFL's record 0x033F7F28, the name copied 0x034005B8) and copies it into NETROOM +0xB0 with
  0x029EE3B8 (0x022954A8; `li r6, 0x12` at 0x029EE3B8, NETROOM +0xAC / +0xB0 at 0x029EE3C4, +0x1C4 its players at 0x029EE3EC).

### 18.2 What 0183 does

- **The room link.** At the install, the iroh room of the F4 bats, kept for the Cemu run: the host opens it (its invite code in
  Cemu's room window and on the clipboard, never logged), the guest pastes the code (or `CEMU_SMASH4_NET_CODE`). A new mux channel
  **CH_ROOM = 4** carries `Smash4Net::RoomLink`: messages in order, each delivered once ("S4RL" v1; 'D' data with the sender's epoch
  and a number from 1, 'A' acknowledgements; resent every 250 ms, a keep-alive every 1 s, the other side gone after 8 s without a
  datagram; a new epoch from the other side, its Cemu started again, starts both directions from 1 and drops what was queued).
- **The bridge's messages** on it: the hello 'H' (the made-up principal id, the room state: none / hosting / in the host's room, the
  room's host, the name, the own account's Mii (0x60 bytes) and the build), sent at the start, on each change, when the link comes up and after the other PC's restart;
  the game's messages 'G' (the type, the flags, the destination, the sender, the sequence, the data; types 0x7F - 0xFF, up to 0x4000
  bytes). A thread ticks the link every 10 ms.
- **The send hook (0180's 0x033949DC)** sends the game's own types (0x7F and up) to the other PC: to all; to the host when this PC is
  the guest; to a station that is the other PC's id. lib::net's own types (below 0x7F) are still dropped, and the sequence is
  returned as the game's rule makes it. Station ids are each player's made-up principal id (pass 3's `smash4_net_fake_id.txt`).
- **The receive.** Each message from the other PC goes into an inbox (up to 1024) and is handed to the hub at the next 0x0339C25C
  (0180's copy hook, after the session block's write; up to 64 a frame), as lib::net's record built on the guest stack below r1
  (bounds-checked against the thread's stack, 0x4000 bytes of margin), with every register (GPR, FPR, CR, XER, CTR, FPSCR) saved and
  put back. Guards: NetSystem, the listener and its vtable mapped, the vtable's +0x14 the hub, the enable byte set; one failing keeps
  the message, counts it and logs why. No lock is held over a guest call (the send hook re-enters on the same thread).
- **The friend list.** nn_fp's friend is the other PC's player: its principal id, its name and its own account's Mii (from the
  hello), with the presence "in a joinable room" while it hosts one (the made-up friend of passes 3 - 6 when no other PC is there).
- **Create Room** (kind 3 given 1, as pass 6) sets this PC's state to hosting; the host's session block gains the guest as a member
  once its hello says it is in this room.
- **Join (kind 5) given 1** when the link is up, the other PC's hello is fresh and it hosts its room, and this PC isn't in a room;
  the guest's session block: +0 1, +4 0 (not the host), +8 1, +0xC this PC's id, +0x10 the host's; members the host and this PC.
  Otherwise Join stays stopped with 2, logged with why ("pass 7 (0183): Join (the kind 5) kept stopped with 2 (..)").
- **The name**: 18.3.
- **A dropped link** (8 s, the other PC's restart, or its hello saying it left): the game's own "a player left": 0x029EBFC4(NETROOM,
  the other PC's station) on the next frame; a guest whose host went also gets 0x029EB730(NETROOM, -0x3EB, 2, 0). Logged with the
  station table before and after.
- **Logged**: every message (sent to the other PC / kept on this PC and why / received / delivered / not delivered and why), the
  hellos, the join state and the station table on each change ("both PCs' stations in the table"), the scenes and the popups as
  before; the station records' line also gives +0x126 / +0x128 (18.4). The summary gains the pass 7 lines and the checklist (18.5).
- **71 code words checked at the install, all or none**, with one new hook (0x029EE3B8); the receive and the forward run in 0180's
  0x0339C25C / 0x033949DC hooks. One not as read: "[fp] 0183: pass 7 NOT placed (..): one PC, as pass 6". None of the words is at an
  import relocation (`check_loaded_words.py`).
- **The netplay hello is bumped to 0101-0183** (an 0182 build's mux drops channel 4): the F4 netplay refuses an older build at the
  hello, with both builds named.

### 18.3 The name, and where the Profile screen reads its own

**One setting for every place the name shows** (the room's panel on both PCs, the friend list on the other PC, the link's hello):
`smash4_net_name.txt` in Cemu's settings folder (`ActiveSettings::GetConfigPath`), one UTF-8 line, written atomically (a .tmp, then a
rename). Printable ASCII and Latin-1 only (anything else dropped and counted), spaces trimmed, at most 10 UTF-16 units; missing, empty
or all spaces: **PLAYER**. `CEMU_SMASH4_NET_NAME` is a test override only (logged as the source, never written). The module
`Smash4NetName` (Get / Set / Source) is the one function; the later Profile name editor reuses it. The F6 bats ask for the name and
write the file (Enter keeps it).

The hook at **0x029EE3B8** (`li r6, 0x12`; r3 NETROOM, r4 the 0x120-byte player block) writes the setting's name (11 UTF-16BE units,
zero-terminated) into the block's +0 before the game copies it into NETROOM +0xB0. That the room's panel and this PC's replicated
record (the 0x92 the other PC shows) read that copy is **inferred** (the block's +0 is the name the friend list put there at
0x02295308; the panel's reader is not traced). The own-name getter **0x0309ECCC** (`[0x102F72D0]`, 0x6F, out, 1; 78 callers) is not
hooked: it serves offline screens too (the Profile screen among them).

Where the Profile screen reads its name and icon (from the Profile editor's design, read only): the oval's name is 0x0309ECCC(
`[0x102F72D0]`, 0x6F, scene +0x728, 1) at 0x021BF404, i.e. the Mii database's slot 0 via FFLGetAdditionalInfo; the square icon is the
texture `my_mii_icon` made from slot 0 (0x021BEF20, 0x021C2164); slot 0 is loaded at boot from nn::act::GetMii (0x023A790C ->
0x033F7CA0) only when FFL is available (0x023A78F8, the FFL manager `[0x1044D348]`). The room's name (this setting) and the Profile
screen's (the Mii's) are therefore separate until the editor patch writes both.

### 18.4 Run 127 (one PC, the 0180 - 0182 kit, F5L6): the waiting stage, and what it waits on

- The player readied with Greninja (Smash, Stock 3, "ready to fight" shown), picked a stage (an Ω form, My Music on Y, the 3-player
  icon) and reached the waiting stage: the overlay said "With Friends phase 7: the waiting stage (PracticeScene)", the scenes
  SystemIngameCallScene then PracticeScene, "the game's popup 0 (after the scene PracticeScene)". P1 "Ready!", the other three
  "Waiting for player...", a "Challenges" tip box; the name still おなまえ (0180 - 0182 have no name setting).
- About 122 s in the waiting stage (+492.6 -> +614.3): no timeout, no popup. The game doesn't time a solo wait out. The player backed
  out cleanly. Two rounds, the same both times: the character select -> StageSelect -> SystemIngameCallScene -> PracticeScene (phase
  5 -> 7).
- **The back-out** (both rounds): a 0x9A of 14 bytes to all, reliable, channel 3 (0x029E3968 < 0x029E965C < 0x0285A554 < 0x028595DC);
  phase 7 -> 0xB; Cleanup (kind 9) -> 0xC -> TerminateStart (kind 10) -> 0; the popups 3 (from 0x021796D0) and 1 (from 0x02177C78)
  -> MenuButtonSequenceScene; the bridge's block off at TaskCleanup. Entering the room also sent a 0x9A (0x029E95F0 < 0x02177AB0 <
  0x0217626C). Popup 0 in PracticeScene came from 0x02FD98DC (r5 = 3); at the character select from 0x020511F0 (r5 = 3).
- No crash; frames at 16.67 ms.
- **What PracticeScene waits on** (proven by reading, both exes): its leave is 0x02859538 `bl 0x029EF2A8` with r4 0x40 (0x02859534),
  r5 0: NETROOM's flag test, which needs this PC's record present (0x029E4C38: state 2) and the host's record's +0x138 to hold the
  mask (0x029E5868). Phase 8's gate is the same test with 0x80 (0x02178FA4). **+0x138 is the room's agreed flags**: 0x029E37F0 makes
  this PC's +0x138 the AND of every present station's +0x126 (from 0xFFFF), the bits of the mask at R +0xE9B0 taken from this PC's
  own +0x126 instead (0x029E3880 `sth r28, 0x138(r3)`); the 0x9A message carries a station's +0x126 / +0x128 / +0x138 (its handler
  0x029E97A8 writes them at 0x029E97D0 - 0x029E97E4). **A station's own flags +0x126 are set by 0x029EF2A0** (NETROOM +0x2E00 ->
  0x029E3988: +0x126 |= the mask at 0x029E39C0, then 0x029E38E8, the 0x9A) and cleared by 0x029E5974 / 0x029E5A50 / 0x029E5DD8 /
  0x029E957C. Its 11 callers are all in PracticeScene's code (0x02FDA298 0x80, 0x02FDB608 / 0x02FDB688 / 0x02FDB8A8 0x10, 0x02FDB808 /
  0x02FDB850 / 0x02FDBA14 / 0x02FDC458 0x20, 0x02FDC0E0 0x800, 0x02FDA70C a register's), and **0x40 is set at 0x02FDC180** in
  0x02FDC130 (called from 0x02FDC378) once 0x030C3460(`[0x102F9028]`) and 0x030BAC9C(`[0x102FACF4]`) both return non-zero (two list
  checks: what they check, inferred "this PC's battle resources loaded", is not traced), followed by its state 9 (0x03400188(+0x3A4,
  9)). So the waiting stage leaves when **every present station has set 0x40**; one PC alone needs only its own, which run 127 never
  set (its record 0's "ready 0x0" was +0x138; next run's line also shows +0x126).
- **The ready field.** The probe's "ready" column reads +0x138, the stage flow's agreed mask, not the character select's ready; the
  character select's "ready to fight" is likely in +0x126 / +0x128 (inferred): 0183's station line prints both.
- P2's "CPU / Open" in PracticeScene (P3 / P4 "Waiting for player...") is not traced; it is likely the slot map R +0xE867 / +0xE86B or
  the rules' player count (inferred). The next run's room line has both.

### 18.5 What the run must show (the summary's "pass 7 checklist" line, on the host's log and the guest's together)

| summary / log | answers |
| --- | --- |
| `the room link is up (the other PC answers on the room channel 4 ...)`, `the other PC's hello: ...` on both | the link and CH_ROOM up |
| `nn_fp's friend is the other PC's player ... in a joinable room` (the guest) | the host in the guest's friend list, its name and Mii |
| `Join (the kind 5) ... given 1` (the guest), the guest's block | Join taken |
| `SENT to the other PC (0183: the room channel 4)` 0x8D (the guest); `a message from the other PC DELIVERED to the receive path ... 0x8d` (the host) | the 0x8D reached the host |
| the 0x8E sent (the host); `... DELIVERED ... 0x8e` (the guest) | the host answered |
| the guest's join state `1 > 2`, the controller 7 -> 8 | the guest's join state 2 (the game's store) |
| the station table's line `(both PCs' stations in it)` on both | each room has both stations |
| CharacterSelectFriendScene on both, `the player block's name (0x029EE3B8 ...): ".." -> ".."` | both panels, each player's own name |
| 0x92 / 0x95 / 0x9A sent and delivered both ways; the checklist's 0x8D / 0x8E counts | the room's traffic carried |
| `the other PC's player ... left ... 0x029EBFC4` | a leave / dropped link: the game's "a player left" |

**The field run (two PCs, each with the 0183 build and its F6 bat next to Cemu.exe):**
1. The host starts `F6_host.bat`, the guest `F6_join.bat`; each types a name (or Enter: PLAYER).
2. In Cemu's "Netplay room" window: the host's invite code is on its clipboard; the host sends it, the guest pastes it. Both wait for
   "Connected" ("Friends probe: the other PC is connected").
3. The host: ONLINE (OK to the Nintendo Network question: Cemu stays offline), With Friends, Create Room. The room opens.
4. The guest: ONLINE, With Friends: note how the host shows in the list (name, Mii, Join). Pick the host, Join. Note every message.
5. Both: note your own panel and name and the other's, wait about 30 s, then both change fighter once and note what the other sees.
6. The guest backs out of the room (B, confirm); both note what shows. Then close both Cemus; send F6H_logs.zip and F6J_logs.zip.

### 18.6 The next stage (recorded, not in 0183): Quit in the waiting stage keeps the room

Wanted: Quit in the waiting stage sends host and guest back to the room's character select (CharacterSelectFriendScene), unreadied,
picks cleared, with no Cleanup / TerminateStart / "player left", so the host can change the rules before the match; the others see it
through the game's own room messages. The rules screen then works as on a first visit and a rules change reaches the guests through
the game's rules message (probably a 0x95 size; every type from 0x7F is carried, 0x95 included), with 0177's first-frame copy still
the backstop; guests always match the host's rules and have no rules control. Leaving for real stays on the character select's B
with its confirmation (it leaves cleanly and the other PC gets "player left": 0183's leave path).

Why not in 0183: run 127 shows today's Quit is the leave itself (the 0x9A, phase 7 -> 0xB, Cleanup, 0xC, TerminateStart), so the
change is a new path through the friend sequence, not a hook beside it, and it cannot be checked on one PC. Where to look: the
back-out's senders 0x028595DC / 0x0285A554 and the popup's result; the after-battle path 0xB -> 0xC (0x029EE23C / 0x029EE270), which
returns to the room after a match and is the likely model (phase 0xC "back to the room" without Cleanup); the flags 0x029EF2A0 sets
(18.4: clearing this PC's 0x40 / 0x80 so the waiting stage's tests start over). Its tests: both host and guest back at the character
select, and the rules message carried after the return.

### 18.7 Proven vs inferred

**Proven (read in both exes):** 18.1; the store of 2 at 0x029E65A4 and what it waits on; the hub's arguments and the record's
layout; 0x029EBFC4's work; the player block's copy at 0x029EE3B8; PracticeScene's leave test and phase 8's (18.4), +0x138 as the AND
of the present stations' +0x126, 0x029EF2A0 as the setter and 0x02FDC180 as the setter of 0x40. **Proven in the tests** (a model of
the game and of the other PC): the link, the forward and the receive, Join, the join state 2 through the modelled store, the name, the
leave.
**Inferred until the run:** that the panel and the replicated record read the block's name; that nothing in the room needs lib::net's
own messages (dropped) once two stations are in; 0x029EB730 -0x3EB's popup for a guest whose host went; that the character select's
ready is +0x126 / +0x128; what 0x030C3460 / 0x030BAC9C check before 0x40; what makes P2 "CPU / Open"; the Quit design (18.6).

### 18.8 Checked here

`rollback_store_test.cpp` `TestFriendsProbe0183` (the other PC modelled on the far end of an in-memory link: its own Mux and
RoomLink, the probe's own encoders): (A) the name setting; (B) this PC hosts: the install (a pass 7 word not as read: pass 6 only),
the hellos, Create Room, the other PC's 0x8D handed to the hub as lib::net's record (the registers back), the 0x8E back, its member in
the block, 0x92 / 0x95 carried, lib::net's own not, the panel's name, a dropped link: the station left; (C) this PC joins: the
joinable host, Join given 1, the guest's block, the 0x8D, the host's 0x8E delivered, the join state 2, the select, the checklist, the
host leaving (the station left and the error), the other PC's restart. **Without the fix** (D: level 6, the same two PCs) 6 checks
fail: the other PC's player in the friend list; Join given 1; the 0x8D to the host; the 0x8E delivered (so no join state 2); the
panel's name (the block's +0 stays empty: the placeholder); the dropped link's station left. `iroh_link_test.cpp` `TestRoomLink`:
loss, duplicates, reordering, the timeout, a restart, a bad version, a detach. `check_gameplay_sites.py`: the 71 sites.
A fresh tree of 29f2f1f + 0101 - 0183: every test and check passed (0 of 1858 sites differ, 0 ERROR in the loaded words).

### 18.9 Run 128 (two Cemus on one PC, the 0183 kit): the host's room not shown; 0185

**What the guest saw.** `F6_host.bat` (the name HOST) and `F6_join.bat` (GUEST) on one PC: the room link came up within 4 s and each
PC had the other's hello (its name and Mii). The host did Create Room (its hello said "hosting a room" at 26.9 s on the guest's
clock). The guest's With Friends list (opened at 34 s) showed the host's entry with **Join greyed out**, no room and **no name**.
The guest's checklist still said "the other PC offered in the friend list (it hosts) yes": 0183 counted its own state, not what
the game read.

**The cause (proven: read in cross_f v288 and be400445, the 81 words the same in both; the guest's log agrees).**
- The game's friend manager (`[lib::net +0xC]`, entries of 0x38 bytes) read the host's presence **once**, at its list fill 0x03385278
  8.8 s in (GetFriendList from 0x033852A8, GetFriendPresence from 0x03384EEC: "mode 0, host 0, gathering 0"), before the host hosted.
  It reads presence again only from its nn_fp notification handler 0x033855C8 (6 -> the entry's update 0x03384E88; 9 -> the add
  0x03385198) or another list fill (its init, the login's callback, 0x03385ABC). Cemu's iosu_fpd sends notifications from TimerUpdate,
  which returned while there is no friend server session: offline, none ever came.
- The list's classifier 0x029CED14 gave that cached presence (online, this game, no gathering) the status 0xB / 0xA, and Join's
  enable (0x022959B8) takes only 0 / 1: Join grey. The list's own 10-s refresh (0x02295AD4: 600 frames, no input for 120) rebuilds the
  rows from the same cache: the 10-s GetFriendMii / GetFriendScreenName calls in the log.
- The name: 0x029D0344 asks GetFriendScreenName for one pid; Cemu's handler (upstream code) clears 11 names whatever the count, 0xF2
  bytes over an IPC buffer of 0x80 whose pid list is at +0x20, so the pid read 0 and no name came back (GetFriendMii, the same pid
  pointer, was faked each time; GetFriendScreenName never).

**The fix (0185, level 7; cemu/README.md "0185").**
- iosu_fpd's TimerUpdate, at level 7 without a session, delivers the probe's notifications the way NEX's are delivered: 6 when the
  other PC's player changes as the game would read it (presence, name, Mii, greeting, a dropped link) and the game's list holds it, 9
  when it doesn't (the hello came after the list fill). The friend manager reads the presence again; the list's rows show it at their
  next rebuild (opening the list, or its 10-s idle refresh).
- The presence: 0183's joinable one (this game's id, mode 1, the host itself, the gathering 0x7FF0A001) with the host game's own
  UpdateGameMode fields where it made them: offline only its app data ([4] the room's players, [1] bit 2 full), now in the hello.
  With 1 player: the status 0, **Join on**; a full room: 2, Join off (the game's own rule).
- The name: GetFriendScreenName clears the count's names at level 7.
- The greeting balloon: the row builder's look-up 0x029CFC94 searches the save's 100 friend profiles (`[0x1048EC8C] +0x240`); the
  other PC is never there. Each PC reads its own greeting from the save's own profile (`+0xB0`, the record the Profile screen saves;
  40 units at most) and sends it in the hello, again when it changes. The hook at the look-up's not-found exit 0x029CFD68 gives the
  other PC's pid its greeting as the game copies a profile's (16 units and the end, +0x22 / +0x24 from +8 / +4); an empty one is found
  and empty. The other PC's greeting is never written into this PC's save.
- The checklist's "offered" is now the presence the game read (GetFriendPresence's answer classified as the list does).
- The hello's tail makes the netplay hello 0101-0185.

**Proven vs inferred.** Proven by the reading: everything under "the cause", the classifier's and Join's rules, the look-up's copy and
the save's layout, the own profile at +0xB0. Proven in the tests (`TestFriendsProbe0185`: the manager, its handler, the classifier and
Join modelled): the notifications, Join on once the hosting presence is delivered, the name, the greeting shown and the save
untouched, the checklist. Inferred until the run: that the rows show the change at their next rebuild as read; that the balloon draws
the record; the Mii square: GetFriendMii gives the other PC's Mii, but drawing it needs FFL's resources, so it stays blank, as on the
Profile screen (nothing is drawn rather than garbage).

**The field run (one PC, two Cemus, each folder with the 0185 build and its F6 bat next to Cemu.exe):**
1. In each Cemu first: Online > Internet Options > Profile, set a different greeting (then back out).
2. Start `F6_host.bat` in one folder (name HOST) and `F6_join.bat` in the other (name GUEST); paste the host's invite code into the
   guest's room window; wait for "the other PC is connected" on both.
3. The guest: ONLINE, With Friends. Note the host's entry: its name, what its status says, whether Join is lit, its balloon's text.
4. The host: ONLINE, With Friends, Create Room. Leave the guest's window alone for about 15 s (its list refreshes while idle).
   Note the host's entry on the guest again: the room, Join lit, HOST, the host's greeting.
5. The guest: pick the host, Join. Note both panels and names.
6. Close both Cemus; send F6H_logs.zip and F6J_logs.zip.

## 19. The Profile name editor (patch 0184)

The name each player shows in the room (18: one setting per PC, `smash4_net_name.txt` through `Smash4NetName`, PLAYER when none is
set) is set in the game itself: Online > Internet Options > Profile. The purple oval at the top of the Profile screen
(OptionViewProfileScene) is the own Mii's name in the base game, empty in Cemu; 0184 shows the name setting there and makes the oval
a 7th cursor position. On by default (`CEMU_SMASH4_PROFILE_NAME=off` turns it off); nothing outside that screen changes.

### 19.1 What the player sees

- The oval shows the saved name, or PLAYER, each time the screen opens.
- From the fighter icon or the greeting, **Up** moves the cursor onto the oval (the cursor sound; Up was unused there); **Down** goes
  back. A click or a tap inside the oval does the same, and its release opens the keyboard.
- **A** opens the same keyboard the greeting and the taunts open (in Cemu: its own on-screen keyboard window), the game's name
  keyboard: up to 10 characters, the current name as the text, the game's word filter. Typing (the window's keys or the PC's
  keyboard) and the check mark / Enter close it, and the oval shows the new name at once. Only printable ASCII and Latin-1 are kept;
  nothing left keeps the old name (said on screen).
- The name is saved on the PC (kept across restarts) and used by 0183 for the room, the friend entry and the link. The profile's own
  data and the save are never written by it.

### 19.2 How (the hooks; cemu/README.md "### 0184" has the addresses)

Four hooks in the scene's own code, every other step the game's: H1 after the init's Mii getter (the oval's text +0x728 = the name);
H2 in the cursor handler after its A / B tests (the 7th position, the touch); H3 at the keyboard's start (for the oval: the
fighter-naming config, kind 2 and 10, and +0x168 = 1, which makes the game's own result path set the oval's text and store nothing);
H4 at the result (the name made fit and saved). The highlight is the design's Stage 1: the game's red cursor has frames for the six
other positions only, and moving it (Stage 2) needs geometry from the lumen layout, which isn't in the code, so at the oval the
game's cursor is hidden and Cemu draws the same red frame (#FF3A3A) around the oval.

### 19.3 Proven vs inferred

**Proven (read in both exes, 100 words; and in the model test):** the scene, its fields and states; the oval = slot 0 = +0x728 from
the Mii getter; the cursor table and its bound check; the keyboard path, its config and the fighter-naming arguments; +0x168 = 1
never reached in the base game, and 0x021C1D10 storing nothing for it; the lumen flag's write (+0xDA); FFL's availability word.
**Inferred until the field run:** that slot 0 is what the oval draws; that the flag hides the cursor; the oval's rectangle and the
touch area; that the menus are mirrored on the GamePad (so a click on the TV window lands); that 10 wide letters fit; the font's
Latin-1; that a name-only change asks no "save changes?"; why the Mii square is empty on this PC (the diagnosis line says).

### 19.4 The field run (one PC, no netplay)

Steps: Online > Internet Options > Profile (check PLAYER in the oval); Up (the red frame on the oval); A; type a name, Enter (the oval
shows it); Down; leave and reopen the screen (the name again); click the oval (the keyboard opens). Also worth a look: 10 `W`, a
Latin-1 name, a click on the TV window. The log's `[pn] 0184` lines answer it: `install: 4 hooks (100 words as read ...)`; `the
Profile screen (...): the oval set to "PLAYER" (...)`; `Mii diagnosis: ...`; `cursor 1 -> 7 (Up)` / `cursor 7 -> 1 (Down)`; `touch
down / up at (x, y) on the GamePad / TV window: inside / outside the oval` (the rectangle's calibration: `CEMU_SMASH4_PROFILE_NAME_OVAL`
/ `_TOUCH` = `x0,y0,x1,y1` move the frame and the touch area without a rebuild); `the name keyboard opened: kind 2, max 10, text ...`
(the keyboard window's text and its 10-character limit show the game's call reached Cemu's swkbd); `the name typed: "..." -> saved "..." (smash4_net_name.txt, N bytes)`. Screenshots: the
oval with PLAYER, with the frame on it, after a name, after reopening.

## 20. Quit keeps the room (patch 0187; the waiting stage's probe)

The user: "kept the lobby up and put the host back on character select, reverting their character and stage choice", "so that they
can change the rules before the match if needed"; "Guests should go back to the character select too". 18.6 recorded the want; run
127 (18.4) showed today's Quit is the leave itself. cemu/README.md "### 0187" has the hooks and the words.

### 20.1 What the reading found (proven: read in cross_f v288 and be400445, the 72 words the same in both, none at an import relocation)

- **The scene result** of the waiting stage's ingame call (SystemIngameCallScene) is made in 0x02859720. Left through the pause menu
  (+0x189), the pause item +0x19C decides: 4 -> 7, **5 (Quit) -> 0x02859680, then `li r3, 4` at 0x02859890**, else 5. With nothing
  set it is 9 when MODE +0xB1C is set, else 0. The pause menu stores the item at 0x0285A4A4; items 4 / 5 clear this PC's 0x10 / 0x20
  (0x029EF23C(NETROOM, 0x30): a 0x9A) and take the end state 0x0285A8EC.
- **0x02859680** acts only in the menu mode 0x37 (MODE +0x68; 0x02FFC41C): the tournament's report 0x02869680. With Friends is 0x17 /
  0x18: a no-op, so it isn't what tears the room down and the fallback at 0x02859810 (room-design 3.3) is not needed.
- **The friend sequence's handler** after phase 7 reads the result byte at 0x021787D0: 1 -> 8; 7 -> 4 (+0x98 0) or 5; 4 / 6 / 0xA ->
  0xB (Cleanup, TerminateStart: the leave); **9 -> 4**: the room's character select, with the room kept. Phase 4 pushes the select
  with +0xBC as its parameter (0 here: set at 0x0217867C after every select result; phase 0xA sets 3, phase 6's return 2).
- **The waiting stage's exit** (0x02FD903C): 7 / 9 -> the room's clean-up 0x029EF244 (0x029DA8BC(ctrl, 0), the flags cleared with a
  0x9A, 0x029E6998); other results but 1 -> 0x02A4C83C(0), which only stores 0 at `[0x10340AF4]`.
- **MODE +0xB1C** (MODE 0x10488240) is the game's own "back to the select". Set by the rules watcher 0x02A5C474 (0x02A5C630) when the
  host's record's rules differ from this PC's copy (+0x137B5 = 1 at 0x02A5C568, then the copy updated when 0x02A5C304 allows it, a
  popup); read by the ingame call (its update 0x028595AC: the end state, then 9) and the stage select (0x02246340: 4 -> phase 4);
  cleared at the select's confirm (0x02178714 / 0x02178718). The reader 0x02FFC910 has those three callers only.
- **The start machine** at the waiting stage's object +0x3A4 is a state stack (0x03400324: the index at +0x40, the entry at +index *
  4), run each frame from 0x02FDC244. State 1 (0x02FDB4C4, set by 0x02FD9478) holds while NETROOM +0x137B5 is set (0x02FDB4F0), else
  sets 0x10 and goes to 3; 8 sets 0x40 (0x02FDC180); phase 8 waits for the agreed 0x80 (0x02178FA4).

### 20.2 What 0187 does

- **Quit -> 9 while in the room** (level 7, the bridge's block on, the With Friends phase 7): the hook at 0x02859890 gives 9 instead
  of 4. The exit's clean-up sends the 0x9A that clears this PC's 0x10 / 0x20 on every PC, the handler goes to phase 4, and the room
  stays (no Cleanup, TerminateStart or "player left"). Not in a room, in the stage select, or `CEMU_SMASH4_ROOM_QUIT=leave`: 4.
- **The guest follows the host**: the host sends a 'Q' (its station, a count) on the room link when the other PC is in its room. The
  guest checks it came from its own room's host and, on its game thread, sets MODE +0xB1C while in phases 5 - 7. The game then does
  the rest the way it does for a rules change: the waiting stage's update takes its end state and gives 9, the stage select gives 4.
  The handler's 9 puts +0xB1C back to 0 when 0187 set it (a +0xB1C the game set itself is left for the select's confirm).
- **A guest's own Quit**: 9 for itself, no 'Q'; the host stays in the waiting stage. Inferred (room-design 3.4): the host's state 5
  waits for the players or a 10-s fallback that might start without the guest; the next stage tests it (the probe's state lines show
  it).
- The room link's 'Q' is a protocol change (a 0185 / 0186 guest ignores it), so the netplay hello is 0101-0187.

### 20.3 The picks

Proven: the select is re-entered with the parameter 0, the "fresh entry" path (0x0204EAEC takes 0 / 1 / 6: the CPU defaults 3 / 0
at 0x103393EC / 0x103393F0, scene +0x150 = 0), and the stage is picked again after the next confirm (the select's result 2 -> phase
5). **Not confirmed**: that the fighter in D (`0x1048BDCC`, the synced copy `0x104FC094`: a slot's +0x1E type, +0x1F the UI id, +0x20
the costume) is cleared; param 6's path (0x02050118) re-writes this PC's slot through 0x0290ADA4, which suggests the select keeps it
(inferred). The probe logs D's slots and the stage pick (+0x470) at the quit and on the select 3 s after the handler's 9, with "the
same as at the quit: NOT cleared by the game" or "changed since the quit". If they are kept, the next stage clears them on the
select's entry after a 0187 quit (and the 0x92 carries it).

### 20.4 A rules change after the quit

Proven by reading: the host's rules are its record's +0x14F / +0x155 - +0x157, carried by its 0x92 (0183 carries every type from
0x7F); the guest's rules watcher 0x02A5C474 compares them with its copy, sets NETROOM +0x137B5 and MODE +0xB1C, and the guest's
waiting stage holds state 1 until the copies agree. 0177's first-frame copy and compare stay the backstop. Inferred until the run:
that the guest's copy is updated by itself (0x02A5C404 clears +0x137B5). The probe's state lines (+0x137B5, each station's rules)
and the 0x92 diffs show it; 0177's `[net]` compare line shows the rules in force at the battle's first frame.

### 20.5 The phase table corrected (4.7, 15.5)

4.7 had 0xA / 0xB "after battle" and 0xC "back to the room". The handler (20.1) and run 127 say otherwise: **phase 0xA -> 4 is the
return to the room** (after the battle, back to the room's character select, +0xBC 3); **0xB starts the leave** (Cleanup) and **0xC
-> 0 is the leave** (it waits for 0x029EE23C / 0x029EE270, then TerminateStart and out of the room: run 127's 7 -> 0xB -> 0xC -> 0).
18.6's "after-battle path 0xB -> 0xC" is the leave, not the return.

### 20.6 The probe (level 7, `[rm] 0187` lines; logs only)

| line | answers |
| --- | --- |
| `the waiting stage's start machine (...): state A -> B; NETROOM +0x137B5 ...; the stations: i: state, +0x126, +0x128, +0x138, the rules ...` | run 127's missing 0x10: state 1 never reached, or held by +0x137B5 |
| `0x02FD9478 (the start machine's state 1) called from ...` | whether state 1 is ever set |
| `the waiting stage (each second, when it changes): ... R +0xE860 - +0xE870 ...` | P2's "CPU / Open" (the slot maps), the present count |
| `the waiting stage's pause item N` | the Quit item (5) and the menu mode |
| `Quit (the leave item 5) while in the room: the result 9, not 4 ...; 'Q' sent ...` | 0187's Quit taken |
| `the friend sequence ... after the waiting stage: the result 9 -> phase 4 ...` | back to the select (+0xBC) |
| `the waiting stage's exit: the result 9 (the room's clean-up ...)` | the clean-up's 0x9A |
| `the other PC's 'Q' ...`, `the host (...) quit to the select: MODE +0xB1C set to 1 ...`, `... put back to 0 now` | the guest taken back |
| `a 0x92 SENT by / delivered from the station ...: N bytes changed since its last: +0xA..0xB: .. -> ..` | the character select's ready and picks in the station part |
| `on the select 3 s after the quit's result: the picks ... (NOT cleared / changed)` | whether the picks are cleared |

Not logged: 0x02FDA808's count (not called here; the present count instead) and the rules' player count (its field isn't known).

### 20.7 Proven vs inferred

**Proven (both exes):** 20.1; the result's 9 path and the exit's clean-up for 9; 0x02859680's no-op outside 0x37; MODE +0xB1C's
writers and readers; the select's parameter 0 and its fresh-entry test; the rules' path to the guest. **Proven in the tests**
(`TestRoomQuit0187`, the hooks with the game's code modelled): 9 in the room, 4 elsewhere, the 'Q' once, the guest's +0xB1C and its
put back, the probe's lines. **Inferred until the run:** that the select comes back unreadied with the room's panels as the game's
own path leaves them; that the fighter pick is kept (20.3); that a guest's MODE +0xB1C bounce looks the same as a rules change's
(the popup?); what the host's waiting stage does when a guest quits (the 10-s fallback); the character select's ready in the 0x92.

### 20.8 The field run (one PC, two Cemus with the 0187 build, `F6_host.bat` / `F6_join.bat`)

1. As 18.9: both connected, the host's Create Room, the guest's Join. Both pick a fighter and ready; the host picks a stage; both
   reach the waiting stage.
2. The host: pause (+ / Start), Quit, confirm. Note what each Cemu shows: the character select (both), the room kept (the other's
   panel), the fighters and the stage (cleared or kept), any popup.
3. The host changes a rule (e.g. Stock 3 -> 2, or Time) and both pick and ready again; start. Note the rules in the battle on both.
4. Optional: Quit from the guest's waiting stage; note what the host's waiting stage does for 15 s.
5. Close both Cemus; send F6H_logs.zip and F6J_logs.zip. The lines to look for: every `[rm] 0187` line (20.6), the
   `0187 (Quit keeps the room)` summary line, `[fp] 0183` 0x9A / 0x92 lines around the quit, and 0177's `[net]` rules line.

## 21. The room's match on the rollback session (patch 0189)

The user: the room's match (the waiting stage, then the battle) plays over our rollback netplay, not the game's Pia lockstep, with
the lowest possible input delay. The room design's option (c) (its stage "0188", renumbered 0189:
0188 is another change). cemu/README.md "### 0189" has the hooks, the words and the tests.

### 21.1 What the reading found (proven: cross_f v288 and be400445, the 30 words the same in both, none at an import relocation)

- **Phases 9 / 0xA** (the dispatch 0x02179A90 - 0x02179ADC): 9 -> 0x021791A4, the real battle (its seed 0x0290DDF8, MeleeScene);
  0xA -> 0x02179494, after it (phase 4 with +0xBC 3: the room's select, the room kept; 20.5).
- **The lockstep's start**: the battle start 0x02FF2868 tests the net type (0x02FFA61C) and the room (0x029EF648 == 4 at 0x02FF28C4),
  runs the room's battle set-up (0x029EF688, 0x029EF0F0, 0x02FFA6E8, 0x029F340C) and sets the input manager [0x102F7038]'s mode with
  `li r4, 1` at 0x02FF298C (1: Pia's lockstep input) through 0x030BA1C8. A result other than 4 at 0x02FF28C4 is the network error
  0x029EB730(-0x3EB) or a retried start 0x029EB79C, so 0189 keeps it and gives the mode 0 (local) instead.
- **The arming seed**: 0x02FF6A0C `bl 0x02D87E00` (returns to 0x02FF6A10) with the battle mode 0xD; the clock seed is taken inside it.
- **The online checks** (21.3): none waits on Pia in a friend battle.

### 21.2 The match

1. **Settings** (level 7, `CEMU_SMASH4_ROOM_MATCH=rollback`, the bats' `CEMU_SMASH4_NET_FRIENDS_ROLE`): a host / join session over
   iroh as the room link's role (the link's host port 1); the F2 - F4 menu parts off; the session's mux the room link's (CH_BATTLE on
   the same connection; nothing new is connected).
2. **The round trip** ('R' / 'r', unreliable datagrams on CH_ROOM every 100 ms each way in phases 4 - 8; the pump every 2 ms there):
   both PCs know a stable median long before the battle.
3. **'S' / 's'**: the room's host sends 'S' (k, the seed, the clock seed, the ports, the rules' hash, the delay, both stable) at its
   waiting stage's state 7 / 8, before its 0x40, in order on the room link with the game's own messages: the guest has it before its
   waiting stage can end. The guest answers 's'. The seed is `RoomMatchSeed(the host's record +0x654, k, the host's link epoch)`: one
   function, to be swapped for 0188's `MatchSeed(nonces, matchIndex)` on a rebase.
4. **The mark** at phase 9's enter (the host with 's' ok, the guest with 'S'; 2.5 s at most): Pia's lockstep skipped, the arming seed
   forced and the only one that arms the session, 0x80 - 0x8C not sent, no 0145 hold (the room's round trip preset), the delay from
   'S'.
5. **The end** at phase 0xA: the session ends, 'E' both ways (the first frame's checksums compared), the next match k + 1; the game
   goes back to the room's character select with the room kept. A link loss or a phase out of the battle ends it too.

### 21.3 The online checks (each decided, logged with SETTINGS +0 at the lockstep skip)

| check | where it runs | decision |
| --- | --- | --- |
| 0x02FAA644 (waits on the agreed flag, 0x02FAA6AC) | only for SETTINGS +0 0x14 / 0x15 / 0x10 (0x02FAAB50 - 0x02FAAB6C) | inert: the friend battle's types are 0x12, 0x13, 0x17, 0x18, 0x1B, 0x1C, 0x1F, 0x28 - 0x2A (0x02FFA5BC) |
| 0x02FAA900 | only for 0x2C (0x02FAABCC / 0x02FAABD8) | inert |
| 0x02FD88E0 | the waiting stage's vtables only (+0x454) | inert in the battle |
| 0x02FD9F88 | the waiting stage's vtables only (+0x46C) | inert in the battle |
| 0x02FF31A4 | every battle vtable | its fade skip only for 0xF / 0x15: the friend battle's normal fade |

### 21.4 The delay

0145's rule (`CEMU_SMASH4_NET_DELAY=auto`: 2 - 6, the margin 2.4) on the larger of the two room medians, decided before frame 1 and
carried in 'S'. 20 / 60 / 120 / 200 ms: 2 / 2 / 2 / 4 frames, before and after (the room's pings measure the same connection, with
about +1 - 2 ms of polling: no frame more at any of these). With both round trips stable the 750 ms hold is skipped: the session's
start is agreed in one round trip (the host's plan, the guest's 's').

### 21.5 Proven vs inferred

**Proven (both exes):** 21.1, 21.3. **Proven in the tests** (`TestRoomMatch0189`, `TestRoomPreset0189`, `TestRoomLink`): the mark
only on the real battle, the lockstep skipped, the session on the room link, 'S' / 's', the delay from the room's round trip with no
hold, the end back to phase 4 and the next match's index, pia as the base game. **Inferred until the run:** that the game's battle
runs with the input manager in mode 0 while the room's set-up (0x029F340C's net battle object) still expects Pia (it may raise
-0x3EE / -0x3F1 / -0x3EB: the `[fp]` network error lines would show it); that the two humans' pad indexes need the stand-in fix
(PLAYERINFO +9; logged); that the host's record +0x654 is the station's seed (NETROOM +0x49 the local station's index); that 0x80 -
0x8C are only the battle's (dropped while marked; logged); a Sudden Death in the room's match (not tested).

### 21.6 The field run (one PC, two Cemus with the 0189 build, `F6_host.bat` / `F6_join.bat`)

1. As 18.9: both connected, Create Room / Join. Both pick a fighter and ready; the host picks a stage; the waiting stage.
2. The battle starts: it should play with rollback (no stutter at the start, no desync). Play to the end (1 stock / 1 minute).
3. The results, then both on the room's character select with the room kept. Optional: a second match (k = 1).
4. Close both; send F6H_logs.zip and F6J_logs.zip. The lines: `[rm] 0189` (the round trip's first / STABLE lines, 'S' sent / taken,
   's', the mark SET or NOT marked, Pia's lockstep SKIPPED with the online checks, the arming seed and the rules' hash, the session's
   NO hold line, the pads, the ENDS line and 'E''s checksums AGREE / DIFFER), the `0189 (...)` summary line, `[det]` armed / the
   session's `[net]` lines, and any `[fp]` network error.

## 22. The room's rematch, its rules, a leave mid-match and a quit in the waiting stage (patch 0190)

The user: keep the lobby up after a match, both PCs back on the room's character select (the host can change the rules there), the
host's rules in force in every match (also when changed after match 1), and the results screen needing only this PC's confirm.
cemu/README.md "### 0190" has the hook, the words and the tests.

### 22.1 What the reading found (proven: cross_f v288 and be400445, the 38 words the same in both, none at an import relocation)

- **No phase 0xA in With Friends.** After the battle the child scene's handler takes the result 1 to 0x0217825C: phase 0xA only for
  the menu modes 0x36 - 0x38, else phase 4 with +0xBC 3 (0x02178440 / 0x02178448). 21.2's "phase 0xA ends it" never happens in the
  room: 0189's end was its fallback (phase 4 seen by RmmFrame, logged 0xFE). 0190 takes phase 4 as the normal end.
- **SETTINGS at 'S' are the waiting stage's.** The real battle's SETTINGS are built by phase 9's vt+0xD4 0x02176380, after 0189's mark
  (0x02179214 -> 0x021763A0); at the waiting stage's state 7 they are its practice battle's. 'S' now carries the room's rules as the
  game's rules watcher 0x02A5C474 compares them (this PC's own record +0x14F / +0x155 - +0x157, with its copy; a difference sets
  NETROOM +0x137B5 and MODE +0xB1C). The battle's own SETTINGS hash (at the arming seed) goes in 'E'.
- **The start machine can be held by the game's own idle path.** 0x02FDC244 dispatches its state through `bctr` at 0x02FDC2A0 into
  the table at 0x02FDC2A4; 0x02FDC398 is the epilogue the states 0, 2 and > 9 take. Sent there, a state doesn't run that frame.
  State 5 has the 10 s fallback that starts a battle without a missing player (corrected in 26.4: it needs agreed 0x20); state 8
  sets 0x40; state 9 waits for agreed 0x40.
- **0147 and the room.** The results builder 0x02180C54 has no agreed-flag wait; 0147 (`CEMU_SMASH4_NET_RESULTS=auto`) clears the
  other player's "confirms here" bit when a session that started ends: only this PC's confirm is needed. A session ended mid-match
  (the Ended branch of the boundary) didn't arm it; 0190 arms it for the room's match.

### 22.2 The rematch

Each match: 'S' at the host's waiting stage (the next k, its serial, the seed `Smash4Net::MatchSeed(+0x654, the room epoch, k)` (0188's
mixer, swapped in as 21.2 asked), the clock seed `MatchSeedPart(S, 1)`), 's', the mark at phase 9, a new GekkoNet session on the same
room link's CH_BATTLE, the end at phase 4 ('E' both ways), back on the room's select with the room kept. A waiting stage that ends
without its battle drops its 'S' (the next one has a new serial, the same k).

### 22.3 The rules

The guest answers 's' only when its own record's rules equal 'S''s. At state 8 (before its 0x40; the host waits in state 9) its start
machine is held (D1) while they differ or 'S' is missing, up to `CEMU_SMASH4_ROOM_RULES_HOLD` ms (5000; 0 / off: no hold). A time-out
goes on, logged with a WARNING: 0177's first-frame take of the host's rules is still the backstop. Normally the host's 0x95 lands
long before the waiting stage; a rules change at the select bounces a waiting guest back by the game's own MODE +0xB1C (26.4: only
a +0x14F change; 0194 holds the waiting guest while it takes the others).

### 22.4 A leave mid-match, a quit in the waiting stage

- **Leave**: the room link's loss of the other PC (0183) asks the session to end at once (`Session::Abort`), not after its 5 s stall;
  the battle plays on locally, the det session ends with the battle (no longer mid-battle), the game's own leave path runs (0183).
  `CEMU_SMASH4_ROOM_LEAVE=wait`: 0189's.
- **Quit**: a guest's Quit (and any waiting stage left by 7 / 9 that 0187 didn't tell: the pause item 4, the game's bounce) sends 'Q'
  with a reason byte; the host takes it (MODE +0xB1C: the host back on the room's select by the game's own path) and either PC holds
  its start machine in the states 5 - 8 while the other's quit is known, until its waiting stage ends (at most 20 s).
  `CEMU_SMASH4_ROOM_GUEST_QUIT=off`: 0187's.

### 22.5 Proven vs inferred

**Proven (both exes):** 22.1's code paths. **Proven in the tests** (`TestRoomRematch0190`, `TestRematch0190`): three matches in a row
(k, serial, seed), the end at phase 4, the stale 'S', the guest's hold and its release / time-out, the guest's quit held on the host,
Abort ending a stalled GekkoNet session in about 1 ms. **Inferred until the run:** that the guest's own record carries the room's rules
(the watcher reads it, 0x029E2BD0's index is NETROOM +0x49's); that holding the guest's state 8 for up to 5 s trips no station timeout
in the host's state 9; that MODE +0xB1C bounces the host's waiting stage as it does the guest's; the game's own leave path in a battle
with Pia's lockstep skipped (0183's station left / -0x3EB). **Not done:** clearing the picks on the room's re-entry (README "0190": what
an unpicked slot must hold is unread; 0187's picks lines stay).

### 22.6 The field run (one PC, two Cemus with the 0190 build, `F6_host.bat` / `F6_join.bat`)

1. As 18.9: connect, Create Room / Join, pick, ready, stage, waiting stage, battle. Play it out; on the results press only this PC's
   confirm. Both should land on the room's character select.
2. Play a second and a third match the same way (each a new seed: compare the `'S' sent ... the match 1 / 2` lines).
3. Between two matches the host changes the rules (stock / time) on the select, then the match: the guest should play the new rules
   (its `[rm] 0190 ... HELD` / `released` lines, or none if its copy was already the host's; 's' "agree").
4. In the waiting stage, the guest pauses and Quits: the host should go back to the select too, with no battle started.
5. Mid-match, close one Cemu: the other should end the session at once (`[rm] 0190 ... asked to end now`) and leave the room by the
   game's own path (no hang, no crash).
6. Send F6H_logs.zip / F6J_logs.zip. The lines: every `[rm] 0189` / `[rm] 0190` line ('S' / 's' with the serial and the rules, HELD /
   released, the ENDS lines with the 0147 part, 'E''s checksums and the battle's rules AGREE / DIFFER, the waiting stage's exit, 'Q'),
   `[rm] 0187` (the quit, the picks "NOT cleared"), the `0187` / `0189` / `0190 (...)` summary lines, `[net] 0147` and the session's
   `[net]` end lines, and any `[fp]` station left / network error.

## 23. The join with lib::net's drain byte 0 (patch 0191)

cemu/README.md "### 0191" has the words, the code paths in full and the tests.

### 23.1 What the run showed (the 0189 kit, two Cemus on one PC, `F6_host.bat` / `F6_join.bat`)

The guest's With Friends list showed the host's room (0185 working); Join; about 30 s of waiting; "A communication error has
occurred". The host's log: 13 of its own room messages (0x92 / 0x95) "kept on this PC" before the join (right: the guest wasn't in the
room yet), then the guest's join request: `a message from the other PC NOT delivered (the drain is off (the message system +0xA9C7C
0)) ...: the type 0x8d (the channel 3: the join request), 316 bytes, to the host`; the host's checklist "0x8D sent 0 / received 0",
so no 0x8E went back. The guest's log: its 0x8D sent over the room link, its join state 1, nothing back, the popup about 30 s later
(the game's own join timeout).

### 23.2 The cause

0183 refused to hand the other PC's messages to the game's receive path while lib::net's drain byte (+0xA9C7C of the message system
[0x104292E8]) was 0, taking it for "the receive isn't up". Offline it is never 1: its only setter 0x03394D20 is called only by
InetStart's start 0x033AA144, and 0176's pass 4 gives InetStart its result without running its start. 0183's tests had set the byte
to 1 by hand, so they passed. The byte gates only lib::net's own drain of its own queue (filled only by Pia's session, never offline);
the hub 0x030B68B8 the bridge calls and the room's channel 3 handlers never read it.

### 23.3 The fix

0191 hands the other PC's messages to the hub whatever the byte (the other guards kept: the listener's vt +0x14 the hub, the stack
room, the record as lib::net makes it) and writes nothing in lib::net; setting the byte instead would run the drain on a queue
InetStart never set up and leave a state the game's own clears never take offline. A message the hub can't take yet is kept first and
tried again each frame (3 s at most); after the host's 0x8E a guest's next room messages wait for its join state 2 (half a second at
most). `CEMU_SMASH4_ROOM_DRAIN=drain` gives 0183's rule back. No hook, no input delay (the battle's inputs never pass here). The
netplay hello 0101-0191.

### 23.4 Proven vs inferred

**Proven (both exes, 32 words checked at the install):** the byte's three writers and two readers, the setter's only caller and why
it doesn't run offline, the clear / reset callers, lib::net's receive gated on Pia's session, NETROOM as the listener, the host's 0x8E
to all, the room's items marked dirty for every station after a join and sent as 0x95 by the host's per-frame (so the 13 kept
messages need no replay), the host's own record to all on a player count change, channel 3 taking only 0x8E / 0x8F before this PC's
own record exists. **Proven in the tests:** with the byte modelled 0 as offline, 0190's code fails 14 checks of the 0183 join test and
0191's passes them; `TestJoin0191`'s host and guest (the 0x8D, the 0x8E, the join state 2, both stations, the items and records after
it, the retry and its drop). **Inferred until the run:** that nothing else on the join path is online-only (the station's add and
record are pure game code, read; the session object's own id comes from 0180's block); whether this PC's own record exists in the
same frame as the 0x8E's merge (0191 waits for the join state 2 either way); that the game's 30 s join timeout is the only one in
the way once the 0x8E arrives; both select panels' names (0183 / 0185's paths, untouched).

### 23.5 The field run (one PC, two Cemus with the 0191 build, `F6_host.bat` / `F6_join.bat`)

1. As 18.9: both Cemus up, the host Create Room, the guest opens With Friends: the host's room shown, Join.
2. The guest should get into the room in a second or two (no 30 s wait, no communication error) and both should be on the room's
   character select with both panels (each the other's name).
3. Pick, ready, stage, waiting stage, battle, as 22.6, if the join works.
4. Send F6H_logs.zip / F6J_logs.zip. The lines: on both, `[fp] 0191: the receive with lib::net's drain off (32 code words checked
   ...): CEMU_SMASH4_ROOM_DRAIN=direct` at the install (a `NOT placed` there is a bug: the words differ); the host's `[fp] 0191 +x:
   lib::net's drain byte is 0 ... (the first: 0x8d, ...)` and `0183 ... DELIVERED ... the type 0x8d`, then `SENT ... the type 0x8e`;
   the guest's `DELIVERED ... the type 0x8e`, `0191 +x: the host's 0x8E delivered (this PC's join state 1)` / `after the host's 0x8E:
   the join state 2 ...`, the `0x95` / `0x92` DELIVERED after it; any `NOT delivered yet` / `dropped` line; in the summary files
   `pass 7, 0191 (...)` and `pass 7 checklist, 0191: the receive direct; the byte 0; 0x8D delivered 1 ...` (the host) / `0x8E
   delivered 1, 0x92 delivered ..., 0x95 delivered ...` (the guest), and the 0183 checklist's "join state went 1 -> 2 yes" and "both
   PCs' stations in the table yes".

## 24. The room battle at its real mode, the other player's pad, the leave (patch 0192)

cemu/README.md "### 0192" has the words, the code paths in full and the tests.

### 24.1 What run 130 showed (the 0191 kit, two Cemus on one PC, `F6_host.bat` / `F6_join.bat`)

The guest joined the host's room (0191's fix works: both on the room's select with both panels), both picked, the waiting stage ran,
the match started and **desynced at once**; two matches were played that way. Then the guest closed its Cemu, and **the host's room
kept it** (the panel stayed, nothing said it left). The logs, the same on both PCs at each match:

- phase 9's mark set (the agreement 'S' / 's' ok, the seed and the delay from the room's round trip, ~5 ms, stable), then `a battle
  seed 0x8d065f9f from 0x02ff6a0c (battle mode 0x02) while marked: not the room battle's arming seed (0x02FF6A0C, mode 0x0D): left as
  it is` and `a battle (mode 0x02) while marked, not from the room battle's arming seed: played locally (no session)`;
- Pia's lockstep skipped at L1 and the battle-time messages (0x82) not sent, as 0189 does while marked; L1's players line: P1 on the
  pad index 2 (this PC's Controller 1), P2 on -1 (the other station's);
- each match "ENDS ... no session was running".

So each PC played its own local battle in which the other player stood still. The host's leave, 8 s after the guest's Cemu closed:
`the room link DROPPED (nothing from the other PC for 8 s)`, then `NETROOM's station left 0x029EBFC4 called; the table before ...: the
host 0, this PC 0 ... now ...: the host 1, this PC 0; [0] <the host> host 0; [1] <the guest> host 1`. **The departed guest had become
the room's host.** The iroh log had no "the connection ended" line (the path went to the relay a while before): the guest's close
wasn't seen, only the link's timeout.

### 24.2 The causes

1. **The wrong battle mode.** 0189 armed the room battle's seed only at SETTINGS +0x14 == 0xD. 0xD is the waiting stage's practice
   battle (phase 7's vt+0xCC 0x02176380: `0x03014540(0xD)`); the real battle is built by phase 9's vt+0xD4 **0x02176590** with
   `0x03014540(2)` (0x021765A0 / 0x021765A4). 0190 had read phase 9's call as 0x02176380: one vtable entry off. 0189's tests wrote 0xD
   themselves, so they passed.
2. **The other player's pad fixed too late.** In the room's PLAYERINFO the other station's slot has the pad index -1. 0189 put it on
   the stand-in at the session's start, but the battle start's input copy 0x02FC2348 -> 0x030195F8 (the battle scene's state 0x5A's
   job, after the arming seed's state 0x1D, long before the battle's first frame) had already installed -1 in the input manager. With
   the session never armed this didn't show in run 130; with it armed the other player would still have had no input.
3. **The wrong leave call.** 0183 called 0x029EBFC4 as "the station left". It is NETROOM's host change (the listener's slot 9: the
   table's host index the given station's, then R's host migration). The station left is 0x029EBAFC (slot 8; also the room's own
   station sync's path 0x029F0A34 -> 0x029EE500): R's "a player left" 0x029E450C, then the entry cleared, the host index untouched.
4. **The slow drop.** Only the link's 8 s timeout ended the link; a closed connection wasn't looked at.

### 24.3 The fixes

- The room battle is armed at mode 2 (0xD, the practice, stays local); 0188's seed rule takes mode 2 (or the room's netplay) as the
  room's.
- A new hook P1 at 0x02FC23BC (`mr r30, r3`, before `bl 0x30195f8`) puts the other PC's player on the stand-in (pad index 3, kpad1,
  PADS=remap's Controller 2) before the copy, on the marked, armed room battle only. The session's start keeps 0189's step as a check.
- The other PC's leave is NETROOM's station left 0x029EBAFC (a guest whose host left: then the error -0x3EB as before):
  the host stays the host, the departed guest's entry and panel go, the room stays open and the guest can join again.
  `CEMU_SMASH4_ROOM_STATION_LEFT=0183` gives the old call back.
- The room link drops as soon as its connection closes (after it was up); the 8 s timeout stays for a peer that just goes quiet.
  `CEMU_SMASH4_ROOM_LINK_CLOSE=wait` keeps only the timeout.
- No input delay or buffering: P1 runs once before the battle's first frame; the rest runs on the room link's pump and the copy
  hook. The netplay hello 0101-0192.

### 24.4 Proven vs inferred

**Proven (read in both exes, the words checked at the install):** the friend sequence's vtable and its vt+0xCC / vt+0xD4 (phase 7 /
phase 9), 0x02176590's mode 2 and 0x02176380's 0xD, that 0x021765A4 is the only call building SETTINGS with 2 (all of 0x03014540's
26 callers and 0x03013858's direct callers read); the battle scene's state order (the arming seed, then the input copy, then L1);
0x030195F8 reading PLAYERINFO +2 / +9 into the input manager; 0x029EBFC4's host change (the host index, each entry's host flag, R's
0x029E79DC) and 0x029EBAFC's station left (R's 0x029E450C, the entry's reset, the host index untouched), their listener slots and
0x029EBAFC's second caller (the station sync). **Proven in the field (run 130):** the room battle's mode 0x02 at the arming seed on
both PCs, no session, the other slot's pad -1 at L1, and 0x029EBFC4 moving the host index to the departed guest. **Proven in the
tests:** the 0191 code fails the four reproductions (mode 2 not armed, the copy reading -1, the link up after a close, the host index
moved) and 0192 passes them; `TestLeave0192`'s host / guest leave and the rejoin; the "without the fix" models. **Inferred until the
run:** which lib::net event calls the listener's slot 8 / slot 9 (from the bodies: slot 9 sets a new host; slot 8 is the station sync's
path too); that 0x029E450C's panel update is what empties the guest's panel on the host's select (it is R's "a player left": its
slot data cleared, the host's record to all); that the guest's rejoin after a leave goes as the first join (the table's entry free
again, the bridge's block rebuilt: modelled); that the battle then plays in sync on the session (0189's rollback path: the seeds, the
countdown, GekkoNet on CH_BATTLE, untested in the room until now); that the QUIC connection's close is seen when a Cemu is closed
normally (run 130 didn't show one: the timeout stays the backstop).

### 24.5 What else was checked on the session's start path (nothing else keyed on the mode)

0153's gate defers to the room's rule in the room; GekkoNet's link is the room link's mux (CH_BATTLE), set at the install; the seeds:
RmmSeed forces 'S''s and its clock seed, and 0188's RbMsOnBattleSeed now leaves them (it keyed on 0xD too, and would have put F2's
fallback seed over them); 0145's countdown / hold: RmmSessionCfg (the room's round trip, no hold when stable); 0147's results and
0190's ends: from the mark and the session, not the mode; 0158's Sudden Death: its bit is +0x15, its re-arm goes through RmmSeed
(RoomRearmSeed) and P1 runs again; 'E' / the first frame's checksum and the rules hash come from RmmSessionCfg / RmmSeed, which now
run.

### 24.6 The field run (one PC, two Cemus with the 0192 build, `F6_host.bat` / `F6_join.bat`)

1. As 23.5: both Cemus up, Create Room / Join, pick, ready, stage, waiting stage, battle.
2. The battle should play in sync: each player moves its own fighter and sees the other's moving (no desync). Play it out; on the
   results press only this PC's confirm; both back on the room's select. Play a second match.
3. Then the guest closes its Cemu (normally, from the window): within a second or two (at most 8 s) the host's select should show the
   guest's panel empty / "Waiting..." again, the host still the room's host (its rules / start still its own). Start the guest's Cemu
   again and Join: it should get back in.
4. Then the host closes its Cemu: the guest should get the game's "host left" popup and go back.
5. Send F6H_logs.zip / F6J_logs.zip. The lines: `[rm] 0189: placed (4 hooks ...): ... 0192: the room battle's arming seed at battle
   mode 0x02 ...`; at each match `the room battle's arming seed (0x02FF6A0C, battle mode 0x02, the 1 of this match)`, `a netplay match:
   the rollback session starts at its first battle frame`, `[rm] 0192 +x: the room match k's input copy (...): the other PC's player
   P2 (host) / P1 (guest): its pad index -1 -> 3 (the stand-in)`, the session's `[net]` lines (the delay, the first frame, any
   rollback / desync line), `[rm] 0189 ... the room's pads ... at the session's start: ... already on the stand-in`, the ENDS line and
   'E' (the first frame's checksums AGREE); at the leave `[fp] 0192 +x: the room link DROPPED (its connection closed ...)` or 0183's
   8 s line, `NETROOM's station left 0x029EBAFC called ...; this PC stays the room's host`, and the summary's `pass 7, 0192 (the
   leave): ...` line.

## 25. The Profile screen's edits kept: a word filter that can't check (patch 0193)

cemu/README.md "### 0193" has the words, the code paths in full and the tests.

### 25.1 What the run showed (the 0191 kit, one PC, probe level 7, Online > Internet Options > Profile)

The user: "editing the profile name doesn't show any change", and "typing in the quote tab also doesn't save any changes" (the
greeting). The log: the Profile screen opened with the oval set to the name file's name, the cursor went Up onto the oval, 0184's
name keyboard opened (`kind 2, max 10, text "..." ... the game's word filter on (config +0x11C 0)`), Cemu's keyboard appeared (its
work heap, Cemu's 1-s SwkbdCreate frame), and then nothing: no `[pn] 0184: the name typed` line, no cursor move, and about 12 s later
the scene left for OptionViewWifiScene (`the root sequence ...: state 0x2c -> 0x2d (its child's result +0xA0 0)`). The same on a
second visit. 0185's reader logged the save's greeting at the start and never a change.

### 25.2 The cause

The game's one keyboard task (0x02907A60) runs every decided text through nn::ngc's ProfanityFilter in its state 3, unless the
caller turns the filter off (config +0x11C; the Profile screen, the taunts and the fighter names leave it on). The masker 0x033F8C40
returns -1 when it couldn't check, and on -1 the task **empties the text** (0x02907E20 - 0x02907E28: the hash, the first unit and
the length 0). Its word list is the system title 0005001B10053000 (`/vol/storage_mlc01/sys/title/0005001b/10053000/content/%d.txt`),
which Cemu's mlc doesn't have unless the player dumped it; the user's Cemu has no system titles (0184's Mii diagnosis: FFL's
0005001B10056000 is missing too). The OK-time check (0x033F8BCC) fails open, so the keyboard accepts and closes as usual. The
Profile screen's result frame then sees decided + length 0 and takes its empty exit (0x021C3178), before 0184's H4 and before the
greeting's store: nothing reaches the oval, the name file, the greeting or the save, and B leaves without a "save changes?" (nothing
differs). 0184 and 0185 are not at fault, and the Profile screen calls no network task: it writes the save itself; TaskProfile is
only WifiViewTopScene's later upload of an already-saved profile and stays as it is.

### 25.3 The fix

Three runtime hooks on the `srwi r12, r3, 0x1f` after each of the masker's three calls in state 3 (K1 0x02907E10, the whole text; K2
0x02907D84, the text after a prefix; K3 0x02907DD4, the whole text after K2's step): a -1 **while the filter couldn't check** (the
filter object 0, its ready byte +0x11C 0, or its last result +0x14 an error) becomes 0, "checked, nothing masked", then the displaced
srwi. The game keeps the text ('%' still made '*') and its own paths do the rest: the name through 0184's H4 (saved to
smash4_net_name.txt, the oval updated at once, 0183's hello sent again with it), the greeting through the scene's store, its "save
changes?" message on B and its local save (0185 sends it in the hello). With the word list present the filter works and nothing
changes; the busy-loader -1 (a good last result) stays the game's. `CEMU_SMASH4_KBD_FILTER=game` only logs (the game's emptying).
Players need no system or online file. 0184's H2 now logs a name keyboard that ended without a text, so this can't be silent again.
The netplay hello 0101-0193.

### 25.4 Proven vs inferred

**Proven (both exes, 78 words checked at the install, none at an import relocation; no earlier patch hooks 0x02907A60 - 0x02907EA0
or 0x033F8C40):** state 3's three masker calls, the srwi after each and the emptying on -1; the masker's three -1 exits and where it
keeps the mask call's result; the OK-time check failing open; the Profile screen's empty exit before 0184's H4 and the greeting's
store; the screen's own save path (B -> 0x021C22FC's compare -> state 13's message -> state 14 writes the save's profile) with no
task. **Proven in the tests** (`TestKbdFilter0193`, the state 3 and the masker modelled): the old code empties the text whenever
the filter can't check, 0193 keeps it; a working filter's masking is the same with and without 0193; on the Profile screen (0184's
model) the name is saved, shown, re-sent and shown on the next visit and the greeting stored only with 0193. **Inferred until the
run:** that the user's -1 is the missing word list (the `[kb] 0193` lines will show the ready byte, +0x14 and "missing" / "present");
that the prefix branch's string calls are a prefix, a space and the rest (no screen reached here uses a prefix); that the "save
changes?" message and the save then run as read; that the other PC's room panel / friend row show the new name and greeting as 0183
/ 0185's paths do.

### 25.5 The field run (one PC first, then two PCs, the 0193 build)

1. Online > Internet Options > Profile. Up onto the oval, A, type a new name, Enter: the oval should show it at once.
2. Down, Right to the greeting, A, type a new greeting, Enter: the greeting's balloon should show it.
3. B: the game should ask "save changes?" (a yes / no message): yes.
4. Open the Profile screen again: the new name in the oval, the new greeting. Close Cemu, start it again, open the Profile screen:
   both still there (the name from smash4_net_name.txt, the greeting from the game's save).
5. Two PCs (F6_host.bat / F6_join.bat): the other PC's room panel and its With Friends list should show the new name, and its
   friend row's balloon the new greeting.
6. Send the logs. The lines: `[kb] 0193: install: 3 hooks (... 78 words as read ...) ... the NG word list
   sys/title/0005001b/10053000/content in Cemu's mlc: missing` (a `NOT placed` there is a bug: the words differ); at each Enter `[kb]
   0193 K1 (0x02907e10): the word filter couldn't check the text (0x033F8C40 -> -1; ... ready +0x11C .., its result +0x14 0x........;
   ...): ... kept`; then `[pn] 0184: the name typed: "..." -> saved "..."`; 0185's `this player's profile (CHANGED ...): the greeting
   "..."` after the "save changes?" yes; any `[pn] 0184: the name keyboard ended without a decided, non-empty text` line (a bug: say
   what was typed).

## 26. A player goes back to the room's select alone (patch 0194)

cemu/README.md "### 0194" has the 74 words, the hooks and the tests.

### 26.1 What was asked

After the 0193 kit's room test the user: "going back to the CSS for either player in the room forced the other player back to
reselect as well. Can you make it so when one player goes back to css they alone return and can repick their character and stage
choices, as well as rules if it's the host?" 0187 made Quit in the waiting stage go back to the room's select with the room kept and
sent the host's quit to the guest as 'Q' (MODE +0xB1C there); 0190 did the same for the guest's quit. Run 130 (the logs of the 0191
kit) has no quit: both PCs went 4 -> 5 -> 7 -> 8 -> 9 -> 4 twice; the host's state 1 lasted about 9 s until the guest's waiting
stage came, the states 3 -> 9 then about 0.3 s.

### 26.2 The all-ready gate as read

- Every wait of the start machine is the agreed check 0x029EF2A8 -> 0x029E5868: (the host's record +0x138 & mask) == mask. Only the
  host computes +0x138 (0x029E37EC): the AND of +0x126 over the stations present, the own-only bits (R +0xE9B0) from its own; the
  0x9A carries each station's +0x126 / +0x128 / +0x138 and the handler applies a clear request. So a PC's start machine can't pass a
  wait without the other station's bit, and a dropped bit (the quitter's clean-up) drops the agreed bit on both PCs.
- The states and their exits are in the README. The two that matter: **5 and 6 reset themselves** to state 1 (0x02FDA6B0(obj, 0, 1),
  the flags reset) when agreed 0x20 drops; **7 - 9 have no reset and no timeout** (7 waits for agreed 0x800, 9 for agreed 0x40).
  State 5's 10 s and state 6's 60 s run only behind agreed 0x20: they can't start a battle without the other player.
- The exit's clean-up 0x029EF244 clears only 0x30: the quitter's 0x80 / 0x800 / 0x40 stay up. The other PC's state 7 / 9 then
  passes as soon as it sets its own 0x800 / 0x40: a battle without the quitter if that PC comes back to 7 before it (shown in the test).
- NETROOM +0x137B5 (the rules watcher's "the host's rules changed") sends the states 1, 4 and 5 to state 0, idle: only 0x02FD9478
  (vtable +0x4CC, once per waiting stage from 0x02FF7380) sets state 1, so that waiting stage would never start a battle again
  (inferred from the callers). The watcher copies the rules and clears +0x137B5 when 0x02A5C304 allows (copy +0x18 <= 0, the scene
  state [0x102F707C] 6) and sets MODE +0xB1C only when +0x14F changed.
- The quitter's way back is the game's own and per PC: the handler's 9 -> phase 4 (+0xBC 0: the select keeps its picks), the stage
  select's back 1 / 4 -> phase 4. MODE +0xB1C, the only "back" the game sends to another PC, comes from the watcher alone.

### 26.3 What 0194 does

`CEMU_SMASH4_ROOM_QUIT=css` (the default; `both` = 0187 / 0190's, `leave` = the base game's). Every way a PC goes back alone (Quit,
the pause item 4, the game's own bounce) sends 'Q' with the mode byte 1; the other PC, unless both are `both`, stays:
1. 'Q' taken: "away" 1. Its 0x20 still up here (the clean-up's 0x9A comes after the 'Q'): the states 5 - 9 held (D1 to the epilogue).
2. Its 0x20 gone here (on the select): 5 / 6 reset themselves; 7 - 9 are sent through state 5's code (D1 -> 0x02FDC320), which with
   agreed 0x20 gone takes its own reset: state 1, the flags 0. The game's gates hold the PC there for as long as the other picks.
3. Its 0x20 up again (back in its waiting stage at state 3 - 4): the wait ends; both-ready starts the battle.
C1 makes the quitter's clean-up clear 0x8F0 (every start bit) instead of 0x30. While +0x137B5 is set the states 1 / 4 / 5 are held
(not idle) up to `CEMU_SMASH4_ROOM_RULES_HOLD`, then the PC goes back by MODE +0xB1C itself (and tells the other). The staying PC drops
the match's 'S'; the host sends the next one (the same k, the next serial) at its next state 7. 0190's rules read uses the host's
record (the watcher's), not this PC's. Nothing is written to the picks.

### 26.4 Corrections to 20 and 22

- 22.1 / 0190's README: "State 5 has the 10 s fallback that starts a battle without a missing player": no, it needs agreed 0x20
  (both stations). The real lone-battle risk was the quitter's stale 0x800 / 0x40 at the other PC's states 7 / 9 (26.2).
- 20 / 22.1: "a difference sets NETROOM +0x137B5 and MODE +0xB1C": +0x137B5 for any of +0x14F / +0x155 - +0x157, MODE +0xB1C only
  for +0x14F (0x02A5C5A4). 22.3's "a rules change at the select bounces a waiting guest back" holds for +0x14F only; for the others
  the guest's start machine went idle (state 0) until 0194's hold.
- 22.1: the watcher's record 0x029E2BD0 is the room's host's (NETROOM +0x48), not this PC's own; 0190's `RmrOwnRules` read this PC's
  (the same on the host; on the guest only once its own record had the host's bytes). Fixed in 0194.

### 26.5 Proven vs inferred

**Proven (both exes, 74 words, none at an import relocation):** the agreed check and the host's AND; the states' waits, resets and
timers; the clean-up's 0x30; the watcher's +0x137B5 / MODE +0xB1C and its record; the handler's 9 and the stage select's back.
**Proven in the tests** (`TestRoomPerPlayer0194`, the start machine modelled per PC as read): with 0194 the staying PC isn't sent back,
holds, resets, waits with no battle and no timeout, and starts the battle together with the returning PC (the guest's quit; the host's
quit with two rules changes, the match on the new rules with agreeing hashes; both quit; a quit then a leave); **without it 4 fail**
(`both`: the other is sent back, both ways; the game's 0x30: a battle without the other player; no rules hold: the guest idles).
**Inferred until the run:** that a station on the select still counts in the host's AND (+0x134 == 2: it is in the room; if not, the
staying PC simply stays held at 5 - 9); that the watcher takes the host's rules in the waiting stage well within 5 s; that state 5's
reset entered from 7 - 9 leaves the waiting stage as clean as from 5 / 6 (state 8's fade at 8 -> 9 is the one part not read for a
reset); a Quit in the frames where agreed 0x40 already came is a race the game itself has (logged, the battle session left alone).

### 26.6 The field run (two PCs, F6_host.bat / F6_join.bat, the 0194 build; their step 5)

1. A match as before; back on the select, pick again; both in the waiting stage.
2. The guest pauses and picks Quit: only the guest goes back to the select; the host stays in its waiting stage (its practice
   battle goes on). The guest picks another fighter and stage and comes back: the battle starts for both, with the guest's new picks.
3. Again with the host quitting; on its select the host changes the rules (Rules), picks, and comes back: the guest stays in its
   waiting stage (a "rules changed" popup may show there); the battle starts for both with the new rules.
4. Both quit, both come back: the battle as usual. Then the guest quits and closes Cemu: the host keeps its waiting stage and gets
   the game's own "a player left" (the host closing it gives the guest the game's own network error, as before).
5. Send the logs. The lines: `[rm] 0194: placed (1 hook, 74 code words ...)`; at the quit, the quitter's `'Q' sent ... this PC goes
   back ALONE` and `the waiting stage's clean-up 0x029EF244: this PC's start bits 0x8f0 cleared`; on the other PC `it went back to
   the select ALONE ...`, `HELD at state ...`, `the other PC's flags dropped here`, maybe `at state 7 / 8 / 9 RESET`, then `the other PC
   is back in its waiting stage` and the battle's `0189 ... the room-match mark SET`. A `WARNING` line from 0194 (20 s without the
   flags dropping, the rules not taken in 5 s, a quit racing the battle's start) is what to look at.

## 27. The room's stage choice: Player Random, Loser's Pick, Host's Pick (patch 0195)

cemu/README.md "### 0195" has the 286 words, the hooks and the tests.

### 27.1 What was asked

The user: "please add a selection in the Rules menu for stage choice and allow Loser's pick add an option for Host's choice and
Player Random (random between the players between their stage choices)". In the base game's With Friends room every player sees the
stage select and the host draws between the picks (with 2 players: the same pick wins, else 50 / 50; a Random press loses to a real
pick; with 3 - 4 the most picked wins); the Rules menu's Stage Choice row is shown but locked.

### 27.2 The Rules menu's row as read

- RuleViewRuleScene (ui/lumen/rule): page 0 row 7 is btn_16, "Stage Choice"; its item at scene +0x23C (+1 enabled, +8 the UI index).
  0x021F4A14 (the load's only call of it) gives 0 for that row in the modes 0x35 / 0x17 / 0x18: locked in the room.
- The UI order 0 Choose, 1 Random, 2 Random Omega, 3 Turns, 4 In Order, 5 In Order Omega, 6 Loser's Pick, 7 Host's Pick; MODE +5
  holds the value (0 Choose, 1 Random, 2 Turns, 3 In Order, 4 Loser's Pick, 5 Host's Pick, 6 Random Omega, 7 In Order Omega). The load
  maps 0 - 4 through 0x1002E200, 6 and 7 by code, and **stores nothing for 5**; the save maps UI 0 - 6 through 0x1002E6E0 and **skips
  UI 7**; the change's switch has **no right from 6**. So Host's Pick exists in the menu's text (the layout's frame item_8, the help
  25h "The host of the battle selects the stage.") but the game can't reach, save or load it.
- The text is the layout's frames: the code only picks one. Player Random keeps the label "Choose" (a new label needs a layout or msbt
  edit; the overlay names it).

### 27.3 How the room's stage is decided, and where the other rooms differ

- 0x0301B858 (called at 0x021780A8 after the character select) decides whether this PC sees the stage select; With Friends: always 1.
  The other rooms read the host record's +0x160 (0 everyone; 2 / 4 the station +0x150; 5 the host). A 0 sends the PC to the waiting
  stage (phase 7) at once; on the host 0x0217804C first stores a random own pick.
- The host's waiting stage state 5 resolves: With Friends 0x029EEECC -> 0x029E9D38 (the draw above) at 0x02FDA254; the other rooms
  0x029EEED4 -> 0x029EA444 (the chooser's +0x54 into the host record's +0x61C, its station at +0x660). The game sends the record and
  every PC builds the stage from +0x61C at state 7: the guest needs nothing.
- The battle's end 0x02FBBB40 -> 0x029E9924 (0x02FBC420): the loser is the human slot with the strictly largest result byte (the
  first on a tie), as a station through NETROOM +0x11667; With Friends stores it in the host record's +0x14F (the rules watcher sets
  MODE +0xB1C when +0x14F changes: the game's own, unchanged). Whether this runs for our rollback room battle (its battle-type gate)
  is the one thing the logs must show.

### 27.4 What 0195 does

1. The host's Rules: the row unlocked (A), loaded with 0 / 4 / 5 as Choose / Loser's Pick / Host's Pick (B), cycling Choose <-> Loser's
   Pick <-> Host's Pick (C: the game's own cases and slides where one lands right; 6 -> 7 the sound and the redraw), Host's Pick saved
   as 5 (D). The guest's row stays locked and shows the host's choice.
2. The host plans each match: Host's Pick: the host; Loser's Pick: the last loser (match 1, no result, or the loser gone: Player
   Random); Player Random: everyone. It sends the plan as 'P' (the room link; at the character select and at every change).
3. E: the chooser sees the stage select, the others go straight to the waiting stage with an overlay line ("the host (station 0) is
   choosing the stage" / "the other player (station 1) ...", every 20 s). No 'P' for this match on the guest: the game's (everyone).
4. F (the host's state 5): the chooser's pick copied into the host record as 0x029EA444 does; 0188's biome from it. The chooser gone
   or without a pick: the game's draw. Player Random with 3 - 4 picks: one player's pick, uniform, from the host's own roll.
5. G: the loser read at the battle's end (the result bytes with the game's rule, and +0x14F after the game's call, both logged); not
   reached: the host reads the result table at phase 9's end (inferred).
6. 'S' carries the mode (its rules hash too); the guest logs whether it agrees with its 'P'.
`CEMU_SMASH4_ROOM_STAGE_CHOICE=rules` (default) / `random` / `loser` / `host` / `off` (the base game's); only the host's counts.

### 27.5 Proven vs inferred

**Proven (both exes, 286 words, none at an import relocation):** the row's lock, load, change and save as above; 0x0301B858's With
Friends 1 and its 0 path; the two resolutions 0x029E9D38 / 0x029EA444; 0x029E9924's rule and its store. **Proven in the tests**
(`TestStageChoice0195`): every hook's effect in and out of the room on both PCs, 'P', F's copy and fall backs, the loser cases, 0194's
quits; without the fix 9 expectations fail. **Inferred until the run:** that G is reached in the rollback room battle (else the result
table's fall back, itself read from 0x02FBBB40's loads, not run); that frame item_8 draws "Host's Pick"; that the non-chooser's waiting
stage waits for the chooser without a timeout (0194's reading: none before agreed 0x20); that MODE +5 in the room is only the Rules
block's (the rules watcher compares the record's +0x14F / +0x155 - +0x157).

### 27.6 The field run (two PCs, F6_host.bat / F6_join.bat, the 0195 build; their step 6)

1. The host: Rules on the room's select: Stage Choice changes with left / right: Choose, Loser's Pick, Host's Pick (no other value);
   leave and come back: it keeps the choice. The guest's Rules (if it opens): the row locked, the host's value shown.
2. Loser's Pick, 3 matches, each player losing once: match 1 both pick; then only the loser sees the stage select and the other gets
   "... is choosing the stage" and waits in the waiting stage; the battle is on the loser's stage on both PCs.
3. Host's Pick: only the host picks. Choose: both pick; over several matches with different picks each wins sometimes.
4. With Loser's Pick: the chooser quits the waiting stage: back on the select it picks the stage again; the other quits: it goes past
   the stage select again.
5. Send the logs. The lines: `[sc] 0195: the room's stage choice placed (7 hooks, 286 code words ...)`; `[sc] 0195 C` / `D` at the
   Rules changes; the host's `the room's stage plan` and `'P' sent`; the guest's `'P' from the room's host`; `[sc] 0195 E: this PC
   (station N) is the chooser` / `isn't the chooser`; the host's `[sc] 0195 F: the room's stage: Loser's Pick: the chooser's pick`;
   at each battle's end `[sc] 0195 G: the battle's end: ... AGREES` or, if G isn't reached, `G wasn't reached in this battle` (say
   which). A `DIFFERS` from G or from 'S''s check is what to look at.

## 28. A profile picture instead of the Mii (patch 0196)

cemu/README.md "### 0196" has the 85 words, the hook and the tests.

### 28.1 What was asked

"please replace the mii profile picture with a small profile image a player can choose with an uploaded image in the Profile menu by
navigating or clicking on the where the mii profile box would be". Without FFL (its FFLResHigh.dat is the system title
0005001B10056000, not in Cemu's mlc; 0184's diagnosis) every Mii picture is a white square, on the Profile screen and in the room.

### 28.2 The Mii pictures as read

- **One creator for all of them:** 0x0309EBCC (r3 the manager, r4 the Mii id, r5 1000 from the wrapper 0x0309EC68, r6 the name
  object, r7 / r8 the width / height, r9 x). Saved: r26 the manager, r27 the slot, r28 1000, r29 the name, r30 the width, r25 the
  height, r31 x; LR at r1 +0x2C. The slot map 0x0309E7F8: 0x6F -> 0 (this player), < 0x64 -> id + 9 (friends), 0x70 - 0x77 -> 1 - 8
  (0x0309E81C / 0x0309E828), 0xD0 -> 0x6D. A name already registered (0x03360064) stops it (0x0309EC14). Else **0x033006B0(slot, 2, w,
  h, 0, 0, 3, 0)** at 0x0309EC38: FFL's check first (0x033F7C78 -> 0x037864E0 -> 0x03785C98, `[0x1044D348] != 0`); without FFL it
  returns 0 (0x0330074C) and makes nothing. With FFL 0x0333EDD4 makes an engine format 0x0400 render target ("MiiIcon"), clears it and
  queues FFL's draw into it. 0x0309EC3C `mr r6, r3` -> the registry 0x0335EAA0 (`[mgr]`, the name, 1000, the handle, 0): its validity
  test is "!= -1", so a 0 is registered, and the manager takes 0 as none (0x0333F4B0): the pane's own white.
- **The names and their screens** (callers walked to each scene's vtable): `my_mii_icon` (OptionViewProfileScene's init 0x021BEF20:
  0x6F, 0x200 x 0x200; bound by its first state to the lumen slot `prof_mii_rep`), `res_profile_mii` (WifiViewFriendListScene's own,
  256), `res_pid_%llu` (its rows: the friend's principal id; `res_f_code_%llu` too), `prof_mii_icon_%d` (its profile popup; the
  results' others 0x02182210), `res_chara_sel_mii_%d` -> `chara_mii_rep_%02d` (the With Friends / community character selects' name
  plates, 0x0290BC74 via 0x028BB610 / 0x028BB678; the number is the panel's +0x18 + 1), `resource_mii_profile` / `r_mii_%llu`
  (MeleeViewMatchingScene, 64: 0x0217D02C formats r5:r6), `prof_mii_icon` (MeleeViewResultScene's own, 0x021820D8 with 0x6F).
- **The name plate** 0x0290BB6C: the station index from 0x029EE94C(NETROOM, the panel) (the byte map 0x029E7D94); a remote station's
  Mii from its record +0x5C (0x029EF350); this PC's station (0x029EE8B0: index == NETROOM +0x49, 0x029EBBC0 / 0x029EBBB8) asks FFL
  itself first (0x033F7F6C at 0x0290BC18, 0x0290BC1C `cmpwi r3, 0`) and takes `no_mii_icon` without it; the slot id 0x77 - the index
  (0x0290BC40 `subfic`), so the creator's slot is 8 - the index. The station table NETROOM +0x60: 4 entries of 0x14 (+0 the station
  id, +4 the principal id (0x029EBC48), +0xC in use).
- **The FFL-free texture API** (WifiViewShare*: 0x022AA674 makes such textures, 0x022AC730 - 0x022AC7DC writes 32-bit texels row by
  row): 0x03301BB0(kind, w, h, cpu flag, triple, x) -> 0x0333F094 (0 when `[0x10423B18]` is null; -1 failed; the kind table
  0x1019272C: 0x0420 / 0x0320 / **0x0400**); 0x03301C48 -> 0x0333F668 (the record 0x0333F644: `[[mgr] + h * 0x68 + 0x1C]`, h < 0x800;
  `[[rec]+0x2C](rec)` the object; the pitch its +0x48); 0x03301C7C -> 0x0333F714 (the tile mode at the object +0x3C: 1 / 0x10 the
  image itself, else GX2AllocateTilingApertureEx through the manager's one scratch slot); 0x03301CB0 -> 0x0333F8D0
  (GX2FreeTilingAperture, GX2Invalidate(0x40, the image)); 0x0330087C the free. The surface is the object +0xC (format +0x14, the image
  +0x24, its size +0x20, the tile mode +0x30, the pitch +0x3C).
- **The Profile screen's A** returns the position before 0184's H2 (0x021C15AC - 0x021C15D0); state 3's 0x021C3354 calls the handler,
  `or. r30, r3, r3`, `bgt 0x21c33f8` (+0x174 = 0, +0x168 = the selection; 1 the icon list, else the keyboard path); 0x021C3420 -
  0x021C346C hide the node `comment_mc.popup_drc_use1_mc` with 0 (nothing shows it again); H3 0x021C34F0, the set-up 0x021C34F4, the
  start 0x021C34F8 - 0x021C3500, then 0x021C3504 - 0x021C352C (`li r4, 2`, `stw r30, 0(r31)` with r31 = the scene +0x168 from
  0x021C30F4, the string dtors, `b 0x21c37e0`), and 0x021C37E0 plays +0x164 and clears it the same frame.
- **The box's place:** screenshot 121 (the game image 1270 x 714): the white box x 96 - 303, y 151 - 359 (0.0756 - 0.2394, 0.2115 -
  0.5042); the oval's touch area begins at x 0.27.

### 28.3 What 0196 does

1. **C1 0x0309EC34** (`mr r3, r27`; the next word `bl 0x33006b0`): for a name with a picture, 0x03301BB0(2, S, S, 1, 0, 0) (S = the
   size asked, 256 at most), the object read through the record's virtual +0x2C, the surface checked (GX2 0x1A / 0x41A, S x S, aa 0,
   the pitch call = the surface's pitch >= S), the rows written R G B A between the lock and the unlock (the component selection at
   the object +0x90 applied only when its four bytes are selectors), r3 = the handle, IP 0x0309EC3C. Refused: freed (0x0330087C) and
   the base game's path; not a name 0196 answers: the displaced instruction and IP 0x0309EC38. Everything logged (the first 3 of each
   name; a scene's tally at the next scene).
2. **Whose:** this PC's names (`my_mii_icon` with a placeholder until one is chosen); `res_pid_<n>` / `r_mii_<n>` by the id (this PC's
   made-up id, the other PC's from its hello); `res_chara_sel_mii_<n>` / `prof_mii_icon_<n>` by the slot r27 (8 - the station index;
   NETROOM +0x49 this PC; an entry in use with the other PC's id the other PC).
3. **The box:** 0184's H2 gets the position 8 (Left from 7 or 1; Right back; Down to 1; the game's cursor hidden, Cemu's red frame);
   H3 bails for the selection 8 (r30 = 0, IP 0x021C3504: no keyboard task, +0x168 = 0) and asks for the picker; the touch: a press in
   the box's area moves the cursor there, its release asks for the picker (sound 3, no selection). The dialog's moves are swallowed.
4. **The picker** on the UI thread (CallAfter; MainWindow's timer polls too): Choose / Remove / Cancel, a file dialog, wxImage, the
   centre square at 256 x 256, opaque, `smash4_profile_icon.png` written atomically in Cemu's settings folder. The Profile screen's
   texture is rewritten at H2's next run.
5. **The other PC:** the hello's 0x96 tail (hash, size, held); 'I' chunks (1100 bytes + an 18-byte head) of the 64 x 64 PNG, paced,
   rounds until 'i' (the hash), never in a room battle; the receiver's checks, its memory copy and cache file by hash.

### 28.4 Proven vs inferred

**Proven (both exes, 85 words, none at a relocation):** the creator and its FFL path, the slot map, the registry, the names' callers,
the name plate's station index / own test / FFL gate / slot id, the API and its record / object / surface reads, the Profile screen's
A path and the words H3's bail lands on. **Proven in the tests** (`TestProfileIcon0196`): C1's three outcomes and its writes, the
mapping, the live update, the cursor and touch, the chunks with loss and reordering, the hello, the link; without the fix 4
expectations fail. **Inferred until the run:** the GX2 format of the kind 2 texture (logged; refused when not 32-bit); that the pane
scales the 256 texture to its 512 box; that Cemu re-uploads the texture after the unlock's GX2Invalidate (the live update); that the
component selection sits at the object +0x90 (used only when valid; identity otherwise); which of the room's screens reach the
creator for the other PC's player (its plate's Mii from the station record; the friend list's row id the made-up pid); the results'
`prof_mii_icon_<n>` slot domain; the dialog over Cemu's borderless fullscreen.

### 28.5 The field run (two PCs, F6_host.bat / F6_join.bat, the 0196 build; their step 7)

1. Online > Internet Options > Profile: from the name, Left: the red frame round the white box; Right back; Down to the icon. A on
   the box (or a tap): the dialog; Cancel: nothing changes. Choose a picture: the box shows it at once (`[pi] 0196: the Profile
   screen's picture updated at once`). Leave and come back: it is still there (`C1 "my_mii_icon" ... ANSWERED with this PC's picture`).
2. Remove the picture: the placeholder at once.
3. Both PCs with a picture, in a room: `this PC's profile picture ... to the other PC`, `the other PC has this PC's profile picture`,
   `the other PC's profile picture ... came`. Where does the other player's picture show (the character select's plate, the friend
   list, the results)? Where does a white square / empty plate stay? The log's `C1 "<name>" ... not answered (...)` lines and
   `the scene X: NO Mii picture reached the creator` lines say why.
4. Restart one Cemu and reconnect: the picture again (from the cache: `taken from the cache`).
5. Send the logs. A `REFUSED: the texture isn't 32 bits a texel` line (with its format) is the first thing to look at.

## 29. The room battle's players the same on both PCs (patch 0197)

### 29.1 What was asked

Kit 0196's field run: the first room battle on the rollback session was refused by 0147's match check at battle frame 1 ("This
match isn't synced"), and each PC played it locally. The descriptors differed in `players` (PLAYERINFO +3 / +0xC: the host
`P1:0/0,P2:1/1`, the guest `P1:1/1,P2:0/0`) and in `controls` for P1 (the host's player's name tag 0x21 with its own layout on the
host, 0x78 the default on the guest), and with them in the fighter entries' checksums. Make both PCs build the same players (the
host's numbers / colours, the name tags' controls carried as F2 does), as close to the base game's With Friends as possible.

### 29.2 The players as read

- **Built once, in phase 7.** (Wrong, 0198: online this build covers this console's own slot only; see 30.) The friend
  sequence's vt+0xCC (phase 7, 0x02176380: the waiting stage's practice) calls
  `0x03015844(this PC's slot, 0x62, 1)` at 0x021763B8. Its loop over the eight slots fills a PSEL at r1 + 0x1C (0x0301491C: +0x98
  the number from MENUSAVE +0x490 [D slot +0x21] at 0x03014A14, +0x121 the controls id from the pad entry's byte 1 at 0x030149F8,
  +0x5C the name text) and the pad at +0x9C (0x03015954), then builds PLAYERINFO[slot] (0x10472888 + slot x 0x3A0) with
  `bl 0x03012D34` at **0x03015958**: +3 the number (0x03012E14), +0xC the colour 0x028E208C(the rules, .., the number) (in a
  free-for-all the number itself), +0x26 the controls id (0x03012E84) and +0x30 - +0x36 from it (0x028E213C), +0x2E from the rules
  (0x028E20C0: the same on both), +0xE8 the name (+0x5C's text, else "P<number + 1>", 0x03013164 - 0x030131B0). Phase 9's set-up
  (0x02176590, the real battle) doesn't build it again.
- **Each console numbers its own player first.** MENUSAVE +0x490 comes from 0x02868E0C: in a room (net types other than 0x1B / 0x1F /
  0x18) this console's own player's slot (0x02868F44 `bl 0x029094E8`: NETROOM +0x49's station, its slot from NETROOM +0x1166F +
  station x 2 while NETROOM +0x11B14 is set) gets 0 at 0x02868F6C, the other slots 1, 2, .. in slot order (0x02868F74 - 0x02868F9C).
  So the base game's two consoles don't agree: each draws its own player as P1 (red, the left HUD panel). It isn't "by station
  order, host first". The two games then simulate different battles, which a rollback session can't play.
- **The controls are each console's own.** The pad entry's id is the name tag this console's player chose; the other console's
  player has 0x78 there. 0x030195F8 installs the record for (id, pad) at the battle start, as in F2's battles (0149 / 0150).

### 29.3 What 0197 does

- **H1 0x03015958** (`bl 0x3012d34`, the same in both exes; acting only when 0x03015844's saved LR [r1 + 0x17C] is 0x021763BC):
  every slot's PSEL +0x98 gets **the host's numbering** (the room host's slot, NETROOM +0x48's station, 0, the others 1, 2, .. in
  slot order), so both PCs build the host's PLAYERINFO: the host P1 (red), the guest P2 (blue) on both screens, the colours, the
  HUD and the "P1" / "P2" names following. Every human's +0x121 becomes 0x78 (both PCs derive the same bytes, as 0149), and this PC's
  own player's controls go into a 0150 N block (its id, the record for its id and pad, its name), armed for its slot and sent as
  **'C'** on the room link: [0] 'C', [1] the version 1, [2] the sender's count, then the 0x60 bytes; the hash is checked on receipt.
- **The arming:** at phase 9's enter (0189's M1) and at the battle start's input copy (0192's P1) both records are armed, and **0150's
  hook 0x030B97A0** (placed by 0197 when F2 didn't place it) installs each for its slot at 0x030195F8's install. The other PC's name
  tag's text, when it has one, goes into its PLAYERINFO +0xE8, so both PCs draw the name. 'C' is sent again there if it wasn't.
- **0196's gaps:** `res_waiting_mii_<n>` (the waiting stage's plates: the slot 8 - n) and `prof_mii_icon_<n>` (the results / profile
  popup: the station n) are answered; a player without a picture gets the placeholder everywhere (the guest's Create Room box
  `res_profile_mii` among them), so no white squares stay.
- `CEMU_SMASH4_ROOM_PLAYERS=game`: nothing placed (the base game's own numbering; the room battle is then refused at its first
  frame). The hello 0101-0197. cemu/README.md's 0197 section has the tests.

### 29.4 Proven vs inferred

**Proven (both exes, 52 words, none at a relocation):** phase 7's build and its saved LR, the PSEL offsets, 0x03012D34's reads, the
numbering at 0x02868E0C, the slot map, 0150's install path. **Proven in the tests** (`TestRoomPlayers0197`): with the fix the two PCs'
`players` and `controls` are the same and Compare refuses nothing; without it (`game`) they differ as in the field run. **Inferred
until the run:** that the numbers and the controls were all that differed in `g.e0` / `g.e1`; that the fighter entries and the HUD
come from PLAYERINFO after H1 and the names after M1; that 0150's gate sees the room's install (and the practice's); that
`prof_mii_icon_<n>`'s n is the station. The guest seeing itself as P2 differs from the base game on purpose; two players on one
console aren't handled (a WARNING).

### 29.5 The field run (two PCs, F6_host.bat / F6_join.bat, the 0197 build; their step 4)

1. Make the room, both PCs choose fighters; one PC with a name tag that has its own controls. In the waiting stage's practice: the
   host red P1 and the guest blue P2 on **both** screens (`[rm] 0197 ... the host's numbering`).
2. Start the battle: no "This match isn't synced". `[rm] 0197 +x: the room match K's players at phase 9's enter (M1)` / `at the
   battle start's input copy (P1)` with no WARNING; 0150's `installed` lines for both slots.
3. The name-tag player's controls work on both PCs (its layout), and its name shows on both.
4. The waiting stage's plates and the results show the pictures, or the placeholder: no white square (the guest's Create Room box
   too).
5. Send the logs. A `0197 ... WARNING` line, or 0147's refusal text, is the first thing to look at.

## 30. The numbers where the room battle's PLAYERINFO is built (patch 0198)

### 30.1 What was asked

Kit 0197's field run: the controls agreed (0149's P1 2110ea3c and P2 e7e8d18c on both PCs, 'C' both ways), but the room battle was
refused again at its first frame for the numbers / colours alone: on the guest "here P1:1/1,P2:0/0, there P1:0/0,P2:1/1". The results
screen also showed each console's own player as P1. Find every writer of PLAYERINFO +3 / +0xC between the waiting stage and battle
frame 1, give both PCs the host's numbers at the last point before the battle reads them, keep 0197's controls part, and log each
slot's number and its writer right before battle frame 1.

### 30.2 The writers as read

- **The guest's H1 saw one slot.** Online, 0x03015844's loop builds a slot only when 0x02909B18(slot) holds (0x030158F4 - 0x0301590C)
  and clears the others (0x030132B4 at 0x03015968). The waiting stage's practice has this console's player alone, so H1 changed P2 0 ->
  1 and never saw P1.
- **The battle's PLAYERINFO comes later**, from another caller of 0x03012D34, between the practice (+69.0 s in the guest's log) and
  phase 9's enter (+77.1 s: M1 read P1 1, P2 0, own-first again). Its number has the same source as every PSEL: 0x0301491C stores
  0x02909BB4(slot) at 0x03014A14, and that is MENUSAVE +0x490 [D slot +0x21] (0x02909C00 - 0x02909C14), the table 0x02868E0C fills with
  this console's own player first. The host's log shows the same build: M1 had to set P1's controls id 0x21 to 0x78 in PLAYERINFO
  +0x26 (0197's fallback), with +0x30 - +0x36 derived from 0x21.
- **The builder reads the number once.** 0x03012D34 (r27 the slot, r30 the PSEL, the caller's return at r1 + 0x54) reads it at
  0x03012E0C (`lwz r12, 0x98(r30)`). +3 is stored from it at 0x03012E14 and the colour from its byte +0x9B (0x03012E70 -> 0x028E208C ->
  0x03012EA0). The game's "P<n>" name comes from +3 (0x0301318C), and the controls id +0x121 is read after it (0x03012E80, 0x03012EC8).
- **Other stores to +3.** A scan of every store to +3 within 60 instructions of a `mulli 0x3a0` found these besides 0x03012E14:
  0x021D1994, 0x026B671C, 0x0282A0E4, 0x02834054, 0x0285B3B0, 0x0285D294, 0x02FD35F4, 0x02FE3B38, 0x02FE4318 and 0x02FFDF9C. They are
  menu and special-mode set-ups (a CPU entry, other 0x24CC-stride arrays); none was seen on the room's path. The run's watch line would
  name one.
- **After the results.** 0x0222E32C rebuilds PLAYERINFO from the fighters through 0x0301491C / 0x03012D34. Then 0x0222E4E0 writes
  MENUSAVE +0x4AC [PLAYERINFO +3] = PLAYERINFO +9 (0x0222E628 - 0x0222E638): the pad each place's local panel is bound to when the
  select is made (0166). Numbered the host's way, the guest's place 0 would get the host's player's stand-in pad 3, and its select panel
  would be dead.

### 30.3 What 0198 does

- **H2 0x03012E0C**, in phases 7 - 9 (the waiting stage, the all-ready gate, the battle and its results). Every build's PSEL number
  becomes the host's (the room host's slot 0, the others in slot order) before it is read, so the practice, the battle's own build and
  the results' build all number the host's player P1 on both PCs, with the colours and "P<n>" following. A human's controls id is set
  to 0x78 in the same build. This PC's 'C' block is made there if H1 didn't run. H1 keeps only the 'C' block and the ids. The room's
  select is left as the game builds it.
- **The late check** at M1 (PLAYERINFO complete, MeleeScene not made) and at the input copy. An entry not numbered the host's way is
  written (+3, the colour when it equals the number, the game's "P<n>"), with its last writer in the log.
  `CEMU_SMASH4_ROOM_PLAYERS_LATE=check` logs it without writing.
- **H3 0x0222E638.** On the guest each entry's pad goes to the place this console's own numbering gives it, so its own panel keeps its
  own controller back in the select.
- **The watch** (each frame in phases 7 - 9): an entry's +2 / +3 / +0xC change is logged with its writer. **The line right before
  battle frame 1** gives each slot's number / colour and its last writer.

### 30.4 Proven vs inferred

**Proven (both exes, 49 more words, none at a relocation):** the practice's one-slot build, the number's source and its single read in
0x03012D34, the places' write after the results.

**Proven in the tests:** with the battle's own build after the practice (the field run's order), both PCs' descriptors are the same.
0197's behaviour gives back the field run's refusal. A writer after the build is named and fixed at M1. H3 keeps the guest's place 0.

**Inferred until the run:**
- that the room battle's builder is a 0x03012D34 caller in phases 7 - 9;
- that the results and the HUD read PLAYERINFO +3 (the results should now show the host as P1 on both);
- that 0x0222E4E0 runs after a room battle;
- that nothing in phases 7 - 9 needs this console's own player to be number 0.

### 30.5 The field run (two PCs, F6_host.bat / F6_join.bat, the 0198 build; their step 4)

1. Make the room, both pick fighters (one with a name tag that has its own controls). In the waiting stage the guest is P2 (blue) on
   both screens: `[rm] 0198 ... H2 (0x03012E0C ...): P2 (this PC's own player): the number 0 -> 1` on the guest.
2. Start the battle: no "This match isn't synced". On the guest look for `H2 ... phase 7` or `phase 8` lines for P1 and P2 (the
   battle's own build, its caller named). Then `the room match K's players right before battle frame 1`: P1 0 / P2 1 with their writers,
   and no WARNING.
3. If a `NOT 0x03012D34 (another writer ...)` line or a late-check WARNING shows, send it: it names when the other writer ran.
4. The results: the host P1 on both screens. Back in the room's select the guest's controller still moves the guest's panel (`H3 ...`
   lines on the guest).
5. Send both logs.

## 31. The room battle's fighter entries, the friend heart, the plate's spare picture (patch 0199)

### 31.1 What was asked

Kit 0198's field run: the numbers, the colours, the controls and the results agreed, but the room battle was still refused at its
first frame. Only "g", "g.e0" and "g.e1" differed: the checksum's fighter entries, each FighterEntry's match record +0x80 - +0x9EC.
The fighters "g.f0" / "g.f1" were the same. Find what differs, with the offsets and both values in the refusal and the log, and make
the words the same at the latest safe point (or leave a word out of the hash only if it provably can't matter), so the first room
battle runs. Compare with F2's path. Also:
- make the room select host-first if that is safe with the pads, else say why not;
- answer the host's white square for the guest's plate with 0196's placeholder;
- (the user) take the friend heart off the lobby's name plates, and check the other screens of the room's flow.

### 31.2 As read

- **The record's inputs.** 0x02FE3F18 builds the fighters' set-up from PLAYERINFO. 0x0301491C / 0x03012D34 build PLAYERINFO from the
  room's synced records (NETROOM +0x2E00, slot x 0x80, the rules at +0x458) and from this console's own data:
  - MODE +0x12's nine Special Smash bytes (PSEL +0x8E, 0x03014A24 - 0x03014A34; applied by 0x02FFDAC8 at 0x030130AC: stamina,
    size, the bits at +0x28);
  - MODE's +0x127 (0x03014B1C);
  - the customs flag PSEL +0x76 (0x03012270, else 0x03012BE0);
  - the pad entries' +0x9C / +0x121.

  The battle then keeps its tallies in the record. Kit 0198's logs have no per-word data, so which of these (or something else)
  differed isn't known.
- **F2's path.** F2's run 90 dump: +0x80 ffffffff, +0x88 0x608, +0x9C the number, the floats 1.0 at +0x554 - +0x65C, +0x690 / +0x6A0
  the facing, +0x694 the x position, +0x6C0 00ff0101 / 01ff0101. F2's runs 95 / 97 had the pads the other way round and passed, so the
  pad isn't it. In F2 both players are local on both PCs, which a room battle isn't: anything the set-up marks per console ("this
  console's player") differs by design in a room and not in F2.
- **The friend heart** is the `friend_mc` pane of the online select's name plate. 0x028BC9C0's event 2 hides it (0x028BCA5C), asks the
  friend list (0x0338D130, 0x03386074) about the station's principal id (0x029EE94C / 0x029EEA1C) and shows it with the answer at
  0x028BCAA8 `mr r4, r30` / 0x028BCAB0 `bl 0x3268704`. Its init hides it too (0x028BC69C). The other screens of the room's flow:
  - the waiting stage's plates (`res_waiting_mii_%d`) and the results' panels (`prof_mii_icon_%d`) have no friend pane in their
    layouts;
  - for the room list / matching, the only friend pane found is the matching scene's `icon_friend` (0x0217DB64), shown from
    0x029DFD90, which always returns 0 (so it never shows);
  - an `inf_plycursor_heart` reference (0x0287FA80) turned out not to be this heart.
- **The white square.** 0x0333F094 returns -1 (0x0333F180) when its handle table has no free entry: 0x7FF entries (0x0333F11C) from
  [[0x10423B18]] +0x34020, -1 free (0x0333F134). The host's first room select got -1 for `res_chara_sel_mii_2`. The guest got 0x416
  there, and the host's second select 0x417, so the host's table was full at that moment.
- **Host-first numbering in the room select isn't safe.** Local panel i is bound to place i's pad (0x0289E98C, 0x0289EA78 /
  0x0289EA80, 0x0289EBB8, 0x0289EBF4; the join scan 0x0289F0E4 against the local panel count). The own-first numbering (0x02868E0C,
  the own slot 0 at 0x02868F6C) puts the local panel in place 0. Host-first on the guest would bind its local panel to the host's
  place: the guest's controller would drive the host's panel. It stays own-first. 0198 gives the host's numbering from the waiting
  stage on, and H3 keeps the places' pads after the results.

### 31.3 What 0199 does

- **The descriptor's words** (`~g.e<i>.w`, `~pi.P<n>` with the texts zeroed, `~pi.P<n>.t` their hash): a refusal names every word
  that differs, with both values. They are information only, never refused on their own.
- **E1, the entries' take** at the agreement: the battle's first frame, F0 saved, before the first step, a room battle only. When
  only the records differ (`TakeableDiff`), both sides compute the same targets and write their own records: memory, F0's copy and the
  shadow.
  - A word swapped between two entries (a per-console mark) gets this PC's own player's value in both entries: the same value on both
    PCs, every player "local" as in F2.
  - Any other word gets the host's value. From a `done` descriptor, its words are taken.
  - The take fails at more than 96 words, with a list missing or this PC's own slot unknown, and the match is then refused with the
    words named.
  - `CEMU_SMASH4_ROOM_ENTRIES_TAKE` = first / off.
- **F1 0x028BCAA8** `mr r4, r30` -> r4 = 0: the pane is kept hidden. This changes the display only, not the friend data.
  `CEMU_SMASH4_ROOM_FRIEND_HEART` = hide / show.
- **C1's spare**: one 256 x 256 texture made after an answer while the table has room, used when a make gets -1. Before it is used,
  C1 checks that its entry is still in use, its object and image are the same, and its surface. If any check fails it is forgotten
  and never written.

### 31.4 Proven vs inferred

**Proven (both exes, 28 more words, none at a relocation):** the plate update's friend pane and its one visibility call from the
friend list's answer, the texture table's -1, and the room select's panel / place binding.

**Proven in the tests:**
- two PCs whose records differ in a swapped word and a host-only word agree after the take, either way round and from a `done`;
- 0198's behaviour refuses them and names no word;
- F1 hides the heart;
- the spare answers the full table's make.

**Inferred until the run:**
- which words kit 0198's entries differed in;
- that they are of the two kinds the take settles. A word with a local meaning taken from the host (input routing, the HUD) would show
  in the battle;
- that the first room battle then runs;
- that the full table was momentary.

### 31.5 The field run

1. Both PCs: F6 bats, the 0199 build. Create the room, join, pick, Ready.
2. The room's character select: no heart on the other player's plate (`[rm] 0199: F1 placed ...`, `F1 (0x028BCAA8): ... kept hidden`
   lines). The host sees the guest's picture or the placeholder; a `0199: the texture ... the spare made earlier used` line shows when
   the table was full.
3. The first battle starts on both. The log's `[rm] 0199 +..: E1, the room match k's fighter entries ...` line names every word
   written (or "the records agree"). If it is refused, the refusal names the words: send both logs.
4. Send both logs.

## 32. A refused room battle ends on both PCs; E1's entries as the checksum's; a clean shutdown (patch 0200)

### 32.1 What was asked

Kit 0199's field run (two PCs, a room battle from the lobby): the first room battle was refused, then both PCs hung, and the guest's
Cemu reported a crash when it was closed. Three items:
1. E1 should look at the entries exactly as the checksum builds its "g.e<i>" keys (empty slots skipped) and fail only for an entry
   that differs. Say whether any per-word "g.e<i>: here .., there .." line is in either log.
2. A refused match must never hang: it ends cleanly on both PCs within a couple of seconds, the way the base game handles a failed
   online match (its own way back, or its own communication error), with the refusal's reason kept in the log. No input delay or
   buffering.
3. (Lower priority) Find why closing the guest's Cemu from that state faulted, and make the shutdown clean if the fix is small and safe.

### 32.2 As read

- **The logs.** The host: "E1, the room match 0's fighter entries NOT taken at the battle's first frame: FighterEntry 2 isn't mapped
  (the match is refused)". The guest: "... NOT taken ...: the other PC's take failed". Then both: "waiting for the other side ...: the
  hello agreed, its hello agreed; the match not answered, its match not yet", every 5 s. Neither PC refused. At +195.7 the guest's
  room link dropped (8 s without the host), 0190 aborted its session, and the game's own leave ran inside the battle: the station
  left, 0x029EB730(-0x3EB, 2), popup 3 at once, TaskCleanup, TerminateStart, Logout. Then the user closed it:
  - thread A read guest 0x102F79E0 (lib::net's object), from a std::thread's entry;
  - thread B read through a null host pointer;
  - then abort();
  - log.txt: no PPC instance, no PPC thread active (the title already torn down).

  **No per-word "g.e<i>: here .., there .." line is in either log**: E1 failed before it compared, and the agreement never refused,
  so nothing printed the words. That E1 passed its "any entry differs" test shows that at least one g.e<i> hash differed.
- **E1's slots.** FighterManager +0x18 is the slots' count (8 in a 1v1), the entries at +0x24 + 4 i, a null for an empty slot.
  GFrame skips a slot that isn't a mapped FighterEntry; 0199's RcEtTake failed on it.
- **The hold.** 0199's Link held the other side's descriptor while either said "~rules.take=will" or "~entries.take=will". A guest's
  "~rules.take" is "will" until it takes the host's rules (0177), which happens only when they differ. With the rules the same, that
  "will" stays, so both PCs held each other's descriptor and the agreement waited for its 600 s barrier. A two-Link harness with the
  field's descriptors gave back the same "match not answered, its match not yet" on both sides. A successful E1 take would have hung
  the same way (the held descriptors never compared again).
- **The game's own end for a room battle that can't start.** The battle start 0x02FF2868 tests the room's state (0x02FF28C4 `bl
  0x29ef648`, `cmpwi r3, 4`, `bne 0x2ff2b30`). The states 5 / 6 (or 0x029EB79C's 0) call NETROOM's network error at 0x02FF2B50 -
  0x02FF2B60: r3 NETROOM, r4 -0x3EB, r5 3, r6 0, `bl 0x29eb730`. 0x029EB730 loads the error manager [0x103408F4], r7 = 9, and
  branches to 0x029CEA34. The same in cross_f v288 and be400445, none at an import relocation.
- **The shutdown.** The room link's pump thread (`RbFp7ThreadStart`) and 0186's even clock (`NcThreadMain`) are detached threads
  that run until Cemu exits. `CafeSystem::ShutdownTitle` ends the scheduler, stops Latte, resets GX2, unloads the RPLs and unmaps the
  title's memory; neither thread is told. The pump reads guest memory every 2 - 10 ms (0x102F79E0 through `RbFp7FriendOf`, the save
  through `RbFp185OwnProfileLocked`): thread A. Its guard (`memory_isAddressRangeAccessible`, then the read) is a race with the unmap.
  The clock calls `LatteTiming_signalVsync`, which writes GX2's shared area and signals its events: thread B, by its timing (inferred).

### 32.3 What 0200 does

- **GEntries** is the one enumeration of the FighterEntries, used by the checksum, the descriptor's words and E1. E1 walks the "g.e<i>"
  keys:
  - a slot empty on both PCs is skipped;
  - an entry on one PC only fails, named;
  - an equal entry is left alone;
  - a differing one must be mapped and have the other PC's words.
- **The hold** (`Smash4Net::TakeHeldWhy`) lasts only while a take still to come can settle what differs (the entries with a side's
  `~entries.take=will`, the rules with a side's `~rules.take=will`), and `TAKE_HOLD_MS` (2 s) at most. A failed take on either side
  ends it at once. When the 2 s run out, `Link::Pump` compares the held descriptor again and the refusal says what was waited for. The
  netplay hello is 0101-0200.
- **R1**: a marked room battle refused before its session started calls the game's own network error, 0x029EB730(NETROOM, -0x3EB,
  3, 0), at the next `RbFp7Frame` (after lib::net's copy, where 0183 / 0192's leave calls are made). Each PC does it, as each refuses.
  The game shows its communication error and leaves the room. The refusal's reason stays in the log and in the notice ("This match
  isn't synced: ... The room closes (the game's communication error): make the room again.").
  - Not for a session ended by 0190's Abort (the other PC left; or Cemu closing): 0190 / 0192 have that.
  - The 16 words are checked first.
  - `CEMU_SMASH4_ROOM_REFUSED` = error (the default) / local (0177's: each PC plays alone).
- **The shutdown**: `Smash4Probe::OnTitleShutdown`, first in `CafeSystem::ShutdownTitle`, sets a flag:
  - the pump returns and the room-link reads give 0;
  - the clock's fire does nothing;
  - the watchdog skips.

  A pump or fire in flight finishes first (their locks), and an active session is asked to end (an Agree() loop returns). The next
  title's `Install` clears the flag.

### 32.4 Proven vs inferred

**Proven (both exes):** the battle start's failure path and its call, 0x029EB730's body, the words R1 checks.

**Proven in the tests (TestRefused0200):**
- E1 on the field's 1v1 (8 slots, entries 0 / 1) and with slot 0 empty;
- an entry on one PC only;
- two Links through `RbNetTake`: agreed when both take, both refused within a second after a failed take, held 2 s then refused when
  a take never comes;
- R1's call, once, with the registers kept;
- the shutdown's guards;
- 0199's behaviour fails 4 of them (the field's failure and its hang).

**Inferred until the run:**
- which words differ in the room battle's entries (the next run's E1 line or refusal names them), and that E1's take settles them;
- that 0x029EB730(-0x3EB, 3) called from the battle's first frames shows the error and leaves the room on both PCs (proven in the field
  for -0x3EB, 2 from 0183's leave);
- that closing Cemu after this no longer faults; that thread B was the even clock.

### 32.5 The field run

1. Both PCs: F6 bats, the 0200 build. Create the room, join, pick, Ready.
2. The first battle: either it starts on both (an `[rm] 0199 +..: E1 ...` line names the words written), or within about 2 s both
   PCs show the game's communication error and leave the room. The log then has a `refused: ...` line naming the words, an
   `[rm] 0200 +..: R1: NETROOM's network error 0x029EB730(-0x3EB, 3) called` line, and the popup / TaskCleanup lines after it.
3. Close Cemu on one PC (from the menu or the error): the log's last lines have `[rm] 0200: the title is shutting down ...` and no
   CRASH REPORT.
4. Send both logs.

## 33. The room battle's start at the same frame on both PCs; the stage's trace; the start state compared (patch 0201)

### 33.1 What was asked

Kit 0200's field run: the first room battle started on rollback (E1 and the hold worked) and desynced in its first frames. Four items:
1. Find the root cause from the code as far as it can be proven, fix it at the root, and say what is proven and what is inferred.
   The coordinator's two notes from the PCs' files:
   - the host's world_stepped is 1 at frame 1, 0 on 2 - 12, 1 at 13, every G field the same on 1 - 12, only rng and ground changing
     at 13;
   - the guest's is 1 at frames 0 and 1, 0 on 2 - 13, 1 at 14, its total at 14 the host's at 13.

   So: find the gate around 0x02BF2544's caller that holds the world for those frames, and make it agree on both PCs, preferably by
   removing the timing dependency rather than copying the host's state afterwards. Check whether frame 1's step is the same kind of
   gate. No input delay.
2. A safety net at the agreement: compare more of the start state (the players' records 0x10475A18 + id * 0x24CC, the stage's
   objects, ideally the snapshot in blocks), log each difference with its owner, and take the host's value where proven (E1's swap
   rule), behind a `CEMU_SMASH4_ROOM_*` setting with a safe default. The one-time cost small and stated.
3. A trace of the stage objects' decision (obj +0x4C, +0x5C, +0x60, +0x64 and the record at 0x0253A0DC's entry) for the first
   battle frames of each session.
4. The F6 bats collect the checksums, dumps, rollback diffs, the replay and the result, as F4's do.

### 33.2 As read

- **The wait** (cross_f v288 and be400445, every word the same, none at an import relocation). The battle sequence's state 0x6C
  (0x02FB0E94) calls vt+0x184 = 0x02FF2800: online (0x02FFA61C), 0x029EF5D8(NETROOM, 1, 1, 10) at 0x02FF2854 starts the room's sync
  (0x90 / 0x91). State 0x6D (0x02FB0EE4) calls vt+0x18C = 0x02FF2868 each frame (0x02FB0EF4 - 0x02FB0F08) and moves on at 1.
  0x02FF2868 returns 1 only when 0x029EF648 (the room's sync state) is 4 (0x02FF28C4 - 0x02FF28CC): its ready path 0x02FF28D0 calls
  0x029EF688(NETROOM, 1) and 0x029EF0F0 (0x02FF28E0, the 0x9A sent). Otherwise it returns 0 from 0x02FF2B7C (or 0200's error for the
  states 5 / 6).
- **The world.** 0x02BF2544 (the world's step) is called at 0x02FF4F4C in the sequence's frame function 0x02FF4DF8, behind
  0x02FEFDD0(8); the stage's update 0x03164B80 at 0x02FF4EDC behind 0x02FEFDD0(3). Nothing steps while the sequence waits in 0x6D:
  the totals are the same on frames 1 - 12.
- **The order in the logs.** The host: the guest's 0x90 (seq 33, the last byte 4) arrived, then the 0x9A from the ready path (the chain
  0x029E95F0 < 0x02FF28E0 < 0x02FB0F04), then the world's step at 13. The guest: the host's 0x91 (seq 79, the last byte 4), then the
  0x9A from 0x02FF28E0, then the step at 14.
- **Frame 1.** The det session starts at the battle's first step by construction, and both PCs' totals agree at frames 0 and 1
  (576e732f..., ce13c2b9...): no gate there.
- **The stage's spectators** (Town and City). The base vtable 0x1006B288 (the constructor 0x025390B4: 0x88 bytes, the vtable at +0x84;
  +0x4C 0, +0x5C the sentinel [0x102FBAD4], +0x60 / +0x64 0, +0x44 0, +0x80 1). The update 0x02539450 (vt+0x14) runs vt+0x2C,
  0x02539920: the timer +0x4C less f1, clamped at 0; on +0x80 and state +0x44: 0 -> 1, 1 the motion (vt+0x6C) then 2 or 3, 2 the
  target check vt+0x3C, 0x0253A0DC. That reads the target's record (0x0300134C: 0x10470D00 + 0x4D18 = 0x10475A18, + id (+0x5C) *
  0x24CC): its +0x40 against +0x60, +0x44 + u16 +0x48 against +0x64, then decides (0x02539C08) or shuffles (0x02539F84). A player's id
  is PLAYERINFO +4 (0x02E49E54, `lbz r31, 4(r11)`, `mulli r0, r31, 0x24cc`).

### 33.3 What 0201 does

- **G1 0x02FF28D0** holds a marked room battle's start (on the rollback session, host / join) until session frame
  `CEMU_SMASH4_ROOM_START_GATE` (60; 2 - 200, or game: not placed). It returns 0 through 0x02FF2B7C while holding, and opens at that
  frame on both PCs. A re-run uses the live decision. A room that comes up after the frame opens late, with a warning. The frame is in
  the descriptor ("room.gate", compared). For that session 0145's control frame and RB_FROM move by the frame less 4 (221 -> 277,
  232 -> 288), so the countdown keeps F4's timing; they are put back at the next session.
- **T1 0x02539920 / 0x0253A0DC** (`CEMU_SMASH4_ROOM_STAGE_TRACE` = on / off): from the session's start to 40 frames past the gate, a
  line each time a spectator's state, target, +0x60, +0x64 or +0x80 change (with its timer and the step), and at each target check
  (the record's +0x40, +0x44, +0x48); 300 lines at most. The objects are noted for S1.
- **S1** (`Config::startTake`, after the descriptors agree, before GekkoNet's start; `CEMU_SMASH4_ROOM_START_TAKE` = first / check /
  off). The descriptor gains `~s1.rec.P<n>` (each record's 0x200-byte pieces hashed), `~s1.recw.P<n>` (+0x40 - +0x4B), `~s1.st<i>`
  (each object's +0x40 - +0x83) and `~s1.blk` (the store's regions in 1 / 16 MiB blocks, about 75 hashes), all information. Each
  difference is logged with its owner. With first, the records' +0x40 / +0x44 / +0x48's half and the objects' words are written: the
  host's, or this PC's own player's in both for a word swapped between two players (E1's rule), through `RbRfPoke`. The cost: one
  hashing pass at the agreement (about 65 ms for the field's 780 MB, measured here) and about 2 KB of descriptor.
- **The F6 bats** rename and zip `smash4_checksums.log`, `smash4_dump_*.bin`, `smash4_rbdiff_*.bin`, `smash4_net_replay.bin`,
  `smash4_net_result.txt` (and set an earlier run's aside first), as F4's.
- The netplay hello is 0101-0201.

### 33.4 Proven vs inferred

**Proven:** the wait's code in both exes; in both PCs' logs the room's message, the ready path's 0x9A and the world's step in that
order, a frame apart; frame 1 not a gate. In the tests (TestStartGate0201): G1 opening both PCs at frame 60 from the field's ready
frames 12 / 13 (0200's behaviour: a frame apart), the re-run, late and outside cases, S1's take on modelled records and an object,
the countdown's move.

**Inferred until the run:**
- that the room is up well before frame 60 everywhere ("frames to spare" in the log);
- that the stage's spectators then agree (T1's lines on both PCs);
- that nothing later waits on the network the same way;
- that +0xA7 comes at about 280 (0145's control line);
- S1 would not have caught this run: its start state was equal. It is a net for a start state that differs.

### 33.5 The field run

1. Both PCs: F6 bats, the 0201 build. Create the room, join, pick, Ready, play a room battle on Town and City.
2. The log: `[rm] 0201 +..: G1, the room match k's battle start: the room up at session frame N ...; held to frame 60 (... M frames
   to spare)`, then `... opened at session frame 60`, on both PCs; `[rm] 0201: G1: this room battle's start opens ...: 0145's control
   frame 221 -> 277 ...`; `[rm] 0201 +..: S1, ...` (what differs, what was written); `[rm] 0201 T1 f..` lines.
3. The battle plays without "This match isn't synced". Send both F6 zips (they now hold the checksums, dumps and replay).

## 34. The room battle's start sync the base game's local one: no 20 s wait, no early end (patch 0203)

### 34.1 What was asked

Kits 0200 / 0201's room battles: after confirming the match from the waiting stage, the world was paused for about 20 s (0201: frames
61 - 1289 on both PCs), and then the match ended early.
1. End the wait early, at the same frame on both PCs. Nothing may depend on when a message arrives, and the post-gate frame counts
   must be the same on both PCs. The room battle waits for nothing and never ends on its own, and 0189's reason for dropping messages
   still holds. Recompute the countdown's frames from the real start of play.
2. Prove it from the code first, and say exactly what the base game sends and expects.
3. The records lead (the guest shown as P1 on its own screen):
   - log the differing words of the per-player records, with each word's meaning;
   - find what the first 0x200 bytes hold and who writes them;
   - confirm whether the room select is own-first (the user: probably a regression, "the earlier tests weren't this way");
   - say whether this is related to the wait.

### 34.2 As read

Cross_f v288 and be400445: every word the same, none at an import relocation.
- **The object** [0x10338E10] (no vtable).
  - 0x02FF5988 calls 0x029F041C with mode 0 for an internet battle type (0x02FFA6E8: 0x12 / 0x13 / 0x17 / 0x18 / 0x1B / 0x1C /
    0x28 - 0x2A). 0x02FF59B8 passes 1 for a local one.
  - +0x1C = [0x10470D00 + 0x13C], the expected stations.
- **The init 0x029F340C**, from the ready path (0x02FF2980 / 0x02FF2AAC, LR 0x02FF2984 / 0x02FF2AB0; also from 0x02FB9770):
  - 0x029F01B0 sets +4 (this PC's station) and +0x3F (the present mask), and stamps each present station's entry +8 with the time.
  - It sets +0x34 = 1 in With Friends, then the state +0x48 = 1.
  - In mode 1 it runs 0x029F23FC at once: state 4. That raises error 2 if +0x34 is set and +0x1C isn't +0x3F.
- **What the base game sends and expects (mode 0):**
  - The host sends 0x82 type 2 (`23 01 01`) and waits in state 2 for every station's type 4. It then sends 0x83 type 5 (the delay:
    latency * 0.5 + 20 ms) and goes to state 3.
  - The guest sends type 3 (`30 00 00`, resent) and leaves state 2 only on type 5.
  - Every frame: type 9 heartbeats (`90 00 00`). Errors go out as type 7.
  - Mode 0 also runs the game's lockstep input 0x029F1D6C ([0x102F7038] +5 = the stations to wait for) and, in states 4 / 5,
    0x029F28B8 / 0x029F2A70 / 0x029F2C94 (0x80 - 0x8C).
- **The timeout.** 0x029F2468 times a station out 20 s after its entry +8 (`li r27, 0x14` at 0x029F252C). Mode 1 skips the present
  stations (0x029F2568 - 0x029F2580). With +0x34 set, it calls 0x029F07F0(obj, 2) at 0x029F2628:
  - +0x36 = 1, +0x4C = 2, +0x50 = the code, +0x52 = 30;
  - 0x029F3020 counts +0x52 down, then 0x029F124C runs: the observer's callback +0x58 (0x02FCA6F4 -> [0x104155FC] vt+0x6C, vtable
    0x1014C2D0), state 6, and lockstep +5 = 0;
  - the observer keeps the error (0x02FCA7B8: its +0x20 = 2 when +0x36 is set).
- **The battle's end.** vt+0x57C 0x02FB83B8 calls 0x029F07F0(obj, 0), the finish. State 6 follows 30 frames later. 0x02FB2230 waits
  on vt+0x584 (0x02FB83E0: state 6 in an internet type), then goes to the results.
- **The field logs** (the dropped messages' chains):
  - The host pinged at +362.3 s (frame 60, from 0x029F30F4), and 102 heartbeats followed. It sent `70 00 02` from 0x029F0888 <
    0x029F2628 at +382.3 s: exactly 20.0 s later.
  - The guest sent type 3 at +314.8 s and `70 00 02` at +334.9 s.
  - The world's next step was init + 1230 in all four runs. In 0201's checksums, world_stepped is 1 at 60, 0 on 61 - 1289, and 1 from
    1290. The match ended at E 1510 (about 220 steps on).
- **The records.**
  - Record = 0x10475A18 + id * 0x24CC. Its player block is at +0x28 (0x02E49EB8).
  - 0x0283401C / 0x02FD35DC copy PLAYERINFO's bytes into the block's +0 - +0x15, at the battle's set-up.
  - +0x3C is the result (0195). +0x40 / +0x44 / +0x48 are read by the stage spectators (0x0253A154 / 0x0253A17C / 0x0253A180).
  - The start sync reads none of them.

- **The room's select is own-first in the base game (proven, not a regression).**
  - A panel's place i shows the slot numbered i in MENUSAVE +0x490: the plate `res_chara_sel_mii_<place + 1>` (0x028BB55C -
    0x028BB584) and its station 0x029098C4(place) (0x028BB5E8 - 0x028BB5F0), which scans +0x490 (0x02909920 - 0x0290994C).
  - 0x02868E0C numbers by station order (host first) only for the menu modes 0x1B / 0x1F / 0x18 (MODE +0x68, 0x02868E6C -
    0x02868E9C). In any other mode it numbers this console's own slot 0 (0x02868F44 - 0x02868F6C).
  - The room's mode is 0x17 (kit 0187's log), and no patch writes MODE +0x68.
  - The field logs agree:
    - kit 0190's guest results: panel 0 its own slot P2;
    - kits 0192 / 0194's guest PLAYERINFO: its own number 0 (before 0197);
    - kit 0198's H2 line on the guest: its own player 0 -> 1;
    - kits 0194 - 0201: the other player's plate `res_chara_sel_mii_2` on both PCs.
  - The battle is the host's way on purpose (0197 / 0198). The select stays the game's (0199: panel i is bound to place i's pad).
- **The records (inferred).**
  - S1's differing record is the host's player's (id 0) on both PCs, in piece 0 only: the head and the PLAYERINFO copy, whose numbers
    agree after H2. So the difference is most likely a per-console byte (the pad: the host's own on the host, the stand-in 3 on the
    guest). 0203 names the words.
  - E1's 4 words (e1 +0xA4, +0xB0, +0x13C, +0x550 on the guest's own player's entry) are per-console marks too, settled by E1.
  - Neither comes from the select's order, and neither is read by the start sync.

### 34.3 What 0203 does

- **B1 0x029F348C** (`cmpwi r9, 1`), with `CEMU_SMASH4_ROOM_START_SYNC` = local (default) / game.
  - It acts on a marked room battle on the rollback session, for [0x10338E10], from the ready path's two calls, in mode 0. It writes
    +0 = 1, and the init takes its local path: state 4 at G1's frame on both PCs.
  - It warns if +0x1C isn't +0x3F (the game's check is kept).
  - Any other caller or object is the game's (logged once). `game` keeps the base game's internet start.
- **W1 0x029F304C** (the update's first word, run as is): a line at each state / error change in a room battle (120 at most), and the
  frames per state in the summary.
- **The countdown.** 0201's 221 -> 277 / 232 -> 288 now matches the world stepping from 60. +0xA7 is expected at about 279.
- **S1.** `~s1.rp.P<n>` (piece 0's nonzero words, information only). When piece 0 differs, the words here / there are logged with
  their meanings.
- The netplay hello is 0101-0203.

### 34.4 Proven vs inferred

**Proven:**
- the code above in both exes;
- the room's select being own-first in the base game (0x02868E0C in the room's menu mode 0x17; the field logs since 0190);
- the timeout's error 2 from 0x029F2628 at +20.0 s, and init + 1230 on all four runs (the field logs);
- B1, W1 and the model of the two PCs (TestStartSync0203: both worlds from 60 with no error; under 0202's behaviour, from 1290 with
  the error).

**Inferred until the run:**
- that state 6's release was the mode-0 lockstep input stopping, so mode 1 never holds the world (the exact gate isn't traced);
- that the early end is the observer's held error;
- that +0x1C is +0x3F in a room;
- that the records' difference is separate from the wait (the sync reads none of the record's words).
- that the records' piece 0 differs in a per-console byte (the pad), and E1's 4 words are per-console marks.

### 34.5 The field run

1. Both PCs: F6 bats, the 0203 build. Create the room, join, pick, confirm the match from the waiting stage, and play a room battle to
   its end.
2. The log, on both PCs:
   - `[rm] 0203 +..: B1, the room match k's start sync ... at session frame 60: the base game's local start ...; the expected
     stations are the present ones`;
   - `[rm] 0203 W1 f..: the start sync ... (first update): mode 1 state 4 error +4C 0 ...`, then the finish at the battle's end;
   - 0145's control line at about 279;
   - S1's line with the record words, if any differ.
3. The battle starts about a second after the waiting stage, plays to its time or stocks, and goes to the results. Send both F6 zips.

## 35. A room battle's fighters read the local (GekkoNet) pads (patch 0204)

### 35.1 What was asked

Kit 0203's room battle: no 20 s freeze and no desync (the checksums were identical over 1711 frames), but neither fighter could move all
match.
- Find from the code why the fighters get no input when the start sync is in mode 1:
  - the input manager [0x102F7038]'s state, its +5 and its mode;
  - which controller each fighter reads;
  - what mode 0 sets that mode 1 doesn't;
  - whether a "go" flag is gated on the start sync.
- Fix it so the fighters read the GekkoNet pads as in 0201, keeping 0203's message-free start. No input delay or buffering.
- Check what else mode 1 changes during and at the end of a battle, and explain the missing entry animation (st 335).

### 35.2 As read

Cross_f v288 and be400445: every word the same, none at an import relocation.
- **The manager.**
  - 0x030BA1C8 sets the mode at +0 and clears the lock +0x47B.
  - Its step 0x030B9F6C (the world's gate, through vt+0x40C) reads by mode:
    - mode 0: 0x030B9A38 reads every pad into +0x314 + i × 4;
    - mode 1: 0x030B9C10 takes each station's frame for the stations in +5, and a pad of no station gets 0. It holds while a station
      has no frame.
  - The controllers read +0x314 + pad × 4 (0x030BA208; 0x02C1B80C).
- **The ready path.**
  - 0x02FF298C / 0x02FF2990 set mode 1; 0189's L1 makes that 0.
  - Then the observer's start runs (vt+0x4C: 0x02FF2A04 -> 0x02FCA744, when online by vt+0x94 0x02FCAB8C). It calls
    0x030BA1C8(manager, 1) at 0x02FCA76C / 0x02FCA770, then sets [0x104155FC] and the start sync's callbacks.
  - vt+0x8C(1) (0x02FF2A34 -> 0x02FCAB2C) sets the lock +0x47B = 1. Only 0x030BA218 reads the lock: the lockstep's send in
    0x029F28B8.
- **The start sync.** Its mode 0 puts its stations in +5 every frame (0x029F1DA0). Its state 6 clears +5 (0x029F13B8) and runs the
  observer's end (0x029F124C -> 0x02FCA6F4 -> 0x02FCA96C). The end check 0x02FF42B8 / 0x02FCA890 then sets mode 0 (0x02FCA948,
  0x02FF4374).
- **The two kits.**
  - Kit 0201: mode 1 with +5 = 3 held the world (61 - 1289). The error's state 6 released it, and the observer's end set mode 0: the
    fighters moved, and that end ended the match.
  - Kit 0203: mode 1 with +5 = 0. The world stepped, and every pad read 0 on both PCs.
  - There is no separate "go" flag on the start sync. The control frame (0145) was 277, after the countdown.
- **The entry animation was there.** The checksums' V lines show st 335 (mo 0x1A5 / 0x1A6) at frames 120 and 180 for both fighters,
  then st 0 from 240. The 60-frame samples simply caught it there.

### 35.3 What 0204 does

- **I1 0x02FCA76C** (`li r4, 1`), with `CEMU_SMASH4_ROOM_START_INPUT` = local (default) / game.
  - In a marked room battle, r4 = 0, so the manager stays local. That is the same frame's GekkoNet pads: no delay, no buffer.
  - Its log line names the caller.
  - The observer's callbacks and lock stay the game's.
- **I2** in W1's update logs the manager's mode, +5 and +0x47B at each change, with a WARNING for mode 1.
- **The rest of mode 1, read:**
  - The finish's type 7 message is 0x82, which is dropped.
  - State 6, the observer's code 0 end, 0x02FB2230's wait for state 6, and the object's free and remake for a rematch don't depend on
    the mode.
- The netplay hello is 0101-0204.

### 35.4 Proven vs inferred

**Proven:**
- the input path in both exes;
- kit 0203's mode 1 with no station, and kit 0201's hold and release;
- the entries in kit 0203's checksums;
- I1 and the model, in TestRoomInput0204 (with 0203's behaviour no press is taken).

**Inferred until the run:**
- I2 shows mode 0 from frame 61 on both PCs;
- the battle's end: a code 0 finish, then the results, then the rematch's B1 / I1.

### 35.5 The field run

1. Both PCs: F6 bats, the 0204 build. Make the room, pick, confirm, and play a room battle to its time or stocks, then a rematch.
2. Check the logs on both PCs:
   - `[rm] 0204 +..: I1, the room match k's battle observer's start (0x02FCA744, from 0x02ff2a10, the ready path) at session frame 60:
     the input manager stays on the local pads`;
   - `[rm] 0204 I2 f61: (the battle's first update) the input manager ...: mode 0 (the local pads)`, with no WARNING;
   - 0139's "taken by the game" counting the presses;
   - W1's finish (code 0) then state 6, and the results.
3. Send both F6 zips.

## 36. After a room match the host keeps the Rules and the guest keeps its controller (patch 0205)

### 36.1 What was asked

Kit 0204 played a whole room match with no desync (battle frames 1 - 3854 identical; the results screen fine). Back in the room's
select after the results:
- the guest's rule bar was lit (the host's dimmed), as if the guest had become the room's host;
- the guest's cursor never moved: the guest could not move around the select.

Restore the base game's With Friends behaviour after a match: the host keeps the rules, each PC's own player stays own-first on its
own select, the guest's cursor is its own pad's, and a rematch plays the same way. Nothing may add input delay or depend on when a
message arrives. Also: is compare_checksums' G-line e1 difference harmless, and why did the guest's 0139 count no presses ("The guest
did play, I was moving Mario")?

### 36.2 As read

Cross_f v288 and be400445: every word below the same in both, none at an import relocation.
- **The Rules chooser** is 0x0290967C. Offline it is always this PC. Online it is this PC when its station (0x029EBBC0: NETROOM +0x49)
  equals 0x029EEFD0(NETROOM) -> 0x029E409C: the host's record (0x029E2DE4 -> 0x029E2BC4 -> 0x029EE590: NETROOM +0x48's station; the
  records are NETROOM +0x2E04 + i × 0x3A18) **+0x14F**, or the host's station when there is no record.
  - Its users: the rule bar (0x028AC8D0 / 0x028ACA30: lit for the chooser only), the select's places (0x0289FD90: the chooser also
    drives the places no station owns, 0x02909640), the rules' save (0x02867FF0), the CPU set-up (0x028682DC, 0x028689CC).
- **The base game's rule at a room battle's end** is 0x029E9924 (called through 0x029EF298 at 0x02FBC420, 0195's G), on each PC:
  - r24 = the host's record (0x029E2BD0) + 0xC;
  - the loser is the station with the highest result byte (NETROOM +0x11684 + slot, through the slot map +0x11667), or the host's
    station when there is none (0x029E99C0 - 0x029E99D0);
  - in With Friends (0x029E9A08: 0x02FFCF7C) **0x029E9A14 `stb r31, 0x143(r24)`: the host's record +0x14F = the loser**, then
    0x029E9A18 `bl 0x0290C8CC`.
  - The other writers of +0x14F are the join (0x029E6DB4), the leave paths (0x029E4678) and a freed record (0x029E7BB4 / 0x029E7BCC).
    Nothing puts the host back after a match.
  - **So the base game's With Friends hands the Rules to the last match's loser.**
- **Kit 0204's logs agree on both PCs:**
  - 0195's G: "the loser station 1 (slot 1); the game's (the host record +0x14F after 0x029E9924) 1: AGREES";
  - the 0x92 diffs at the battle's end, "+0x14b: 00 -> 01" (message +8 = record +0xC, so +0x14B is +0x14F), on the host at +186.5 and
    on the guest at +167.6.
  - The guest lost (Mario), so the guest became the chooser on both PCs.
- **The rules watcher** 0x02A5C474 (0194) saw +0x14F become the guest's own station on the guest (0x02A5C5C4 / 0x02A5C5C8). It shows
  its notice, sets MODE +0xB1C = 1 (0x02A5C630) and plays the sound 6. 0177 / 0190 / 0194 take the host's rules in every match
  (RmrOwnRules, 'S', the first-frame rules take), so a guest's rule changes would be lost or refused.
- **The guest's dead cursor.** A battle's install sets each slot's pad: 0x030B951C / 0x030B98D0 -> 0x02A486D4 -> 0x02A484AC(slot, pad).
  - It sets PLAYERINFO +9 = the pad (0x02A48594).
  - For a human (PLAYERINFO +2 = 0, 0x02A485EC) it also sets **MENUSAVE +0x4AC [PLAYERINFO +3] = the pad**: the block goes to the stack
    (0x02A4861C - 0x02A48634), the store is 0x02A48650 `stbx r31, r12, r7`, and it is written back at 0x02A48674.
  - Those are the places' pads that a select binds its local panels to (0x0204F070 -> 0x0289E98C: panel i to place i's pad; 0166).
  - With 0198's host numbering, the guest's P1 is the host's player: number 0, on the stand-in pad 3 (0147). Kit 0204's guest log at the
    results: "panel 0 is slot P1 (a human): pad index 3 (PLAYERINFO +9) = the other side's pad kpad1".
  - So place 0, which is the guest's own player's place in its own-first select, became pad 3. The guest's one local panel was bound to
    the stand-in, which nobody moves, and its own pad 2 could not join, because the one panel was taken. This is the same symptom as
    0166's run 103, by another writer.
  - 0198's H3 covered only the results' writer 0x0222E638 (0x0222E4E0). The room never runs it: H3 logged "the places' pads 0" on both
    PCs.

### 36.3 What 0205 does

- **R1 0x029E9A14**, with `CEMU_SMASH4_ROOM_RULES_OWNER` = host (default) / game.
  - In a room, the host's record +0x14F gets the room host's station (NETROOM +0x48) instead of the loser.
  - It runs on both PCs at the same fixed point of the battle's end. It needs no message and has no wait. The guest's copy of the
    host's record carries the host's own value either way, so the two PCs cannot disagree.
  - The chooser never changes, so the watcher shows no notice and doesn't send the guest back.
  - 0195 keeps its own loser for Loser's Pick, so the stage choice is unchanged. Its G line now says "the room's host kept as the
    Rules chooser (0205 R1; the base game's rule gives the loser)" instead of DIFFERS.
  - `game` keeps the base game's rule: the loser picks the rules.
  - Why host is the default, and why it is rebuilt locally rather than taken from a room message: the user asked for it, the other
    patches assume the host's rules, and the base game's own store at a fixed point is the one place both PCs reach in step.
- **R2 0x02A48650**, with `CEMU_SMASH4_ROOM_PLACE_PADS` = own (default) / game.
  - In phases 7 - 9, an entry numbered by the host's numbering, on a console whose own numbering gives its slot another number, gets
    its pad at this console's own place, as 0198's H3 does.
  - On the guest, place 0 (its own player) keeps pad 2 and place 1 (the host's player) gets the stand-in. The host's places are
    unchanged.
  - It runs only at a battle's install, in menu memory, with the same value in a re-run: no input delay.
- **W** (logs only): 1.5 s and 6 s into the room's select after each room match, the places' pads, the chooser (and whether it is this
  PC) and the select's panels with their pads (`[rm] 0205 +..: W: ...`).
- **0139's count.** A press is now any button newly down, not only a press from no button. A stale press is dropped before a match is
  looked for. The left stick's moves off the centre are counted too, but not timed.
- The netplay hello is 0101-0205.

### 36.4 The smaller items

- **0139 on the guest (a counting limit, not a wrong port).** 0139 counted a press only from no button, and buttons only.
  - The guest's fighter is port 2 = FighterEntry 1 under the host's numbering, which is correct.
  - The game's own counters show no button press on the guest's fighter before frame 3477. The guest moved with the stick until then,
    and 0139 doesn't count the stick.
  - On the host, "presses the game took that no record started" grew from 8 to 22: a button stayed held, so "from rest" never re-armed.
  - 0137's auto delay (decided at frame 2), the press-to-use timing and 0143's late input don't read 0139's port beyond its stats. No
    other site reads a wrong port (inferred from the code read: RbPuStruct's port is host 1 / guest 2).
- **compare_checksums' e1.** e1 differs only at frame 0 and at frames 5329 - 5341, after the battle.
  - At frame 0 the guest's decoded words are a4 = 4124e480, b0 = 40052378, 13c = 8, and the host's are none / 40. These are the
    per-console marks 0203 described (+0xA4, +0xB0, +0x13C), and E1 settles them at the first frame (frame 1 equal).
  - The other fields differ from frame 4016 (the match's end and the results, the presentation). The F line's rng differs from 4091.
  - Harmless: GekkoNet saw no desync, and battle frames 1 - 3854 were identical.

### 36.5 Proven vs inferred

**Proven:**
- the chooser rule and the base game's loser rule, from the code (above) and both PCs' logs;
- R1 and R2 on the code read, in TestRoomRules0205. With 0204's behaviour 3 expectations fail: the host keeps the Rules after the
  guest lost; the guest's select panel keeps its own controller (place 0 not the stand-in's pad 3); a button pressed while another is
  held is counted.

**Inferred until the run:**
- that place 0 = pad 3 is the whole of the guest's dead cursor. The log at the results shows P1 on pad 3, and 0x02A484AC is the path
  that writes PLAYERINFO +9 at a battle's install and the places' pads with it. But no log covered the select's places, so W's lines
  now show them;
- that the rematch plays the same way: R1 / R2 act again on every match.

### 36.6 The field run

1. Both PCs: F6 bats, the 0205 build. Make the room, play a room battle, let the guest lose once, go back to the select, then play a
   rematch.
2. Check on both PCs:
   - `[rm] 0205 +..: R1 (0x029E9A14, the battle's end): the host's record +0x14F (the Rules chooser, 0x0290967C) 0 -> 0: the room's host
     (NETROOM +0x48) keeps the Rules, not the base game's loser 1`;
   - on the guest, `[rm] 0205 +..: R2 (0x02A48650 ...): P2 (the number 1, the host's) on the pad 2: ... own place 0`;
   - W's lines: the places' pads `2 3 ...` on the guest, the chooser 0, the panel's pad 2;
   - the host's rule bar is lit, the guest's dimmed, and the guest's cursor moves.
3. Send both F6 zips.

## 37. A room match ended from the pause menu ends on both PCs (patch 0206)

### 37.1 What was asked

Kit 0205's field test: "If one player ends the match it causes a desync and the other player is left in their current match. They can
do the same to return to the CSS." Ending from the pause menu should end the match for both players on the same frame and send both
back to the character select together, as the base game's With Friends does, with no desync and nothing added to the input delay.
Also: "If a player joins the lobby after the host is ready in a lobby by themself, the rules seem to stick with the guest" (a 7-minute
timed match seen after the host had set 3 stock; the select showed 3 stock afterwards). The rules must be the host's in every match.

### 37.2 As read (cross_f v288 and be400445, the same in both; neither hook at a relocation)

- The pause popup's state 0x02858C08 polls its result (0x028FB684 at 0x02858D64). 3 / 4 / 6 (OK) -> 0x02858E44: the next state
  0x028590F4, the in-game object's +0x196 = 1, and with a start sync [0x10338E10] **0x02858E94 `bl 0x29f07f0`** (r4 = 2). 5 ->
  0x02858EB8: +0x195 = 1 and **0x02858F08 `bl 0x29f075c`** (r4 = 1), then 0x02818EC8(obj, 4, 1) if [0x10338E0C] is set. 0x028590F4
  waits for the start sync's state 6 (0x02859118), then calls 0x030BA1C8(the input manager, 0).
- 0x029F07F0(obj, code): code 2 sets +0x36 = 1; with +0x4C 0 it sets +0x50 = code, +0x52 = 30, +0x4C = 2 and sends the 0x82 type 7
  (the other stations' base game ends at once: 0x029F124C(obj, 2)). 0x029F075C is the same with +0x4C = 1 and the type 6. 0x029F3020
  counts +0x52 down each frame, then 0x029F124C: the callback, the state 6, the battle's end. The natural end is 0x029F07F0(obj, 0) on
  both PCs (0x02FB83B8).
- 0189 drops 0x80 - 0x8C, so the type 7 never arrives: the pausing PC ends 30 frames after its OK, the other never does.

### 37.3 The logs

- The host (sessions 3 - 6): 0203's W1 "error +4C 2 code 2 countdown 30 (+36 1)" at frames 735, 817, 591 and 1706, the state 6 30 frames
  later each time, and GekkoNet's desync at that frame (session 3: battle frame 765, session frame 763; session 6: 1736 / 1734). The
  guest's own ends came later in the same way. Sessions 1 - 2 ended naturally, together.
- The pause menu itself: in session 6 the START press came at 1682; from there to 1735 the match clock and every G line were the same on
  both PCs. Opening the pause menu doesn't change the battle.
- The rules: sessions 1 - 3 Stock 3, session 4 Time 7 (ended early). The host then closed the room, made a new one and set Stock 3 (its
  0x92's +0x3B / +0x43, the record's +0x3F / +0x47, back to 01 / 03); the guest joined after that, and its own record took Stock 3 at its join. In sessions 5 and 6
  both PCs' 0177 first-frame lines read "Stock: 3 stocks, 7-minute limit", the SETTINGS bytes the same (hash 0x16e0c93c5697c6ed), the
  battle sequence's copy unchanged. Both played the host's Stock 3. A stock match there carries the 7-minute limit (SETTINGS +0x15 = 7),
  so its clock starts at 7:00.

### 37.4 What 0206 does

- **E1** (0x02858E94, 0x02858F08, both or none; `CEMU_SMASH4_ROOM_END` = synced, the default, or game): in a marked room battle on the
  rollback session (input mode, running, r3 the start sync) the call isn't made. The end is latched for the session, and every record
  this PC sends from then on carries it in the flags byte (0x80 the end, 0x40 the 0x029F075C variant, bits 2 - 5 the code; bits 2 - 7
  are free in input mode). In every other case the base game's call is made and logged.
- **E2** (the scene step, every pass): a frame whose records carry the end (either port) does the function's own writes, without the
  message, when +0x4C is 0. Both PCs run every frame with the same records, so both arm at the same frame (the OK's frame + the input
  delay) and end together 30 frames later. The other PC predicts that frame first and re-runs it when the record comes, as for any
  button: no wait, no added delay.
- 0136's compares take the whole flags byte in input mode. With `CEMU_SMASH4_NET_TAG=frame` (no free bits) the base game's call is kept.
- **W2** (logs only): this PC's rules (D +0x458, its select's top bar) and the host's record's (+0x154 - +0x16B) in phases 4 - 7 at
  each change, with AGREES / DIFFERS.
- The netplay hello is 0101-0206.

### 37.5 Proven vs inferred

**Proven:** the one-sided end's cause (the code; the host's W1 lines and GekkoNet's desync frames); E1 / E2 on the code read in
TestRoomEnd0206, where with 0205's behaviour 2 expectations fail (both PCs end at the same frame; a frame that differs by the end alone
is different input). That both PCs played the host's Stock 3 in sessions 5 - 6.

**Unconfirmed until the run:**
- the synced end in the field;
- that the other PC shows nothing odd ending through the pausing side's path (+0x36 = 1, which the base game's receiver doesn't set);
- that the pausing PC's own +0x196 / +0x195 and its popup's 0x030BA1C8 call after the state 6 (local, as in the base game) don't matter;
- whether the result 5 path happens in a room (its 0x02818EC8 call is left as is);
- what the guest's screens showed in the rules report: the 7:00 clock of a stock match is the likely reading, not a proven one.

### 37.6 The field run

1. Both PCs: F6 bats, the 0206 build. Make the room, start a match, and end it from the pause menu on one PC ("End the battle?" / OK).
   Then a second match, ended from the pause menu on the other PC.
2. Check: both PCs leave the match together and both are back on the character select; no desync. On both PCs
   `[rm] 0206 +..: E2, the room match ..'s end from the pause menu at session .. frame N` with the same N (the pausing PC also has
   E1's line).
3. For the rules: close the room, make a new one with other rules, have the guest join after the host is ready, and note what each
   PC's top bar shows. W2's lines log both.
4. Send both F6 zips.

## 38. The waiting stage's name plates: no friend heart, the players' names and pictures (patch 0225)

### 38.1 What was asked

Kit 0223 on two PCs, the waiting stage (phase 7): on the host P1 "Stabb" with its picture, P2 "Player 2 / GUEST" with the grey
silhouette and a heart; on the guest P1 "Player 1 / GUEST" with the silhouette, P2 "Stabb" with its picture and a heart (both players
named Stabb). The user: "I don't want the heart icon shown" (on any plate: the waiting lobby, the room, anywhere in the friends' room
flow, both PCs, 2 - 4 players), and each plate should show its player's real name and picture.

### 38.2 As read (cross_f v288, be400445 and the lgfix chain's exe: the same 64 words in the three; no hook at a relocation)

- The plate loop 0x028EA908 (plate i = 0..3): the slot 0x029098C4(i) (the D slot whose MENUSAVE +0x490 number is i: each console its
  own player first), the plate 0x02909BB4(slot), the station 0x02909AE8(slot) -> 0x029EE94C (R +0xE867 + slot, the room's slot ->
  station map).
- **The heart** 0x028EA244(this, plate, station): plate 0 never; else r31 = 0x029EE9BC(NETROOM, station), the friend list's answer
  (0x03386074) for the station table's principal id (NETROOM +0x60 + station x 0x14 + 4), and the pane "status" / "icon_frd" gets it at
  **0x028EA2AC `mr r4, r31`** -> 0x03268704 (its visibility). The waiting stage's init hides the pane (0x028E8D6C - 0x028E8D7C). So the
  base game's rule: a heart on every other player's plate whose principal id is a friend of this console's, which with the made-up ids
  of the friends service (0216) is every mutual friend: both PCs, every pair, with 2 - 4 players.
- **The text** 0x028EA3FC(this, plate, station, slot): line 1 = 0x029EF3FC(NETROOM, slot) (the slot's local player's name: kind 7 of
  its station, 0x029EA93C; set by the select at 0x028B737C), else "Player <plate + 1>" (MmelChara_47; MmelChara_45 for a CPU); line 2
  = 0x029EF3A8(NETROOM, station) (the station's name: kind 0, the station's NETROOM +0xB0 copied by its own setup 0x029E79DC ->
  0x029E6B24), written only when not 0 (else the pane keeps its own text).
- **The picture** 0x028EA390 -> 0x0290BB6C(slot, "res_waiting_mii_<plate + 1>", 256, 256): the station's kind 1 (the 0xE4 player block,
  its Mii at +0x5C, 0x029EF350), else FFL's own Mii for this console's own station; no Mii: "no_mii_icon" (the silhouette). With one the
  creator 0x0309EC68 makes it (slot 0x77 - station) and 0197's C1 answers it with the player's profile picture.
- **The cause** (inferred: no log reached the waiting stage): the guest's station has none of kinds 7 / 0 / 1 on either PC (the host's
  has all three), so its plate falls to "Player N", the pane's own line 2 ("GUEST"), and the silhouette. The `[wp]` probe lines log
  each plate's slot, station, whose, the kinds held and the slot map, to confirm it.
- **Other hearts**: the online character select's plates (0x028BCAA8, 0199's F1: hidden since 0199, `CEMU_SMASH4_ROOM_FRIEND_HEART`);
  the matching scene's icon_friend (0x029DFD90 returns 0: never shown). The With Friends list's rows and its "Join a Friend's Room"
  header (icon_frd_%d 0x02293B5A, icon_frd_1 / _2 0x02292462: WifiViewFriendListScene's own code) are a different path and flag: left
  as the base game draws them. A battle HUD cursor texture `inf_plycursor_heart` (the table 0x1033B120, index 9) is chosen at 0x028E3144
  from a per-player byte 0x028FA5E4 reads (set from PLAYERINFO +0x28 bit 0x100 with +2 == 1 in some modes, 0x02E48CB4): what it means
  isn't known; not hooked.
- **A per-slot swap** (0197's H1 numbering, 0198's places: PSEL +0x98 / PLAYERINFO) changes none of the inputs above (MENUSAVE +0x490,
  the slot map, the stations' kinds), so it moves no name, picture or "GUEST" between the plates.

### 38.3 What 0225 does (`Smash4WaitingPlates.inl`)

- **W1** 0x028EA2AC: r4 = 0 (`CEMU_SMASH4_ROOM_FRIEND_HEART=hide`, the default, 0199's setting) or the friend list's answer (show:
  W1 not placed). The pane stays hidden as the init left it; the friend list and the room's data are untouched.
- **T1** 0x028EA42C / **T2** 0x028EA44C: a 0 name is given the plate's player's when its station is this PC's (NETROOM +0xB0, 0183's
  name) or the other PC's (the station's own kind 0 when held, else its 0183 hello name written into the station's kind 0 storage,
  not marked held: nothing sent, the game's own replaces it when it comes). A third PC's station: the game's.
- **P1** 0x0290BBD4 (from the waiting plate only): no player block for this PC's / the other PC's station: that player's Mii (this PC's
  account Mii, the other PC's hello Mii, both CRC-checked) written at +0x5C of the station's kind 1 storage (not marked held), so the
  creator makes res_waiting_mii and 0197's C1 gives the profile picture.
- Only inside the bridge's room (pass 7 on, the session block written). `CEMU_SMASH4_ROOM_PLATES=game`: T1 / T2 / P1 not placed.
- **What else reads those bytes** (as read: nothing). T1 / T2 / P1 never set a kind's held byte (+0x3319) or dirty byte (+0x3318).
  Every getter of a kind's data goes through 0x029E341C, which returns 0 unless held (0x029E1424): kind 1's 0x029EA630 / 0x029EF350,
  the battle's copy of the player block 0x029EA638, kind 0's name 0x029E8A8C. The raw pointer getters 0x029E13E4 / 0x029E15B8 are
  called for the kinds 3, 4, 6 and 9 only (0x029E909C, 0x030151FC, 0x0290C048, 0x029EAB5C). The send 0x029E15D8 runs for this
  console's own station's dirty kinds (0x029E5F10 / 0x029E5F28) or right after a receive overwrote the storage (0x029E8554 ->
  0x029E8594); the receive 0x029E169C (the whole 0xE4 / 0x16 bytes) and the clear 0x029E1434 overwrite it; records are only cleared
  whole (0x029E2938), never copied. So the battle's set-up, the fighter entries E1 compares, PLAYERINFO, the results, the next select
  and the Mii fighter path see exactly what they saw before 0225; the bytes reach the waiting plate's picture and text only.

### 38.4 Proven vs inferred

**Proven** (TestFriendRowPictures0225, on the code as read): W1 hides the heart for a friend's plate from either side with 2 - 4
players (show: the base game's); T1 / T2 / P1 give each PC's name and Mii on the host's and the guest's PC, keep the game's own, leave a
third PC's station to the game, do nothing outside the bridge's room; a changed word places nothing.

**Unconfirmed until the run:** that the guest's station is mapped (a station 0xFF gets nothing: the name and picture need it); that
"GUEST" is the pane's own text (if it is the station's kind 0 name, T2 leaves it); how the two lines look with both names (line 1 and
line 2 may show the same name, as the host's own plate may).

### 38.5 The field run

1. Both PCs: the 0225 build, Friends on. Host a room, join it, and on the waiting stage note each plate's two lines, picture and heart.
2. Check: no heart on any plate; each player's name and picture on both PCs. `[wp] 0225 ...` lines in smash4_probe.log (each plate's
   station, whose, the kinds held, what was given).
3. Send both Save logs zips.

## 39. Mii Fighters in the room's rollback battles (patch 0235)

### 39.1 What was asked

"Can you add Mii compatibility to Rollback?" Today: "if a Mii Fighter is picked in rollback there's a desync on frame 1. That's
all." No online files to dump (no FFL system files either), no Nintendo / Pretendo servers, no input delay.

### 39.2 As read (cross_f v288 and be400445: the same 45 words in both; none at an import relocation)

- PLAYERINFO's builder 0x03012D34 gives a Mii Fighter (0x028E2524 on the SEL's UI id) the id slot + 1 (0x0309EFF8), copies that id's
  0x60-byte Mii from the Mii buffer table `[0x102F7350]` (0x033F7F14) into +0x168, stores the id at +0x1C8, the SEL's equipment at
  +0x1CA - +0x1CF and specials at +0x1D0 - +0x1D3, then the custom stats +0x1D8 - +0x29C. The fighters read +0x1C8 - +0x1CE and the
  table by that id.
- The select's pick writes this console's own player's entry (0x0204C2F8 - 0x0204C32C: the save's Mii Fighter record, a plain copy).
  The other stations' Miis come only through the room's record part 3, which the sender fills only with a Mii FFL accepts
  (0x029E9188 -> 0x0377DC00: 4 without FFL's manager `[0x1044D348]`) and the receiver writes only after FFL converts it (0x0290DFF4 /
  0x0290E00C). Cemu has no FFLResHigh.dat, so FFL never starts: each PC builds the other player's Mii Fighter from its own stale
  entry, and the fighters differ at frame 1.
- 0225's P1 (the waiting plate's picture: the other PC's hello Mii in the station's kind 1 storage, not held) doesn't reach this path.

### 39.3 What 0235 does (`Smash4MiiFighters.inl`)

- Each PC sends its own player's PLAYERINFO entry ('F' on the room link, texts zeroed) whenever it changes in phases 7 - 9 before the
  mark, and again right before 'S' / 's' (ordered: it arrives before the agreement).
- At M1 and at the input copy (P1) the other PC's Mii Fighter gets its own PC's PLAYERINFO +0x168 - +0x29F and table entry; a kind that
  differs writes nothing (a WARNING); no 'F' writes nothing (a WARNING). This PC's own player is never touched.
- What was replaced is put back when the friend sequence leaves the battle; the save is never written. No hook, nothing in a battle
  frame. `CEMU_SMASH4_ROOM_MII` = owner (default) / game.

### 39.4 Proven vs inferred

**Proven** (TestMiiFighters0235, on the code as read): with two PCs modelled, the first-frame fighters agree with 0235 and differ
without it; the restore, the save untouched, a mismatch, a leave mid-select, a late 'F', a bad 'F', a non-Mii pick.

**Inferred until the run:** the waiting stage's own entry has the battle's +0x168 - +0x29F (P1 writes again if the game rebuilds it);
M1 comes before anything in the battle reads the Mii (0197's point too); the head's drawing (FFL's) is the picture only.

### 39.5 The field run

1. Both PCs: the 0235 build. Host a room, join it, each pick a Mii Fighter (then one Mii Fighter against a non-Mii fighter, and a
   rematch with a different Mii Fighter).
2. Check: no desync at frame 1 (the G lines / `[det]` agree), the same Mii and size for each player on both PCs. `[rm] 0235` lines
   in smash4_probe.log: each 'F' sent / taken, "the room match K's Mii Fighters at phase 9's enter (M1): ...", "this PC's own data
   put back" after the results; back on the select, each PC's own Mii Fighter as before.
3. Send both Save logs zips.
