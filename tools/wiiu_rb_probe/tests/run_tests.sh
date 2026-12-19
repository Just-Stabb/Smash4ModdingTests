#!/bin/sh
# The plugin's host-independent parts, built and run on a PC (g++ 13 or newer, C++20 for std::rotl in the reference).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${TMPDIR:-/tmp}/wiiu_rb_probe_tests.$$
mkdir -p "$OUT"
trap 'rm -rf "$OUT"' EXIT
gcc -std=c99 -O2 -Wall -Wextra -c "$HERE/../src/ghash.c" -o "$OUT/ghash.o"
g++ -std=c++20 -O2 -Wall -Wextra "$HERE/ghash_test.cpp" "$OUT/ghash.o" -o "$OUT/ghash_test"
"$OUT/ghash_test"
gcc -std=c99 -O2 -Wall -Wextra "$HERE/fstats_test.c" "$HERE/../src/fstats.c" -lm -o "$OUT/fstats_test"
"$OUT/fstats_test"
python3 -I "$HERE/align_frames_test.py"
python3 -I "$HERE/summarize_test.py"
