# Friend Codes: the With Friends lobby without a server and without bats

Status: **stage 1 built (patch 0213)**: the codes, the friends file, the mutual check, presence and profiles between PCs, Cemu's
Friends window (Add Friend, the list, Remove, Save logs) and the logs of normal play (kept per session, capped, zipped on request).
Stage 1b (the game's Online menu's **Add Friend** button) is **built (patch 0214 + the data package from
`tools/add_friend_button.py`, section 7)**, not yet seen in game. Stage 2 (the friends in
the game's With Friends list, joining a friend's room from it, the bats' settings as defaults) is designed below (section 8), not built.

The user's goal: one way to start (Cemu started normally, or from Steam: no bat), friends added once by a code, a friend's room shown
in the game's With Friends list and joined from there, as close to the base game's With Friends as can be done without Nintendo.

Hard rules kept throughout: no Nintendo / Pretendo server is ever contacted; nobody dumps online files (otp, seeprom, certs, keys:
the friend key is Cemu's own, made locally); names and profiles are each player's own made-up ones; nothing adds input delay (the
friends service runs on its own threads and never touches a battle); the host keeps the rules; deterministic gameplay is untouched
(0213 adds no game hook; 0214's two hooks are on the Online menu only: `check_gameplay_sites.py`'s 0214 sites).

## 1. The design in one page

| Piece | Where | What |
|---|---|---|
| The key | `smash4_friend_key.bin` next to Cemu's settings (`%APPDATA%\Cemu`, or `portable\`) | 40 bytes: `S4FKEY1\n` + a random 32-byte ed25519 secret. Made the first time the Friends window opens. Never sent anywhere; never overwritten (a file there that isn't a key stays, and the window says so). |
| The Friend Code | shown in the Friends window (Copy) | the key's public half (the iroh endpoint id) + the relay hint, 60 Crockford base32 letters/digits in 12 groups of 5 (71 characters with dashes). Permanent while the key file is kept. |
| The friends file | `smash4_friends.txt`, same folder | one line per friend: `CODE<TAB>name last seen`. Up to 100. Hand-editable (a `#` line is a comment). |
| The friends service | `tools/iroh_spike/src/friends.rs` (Rust, in the iroh staticlib Cemu already links) via `smash4_iroh.h`'s `s4f_*` | one iroh endpoint per Cemu, ALPN `smash4-friends/1`, **relay-only** (no direct address ever leaves the PC), started while Cemu runs once the key exists. |
| The mutual check | the service | a connection is accepted only from a code in your list, and only dialled to one; a dial to someone who hasn't added you is closed by them with "not added". So two players see each other only when **both** added each other. |
| Presence and profile | the service carries two opaque blobs, C++ defines them (`Smash4Friends.h`) | profile: name, greeting, Mii; presence: Cemu / Smash 4 / in a room + the game's own presence (nn_fp's GameMode). |
| The window | `Smash4FriendsWindow.cpp` (Cemu, wx) | Tools > **Smash 4 friends (Friend Codes)**; later also the game's Add Friend button. |
| The game | stage 2: `iosu_fpd` (nn_fp) answers with the online mutual friends | the game's own With Friends list shows them, their rooms joinable. |

## 2. The code format

The Friend Code uses the room invite code's encoding (`tools/iroh_spike/src/code.rs`, 0162), with **version 2** instead of 1:

- 320 bits = 2-bit version + 3-bit relay hint + 20-bit nonce + 256-bit endpoint id + 19-bit checksum (CRC), whitened, written as 64
  Crockford base32 symbols minus the fixed ones: 60 characters, shown as 12 groups of 5 (`XXXXX-XXXXX-...`, 71 with dashes).
- Version 2 is a Friend Code (nonce always 0); version 1 is a room invite code (a nonce per room). `decode_friend` refuses a room code
  with "that's a room invite code, not a Friend Code"; `decode` (the room) refuses a Friend Code. A typo is caught by the checksum
  (`friend_code_typos_are_caught`: every single-character change).
- Lower case, missing or extra dashes and spaces, `O`/`I`/`L` for `0`/`1`/`1` are accepted (Crockford); the file keeps the printed form.
- The relay hint: 0 none, 1-4 n0's public relays, 5 a relay of one's own (`CEMU_SMASH4_FRIENDS_RELAY`). Two friends must use the same
  kind (adding a code with another hint says so: `S4I_ERR_RELAY_MISMATCH`).
