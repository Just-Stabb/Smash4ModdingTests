#!/usr/bin/env python3
"""Giga Mac's face animation data, offline (tools/gigamac_face.py; fighters/gigamac/README.md "GigaMac v24"). N1 is also
port_check's F5 face-names, for every fighter.

  python3 -I tools/gigamac_face_check.py MODEL_DIR MOTION_PAC [MOTION_PAC ...]

MODEL_DIR: an installed model/body/cNN folder (model.nud, model.nut, material_anime_*.pac).
FAIL lines (exit 1):
  N1 names     a material_anime pac with motion entries none of which is a motion of the kind's motion packs (the
               face never animates: GigaMac v3-v23, FitLittlemacGBody* entries for FitLittlemacBody* motions), or
               any entry that is neither a motion nor default / display / default_temporarily
  N2 lst       a material_anime.lst row whose motion hash is no motion, or whose target is no entry
  T1 meshes    a visibility track on a mesh the model.nud doesn't have
  T2 mats      an animated material hash no model.nud material has; T3 textures: such a material's textures not in
               model.nut
  C1 coverage  (Giga Mac's 8 face meshes) an eyelid entry frame without exactly one whole face, or FaceN without
               exactly one eye piece (a hole or two faces drawn at once)
  B1 blink     the eyelid pac's default.mta never shows the Blink mesh (no idle blink)
  E1 eyes open (Giga Mac's Eye mesh, v25) a frame of an eye-material UV track (NU_colorSamplerUV: texture coord = mesh
               UV x scale + offset) that puts the iris (the centre of the Eye material's first texture's alpha) outside
               the eye opening (the light region of its second texture, in the mesh's UVs): no pupil drawn, the eye
               reads as blank / not open (v24: Little Mac's pained entries' 1.538 scale and 0.41 offsets, 754 frames)
  E2 eye white (Giga Mac's Eye mesh, v26) the white of the eye (the Eye material's second texture, its light almond:
               where the eye is open) under SCLERA_MIN: no lighter than his skin (FaceN's texture, 122), the open eye
               reads as skin in shadow, shut, at the game's size (v3 - v25: vanilla littlemacg's 0x40330005, 126; Little Mac's 0x40330105: 211;
               tools/gigamac_eyes.py)
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mta  # noqa: E402
import nud  # noqa: E402
import nut  # noqa: E402
import omo  # noqa: E402

SPECIAL = ('default.mta', 'display.mta', 'default_temporarily.mta', 'material_anime.lst')
WHOLE = ['FaceN', 'TalkA', 'TalkB', 'TalkC']
EYES = ['openblink', 'Blink', 'Halfblink1', 'Halfblink2']
G = 'LittlemacG_%s_VIS_O_OBJ'


SCLERA_MIN = 180.0


def sclera_peak(mdir):
    """(the Eye mesh's sclera texture id, its almond's brightness: the 99th percentile of its luminance), or None"""
    import numpy as np
    meshes = nud.read(os.path.join(mdir, 'model.nud'))
    eye = [m for m in meshes if m.name == G % 'Eye']
    if not eye or not eye[0].polygons or len(eye[0].polygons[0].materials[0].textures) < 2:
        return None
    h = eye[0].polygons[0].materials[0].textures[1]['hash']
    d, texs = nut.load(os.path.join(mdir, 'model.nut'))
    t = [x for x in texs if x.tex_id == h]
    if not t:
        return None
    return h, float(np.percentile(nut.decode(d, t[0])[..., :3].astype(float).mean(2), 99))


def state(keys, fr):
    s = 0
    for k in keys:
        if k[0] <= fr:
            s = k[1]
    return s


def model_info(mdir):
    meshes = nud.read(os.path.join(mdir, 'model.nud'))
    names = {m.name for m in meshes}
    mats = {}
    for m in meshes:
        for p in m.polygons:
            for mt in p.materials:
                for n, v in mt.props:
                    if n == 'NU_materialHash':
                        h = struct.unpack('>I', struct.pack('>f', v[0]))[0]
                        mats.setdefault(h, set()).update(t['hash'] for t in mt.textures)
    _d, texs = nut.load(os.path.join(mdir, 'model.nut'))
    return names, mats, {t.tex_id for t in texs}


def eye_opening(mdir):
    """(iris centre (u, v), opening test (u, v) -> bool) from the Eye mesh's material textures, or None"""
    meshes = nud.read(os.path.join(mdir, 'model.nud'))
    eye = [m for m in meshes if m.name == G % 'Eye']
    if not eye or not eye[0].polygons or len(eye[0].polygons[0].materials[0].textures) < 2:
        return None
    tex = eye[0].polygons[0].materials[0].textures
    d, texs = nut.load(os.path.join(mdir, 'model.nut'))
    by = {t.tex_id: t for t in texs}
    if tex[0]['hash'] not in by or tex[1]['hash'] not in by:
        return None
    a = nut.decode(d, by[tex[0]['hash']])[..., 3]
    ys, xs = (a > 128).nonzero()
    if not len(xs):
        return None
    h, w = a.shape
    centre = ((xs.mean() + 0.5) / w, (ys.mean() + 0.5) / h)
    o = nut.decode(d, by[tex[1]['hash']])[..., 0].astype(float)
    thr = (o.max() + o.min()) / 2
    oh, ow = o.shape

    def inside(u, v):
        return 0 <= u < 1 and 0 <= v < 1 and o[int(v * oh), int(u * ow)] > thr
    return centre, inside


