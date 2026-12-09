# Smash 4's online lobby and menus: research for hosting / joining (2026-12-09)

**Decision (the user, 2026-12-09): design (c), our own room on the local Smash menus, with With Friends' rules** (the
creator sets the first match's rules, then the last-placed player; each player picks their own fighter and a stage, the
stage drawn from the picks with a shared seed; ready states; back to the character select after each match), and no
console online files. The game-side findings, the corrected set-up address (not `0x02FF69AC`: the character select's
confirm `0x02176C04`) and the patch plan are in `docs/room-design.md`.

Question: can Smash 4's own online lobby and menus be used for hosting and joining our rollback netplay matches,
so that it works like the real online mode or Slippi? That means a host's room, the host's rules and stage, a
one-sided character select with ready states, and rematches back in the room. Today a match is set up by hand: both
players set up the same local match, and at the battle's first frame a hello and a match descriptor are agreed
(`docs/rollback-phase3.md`).

Sources: the vanilla executable `cross_f_v288.rpx` (strings, RTTI names, the scene table, a few disassembled
functions); Cemu's source at our base (`29f2f1f` plus our patches; read-only); public pages, each accessed
2026-12-09 unless another date is given. Earlier notes this builds on: `research_notes/Smash 4 modpack netcode
upgrade/smash4_online_today.md` and `mods_sync_matchmaking.md` (2026-10-23).

Confidence: **high** means read in the code or in an official source; **medium** means a community source or a
strong inference; **low** means a guess, flagged as such.

## Summary

- **The game's own lobby is With Friends.** The room creator sets the rules and picks a fighter and a stage. Friends
  join from the friend list, pick their own fighter and stage on their own console, and practise while they wait. The
  host starts once two or more players are in. After the first match, the player who finished last sets the rules.
  This is the closest mode to the user's room model, but it only exists on top of NEX friends, matchmaking and the
  Pia P2P session.
