# iroh spike: connecting two players without a VPN, a server of ours, or a shared IP

The stand-alone test for room-design.md R7 ("Decision (2026-12-10): build R7 on iroh"). No game and no Cemu: a Rust
static library with a small C API (`tools/iroh_spike`), a C++ test program linked against it with MSVC, and its own
workflow (`.github/workflows/iroh-spike.yml`). The Cemu build is not touched.

**Result:** iroh can be called from MSVC C++ through a Rust staticlib with no link problems (list of system libraries
below). Two processes connect with a code that carries no IP, start on the relay, and move to a direct path by themselves;
datagrams flow at 60/s each way with no loss on loopback, both through a direct path and forced through the relay. Through
n0's real public relays it is tested on GitHub's Windows runner (two processes on one machine), not yet across two real home
networks: that needs the two-PC test at the end.

## What was built

| file | what |
|---|---|
| `tools/iroh_spike/Cargo.toml`, `Cargo.lock` | crate `smash4_iroh`, `crate-type = ["staticlib", "rlib"]`; `iroh = "=1.6.0"` (newest stable release on 2026-12-10), features `tls-ring` + `portmapper` only |
| `src/lib.rs` | the `Net` object: its own tokio runtime (2 worker threads), host / join / send / receive / status / close |
| `src/ffi.rs` | the `extern "C"` functions |
| `src/code.rs` | invite codes (encode / decode / checksum) and their unit tests |
| `include/smash4_iroh.h` | the C header |
| `spike_main.cpp`, `CMakeLists.txt` | the C++ test program |
| `examples/local_relay.rs` | a local plain-HTTP iroh relay for the offline tests |
| `tests/loopback.rs` | in-process tests through the local relay |
| `tests/two_process.sh`, `tests/n0_smoke.sh` | the two-process test (local relay / n0's relays) |
| `README.md` | the README shipped with the .exe |

## The C API (`smash4_iroh.h`)

All functions return promptly; the network work happens on the library's own threads. Only `s4i_close` waits, at most
about 0.5 s (so the other side sees a clean close rather than a time-out). Results: `0` OK, `1` pending, `< 0` an error
(`s4i_error_text` gives a sentence).

| function | |
|---|---|
| `S4iNet* s4i_create(const char* relay_url, uint32_t flags)` | starts the threads. `relay_url` NULL = n0's public relays, or one relay URL both players use. Flags: `S4I_FLAG_FORCE_RELAY` (no direct UDP), `S4I_FLAG_NO_DISCOVERY` (publish nothing, look nothing up), `S4I_FLAG_NO_PORTMAP` (no UPnP / NAT-PMP / PCP) |
| `int s4i_host(S4iNet*)` | opens a new room: a new endpoint key and a new room nonce; an earlier room or connection is closed |
| `int s4i_get_code(S4iNet*, char* buf, int cap)` | the invite code, `S4I_PENDING` until the room is ready (about 1 s with the relay reachable, at most ~10 s without one) |
| `int s4i_join(S4iNet*, const char* code)` | starts connecting; returns at once (or a code error: length / character / checksum / version) |
| `int s4i_check_code(const char* code)` | validates a code offline |
| `int s4i_send(S4iNet*, const void*, int len)` | one unreliable QUIC datagram; never blocks |
| `int s4i_recv(S4iNet*, void* buf, int cap)` | one datagram: its length, 0 when none is waiting; never blocks (queue of 4096, oldest dropped when full) |
| `int s4i_status(S4iNet*, S4iStatus*)` | state (idle / starting / waiting / connecting / connected / closed / failed), role, current path (none / relay / direct), the path it started on, RTT (us), max datagram size, ever direct + ms to the first direct path, number of paths, path switches, error, the code's relay hint, counters (sent / received / queue drops / send errors / QUIC lost packets) |
| `void s4i_close(S4iNet*)` | closes and frees |
| `s4i_error_text(int)`, `s4i_version()` | static strings |

**Mesh mode (0173, docs/rollback-4p.md):** several connections on one endpoint, for rooms of 3 - 4 PCs. The C API above is
unchanged (a mesh room's `s4i_status` is the room's own: starting / waiting / failed); added, all returning promptly:

| function | |
|---|---|
| `int s4i_set_max_peers(S4iNet*, int n)` | before `s4i_host`: the connections the room takes, 1 - `S4I_MAX_PEERS` (8); 1 (the default) is the one-guest room above |
| `int s4i_dial(S4iNet*, const char* code)` | a mesh room open: connects to another endpoint's code; the new connection's index at once |
| `int s4i_peer_count(S4iNet*)` | the connections made or being made (indices stay theirs for the room; accepted ones get one when their handshake finishes) |
| `int s4i_peer_status(S4iNet*, int peer, S4iStatus*)` | one connection's status (role host: accepted; guest: dialed) |
| `int s4i_send_to(S4iNet*, int peer, ...)`, `int s4i_recv_from(S4iNet*, int peer, ...)` | `s4i_send` / `s4i_recv` on one connection (a receive queue each) |

Every PC opens its own mesh room; the guests dial the host's code, and the host hands each guest the others' codes (Smash4Net's
`Mesh`). `cargo test`'s `mesh_of_three` (three endpoints through the local relay: two dial the host, one dials the other, every
connection up and carrying datagrams one way at a time, a fourth refused with every connection taken, one closing seen as closed by
the others while they keep theirs) passes; so does 0173's iroh link test (three Cemu-side rooms and a battle of three).
0220 fixed the test's flake (about 1 run in 3 timed out waiting for g1's close): g1 and g2 dial the host at once and the host numbers
the connections it accepts in the order their handshakes finish, so "host connection 0 is g1" was wrong whenever g2 finished first.
The test now tells the connections apart by their tagged datagrams.

