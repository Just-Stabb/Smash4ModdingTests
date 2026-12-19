# Online matches of 3 - 4 players: audit and design (2026-12-14)

Status: **stage 0 read and stage A1 built in 0220** (§10: the readings with their addresses, what A1 built, the measuring run the
user makes); **stage B built in 0237** (§10.4: the With Friends room for 3 - 4 in normal play, what it does, what is approximated);
the rest is design. Base: patches 0101 - 0209 (5703995). This page also takes into account two patches still
being built while it was written: 0212 (each PC keeps its own 60 fps) and 0213+ (Friend Codes: `docs/friend-codes.md` on that branch).
It brings `docs/rollback-4p.md` up to date. That page was written at 0173, before the With Friends room existed (0183 - 0209). Its
stage 1 (the net core: an iroh mesh, GekkoNet with N players, the host's match hub) is built in 0173. Its stages 2 - 4 assumed the F2 - F4
select, and the room flow has since replaced it. Where this page and rollback-4p.md disagree, this page is the newer one.

Words: a **PC** is one Cemu (one human). The **host** is the PC that pressed Create Room. A **station** is a PC in the game's room
(NETROOM's station table, 0 - 3). A **slot** is a battle player (PLAYERINFO / D slot 0 - 7). A **port** is GekkoNet's player handle +
1. A **remote** is another PC as seen from this one. Claims about the exe are marked **proven** (read in both exes, cross_f v288 and
be400445, in the patch or doc cited) or **inferred**. Everything inferred has to be read in both exes, and added to
`check_gameplay_sites.py`, before the stage that relies on it ships.

## 0. In one page

- **Recommendation: a full mesh over iroh, which 0173 already built.** Every PC sends its inputs straight to every other PC, which is
  how GekkoNet works (each PC sends only its local inputs, to every remote: §3.1). Routing guest-to-guest traffic through the host
  adds the host's hop to every guest pair: +1 to +3 frames of rollback for far-apart players (§3.2), or the same number of frames of
  input delay to hide them. That goes against "keeping delay as low as possible". Use the host as a route only as a fallback for one
  pair, and only when it measures faster than that pair's own path (stage A2, optional).
- **The room is the base game's own With Friends room for 4 stations.** The game already handles 4 stations: the station table, the
  records, the slot maps, the all-ready AND over the stations present, the stage draw among 3 - 4 picks, and "full" at 4 in the friend
  list (proven, §1). What assumes two PCs is **our bridge**: one room link, one "other PC", one stand-in, two ports, and 'S' / 's' /
  'E' / 'Q' / 'P' / 'C' / 'b' / 'd' / 'I' sent to "the other PC" (§2). Stage B generalises the bridge to one room link per mesh pair,
  with messages routed by station.
- **Rollback cost is the limit on the slower PC.** logs0209 (2 PCs, about 64 ms round trip, delay 2): the host ran 3.6 rollback batches
  a second, the guest 0.45, averaging 1.9 / 1.1 frames each. With 3 remotes, expect up to about 3 times as many batches (§4). That is
  fine on a host-class PC (a 2-frame batch is about 8 ms). A guest-class PC (re-running one frame costs about 6.2 ms, from 0212's reading
  of the same logs) loses a vsync on every batch over 1 frame. **A 4-player match needs cheaper re-runs on such PCs** (draw side left
  out of every re-run frame but the last), and a measurement of a 4-fighter frame's cost (stage 0) before anything else.
- **Stages:** 0 measure (a 4-fighter battle under the rollback stress on one PC; read the few exe points still inferred). A: the
  N-player battle on a test bat (F4's mesh, the host's set-up for every slot, stand-ins for 3 remotes). B: the With Friends room for N
  (the bridge per station). C: teams. D: spectators (optional). §6 gives each stage's changes, tests and risks.
- **Biggest risks:** the slower PC's frame time (§4); one slow PC or link stalling or slowing everyone (the window); room messages
  delivered during a battle being undone by a rollback restore (§2.3, inferred); the base game's in-battle check of the station count
  when a player leaves (§5.3, to read); per-console words in the fighter entries (E1 / S1) with 4 entries; 6 connections behind NATs;
  test capacity (4 Cemus on one PC can test correctness, not timing).
- **Questions only the user can answer:** §9 (max players, FFA or 2v2 first, teams, spectators, what happens when a player or the
  host leaves mid-match, joining mid-match, one delay for everyone or one per PC, a desync with one of 4 players, direct links between
  guests who aren't friends, CPUs in the room).

## 1. What the base game's With Friends does (the target)

From the readings already in the repo (docs/with-friends-piggyback.md, the README's 0183 - 0206 sections):

| Point | The base game | Source |
|---|---|---|
| Players | up to **4 stations**. NETROOM's station table holds 4 entries of 0x14 bytes at NETROOM +0x60. There are 4 station records of 0x3A18 bytes at R + 4 + station x 0x3A18. The slot -> station maps are R +0xE867 / +0xE86B + slot, slot < 4. lib::net's session object has 16 member entries | proven (piggyback 9, 15; 0183) |
| "Full" | the friend list's classifier 0x029CED14 gives a room with app data [0] / [4] of 4 or more the status 2 / 3 (full, Join grey) | proven (0185) |
| Who can join | only a room **whose host is my friend**. The classifier needs "a gathering, joinGameMode & 0xF == 1, its host a friend online in the list". A friend sitting in someone else's room isn't joinable unless that room's host is my friend too | proven (0185's reading) |
| Online limits | no 8-Player, no Special Smash, 4 players at most; game chat and taunt messages in rooms | docs/online-menus-research.md 5 |
| Flow | Create Room; friends join (0x8D -> the host's 0x8E to all, 0x029EBD0C); the room's character select (phase 4: each console's own player in place 0, the others in slot order, 0x02868E0C); the stage select (phase 5) for everyone, or only the chooser (0x0301B858, 0195); the waiting stage (phase 7: each PC practises alone; 0198); the all-ready gate (the waiting stage's start machine, states 1 - 9); the battle (phase 9, battle mode 2, 0192); the results; back to phase 4 together (0190) | proven |
| All ready | every wait is 0x029EF2A8(NETROOM, mask) on the **host's record +0x138**. The host makes it as the AND of +0x126 over the stations present (0x029E37EC, `cmpwi r3, 2` at 0x029E3834) and sends it in its 0x9A. So the gate already covers 2 - 4 stations | proven (0194) |
| Stage | Choose: the most-picked stage wins, a tie is drawn by the game's xorshift (0x029E9D38). With 2 players: the same pick wins, otherwise 50 / 50. 0195 adds Loser's / Host's Pick and Player Random (with 3 - 4 picks, one station's pick drawn uniformly by the host: F2, tested but never reached yet) | proven |
| Rules | the host's. The base game hands the Rules to the last match's loser (host record +0x14F, 0x029E9A14); 0205's R1 keeps them with the host | proven |
| Leave | NETROOM's "station left" 0x029EBAFC -> R's "a player left" 0x029E450C (the panels, the host-only slot and rule reassignment, the slot data cleared). A guest whose host left gets the network error 0x029EB730(-0x3EB). NETROOM also has a **host change** (0x029EBFC4 -> R's host migration 0x029E79DC), which 0183 - 0191 called by mistake; when the base game uses it is not read | proven for the calls (0192) |
| Spectators | **none in With Friends.** The Online menu's Spectate (`WifiWatchSequenceScene`) bets on uploaded replays served by Nintendo's server; it isn't live watching | docs/online-menus-research.md 1, 4 |
| CPUs | none in With Friends rooms (inferred: the room's select has no CPU panels; 0156's CPU panel was the F2 / F3 path's placeholder) | inferred |
| Teams | With Friends is believed to offer team battles (the D slot's team byte +5 / +0x1D, PLAYERINFO +5, the results' team ranks RESULT +0x12688: docs/room-design.md 1.2, 1.5). **Where the room keeps the team rule (among the host record's rule bytes +0x154 - +0x16B?) and how a station picks its team in the room's select is not read** | inferred |
| A player leaving mid-battle | 0x029F2200 has **no** per-frame station-count check (its +0x1C / +0x3F compare runs only at state 4's entry); NETROOM's "station left" 0x029E450C writes R only (panels, slot data, the rule chooser), posts no network error and doesn't end the battle. What does end it is a lost session (0x029EF804's check, every frame: With Friends 0x029F07F0(obj, 2), else NETROOM's error -0x3EB), §10.1 | proven (0220, §10.1) |
| Joining while a battle runs | not read (inferred: the joiner waits in the room's select or waiting stage until the others come back; the app data's [1] bit 2 marks "full") | to read |

So the game's own screens, gates and decisions already handle 2 - 4 stations. Our job is the transport under them (the bridge), the
battle under rollback, and the per-console words (pads, numbering, entries) the bridge fixes up today for exactly two PCs.

## 2. Inventory: every place that assumes 2 players

Grouped by layer. "N" means 3 - 4 PCs. The F2 - F4 probe paths (the Smash / Online select, 0147 - 0166) are listed in
docs/rollback-4p.md's "The probe" table and are only summarised here (2.8). The room is the route that counts.

### 2.1 The net core (Smash4Net): mostly done in 0173

| Where | Today | For N |
|---|---|---|
| `GekkoSource::Init`, `Link`, `AdapterSend` / `AdapterReceive` | 0173: N actors, one `Link` per remote, address = slot + 1 | done. **But the room path (0189) builds a 2-player config on the room link's single mux** (`RmmSessionCfg`, Smash4Probe's `s_netCfg.players = 2`): it has to fill `Config::peerMuxes` from the room's mesh (one mux per station) and `localSlot` from the room |
| `Session::Agree` / `AgreeMesh` | 0173: every pair compares descriptors. 0177 / 0199 / 0201 takes (`rulesTake`, E1, S1) run per link | the takes must be the **host link's** only: a guest takes the host's rules, entries and records, then re-sends its descriptor to every link (AgreeMesh already re-sends the descriptor when one link changes it). Guest-guest links only compare. The "swapped words" rule (E1 / S1: a word swapped between the two entries gets this PC's own player's value) becomes "every human entry gets the value its own PC has" (§2.6) |
| `Session::Hold` / `HoldMesh` | 0173: the host decides one delay from the slowest pair | the room path skips the hold when the room's round trip is stable (0189's `presetRttMs`, the host-guest pings only). For N the room pings must cover **every pair** (each guest pings every other guest over its mesh link and reports its worst to the host, as HoldMesh's `R` does) |
| `Session::LateCatch` (0143) | 0173: every remote port | done |
| Desync | 0173: GekkoNet's `GekkoDesyncDetected` names the remote handle; the session ends | see 2.6 |
| A leave | 0173: `LeaveMode::Play`, the leaver's input neutral from the agreed frame. **The room's 0190 calls `Session::Abort` on the room link's loss**, which ends this PC's session | with N, a lost link to one guest must not abort the session: it is GekkoNet's leave (play on), §5.3 |
| `GekkoSource::Ping` / frames ahead | the slowest remote's; `gekko_frames_ahead` = the **max** over remotes (game_session.cpp `FramesAhead`) | 0212's own pacing asks for a catch-up when frames ahead is -0.75 or lower. With N, the max hides a PC that is behind one remote and ahead of another. The pacer needs the **min** over remotes: a per-remote advantage accessor in GekkoNet (a small change to the pinned 5d7b05c), §4.4 |
| `Smash4Net::MAX_PLAYERS` | 4 | the game's limit too (§1) |

### 2.2 The room link and the bridge (0180 - 0185, 0191, 0192)

| Where | Today | For N |
|---|---|---|
| The room's iroh connection | one: the F4 bats' room, kept for the Cemu run (0183). The host's `IrohRoom` is not in mesh mode | the host opens its room in mesh mode (`maxPeers` 3, 0173's `Mesh`: slots by join order, the roster 'Y', the report 'K', the later guest dials the earlier ones on CH_MESH). One `Mux` per remote PC |
| `s_fp7Link` / `s_fp7Mux` / `s_fp7Peer` (Smash4Probe.cpp ~29968) | one `RoomLink` (CH_ROOM = 4, "S4RL" v1, reliable and ordered, 8 s timeout), one peer record (pid, name, Mii, greeting, presence, picture hash) | an array per station: a `RoomLink` on CH_ROOM of every mesh pair, and a peer record keyed by pid. The pump (`RbFp7Pump`) reads every link |
| The send hook 0x033949DC (0180 / 0183) | the game's types 0x7F and up go "to all", "to the host" (this PC a guest), or "to a station that is the other PC's id" | routed by destination: to all -> every link; to the host -> the host's link; to station X -> the link whose peer pid is X; anything else is kept (logged). Pia is a mesh too (inferred), so a guest's "to all" (its 0x9A ready flags, its 0x92 record) goes straight to every PC |
| The inbox (`s_fp7Inbox`, 0183 / 0191) | one queue. Delivered when `m.src == s_fp7Peer.pid` ("the sender isn't in this PC's room" otherwise). The head is retried for 3 s; a guest's messages wait for its join state 2 after the host's 0x8E | one queue per sender (each sender's order kept, as Pia's), delivered round robin; the "together" test becomes "the sender is a station of this PC's room". 0191's join wait stays (the joiner waits after the host's 0x8E) |
| **Delivery during a battle** | `RbFp7Frame` delivers room messages every frame, battles included. A delivery writes NETROOM, which lives in a heap inside the rollback store (**proven in 0220**: NETROOM at 0x129904C0 in the field logs lies in the root region 0x11039068 - 0x2E000000, §10.1) | **a restore can undo a delivered message, and the re-run won't deliver it again.** With 2 PCs, little room traffic happens mid-battle. With N, a joiner, a guest's leave or a mid-battle 0x92 / 0x9A from 3 PCs make it likelier. Either hold the inbox while a rollback session runs (deliver at the battle's end), or prove NETROOM is outside every region a restore puts back. **Stage 0 checks which** |
| The friend list (0172 / 0183 / 0185 nn_fp answers, `FriendsProbeFriend`) | one made-up friend = the other PC; notifications 6 / 9 for it | every connected PC (and, with Friend Codes stage 2, every online mutual friend) is a friend entry with a stable pid; the presence's app data (the game's own UpdateGameMode: players, full) shows 3 / 4 and full as the game does |
| The session block (0183) | guest: members the host and this PC; the host gains the guest as a member | every station a member (16 entries exist) |
| Principal ids | made-up, one per Cemu; the station id = the pid | must be unique in a room. With Friend Codes: derived from the code (0213's design, "a stable made-up principal id from the code"); a collision refused at the join |
| A dropped link (0183 / 0192) | the game's station left 0x029EBAFC for the other PC's station; a guest whose host went gets -0x3EB | per station (already a per-station call). Outside a battle as today; during a battle, deferred (§5.3) |
| `RbFp185OwnProfileLocked`, the hello's tails (0185 greeting, 0196 picture hash) | sent to the other PC | sent on every link |

### 2.3 The messages on the room channel

| Msg | What | Today | For N |
|---|---|---|---|
| 'H' | the bridge's hello (pid, room state, its host, name, Mii; 0185 presence and greeting; 0196 picture hash) | one per link | one per link (unchanged); the receiver keys it by pid |
| 'G' | a game message (type, flags, dest, src, seq, data) | to the other PC | routed by dest (2.2) |
| 'R' / 'r' | the room's timed pings (0189), unreliable datagrams | host <-> guest | every pair; each guest reports its worst median to the host (for the delay, 3.4) |
| 'S' / 's' | the match start (0189 / 0190 / 0195): k, seed, clock seed, **port1 / port2**, the rules (4 bytes) and hash, the delay, the serial, the stage choice | host -> the guest; the guest's 's' after its rules check | host -> every guest. 'S' carries **the port of every station** (the room's slot map: station -> PLAYERINFO slot -> GekkoNet port), not port1 / port2. The host's mark waits for **every** guest's ok 's' (0189 waits for one). Each guest's rules hold (0190's D1 at state 8) is its own |
| 'E' | the match's end (k, the result, the first frame's checksum) | both ways; the two checksums compared in the log | every guest -> the host and the host -> every guest; the host compares all N |
| 'Q' | quit back to the select (0187 / 0190 / 0194; [10] alone / both) | to the other PC; `PerPlayerHold` marks "the other" away | to every PC; the staying PCs hold a **set** of away stations, and the hold ends when every away station's 0x20 is back. The 20 s bounds stay per station |
| 'P' | the host's stage plan (0195: mode, chooser station, match number, serial) | host -> the guest | host -> every guest (already per station; the overlay text "the other player (station 1)" is per station) |
| 'b' / 'd' | Minecraft World's biome request / decision (0188) | the guest's request -> host; the decision -> the guest | each guest's request -> host; the decision -> every guest (the host decides from the winning block, unchanged) |
| 'C' | this PC's player's name tag and controls block (0197) | to the other PC; "both players' records armed" at M1 / P1 | to every PC; every human slot's record armed (0150's hook 0x030B97A0 installs by slot: general) |
| 'I' / 'i' | the profile picture (0196), datagrams, never during a battle | to the other PC | to each PC that doesn't hold it (per link, as now); the receiver's cache is keyed by hash already |
| 'Y' / 'K' / CH_MESH 'H' / 'A' | 0173's roster, report and mesh hello | F4's mesh only | used by the room's mesh too |
| The netplay hello's version | 0101-0206 (protocol) | | a stage-B build changes the room protocol: bump it, so an older PC can't sit in an N room |

### 2.4 The room's battle (0189 - 0206)

| Patch / hook | Two-player assumption | For N |
|---|---|---|
| 0189 M1 (0x021791A4), the mark | marked when the host has the guest's 's' / the guest has 'S' (2.5 s at most) | the host: every guest's ok 's'. The rest unchanged. A guest that isn't ready gets the base game's lockstep battle (logged), so with N "not marked" on one PC means the match can't run: refuse it (0200's R1, the game's communication error on every PC) |
| 0189 / 0192 L1 (0x02FF298C), the arming seed at mode 2 | none | general |
| 0189 "the room link's host port 1, guest port 2, PADS=remap" | two ports | the ports from 'S' (2.3) |
| **0192 P1 (0x02FC23BC), before the input copy** | "the other PC's player on the stand-in": this PC's slot keeps its pad, **the one other human's +9 = the stand-in** (`CEMU_SMASH4_NET_OTHER_PAD` auto 3, kpad1) | each remote human's +9 = its own stand-in: kpad1 / kpad2 / kpad3 (pad indices 3 / 4 / 5) in station order. The local human on `CEMU_SMASH4_NET_LOCAL_PAD` (auto 2). `RmmSessionPads`' check per slot |
| 0197 H1 (0x03015958), 0198 H2 (0x03012E0C), the numbering | "the host's slot 0, the others 1, 2, .. in slot order": already written for any count | general. The late check at M1 / P1 compares every entry |
| 0198 H3 (0x0222E638), 0205 R2 (0x02A48650), the places' pads | "on a console whose own numbering differs (the guest), an entry numbered the host's way puts its pad at this console's own place". Place 0 = own pad, place 1 = the stand-in | every guest's numbering differs (own-first in the room's select, host-first in the battle). The map is a permutation per console: own player -> place 0; each other human -> its own-first place, with that player's stand-in pad. Read the select's place -> station map (0x029098C4) to confirm (inferred) |
| 0199 E1, the entries' take | "a word swapped between **two** entries (A / B here, B / A there) gets this PC's own player's value in both" (the per-console "this is my player" marks: e1 +0xA4, +0xB0, +0x13C, +0x9E4) | with N entries: every human entry gets the value its own PC has for it. That is the "local" mark, the same on all PCs, the shape of F2's local-on-both match. `TakeableDiff` and `RC_ET_MAX` (96 words) apply per link with the host's descriptor first. More entries means more words: watch `RC_ET_MAX` |
| 0200 R1, a refused room battle | "the other PC refuses too" | every PC refuses (each sees at least one link refuse). With N, one pair refusing must take the whole room to R1 (the host tells the others in 'E' with a refusal flag; inferred need) |
| 0201 G1 (0x02FF28D0), the start gate at session frame 60 | none (frame-based; `room.gate` compared) | general |
| 0201 S1, the start state | per link, the "swapped" rule as E1 | as E1 |
| 0203 B1 (0x029F348C), the local start sync | +0x1C (the expected stations' mask) checked against +0x3F (present) | general; the WARNING line will say if a station is missing |
| 0204 I1 (0x02FCA76C), the local pads | "the host's port 1 kpad0, the guest's port 2 kpad1" | general once the stand-ins are per remote (above) |
| 0205 R1 (0x029E9A14), the host keeps the Rules | none | general |
| 0206 E1 / E2, the end in the records' flags | "a frame whose records (**either** port) carry the end" | any port; general (one player's "End the battle" ends it for all, as the base game's type 7 to all stations does, inferred) |
| 0195 G (0x02FBC420), the loser | the result bytes of the human slots | general (the highest result byte; with teams see 5.2) |
| 0188 H10 / H11, 0209 B1 - B4, 0208 | none | general |
| 0158 Sudden Death (a new session at the transition) | 2 ports | a session of all N PCs (the players not in Sudden Death still exchange inputs; they don't play) |

### 2.5 Pads and stand-ins

| Where | Today | For N |
|---|---|---|
| `CEMU_SMASH4_NET_PADS=remap` (0147) | own pad on its port, one stand-in for the other | own pad on its port, one stand-in per remote human |
| The stand-in kpad1 (`OTHER_PAD` auto 3) | one | kpad1 - kpad3 (pad indices 3 - 5). A Wii U has 4 KPAD channels: with the local player on kpad0 or the GamePad, 3 remotes fit exactly (the game's own limit of 4) |
| 0155's virtual Controller 2 (CafeSystem.cpp, `VirtualStandinWanted` / `OnVirtualStandin`) | one Wii U Pro Controller with no device on the first free Controller number | Controllers 2 - 4 made the same way. A KPAD channel is read only once its connect callback ran (0x033712E0, proven for 0155's sites), so each one has to exist before the room's select. A player who set Controller 2 themselves (a keyboard) keeps it as the first stand-in |
| `RemapWords` (Smash4Net.cpp 438): the stand-in must be the same kind of controller as the other side's own | "Controller 1 and Controller 2 must both be Wii U Pro Controller" | per pair: this PC's stand-in for player i against player i's own pad. Everyone on an emulated Pro Controller (the beta's rule already) keeps it simple |
| `s_netPort[2]`, `s_netRest[2]`, `s_netPortDelay[2]`, `RbFrame::netIn[64]` (2 x 32-byte records) (Smash4Probe.cpp 19890, 3788) | two ports | arrays of 4; `netIn` 128 bytes (rollback-4p.md lists every reader) |
| 0160 / 0161 / 0166 (the select's pads and places put back after the results) | two places | every place (0205's R2 covers the room's) |

### 2.6 Compares, checksums, desyncs

| Where | Today | For N |
|---|---|---|
| 0147's match compare (the descriptor at the battle's first frame; `Compare`) | two descriptors, `players` / `controls` / `pads` keyed P1 / P2 | every pair (AgreeMesh); the keys per slot (P1 - P4). 0149's controls, 0152's player-number key and 0199's `~pi.P<n>` / `g.e<i>` are already per slot |
| `MatchHelloCompare` | 0173: two joins with different `slot` keys allowed | done |
| The first frame's checksum in 'E' (0189) | compared between the two | the host compares all N (2.3) |
| GekkoNet's desync detection (`SessionIntegrityCheck`, every remote's health checksums) | "a desync with player N", the session ends | when A disagrees with B only, the others agree among themselves. Two choices (§9 Q9): **end the match for everyone** (as now; simplest; 0200's R1), or **drop the odd PC out by majority** (3 - 4 PCs: the one that disagrees with all the others leaves the session; its fighter stands still for them; it plays on locally with a "this PC desynced" notice). Stage A: end for everyone. logs0209 had 3 desyncs in 28 two-player matches; with 4 fighters there is more state that can differ |
| `UserData` / replays | `[port1]` - `[portN]` (0173); `Replay` reads two | stage A: a replay of N |

### 2.7 Start machine, rematch, quit, leave

| Patch | Today | For N |
|---|---|---|
| 0187 H1 (0x02859890): Quit in the waiting stage -> 9, the room kept | per PC | general |
| 0190 D1 (0x02FDC2A0, the start machine's `bctr`), `HoldFor` | holds a state while "the other's quit is known" | a set of stations (2.3 'Q') |
| 0194 C1 (0x029EF26C: the exit's clean-up mask 0x8F0), `PerPlayerHold`, `ResetAway` | "the other PC" away; its 0x20 drop / return | per station; the PC waits until every away station is back; the game's own gates (the host's state 1, a guest's state 3) do the rest |
| 0190 / 0194 `RulesTake` (`CEMU_SMASH4_ROOM_RULES_HOLD`) | the guest holds until its copy of the host's rules agrees | every guest, each on its own |
| 0190 the rematch | every match a new session on the same room link, k + 1 | the same over the mesh |
| 0190 / 0192 a leave mid-match | the room link lost -> `Session::Abort` (the session ends at once), the battle plays on locally, then the game's station left | **not** `Abort` with N: GekkoNet's leave (the others play on, §5.3); NETROOM's station left deferred to the battle's end |
| 0206 a pause-menu end | ends on both | ends on all (2.4) |

### 2.8 The seed

`Smash4Net::MatchSeed(hostSeed, epoch, k)` with `RoomSeed(the host record's +0x654, the host's room link epoch, k)` (0190). The
host decides it, 'S' carries it, and every guest takes it as it is: general, except **"the host's room link epoch"**, which is one
link's (each `RoomLink` has its own epoch). For N it has to be one room-wide value: the host's own room run (0173's room id, or the
host's Cemu-run nonce). Every guest takes it from 'S'. `RoomClockSeed` / `RoomRearmSeed` and 0188's biome part are unchanged.

### 2.9 Pacing (0186, 0212)

- 0212's `OwnPacer` (each PC its own 60; the PC behind catches up with an extra vsync; only the window makes the PC ahead wait, its
  clock stretched 2 % a wait) works per PC. Its "local" signal (`ClockLagMeter`, its own frames behind its own clock) doesn't depend on
  the other players. Its "net" signal is GekkoNet's frames ahead, the **max** over remotes (2.1): with N it must be the min (behind any
  remote = catch up).
- GekkoNet stalls when **any** remote's input is the window (6) behind (input.cpp: each remote's buffer predicts only within its
  window). So with N the fastest PC waits for the slowest one, and 0212's stretch then runs every other PC at the slowest PC's rate.
  That is inherent to rollback, not to the topology.

### 2.10 Already general (nothing to change)

0193 (the keyboard's word filter), 0196's C1 texture path (the picture per station once the peer records are per pid), 0199's F1 (the
friend heart hidden), 0201's G1 / T1, 0202 (the cheaper save / restore), 0203's B1, 0204's I1, 0207 (settings from the file), 0208
(item kinds kept loaded), 0209 (the music pick from the mod files), 0165 (transformations), 0145's countdown (frame-based; 0201 moves it).

### 2.11 The probe's F2 - F4 paths (0147 - 0166, 0173)

As rollback-4p.md's "The probe" table: `s_netCfg.players = 2`, own = Join ? 1 : 0; `RbNetSetPorts(h1, h2)`; `RbF2PickSend` /
`RbF2PickMerge` (the guest's pick into P2); `RbF2DrawPick(host, guest)`; `RbF2Panel` (0155 / 0156: the other player's panel as a CPU
placeholder in P2); `RbRres` (0147, the results: only the local human confirms); the room window (0162 / 0164: one code, one guest);
0157's select (`CEMU_SMASH4_NET_CSS`: 1on1 by default, Normal for more than 2). **Stage A uses this path as a test bed** (§6). Normal
play never goes through it again (Friend Codes stage 2 makes With Friends the only netplay route).

### 2.12 Tests and bats

| What | Today | For N |
|---|---|---|
| `iroh_link_test.cpp` | 0173: rooms of 3 and 4 in memory (`MemNet`, loss, reordering), GekkoNet battles of 3 and 4 (500 frames), a leave, a desync named, three real iroh rooms through the local relay; `TestRoomLink` (one pair) | `TestRoomLink` per mesh pair; the room channel's routing over a mesh of 4 |
| `rollback_store_test.cpp` `TestFriendsProbe0183` and the room tests (0187 - 0206: `rbtest_019x_*.log`) | "the other PC modelled on the far end of an in-memory link (its own Mux and RoomLink)" | N far ends: 2 and 3 modelled PCs, the routing, the per-station holds, 'S' to all with the ports, the E1 rule for 4 entries, the deferred station left |
| `net_mapping_test.cpp` `TestMesh0173` | the mesh's wire messages | the 'S' with N ports, the per-pair pings, the min frames ahead |
| `check_gameplay_sites.py` | every hooked word | the new reads (teams, the in-battle station check, the place map) |
| Bats | F4 (`F4.bat`, host / join, `CEMU_SMASH4_NET_PLAYERS` 2 - 4 read, the match still played by 2), F6 (`F6_host` / `F6_join` / `_steam`: one role each, logs zipped as F6H_ / F6J_) | a test bat for stage A (`F7_host` / `F7_join`: F4's iroh mesh, `CEMU_SMASH4_NET_PLAYERS=3/4`, the guest's slot shown); F6 for stage B with `CEMU_SMASH4_NET_PLAYERS` and a **per-instance log name** (two guests in two portable folders on one PC each zip their own folder's logs; name them `F6J2_` / `F6J3_` from the slot the roster gave). Normal play has no bat once Friend Codes stage 2 ships (`docs/friend-codes.md` 8) |

## 3. Network topology

### 3.1 GekkoNet with N players (read: HeatXD/GekkoNet 5d7b05c, GekkoLib/src)

- **One `GekkoGameSession` of `num_players` actors**: `gekko_add_actor` gives handles in the order added (locals and remotes share
  the 0 .. N-1 range, game_session.cpp 147 - 164); spectators come after them (`num_players` .. `+ max_spectators`). A remote needs an
  address. "Disconnecting a remote actor drops every actor which shares its address" (backend.cpp 459), so each remote PC gets its own
  address (0173: slot + 1).
- **Inputs go straight from each PC to each remote**: `SendPendingOutput` sends, for each remote, `SendInputsToPeer(peer)` with this
  session's **local** inputs only (backend.cpp 99 - 147, 1430). Nothing in a game session forwards one remote's inputs to another
  remote. **GekkoNet's topology is a full mesh.** A host relay would have to live below it, in our adapter (a link to player j that
  goes through the host's mux): GekkoNet wouldn't know.
- **Spectators are the only relay**: a player's session sends spectators the confirmed inputs of **all** players
  (`SendSpectatorInputs`, `AddSpectatorInput` packs `input_size x num_players`), held back by `spectator_delay`. A spectator added after
  the start needs a **state** (`state_size` > 0; `PrepareSpectatorStates` sends a confirmed save). Ours is about 780 MB of Cemu memory
  and isn't portable, so for us **spectators can only join at frame 0**.
- **Combining N remotes**: each remote has its own input buffer and prediction window (`SetInputPredictionWindow` per remote). A frame
  advances only when every remote can be predicted within the window (input.cpp 231 - 249): one remote 6 frames behind stalls the
  session. A rollback goes back to `GetMinIncorrectFrame`, the earliest wrong prediction of **any** remote (sync.cpp 138), so late
  inputs from several remotes in one update cost one rollback, as deep as the earliest.
- **Frame advantage**: each remote's `adv_history` (local advantage = current frame - the last frame received from it + delay;
  remote advantage from its acks). `gekko_frames_ahead` returns the **max** over connected remotes (game_session.cpp 272 - 287). There
  is no per-remote or min accessor.
- **Delay**: `gekko_set_local_delay(player, d)` is per local player, so each PC sends its inputs d frames ahead. Different PCs may use
  different delays (the probe already keeps `s_netPortDelay` per port and exchanges each side's delay in the hello).
- **Disconnects**: `AddDisconnectedPlayerInputs` gives the player who left neutral input from the frame the remaining PCs' claims agree
  on (0173's leave). `gekko_set_disconnect_timeout` defaults to 5000 ms.
- **Desync detection**: every PC sends its health checksums to every remote (`SendDataToAll`) and compares per remote
  (`SessionIntegrityCheck`): the event names the remote handle.
- **Bandwidth**: logs0209's links carried 5 - 10 kB/s each way (GekkoNet's inputs plus 0143's side datagrams). A 4-PC mesh is about
  3 x that per PC: about 25 kB/s each way. Negligible.

### 3.2 Full mesh against a host relay

One-way time from PC i to PC j:

- **mesh**: `d(i,j) / 2` (d = the pair's round trip), over the pair's own path (direct, or iroh's relay server when the NATs refuse
  a direct path);
- **host relay**: `d(i,H) / 2 + d(H,j) / 2 + f`, where f is the host's forwarding time: under 1 ms if forwarded in the receive thread,
  up to a frame (16.7 ms) if forwarded at the host's GekkoNet update.

The rollback depth a PC sees from remote j is about `one-way(j) / 16.67 + frames ahead - delay` frames (0145's rule; 0212 keeps
frames ahead near 0), and every PC rolls back as deep as its **worst** remote. An example room (round trips in ms: H-A 40, H-B 60,
H-C 90, A-B 50, A-C 80, B-C 100), at delay 2:

| Pair | mesh one-way | relay one-way (f = 1 ms) | depth, mesh | depth, relay |
|---|---|---|---|---|
| A - B | 25 ms (1.5 frames) | 51 ms (3.1) | 0 | 1.1 |
| A - C | 40 ms (2.4) | 66 ms (4.0) | 0.4 | 2.0 |
| B - C | 50 ms (3.0) | 76 ms (4.6) | 1.0 | 2.6 |
| H - any | the same either way | | | |

- Every guest pair pays the host's hop. In this room the relay adds 1 - 1.6 frames to every guest pair's rollbacks. To hide it instead,
  the delay would have to go up by the same 1 - 2 frames (17 - 33 ms of input delay for everyone): **the trade the user ruled out**.
- On the slower PC each extra frame of depth is another 6.2 ms per rollback batch (§4). It decides whether a batch fits in a frame.
- In one city (every round trip 20 - 30 ms) both stay under the delay of 2 and there is no difference. The relay only hurts when the
  players are far apart, which is exactly when it hurts most.
- A relay also makes the host a single point of failure for every input, and a hitch on the host's PC (shader compile, a lost vsync)
  delays every guest's inputs to every other guest.
- **Connections**: the mesh needs N(N-1)/2 iroh connections (3 for 3 PCs, 6 for 4); the relay needs N-1. Each mesh pair tries a direct
  path through the NATs, and falls back to n0's relay servers on its own (0162 / 0173). A pair that goes through iroh's relay pays that
  detour (+10 - 60 ms, inferred). There, routing through the host (which may have direct paths to both) **can be faster**. That is
  the only case where a relay helps.

### 3.3 Recommendation

1. **Full mesh for the battle** (0173 as built): GekkoNet's own model, the lowest latency for every pair, no single forwarding point.
2. **A per-pair fallback route through the host** (stage A2, only if field data asks for it): each pair measures its own path and the
   path via the host (the room pings, 2.3), and a pair whose direct path failed (iroh's relay) and is slower than via the host sends its
   battle datagrams through the host's mux, forwarded in the host's receive thread (f under 1 ms). GekkoNet doesn't change (the link
   to player j just has another route).
3. **The room channel on every mesh link too** (Pia's own model: a guest's "to all" goes straight to everyone). The host-authoritative
   control messages ('S', 'P', 'd', 'E') go host -> guest as now. Room traffic isn't latency-critical, so a host star would also work. The
   mesh links exist anyway, and routing by station keeps the game's message order per sender.
4. **Mesh.Ready** (0173: every PC reaches every other) gates the room's battle, not the room itself: a joiner can sit in the room's
   select while its guest links come up. A pair that can't connect at all blocks the battle (the start isn't marked), with a message
   naming the pair.

### 3.4 The input delay with N

- Today (0145 / 0189): auto, 2 - 6 frames, the fewest that leave at most 2.4 frames of the one-way trip to rollbacks: **2 up to a round
  trip of about 147 ms**. Both PCs use the host's decision.
- rollback-4p.md's decision (2026-12-11): the host decides **one** delay for everyone from the slowest pair. With the user's newer
  priority ("keeping delay as low as possible is very important") the alternative is **one delay per PC, from that PC's own slowest
  link**: a PC whose links are all short keeps 2, and only the far player sends its inputs earlier. GekkoNet supports it (3.1), and the
  probe keeps a delay per port. It only differs when some pair is over about 147 ms round trip; below that everyone is at 2 either way.
  §9 Q8.

## 4. Rollback cost with 4 players

### 4.1 What logs0209 measured (two PCs, 28 room matches, delay 2)

From the `[rb] session N totals` and `[net] the GekkoNet session ends` lines of `F6H_smash4_probe.log` / `F6J_smash4_probe.log`, read
only (summed over all 28 sessions):

| | Host | Guest |
|---|---|---|
| Live frames | 216,727 | 225,297 |
| Round trip (GekkoNet's avg per session) | 56 - 74 ms | 58 - 67 ms |
| Rollback batches (real loads) | 13,089: **3.62 a second** | 1,684: **0.45 a second** |
| Frames re-run | 24,831 (1.90 per batch; 0.115 per live frame) | 1,864 (1.11 per batch; 0.008 per live frame) |
| Deepest batch | 6 (one session; 3 - 4 typical) | 4 |
| GekkoNet loads made no-ops by 0143's late input | 67,560 | 73,555 |
| Stalls | 865 | 193 |
| A save (live) | 0.62 ms | 1.15 ms |
| A restore | 1.16 ms (0.98 - 1.38) | 2.61 ms |
| Re-running a frame: the logic thread (`[rb]` re-run) | 1.07 ms | 1.86 ms |
| Re-running a frame: draw side + step + save (0212's reading, session 1) | about 3.2 ms | about 6.2 ms |
| A live pass's busy time (0065: the rest is the wait for the draw) | about 3.0 ms (13.6 ms waiting) | about 5.0 ms (11.3 ms waiting) |
| The longest batch that fits without a late present (0212) | about 3 frames | 1 frame |
| Desyncs | 3 of 28 (sessions 4, 9, 23) | |

The host's 8x more batches come from the frame advantage. The guest lost 3 - 4 vsyncs every 600 frames, so the host was always
"ahead" and predicted the guest (0212's reading). 0212's own pacing keeps both PCs nearer level, which should split the prediction more
evenly: about **2 batches a second per remote** at this distance, about 1.9 frames each.

### 4.2 What N changes

- **Frequency**: each remote's input changes cause their own mispredictions. With 3 remotes, up to 3 times the batches (about 6 a
  second). Somewhat fewer, because GekkoNet folds late inputs from several remotes that land in the same update into one batch
  (`GetMinIncorrectFrame`).
- **Depth**: set by the worst link of the PC (3.2), not by N. A far player raises everyone's depth.
- **The per-frame cost grows with the fighters**: 4 fighters step, draw and dirty more pages than 2 (the save's pages, the draw side,
  the effect heaps). **Not measured.** Guess: 1.3 - 1.8 times a 1v1 frame. Stage 0 measures it.
- **The stall risk**: one PC that hitches (shader compile, a loading spike, a lost vsync) stalls or rolls back the other 3. In 1v1
  that happens to 1 PC.

### 4.3 The estimate (2 batches a second per remote, 1.9 frames each, 1v1 frame costs; multiply by stage 0's factor)

| | Host-class PC (logs0209's host) | Guest-class PC (logs0209's guest) |
|---|---|---|
| A 2-frame batch | 1.3 + 2 x 3.2 = 7.7 ms: fits beside the live pass (3.0 ms) | 2.5 + 2 x 6.2 = 14.9 ms: with the live pass (5.0 ms) it is over 16.67: **a lost vsync** |
| A 6-frame batch (the window) | about 20 ms: one lost vsync | about 40 ms: two lost vsyncs |
| 1v1: batches a second | 2 (about 15 ms of a second) | 2 (about 30 ms; most over 1 frame lose a vsync) |
| 4 players: batches a second | about 6 (about 45 ms, 4.5 % of the CPU) | about 6 (about 90 ms), **about 6 lost vsyncs a second**, each caught up by 0212's extra pass |
| With 4 fighters (x1.5, a guess) | a 2-frame batch about 11.5 ms: still fits | about 22 ms: lost |

So on a PC like logs0209's host, 4 players hold 60 with room to spare. On a PC like its guest they don't: about 6 hitches a second, each
followed by a catch-up pass, which shows as judder. And the other 3 PCs see that PC's input arrive late (more rollbacks for them).

### 4.4 What pacing needs per player (0212 with N)

Each PC, on its own:
1. **Holds its own 60** with its own clock (0186's even clock or a 60 Hz display) and mailbox presents (0212). Unchanged with N.
2. **Catches up when behind**: the local signal (its frames behind its own clock) is unchanged. The net signal must be "behind **any**
   remote": the min of the per-remote frame advantages, not GekkoNet's max (2.1). That means a GekkoNet accessor such as
   `gekko_frames_ahead_of(session, handle)`, or a min variant. A catch-up pass costs a whole live pass (3.0 / 5.0 ms busy), so a PC needs
   that much spare in a frame to catch up at all. On a guest-class PC with 4 players the spare is eaten by rollbacks (4.3).
3. **Waits only at the window**: with N, the window waits for the slowest remote, and 0212's stretch makes the fast PCs run at the
   slowest PC's rate while it can't keep 60. The room is then as smooth as its slowest member. A PC that can't keep 60 should be
   *seen*: the room's select could show each player's last match's lost vsyncs or window waits (the 0212 lines already count them).

### 4.5 What makes 4 players hold 60 on the slower PC

In the order of what they buy; none adds input delay:
1. **The draw side left out of every re-run frame but the last** (0186's candidate (c); 0134 already builds the last re-run pass's
   display lists in place). On the guest-class PC a re-run frame goes from about 6.2 ms to about 3.4 ms (the draw side is 2.78 ms of it,
   0212's reading), and 2-frame batches fit (2.5 + 6.8 + 5.0 = 14.3 ms). The risk is in what the next step reads from the draw side
   (0202's finding: collision, joint matrices, camera). Those writes would have to be redone by the last re-run's draw or proven unread.
   This is the biggest item, and it helps 1v1 as well.
2. **0202's opt-ins measured** (`CEMU_SMASH4_RB_WW_SPLIT`, `CEMU_SMASH4_RB_DROP_PAGES`=count) on the slower PCs.
3. **Delay per PC** (3.4): a far player at 3 instead of everyone at 3.
4. **Show the cost**: a 4-player room should say which PC loses frames (the hellos could carry last match's lost-vsync rate).

## 5. The room / lobby for 3 - 4 players

### 5.1 Joining

1. The host presses Create Room. Its room opens in mesh mode (`maxPeers` 3). With Friend Codes stage 2, the room's one-time invite code
   goes into its presence blob, visible only to mutual friends (docs/friend-codes.md 8).
2. A friend sees the host's room in the game's own With Friends list (the classifier: the host is a friend; app data 1 - 3 players:
   joinable; 4: full). Join dials the host's room code. The host's `Mesh` gives it the lowest free slot and sends the roster ('Y'): the
   other guests' codes, **never shown or logged** (0173).
3. The new guest dials the guests before it on CH_MESH (no two dials cross). Its room links come up on CH_ROOM of each connection.
   Its hello 'H' goes to everyone. Its 0x8D goes to the host; the host's game answers 0x8E to all (the game's own join, 0191's delivery).
4. Every PC's friend list now holds every other PC. One that isn't a mutual friend in the Friend Codes sense is shown only inside the
   room (the game draws the room's members from the station records, not from the friend list: inferred; the list's rows come from nn_fp).
5. The station index (NETROOM +0x49) and the slot map (R +0xE867) are the game's. Our side maps station -> pid -> mesh slot -> GekkoNet
   port, and 'S' carries it (2.3).

**Friends of friends**: the base game lets you join only a room whose host is your friend (§1). A friend of yours who is a guest in a
room hosted by someone you don't know shows as "in a room" but not joinable. Keeping that rule means nothing new to decide in the
list. Inside the room, guests who aren't friends of each other still connect directly (the mesh), as Pia's mesh did: **each learns the
others' address** (docs/friend-codes.md 5 already says so for the host and a guest). The alternative is relay-only links between
non-friends, which adds the relay's detour to exactly the guest pairs the mesh is meant to keep short (§9 Q10).

### 5.2 Rules, stage, teams

- **Rules**: the host's, every match (0190 / 0205 for every guest; each guest's own rules hold).
- **Stage**: 0195's modes as built; Player Random with 3 - 4 picks is F2 (uniform over the players' picks), which differs from the
  base game's Choose (the most-picked wins). §9 Q14.
- **Teams** (stage C): read where the room keeps the team rule and how a station picks its team. Inferred places: the host record's
  rule bytes, the room's select, the D slot's team byte, PLAYERINFO +5, the results' team ranks. Also check that 'S''s rules hash
  covers the team rule, that the loser for Loser's Pick is defined with teams (0x029E9924 takes the slot with the largest result byte:
  with teams, a member of the last team, inferred), team attack, and that 0198's colour rule ("+0xC when it equals the number: a
  free-for-all's colour") leaves team colours alone.

### 5.3 Leaving and joining mid-match

- **A guest leaves mid-match** (its links drop, or GekkoNet's disconnect): the others play on with its fighter standing still (0173's
  `LeaveMode::Play`, the user's 2026-12-11 choice). The room's part: **NETROOM's station left (0x029EBAFC) is deferred to the battle's
  end**. Calling it mid-battle writes NETROOM inside the rollback store at a frame that isn't agreed between the PCs (§10.1: NETROOM
  is in the root region a restore puts back). It would not end the battle: 0220 read 0x029F2200 and 0x029E450C and found no
  in-battle station-count check and no error post for a guest's leave (§10.1). At the results it runs on every PC, and the game shows
  its own "a player left".
- **The host leaves mid-match**: the battle itself doesn't need the host (a mesh). The room does: the next 'S', the rules, the stage
  plan. Two choices (§9 Q6): the room closes after the match (each guest gets -0x3EB, as with 2 PCs today), or **the host role
  migrates** to the next station (the game's own host change 0x029EBFC4 -> R's 0x029E79DC, which 0192 found; our side moves 'S' / 'P'
  / the rules to the new host).
- **A friend joins while a match runs**: its room links come up and its 0x8D reaches the host, but it can't be in the running battle
  (GekkoNet's players are fixed at the start). The base game's behaviour isn't read (to read: whether the host's NETROOM takes a join
  in phase 9). The safe design: the bridge holds a join's 0x8D until the host's battle ends, and the joiner sees "the room is in a
  match" (the presence can say so).
- **A desync with one PC**: 2.6.

### 5.4 Spectators (stage D, if wanted)

The base game has none in With Friends (§1). If the user wants live watching:
- GekkoNet's spectator session from **frame 0 only** (no mid-match join: the state can't be sent, 3.1), fed by the host with
  `spectator_delay` frames (a few seconds hides any hitch; a spectator never stalls the players).
- A spectator is a 5th Cemu that is **not a station** (the room has 4) and not a battle slot. It must load the same battle: the host's
  set-up for every slot (F2's 'M' already carries all 8 D slots), the stage, rules and seeds from 'S', and every human slot on a
  stand-in. Its menus would be our own: the game's room has no spectator screen.
- Large work for a feature the base game doesn't have; last.

### 5.5 Friend Codes (0213+) and pacing (0212): how this fits

- **Friend Codes**: the friends service is relay-only and separate from the room (docs/friend-codes.md 1, 5); the room still uses the
  room link (0162 / 0173). Stage 2's "each online mutual friend a friend entry" is the same generalisation as 2.2's friend list, so
  build it for N from the start. The room's invite code in the presence lets any mutual friend of the host join, and the roster gives
  the mesh its guest-guest codes without any friendship between guests. The pid from the code (0213's plan) gives every station a
  unique, stable id (2.2). Normal play needs no bat; the test bats stay (F7 / F6 with `CEMU_SMASH4_NET_PLAYERS`).
- **Pacing**: each PC's own 60 (0212) is per PC by design; N only changes the net signal (min, not max) and makes the window's waits
  more frequent when any one PC lags (4.4).

## 6. Staged plan

Each stage changes only what it lists, keeps two-player rooms exactly as they are (every two-player test passes unchanged, as 0173
did), and adds no input delay or buffering.

### Stage 0: measure and read (no netplay change)

- **A 4-fighter battle's cost**: one Cemu, a local 4-player battle (4 CPUs, or 1 human and 3 CPUs) under the rollback stress harness
  (the P189 / P190 mispredict bats: local rollbacks every few frames with no network). The 0060 / 0065 / 0186 / 0202 lines give the
  save, restore, re-run frame and draw side against a 1v1 on the same PC. Run it on both kinds of PC (a host-class and a guest-class).
  That gives 4.3's factor.
- **Read in both exes**: the in-battle station-count check in 0x029F2200 and what R's "a player left" 0x029E450C does in phase 9;
  where the room keeps the team rule; the select's place -> station map (0x029098C4) for 3 - 4 stations; PLAYERINFO P3 / P4 at +0x740 /
  +0xAE0; whether NETROOM's object lies inside a region the rollback restore puts back (`RbRegionName` on `[0x102F711C]`); whether the
  host's NETROOM takes a 0x8D in phase 9.
- **Logs**: a `[fp]` count of room messages delivered while a rollback session runs (in today's 2-PC rooms) settles 2.2's
  "delivery during a battle" question with data.

### Stage A: the N-player battle on a test bat (A1), the per-pair route (A2, optional)

What changes (A1):
- The probe's arrays of 4 (2.5), `s_netCfg.players` from `CEMU_SMASH4_NET_PLAYERS` and own = the mesh slot; stand-ins kpad1 - kpad3;
  0155's virtual Controllers 2 - 4; `RemapWords` per pair; the descriptor keys per slot.
- F4's match copy: the host's set-up for all 8 D slots ('M') to every guest (`MatchHub`); each guest's pick into its slot (0149
  generalised), or the host picks for all as a first step; the Normal select (`CEMU_SMASH4_NET_CSS=normal`).
- E1 / S1's rule for N entries (2.4); the takes on the host link only (2.1).
- GekkoNet: a per-remote frame advantage accessor; 0212's net signal = the min.
- Desyncs: end the match for everyone (2.6).
- `F7_host.bat` / `F7_join.bat` (F4's iroh options, `CEMU_SMASH4_NET_PLAYERS`, logs zipped per slot).
- A replay of N ports (`[portN]`).

A2: the per-pair route through the host, only if A1's field runs show pairs on iroh's relay that are slower than via the host.

Tests: in memory (iroh_link_test: battles of 3 and 4 with the probe's port layout); one PC with 3 Cemus (correctness: every frame's
checksum equal on all three, a leave, a desync named); 2 PCs (2 + 1 Cemus), then 3 - 4 PCs. What to watch: the 0212 lines (lost vsyncs,
catch-ups, waits at the window) per PC, batches a second and depth, desyncs, the stand-ins' controllers.

Risks: the slower PC's frame time (4.3); per-console words in 4 entries (E1's 96-word cap); the virtual controllers (Cemu's controller
slots, Steam Input on one of them).

### Stage B: the With Friends room for N

What changes:
- The host's room in mesh mode; the room links per pair; the bridge's peer records per pid; routing by station (2.2); per-sender
  inboxes; the friend list and session block for N; pids unique.
- The messages for N (2.3): 'S' with every station's port and the room-wide epoch; every guest's 's'; 'E' from all; 'Q' with a set of
  away stations; 'P' / 'd' / 'C' / 'I' to all.
- The room match: `RmmSessionCfg` from the room's mesh (peer muxes, the local slot); 0192's P1 per remote; 0198 H3 / 0205 R2 as a
  permutation; 0200's R1 for the whole room.
- The leave mid-match: GekkoNet's leave, not `Abort`; NETROOM's station left deferred to the battle's end (5.3); a join during a match
  held (5.3).
- Room messages during a battle: held or proven safe (stage 0's answer).
- Friend Codes stage 2 built for N friends.
- The hello's protocol bumped.

Tests: `rollback_store_test` with 2 - 3 modelled far PCs (routing, holds, quits, the leave, 'S' with ports); one PC with 3 - 4 Cemus
(the room flow: join, select, stage choice with 3 - 4 picks, the waiting stage, the gate, the battle, the results, a rematch, each
player's quit to the select, a leave in the select, a leave mid-match, the host's leave); then 3 - 4 PCs.

Risks: the bridge's ordering across senders (Pia's guarantees were per sender, inferred); the start machine with one station slow to
come back; a join and a quit at once; host leave semantics.

### Stage C: teams

Read the team rule and the team pick (stage 0's reading), carry them (they ride the host's record and D slots if they live there),
check the results / Loser's Pick / the colour rule (5.2). Test: 2v2 on 4 PCs (or 4 Cemus), 2v1 on 3.

### Stage D: spectators (optional, §9 Q4)

5.4. A 5th Cemu, GekkoNet's spectator session from frame 0, the set-up copied, our own screens.

### Later, if wanted

Host migration (5.3), a CPU taking over a leaver (§9 Q5), dropping a desynced PC by majority (2.6).

## 7. Testing with fewer PCs

- **Headless first**: `iroh_link_test` (rooms of 3 - 4 in memory, real iroh through the local relay) and the store test's modelled
  far PCs catch most protocol and routing faults with no game.
- **Several Cemus on one PC**, as the F6 two-Cemu test does: each Cemu in its own folder with its own `portable` settings (the friend
  beta guide's steps), each with its own name and log zip. What it tests: correctness (the room flow, sync, leaves, desync names). What
  it can't test: timing. The Cemus share the CPU (run 82: a 1-frame batch took 6 - 9 ms with two Cemus on one PC) and one display. Each
  Cemu holds the rollback store's regions (about 780 MB of copies, 0202) on top of the emulator: plan about 3 - 5 GB of RAM per Cemu
  (inferred; measure). Keep 0186's even clock on, so the shared display's refresh doesn't decide the pacing.
- **Unattended players**: a stand-still player is enough for the room flow and sync. For battle traffic, each spare Cemu can replay a
  recorded input tape (`CEMU_SMASH4_TAPE` / `_TAPE_FILE`) or a small deterministic "press something every N frames" test setting (new,
  test bats only).
- **Latency on one PC**: the simulated link (`CEMU_SMASH4_NET_SIM`) per link gives the far pairs their delay and loss.
- **Mixed**: 2 PCs x 2 Cemus gives 4 players with two real network pairs; the 0212 lines on the single-Cemu PCs are the ones to trust.

## 8. Biggest risks

1. **The slower PC's frame time** (4.3): about 3 times the batches, and a frame that costs more with 4 fighters. Without cheaper
   re-runs (4.5) a guest-class PC judders about 6 times a second, and its late inputs cost the other 3 PCs rollbacks.
2. **The slowest member sets the room's pace**: the window makes the others wait for it, and 0212's stretch then runs them at its
   rate (2.9). One weak PC or one long link degrades all 4.
3. **Room messages undone by a restore** (2.2, proven in 0220 that NETROOM is in a restored region: §10.1): NETROOM written during a
   battle frame that is later rolled back. Rare with 2 PCs, likelier with 4: stage B holds the inbox during a rollback session.
4. **The base game's mid-battle reaction to a station leaving** (5.3; read in 0220, §10.1): no station-count check ends the battle,
   and a guest's leave posts no error. Only a lost session ends it (0x029EF804's per-frame check), which the bridge's session must
   keep up while the room lives; the user's answer for the host's leave (the room closes) needs nothing more.
5. **Per-console words in 4 fighter entries** (E1 / S1): more words, the 96-word cap, more ways for the take to fail and the match to
   be refused.
6. **NATs**: 6 connections for 4 PCs; one pair that can't connect blocks the room's battle; pairs on iroh's relay pay its detour.
7. **GekkoNet's N-player paths** are less used than 1v1: 0173's tests found one leave bug already; disconnect claims with 3 survivors
   and desync naming haven't run in a real match.
8. **Test capacity**: 4 real PCs are needed to see 4.3 for real; one PC with 4 Cemus can't.

## 9. Open questions for the user

**Answered by the user (2026-12-14, recorded with 0220):**
- Q2: **4-player free-for-all first** (teams later: stage C).
- Q5: **a player who leaves mid-match: their fighter stands still for the rest of the match.** Their inputs become neutral,
  deterministically on every PC, from a frame all the PCs agree on (0173's `LeaveMode::Play`, the default; 0220's tests check it).
- Q6: **the room closes when the host leaves** (no host migration).
- Q8: **the input delay is one per PC, the lowest for each** (each PC its own delay from its own round trips: 0220).

**Taken as defaults for stage B (0237; the user can change any of them):** Q1 up to 4 (3 works too; `CEMU_SMASH4_ROOM_SIZE`, 4 by
default); Q7 a friend joining while a match runs waits in the room until it ends; Q9 a desync ends the match for everyone, the PC
that found it named (0220's `'Z'`); Q10 guests who aren't friends of each other still link directly in the iroh mesh; Q11 only the
host's friends may join (they get its code with its presence); Q12 no CPUs in the rooms; Q13 each player confirms only for
themselves, Loser's Pick by the game's own rule; Q14 Player Random uniform over the picks (0195's F2); each player picks their own
fighter. Q2 - Q4 (teams, spectators) are stage C / D.

The questions still open:

1. **Max players**: 4 (the game's own limit: 4 stations, 4 KPAD channels, "full" at 4). 3 first, then 4, or straight to 4?
2. **Free-for-all first or 2v2 first?** (FFA needs no team reading; 2v2 needs stage C.)
3. **Teams**: in scope? Team attack on or off by default?
4. **Spectators**: wanted? The base game's With Friends has none. Ours could only watch from the start of a match (not join
   mid-match), a few seconds behind, from a 5th Cemu with our own screens.
5. **A player leaving mid-match**: the decision of 2026-12-11 was "the others play on, the leaver's fighter stands still". Keep it, or:
   a CPU takes the fighter over (deterministic if done at the agreed frame, but the game has no known in-battle CPU takeover: risky);
   the fighter is removed (KO'd at the agreed frame); or the match ends for everyone (simplest)? What the base game does there isn't
   read yet (stage 0).
6. **The host leaving**: the room closes after the match (as with 2 PCs now), or the host role passes to the next player (the game
   has its own host migration code)?
7. **A friend joining while a match runs**: waits in the room until the match ends (proposed), or is refused until then?
8. **Input delay with N**: one delay for everyone from the slowest pair (decided 2026-12-11), or each PC its own from its own slowest
   link (lower for those with short links)? Both are 2 frames whenever every pair is under about 147 ms round trip.
9. **A desync with one of 3 - 4 players**: end the match for everyone (today), or drop the PC that disagrees with all the others and
   let the rest play on?
10. **Direct links between guests who aren't friends**: each sees the others' address (as the base game's mesh did), or relay-only
    links between non-friends (more latency for those pairs)?
11. **Who may join**: only friends of the host (the base game's rule; a friend in someone else's room is shown but not joinable).
    Keep it?
12. **CPUs in With Friends rooms** (e.g. 2 humans + 2 CPUs)? The base game has none online.
13. **Results**: each player confirms only for themselves (kept for N). Loser's Pick with 4: the game's own rule (the last place; a
    tie goes to the first slot)?
14. **Stage choice "Player Random" with 3 - 4 picks**: uniform over the players' picks (0195's F2), or the base game's "most picked
    wins, ties drawn"?
15. **Showing a slow PC**: should the room's select say which player's PC lost frames last match (4.4)?

## 10. Stage 0 as read, stage A1 as built (0220)

### 10.1 The readings (stage 0)

Read with `tools/rollback/rpx_disasm.py` in the three exes (cross_f v288, be400445, the user's current exe): every word in the ranges
below is the same in all three (0x029F2200 - 0x029F2468, 0x029EF804 - 0x029EF864, 0x029EB78C - 0x029EB7A8, 0x032D14A4 - 0x032D14B0,
0x029F075C - 0x029F07F0, 0x029F08A0 - 0x029F09DC, 0x02A15864 - 0x02A1598C, 0x02818E10 - 0x02818E48, 0x029E450C - 0x029E4870,
0x029098C4 - 0x0290996C, 0x03014D3C - 0x03014E28, 0x029EBAFC - 0x029EBB68), and the only relocations in them are the ADDR16
halves of data addresses ($DATA / $TEXT; `rpx_reloc_at.py`). 0220 hooks none of them.

- **The start sync's per-frame 0x029F2200 has no station-count check.** Each frame it: latches the battle's end reason (0x02A158B4,
  0x029F075C); runs the session check **0x029EF804(NETROOM = [0x102F711C])**: true while NETROOM +0x13719 is set and [0x10423140] > 0,
  else it reads the error manager [[0x103408F4]] byte 0. When the check says the session is lost: in With Friends with [0x10423140] = 0
  it calls 0x029F07F0(obj, 2) (this PC's battle ends), else NETROOM's error -0x3EB (0x029EB730 + 0x029EB7FC). Otherwise it takes the
  largest latency over the 4 station entries (0x029F08A0) and, in mode 0 only, runs the lockstep input 0x029F1D6C (0203 makes the
  rollback room battles mode 1, so it doesn't run there). The only compare of the stations present (+0x1C against +0x3F) is at state 4's
  entry 0x029F23FC (0x029F2438 - 0x029F2450), before the battle; the 20 s timeout 0x029F2468 skips present stations in mode 1. So a
  station leaving doesn't end a battle by itself; a lost session does.
- **0x029E450C(R, station), "a player left", has no phase test** and does the same in phase 9 as in the select: for the host station,
  0x029DA8B4 and its own +0x128 |= 0x800; else the panels (0x029E2D14 / 0x029E3F94); the host-only hand-over of the rule chooser
  (0x029E409C / 0x029E40D8); 0x029E2910, 0x029E2CF0 -> 0x029E1434; the slot data cleared through 0x029E23BC and 0x02A1DA58; the host
  record's +0x134 / +0x150 (0x029EE590), 0x029E4114; for battle types 0x17 / 0x18 a message (0x02FFCF7C, 0x031272B4, 0x033EFD88);
  0x0290C8CC; 0x029E4414(R, 0, -2). It writes R (inside NETROOM) only: no network error is posted and the battle isn't ended.
- **The select's place -> station map 0x029098C4(place)** (MENUSAVE 0x0300266C, D 0x02868080) returns the first of the 8 D slots whose
  MENUSAVE[+0x490 + the slot's +0x21] equals the place, else -1: general for any count of stations.
- **PLAYERINFO P3 / P4**: the build loop at 0x03014D3C (base 0x10472888, from 0x0300074C(0x104D162C)), stride 0x3A0 (0x03014E0C), 8
  entries (0x03014DF0): P3 = 0x10472FC8 (+0x740), P4 = 0x10473368 (+0xAE0). All in the data region the store keeps.
- **NETROOM is inside a restored region.** Its object (0x137D0 bytes; R = NETROOM +0x2E00) was at 0x129904C0 in the field logs, inside
  the store's root region 0x11039068 - 0x2E000000. So a room message delivered (`RbFp7Frame`) in a frame that is later rolled back is
  undone, and the re-run doesn't deliver it again: stage B must hold the room's inbox while a rollback session runs (§2.2). Outside
  every region: lib::net's session ([0x104292F0] -> 0x7FF00880) and the name block (0x0E2063C8).
- **Not read yet**: whether the host's NETROOM takes a 0x8D (a join) in phase 9; where the room keeps the team rule (stage C).

### 10.2 The measuring run (stage 0; the user's)

`cemu/phase3/M4_cost.bat`, on one PC with no network. It runs a local Smash battle of CPUs only under Cemu's own rollback test
(`CEMU_SMASH4_RB=sync`, every 4th frame 2 frames back and re-run, from battle frame 240; F4's guards; fixed seeds), once with 2
fighters (press 2: a level 9 CPU Donkey Kong vs a level 9 CPU Mario) and once with 4 (press 4: Donkey Kong, Mario, Link, Pikachu),
both on Battlefield, Time 2 minutes, items off, nobody touching the controller. Its logs are zipped as `M4_2F_logs.zip` /
`M4_4F_logs.zip`. Run both on the same PC with nothing else running, on a host-class PC and on a guest-class one if possible. What
to compare, 4 fighters against 2: the `[rb] session N totals` line (saves, restores, re-run ms a frame), 0065's busy time of a live
pass, 0202's draw side, 0060's parts of a rollback. Their ratio is §4.3's factor (guessed 1.3 - 1.8).

**First result (the user's PC, one log, `M4_2F_logs.zip`):** the log holds both battles, session 2 (2 fighters, match clock 7200)
and session 4 (4 fighters, match clock 7200; Cemu closed after it, so no totals line: the 600-frame lines are used, frames
600 - 7800). Sessions 1 and 3 are a cut-short match and a results screen. No G mismatch, no byte-check difference, no crash report.
Averages over the 600-frame lines:

| | 2 fighters | 4 fighters | factor |
|---|---|---|---|
| Save (live) | 0.549 ms, 498 pages | 0.634 ms, 720 pages | 1.15 (pages 1.45) |
| Restore | 1.08 ms | 1.49 ms | 1.38 |
| Re-run, the logic thread, a frame | 0.81 ms | 1.26 ms | 1.55 |
| Live step | 0.75 ms | 1.17 ms | 1.56 |
| Re-run pass (step + draw side + save) | 1.84 ms | 2.69 ms | 1.46 |
| A 2-frame rollback, restore to check | 5.3 ms | 7.7 ms | 1.45 |
| A live pass's busy time (0065: return -> kick + step + step return -> saved) | 2.0 ms | 2.9 ms | 1.45 |

The factor is **about 1.45 - 1.55**, inside the 1.3 - 1.8 guess. This PC is host-class (its 2-fighter save / restore / re-run are
logs0209's host's or faster). On it, a 4-fighter rollback costs about 1.5 + 3.1 ms a frame: with the live pass (2.9 ms) a batch of
up to 3 frames fits in one 16.67 ms frame (about 13.7 ms), 4 frames doesn't (about 16.8 ms); 2 fighters fit about 5. A guest-class
PC (logs0209's guest, about twice as slow) would fit about 1 frame with 4 fighters: still to be measured there.
`M4_4F_logs.zip` (the same PC, its own log: one 4-fighter battle, match clock 7200, 0 mismatches) gives the same: save 0.631 ms
(713 pages), restore 1.47, re-run 1.23 ms a frame, live step 1.18, re-run pass 2.61, a 2-frame rollback 7.5 ms, a live pass 2.9 ms.

### 10.3 What A1 built (0220)

The battle of 3 - 4 PCs on the F7 bats (`cemu/phase3/F7_host.bat`, `F7_join.bat`; docs/friend-beta-guide.md): the F4 path (the
Online button, iroh, one controller per PC, the host's set-up copied), not the With Friends room. Every item of §6's A1:
- **`CEMU_SMASH4_NET_PLAYERS`** 3 / 4 is played with iroh, remap and copy (anything else: 2 PCs as before, logged). The room is iroh's
  mesh mode, every PC connected to every other (0173's `Mesh`); the Online press waits until the mesh is ready.
- **The probe's arrays of 4** (the frame records' inputs, the ports, the rests, the delays) and **the local player's own slot = its
  mesh slot**: port p is player p + 1 = the game's place P(p + 1) on every PC.
- **The stand-ins** kpad1 - kpad3: every other player's port on KPAD 1 + k (k its rank among the other slots; `Smash4Net::PortPad`),
  and **0155's virtual Controllers 2 - 4** made for them.
- **RemapWords per pair**: the agreement is per link (0173), so 0147's check compares each pair's own pad with the other's stand-in.
- **The match set-up copied from the host to every guest**, the host picking for all (P1 its own, P2 - PN the CPU panels it fills in,
  made humans on the stand-in pads at the confirm); each guest maps every place's pad to its own side.
- **E1 / S1 for N entries**: those takes are the With Friends room's (0199 / 0201) and stay off on F7; the host's rules are taken from
  the host only. E1's word cap with 4 entries remains stage B's question.
- **GekkoNet's frame advantage per remote** (`AdvantageMeter`, GekkoNet's own arithmetic over 'A' stamps; GekkoNet itself unpatched),
  **0212's pacing on the least** of them.
- **Each PC its own input delay** (§9 Q8).
- **A desync ends the match for everyone**, the PC that found it named (its 'Z').
- **The leaver's fighter stands still** (0173's leave; the probe knows who left).
- **The replay carries N ports** (`[port1]` - `[portN]`).
- Not in A1: the 1on1 name-tag exchange (names and controls are the defaults with 3 - 4), a guest's own pick (the host picks), teams,
  the With Friends room (stage B), A2's routing. Two-PC play is unchanged (every earlier test passes as it was).

What the user runs: first `M4_cost.bat` (10.2). Then F7 with 3 Cemus on one PC (each in its own folder with a `portable` folder: a
correctness run, not timing), then on 2 PCs (2 + 1 Cemus), then on 3 - 4 PCs; each PC sends its `F7H_` / `F7J_` zip. What to watch:
the players on the right places and controllers on every screen, every frame the same (no desync), a leave (one guest closes Cemu
mid-match: its fighter stands still on the others), the 0212 / 0220 lines (lost vsyncs, catch-ups, waits at the window, frames ahead per
player) per PC.

### 10.4 What B built (0237)

The With Friends room for 3 - 4 players in normal play (no bat): `cemu/README.md` "0237" has every detail and check. In short:
- `CEMU_SMASH4_ROOM_SIZE` 2 - 4 (4 by default; 2 is 0236's room exactly). The room is iroh's mesh mode; the host's first guest stays
  0183's room link ("remote 0", every two-PC path unchanged: `IrohRoom::SetPipePeer`, `Mesh::Options::muxOf`); every other pair has
  a room link of its own on its connection's mux.
- The hello's tail `0xB7` (the room's size, the mesh slot, the host's word: admitted / wait / refused); the host admits the only guest
  (any build) or 0237 guests while there is space; `'X'` says why a PC is refused (an older build in a room of 3 - 4, full at 4); a
  friend who comes during a match waits for its end. The friends' list shows the room with its code while it has space, full at 4.
- Routing by station (to all, to the host, to one station); per-sender inboxes and leaves; the session block's 4 members; NETROOM
  messages and leaves held while a room match plays on the rollback session (§10.1: NETROOM is restored).
- `'S'` with the PCs in port order and the room's nonce, each guest on its own link's epoch, the same seed; every guest's `'s'`;
  `'E'`, `'Q'`, `'C'`, `'d'`, `'v'`, `'P'` to all. The battle: a GekkoNet session of N over the room's links (0220's arrays, ports,
  per-PC delay, the pacing on the least advantage); each other PC's player on its port's stand-in before the input copy; `'C'` for
  every other player's controls and name tag.
- A leave mid-match: GekkoNet's leave (the fighter stands still), the game's "a player left" after the battle; the session ends only
  when no other PC of the match is left. The host leaving: the room closes after the battle.
- Every PC of the room as the room link's PC is: 0235's Mii Fighter entries (`'F'`) from and to every PC, kept by its sender;
  0196's profile pictures over each PC's own link, kept by its player id (all 4 plates); 0236's room check with every PC (its message
  names the PC); 0188's biome request from every guest (the draw over every PC that picked the stage); 0194's away PCs each on its own.
- 0200's R1 for N: a PC's refusal (`'E'` 0xFD) makes every PC of the match refuse it too (the game's communication error, the room
  left). E1 with 4 entries: every take is between two PCs (the host from each guest, a guest from the host), the swapped mark spread
  to the other players' entries; the cap (96 words a take) against the field's most (7 words, kit 0207): at most 28 even with all four
  entries at that. Sudden Death: a new session of N over the same links.
- Two friends joining at the same moment both get in while there is room (admitted one after the other, counting the PCs admitted;
  the game takes two joins at once). The host's iroh room keeps one spare connection: a friend who comes while a refused PC still
  holds its connection, or with the room full, waits for a mesh slot (the mesh frees a leaver's slot first and looks at a waiting
  connection again each pump; a slot's new guest gets its roster).
- Approximated (README): a Sudden Death after a PC of the match left has no netplay (a mesh session can't start with a player gone).
- No exe site added (0 of 3676 differ on the three exes).

What the user runs first: 3 Cemus on one PC (each in its own folder with a `portable` folder, each its own Friend Code, all friends
of the host; a correctness run, not timing), then 3 - 4 PCs: Create Room on one, Join on the others; a few matches; a leave in the
select and mid-match; the host's leave; Save logs on every PC.
