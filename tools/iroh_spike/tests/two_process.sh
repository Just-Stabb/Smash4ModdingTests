#!/usr/bin/env bash
# Two-process test of the C++ spike program: a host process and a guest process on this machine.
#
#   RELAY_MODE=local (default): a local plain-HTTP iroh relay (examples/local_relay), no discovery,
#     no internet needed. Expects: the connection starts on the relay and upgrades to direct; with
#     the guest forced relay-only it stays on the relay; < 5% loss both ways; no IPv4 address in
#     the programs' output.
#   RELAY_MODE=n0: n0's public relays and DNS discovery (needs internet). Same checks, except that
#     the first run only has to connect (the path is reported, not required).
#
# Usage (from tools/iroh_spike): tests/two_process.sh [SECONDS]
# Env: SKIP_BUILD=1 to use existing builds; SPIKE=path to the program; RELAY_BIN=path to local_relay.
set -uo pipefail
cd "$(dirname "$0")/.."
SECS=${1:-10}
MODE=${RELAY_MODE:-local}
if [ "${SKIP_BUILD:-0}" != 1 ]; then
  cargo build --release --quiet || exit 1
  [ "$MODE" = local ] && { cargo build --release --quiet --example local_relay || exit 1; }
  cmake -S . -B build -DCMAKE_BUILD_TYPE=Release >/dev/null && cmake --build build >/dev/null || exit 1
fi
SPIKE=${SPIKE:-./build/smash4_iroh_spike}
RELAY_BIN=${RELAY_BIN:-./target/release/examples/local_relay}
WORK=$(mktemp -d)
cleanup() { [ -n "${RELAY_PID:-}" ] && kill "$RELAY_PID" 2>/dev/null; rm -rf "$WORK"; }
trap cleanup EXIT

if [ "$MODE" = local ]; then
  "$RELAY_BIN" > "$WORK/relay.out" 2>&1 &
  RELAY_PID=$!
  for _ in $(seq 200); do grep -q RELAY_URL "$WORK/relay.out" 2>/dev/null && break; sleep 0.1; done
  RELAY=$(awk '/RELAY_URL/ {print $2}' "$WORK/relay.out" | tr -d '\r')
  [ -n "$RELAY" ] || { echo "local relay did not start"; cat "$WORK/relay.out"; exit 1; }
  echo "local relay: $RELAY"
  NETFLAGS=(--relay "$RELAY" --no-discovery --no-portmap)
else
  RELAY=none
  NETFLAGS=()
  echo "using n0's public relays and discovery"
fi

fail=0
CODE=
run_pair() { # name guest_flags expect_final_path(or any) expect_upgraded(or any)
  local name=$1 gflags=$2 want_path=$3 want_up=$4
  rm -f "$WORK/code.txt"
  "$SPIKE" host "${NETFLAGS[@]}" --seconds "$SECS" --wait 90 --code-file "$WORK/code.txt" > "$WORK/$name.host.log" 2>&1 &
  local hpid=$!
  for _ in $(seq 400); do [ -s "$WORK/code.txt" ] && break; sleep 0.05; done
  CODE=$(tr -d '\r\n' < "$WORK/code.txt" 2>/dev/null)
  if [ -z "$CODE" ]; then echo "== $name"; echo "   FAIL: host printed no code"; cat "$WORK/$name.host.log"; fail=1; kill $hpid 2>/dev/null; return; fi
  "$SPIKE" join "$CODE" "${NETFLAGS[@]}" --seconds "$SECS" $gflags > "$WORK/$name.guest.log" 2>&1
  wait $hpid
  echo "== $name"
  grep -h "room open\|connected in\|path changed\|summary\|relay -> direct\|RTT avg\|\] sent \|failed" \
    "$WORK/$name.host.log" "$WORK/$name.guest.log" | tr -d '\r' | sed 's/^/   /'
  for side in host guest; do
    local r; r=$(grep '^RESULT' "$WORK/$name.$side.log" | tr -d '\r' || true)
    [ -n "$r" ] || r="RESULT missing"
    echo "   $r"
    if ! grep -q "connected=yes" <<<"$r"; then echo "   FAIL: $side did not connect"; fail=1; continue; fi
    [ "$want_path" = any ] || grep -q "final_path=$want_path" <<<"$r" || { echo "   FAIL: $side final path is not $want_path"; fail=1; }
    [ "$want_up" = any ] || grep -q "upgraded=$want_up" <<<"$r" || { echo "   FAIL: $side upgraded is not $want_up"; fail=1; }
    local loss; loss=$(sed -n 's/.*loss_pct=\([0-9.]*\).*/\1/p' <<<"$r")
    awk -v l="${loss:-100}" 'BEGIN { exit !(l < 5.0) }' || { echo "   FAIL: $side loss ${loss}%"; fail=1; }
  done
  # No IP address in our own output (the local relay's URL is the only allowed one).
  if cat "$WORK/$name.host.log" "$WORK/$name.guest.log" | grep -v -F "$RELAY" | grep -qE '([0-9]{1,3}\.){3}[0-9]{1,3}'; then
    echo "   FAIL: an IPv4 address appears in the output"; fail=1
  fi
}

if [ "$MODE" = local ]; then
  run_pair direct "" direct yes
else
  run_pair default "" any any
fi
run_pair relay_only "--force-relay" relay no

echo "== typo'd code"
BAD="${CODE:0:7}$( [ "${CODE:7:1}" = A ] && echo B || echo A )${CODE:8}"
OUT=$("$SPIKE" check "$BAD" | tr -d '\r')
echo "   $OUT"
grep -q typo <<<"$OUT" && echo "   ok: typo caught" || { echo "   FAIL: typo not caught"; fail=1; }

if [ $fail = 0 ]; then echo "TWO-PROCESS TEST ($MODE): PASS"; else echo "TWO-PROCESS TEST ($MODE): FAIL"; fi
exit $fail
