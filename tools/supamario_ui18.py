#!/usr/bin/env python3
"""Supamario's Ultra Instinct v18 (fighters/supamario/README.md "Ultra Instinct v18"): the throw vanish's hidden frames
intangible. The user: "Make him invincible during the invisible frames". msc_values() is v17's dict with this on top
(tools/supamario_ui_build.py takes it).

Every hidden frame (from the vanish to his being shown: v17's TV_HIDE frames, and the asks' frames) the hook writes
HitModule(0x2, TV_INV_STEP): the timed intangible frames (vanilla's op: the ledge / respawn grace, func_196 / func_200;
the same state as the extended variable 0x0F00011B's write, the file's other vanishes), so hitboxes and grabs pass
through him. TV_INV_STEP 2, renewed every frame (the file's rule, Core Breaker v7 / Fake Death: whatever the order of
the timer's count and the hit check, every hidden frame is covered, and it lapses on its own a frame after the last
renewal). HitModule(0x2, 0) the moment he is shown or the vanish ends while hidden.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import supamario_ui17 as U17  # noqa: E402

TV_INV_STEP = 2


def msc_values():
    v = U17.msc_values()
    v['UI_TV_INV_STEP'] = '0x%X' % TV_INV_STEP          # HitModule(0x2, int)
    return v


if __name__ == '__main__':
    sys.exit(__doc__)