def check(mdir, motion_pacs):
    fails, notes = [], []
    opening = eye_opening(mdir)
    sp = sclera_peak(mdir)
    if sp:
        notes.append('the white of the eye: texture 0x%08X, its almond %.0f (E2: %g or more)' % (sp[0], sp[1], SCLERA_MIN))
        if sp[1] < SCLERA_MIN:
            fails.append('E2 eye white: the Eye material\'s sclera 0x%08X peaks at %.0f, under %g: no lighter than his '
                         'skin, the open eye reads as shut (tools/gigamac_eyes.py build)' % (sp[0], sp[1], SCLERA_MIN))
    motions = set()
    for p in motion_pacs:
        motions |= {n[:-4] for n, _ in omo.pac_read(p)}
    mhash = {zlib.crc32(m.encode(), 0xFFFFFFFF) for m in motions}
    meshes, mats, texids = model_info(mdir)
    for pac in sorted(f for f in os.listdir(mdir) if f.startswith('material_anime') and f.endswith('.pac')):
        ents = omo.pac_read(os.path.join(mdir, pac))
        names = [n for n, _ in ents]
        mot = [n for n in names if n not in SPECIAL]
        hit = [n for n in mot if n[:-4] in motions]
        stray = [n for n in mot if n[:-4] not in motions]
        notes.append('%s: %d motion entries, %d of the kind\'s %d motions' % (pac, len(mot), len(hit), len(motions)))
        if mot and not hit:
            fails.append('N1 names %s: none of its %d motion entries is a motion of the kind (e.g. %s; motions are '
                         'e.g. %s)' % (pac, len(mot), mot[0], sorted(motions)[0]))
        elif stray:
            fails.append('N1 names %s: %d entries name no motion: %s' % (pac, len(stray), ', '.join(stray[:5])))
        entries = {n[:-4] for n in names}
        ehash = {zlib.crc32(e.encode(), 0xFFFFFFFF) for e in entries}
        for n, d in ents:
            if n == 'material_anime.lst':
                rows = [struct.unpack('>III', d[16 + 12 * i:28 + 12 * i])
                        for i in range(struct.unpack('>I', d[12:16])[0])]
                bad = [r for r in rows if r[0] not in mhash or r[1] not in ehash]
                if bad:
                    fails.append('N2 lst %s: %d of %d rows name no motion / no entry' % (pac, len(bad), len(rows)))
                continue
            m = mta.read(d)
            for v in m['vis']:
                if v['name'] not in meshes:
                    fails.append('T1 meshes %s %s: no mesh %s' % (pac, n, v['name']))
            for mm in m['mats']:
                if mm['hash'] not in mats:
                    fails.append('T2 mats %s %s: no material 0x%08X (%s)' % (pac, n, mm['hash'], mm['name']))
                elif {t for t in mats[mm['hash']] if t >> 24 != 0x10} - texids:      # 0x10xxxxxx: the game's own textures
                    fails.append('T3 textures %s %s: material 0x%08X textures not in model.nut' % (pac, n, mm['hash']))
            if opening:
                (cu, cv), inside = opening
                for mm in m['mats']:
                    for pr in mm['props']:
                        if pr['name'] != 'NU_colorSamplerUV':
                            continue
                        out = [f for f, (su, sv, ou, ov) in enumerate(pr['values'])
                               if not su or not sv or not inside((cu - ou) / su, (cv - ov) / sv)]
                        if out:
                            fails.append('E1 eyes open %s %s %s: the iris is outside the eye opening on %d of %d frames '
                                         '(from frame %d)' % (pac, n, mm['name'], len(out), len(pr['values']), out[0]))
            if pac == 'material_anime_eyelid.pac' and G % 'FaceN' in meshes:
                vis = {v['name']: v['keys'] for v in m['vis']}
                if not any(G % k in vis for k in WHOLE):
                    continue
                for f in range(max(1, m['frames'])):
                    w = [k for k in WHOLE if state(vis.get(G % k, [(0, 0)]), f)]
                    e = [k for k in EYES if state(vis.get(G % k, [(0, 0)]), f)]
                    if len(w) != 1 or (w == ['FaceN'] and len(e) != 1):
                        fails.append('C1 coverage %s %s frame %d: faces %s eyes %s' % (pac, n, f, w, e))
                        break
                if n == 'default.mta':
                    if not any(state(vis.get(G % 'Blink', [(0, 0)]), f) for f in range(m['frames'])):
                        fails.append('B1 blink %s: default.mta never shows Blink (no idle blink)' % pac)
    return fails, notes


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    fails, notes = check(sys.argv[1], sys.argv[2:])
    for n in notes:
        print('  ', n)
    for f in fails[:40]:
        print('FAIL', f)
    print('%d failures' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
