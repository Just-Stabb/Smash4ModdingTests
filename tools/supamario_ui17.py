#!/usr/bin/env python3
"""Supamario's Ultra Instinct v17 (fighters/supamario/README.md "Ultra Instinct v17"): fixes to v16's throw vanish. The
values added to / changed from tools/supamario_ui16.py; msc_values() is v16's dict with these on top
(tools/supamario_ui_build.py takes it).

  python3 -I tools/supamario_ui17.py timing
      the throw vanish's frames (throw end -> vanish -> shown -> the aerial's hit), v15 / v16 / v17

The user's report on v16 (in game): "Can you make Ultra Instinct Supamario's delay before vanishing short like it was
before, but have the time before he reappears with out of the vanishing attack take slightly longer? Also now all of the
throw vanish attacks come out as neutral air, regardless of direction."

1. Every throw vanish neutral air: v16 asked the queued aerial (0x34) from Fall and cleared the queue on the per-frame
   hook's next look (phase 5 -> clear). When the hook runs between the ask and the aerial's main (the game's order), the
   main's tv_motion found nothing and func_311 read the stick (ControlModule 0x10), by then let go: code 1, neutral air,
   whatever was queued. v17 keeps the asked aerial for its main (UI_TV_FAIL frames, in Fall or the aerial status).
   Also: a press with no direction waits TV_NAIR_GRACE frames for the stick to arrive (pressed together the stick lags a
   frame or two: v16 locked neutral air on the press frame) and the C-stick out of neutral at the press decides.
2. The timing: the vanish (his disappearance) is at the throw's end + TV_DELAY 8 in v15, v16 and v17 alike (the code
   never moved it). v16 showed him at once at his spot and then stood him TV_AIR_WAIT 4 frames in Fall before the aerial
   (the visible pause); v17 keeps him hidden TV_HIDE frames at his spot (in Fall: the cancel window, his drift) and he
   reappears in the queued aerial (its main shows him, as v15). The aerial starts when v16's did, so the prediction's
   horizon (1 + TV_HIDE + the aerial's frame) is v16's.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import supamario_ui15 as U15  # noqa: E402
import supamario_ui16 as U16  # noqa: E402

TV_HIDE = 4                          # frames hidden at his spot in Fall before the queued aerial shows him (v15 / v16: 0)
TV_NAIR_GRACE = 3                    # a press with no direction: frames the stick (or a C-stick flick) may still decide
ST_AIR = 0x34                        # the aerial status (the asked one kept for its main)


def timing():
    """{version: (vanish, shown, aerial asked)} in frames after the throw's end (the vanish's frame = the first frame out
    of the throw counted 1), the game's order (the main the frame it is asked)"""
    v = U15.TV_DELAY
    return {'v15': (v, v, v), 'v16': (v, v, v + U16.TV_AIR_WAIT), 'v17': (v, v + TV_HIDE, v + TV_HIDE)}


def msc_values():
    v = U16.msc_values()
    v.pop('UI_TV_AIR_WAIT', None)
    v.update({'UI_TV_HIDE': str(TV_HIDE), 'UI_TV_NAIR_GRACE': str(TV_NAIR_GRACE),
              'UI_TV_ST_AIR': U15.fl(ST_AIR)})
    return v


def main():
    if sys.argv[1:] == ['timing']:
        for k, (a, b, c) in timing().items():
            print('%s: vanish %d frames after the throw\'s end, shown at %d (hidden %d), the aerial asked at %d (shown '
                  'and idle %d)' % (k, a, b, b - a, c, c - b))
        sys.exit(0)
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
