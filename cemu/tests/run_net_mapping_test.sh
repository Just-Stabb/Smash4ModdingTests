#!/bin/bash
# Builds GekkoNet's GekkoLib from source and runs net_mapping_test.cpp (patch 0120's mapping, src/Cafe/Smash4/Smash4Net.cpp) against it.
# (0143: GekkoNet's private input.h is included too, -iquote: the local input mirror is checked against GekkoNet's own InputBuffer.)
# RB_TEST_ASAN=1: built with AddressSanitizer and UBSan
#   run_net_mapping_test.sh CEMU_TREE GEKKONET_DIR
# CEMU_TREE: a Cemu checkout with cemu/patches/0*.patch (0101 - 0145) applied; GEKKONET_DIR: HeatXD/GekkoNet at the commit
# Smash4Net.h pins (GEKKONET_COMMIT; the workflow clones the same one).
set -euo pipefail
C=$(cd "$1" && pwd)
G=$(cd "$2" && pwd)/GekkoLib
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
SAN=""
[ "${RB_TEST_ASAN:-0}" = 1 ] && SAN="-fsanitize=address,undefined -fno-omit-frame-pointer"
for f in "$G"/src/*.cpp; do
  g++ -std=c++20 -w -O1 $SAN -DGEKKONET_STATIC -I"$G/include" -I"$G/include/private" -I"$G/thirdparty" -I"$G/thirdparty/asio" -c "$f" -o "$OUT/$(basename "$f" .cpp).o" &
done
wait
g++ -std=c++20 -Wall -Wextra -O1 $SAN -DGEKKONET_STATIC -I"$C/src" -I"$G/include" -iquote "$G/include/private" "$C/src/Cafe/Smash4/Smash4Net.cpp" "$(dirname "$0")/net_mapping_test.cpp" "$OUT"/*.o \
  -o "$OUT/t" -lpthread
"$OUT/t"
