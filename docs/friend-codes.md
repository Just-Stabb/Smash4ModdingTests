# Friend Codes: the With Friends lobby without a server and without bats

Status: **stage 1 built (patch 0213)**: the codes, the friends file, the mutual check, presence and profiles between PCs, Cemu's
Friends window (Add Friend, the list, Remove, Save logs) and the logs of normal play (kept per session, capped, zipped on request).
Stage 1b (the game's Online menu's **Add Friend** button) is **built (patch 0214 + the data package from
`tools/add_friend_button.py`, section 7)**, not yet seen in game. Stage 2 (the friends in
the game's With Friends list, joining a friend's room from it, the bats' settings as defaults) is **built (patches 0215 - 0216,
section 8)**, checked against models here, not yet played on two PCs.

The user's goal: one way to start (Cemu started normally, or from Steam: no bat), friends added once by a code, a friend's room shown
in the game's With Friends list and joined from there, as close to the base game's With Friends as can be done without Nintendo.

Hard rules kept throughout: no Nintendo / Pretendo server is ever contacted; nobody dumps online files (otp, seeprom, certs, keys:
the friend key is Cemu's own, made locally); names and profiles are each player's own made-up ones; nothing adds input delay (the
friends service runs on its own threads and never touches a battle); the host keeps the rules; deterministic gameplay is untouched
(0213 adds no game hook; 0214's two hooks are on the Online menu only: `check_gameplay_sites.py`'s 0214 sites).

## 1. The design in one page

| Piece | Where | What |
|---|---|---|
| The key | `smash4_friend_key.bin` next to Cemu's settings (`%APPDATA%\Cemu`, or `portable\`) | 40 bytes: `S4FKEY1\n` + a random 32-byte ed25519 secret. Made the first time the Friends window opens (0216: at Cemu's start, Friends being on by default). Never sent anywhere; never overwritten (a file there that isn't a key stays, and the window says so). |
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
- **The picture (0225)**: each player's profile picture (0196's 64 x 64 PNG, the one the room link sends the other PC, at most 48 chunks
  of 1100 bytes = 52 800 bytes; in practice a few KB) is far over the state datagram (about 781 bytes) and the room link's datagram (1147),
  so it goes on its own **QUIC unidirectional stream** on the same connection: `S4FI`, version 1, the length (u32 LE), the bytes; at most
  `S4F_MAX_PICTURE` = 64 KiB (`s4f_set_picture` refuses more; the receiver drops a stream that is longer, malformed or from a connection
  that isn't the friend's kept one). Sent once per connection to each friend online (mutual) and again when it changes (an empty picture
  = removed); never to a player who only added the code. A build before 0225 never accepts streams (its connection and datagrams go on
  unchanged), and the datagram formats and the room hello are unchanged. Cemu's Friends poll (`Smash4FriendsWindow.cpp` `UpdateOwn`, 1 s)
  gives the service 0196's current wire PNG (`Smash4ProfileIcon::GetOwnWire`; none with `CEMU_SMASH4_PROFILE_ICON=off` or none chosen);
  `Service::View` fetches a friend's picture only when its count changes (`s4f_friend_picture`) into `FriendView::picture`.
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
- **The greeting**: 0185's read of the save (`Smash4Probe::FriendsOwnGreeting`, filled at With Friends probe level 7, which the
  0215 preset turns on in normal play).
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
     - the **title** is a text field, a copy of the movie's text character 56 (its font; black: 0224, below), named `MmenWifi_8$3`
       (the game binds a text field to the msbt label of its instance name), size 60, its origin at the top left of the baked
       titles' left edge (the movie's own text fields sit at the top left of their plates' text bands), with **its own text box**
       (0222: below);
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
3. **Nothing to install (patch 0221, `Smash4AddFriendAuto.inl` / `Smash4AddFriendData.h`)**: Cemu makes item 1's data itself, on
   the files the game loads, so a player with an unmodded game (the files packed in `dt` / `ls`) or any UI mod (loose files in
   `content` / `patch`, the user's own pack included) gets the button with no package. The data package of item 1 is **still
   accepted**: its files already hold the button's data, so Cemu leaves them as they are (`[af] 0221: ...: kept as it is: ... already
   there`).
   - **The edits** are `add_friend_button.py`'s in C++, with the movie's pieces found in the file instead of the user's numbers: on the
     user's three files the result is that script's output byte for byte (`cemu/tests/run_add_friend_data_test.sh`). The button's
     entry is always **id 116** (0214's B1 looks for it); it is added only when the `MmenWifi_` page lists the game's ids 13 - 20 and
     id 116 and lm button 7 are free. The movie's title is a new text field when btn_06's title is a baked shape (the user's UI mod)
     and btn_06's own text field renamed `MmenWifi_8...` when it is a text field (the game's own movie is expected to be so). A file
     whose layout doesn't fit is left as it is, with one `[af] 0221` line saying why (the button then lacks that part: no art, no
     text, or no entry).
   - **The text is English in every language for now** ("Add Friend" and its help line go into whichever language's `menu.msbt` is
     loaded).
   - **How**: every file's data, packed or loose, is made by the resource module's 0x032DCE14; its stores of the node's block all end
     at **0x032DD2FC** (hooked L), where a node whose path ends in `ui/lumen/wifi/wifi.lm`, `ui/message/menu.msbt` or
     `param/ui/ui_button_sequence.bin` is edited. The edited file is longer, so it goes into a new block allocated as the game
     allocates its own (the node pinned meanwhile), with a 16-byte trailer after it; the old block is released. The node's size field
     stays the table's (a reload and clones read it); **0x032D9010** (hooked S, after Resource::size's read) returns the new size for a
     node whose block is still ours (the param reader parses exactly the size it is given). Other files cost a name compare. No cave,
     no new guest data, deterministic: rollback is unaffected. `CEMU_SMASH4_ADD_FRIEND=off` turns 0214 and 0221 off; 0221 needs
     0214's hooks placed.
   - **Not confirmed without the game's own files**: the vanilla `ui/lumen/wifi/wifi.lm` and `ui/message/menu.msbt` aren't here (the
     game's `ui_button_sequence.bin` is, and gets its entry). The vanilla movie's btn_07 being placed by the root, btn_06 at a position
     with a button above it in its column, and its title being a `Mmen...` text field are assumptions; if any is wrong the movie is kept
     (its line says which) and the vanilla menu shows no Add Friend art.

4. **The title's text box (patch 0222).** With 0214's package or 0221's edit the button showed its plate and "+" but no text (the
   user's game; the log showed all three edits made). The cause is the copied text character's box:
   - **A lumen text character (tag 0x25) has a box.** Its words (tag body): 0 id, 2 placeholder text (symbol), 3 font, 4 colour (a
     colour row: the text's own colour, white in the user's movie; how the colour transforms colour it: 0224, below), **5 a row
     of the bounds table F004** (x0 y0 x1 y1 from the placement's origin), 6 a variable name (symbol 0: none), **8's high half the
     alignment** (0 left, 1 right, 2 centre), 10's low byte **HTML** (+0x140: 0x0325AD28 then takes '<' as a tag's start), 11 the
     size (fctiwz, the integer's low byte: 0x0325A684 - 0x0325A6C0, +0x118), 12 / 14 and 13 the left and right margins (+0x134,
     +0x138), 15 the space between lines. Read by the runtime's text ctor 0x0325A3E0 (the definition from 0x0326E79C; the box through
     0x0326E6A0: the table's first row + 16 x row, **no bound**, kept at +0x11C - +0x128, its width x1 - x0 at +0x12C). **Lines
     break glyph by glyph**, not by word and with no flag: the line breaker 0x0325ABE0, while autoSize (+0x13E, 0 at load) is 0,
     starts a new line when a line that isn't empty plus the next glyph's advance would be wider than width - left - right margins
     (0x0325ADE8 - 0x0325AE04); a box about 0 wide (or less) puts each glyph on its own line. The lines are laid out at 0x0325B0BC
     from the box's top (+0x120; each next one size + word 15 lower), each at x0 + margin (left), x1 - margin - width (right) or
     centred between them; the box's height isn't read again (no clip); 0x0325AF08 resizes the box for autoSize.
   - **The binding**: the text drawer 0x02891A80 copies the text instance's name (the placement's name, kept at +0x28 by 0x0325D074),
     cuts it at each '$', reads the number after the first one as a text style (0x02570BD4, a library call; 0x0289C488: the text
     manager's n-th 0x50-byte style, else its default), and a name starting with 'M' is looked up as a label in the message table
     [0x102F7878] (0x0337A100 -> 0x0289C7F8). So `MmenWifi_8$3` shows menu.msbt's
     `MmenWifi_8`, as the movie's own fields do.
   - **The user's movie** has 51 bounds rows and all 5 of its text characters name **row 96** (0x60), past the table (its UI mod's tool
     rebuilt F004; it bakes its titles as shapes). The runtime then reads the bytes after the table (the actions tag F005) as the box.
     On the user's own file that is about (0, 0, 0, 0); with the "+"'s row added (one row more, so the same row is 16 bytes further on)
     it was **(7.8e-40, -1.1e-25, 2.7e32, -1.1e-22)**: a box 2.7e32 wide and about 0 high, so the centred title was drawn ~1.3e32 to
     the right, off the screen.
   - **The fix**: the new title gets **its own row**, `TEXT_BOX` (0, 0, 480, 75: from its origin to the baked title's right edge, 1.25
     lines), the next row after the "+"'s, and is **left-aligned** (`add_friend_button.py`, `Smash4AddFriendData.h`, the same bytes).
     Its size is `TEXT_SIZE` 60 (word 11; the copied text 56's own is 38), so "Add Friend" is one line: about 320 - 370 units wide
     with stand-in bold fonts (Inter Bold 319, Inter Black 327, DejaVu Sans Bold 367; the game's font, the movie's `2`, isn't here),
     inside the 480 the breaker allows.
     A movie that already has the button's text field whose own text character's box is past the table or not a box (0214's package,
     0221's edit on any file) is **repaired** the same way as it loads (one row, the alignment): on the user's file the result is the
     new output byte for byte. A broken box that other text fields share is left as it is (its line says so).
   - **The movie's other 4 text fields** (22 `MmenInfo_13$3`, 59 / 56 `MmenMain_6$3` in btn_03, 91 / 88 `MmenMain_5$3` in btn_05)
     keep row 96 and are left as they are: none is ever on screen (btn_03 and btn_05 are placed at (5562, 970) and (5788, 970) in
     every frame of the 1920 x 1080 root; text 22's sprite 32 isn't placed anywhere), and with the two rows added their layout is the
     original's within 1e-25 units (row 96 then reads (9.7e-35, 7.8e-40, -1.05e-25, 1.6e31): centred at about -width / 2 from y
     about 0, a glyph a line, as the original's (4.6e-44, 1.4e-38, 7.4e-34, 1.1e-44) gives; the height isn't read).
   - `tools/lm_render.py --msbt` now lays texts out as the runtime does (the box read as 0x0326E6A0 reads it, the alignment, the
     glyph-by-glyph line breaks against width - margins, the colour): the old movie renders no title, the new one "Add Friend" in
     the plate, on one line.

5. **The title's colour (patch 0224).** With 0222 the title showed, but in the reverse of the other titles' colours (the user's game, kit
   0223): light where they are dark when the button isn't selected. Each button's anim (sprite 150 for btn_06) shows txt_mc at its
   label `on` (frame 2, not selected) and txt_sel_mc at `select` (frame 6, settled at 11, stopped at 14), by their placements' alpha
   (colour rows 2 and 0x53); txt_mc's frame action 7 runs `this.btn_text_n` + `_root.initTxtClr` and txt_sel_mc's action 8
   `_root.rvsTxtClr` (the root's functions: `target.transform.colorTransform = new flash.geom.ColorTransform(...)`, initTxtClr
   x 0.886 + 29, rvsTxtClr x -0.886 + 255). The copy keeps all of that (its txt_mc / txt_sel_mc are copies with the same actions, its
   text placed where the baked title was, with the same neutral colour rows 2 / 3); what differs is how a shape and a text take the
   transform:
   - **A shape** (the baked titles: shape 145, atlas 3) is drawn by the shader as texel x mult + add, negative mult and all. The
     titles' glyphs are black: initTxtClr makes them 29, the dark grey the icons are drawn in (mult 0, add 29), and rvsTxtClr 255.
   - **A text** goes through the host's text drawer 0x02891680: its colour row (red, green, blue as 0 - 255; alpha 0x100, the ctor's
     0x0325A660 / 0x0325A6B0) times the transform's mult (8.8, `>> 8`) **clamped to 0 - 255** (+0x6C - +0x6F) and the add clamped
     apart (+0x70 - +0x73), summed and clamped again at 0x028918A8. rvsTxtClr's -0.886 x any colour clamps to 0, so a text is 255 when
     selected whatever its colour; initTxtClr makes colour c 0.886 c + 29. The white title was 255 in both states, white beside the
     others' dark grey when not selected.
   - **The fix**: the title's colour row is black (the movie's first row whose red, green and blue are 0, row 0 in the user's movie,
     else a new (0, 0, 0, 255)): 29 when not selected, 255 selected, the baked titles' colours (`add_friend_button.py`,
     `Smash4AddFriendData.h`, the same bytes). A movie with the button's text field whose text character (placed under no other name:
     the baked titles' copy) isn't black (0214's / 0221's, 0222's) is made black as it loads, into the new output byte for byte (with
     0222's box repair when it needs it); a renamed vanilla title field (shared with btn_06) keeps its colour.
   - `tools/lm_render.py` now runs those colour actions (a frame's `[this.]CHILD` + `_root.FN` CallMethod of a colorTransform
     function), nests colour transforms as Flash does, colours texts as the text drawer does, and takes `--goto anim=on` /
     `--goto anim=select+8` and `--atlas-colour N=RRGGBB` (the user's atlases aren't here): with atlas 3 as black glyphs, btn_06's
     title and the new one are 29 / 255 in both states (0222's: 255 / 255).

**In game, unconfirmed** (only the user can see it; with 0221 also the edit at load time and the button on the game's own menu): the
title's colours (the baked titles' glyphs read as black from the icons' dark grey and the user's report: their atlas 3 isn't here),
the title on its new box (the line's top at the box's top is the runtime's layout; where the font draws its glyphs in the line, and the
font's own look, aren't modelled), the "+"'s look (the plate's centre texel assumed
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

Stage 2 as designed (built in 0215 - 0216: "Stage 2 as built" below):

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

### Stage 2 as built (0215 - 0216)

No exe change and no new hook: 0216 works inside the With Friends hooks 0172 - 0207 already place (the nn_fp HLE answers, the
TaskMatching start / update hooks 0x033A8EFC / 0x033A8F30, 0185's greeting read). `check_gameplay_sites.py` gains five words it
reads (not hooks): the list's Join 0x0217F114 and 0x029DAEB8's copy of the friend record into the controller's +0x404 / +0x408.

**0215: the settings preset.** `Setting` and `StartSetting` read the environment, then `smash4_rollback.ini` (or `CEMU_SMASH4_INI`),
then the preset: the F6 bats' 45 set values without the role and the invite code (the list: cemu/README.md "0215"). A line in the
file with no value (`CEMU_SMASH4_X=`) unsets that setting (the preset's value isn't taken), as `set X=` does in a bat. The preset is
off, and every setting is the environment's and the file's alone, when:
- `CEMU_SMASH4_FRIENDS=off` (environment or file): no friends, and none of F6's settings;
- `CEMU_SMASH4_PRESET=off`: friends on, the settings as before 0215 (for testing one setting against the base);
- `CEMU_SMASH4_PROBE2_OFF` is set in the environment or the file: every F bat sets it (the Steam F6 bats write it into the file),
  so a bat's run keeps exactly the settings it had before 0215.
It is decided once, at Cemu's start (`[0215]` line in `smash4_probe.log`: on, and the count, or off and why).

The logs: the preset keeps F6's `CEMU_SMASH4_CHECKSUM=1` (a checksum every frame) and `CEMU_SMASH4_GAMEPLAY_VALUES=60`. Measured from
the user's F6 logs (about one million battle frames, `smash4_probe.log`'s per-600-frame timing lines): the checksum's cost is 0.057 ms a
frame on average (0.34 % of a 16.67 ms frame; the G checksum about 0.037 ms, GekkoNet's own about 0.048 ms), the median of the
600-frame windows' worst frame 0.16 ms, the 95th percentile 0.4 ms; 5 of 1728 windows had one frame over 1 ms (the worst 7.55 ms,
with the frame's other work, at a session's start). Negligible, so the rate stays every frame: GekkoNet's desync check and the logs
of normal play then catch a desync at its frame.

**0216: the rooms.** When the With Friends level is 7 (the preset's), Cemu has iroh, no `CEMU_SMASH4_NET_FRIENDS_ROLE` is set and
Friends aren't off, the run is in "friends' rooms" mode (`[rm] 0216: the room's matches on the rollback session with the role decided
in the game`):
- **Create Room** (the game's TaskMatching kind 3): this PC is the host. It opens a room of its own on the friends' mux (the same
  iroh room F4 / F6 use, `Smash4Net::IrohRoom`) and its one-time invite code goes into this player's presence blob (v2, below)
  while the room waits for a guest; it leaves the presence when the guest is in, or this PC leaves its room. A room lost before a
  guest is in is made again (a new code).
- **Join** from the With Friends list (kind 5): the friend the game asks for (the controller's +0x404, the friend record the list
  gave; 0223: the list's own Join leaves the friend's gathering at +0x408 and its presence from +0x40C, below) is looked up in the
  friends list; its presence's invite code is joined (`s4i_join` through `IrohRoom::Join`). The game's
  task is held at "still running" (the TaskMatching result 0) while the room connects, then given 1 (joined) as F6's join is,
  or 2 ("couldn't join") when the room failed, was lost or didn't answer in 30 s. A friend in a room without a code (full) gets 2 at
  once. The guest's room closes 2 s after it is out of the game's room.
- **The list**: nn_fp's friend answers (`iosu_fpd`) hold every online mutual friend: the id `PidOfCode` (0x7E + 24 bits of the code's
  FNV-1a, the same on every PC; a player's own id is its code's, so the host's station id is the friend the guest's list holds), the
  profile's name, its Mii (renamed to that name, CRC fixed), the greeting from its save as the comment and the greeting balloon's
  extras, and a presence: a friend in Smash 4 shows in this game; in a room with a code, joinable (0183's made-up gathering, the
  host game's own GameMode fields); in a room without one, full. Offline and pending friends aren't listed (the game's list is of
  online friends here). The friend notifications (6 online / 9 presence changed / 6 offline) follow each one.
- **The rules stay with the host**: the room's matches are 0177 / 0205's, unchanged (the guest takes the host's rules on every match).
- **Pending adds**: a count only, in the Friends window's status (`IncomingLine`: "2 players added your Friend Code: add theirs to see
  each other") and in `smash4_friends.log`. The service counts the codes that connected while not in the list (`S4fStatus.incoming`,
  at most 1000 remembered); their names are never taken.
- **Presence v2** (`"S4R", 2`): v1's state and GameMode, then the invite code (a length byte, at most 100 characters, Crockford base32
  and dashes only; a v2 blob with any other character is refused) and the profile extras (1 byte ok, the +8 byte, the +4 word). A
  v1 blob (0213 - 0215) still decodes (no code). Only a room's presence keeps a code.
- **The F6 bats** (a role set) and builds without iroh: as before (the room window, the role from the bat, one friend: the link's
  other PC).

Lock order (0216): the friends' rooms' `s_frMu` is taken under `s_fpMutex` (the HLE answers), never the other way; under `s_frMu`
`s_fp7Mu` or `s_irohMutex` is taken, one at a time; the pump keeps its own order (`s_fp7Mu` then `s_irohMutex`).

**0223: a host's room shown on the list.** The user's first two-Cemu try of 0216 (the 0221 kit): the host's Create Room opened its
room, but the guest's list kept the host as "Playing Local Battle" with no Join. Offline the game's own presence (`UpdateGameMode`)
never has join flags (the host's log: join flags 0x0, matchmake type 0, game / host / gathering 0, only the app data's [4], the room's
players, 1: the game posts a joinable presence only once a real NEX gathering exists), and 0216 made a room presence only from those
flags, so the invite code never left the host. Now:
- the room this PC hosts is a room in its presence whatever the game's flags: with its code while it waits for its guest
  (`FriendsRoomInvite`), full (`FriendsRoomFull`: the guest connecting or connected) without one, no room once it left (or while a lost
  room is made again); the game's own GameMode fields go with it where it set them;
- each friend's room has a gathering of its own in nn_fp's presence (`RbFrGatheringOf`: 0x47 and the id's 24 bits), with 0216's other
  join fields (flags 1, matchmake type 1, this game, mode 1, the host the friend, app data [0] / [4] under 4): the list's status 0, Join
  on. The presence's change sends notification 6, so the friend manager reads it again; the list rebuilds its rows from that cache at
  its start and every 600 frames with no input for 120 (about 10 s);
- **the list's own Join** (read in the game): WifiViewFriendListScene's state 0xC copies the friend manager's data of the row's friend
  (0x34 bytes, +4 the pid, +0x18 the host, +0x1C the gathering) to its +0x988; the popup's yes (state 0xE) calls 0x029DAF4C, which
  writes the controller's +0x404 = 0, +0x408 = the gathering, +0x40C on the data's first 13 words (+0x410 the pid, +0x424 the host).
  0216's 0x0217F114 -> 0x029DAEB8 is another Join path (a 0x350-byte record's +0 / +4), so 0216 found the friend only as "the one
  friend in a room". The Join now takes the friend whose gathering is +0x408 and whose id is +0x410 (the 44 words checked at each Join;
  not as read: 0216's look-up).

**0237: rooms of 3 - 4.** With `CEMU_SMASH4_ROOM_SIZE` 3 or 4 (4 by default) the room this PC hosts is iroh's mesh mode: its code
stays in its presence while the room has space (`FriendsRoomInvite`: the room waiting or connected, fewer PCs than the size; a PC the
host refused doesn't count, and two friends joining at the same moment both get in while there is space), and the
room is **full** (`FriendsRoomFull`) at the size, or while a guest with a build before 0237 is in it (that room stays two PCs). Who may
join: the host's friends only (they get the code with its presence); the guests link to each other directly through the room (the host
hands out their room codes: not their Friend Codes, and they needn't be each other's friends). A Join while the room is in a match
waits for its end (no 30 s limit then); a guest the host refuses (an older build in a room of 3 - 4, full) gets the game's
couldn't-join and the reason on screen. `cemu/README.md` 0237 has the rest.

### The With Friends list's pictures (0225)

The user (kit 0223): on the guest's list the host's "Room Open" row's picture and its four Players slots were blank white squares
("the profile pictures don't show for friends looking for lobbies. They do show once joining the lobby"). The row's picture and the
Players slot 0 (the host) are `res_pid_<pid>` (the friend's made-up id), the slots 1 - 3 the room's other friends' (the game's own
"no friend" / "no entry" animations when none); 0196 / 0197 answered only this PC's id and the room link's other PC (known only once
joined), so a friend's row fell to the base game's path (no FFL: white). 0225: the picture each friend sends on the friends service
(above) answers its `res_pid_<pid>` in 0196's C1 (`RbPiChoose`: the online friend whose id it is; decoded once and kept by hash,
`Smash4ProfileIcon::FriendPicture`); a friend without one (none chosen, or a build before 0225) gets the placeholder; the other PC's
own 0196 picture still first once the room link has it. No exe change, no hook.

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

0215 - 0216 (`rollback_store_test`'s TestPreset0215 and TestFriendRooms0216, `run_friends_test.sh`'s stage-2 part, the crate's
`tests/friends.rs`):
- the preset: F6_host.bat's own lines parsed and compared with the preset's 45 values (and its empty ones unset); the file over the
  preset, an empty line unsetting, the environment over both, a bat's run (`PROBE2_OFF` in the environment, or in a Steam bat's file)
  without the preset, `CEMU_SMASH4_FRIENDS=off` (environment or file), `CEMU_SMASH4_PRESET=off`, decided once;
- the rooms: four friends (in a room with a code, in Smash 4, in a room that's full, offline): three in nn_fp's list with their ids,
  names, Miis, greetings, statuses and the game's join fields, the notifications per friend; Join: the room joined with the friend's
  code, the game's task held then given 1, 2 after 30 s, 2 at once for a full room, the guest's room closed out of the game's room;
  Create Room: the host's room, its code in the presence while it waits (round trip through the presence blob), none once the guest
  is in, a new room and code when it was lost, none out of the room; an F6 role as before; no iroh: as before;
- the friends service: presence v2 (the code, the extras, a bad character refused, a v1 blob read, only a room's code kept); three
  players: A hosts with its code in its presence, B (mutual) gets it with A's id, greeting and extras, C (added A, not added back) gets
  nothing of A's and A counts one pending add, also with no friend in its list; once A adds C, C gets the code and the count is 0;
  the key made by the poll with Friends on, nothing with Friends off.

What only two PCs show (stage 2): the room opened by Create Room and joined from the list over n0's relays between two homes; that the
game's Join really hands the friend record at the controller's +0x404 (modelled from 0x029DAEB8); the list showing N friends with their
Miis and greetings; the restart of a lost room; the guest's room closed after leaving.

0223 (`rollback_store_test`'s TestFriendRoomShown0223, `run_friends_test.sh`'s presence cases): the host's presence with the game's
flags 0 (a room with its code, full, no room), the friend seeing each over the local relay; the guest's row "in a room to join" (the
status 0, Join on) after notification 6, a gathering per friend; the list's own Join record (0x029DAF4C's) finding the right friend
among two in rooms; a changed word falling back to 0216's look-up. Still for two PCs: the row's Join on screen (while sitting on the list
and after re-entering it), the Join press handing 0x029DAF4C's record as read, and the join itself.

## 12. Questions for the user, and the answers

1. The Add Friend button (0214): **a "+" icon** (as built). A screenshot of the Online menu with it, and of it selected, is still
   wanted.
2. Friends on by default (stage 2's preset), or opt-in at first? **On by default** (0215; `CEMU_SMASH4_FRIENDS=off` turns them off).
3. Incoming requests: show "someone added your code" with their name? **A count only** (0216: the Friends window's status line and
   `smash4_friends.log`; a non-friend's profile is never accepted).
4. The greeting: the save's, or one typed in the window? **The save's** (0185's read; the friend's list comment and balloon).
5. A relay of one's own (a VPS) for the group, or n0's public relays? **Still open**; n0's public relays stay the default
   (`CEMU_SMASH4_FRIENDS_RELAY` names one's own).