- One's own code is refused ("that's your own Friend Code"); a 101st friend too ("your friend list is full").

Why ~60 characters and not something short: the code IS the public key (nothing to look up, no server to ask "who is ABC-123"). A
short code would need a directory server, which the design rules out.

## 3. Keys and files

- **Key**: `smash4_friend_key.bin`, written atomically (`.tmp` + rename). Losing it means a new code (friends must re-add it); copying
  it to another PC moves the identity (both PCs online at once is not supported, see 10). Nothing from
  Nintendo is used or needed (not the account, not otp/seeprom).
- **List**: `smash4_friends.txt`, rewritten atomically on Add / Remove and when a friend's name changes (the name is kept so an offline
  friend still has one).
- **Log**: `smash4_friends.log` (the service's state changes: started, a friend online / offline / waiting, refused connections); a
  friend is named only by the first group of their code; reset past 1 MiB.

## 4. The mutual check and the connection

- Each Cemu runs one endpoint (`Friends::new`: relay mode n0 or custom; `clear_ip_transports`: relay only; port mapping off; discovery
  only of relay URLs, `AddrFilter::relay_only` + pkarr / DNS at n0, unless `S4I_FLAG_NO_DISCOVERY`).
- Every friend in the list is dialled (retry 5 s, backing off to 60 s; a friend who said "not added" is retried every 60 s). An incoming
  connection from an id not in the list is closed at once with code 2 `NOT_ADDED` and counted (`refused`: the window says "someone
  added your code; add theirs to see each other").
- Both sides dial each other, so two connections may exist: the one dialled by the **smaller** endpoint id is kept, the other closed
  with 4 `DUPLICATE` (and its dialer waits on the kept one).
- Remove closes the friend's connection with 3 `REMOVED`; the friend sees "Waiting for them to add your code" again. Closing Cemu sends
  5 `BYE` to all: friends see you offline at once (otherwise after the 10 s heartbeat + iroh's idle timeout).
- The state datagram: `S4F` 1 1, a sequence number (u32 LE), the presence (u16 LE length + bytes), the profile (u16 LE length + bytes).
  Sent when either blob changes and every 10 s. Profile ≤ 512 bytes, presence ≤ 256.
- Friend states: Offline, Connecting (a connection, no state yet), Pending (they haven't added you, or removed you), Online.

## 5. Privacy

- The friends endpoint is relay-only: nobody (a friend or a stranger holding your code) learns your IP address from it. They learn
  whether you are online and which relay you use. The relay (n0's, or your own) sees that two endpoint ids talk, never the contents
  (QUIC, end to end).
- A stranger who has your code and isn't in your list gets nothing but a refused connection (they can see you're online, since the
  relay accepts the dial). Remove a friend and their next connection is refused.
- What a mutual friend sees: the name you set for netplay (`smash4_net_name.txt` / the Profile screen, 0183), the greeting from your
  save, your account's Mii **renamed to that name with its creator name blanked** (`PrepareMii`), and Cemu / Smash 4 / in a room. Not
  your Cemu account name, not your files, not your address.
- A room (stage 2) still uses the room link (0162 / 0173), which may go direct between the two PCs (that's what keeps the latency
  low): joining a friend's room shows each of you the other's address, as F4 / F6 do today.
- Save logs scrubs the user name and home folder from the text files (section 9).

## 6. What runs where (exe side vs Cemu side)

Stage 1 is entirely Cemu-side: no game code is hooked or changed. What it reads of the game:

- **The own Mii**: `iosu_act` `FillAccountData` for the running account (`Smash4Friends::NoteOwnMii`, the FFLStoreData 0x60 bytes).
- **The greeting**: 0185's read of the save (`Smash4Probe::FriendsOwnGreeting`, today filled at With Friends probe level 7; stage 2
  reads it always).
- **The game's presence**: nn_fp `UpdateGameMode` (`iosu_fpd`, no NEX session: the game's GameMode, 0x2C bytes: joinFlagMask,
  matchmakeType, joinGameId, joinGameMode, hostPid, groupId, appSpecificData[0x14]) noted by `Smash4Friends::NoteGameMode`. A
  non-zero joinFlagMask = "in a room" (the game sets it joinable when Create Room opens the room; 0172 / 0185 read this).
- Smash 4 running: `CafeSystem::GetForegroundTitleId()` = 00050000-10144F00 / 10145000 / 10110E00.

## 7. The Online menu's Add Friend button (stage 1b)

The user's choice: a **fourth button, "Add Friend", directly below Internet Options** in the Online menu (the menu showing With
Friends, Share, Internet Options), looking like the others; pressing it opens Cemu's Friends window (the game stays on the menu).

How the game builds that menu (read in cross_f v288):

- `MenuButtonSequenceScene` (ctor 0x02189BA0) holds its pages at +0xC0 + 0x22C·k. The **Online menu is page 2** (+0x51C): ctor
  0x02C8CBD4, vtable 0x1010F20C, lumen movie `wifi`, load 0x02C8CC8C, **builder 0x02C8CD40**.
- The builder takes a variant r31 (1 - 4) from 0x02C8CCF8 (which reads 0x0301C96C / 0x0301CA00) and 0x0301C8F4, then calls
  `0x029ABC98(this, id, result, variant)` once per entry (calls 0x02C8CDB4 - 0x02C8CE40; the next instruction 0x02C8CE44):

  | id | msbt label | lm button | shown for variants | result | goes to |
  |---|---|---|---|---|---|
  | 13 | MmenWifi_1 | 1 | all | 3 | page 3: With Friends |
  | 14 | MmenWifi_2 | 2 | all | 4 | page 4: With Anyone |
  | 15 | MmenWifi_7 | 5 | 2, 4 | 5 | page 13 (wifi_event: Tourney / event) |
  | 16 | MmenWifi_5 | 5 | 1, 3 | 6 | page 15 (conquest) |
  | 17 | MmenWifi_3 | 3 | all | 7 | page 9 (Spectate) |
  | 18 | MmenWifi_6 | 6 | 1, 2 | 8 | `0x029ACFC0(this, 0x1D, 0)`: leaves the menu (Internet Options) |
  | 19 | MmenWifi_6 | 6 | 3, 4 | 8 | the same |
  | 20 | MmenWifi_4 | 4 | 3, 4 | 9 | page 10: Share |

- `0x029ABC98` looks the id up in `param/ui/ui_button_sequence.bin` (group 1 entries: `[id, msbt number, ?, ?, ?, 0, lm button #, -1,
  filter count, variants...]`; page 2's id list is group 3, `MmenWifi_` / `wifi`), asks `0x0293B030(param, id, variant)` whether it is
  shown (filter count 0: always), and appends it with `0x029ABC68(this, button# r4, enabled r5, result r6, shown r7, id r8)`: arrays
  at +0x188 (button number), +0x1C8 (enabled), +0x148 (result), +0x1D8 (shown), +0x1E8 (id), the count at +0x144.
- A press goes to `MenuButtonSequenceScene`'s result dispatcher 0x0218AAA0 (vtable +0xCC; the page jump table 0x0218AAE8); page 2's
  case switches on the result at **0x0218AEB0 `cmplwi r5, 9`** (jump table 0x0218AED0; above 9 → 0x0218CBB0, the default; result 1
  is Back, 0x0218BA8C).
- The vanilla files show 5 - 6 buttons for any variant. The user's menu shows three (With Friends, Share, Internet Options: buttons 1,
  4, 6, variant 3 or 4), so the user's mod hid With Anyone, Spectate and Conquest/event: in its `wifi.lm` (the buttons' movie clips)
  and/or `ui_button_sequence.bin` / `menu.msbt`. These files are not in this repository.

