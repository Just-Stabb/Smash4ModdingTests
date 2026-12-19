# Vendored: vgmstream's G.722.1 Annex C (Siren14) decoder

Used by `tools/yuya_asbr_sound.py` (fighters/yuya/README.md "ASBR sound effects") to decode JoJo's All-Star Battle R's
sound effects: its nus3banks hold Namco BNSF files with codec IS14 (G.722.1 Annex C, 48 kHz, 640 samples a frame).
The tool builds `bnsf2pcm` from these files with the system C compiler into a temporary directory each run; nothing
here is built into a game file.

| File | Origin | Change |
|---|---|---|
| `g7221_lib.c` | vgmstream `src/coding/libs/g7221_lib.c` | one line: `#include "../../util/cipher_aes.h"` -> `#include "cipher_aes_stub.h"` |
| `g7221_lib.h` | vgmstream `src/coding/libs/g7221_lib.h` | none |
| `g7221_data.h` | vgmstream `src/coding/libs/g7221_data.h` | none |
| `LICENSE` | vgmstream `COPYING` | none |
| `cipher_aes_stub.h` | new (this repo) | no-op stand-ins for vgmstream's AES-192 helpers: `aes_init_192_ecb` returns NULL |
| `bnsf2pcm.c` | new (this repo) | the BNSF / IS14 reader (vgmstream's `meta/bnsf.c` layout) and the command line |

Source: https://github.com/vgmstream/vgmstream, branch `master`, fetched 2026-12-19 (raw files; the commit id could
not be read from this environment). Licence: vgmstream's ISC-style licence (`LICENSE`, and `THIRD_PARTY_NOTICES.txt`).

The AES stub: vgmstream decrypts BNSF files whose `sfmt` flags are non-zero (some Namco games encrypt them).
`bnsf2pcm` refuses those files (flags != 0) before decoding, so the AES path is never reached; ASBR's battle /
player banks all have flags 0.

SHA-256 of the vendored files as fetched / written (2026-12-19):

    0f076fc384d1194026c248c164987e57d4377778fb661bb8b1f9dbb4aa87ed53  g7221_lib.c (after the include change)
    1ede43d8590f46b40814a7a66c237adb404bf7f40a1b197ed88a2052cb7dfcf3  g7221_lib.h
    d941e4d8d14c23b0f29f3df9d85610f55d264b257a94a28b49050835c7430bb9  g7221_data.h
    fcc26d35c4c4365e31f21734f846e4ee362ff0b57ba696085605a7b4768d8763  LICENSE

Build by hand (the tool does the same):

    cc -O2 -o bnsf2pcm tools/g7221/bnsf2pcm.c tools/g7221/g7221_lib.c -lm
    bnsf2pcm IN.bnsf OUT.s16        # prints "rate channels samples"; s16le, channels interleaved
