# Rollback for up to 4 players (3 - 4 PCs)

The goal: online matches of 2 - 4 PCs, one human per PC; the slots no PC plays are CPUs or empty, as the host sets them; free-for-all
and teams. Today (0101 - 0172) everything assumes two PCs. This page lists every place that does, says what each becomes for N
players, and stages the work. **Stage 1 (the net core) is patch 0173**; stages 2 - 4 are still to do.

Words: a *slot* is a player's place in the room and in the battle (0 the host, 1 - 3 the guests in the order they joined), the same
number on every PC; GekkoNet's player handle is the slot; the game's port / P number is slot + 1. Claims about the game's exe are marked
**proven** (the words read in both exes, cross_f v288 and be400445, and checked by `tools/rollback/check_gameplay_sites.py`) or
**inferred** (from how the game behaves or from the two-player code; to be read in both exes, and the sites added to the check script,
before the stage that relies on it ships).

## Decisions taken (the user's answers, 2026-12-11)

- **Transport: iroh only for 3 - 4 players** (the user's choice). Every PC is connected to every other one (a full mesh over iroh, below). The UDP
  transport (F2 / F3 bats, Radmin VPN or a LAN) stays two players: it needs each PC's address and an open port per pair, which the
  bats ask for by hand; for 3 - 4 PCs that is 3 - 6 addresses and port pairs to type, out of proportion for the friends beta. A
  `CEMU_SMASH4_NET_PLAYERS` above 2 with `CEMU_SMASH4_NET_TRANSPORT=udp` will be refused in words (stage 2).
- **One player leaving mid-match: the others play on and the leaver's fighter stands still** (the user's choice) (`CEMU_SMASH4_NET_LEAVE=play`, the default; `end` ends everyone's match as
  with two players). GekkoNet gives the one who left neutral input from a frame the others agree on: its fighter stands still.
  Whether a CPU should take it over instead is the user's call (stage 2 at the earliest; the game has no in-battle CPU takeover
  that is known, inferred).
- **The character select for 3 - 4 players comes through With Friends** (the user's choice: wait for the With Friends route
  rather than use the Normal select, `CEMU_SMASH4_NET_CSS=normal`). The 1on1 and Internet selects are two-player screens
  (inferred); With Friends is the game's own 2 - 4 player room and select, so stages 2 and 3 follow the With Friends probe
  (docs/with-friends-piggyback.md, pass 3 and on) instead of building a select and a room window of our own.
- **The host decides one input delay for everyone** (from the slowest connection in the room, the user's choice), as the two-player
  hold does.

## The mesh (stage 1, 0173)

Every PC opens its own iroh room in *mesh mode* (`IrohRoom::Options::maxPeers` > 1; the Rust library's `s4i_set_max_peers` then
`s4i_host`; tools/iroh_spike). The host's room code is the one invite code the players share; a guest's own code is never shown or
logged: the host hands it to the other guests over its connections.

1. The host opens its room and shows the code (as 0162). Up to 3 guests paste it; each guest's room dials it (`s4i_dial`).
2. The host takes each guest into the lowest free slot as its connection comes up (`Mesh`, Smash4Net.cpp). A connection that comes
   with the room full is left alone (logged); a guest whose connection ends before the room is ready frees its slot.
3. The host sends each guest the **roster** (`'Y'` on the match link: the players the room is for, the room's id, the guest's own
   slot, which slots are taken and the guests' codes), again whenever it changes. Each guest sends the host its **report** (`'K'`: its
   own code and the slots it reaches).
4. **The later guest dials the earlier ones** (slot 3 dials 2 and 1, slot 2 dials 1): no two dials cross. On each such connection the
   dialer says which slot it is (the mesh hello on the mux's new channel 3, `CH_MESH`: `S4MH`, `H`, its slot, the room's id; resent
   every 50 ms until answered `A`); a hello from another room is ignored.
5. The room is **ready** when every PC reaches every other one (the host knows from the reports). Each PC then has one `Mux` per
   other player (`Mesh::Muxes()`, `Config::peerMuxes`): the battle channel to each, and the match channel to the host.

A dial that fails or a connection that ends is dialed again (35 s for a dial to finish: iroh gives up at 30 s). Two PCs behind
strict NATs still meet through the relay, as two players do.

## GekkoNet for N players (stage 1)

- **One `GekkoGameSession` of N players on every PC.** The actors are added in slot order on every PC (`gekko_add_actor`): this
  PC's slot local, each other slot remote at its 1-byte address (slot + 1), so the handles are the slots everywhere. A `Link` per
  remote player (`Link::Open(mux, ..., peerId = slot + 1, "player N (iroh)")`) carries its datagrams; GekkoNet's adapter routes a send
  by the address and takes every link's datagrams on receive (`t_links`).
- **The agreement** is the two-player one on every link (each pair compares hellos: the build, files, settings, match), a refusal
  naming the player. Every hello goes to the game (`Game::AgreedAll`) and into the recording (`[port1]` - `[portN]`).
- **Delay and prediction:** the window stays 6; each PC adds its own input with its own local delay. The hold (0145) is the host's for
  everyone: every PC pings every other one; each guest's ready (`R`) carries its slowest link's median round trip; the host takes the
  slowest of all, decides the delay (`Game::HoldDelay`), plans the start and sends it (`S`) to every guest, who use the host's delay;
  the host starts once every guest answered (`s`). GekkoNet's frames ahead (the pacing's input) is its maximum over the remotes; the
  session's ping is the slowest remote's.
