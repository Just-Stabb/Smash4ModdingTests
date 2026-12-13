#!/bin/bash
# Builds and runs rollback_store_test.cpp (patch 0007's snapshot store) against a Cemu tree with cemu/patches/0*.patch (0101-0150, then 0151) applied.
# RB_TEST_ASAN=1: built with AddressSanitizer and UBSan (host memory errors in the store's bookkeeping)
#   run_rollback_store_test.sh CEMU_TREE FMT_INCLUDE_DIR GEKKONET_DIR
# CEMU_TREE: the patched Cemu checkout (with its submodules' headers); FMT_INCLUDE_DIR: fmt 10+ headers (fmt/format.h);
# GEKKONET_DIR: HeatXD/GekkoNet at the commit Smash4Net.h pins (0120: Smash4Net.cpp and GekkoLib are built and linked too).
set -euo pipefail
C=$(cd "$1" && pwd)
F=$(cd "$2" && pwd)
G=$(cd "$3" && pwd)/GekkoLib
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
SAN=""
[ "${RB_TEST_ASAN:-0}" = 1 ] && SAN="-fsanitize=address,undefined -fno-omit-frame-pointer"
for f in "$G"/src/*.cpp; do
  g++ -std=c++20 -w -O1 $SAN -DGEKKONET_STATIC -I"$G/include" -I"$G/include/private" -I"$G/thirdparty" -I"$G/thirdparty/asio" -c "$f" -o "$OUT/$(basename "$f" .cpp).o" &
done
g++ -std=c++20 -w -O1 $SAN -DGEKKONET_STATIC -Dfar= -Dnear= -I"$C/src" -I"$G/include" -c "$C/src/Cafe/Smash4/Smash4Net.cpp" -o "$OUT/Smash4Net.o" &
wait
g++ -std=c++20 -w -O1 $SAN -DFMT_HEADER_ONLY -DCEMU_DEBUG_ASSERT=0 -DENABLE_VULKAN -DENABLE_OPENGL -D__linux__ \
  -I"$C/src" -I"$C/src/Common" -I"$C/dependencies" -I"$C/dependencies/Vulkan-Headers/include" -I"$C/dependencies/ih264d/common" \
  -I"$F" -include "$C/src/Common/precompiled.h" "$(dirname "$0")/rollback_store_test.cpp" "$OUT"/*.o -o "$OUT/t" -lpthread -lpng
"$OUT/t"
