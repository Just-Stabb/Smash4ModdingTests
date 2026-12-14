#!/bin/bash
# Patch 0213: Friend Codes, stage 1. Builds tools/iroh_spike's staticlib (Linux) and its local relay, and runs friends_test.cpp: two
# players' Smash4Friends::Service (the core of Cemu's Friends window) in two folders, through the friends service of the iroh library
# and a local relay in this machine (no internet, no second PC): the key and code, the mutual check, presence, the friends file, removal;
# and the logs of normal play (Smash4Logs.cpp: a session's files moved at the next start, pruned by count / size, Save logs' scrubbing).
# Patch 0216 (stage 2): the presence's room invite code reaching a mutual friend and never a player who only added the code (three
# players), the made-up ids of codes, the incoming count (a count only), the key made by the poll (Friends on) and nothing with Friends off.
# Patch 0223: a host whose game presence has join flags 0 (offline) hosting a room: its friend sees the room with its code, then full, then
# no room (the list's side, "in a room to join" with Join on: rollback_store_test's TestFriendRoomShown0223).
# RB_TEST_ASAN=1: the C++ side built with AddressSanitizer and UBSan
#   run_friends_test.sh CEMU_TREE [IROH_CRATE_DIR]
# CEMU_TREE: a Cemu checkout with cemu/patches/0*.patch applied; IROH_CRATE_DIR: the crate (default: this repo's tools/iroh_spike).
# Cargo builds into IROH_TARGET_DIR (default: the crate's own target/, ignored by git). The crate's own Rust tests of the same service:
# cargo test --release --test friends (tools/iroh_spike/tests/friends.rs: three players, a stranger refused, a restart with the same key).
set -euo pipefail
C=$(cd "$1" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
R=$(cd "${2:-$HERE/../../tools/iroh_spike}" && pwd)
T=${IROH_TARGET_DIR:-$R/target}
OUT=$(mktemp -d)
RELAY_PID=
cleanup() { [ -n "$RELAY_PID" ] && kill "$RELAY_PID" 2>/dev/null; rm -rf "$OUT"; }
trap cleanup EXIT
SAN=""
[ "${RB_TEST_ASAN:-0}" = 1 ] && SAN="-fsanitize=address,undefined -fno-omit-frame-pointer"
(cd "$R" && CARGO_TARGET_DIR="$T" cargo build --release --locked --quiet --lib && CARGO_TARGET_DIR="$T" cargo build --release --locked --quiet --example local_relay)
g++ -std=c++20 -Wall -Wextra -O1 $SAN -DSMASH4_IROH -I"$C/src" -I"$R/include" "$C/src/Cafe/Smash4/Smash4Friends.cpp" "$C/src/Cafe/Smash4/Smash4Logs.cpp" "$HERE/friends_test.cpp" \
  "$T/release/libsmash4_iroh.a" -o "$OUT/t" -lgcc_s -lutil -lrt -lpthread -lm -ldl
"$T/release/examples/local_relay" > "$OUT/relay.out" 2>&1 &
RELAY_PID=$!
for _ in $(seq 200); do grep -q RELAY_URL "$OUT/relay.out" 2>/dev/null && break; sleep 0.1; done
S4I_RELAY_URL=$(awk '/RELAY_URL/ {print $2}' "$OUT/relay.out" | tr -d '\r')
[ -n "$S4I_RELAY_URL" ] || { echo "the local relay didn't start"; cat "$OUT/relay.out"; exit 1; }
S4I_RELAY_URL="$S4I_RELAY_URL" "$OUT/t"