What was built (0214; every address above checked again in cross_f v288, be400445 and e809477c: the same words, none at a
relocation):

1. **Data** (`tools/add_friend_button.py WIFI_LM MENU_MSBT BUTTON_SEQ OUT`, on the user's own three files, each checked by its sha1;
   `tools/add_friend_button_test.py` checks a build; the package goes to the user, never into this repository):
   - `ui_button_sequence.bin`: the user's table already has ids 0 - 115 (**115 is Smash Run's**, tools/smashrun_menu.py), so the entry
     is **id 116** `[116, 8, 1, 1, 0, 0, 7, -1, 0 x 6]` (msbt `MmenWifi_8`, lm button 7, not leaving the scene, no filter) after the
     last, and page 2's list (group 3, `MmenWifi_`) gets it 9th (count 9).
   - `wifi.lm` (the user's is a UI mod: With Friends `btn_01` (562, 196), Share `btn_04` (562, 396), Internet Options `btn_06` (562, 596)
     in a left column; `btn_02 / 03 / 05 / 07` parked off screen at x > 5000): **btn_07** becomes a copy of Internet Options' button
     (sprite 151) at **(562, 796)** on every frame and keyframe the root places it. Only the sprites on the paths to its icon and
     title are copied (8: anim, base, bg, icon, txt_mc, txt_sel_mc, btn_text_n and the button); the plate, frame and selection pieces
     stay shared, so it highlights as the others do. No texture is touched (the user's wifi `.nut` files aren't needed):
     - the **title** is a text field, a copy of the movie's text character 56 (its font, white stroke, stroke width 2), named
       `MmenWifi_8$3` (the game binds a text field to the msbt label of its instance name), size 60, its origin at the top left of the
       baked titles' left edge (the movie's own text fields sit at the top left of their plates' text bands);
     - the **icon** is a **"+"**: a new shape of two quads (90 x 90, arms 26 thick, centred on the icon spot (-226, 0) of the
       button) whose every vertex samples one texel, the centre of the button plate's own region in atlas 0 (shape 134, opaque), so it
       is drawn solid in the icon's colour (mult 0, add 29: the other icons' dark grey).
   - `menu.msbt`: `MmenWifi_8` "Add Friend", `MmenWifi_8h` "Add a friend with their Friend Code! (Opens Cemu's Smash 4 friends
     window.)" (the help line, "%s%dh").
