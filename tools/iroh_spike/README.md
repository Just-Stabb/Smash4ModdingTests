# smash4_iroh spike: internet test between two PCs

`smash4_iroh_spike.exe` tests the connection that Smash 4 netplay will use: no VPN, no port
forwarding, and no IP address to share. One player hosts and gets a code; the other joins with it.
The code holds the host's public key and a room number, not an address. The two PCs then try to
connect directly through both routers ("direct"); if that's impossible, the traffic goes through a free
public relay run by n0 ("relay"), which can't read it (end-to-end encrypted).

Full documentation: `docs/iroh-spike.md` in the repository.

## Test across two PCs (on different networks)

1. Both: put `smash4_iroh_spike.exe` in a folder, open a Command Prompt there (type `cmd` in the
   Explorer address bar). If Windows Firewall asks, allow it (private and public networks).
2. Host:

       smash4_iroh_spike.exe host

   After a second or two it prints `CODE XXXXX-XXXXX-...` (71 characters). Send it to your friend
   (Discord etc.). A new code is made each time; old codes stop working.
3. Friend:

       smash4_iroh_spike.exe join XXXXX-XXXXX-XXXXX-...

4. Both sides exchange 60 small packets per second for 30 seconds and print a line per second, then a
   summary and a `RESULT` line. Send both outputs (they contain no IP addresses).

## Reading the output

- `started on relay, now direct` / `path changed: relay -> direct`: hole-punching worked; the
  connection is direct PC to PC (best case: lowest latency).
- `final path relay` / `never direct (relay only)`: the routers didn't allow a direct path; everything
  went through n0's relay. Playable if the RTT is low enough, but adds latency.
- `rtt`: QUIC's round-trip time on the current path. `app_rtt`: round trip measured with the test
  packets themselves (includes the 60 Hz send timing, so a few ms higher).
- `loss`: packets that never arrived (datagrams are not resent; the game's rollback library resends
  inputs itself).

Options: `--seconds N` (default 30), `--force-relay` (relay only, to compare), `--rate HZ`,
`--size BYTES`, `--relay URL` (a different relay; both must use the same), `--no-discovery`,
`--no-portmap`. `smash4_iroh_spike.exe check CODE` checks a code for typos offline.

## Friend Codes (patch 0213)

The library also holds the friends service Cemu's Friends window uses (`src/friends.rs`, C API `s4f_*` in
`include/smash4_iroh.h`): a permanent Friend Code (`code.rs` version 2: the endpoint id of a key kept by Cemu),
a relay-only endpoint that accepts only listed friends, and the profile / presence each pair of mutual friends
exchanges. Its tests: `cargo test --release --locked --test friends`. Design: `docs/friend-codes.md`.