- **Desync detection** is GekkoNet's, per remote (`GekkoDesyncDetected` names the remote handle): the session ends with "GekkoNet
  found a desync with player N at frame F (checksum here, on player N's PC)" and `Game::DesyncWith(.., slot)`.
- **A player leaving mid-match** (`GekkoPlayerDisconnected` names the handle): with `LeaveMode::Play` the others play on
  (`Game::PlayerLeft`, `Session::LeftMask`); GekkoNet's disconnect claims settle the frame the left player's input turns neutral on
  every remaining PC. The stall limit starts again at a leave (GekkoNet holds the frames after it up to 2 s while the claims settle).
  The PC that leaves sends GekkoNet's disconnect messages at once and takes nothing in while it does (a peer's handshake would
  otherwise connect it again and make it claim the others gone: found by the test). Everyone but one gone: the session ends.
- **The late input** (0143's side channel) goes to every link; the catch looks at every remote port.

## The match link (stage 1: the transport; stage 2: the select's use of it)

A star, host to each guest: the host's `MatchHub` holds one `MatchLink` (0148's, unchanged) per guest; each guest has its link to
the host (`Mesh::ToHost`). Each guest's hello, picks and stage choice reach the host (`MatchHub::LatestAll`), the host's one set-up
(`'M'`, all 8 D slots) and stage go to every guest (`PostAll`, `AllAcked`). `MatchHelloCompare` lets two guests both "join" when their
slots differ and refuses one slot on two PCs.

## Every place that assumes two players

### Smash4Net (the net core): stage 1, done in 0173

| Where | What it assumed | Now |
|---|---|---|
| `GekkoSource::Init` | `num_players` 2, the host handle 0, the guest 1 | N from `peerMuxes`, handles = slots |
| `Link` / `Link::GekkoAddr` | one peer, address byte 0x01 | a link per remote, address slot + 1 |
| `AdapterSend` / `AdapterReceive` (`t_link`) | one link | `t_links`, routed by address |
| `Session::Start` / `Agree` | one link, two hellos | a link per remote, `AgreeMesh`, every hello |
| `Session::Hold` | the R / S / s exchange between two | `HoldMesh` (the host for all) |
| `Session::LateCatch` / `LateRolling` / `LateCheck` | the other port = 1 - own | every remote port (catches keyed frame x 8 + port) |
| `Session::SessionEvents` | a disconnect ends the session; a desync is "the other side's" | a leave lets the others play on; the desync names the player |
| `GekkoSource::Ping` / `LastPing` / `StatsText` | one remote's stats | the slowest remote's; a part per remote |
| `IrohRoom` | one connection (the room itself the pipe) | mesh mode: a pipe per connection, `Dial`, `OwnCode`, the room view's list |
| `MatchLink` | one peer | `MatchHub` at the host |
| `Compare` / `MatchHelloCompare` | one host, one join | "slot" keys: two joins with different slots |
| `UserData` (the recording) | `[port1]` / `[port2]` | `[port1]` - `[portN]` |

