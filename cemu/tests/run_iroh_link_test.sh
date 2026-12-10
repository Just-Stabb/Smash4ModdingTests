#!/bin/bash
# Builds tools/iroh_spike's staticlib (Linux) and its local relay, GekkoNet's GekkoLib, and runs iroh_link_test.cpp (patch 0162: the
# iroh connection's channels, two GekkoNet sessions and the match link over them, in memory and through two real iroh connections in this
# process via a local relay: no internet, no second PC).
# RB_TEST_ASAN=1: the C++ side built with AddressSanitizer and UBSan
#   run_iroh_link_test.sh CEMU_TREE GEKKONET_DIR [IROH_CRATE_DIR]
# CEMU_TREE: a Cemu checkout with cemu/patches/0*.patch applied; GEKKONET_DIR: HeatXD/GekkoNet at the commit Smash4Net.h pins;
# IROH_CRATE_DIR: the crate (default: this repo's tools/iroh_spike). Cargo builds into IROH_TARGET_DIR (default: the crate's own target/,
# ignored by git).
set -euo pipefail
C=$(cd "$1" && pwd)
G=$(cd "$2" && pwd)/GekkoLib
HERE=$(cd "$(dirname "$0")" && pwd)
R=$(cd "${3:-$HERE/../../tools/iroh_spike}" && pwd)
T=${IROH_TARGET_DIR:-$R/target}
OUT=$(mktemp -d)
RELAY_PID=
cleanup() { [ -n "$RELAY_PID" ] && kill "$RELAY_PID" 2>/dev/null; rm -rf "$OUT"; }
trap cleanup EXIT
SAN=""
[ "${RB_TEST_ASAN:-0}" = 1 ] && SAN="-fsanitize=address,undefined -fno-omit-frame-pointer"
(cd "$R" && CARGO_TARGET_DIR="$T" cargo build --release --locked --quiet --lib && CARGO_TARGET_DIR="$T" cargo build --release --locked --quiet --example local_relay)
for f in "$G"/src/*.cpp; do
  g++ -std=c++20 -w -O1 $SAN -DGEKKONET_STATIC -I"$G/include" -I"$G/include/private" -I"$G/thirdparty" -I"$G/thirdparty/asio" -c "$f" -o "$OUT/$(basename "$f" .cpp).o" &
done
wait
g++ -std=c++20 -Wall -Wextra -O1 $SAN -DGEKKONET_STATIC -DSMASH4_IROH -I"$C/src" -I"$G/include" -I"$R/include" "$C/src/Cafe/Smash4/Smash4Net.cpp" \
  "$HERE/iroh_link_test.cpp" "$OUT"/*.o "$T/release/libsmash4_iroh.a" -o "$OUT/t" -lgcc_s -lutil -lrt -lpthread -lm -ldl
"$T/release/examples/local_relay" > "$OUT/relay.out" 2>&1 &
RELAY_PID=$!
for _ in $(seq 200); do grep -q RELAY_URL "$OUT/relay.out" 2>/dev/null && break; sleep 0.1; done
S4I_RELAY_URL=$(awk '/RELAY_URL/ {print $2}' "$OUT/relay.out" | tr -d '\r')
[ -n "$S4I_RELAY_URL" ] || { echo "the local relay didn't start"; cat "$OUT/relay.out"; exit 1; }
S4I_RELAY_URL="$S4I_RELAY_URL" "$OUT/t"
