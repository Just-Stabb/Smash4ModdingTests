#!/usr/bin/env python3
"""Lucario's Aura HUD files (tools/lucario_hud_flx.py) checked against the dmg they were built from.

  python3 tools/lucario_hud_test.py SRC_DMG_DIR AURA.png BUILT_DMG_DIR

- every per-player panel sprite (1 - 4) has one `lkaura_mc`, on top, alpha 0 (the executable shows it), over the
  percent's left (right of and above the portrait hexagon); nothing else in dmg.flx changed (the old sprites / places
  kept, the panels' other places as they were: Mewtwo's mwclock_mc among them);
- `lkaura_mc` holds the aura image and `lknum_mc` (12 frames: the numbers 0 - 10 and MAX in order, each left-aligned
  right of the image);
- texlist.lst: the old entries unchanged, the new ones on one new texture slot (img-NNNNN.nut, its id 0x2800FE34, BC3,
  256 x 256), each inside it; the image cell decodes back to the aura image as the builder fits it (BC3: within a
  small error); the other .nut files byte for byte the source's (those BUILT_DMG_DIR has: a package ships the new one
  only). Exits 1 on a failure.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flx  # noqa: E402
import nut  # noqa: E402
import lucario_hud_flx as H  # noqa: E402

FAILS = []


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAILS.append(what)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src, icon_path, out = sys.argv[1:]
    f0 = flx.read(open(os.path.join(src, 'dmg.flx'), 'rb').read())
    f = flx.read(open(os.path.join(out, 'dmg.flx'), 'rb').read())
    t0 = flx.Tlst(open(os.path.join(src, 'texlist.lst'), 'rb').read())
    t = flx.Tlst(open(os.path.join(out, 'texlist.lst'), 'rb').read())
    auras = []
    for panel in (1, 2, 3, 4):
        k0, k = f0.frame_key(panel, 0), f.frame_key(panel, 0)
        names = [f.instance_name(f.places[pi]) for pi in k.places]
        mine = [f.places[pi] for pi in k.places if f.instance_name(f.places[pi]) == 'lkaura_mc']
        check('panel %d: one lkaura_mc, on top' % panel, (len(mine), names[0]), (1, 'lkaura_mc'))
        check('panel %d: its other places as they were' % panel, names[1:],
              [f0.instance_name(f0.places[pi]) for pi in k0.places])
        p = mine[0]
        check('panel %d: alpha 0 (shown by the executable)' % panel, f.colors[p.color].mul[0], 0)
        face = next(f.places[pi] for pi in k.places if f.instance_name(f.places[pi]) == 'face_bg_mc')
        m, fm = f.transforms[p.xform].matrix(), f.transforms[face.xform].matrix()
        check('panel %d: right of and above the portrait' % panel, (m[4] > fm[4], m[5] < fm[5]), (True, True))
        auras.append(p.char)
    check('one lkaura_mc sprite for the 4 panels', len(set(auras)), 1)
    check('the source\'s sprites kept, 2 added', (len(f.sprites), [s.nframes for s in f.sprites[:len(f0.sprites)]]),
          (len(f0.sprites) + 2, [s.nframes for s in f0.sprites]))
    ck = auras[0]
    kp = [f.places[pi] for pi in f.frame_key(ck, 0).places]
    imgs = [f.images[p.char] for p in kp if p.kind == flx.KIND_IMAGE]
    nums = [p for p in kp if f.instance_name(p) == 'lknum_mc']
    check('lkaura_mc: the icon image and lknum_mc', (imgs, len(nums)), (['inf_dmg_lk_icon'], 1))
    ns = nums[0].char
    nm = f.transforms[nums[0].xform].matrix()
    check('lknum_mc: placed NUM_GAP right of the image, NUM_Y below its centre (v1.1: -8, 14)',
          (round(nm[4], 3), round(nm[5], 3)), (round(H.ICON_W / 2 + H.NUM_GAP, 3), round(H.NUM_Y, 3)))
    check('lknum_mc: the number\'s bottom in the image\'s lower half, above its base (v1.1: nearer the base)',
          0 < H.NUM_Y + H.NUM_H / 2 <= H.ICON_H / 2, True)
    frames = []
    for fr in range(f.sprites[ns].nframes):
        frames += [f.images[f.places[pi].char] for pi in f.frame_key(ns, fr).places]
    check('lknum_mc: 12 frames, the numbers 0 - 10 and MAX', frames, ['inf_dmg_lk_num%d' % d for d in range(12)])
    check('v1.2: level 1 (the lowest now: lk_panel\'s frame 1 + 1 = 2) shows "1", level 10 "10", 11 "MAX" (frame 12)',
          [frames[fr - 1] for fr in (2, 11, 12)], ['inf_dmg_lk_num1', 'inf_dmg_lk_num10', 'inf_dmg_lk_num11'])
    lefts = [f.infos[f.places[pi].info].x for fr in range(12) for pi in f.frame_key(ns, fr).places]
    check('lknum_mc: each number left-aligned (its left edge at 0)', set(lefts), {0.0})
    old = [(e.name, e.tex, e.u0, e.v0, e.u1, e.v1) for e in t0.entries]
    check('texlist: the old entries unchanged', [(e.name, e.tex, e.u0, e.v0, e.u1, e.v1) for e in t.entries[:len(old)]],
          old)
    new = t.entries[len(old):]
    slot = len(t0.slots)
    check('texlist: 13 new entries on one new slot', (len(t.slots), sorted({e.tex for e in new}), len(new)),
          (slot + 1, [slot], 13))
    check('texlist: each inside its texture', all(0 <= e.u0 < e.u1 <= 1 and 0 <= e.v0 < e.v1 <= 1 for e in new), True)
    d, texs = nut.load(os.path.join(out, 'img-%05d.nut' % slot))
    check('the new texture: one, id 0x2800FE34, BC3 256 x 256', [(x.tex_id, x.fmt & 0x3F, x.w, x.h) for x in texs],
          [(H.TEXTURE_ID, 0x33, 256, 256)])
    rgba = nut.decode(d, texs[0])
    e = t.find('inf_dmg_lk_icon')
    x, y = int(round(e.u0 * 256)), int(round(e.v0 * 256))
    iw, ih = H.ICON_TEX
    cell = rgba[y:y + ih, x:x + iw].astype(np.int32)
    icon = H.icon_cell(icon_path).astype(np.int32)
    a = np.maximum(cell[..., 3:], icon[..., 3:]) / 255.0
    err = np.abs(cell - icon)
    err[..., :3] = err[..., :3] * a                     # colour error where it shows
    check('the image decodes back to the fitted aura image (BC3: mean error < 4, alpha < 3)',
          (bool(err[..., :3].mean() < 4), bool(err[..., 3].mean() < 3)), (True, True))
    # (a package holds only the new / changed files: the .nut files it has besides the new one)
    same = [fn for fn in os.listdir(src) if fn.endswith('.nut') and os.path.exists(os.path.join(out, fn)) and
            open(os.path.join(src, fn), 'rb').read() != open(os.path.join(out, fn), 'rb').read()]
    check('the other .nut files (those in BUILT_DMG_DIR) unchanged', same, [])
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
