#!/bin/bash
# Patch 0221: the Online menu's Add Friend button made on the menu files the game loads. Builds and runs add_friend_data_test.cpp
# (Smash4AddFriendData.h's edits on files made in the test). Game files are never in the repository; given here, they are checked too:
#   AF_USER_DIR=DIR       wifi.lm, menu.msbt, ui_button_sequence.bin as tools/add_friend_button.py was laid out on (its INPUTS sha1s):
#                         the edits' output must be that script's, byte for byte (the script is run here on them), and the script's
#                         output given back must be left as it is (the package installed); 0222: that output made as 0214 / 0221 made it
#                         (the title on its source's text box, past the bounds table) must be repaired into it byte for byte
#   AF_OLD_LM=FILE        0222: the wifi.lm 0214's package / 0221's edit made on the user's wifi.lm (the old package's): it must be the
#                         script's output made the 0214 / 0221 way, and repaired it must be the script's output
#   AF_VANILLA_BIN=FILE   the game's own param/ui/ui_button_sequence.bin: entry 116 added, the Online page's 9th
#   AF_MSBTS=F1:F2:...    other menu.msbt files (any language): the same bytes as tools/msbt.py's with the two labels
# Without them those cases say SKIP.
#   run_add_friend_data_test.sh CEMU_TREE
# CEMU_TREE: a Cemu checkout with cemu/patches/0*.patch applied (0221's src/Cafe/Smash4/Smash4AddFriendData.h, 0222's changes to it).
# RB_TEST_ASAN=1: built with AddressSanitizer and UBSan
set -euo pipefail
C=$(cd "$1" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
TOOLS=$(cd "$HERE/../../tools" && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
SAN=""
[ "${RB_TEST_ASAN:-0}" = 1 ] && SAN="-fsanitize=address,undefined -fno-omit-frame-pointer"
g++ -std=c++20 -Wall -Wextra -O1 $SAN -I"$C/src" -I"$HERE" "$HERE/add_friend_data_test.cpp" -o "$OUT/t"
ARGS=()
if [ -n "${AF_USER_DIR:-}" ] && [ -f "$AF_USER_DIR/wifi.lm" ] && [ -f "$AF_USER_DIR/menu.msbt" ] && [ -f "$AF_USER_DIR/ui_button_sequence.bin" ]; then
  python3 -I "$TOOLS/add_friend_button.py" "$AF_USER_DIR/wifi.lm" "$AF_USER_DIR/menu.msbt" "$AF_USER_DIR/ui_button_sequence.bin" "$OUT/py" > /dev/null
  ARGS+=(--user "$AF_USER_DIR" --py "$OUT/py")
fi
[ -n "${AF_VANILLA_BIN:-}" ] && [ -f "$AF_VANILLA_BIN" ] && ARGS+=(--vanilla-bin "$AF_VANILLA_BIN")
[ -n "${AF_OLD_LM:-}" ] && [ -f "$AF_OLD_LM" ] && ARGS+=(--old-lm "$AF_OLD_LM")
if [ -n "${AF_MSBTS:-}" ]; then
  k=0
  IFS=: read -ra MS <<< "$AF_MSBTS"
  for m in "${MS[@]}"; do
    [ -f "$m" ] || continue
    k=$((k + 1))
    python3 -I - "$TOOLS" "$m" "$OUT/msbt_$k" <<'EOF'
import sys
sys.path.insert(0, sys.argv[1])
import add_friend_button as A
import msbt
m = msbt.Msbt(open(sys.argv[2], 'rb').read())
m.set(A.LABEL, A.TITLE)
m.set(A.LABEL + 'h', A.HELP)
open(sys.argv[3], 'wb').write(m.build())
EOF
    ARGS+=(--msbt "$m" "$OUT/msbt_$k")
  done
fi
"$OUT/t" "${ARGS[@]}"