Left as two players on purpose: the UDP `Link::Open(port, peer)` and the UDP match link (7002 / 7003), `Session::Port1Hello` /
`Port2Hello` (slots 0 and 1; `Hellos()` has all), `Replay` of a recording of more than two (stage 4: its `[portN]` sections are read
by nothing yet).

### The probe (Smash4Probe.cpp): stages 2 and 3

| Where | What it assumes | For N players (stage) |
|---|---|---|
| the net set-up (`s_netCfg.players = 2`, `own = Join ? 1 : 0`) | two ports, the guest port 2 | `players` from the room, own = the room's slot; 0173 reads `CEMU_SMASH4_NET_PLAYERS` (2 - 4) and still plays two (2) |
| `s_netPort[2]`, `s_netRest[2]`, `s_netPortDelay[2]` | each port's pad, rest record and delay | arrays of 4 (2) |
| `RbNetSetPorts(h1, h2)` | two hellos; 0147's remap: own pad + one stand-in | every hello; own pad on its slot, a stand-in per other human slot (2) |
| the pad read hook (the vpad / kpad reads matched to `s_netPort`) | two ports | four (2) |
| `RbNetGameInput`, `RbFrame::netIn` | `2 * PAD_RECORD_SIZE` | `players * PAD_RECORD_SIZE` (4 max: 128 bytes) (2) |
| `RbF2OwnIndex` (2) / `RbF2StandinIndex` (3) | one stand-in (kpad1, the game's pad index 3) | stand-ins kpad1 - kpad3 (pad indices 3 - 5), each needing a Cemu controller (0155: a channel is read only once connected, proven for 0155's sites) (2) |
| `RbF2PickSend` / `RbF2PickMerge` | the guest's pick into P2, slots 2 - 7 none | each guest's pick into its own slot; the host's CPU / empty slots as set (2) |
| `RbF2GuestTake` | the host's `'M'` (all 8 D slots, 0x400 bytes) | the same for every guest (already all 8 slots) (2) |
| `RbF2DrawPick(host, guest)` | two stage picks | every player's (2) |
| `RbF2Panel` (0155 / 0156) | the other player's panel as a CPU placeholder in P2 | a placeholder per remote human slot (2) |
| `RbF2PlacesRestore` (0166) | the places' pads for two | every place (2) |
| `RbRres` (0147) | the results screen: only the local human confirms | the same rule for N (2) |
| the hello's `slots` / `players` / `controls` keys | "P1 / P2" | every slot (2) |
| `RbIrohInstall`, `RbRoomSlot`, the room window (0162 / 0164) | one code, one guest | the host's list of up to 3 guests, a Start button (3) |
| 0157's select (`CEMU_SMASH4_NET_CSS`) | 1on1 by default | Normal for more than 2 (2) |
| `CEMU_SMASH4_NET_PADS=remap`'s `RemapWords` (Compare) | the two sides' pad / stand-in pairs | per slot (2: a mesh hello with `pads=remap` is refused today) |

### The game: what N players rely on