2. **Cemu** (patch 0214, `Smash4AddFriend.inl`; menus only: no battle code, no cave, the page's own arrays in the game's heap):
   - **B1 0x02C8CE44** (`li r3, 0x34`, after the builder's last `bl 0x029ABC98`): on page 2 (vtable 0x1010F20C, r30) holding the 8
     vanilla entries (ids 13 - 20), when the button param (D = `[[0x102F7188] + 0x24]`; its id map D +0x60 and group map D +0x6C read
     as 0x0218D0DC does) has id 116 with an lm button 1 - 16 that no other entry uses and page 2's group lists 116 9th: the 9th entry
     written directly (0x029ABC68's arrays: button, enabled 1, result **10**, shown 1, id 116; count 9). 0x029ABC98 isn't called: its
     enabled flag (0x02946220) is 0 for an id the game doesn't know. Without the package's bin: nothing added.
   - **P1 0x0218AEB0** (`cmplwi r5, 9`): result 10 with that entry on the page shown: the page **restarted in place** (0x029AB9B8:
     +0x138 = 0, vt +0xDC(1): a new controller, the buttons back in, the cursor on the stored index; the menu BGM request is the one
     already playing), the screen fade back in if the press faded (0x03023ACC), then 0x0218AAA0's epilogue 0x0218CBB0 (no key, no
     page change), and `Smash4Friends::RequestWindow()`: MainWindow's 500 ms timer opens the "Smash 4 friends" window. The press itself
     is the game's (its sound, the buttons' out animation, at once replaced by their in animation). Any other result: the displaced
     `cmplwi` (cr0, unsigned) and on to the `bgt`.
   - **`CEMU_SMASH4_FRIENDS=off`**: the button stays and its press does nothing (the same menu restart, no window) but a note on
     screen ("Smash 4 friends are off"). `CEMU_SMASH4_ADD_FRIEND=off` places neither hook (the button's art stays, inert: result 10 is
     the switch's default).
   - The words: 67 (`s_afWords`, check_gameplay_sites.py's 0214 sites), all or none; another game or another exe: no hook.

**In game, unconfirmed** (only the user can see it): the text field's exact place and size (the movie's text fields carry no box: the
origin is taken as the text's top left, as the vanilla fields' placements suggest), the "+"'s look (the plate's centre texel assumed
opaque), the cursor reaching btn_07 from Internet Options (the cursor casts rays between the buttons' rects; btn_07 is directly below),
the restart's look (the in animation replayed) and the window opening.

## 8. Replacing the bats (stage 2), and what is left of F2 - F6

The point of the Friend system (the user): "eliminate the need of multiple bats". The user also keeps the bats as **test tools**, not
for normal play: "I'm fine with having test bats, but not for normal play. Logs should still be able to be gotten from normal play".

| Bat | What it does today | What replaces it in normal play | Still needed from it |
|---|---|---|---|
| F2 (host / join) | LAN / Radmin address + port, the Smash button's netplay match, the full set of rollback settings, logs zipped | nothing: the Smash button stays local; netplay is With Friends | a test bat (address mode, no iroh) |
| F3 (host / join) | the same through the Online button's own select (`NET_ENTRY=online`, 1-on-1 CSS) | With Friends rooms | a test bat |
| F4 (`F4.bat`, host / join) | iroh with a room invite code typed into Cemu's room window; Host or Join picked at Online | the friends list: a friend's room is joined from the With Friends list; the invite code travels in the presence (stage 2) | a test bat (one-off invite codes, no Friend Codes) |
| F5_probe | the With Friends probe, one PC, its log levels | nothing (a research tool) | a test bat |
| F6 (host / join, `_steam`) | the With Friends room on two PCs (`NET_FRIENDS_PROBE=7`, `NET_FRIENDS_ROLE=host/join`, `ROOM_MATCH=rollback`, `CHECKSUM=1`, the RB guards ...), name prompt, the room window's invite code, logs zipped | **all of it**: Cemu started normally (or from Steam); the role is decided in game (who presses Create Room is the host; whoever joins a friend's room is the guest); the name comes from the Profile screen (0183's setting); logs kept per session and zipped by Save logs | a test bat (fixed role, extra logging) |

Stage 2 (not built in 0213):

1. **The settings preset**: when Friends are on (the default once stage 2 ships; `CEMU_SMASH4_FRIENDS=off` turns it off), `Setting` /
   `StartSetting` gain a third layer under the environment and `smash4_rollback.ini`: the F6 bats' values (the 46 set ones: the RB
   guards, `NET_DELAY=auto`, `NET_WINDOW=6`, `NET_PADS=remap`, `ROOM_MATCH=rollback`, `NET_SUDDEN_DEATH=session`, the checksum and
   gameplay dump at a rate measured to cost no frame time (the session's `s_stCsNs` says; if it isn't free, a sparse rate), ...) minus the
   role and the invite code. A bat or the ini still overrides any of them, so the test bats keep working unchanged.