- **The network stack is all inside the game.** The executable contains both NEX (Nintendo's game-server client) and
  Pia (Nintendo's P2P library). Cemu only provides sockets (`nsysnet`) and the account, friend and network services
  (`nn_act`, `nn_fp`, `nn_ac`). Pia has only an Internet (NEX) mode. There is no LAN mode.
- **Servers.** Nintendo's servers are gone. Pretendo runs Smash for Wii U (public since April 2025: With Friends and
  With Anyone work; Conquest and Spectate don't). Every route to Pretendo, and to Cemu's online mode in general, needs
  files dumped from a real Wii U. Under the user's new rule that is not allowed.
- **Recommendation: (c), our own room on top of the local Smash menus**, plus a Cemu overlay. (a) is ruled out by
  the console-files rule. (b), emulating NEX, friends and Pia locally, is possible in principle but costs months.
  Its hardest part, handing the game's lockstep online battle to our rollback, is still unexplored. The first step
  for (c) is under [Recommendation](#recommendation).

## 1. The online modes as a player sees them

### The menu (Wii U, v1.1.x)

Online → **With Friends** / **With Anyone** (For Fun, For Glory) / **Spectate** (bet gold on matches, World Status,
Replay Channel) / **Share** / **Online Events** (Tourneys, Conquest). Each one has a scene in the executable (see §2).
Source: the Wii U manual, ch. 18-19 ([Nintendo, manual PDF, 2015/2016](https://csassets.nintendo.com/noaext/image/private/t_KA_PDF/manual-WiiU-Super_Smash_Bros));
[SmashWiki: Online play](https://www.ssbwiki.com/Online_play). Confidence: high.

### With Friends: the room (closest to the user's model)

- **Who can join.** Only friends: "To battle against friends in With Friends mode, you must have registered each
  other as friends." There is no public room list. You "start a new game and wait for other players or select a
  friend's game that has space available" (manual ch. 18). A friend's room is found through their friend presence
  (`nn::fp` GetFriendPresence / UpdateGameMode, which the executable imports; see §2). Confidence: high.
- **Hosting** (manual, verbatim):
  "1. Select New Game. 2. Set the rules and choose your fighter, and then press [+]. 3. Select a stage. 4. Practice
  while you wait for other players. Once there are at least two participants, press [+] when you're ready to start the
  battle."
- **Joining:** "1. Select the game you want to join. 2. Select your character and press [+]. 3. Select the stage you
  want to play. 4. Practice while you wait."
- **Rules.** "You can set up any rules you want. The player who first opens the room sets the rules for the first
  match. For each subsequent match, the player who finishes in last place can set up the rules."
  ([smashbros.com, How to play: Online Smash, 2014](https://www.smashbros.com/wiiu-3ds/us/howto/gamemode1.html)).
  SmashWiki says With Friends has "all the usual options", but "Special mode and 8-Player Smash are not available"
  ([SmashWiki: With Friends](https://www.ssbwiki.com/With_Friends)). Confidence: high.
- **Stage.** Every player picks a stage on their own console (host step 3, joiner step 3). One of the picks is played.
  How it is chosen isn't documented officially. Players report that choosing Random "will automatically pick one of
  the other peoples' choices" in Smash 4 and Ultimate
  ([GameFAQs thread, ~2019](https://gamefaqs.gamespot.com/boards/234547-super-smash-bros-ultimate/77354600)).
  Likely a random pick among the players' choices. Confidence: medium.
- **Character select.** One-sided: each console picks only its own fighter and costume. There is a "ready" step: the
  host's press once at least two are in, and the joiners' press after their picks. Confidence: high (manual).
  Waiting is spent practising on a dedicated stage (the executable has `X07_SBX_OnlineRenshuuStage`,
  `CRS07_Online`, `OnlineTraining_f`). No character-select timer is documented for With Friends. Confidence: medium.
- **Custom fighters (custom moves, equipment) and Mii Fighters** are allowed: customisation can be enabled "when
  playing online with friends", and is unavailable "when playing online with anyone"
  ([SmashWiki: Character customization](https://www.ssbwiki.com/Character_customization)). The rules have the
  "Custom fighters" switch (manual ch. 17, item 3). Confidence: medium-high.
- **Name tags and controls.** Custom controls are saved to a name. Choosing that name on the character select loads
  them, and in With Anyone "no name appears on screen, but selecting the custom name still loads the controls"
  (search summary of [SmashWiki: Controls](https://www.ssbwiki.com/Controls); not read in full). What name other
  players see online (Mii / account name versus name tag) wasn't confirmed. Confidence: medium for the controls,
  low for the displayed name.
- **Chat.** Game Chat (voice, GamePad microphone) "before and after battles ... in the same room", and taunt messages
  during battle (manual ch. 18). Pia's voice code (VCT) is in the executable. Confidence: high.
- **After a match.** The results screen; you can view the players' profiles (manual). Then the room's next match:
  new rules from the player who finished last, then fighters and stages again (official site). Whether the flow goes
  back to the character select or straight to the next rules isn't documented. Confidence: medium.
- **Players.** Up to four ("Battles can have up to four players"). No 8-Player Smash online.

### With Anyone: For Fun / For Glory

- **For Fun:** a random stage (not Final Destination, Ω forms or the Miiverse stage), all items, only wins recorded.
  Smash (FFA) or Team Smash. Stages that encourage camping were rarely chosen on Wii U
  ([SmashWiki: For Fun](https://www.ssbwiki.com/For_Fun)).
- **For Glory:** Final Destination / Ω forms only, no items, customisation off, no Mii Fighters. 1-on-1 (2 stocks,
  5 min), 2v2 (2 min), or FFA. Wins and losses recorded, GSP. AI replaces a player who leaves. 15 s idle kick
  (stick only) ([SmashWiki: For Glory](https://www.ssbwiki.com/For_Glory)).
- **Matchmaking** is automatic: "Wait for the other players to join. When they have, the match will begin." Team
  Smash can have two players on one console ("Two Players"). Nobody chooses the stage or rules (manual). For a room
  model this mode doesn't fit.

### Spectate, Conquest, Tourney

- **Spectate** = watch and bet gold on other players' online battles, plus replays. Its data is uploaded: "The first
  time you enter the Online menu, you can select whether or not to upload your replay data to Spectator mode"
  (manual). Pretendo's Smash server implements the matching DataStore replay methods (GetNextReplay,
  PrepareGetReplay, PreparePostReplay). So spectating is most likely replays served by the server, not live P2P
  viewing. Confidence: medium (inferred).
- **Conquest:** With Anyone matches as featured fighters score points for a team. It needs a live event from the
  server. It ended Jan 2019, and Pretendo doesn't support it.
- **Tourney:** needs Miiverse. Defunct since Nov 2017; Pretendo has the handlers commented out.

## 2. The network stack in the executable

### What is linked in (cross_f_v288.rpx)

- **Imports** (`.fimport_*`): `nn_act` (incl. `AcquireNexServiceToken`, `GetPrincipalId`, `IsNetworkAccount`),
  `nn_fp` (friends: `GetFriendList`, `GetFriendPresence`, `UpdateGameMode`, `AddRecentPlayRecord`, `LoginAsync`,
  `SetNotificationHandler`, `AddFriendRequestAsync`), `nn_ac` (`ConnectAsync`, `GetAssignedAddress`,
  `IsApplicationConnected`), `nsysnet` (BSD sockets, `getaddrinfo`, NSSL), `nlibcurl`, `nn_boss`, `nn_olv`
  (Miiverse), `nn_uds` (`nn::uds::Cafe`: the 3DS-as-controller link), `nn_nfp` (amiibo). Confidence: high.
- **NEX is statically linked**, with RTTI: 431 `nn::nex::` class names, e.g. `RendezVous`, `SecureConnectionClient`,
  `PRUDPEndPoint`/`PRUDPStream`/`PRUDPMessageV1`, `MatchmakeExtensionClient`, `MatchmakeSession`,
  `MatchmakeSessionSearchCriteria`, `PersistentGathering`, `MatchmakeRefereeClient`, `NATTraversalClient`,
  `NATTraversalEngine`, `NATTraversalRelayClient`, `DataStoreLogicServerClient`, `NgsFacade`, `RC4Encryption`,
  `HMACChecksum` (strings `0x10237C30`-`0x10251FC8`). Pretendo gives the game's NEX version as 3.6.0, access key
  `2869ba38`, and auth server build string `build:3_9_19_2005_0`
  ([super-smash-bros-wiiu nex/secure.go, authentication.go](https://github.com/PretendoNetwork/super-smash-bros-wiiu)).
  Confidence: high.
- **Pia is statically linked without RTTI**, but its log strings name its parts (`0x10246810`-`0x10250914`):
  `Pia BackgroundScheduler`, the heaps `pia common/inet/session/transport/chat heap`, `Pia SendThreadStream` /
  `ReceiveThreadStream`, `NexFacade` (Pia's bridge to NEX), `NatTraverser`, `NatDetecter` (NAT-check servers
  `nncs1.app.nintendowifi.net` / `nncs2...` at `0x102489B2`), `NexConnectStationJob`, `CreateSessionJob`,
  `JoinSessionJob`, `ProcessJoinRequestJob`, `InetProcessHostMigrationJob` (host migration), `RelayRouteManager` (relaying
  through another station), `SessionClockProtocol`, `RttProtocol`, `ReliableSlidingWindow`, `LatencyEmulator`
  (debug), `VoiceProtocol`/VCT (chat).
  - **Protocol name table** (`0x1024C42C`): Station, Session, Gateway, SyncOld, Clone, Sync, KeepAlive,
    ReliableBroadcast, SessionClock, Unreliable, RoundrobinUnreliable, Reliable, Feedback, RelayService.
  - **Version.** The `...Old` packet / chunk / message classes and the "signature key" settings (HMAC) point to a
    pre-5.7 Pia. Confidence: medium; the exact version wasn't found.
  - **No LAN network mode.** No LAN / broadcast-discovery session code. Only the Inet / NEX facade, which agrees with
    Smash Wii U having no LAN play. Confidence: medium-high (strings absent; dead-stripped code can't be fully
    excluded).
- **The game's own net layer `lib::net`**:
  - `NetConnect`: a thread made in `0x03384704` through the game's thread helper `0x033FCD70`. The entry looks to be
    `0x03384658`, with a 0x2000 stack.
  - `lib::net::SubUpdater`: threads made in `0x03386B40` and `0x03386DBC` (priority 0x11, stack 0x20000), called
    from `0x02A0DF24`, `0x02A14268` and `0x02A0E1B4`.
  - `NetSystem`: referenced in `0x0339BFE0`.
  - Task names `InetStart` (`0x033AA048`), `Login`, `Logout`, `TaskMatching` (`0x033AAC7C`), `Referee`, `Search`,
    `DataStore`, `Update`, `TerminateStart`, `TaskCleanup`.
  - `lib::net::NetUds-1.0.0` and `NetVoiceChat`.
  - App-level online code sits around `0x029F0000`-`0x02A30000`: the play report (`preport`, with `Foul*Cnt`,
    `DisconnectionCnt`, `PenaltyCnt`), `param/net/spec_conquest.bin` and `spec_compe_*.bin`.
  - These threads also exist in local play (our probe logs: `NetConnect`, 2 × `lib::net::SubUpdater` at a local
    battle's start). Confidence: high for the names and addresses; the roles are inferred.
- **The pad slots 17-24** (pad manager `0x1057581C`) are the 3DS-as-controller slots (`nn::uds::Cafe`,
  `NetUds-1.0.0`, scenes `Uds3ds*`), not online players. The earlier note "3DS / network" (docs/minecraft-world.md)
  should read "3DS (UDS)". Confidence: medium-high.

### Scenes (factory addresses from the scene table `0x100CBD64`, name → factory)

| scene | factory | role |
|---|---|---|
| `MenuViewWifiScene`, `MenuViewWifiEnjoyScene`, `...EnjoyTeamScene`, `...SeriousScene`, `...SeriousTeamScene`, `...WatchScene`, `...OtherScene` | `0x02A6BA30`, `0x02A6BB90`, `0x02A6BC40`, `0x02A6BCF0`, `0x02A6BDA0`, `0x02A6BE50`, `0x02A6BAE0` | Online menu: With Anyone For Fun / For Glory (+ team), Spectate, other |
| `WifiViewTopScene`, `WifiViewExitScene`, `WifiViewFriendListScene` (script `ui/script/app/wifi/wifi_view_friend_list_scene.xtal`) | `0x02A6F5A8`, `0x02A6F658`, `0x02A6FCCC` | online top / exit / the friend list (rooms) |
| `MeleeFriendSequenceScene` | `0x02A6CC10` | With Friends flow (root controller's sequence id 5) |
| `MeleeAnyoneSequenceScene`, `MeleeViewAnyoneMatchingScene`, `MeleeViewMatchingScene` | `0x02A6CCC0`, `0x02A6D3EC`, `0x02A6CF8C` | With Anyone flow (id 6), matchmaking screens |
| `CharacterSelectFriendScene`, `CharacterSelectInternetScene` | `0x02A6DCDC`, `0x02A6DD8C` | online character selects |
| `MeleeViewResultScene`, `MeleeViewParticipationScene` | `0x02A6D12C`, `0x02A6D28C` | results, participation |
| `WifiConquestSequenceScene`, `WifiWatchSequenceScene`, `WifiShareSequenceScene`, `WifiUserCompeRootSequenceScene` | `0x02A6F714`, `0x02A6F9D4`, `0x02A6FE38`, `0x02A70314` | Conquest, Spectate (id 9), Share (id 10), Tourney (id 13); Conquest gets no id in the set-up's map |
| `CommonNetInfoScene`, `BootViewNetworkConfirmScene` | `0x02A6A6B8`, `0x02A6AFE0` | network notices |
| `MeleeLocalSequenceScene` | `0x02A6CB60` | local Smash (today's path) |

The root sequence controller's set-up `0x02C841E4` maps these sequence scenes to ids (`MeleeFriendSequenceScene` = 5
at `0x02C85C08`-`0x02C85C10`, `MeleeAnyoneSequenceScene` = 6 at `0x02C85C40`-`0x02C85C44`). Its launcher
`0x02C881D4` starts the one the menu picked (see docs/boot-training.md). Confidence: high.

### How online battles exchange data

- **Lockstep on inputs, no prediction.** Every console simulates every frame and waits for everyone's input. There is
  a fixed input delay plus stalls, and load / event messages (e.g. a Final Smash loaded). A console that disagrees
  disconnects ([SmashWiki: Online desynchronization](https://www.ssbwiki.com/Online_desynchronization),
  [Wi-Fi lag](https://www.ssbwiki.com/Wi-Fi_lag)). Confidence: medium (community; consistent with the code: Pia
  Sync / SessionClock protocols, no rollback code).
- **Delay.** Not found in a reliable source and not measured. Smash 4 has ~3 frames of input lag offline (SmashWiki's
  figures conflict); the online buffer depth is unknown.
- **Which Pia protocol carries the inputs** (Sync, SyncOld, Unreliable...) and **where the battle reads the remote
  player's input** were not found in this pass: Pia has no RTTI, and the import calls need relocation-aware xrefs.
- **Where the online battle starts.** The battle RNG is seeded through `0x02D87E00` from four match set-ups:
  `0x0285BC7C` (call `0x0285BD8C`), `0x02FB8294` (`0x02FB82E4`), `0x02FDA2B0` (`0x02FDA3B8`) and `0x02FF69AC`
  (`0x02FF6A0C`). Local Smash uses `0x02FF69AC` (probe 0). One of the other three is probably the online set-up
  (seed agreed over the session). Not confirmed. Confidence: low.
- **Cheap ways to settle these:** log the seed caller, the Pia send / receive sizes per protocol port, and the
  pad-read path during one online match. That needs an online match (design (b)'s menu probe, or someone with
  Pretendo files, who doesn't count as a player under the rule).

### How Cemu sees it (`src/`, our base tree)

- `ActiveSettings::IsOnlineEnabled()` = valid online account **and** `HasRequiredOnlineFiles()` **and** a network
  service of Nintendo / Pretendo / Custom (`src/config/ActiveSettings.cpp`).
- **The files** (`iosuCrypt_checkRequirementsForOnlineMode`, `src/Cafe/IOSU/legacy/iosu_crypto.cpp`):
  - `otp.bin` (1024 bytes) and `seeprom.bin` (512);
  - every certificate under `mlc01/sys/title/0005001b/10054000/content/`: `ccerts/WIIU_*_CERT.der` with their
    `*_RSA_KEY.aes`, and `scerts/CACERT_*`.
  - The client keys are AES-encrypted with a key from the OTP. That is the log's "IOSU_CRYPTO: No otp.bin found.
    Online mode cannot be used".
- `nn_act::AcquireNexServiceToken` (`nn_act.cpp:625`, `iosu_act.cpp: AcquireNexToken`): asks the account server
  (NAPI over HTTPS with client certs) for `{token, nexPassword, host, port}`. The game then talks to that host with
  its own NEX code over Cemu's sockets.
- `nn_fp` (`iosu_fpd.cpp`): Cemu logs into the friends server with its own NEX client (`src/Cemu/nex/prudp.cpp`,
  `nex.cpp`, `nexFriends.cpp`, ~2,900 lines). It stores presence `GameMode {joinFlagMask, matchmakeType, joinGameId,
  joinGameMode, hostPid, groupId, appSpecificData[0x14]}` (`iosu_fpd.h:66`). Offline, `LoginAsync` returns success
  without logging in.
- `nn_ac`: always "connected". `GetAssignedAddress` returns the host's local IP (`nn_ac.cpp:129`). `nsysnet`
  `getaddrinfo` / `gethostbyname` go to the host resolver (`nsysnet.cpp:1349`, `:1452`).

## 3. Servers today

- **Nintendo Network:** Wii U / 3DS online ended 8 Apr 2024
  ([Wikipedia: Nintendo Network](https://en.wikipedia.org/wiki/Nintendo_Network)).
- **Pretendo:** Smash for Wii U and 3DS left beta and became public on 11 Apr 2025
  ([Pretendo on X](https://x.com/PretendoNetwork/status/1910780460981968955)).
  - **Status page (undated):** Wii U "Public", with SSSL3 support. "All game modes" work except the Miiverse stage,
    Conquest and Spectating. The server "can't create new rooms for now" ("communication error" usually means a full
    room) ([Unofficial Pretendo wiki: Game Support Status](https://wiki.pretendo.zip/game-support-status)).
  - **Server code:** AGPL-3.0, NEX 3.6.0. It implements Secure Connection, NAT Traversal, MatchMaking /
    MatchMakingExt / the SSB4 MatchmakeExtension, the SSB4 DataStore (GetApplicationConfig, profiles, GSP chart,
    replays), and empty MatchmakeReferee / Ranking. Reports are discarded. `go.mod` depends on a 2026-05-01 gRPC
    commit, so it is maintained in 2026
    ([github.com/PretendoNetwork/super-smash-bros-wiiu](https://github.com/PretendoNetwork/super-smash-bros-wiiu)).
  - **Players:** few. A July 2026 forum thread: public "but there is simply not a lot of people playing it" (search
    snippet; the forum blocks automated reads).
  - **Mods:** cheats and mods are allowed only in private lobbies where everyone consents; public cheating gets
    account, then console, bans (Code of Conduct and FAQ, via the 2026-10-23 notes).
- **How a Cemu user connects to Pretendo:** a PNID set up on a real Wii U, then Dumpling on that Wii U to dump
  `otp.bin`, `seeprom.bin`, the certificates and the account files. Cemu's Account settings → Network Service:
  Pretendo ([Cemu online guide](https://cemu.cfw.guide/online-play.html): "Online files dumped from your Wii U with
  Dumpling"; keep the Wii U). **There is no route to the official Pretendo server without a console.**
- **Self-hosted Pretendo** ([pretendo-docker, Cemu page](https://matthewl246.github.io/pretendo-docker/setup/connecting/cemu/),
  undated):
  - A "Without a Wii U" method writes an all-zero `otp.bin` / `seeprom.bin` plus a generated `account.dat`
    (`scripts/create-cemu-online-files.sh --fake-dumps`). It "requires using an account server patch that disables
    console verification", and "The fake OTP and SEEPROM dumps will not work on the official Pretendo server".
  - Cemu still checks for the certificate files (`sys/title/0005001b/10054000`), which come from a console. So this
    route meets the rule only with a patched Cemu, and it runs the whole Pretendo stack (Docker, Postgres, account,
    friends, MinIO, an HTTP proxy) on one PC.
- **Cemu's own online support:** the console's online stack, emulated. Network Service Offline / Nintendo / Pretendo
  / Custom (`network_services.xml` URL overrides). All of them need the dumped files above. Cemu has no netplay.
- **Other routes:**
  - No LAN / local wireless play exists for Smash Wii U (§2; [SmashWiki: Local Wireless](https://ssbwiki.com/Local_Wireless)
    lists 3DS and Ultimate only).
  - XLink Kai / LAN tunnels have nothing to tunnel.
  - [Smash4PC](https://github.com/josiahg2502-glitch/Smash4PC) claims Pretendo online (so the same account files).
  - No community server for Smash 4 Wii U other than Pretendo was found.

## 4. Designs compared

### (a) The game's online lobby on Pretendo, our rollback takes over the battle

- **What the player needs:** a Wii U to dump `otp.bin` / `seeprom.bin` / certificates / account, a PNID, Pretendo
  service, and both players as friends.
- **Hand-over:** at the online battle's first frame, the same barrier as today. The game has already agreed the
  stage, rules, seed and fighters through the session, so the descriptor's G checksum should match. Each side's local
  player is on its local port. The remote player is the online battle's network input, which has to be found (§2,
  not found yet) and fed from GekkoNet instead. The game's own lockstep wait and its per-frame sends have to be cut
  for the battle's length.
- **What breaks if the game thinks it is online during rollback:**
  - The Pia session keeps running on the `lib::net` / Pia threads. If its heaps are in the snapshot, a restore rewinds
    sequence numbers and the session clock: kicks, host migration.
  - Messages the battle sends (load events, Final Smash loads, the idle and foul checks, the results) would be sent
    again on every re-run.
  - The 15 s idle kick and the disconnect-to-AI swap react to stalls.
  - The play report counts fouls.
- **Effort:** menus free; hand-over 1-3 months of RE plus tests. **Risk:** high (unknown input path, side effects).
  **Terms:** Pretendo allows mods only in consenting private lobbies (With Friends among modpack players is that).
- **Without console files:** **no.** The official Pretendo server needs console-dumped files; the fake-dump route
  works only on a self-hosted server with console verification patched out, which is design (b) with Pretendo's
  server. **Ruled out.**

### (b) The game's online UI without Nintendo's or Pretendo's servers (Cemu answers, peer to peer)

Cemu reports "online" without files and answers the account and friend services itself. A small NEX game server
(ours) runs on the room host's PC. The game's own NEX and Pia code then talk to it and to each other over Radmin VPN.
What has to be emulated:

1. **Cemu, the online gate:** a "netplay online" mode in which `IsOnlineEnabled()` is true with no
   otp / seeprom / certificates (none are used, since nothing goes to Nintendo / Pretendo HTTPS).
2. **`nn_act`:**
   - a network account (`IsNetworkAccount` = 1);
   - a PID per player (from the netplay identity);
   - `AcquireNexServiceToken` returning `{token, nexPassword, host = room host's VPN IP, port}` made up locally
     (no account server).
3. **`nn_fp`:**
   - the friend list = the other players;
   - presence exchanged over our control channel (`UpdateGameMode` → the peer, `GetFriendPresence` ← the peer's,
     with `joinGameId` = the gathering id);
   - the friend notifications;
   - Mii and screen name from the Cemu account.

   Cemu's `iosu_fpd` already has every structure and the notification queue. Only its backend
   (`NexFriends`) would be replaced.
4. **A NEX game server** (auth + secure, PRUDP v1, NEX 3.6, access key `2869ba38`):
   - Kerberos-style ticket (we choose the keys);
   - SecureConnection Register / RegisterEx (station URLs);
   - MatchMaking / MatchMakingExt / the SSB4 MatchmakeExtension for create / join / leave gathering, session URLs,
     host change;
   - NotificationEvent to the clients;
   - NAT Traversal (relay probe requests);
   - the SSB4 DataStore's GetApplicationConfig / GetProfiles / PostProfile (whatever With Friends calls);
   - MatchmakeReferee / Ranking as no-ops.

   Two ways to build it:
   - **(b1)** run Pretendo's Go server (AGPL-3.0) with `PN_SSBWIIU_LOCAL_AUTH` and stand-ins for its account and
     friends gRPC services and Postgres. This is the fastest prototype, but each host then runs Postgres and Go
     services.
   - **(b2)** a minimal server inside our Cemu, reusing Cemu's PRUDP / NEX client code, implementing only the With
     Friends calls. One program, no install.
5. **NAT check:** the game resolves `nncs1/nncs2.app.nintendowifi.net`. Cemu's `getaddrinfo` would map them to a
   tiny UDP responder. Over Radmin there is no NAT, and Pia connects directly to the station URLs.
   `GetAssignedAddress` must return the Radmin adapter's IP, not the LAN one (today it picks the host's local IP).
6. **Pia:** nothing to emulate. It runs in the game, with the session key from our gathering.
7. **The battle:** the same hand-over as (a), with all its unknowns and risks.

- **Is Cemu's HLE enough?** For the account, friend and network services, yes: they are HLE in Cemu and easy to
  redirect. NEX and Pia are inside the game, so the server side has to be a real protocol peer. That is the bulk of
  the work.
- **Effort:** 3-6 weeks for (1)-(5) to reach a working With Friends room, plus 1-3 months for (7).
- **Risk:** high, and the risk is mostly in (7):
  - the game's NEX calls (DataStore config, version or profile checks) may want answers we can only guess
    (Pretendo's code helps);
  - two-player rooms only would be simplest;
  - a mismatch shows up as a "communication error", not a log line.
- **What the player needs:** nothing beyond the game and our Cemu. The host also runs the server (inside Cemu in
  (b2)).
- **Terms:** no Nintendo or Pretendo service is used. NEX reimplementation has precedent (Pretendo). Using
  Pretendo's code makes that part AGPL-3.0 (fine if published).
- **Without console files:** **yes**, by design.
- **Fit with rollback:** the menus would be the game's own (room, presence, chat, practice while waiting, rematch
  rules). But the battle must leave the game's online battle mode, so the game's online flow after the battle
  (results exchange, next match) has to survive a battle it didn't sync itself. Unknown.

### (c) Our own room on top of the local Smash menus (the fallback)

Both Cemus run local Smash (`MeleeLocalSequenceScene`, today's path). Our control channel (the S4NC messages next
to GekkoNet) carries the room. The game is told the other player's picks.

- **Room:** host / join over Radmin (our hello). The host's rules and stage. Optionally With Friends' own rules:
  the creator sets the first match's rules and the last-placed player the next; each player picks a stage and one of
  the picks is drawn with a shared seed.
- **Character select:**
  - Each player uses only their own slot (host P1, guest P2 on both games, the pad layout of today's hello).
  - The other slot shows the remote fighter and costume, written by Cemu as messages arrive.
  - Name and controls: the remote's name tag and its control settings go into a spare local name entry. Pads go as
    raw records, so the receiving game must map them with the owner's control settings.
  - Custom set: the remote's custom moves and equipment go into a local customisation slot or the match settings.
  - The "ready" state: our overlay. The local Start is held until both are confirmed.
- **Battle:** today's barrier and descriptor (it already compares stage, fighters, stocks / time, the RNG).
- **After the battle:** local Smash returns to the character select, which is the room for a rematch.
- **Overlay:** Cemu's ImGui overlay for the room, the other player's pick, ready and ping.
- **RE needed:**
  - the local character select's per-slot state (kind, costume, human / CPU, name index, custom flag);
  - the rule struct;
  - the stage-select result;
  - the save's name entries with their controls (`0x0300074C` player-slot singleton: UTF-16 name at `+0x66`;
    `docs/new-fighter-slot.md`);
  - the custom slots.

  Most of it can be written at one place, the match settings just before the local battle set-up (`0x02FF69AC`),
  with the character select only shown, not driven.
- **Effort:** 6-10 weeks. **Risk:** low-medium: no server, no session, no online battle mode; the battle path is the
  one already working.
- **What the player needs:** nothing new.
- **Terms:** none.
- **Without console files:** **yes**.
- **Missing compared with (b):** the game's own room screens (friend list, practice while waiting, game chat). Our
  overlay stands in for them. Voice chat would be Discord.
- **Spectators:** GekkoNet spectator sessions, which a room can list.
- **4 players:** the same messages per slot; rollback cost grows with players.

### Comparison

| | (a) Pretendo lobby | (b) local NEX / friends stub | (c) own room on local menus |
|---|---|---|---|
| console files needed | **yes: ruled out** | no | no |
| servers | Pretendo | ours (host's PC / in Cemu) | none (peer to peer over our channel) |
| game UI | real online menus | real online menus | local Smash character select / stage select + overlay |
| battle hand-over | online battle → rollback (unknown, hard) | same as (a) | none: today's local battle |
| effort | 1-3 months (hand-over) | 2-5 months | 6-10 weeks |
| risk | high | high | low-medium |
| terms | Pretendo rules (private consenting lobbies) | none (AGPL if Pretendo code) | none |

## Recommendation

**Requirement (the user, 2026-12-09): players never dump online files from a Wii U.** No `otp.bin`, `seeprom.bin`,
console certificates or keys, nothing beyond the game dump they already play with. A design that needs them is out.

- **(a) is out.** Pretendo requires console-dumped files from every Cemu user. The only fake-file route is a
  self-hosted server with console verification disabled, and that is (b).
- **(b) works without files,** but the stub server and friend emulation are big jobs. Worse, it still ends at the
  unknown hand-over from the game's lockstep online battle into rollback. That hand-over decides whether the real
  menus are usable at all.
- **(c) works without files,** keeps today's proven battle path, and needs only local-menu RE plus our own protocol.

**Recommend (c).** Model the room on With Friends' rules (creator's rules first, then the last-placed player's; a
stage drawn from the players' picks; one-sided picks; ready states; back to the character select for rematches).
Show the room in a Cemu overlay.

**First step for (c) (cheap; proves or kills it in days).** Hook the local match set-up `0x02FF69AC` in our Cemu
(HLE, like the seed hooks). Overwrite slot 2's fighter kind, costume and player type on the host's game, and slot
1's on the guest's, with the values the other side sends in a new S4NC message. Then run one battle on two PCs and
check:
- that the barrier's descriptor agrees with each player having picked only their own fighter;
- that the right fighters load on both sides.

If the battle loads the overwritten fighters (models, sounds, the results screen too), (c) is proven, and the rest is
UI. If it doesn't (state copied earlier, e.g. from the character select into resources), the next place to write is
the character select's slot state.

**If (b) is wanted later, its cheap kill test (2-4 days).** In our Cemu:
- force `IsOnlineEnabled()` without files;
- make `AcquireNexServiceToken` return `127.0.0.1:<port>` with a made-up token;
- make the friends service return an empty list;
- run a UDP logger on that port.

Enter Online → With Friends. If the game sends a PRUDP SYN to the logger, the stub path is open. If it stops before
(an error screen from `nn_act`, `nn_olv`, BOSS or a version check), (b) gets costlier, or dies if the check can't be
answered. Its real go / no-go is still the battle hand-over (§2's open items): find the online battle's
remote-input path and whether Pia's heaps can stay out of the snapshot.

## 5. Other things that matter

- **Online-only restrictions** (all from §1):
  - For Glory: FD / Ω only, no items, no customs, no Miis.
  - For Fun: random stages without FD / Ω / Miiverse, items on.
  - With Friends: any rules and customs, but no Special Smash and no 8-Player.
  - Online is 4 players at most. Taunt messages and game chat in rooms. Idle / foul penalties (the play report's
    `Foul*Cnt`).
- **The modpack online:**
  - Nothing in the sources says the game or a server hashes game files. The only protection is desync detection,
    which disconnects ("the player using a hack is instantly disconnected ... upon using a move that could
    desynchronize the game", [SmashWiki](https://www.ssbwiki.com/Online_desynchronization)).
  - Identical modpacks on both sides "generally do not cause a desynch".
  - In (b) or (c), our hello already compares the executable and the gameplay files.
  - Whether the online character selects show added fighters (kind expansion) wasn't checked. They are separate scenes
    (`CharacterSelectFriendScene`, `CharacterSelectInternetScene`), so they may need the same patches as the local one.
- **"The latest version of the game must be downloaded to access online modes"**
  ([SmashWiki: Online play](https://www.ssbwiki.com/Online_play)). How it is checked wasn't found. It matters only
  for (b).
- **Spectators:** the game's Spectate works from uploaded replays (§1), not live. For live watching, GekkoNet's
  spectators.
- **4-player rooms:** the game supports up to 4 online, and (b) would get that for free in the menus. (c) needs per-slot
  messages, and rollback cost grows with the player count.
- **Unknown string `o2Ug1pIp9Uhri6Nh`** (referenced from the online code near `0x029FD018`): a 16-character key or
  password, possibly for DataStore or BOSS. Not investigated.

## Open questions

- Which Pia protocol carries battle inputs, the online input delay in frames, and where fighters read the remote
  player's input in an online battle.
- Which of the four match set-ups is the online one (`0x0285BC7C`, `0x02FB8294`, `0x02FDA2B0`).
- How With Friends resolves several stage picks (community: random among the picks), and what happens between
  matches on screen.
- The Pia version; whether any LAN code survives dead-stripping.
- The current Pretendo status beyond the unofficial wiki: Pretendo's own site and forum refuse automated reads
  (HTTP 403).
