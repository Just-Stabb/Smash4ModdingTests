#!/bin/bash
# Builds and runs rollback_store_test.cpp (patch 0007's snapshot store) against a Cemu tree with patches 0001-0009 applied.
#   run_rollback_store_test.sh CEMU_TREE FMT_INCLUDE_DIR
# CEMU_TREE: the patched Cemu checkout (with its submodules' headers); FMT_INCLUDE_DIR: fmt 10+ headers (fmt/format.h).
set -euo pipefail
C=$(cd "$1" && pwd)
F=$(cd "$2" && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
g++ -std=c++20 -w -O1 -DFMT_HEADER_ONLY -DCEMU_DEBUG_ASSERT=0 -DENABLE_VULKAN -DENABLE_OPENGL -D__linux__ \
  -I"$C/src" -I"$C/src/Common" -I"$C/dependencies" -I"$C/dependencies/Vulkan-Headers/include" -I"$C/dependencies/ih264d/common" \
  -I"$F" -include "$C/src/Common/precompiled.h" "$(dirname "$0")/rollback_store_test.cpp" -o "$OUT/t"
"$OUT/t"