2. **Roles in game**: Create Room = host (opens a room link, its one-time invite code put into the presence blob, given only to mutual
   friends); joining a friend's room from the list = guest (`s4i_join` with that code). No Host / Join window, no code typed.
3. **The friends in the game's list**: 0172 / 0185's nn_fp answers (`FriendsProbeFriend`, today one made-up friend = the other PC)
   generalised to N: each online mutual friend a friend entry (a stable made-up principal id from the code, the profile's name and Mii,
   the greeting as the comment), with their presence's GameMode, so the game's With Friends list shows "in a room" and its Join works.
   The game's own join then goes through the room link exactly as F6's does today (0190 - 0207).
4. **The lobby's look**: the game's own With Friends screens, Miis and name plates (0196 pictures, 0197 plates) as now.

## 9. The logs of normal play (0213, built)

- **Kept per session**: at every game start (`GamePatch_scan`, before the probe opens its log) the last session's files
  (`smash4_probe.log`, `smash4_checksums.log`, their `.1` rolls, `smash4_net_result.txt`, `smash4_net_replay.bin`,
  `smash4_friends_probe.txt`, `smash4_dump_*.bin`, `smash4_rbdiff_*.bin`, `smash4_gpuseq_*.txt`, `smash4_crash_*.dmp`) move to
  `smash4_logs/sessions/<date-time>/`. The newest 5 sessions are kept, at most 1 GiB in all (the newest always):
  `CEMU_SMASH4_LOG_SESSIONS`, `CEMU_SMASH4_LOG_KEEP_MB`; `CEMU_SMASH4_LOG_SESSIONS=0` turns it off (as before 0213).
- **Capped within a session**: the probe log and the checksums roll at a battle's start once past `CEMU_SMASH4_LOG_CAP_MB` (256 MiB):
  into `.1.log` (one older file each), so a battle's lines stay in one file. The report "130 MB for 29 matches" fits ~55 battles a file.
