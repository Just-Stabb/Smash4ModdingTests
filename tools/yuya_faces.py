#!/usr/bin/env python3
"""Yuya's results-scene face entries at his neutral state (port_check F3 result-face / F4 display-face).

  python3 -I tools/yuya_faces.py MODEL_BODY_DIR OUT_BODY_DIR

MODEL_BODY_DIR: phase 2's model/body (c00-c07, l00-l07, each with material_anime_face.pac and
material_anime_face_lang.pac); OUT_BODY_DIR gets the rewritten pacs at the same relative paths.

Yuya's face moves only by bones (fighters/yuya/README.md "Phase 2: models": every eye / mouth VIS slot of Rosalina's
holds one empty triangle). The result poses' entries (J02Win*, J02Lose, in both pacs) and display.mta were still
Rosalina's: her result mouths keyed on, every other mouth hidden, display.mta hiding all of them. They switch nothing
on Yuya's model, but they are her expressions, and the checks read them as the base's keys on the port's slots. Each
becomes default.mta's state (her neutral FaceM mouth shown, the rest hidden: what every other motion without an entry
plays), held for the entry's own length; its eye-material keys are kept as they are.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mta  # noqa: E402
import omo  # noqa: E402

PACS = ('material_anime_face.pac', 'material_anime_face_lang.pac')


def neutral(entry, default):
    m = mta.read(entry)
    d = mta.read(default)
    state = {v['name']: (v['keys'][0][1] if v['keys'] else 1) for v in d['vis']}
    vis = [(v['name'], [(0, state.get(v['name'], 0))]) for v in m['vis']]
    return mta.write(m['frames'], m['mats'], m['rate'], m['unk'], vis)


def is_result(name):
    return name == 'display.mta' or ('J02Win' in name or 'J02Lose' in name) and name.endswith('.mta')


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src, out = sys.argv[1:]
    n = 0
    for cdir in sorted(os.listdir(src)):
        face = os.path.join(src, cdir, 'material_anime_face.pac')
        if not os.path.exists(face):
            continue
        default = dict(omo.pac_read(face))['default.mta']
        for pac in PACS:
            p = os.path.join(src, cdir, pac)
            if not os.path.exists(p):
                continue
            ents = [(name, neutral(d, default) if is_result(name) else d) for name, d in omo.pac_read(p)]
            n += sum(1 for name, _d in ents if is_result(name))
            os.makedirs(os.path.join(out, cdir), exist_ok=True)
            omo.pac_write(os.path.join(out, cdir, pac), ents)
    print('%d result face entries set to the neutral state' % n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
