#!/usr/bin/env bash
# The two-process test through n0's public relays and DNS discovery (needs internet access to
# *.relay.n0.iroh.link and dns.iroh.link). Usage: tests/n0_smoke.sh [SECONDS]
cd "$(dirname "$0")/.."
RELAY_MODE=n0 SKIP_BUILD=${SKIP_BUILD:-1} exec tests/two_process.sh "$@"