The host accepts one guest per room and refuses later ones. A guest whose code has the right key but an old nonce fails the
handshake (the nonce is part of the QUIC ALPN, so the host's TLS refuses it: `S4I_ERR_ROOM_GONE`); a code for a room
that's gone (its key no longer online) times out after 30 s (`S4I_ERR_TIMEOUT`).

**Datagram size:** `max_datagram` is what QUIC allows on the current path: **1162 bytes** right after connecting (QUIC's
1200-byte initial packet size minus headers), then 1288, 1351 or 1414 bytes once path MTU discovery has run (seen on loopback and through n0's relay).
Keep game packets at or under ~1150 bytes; GekkoNet's input packets are far smaller. `s4i_send` returns
`S4I_ERR_TOO_BIG` rather than fragmenting.

## The invite code

    1PZBJ-G3GQQ-CB30A-5XQGM-8ZQPC-M3G7X-6P94Q-AQX3D-KGY0N-HRK5P-S0MGJ-5H5GB

**60 characters (71 with the dashes)**, Crockford base32 (`0-9 A-Z` without `I L O U`), 12 groups of 5. 300 bits:

| bits | field |
|---|---|
| 2 | version (1) |
| 3 | relay hint: 0 none, 1 - 4 n0's NA-east / NA-west / EU / Asia-Pacific relay, 5 the custom relay both sides set |
| 20 | room nonce (random per room) |
| 256 | the host's iroh endpoint id (Ed25519 public key) |
| 19 | checksum: the top 19 bits of a CRC-32 over the fields above |

The version / hint / nonce bits are XORed with a mask derived from the key, so no character is fixed and the code looks
scrambled throughout. No IP address or port is in it. Decoding ignores dashes, spaces and case and reads `O` as `0` and
`I` / `L` as `1`. The unit tests check that every single-character typo and every swap of two neighbouring characters
of a sample code is caught (19 bits: a random mangling passes about 1 time in 524 000).

**Why it can't be ~9 characters:** the key alone is 256 bits = 52 base32 characters; that's what lets the guest find and
authenticate the host with no server of ours. Shorter options, all with a cost:
- **words** instead of base32 (11 bits per word from a 2048-word list): 28 words. Easier to read aloud, longer to type.
- **a short code that names a published record**: impossible without a lookup service that maps short names to keys
  (a server; n0's DNS can only look up by the full key).
- **deriving the key from a short code**: anyone who guesses or brute-forces the short code holds the host's secret
  key. Not acceptable.

Since players copy and paste the code (Discord etc.), 71 characters is workable; the in-game UI should copy it to the
clipboard and accept a paste.

## Privacy: what is published where, and who can see it

The user's rule: no IPs that are easy to see or that players have to share openly. What this configuration does:

| what | where | contents | who can see it |
|---|---|---|---|
| **the code** | sent by the players themselves | the host's public key, room nonce, relay hint | whoever the host gives it to. No IP. |
| **pkarr record (host only)** | n0's DNS server `dns.iroh.link` (HTTP PUT to `https://dns.iroh.link/pkarr`), republished every 5 minutes while the room is open, TTL 30 s | a signed DNS record under the host's key: **only the home relay URL** (e.g. `https://euc1-1.relay.n0.iroh.link./`). iroh's pkarr publisher publishes relay URLs only by default (`AddrFilter::relay_only()`); the library also sets that filter on the builder, so a later default can't change it. | anyone who knows the host's key (i.e. has the code) can look up which relay region it uses. n0 sees the host's IP as the sender of the HTTP request (as any server you talk to does). Whether n0's server also republishes records to the Mainline DHT is a server-side setting not visible from the client (**unconfirmed**); the record would still hold only the relay URL. |
| **DNS / pkarr lookups (guest)** | `dns.iroh.link` (DNS and HTTPS) | "who is key X?" | n0 sees the guest's IP asking. iroh starts this lookup whenever it dials a key with no working path yet, so it runs alongside dialing the code's hinted relay (it isn't needed when the hint is right). Off with `S4I_FLAG_NO_DISCOVERY`. |
| **relay connection** | the home relay (n0's, or the custom one) | each side keeps a TLS connection to its relay; packets between the two are forwarded by key | the relay operator (n0) sees both players' IPs, their keys, and how much / when they send. It can't read anything: QUIC is end-to-end encrypted between the two keys. |
| **net report** | n0's relays (HTTPS and QUIC address discovery) | probes that tell each endpoint its own public address and NAT type | n0 (the same servers as above). |
| **direct addresses** | inside the encrypted QUIC connection only | iroh 1.x's QUIC NAT-traversal frames (noq's `n0_nat_traversal`: address candidates sent as QUIC frames once the connection exists) | **only the other player**. Not published anywhere. Once the path is direct, each PC's network stack has the other's address anyway (as in Smash 4's own online). |
| **port mapping** | the local router only (UPnP-IGD / NAT-PMP / PCP) | asks the router to open a UDP port for the endpoint | the LAN. Off with `S4I_FLAG_NO_PORTMAP`. |
| **our logs / output** | the program's console | "host" / "guest", path type, RTT, loss, counters | the user. The library never returns an address; error texts are our own sentences (iroh's error text is never printed). `tests/two_process.sh` fails if an IPv4 address appears in the output. |

With `S4I_FLAG_NO_DISCOVERY` nothing at all is published: the guest reaches the host only through the relay named by
the code's hint (n0's four relays are numbered in the code; a custom relay must be set the same way on both sides). The
cost: if the host's home relay changes mid-room (network change) a guest with the old code can't find it.

**Honest limits:** anyone who holds a room's code (it can be forwarded) can join that room first and so learn the host's
direct address through the connection. The host accepts only the first guest; a new room makes a new key and nonce, so an
old code is useless. Forcing the relay (`S4I_FLAG_FORCE_RELAY`) hides the IPs from the other player entirely, at the cost
of latency.

## Build

| | |
|---|---|
| iroh | 1.6.0 (pinned `=1.6.0`; `Cargo.lock` committed: noq 1.7.0, rustls 0.23.48, ring 0.17.14, tokio 1.54.1, portmapper 0.20.3; about 300 crates) |
| features | `tls-ring`, `portmapper` (default features off: no metrics, no Apple datapath) |
| release profile | `opt-level = 3`, thin LTO, `codegen-units = 4`, `panic = "abort"` |
| Windows | `cargo rustc --release --locked --target x86_64-pc-windows-msvc --lib --crate-type staticlib`, then CMake (Visual Studio generator, `/MD`) |
| Windows system libraries | `legacy_stdio_definitions bcrypt advapi32 kernel32 ntdll userenv ws2_32 dbghelp synchronization` + the `/MD` C runtime (`msvcrt`): exactly `rustc --print native-static-libs`, which the workflow prints on every build. No iphlpapi / ole32 etc. needed: the `windows-sys` crates bring their own import stubs. The C++ program adds `winmm` (its own 1 ms timer). |
| Linux system libraries | `gcc_s util rt pthread m dl c` |

Sizes and times:

| | Linux (this container, 4 cores, rustc 1.97.0) | Windows (windows-latest, MSVC) |
|---|---|---|
| staticlib | 56.1 MB (`libsmash4_iroh.a`) | 41.6 MB (`smash4_iroh.lib`) |
| test program | 24.0 MB unstripped, 13.4 MB stripped | 9.6 MB (`smash4_iroh_spike.exe`, Release, no PDB); 4.3 MB zipped in the artifact |
| clean release build of the staticlib | 2 min 41 s | 4 min 53 s (cargo's figure; the step with crate downloads ~5 min). The C++ program: 14 s. Whole workflow with tests: ~19 min (the Rust tests and the relay example compile iroh's relay server too) |

Most of the staticlib is the whole Rust standard library and every dependency in object form; the linker keeps only what's
used. The program's size is iroh's stack (QUIC, TLS + ring, the relay client over HTTPS / WebSocket, DNS resolver, port
mapper). `opt-level = "s"` and dropping `portmapper` are the knobs if the size matters for the Cemu download.

## Tests

**This container's network:** outbound traffic goes through an HTTPS proxy only. n0's relay and DNS hosts answer through
the proxy (HTTP 200 with curl), but iroh doesn't use the proxy (direct TCP / UDP is blocked): run as host with n0's relays,
the program waited 10 s for a relay and printed a code with no relay hint. So n0's relays were **not** reachable from
here; everything below that needs them ran on GitHub's Windows runner. No environment setting was changed.

Linux (here):
- `cargo test`: 9 code unit tests (round trip of 256 fixed + 2000 random invites, length 71, lenient input, every
  single-character typo caught, every neighbour swap caught, bad lengths / characters, nonce changes the code, no fixed first
  character) and 6 in-process tests through a local relay (relay -> direct upgrade with 300 datagrams each way; relay-only
  stays relayed; an old room's code fails; a forged nonce fails with `ROOM_GONE` while the host keeps waiting; a second
  guest is refused while the first keeps its connection; bad codes refused offline). All pass.
- `tests/two_process.sh 6` (local relay, two processes of the C++ program, 60 datagrams/s, 64 bytes):
  - normal: both sides `started on relay, now direct`, upgraded 1 - 5 ms after connecting, QUIC RTT 0.3 ms, app RTT
    ~4 ms (includes the 60 Hz send timing), 366 / 366 received both ways, 0 % loss.
  - guest `--force-relay`: both sides stay on the relay, QUIC RTT 0.7 ms, 0 % loss.
  - a typo'd code: refused offline. No IPv4 address in either program's output. **PASS.**

Windows (GitHub Actions, `windows-latest`, run **48508947969**, artifact **16385931836** `smash4-iroh-spike-windows`;
earlier green runs 48503374383 and 48506483116):
- MSVC links the staticlib into the C++ program with no problems (first try).
- `cargo test` on Windows: 9 + 6 pass.
- Two-process test, local relay (8 s, 60/s, 64 bytes): normal: started on relay, direct 0 - 9 ms later, 0 % loss, app RTT
  ~5 ms; guest relay-only: stayed on the relay, 0 % loss. Typo'd code refused. PASS.
- **Two-process test through n0's real public relays and DNS** (10 s each; both processes on the one runner):
  - default settings: room open in 456 ms with relay hint "n0 NA-east"; connected in 130 - 262 ms on the relay; direct
    4 - 7 ms later; 605 / 606 datagrams each way, 0 % loss; app RTT 3.3 ms.
  - guest `--force-relay`: stayed on n0's relay for the whole run, QUIC RTT 3.1 ms (the runner is close to NA-east),
    app RTT 6.1 ms, 0 % loss.
  - PASS (the step is `continue-on-error`, so a rate-limited relay wouldn't turn the build red; its result goes in the
    run's summary).
- Earlier run 48503374383 (before the program set Windows' timer to 1 ms): the same results but app RTT ~21 ms, which was
  only Windows' 15.6 ms default sleep granularity in the test loop, not the network. A game that polls each frame has its
  own timing; worth remembering when reading app-level RTTs on Windows.

The room took ~3 s to open with the local relay (iroh's net report waits for QUIC address-discovery probes the local relay
doesn't serve) and ~0.4 s with n0's relays.

## What only a two-PC test can confirm

- Hole-punching between two real home routers (the runner test is one machine: its "direct" path is local).
- How often a pair stays on the relay (CGNAT / symmetric NAT on both sides), and the relay's latency for our players.
- n0's relay rate limits under 60 datagrams/s each way for a whole match (light, but untested over minutes).
- Windows Firewall's prompt on first run and whether "public network" blocks the direct path.
- The time to the first direct path over the internet (loopback: a few ms; expect a few hundred ms to seconds).

### Step by step (two PCs on different networks)

1. Download the artifact `smash4-iroh-spike-windows` from the Actions run and unzip it on both PCs.
2. Both: open a Command Prompt in that folder (type `cmd` in Explorer's address bar). Allow the firewall prompt if one
   appears (tick both private and public).
3. Host: `smash4_iroh_spike.exe host`. It prints `room open after ... ms; code relay hint: n0 ...` and
   `CODE XXXXX-...`. Send the code to the friend.
4. Friend: `smash4_iroh_spike.exe join XXXXX-XXXXX-...` (paste the whole code).
5. Both print `connected in N ms, started on relay, now ...`, a line per second for 30 s, a summary and a `RESULT` line.
6. Then once more with `--force-relay` on the friend's side, to compare relay latency.
7. Send both outputs (copy the console text). They hold no IP address.

What the output means:
- `path changed: relay -> direct` / `relay -> direct: upgraded (N ms after connecting)` and `final_path=direct`:
  hole-punching worked, the two PCs talk directly. The RTT is then the plain internet round trip between them.
- `final_path=relay` / `never direct (relay only)`: no direct path; all packets go through n0's relay. Still works;
  the RTT is higher (to the relay and back out).
- `failed: timed out reaching the host`: the code is from a closed room, or the host isn't running, or neither side can
  reach any relay (firewall / proxy).
- `loss` above ~1 % on a direct path is the network itself; datagrams are never resent (GekkoNet resends inputs).

## The first two-PC test (2026-12-10)

The user (host) and the run 98 tester (guest), two homes in different time zones, artifact 16385931836, default options (n0's
public relays and discovery), 30 s at 60 datagrams/s each way:
- **Connected and went direct**: the guest connected in 274 ms (the host's "connected in 259367 ms" counts from the room's opening,
  i.e. the time spent waiting for the guest to paste the code), both started on the relay and switched to a direct path 145 / 149 ms
  after connecting; the path stayed direct for the whole test.
- **Latency**: QUIC RTT 45.4 ms (host) / 46.7 ms (guest) average; app RTT 48.8 / 48.1 ms average (min 43.2, max 59.9 / 134.8 ms).
  For comparison the same pair's GekkoNet ping over Radmin VPN in run 98 was ~64 ms average.
- **Loss**: 0.00 % both ways (host 1806 / 1806; guest 1804 / 1804 counted, 2 in flight at the close; QUIC lost packets 0 / 1); no
  reordering, no queue drops. Max datagram 1414 bytes after MTU discovery.
- **Not confirmed**: whether Radmin VPN was still running. iroh also offers local interface addresses, so with Radmin up a "direct"
  path could have used its virtual adapter; a repeat with Radmin closed settles it. The `--force-relay` run (relay latency) is still
  to do.

## The forced-relay test (2026-12-10)

The same pair and artifact, the guest with `--force-relay` (so every packet goes through n0's relay, never direct):
- **Connected on the relay only**: the guest connected in 305 ms (the host's 33802 ms is again the wait for the code); both
  sides report `never direct (relay only)`, as forced.
- **Latency**: QUIC RTT 45.3 ms (host) / 44.4 ms (guest) average; app RTT 47.2 / 46.6 ms average (min 41.6 / 41.5, max 65.3 /
  137.4 ms; the guest's first-second QUIC estimate of 261.7 ms is the handshake, it settled to ~44 ms within a second).
  That is the same as the direct path's 45–47 ms: for this pair the relay costs nothing measurable, so it is on or near the
  route between them.
- **Loss**: 0.00 % both ways (host 1806 / 1806; guest 1804 / 1804), no reordering, no queue drops, QUIC lost packets 0 / 0.
  Max datagram 1414 bytes after MTU discovery, as on the direct path.
- **What it settles**: even a pair that can't hole-punch would play this pair's matches at ~45 ms through n0's relay, and 30 s
  at 60 datagrams/s each way (the rate a match sends) met no rate limit. Radmin doesn't matter for a relay path (it goes to
  n0's relay over the internet). Still open: whether the earlier direct path used Radmin's adapter (repeat without
  `--force-relay` with Radmin closed), a full-match-length run against the relay's limits, and pairs farther apart, whose
  nearest relay may not be on their route.

## How this became the Cemu patch (0162)

Done in patch 0162 (`cemu/README.md`, "0162"; `docs/rollback-phase3.md`, "The iroh connection"), with the F4 bats. What the plan
said and what was built:

1. **Build:** the Cemu workflow builds this crate (the one source: `tools/iroh_spike`, its `Cargo.lock`) with `cargo rustc --release
   --locked --target x86_64-pc-windows-msvc --lib --crate-type staticlib`, cargo's registry and `target/` cached on `Cargo.lock`.
   **Correction to the plan: Cemu is `/MT`, not `/MD`** (`MSVC_RUNTIME_LIBRARY MultiThreaded`, vcpkg's `x64-windows-static`), so the
   library is built with `RUSTFLAGS=-C target-feature=+crt-static` (the static C runtime; ring's C code follows it through the `cc`
   crate). The workflow checks rustc's `native-static-libs` against the list `src/Cafe/CMakeLists.txt` links (`bcrypt advapi32
   kernel32 ntdll userenv ws2_32 dbghelp synchronization legacy_stdio_definitions`) and fails on one it doesn't know or on `msvcrt`.
   CMake takes `SMASH4_IROH_LIB` / `SMASH4_IROH_INCLUDE`; without them Cemu builds as before and the iroh transport says so. The crates'
   licences: `THIRD_PARTY_NOTICES_IROH.txt` (`third_party_notices.py`), in both zips.
2. **GekkoNet:** the existing custom adapter (0125: the battle's link carries GekkoNet's datagrams and its own control messages) now
   runs over the connection's channel 1, with the fixed 1-byte peer address `"\x01"`. GekkoNet's resends unchanged.
3. **The match link:** the tag, as planned: channel 2, its resend-until-acknowledged logic unchanged (0161's 'T' included). Every
   datagram is `[channel] + message`; a message over 1161 bytes goes in fragments (`[0x80 | channel][id][index][count]`), so nothing
   handed to `s4i_send` is over 1162 bytes (counted and logged; the test checks it). Only 0148's 'M' set-up (1207 bytes) needs two.
4. **The room UI:** a wxWidgets dialog (`Smash4RoomWindow`): the host's code with Copy (and on the clipboard at once), "New room" after
   a lost connection; the guest's paste box checked with `s4i_check_code` as you type, Connect; the status from `s4i_status`
   (connecting / Connected (direct|relay), RTT / the error). `CEMU_SMASH4_NET_CODE` skips the paste. The path, RTT and datagram size
   go to the netplay log as they change (never an address, never the code).
5. Not needed, as expected: R7's UPnP / IPv6 / simultaneous-send pieces (iroh's hole punching, port mapping and relay).

Tested without two PCs by `cemu/tests/run_iroh_link_test.sh`: two GekkoNet sessions and the match link over two real iroh connections in
one process through `examples/local_relay` (direct, the simulated link on top, a forced-relay guest). What only two PCs can confirm is
the list in "What only a two-PC test can confirm" above, plus the room window on Windows and the `/MT` link (the Actions build).