- **No frame time**: the moves happen before the game's code runs; the roll is a close / rename / open at a battle's start (the
  session's first frame is not timed by the battle).
- **Save logs** (the Friends window): this session's files, the newest earlier session's, Cemu's `log.txt` and `smash4_friends.log`
  zipped into `smash4_logs/smash4_logs_<date>_<time>.zip` (one file at a time, each read whole first, so a log still being written is a
  clean snapshot); the folder opens. In the text files the home folder (either slash, any case) becomes `<home>` and the user name
  `<user>` (in paths, and as a whole word). Crash dumps (`.dmp`) are left out (large; they hold the process's memory): keep them in
  case they're asked for.
- The F bats still zip their own logs (they set nothing new; rotation moves the earlier session's files out of their way).

## 10. Failure cases

| Case | What happens |
|---|---|
| No internet / the relay unreachable | status "no relay reached yet (offline, or blocked by a firewall); trying"; friends offline; Cemu and the game unaffected |
| A friend hasn't added you | "Waiting for them to add your code" (their side shows nothing of yours but a refused count) |
| A typo in a pasted code | refused before anything is sent ("a typo somewhere (the code doesn't check out)"; a short one: "not the whole code yet") |
| A room invite code pasted | "that's a room invite code, not a Friend Code" |
| The same key on two PCs at once | not supported (one identity, two endpoints on the relay: expect the friend to flap between them); don't copy the key to a second PC that runs at the same time |
| The key file deleted | a new code at the next open; friends must re-add it |
| `smash4_friend_key.bin` not a key | never overwritten; the window says why |
| Cemu built without iroh | the window says so; nothing runs |
| The iroh service fails | the status line names the error; the game is unaffected (nothing waits on it) |
| A crash mid-game | the logs stay; the next start moves them into a session folder; Save logs includes them |

## 11. Tests (0213)

- `cargo test --release --locked` in `tools/iroh_spike`: `code.rs` (friend codes round trip, never decode as room codes, typos caught),
  `friends.rs` unit tests (the state datagram), `tests/friends.rs` (three players on a local relay: one-sided pending + refused,
  mutual online with profile / presence, a presence change at once, a stranger refused, no duplicate connections, a restart with the
  same key reconnects, remove → pending; bad codes without network).
- `cemu/tests/run_friends_test.sh CEMU_TREE`: the C++ core (`Smash4Friends.cpp`) of two players in two folders against the local relay:
  key file and code, code checks (own, typo, short, a room code), add in lower case without dashes, pending, mutual online with names,
  greetings, Miis (renamed, CRC fixed) and presence, a room presence, the friends file, removal, restart, a foreign key file kept; and
  `Smash4Logs.cpp` (sessions moved and pruned by count and size, scrubbing). `RB_TEST_ASAN=1` for ASan/UBSan.
- `rollback_store_test` builds `Smash4Probe.cpp` with the log cap included (unchanged results).

0214: `tools/add_friend_button_test.py WIFI_LM MENU_MSBT BUTTON_SEQ` (the user's files: the movie parses and rebuilds, the root last,
F00D's counts, every placement's character, btn_07 the copy at (562, 796), the text field and the "+", every other tag as before; the
msbt's old labels kept; the bin's only changes the entry and page 2's list; two builds identical; a wrong sha1 refused) and
`rollback_store_test`'s TestAddFriend0214 (B1 / P1 on a modelled Online page, param and press; the friends window's request through
`Smash4Friends.cpp`; FRIENDS=off; the other results; the setting; a changed word).

What needs two PCs: real n0 relays and discovery between two homes; the window's states; the Mii and greeting read from a real save;
the room presence from the game's `UpdateGameMode` when one creates a room; Save logs on Windows (paths, the zip, the folder opening).

## 12. Open questions for the user

1. The Add Friend button (0214, the "+" icon): a screenshot of the Online menu with it, and of it selected.
2. Friends on by default (stage 2's preset), or opt-in at first?
3. Incoming requests: show "someone added your code" with their name? (Today: only a count, since a non-friend's profile isn't
   accepted.) Showing a name means accepting a stranger's profile blob.
4. The greeting: the save's (as now), or one typed in the window?
5. A relay of one's own (a VPS) for the group, or n0's public relays (the default)?
