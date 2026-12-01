"""H. (1.11) Hyrule Castle 64's own folder (stage/melee/Hyrule64_f: the user's game files, never in the repository;
run_all runs this with `python3 -I` under xvfb, the paths given on the command line):

    python3 -I hyrule_checks.py HYRULE_FOLDER BATTLEFIELD_FOLDER WORK [VANILLA.rpx] EDITOR_DIR TOOLS_DIR [PYSIDE_DIR]

- its `param/Hyrule64_f_stdat.bin` read with the executable's own formats (its deserializer 0x023E7DA4's format
  strings at 0x10057FE0 / 0x10057FE3 / 0x10057FE8: a nibble a run of values, low nibble first, its low 2 bits the size
  (2: a word), its high 2 bits the count - 1, 0xF the end): 4 segments of 6 values, 3 points of 2, 22 words; the
  editor's reader (gimmicks.hyrule_tornado) the same;
- Stage > Add gimmick > Hazards > Tornado from it into a Battlefield copy: its three parts copied by their names, files
  byte for byte, the twister's animation with it, the values its file's;
- its own tornado's path and catch area drawn (hazardview.py: its 4 segments, the triangle at each start);
- the Take parts preview of its twister (preview.mini_doc drawn by the game view's renderer) and the game view of the
  stage and of the tornado's parts (pictures in WORK).
"""
import os
import shutil
import sys

RES = []


def check(what, got, want=True):
    ok = got == want
    RES.append(ok)
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    sys.stdout.flush()


def formats_from(exe):
    """the deserializer's three format strings, from the executable (None without it)"""
    if not exe or not os.path.exists(exe):
        return None
    from sm4shclonetool.rpx import Rpx
    mem = Rpx(exe).memory()
    for a, b in mem.items():
        if a <= 0x10057FE0 < a + len(b):
            o = 0x10057FE0 - a
            raw = bytes(b[o:o + 0x10])
            out = []
            for start in (0, 3, 8):
                words = 0
                for byte in raw[start:]:
                    end = False
                    for nib in (byte & 0xF, byte >> 4):
                        if nib == 0xF:
                            end = True
                            break
                        if nib & 3 != 2:
                            raise ValueError('format %r: not a word' % raw)
                        words += (nib >> 2) + 1
                    if end:
                        break
                out.append(words)
            return out
    return None


def by_formats(data, fmts):
    """(segments, points, words) of the stdat read with the formats' widths: a list (0x20, its count) of fmts[0]-value
    elements, a list of fmts[1]-value elements, fmts[2] values"""
    from sm4sheasystageeditor import gimmicks as GM
    tk = GM.stdat_tokens(data)
    i = 0
    out = []
    for w in fmts[:2]:
        assert tk[i][0] == 0x20
        n = tk[i][1]
        i += 1
        out.append([tuple(round(float(tk[i + k * w + j][1]), 4) for j in range(w)) for k in range(n)])
        i += n * w
    out.append([round(float(v), 4) for _t, v in tk[i:i + fmts[2]]])
    out.append(len(tk) - i - fmts[2])
    return out


