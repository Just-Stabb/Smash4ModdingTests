#!/bin/bash
# Builds and runs pace_test.cpp: patch 0233's pacing logic (src/Cafe/Smash4/Smash4Pace.h, header-only) alone.
# RB_TEST_ASAN=1: built with AddressSanitizer and UBSan
#   run_pace_test.sh CEMU_TREE
# CEMU_TREE: a Cemu checkout with cemu/patches/0*.patch (0101 - 0233) applied.
set -euo pipefail
C=$(cd "$1" && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
SAN=""
[ "${RB_TEST_ASAN:-0}" = 1 ] && SAN="-fsanitize=address,undefined -fno-omit-frame-pointer"
g++ -std=c++20 -Wall -Wextra -O1 $SAN -I"$C/src" "$(dirname "$0")/pace_test.cpp" -o "$OUT/t"
"$OUT/t"