- **8 D slots of 0x80 bytes** (the match set-up `'M'` already carries all 8): **proven** (0x030149A0 `slwi r12, r27, 7`).
- **A pad entry of 0xC bytes per slot** (0149): **proven** (0x0301496C `mulli r12, r27, 0xc`).
- **PLAYERINFO + slot x 0x3A0** (the battle's per-player block: +3 the number, +9 the pad, +0x54 the confirm bit): **proven** (0x03014DFC,
  0154's preload loop); P3 / P4 at +0x740 / +0xAE0: inferred from the stride.
- **The player-number key per slot (D +0x21 -> MENUSAVE +0x490 + slot)** (0152): **proven** (0x02867B30 / 0x02867B48).
- **The select's place -> pad bytes, MENUSAVE +0x4AC + place** (0166): **proven** (0x0289EBB8, 0x0204F018, 0x0222E624).
- **The input manager's slot -> pad table, +0x2F4 + slot x 4** (0161): **proven** (0x030B96DC, 0x030B94F0).
- **The CPU panel path** (0156: 0x028BB95C) for a remote human's placeholder in any slot: **proven** for the path; its use in slots 3 - 4:
  inferred.
- **The Normal select takes up to 8 entrants with humans on any pad**: inferred (0157 opens it; its panel count is not read).
- **A battle of 3 - 4 entrants reads each human's pad through +0x2F4**: inferred from 0161's reading for P1 / P2.
- **Teams** (the rule and each slot's team): inferred: the D slot's team byte and the SETTINGS team flag are not read yet; `'M'` carries
  the 8 D slots and the rules (0159), so they travel if they live there. Stage 2 reads them in both exes and adds them to the site check.
- **The results screen with 3 - 4 humans** (0147's confirm bit per slot): inferred to work slot by slot (the panel builder's loop is
  over the 8 slots, proven for the loop at 0x02181040; the other humans' bit kept clear as for two).

Stage 1 relies on none of these: 0173 adds no game-exe address (the site check is unchanged).

## The room window for up to 3 guests (stage 3)

The host's window: the code (as 0162: on the clipboard), then a list "player 2 / 3 / 4: connected (direct, 25 ms) / connecting /
left", the number of players the room is for (2 - 4, the host picks), and **Start** once every PC reaches every other (`Mesh::Ready`);
a player who drops before Start frees the slot (a new guest takes it). A guest's window: the paste box (as now), then "player N of the
room: connected to the host; connected to players ..." and "waiting for the host to start". `RoomView::peers` / `peersUp` (0173) and
`Mesh::Text` give the words; the codes never show.

## Stages

1. **The net core (0173, done):** the mesh over iroh, a link per player, GekkoNet of N, the host's match hub, the hold of N, desyncs
   naming the player, a leave mid-match. Behind the setting: nothing changes for two players (every test of 0101 - 0172 passes
   unchanged). Tests: rooms of 3 and 4 PCs in memory with loss and reordering, battles of 3 and 4 with and without the simulated link,
   a leave mid-match, a desync named; three real iroh rooms through the local relay with a battle of three.
2. **The select and the set-up** (needs the game; each site read in both exes first): the probe's arrays of 4, the stand-ins per
   remote human (kpad1 - kpad3, with Cemu controller profiles the bats write), each guest's pick into its slot, the host's CPU / empty
   slots and teams in the set-up, the placeholders, the place pads, the results; through the With Friends select (waits on the probe). Then a hello per slot and
   `CEMU_SMASH4_NET_PLAYERS` played for real.
3. **The room** for up to 3 guests: the game's own With Friends room if the probe gets there (the user's choice), else the room
   window (above).
4. **Tests with the user:** 3 PCs (a FFA with a CPU), then 4, then teams; a leave mid-match; a desync log; the recording of N.

## Risks

- **Bandwidth and CPU:** each PC sends its inputs to 3 others (GekkoNet's input datagrams are small; not measured over a real
  network yet: `StatsText` now gives each remote's kB/s); every PC re-simulates
  for the slowest player's late inputs, so rollbacks are as long as the worst connection's. The tests' 4 players with a 20 ms +- 8,
  3 % lossy link saw ~2000 loads in 500 frames over 4 PCs.
- **The slowest connection sets everyone's delay.** A player on the relay far away raises all four's delay.
- **More moving parts in the select** (stage 2): four PCs agreeing on one set-up, stand-ins needing configured controllers, more
  ways for a set-up to differ (the hello's checks catch them before the battle).
- **GekkoNet's N-player paths** are less used than its two-player one: the leave test found the re-connect after a local leave
  (worked around in Smash4Net); a desync or a leave in a real 4-player match is stage 4's to see.
- **NATs:** 3 - 6 connections per room instead of 1; each may end on the relay. The relay carries everything that can't go direct.