def main():
    src, bf, work, exe, editor_dir, tools = sys.argv[1:7]
    sys.path[:0] = [editor_dir, tools] + sys.argv[7:8]
    import numpy as np
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import hazardview as HV
    from sm4sheasystageeditor import stage as ST
    hy = ST.StageDoc.load(src, 'Hyrule64_f')
    raw = hy.files['param/Hyrule64_f_stdat.bin']
    t = GM.hyrule_tornado(raw)
    fmts = formats_from(exe)
    if fmts is not None:
        segs, pts, words, left = by_formats(raw, fmts)
        check('H its stdat read with the executable\'s own formats (0x10057FE0 / E3 / E8: %s values an element / '
              'a point / in all): 4 segments, 3 points, 22 words, nothing left; the editor\'s reader the same' % fmts,
              (fmts, len(segs), len(pts), len(words), left,
               [tuple(round(v, 4) for v in s) for s in t['segments']] == segs,
               [round(v, 4) for v in t['area']] == [c for p in pts for c in p],
               [round(t['values'][f], 4) for f, _t in GM.TORNADO_FIELDS] == words),
              ([6, 2, 22], 4, 3, 22, 0, True, True, True))
    else:
        check('H (skipped: the formats from the executable: no VANILLA.rpx)', True)
    v = t['values']
    print('     (its values: %s; segments %s; catch area %s)' % (
        ', '.join('%s %g' % (f, round(v[f], 4)) for f, _t in GM.TORNADO_FIELDS),
        [[round(x, 2) for x in s] for s in t['segments']], [round(x, 2) for x in t['area']]))
    check('H its values as Hyrule Castle 64 has them: waits 1500-2700 frames, active 600-1200, speed 0.25, still 120, '
          'hold 60, radius 5, height 8, its models\' frames 29 / 30 / 59 / 89',
          [round(v[f], 3) for f in ('wait_min', 'wait_max', 'active_min', 'active_max', 'speed', 'still', 'hold',
                                    'radius', 'height', 'appear_end', 'loop_start', 'loop_end', 'leave_end')],
          [1500.0, 2700.0, 600.0, 1200.0, 0.25, 120.0, 60.0, 5.0, 8.0, 29.0, 30.0, 59.0, 89.0])
    # Add Tornado from the real folder
    folder = os.path.join(work, 'BattleField_f')
    if os.path.exists(folder):
        shutil.rmtree(folder)
    shutil.copytree(bf, folder)
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    ed.add_tornado(hy, 0, 40)
    from sm4sheasystageeditor import formats as FM

    def same_part(a, b):
        """the same files, but texture ids renumbered where the stage had them (copyparts: their pictures the same)"""
        if a.files == b.files:
            return True
        keep = all(a.files.get(f) == b.files.get(f) for f in ('model.vbn', 'model.xmb'))
        pics = sorted(FM.nut_texture_hashes(a.files['model.nut']).values()) == \
            sorted(FM.nut_texture_hashes(b.files['model.nut']).values())
        return keep and pics and set(a.files) == set(b.files)
    same = all(same_part(doc.parts[n], hy.parts[n]) for n in GM.TORNADO_PARTS)
    anims = {n: sorted(doc.parts[n].anims) for n in GM.TORNADO_PARTS if doc.parts[n].anims}
    tw = ed.tornado()
    check('H Add Tornado from Hyrule Castle 64\'s own folder: its three parts copied by their names, their files as they '
          'are (texture ids renumbered where Battlefield has them, their pictures the same), the twister\'s animation with it, the values its file\'s, a segment across the view',
          (same, anims, {f: round(tw['values'][f], 4) for f in v} == {f: round(x, 4) for f, x in v.items()},
           tw['segments']),
          (True, {'dyr_twister_set': ['dyr_twister_set.omo']}, True, [(1, (-60.0, 40.0), (60.0, 40.0))]))
    # its own tornado drawn on its stage
    its = HV.items(hy, 0)
    arrows = [i['pts'] for i in its if i['kind'] == 'arrow']
    tris = [i['pts'] for i in its if i['kind'] == 'catch']
    a = t['area']
    check('H on Hyrule Castle 64 itself: its tornado\'s 4 path segments (its stdat) and the catch triangle at each '
          'start, in Hide by group\'s Hazards groups',
          ([[tuple(round(c, 3) for c in p) for p in s] for s in arrows],
           [[tuple(round(c, 3) for c in p) for p in tr] for tr in tris][:1], {i['group'] for i in its}),
          ([[(round(s[0], 3), round(s[1], 3)), (round(s[2], 3), round(s[3], 3))] for s in t['segments']],
           [[(round(t['segments'][0][0] + a[2 * k], 3), round(t['segments'][0][1] + a[2 * k + 1], 3))
             for k in range(3)]], {HV.SHAPES, HV.PATHS}))
    # pictures: the preview of its twister, the stage and the tornado's parts in the game view
    from sm4sheasystageeditor import gl as G
    from sm4sheasystageeditor import glgame as GG
    from sm4sheasystageeditor import lighting
    from sm4sheasystageeditor.gui import preview as PV
    try:
        from PIL import Image
    except ImportError:
        Image = None
    md = PV.mini_doc(hy, 'dyr_twister_set')
    c, r, _pm = PV.framing(hy.parts['dyr_twister_set'])
    cam = G.Camera()
    cam.target = np.array(c, float)
    cam.yaw, cam.pitch, cam.dist = 20, 10, PV.fit(r, 4 / 3)
    img, _s = GG.offscreen(md, cam, 400, 300, frame=40, lights=lighting.Lights(md.files))
    bg = img[0, 0, :3].astype(int)
    drawn = int((np.abs(img[:, :, :3].astype(int) - bg).sum(2) > 24).sum())
    check('H the Take parts preview of its twister (the game view\'s renderer, frame 40 of its animation): drawn (%d '
          'pixels its)' % drawn, drawn > 2000, True)
    L = lighting.Lights(hy.files)
    cam = G.Camera()
    cam.target = np.array((0.0, 40.0, 0.0))
    cam.yaw, cam.pitch, cam.dist = 0, 8, 330
    st_img, _s = GG.offscreen(hy, cam, 960, 540, frame=0, lights=L)
    var = float(st_img[:, :, :3].std())
    check('H Hyrule Castle 64 itself in the game view (its lighting, its parts): a picture (its colours\' spread %.1f)'
          % var, var > 20.0, True)
    ring_img, _s = GG.offscreen(hy, cam, 960, 540, frame=0, lights=L, visible={'stc_ring_all_set'})
    bgc = ring_img[0, 0, :3].astype(int)
    mask = np.abs(ring_img[:, :, :3].astype(int) - bgc).sum(2) > 24
    same = float((np.abs(ring_img[:, :, :3].astype(int) - st_img[:, :, :3].astype(int)).sum(2)[mask] < 24).mean())
    bg = hy.parts['stc_BG_set']
    from sm4sheasystageeditor import render as RD
    bz = float(RD.PartModel(bg).bounds(0)[1][2])
    check('H the stage\'s layer drawn over its background layer (stc_BG_set, draw range %d, reaches z %.0f: in front '
          'of the castle, which the game still draws in front): the castle\'s pixels as drawn alone (%.0f %%)'
          % (bg.draw_range, bz, same * 100), (bg.draw_range >= 2, same > 0.9), (True, True))
    sub = ST.StageDoc.load(src, 'Hyrule64_f')
    sub.parts = {n: sub.parts[n] for n in GM.TORNADO_PARTS}
    cam.target = np.array(c, float)
    cam.dist = PV.fit(r, 16 / 9) * 1.5
    tw_img, _s = GG.offscreen(sub, cam, 960, 540, frame=40, lights=L)
    if Image is not None:
        Image.fromarray(img[:, :, :3]).save(os.path.join(work, 'hyrule_twister_preview.png'))
        Image.fromarray(st_img[:, :, :3]).save(os.path.join(work, 'hyrule64_game_view.png'))
        Image.fromarray(tw_img[:, :, :3]).save(os.path.join(work, 'hyrule_tornado_parts.png'))
    print('%d checks, %d failed' % (len(RES), RES.count(False)))
    return 0 if all(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
