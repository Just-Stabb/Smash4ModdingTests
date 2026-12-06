#!/usr/bin/env python3
"""Giga Mac's intro (GigaMac v4): he jogs in as Little Mac (in his pink sweatsuit, as Little Mac's own entry) and
transforms into Giga Mac with the Final Smash's look and sound: Little Mac's power-up (his Final Smash animation and
flash, 0x3290014), the swap at the flash, then Giga Mac's own rise and roar from littlemacg's Final Smash animation and
effects (the hand auras 0x3290004, the body aura 0x3290017, the landing dust), to the stance he settles in. Sound: the
Final Smash's transformation sound and Little Mac's yell (snd_se_Littlemac_common, which is only loaded with the
Smash Ball), copied into Giga Mac's own se bank. Data only (no executable change).

  python3 -I tools/gigamac_intro.py model GM_C00 LM_C00 OUT_DIR
      OUT_DIR/model.vbn / model.nud / model.nut / model.moi: Giga Mac's c00 with Little Mac's model inside (below;
      the moi gets the new meshes' entries, tools/moi.py); the other files of GM_C00 copied as they are (l00 is a
      copy of c00, port_check M6)
  python3 -I tools/gigamac_intro.py motions GM_BODYENTRY_MAIN LM_BODYENTRY_MAIN LM_BODY_MAIN LMG_BODY_MAIN MERGED_VBN OUT.pac
      OUT.pac = GM_BODYENTRY_MAIN (Giga Mac's motion/bodyentry/main.pac) with EntryR / EntryL rebuilt (the same
      frame counts as before, 120 / 121, so the hand packs and the vl's motion attributes stay as they are)
  python3 -I tools/gigamac_intro.py scripts ANIMCMD_BODY_DIR OUT_DIR LM_BODY_MAIN LM_VBN
      effect.bin / sound.bin with entryr / entryl rewritten (game.bin: no entry script, as before; expression.bin
      unchanged: v3's hides the cursor / name tag until frame 72)
  python3 -I tools/gigamac_intro.py sound GM_SE_BANK LM_COMMON_BANK OUT.nus3bank
      snd_se_Gigamac.nus3bank with labels 0x00 / 0x21 (snd_se_LittlemacG_Special_N04 / _N03: no script, MSC or
      executable plays them for Giga Mac) playing Little Mac's Final Smash sounds: 0x082B0000 = Final01_c1 (the
      transformation), 0x082B0021 = vc_Littlemac_Final (his yell); no soundlabeltable change
  python3 -I tools/gigamac_intro.py check MODEL_DIR BODYENTRY_MAIN ANIMCMD_BODY_DIR SE_BANK LM_COMMON_BANK [BODY_MAIN]
      the model (skeleton, weights, moi, textures), the intro posed at its key frames (who is shown: the height of
      each model's meshes), Giga Mac's own animations (BODY_MAIN: BODY_SHOWN) with Little Mac hidden, the scripts and
      the two sounds; exit 1 on a failure
  python3 -I tools/gigamac_intro.py render MODEL_DIR BODYENTRY_MAIN OUT.png [R|L]
      a contact sheet of the intro (frames FRAMES_SHOWN)

How Little Mac is inside Giga Mac's model (no mesh-visibility command exists for this in the user's executable):
- the skeleton gets a copy of Little Mac's 40 bones ("Lm" + name, CRC32 hashes, indices 40-79; Giga Mac's 13 helper
  bones move to 80-92, header counts 80 / 0 / 13 / 0). LmTransN hangs from Giga Mac's TransN with a bind scale of
  HIDE (0.001), so Little Mac's whole copy is 1/1000 size in its bind pose;
- Little Mac's meshes (Gamemodel: gloves and shoes; Swet: the sweatsuit with its hood; his face: FaceN, FaceNMNormal,
  Eye, Openblink) are appended to the .nud as LmIntro_*, weighted to the copies (his helper bones' weights to the
  helper's parent), every vertex position x HIDE (so the skin matrix, animated x inverse of the scaled bind, draws
  them at full size when the animation scales LmTransN back to 1); Giga Mac's own vertex weights on his helpers
  move with them (40-52 -> 80-92);
- his textures are appended to the .nut with new ids (0x400D00xx -> 0x403301xx; the 1024 x 1024 ones at 512, one
  mip each);
- every other animation leaves the copies out, so they stay at their bind pose: 1/1000 size, hidden. The intro
  animates LmTransN at scale 1 until the swap and Giga Mac's RotN at HIDE (every Giga Mac vertex is under RotN), then
  the other way round, and it ends with Little Mac at HIDE, so even an engine that kept a bone's last animated value
  would keep him hidden.

The intro (frames of EntryR; EntryL alike from Little Mac's EntryL jog):
- 0 - JOG_END: Little Mac's EntryR jog-in (his own animation and travel);
- JOG_END - SWAP: Little Mac's Final Smash animation from FIN_START (the end of its wind-up) to FIN_SWAP (51, where
  his Final Smash ends Little Mac's instance), x FIN_RATE, blended in over BLEND_IN frames: the crouching power-up and
  the rise; Little Mac's flash 0x3290014 at its frame 46 (FLASH);
- SWAP: Giga Mac appears; littlemacg's Final Smash animation from 51 at rate 1 to FIN_SETTLE (his rise, the landing
  slam with the dust, the flex and the roar), then its last stance (169) blended in over the last frames;
- effects: littlemacg's Final Smash's (frames 2 / 3 / 4 after the swap: 0x3290004 on each hand at size 1.5,
  0x3290017 on WaistN; the dust 0x100000A at its frame 57; 0x3290004 stopped near the end); Little Mac's flash on
  bone 0 at his waist's height (Giga Mac's bones are at 1/1000 then);
- sound: both Final Smash sounds from frame SOUND (Little Mac's Final Smash starts them together at its frame 0; its
  game script slows his animation x 0.5 (Set_Frame_Duration 0.5), so the sound's power-up thump at 32 frames lands
  on his animation's frame 16 = JOG_END here); Little Mac's jog sounds before that, as v3's entry.
"""
import os
import shutil
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import nud  # noqa: E402
import nut  # noqa: E402
import omo  # noqa: E402

HIDE = 0.001                 # bind scale of LmTransN, and the animated scale that hides a model
NORMAL = 40                  # normal bones of both skeletons (the same names and order, 0-39)
LM_MESHES = [('Gamemodel', 'LmIntro_Gamemodel'), ('Littlemac_Swet_VIS_O_OBJ', 'LmIntro_Swet'),
             ('Littlemac_FaceN_VIS_O_OBJ', 'LmIntro_FaceN'), ('Littlemac_FaceNMNormal_VIS_O_OBJ', 'LmIntro_FaceNMNormal'),
             ('Littlemac_Eye_VIS_O_OBJ', 'LmIntro_Eye'), ('Littlemac_Openblink_VIS_O_OBJ', 'LmIntro_Openblink')]
SHARED_TEX = 0x10080000      # the game's own texture (both models use it): kept
TEX_MAP = lambda h: 0x40330100 | (h & 0xFF) if (h & 0xFFFFFF00) == 0x400D0000 else h  # noqa: E731
TEX_MAX = 512                # bigger textures are halved to this

# ---------------------------------------------------------------- the timeline (intro frames)
JOG_END = 34                 # Little Mac's jog until here (his EntryR / EntryL frames 0-34)
BLEND_IN = 6                 # frames the Final Smash animation blends in over
FIN_START = 16               # Little Mac's Final Smash animation from here (the end of its wind-up) ...
FIN_SWAP = 51                # ... to here, where his Final Smash's game script ends his instance
SWAP = 62                    # the swap: Little Mac hidden, Giga Mac shown, from this frame
FIN_RATE = (FIN_SWAP - FIN_START) / float(SWAP - JOG_END)
FLASH = JOG_END + int(round((46 - FIN_START) / FIN_RATE))      # Little Mac's flash: his Final Smash's frame 46
FIN_SETTLE = 94              # littlemacg's Final Smash at rate 1 from 51 at SWAP to here ...
SETTLE = SWAP + FIN_SETTLE - FIN_SWAP
FIN_END = 169                # ... then blended to its last frame (the stance) by the intro's end
SOUND = 2                    # both Final Smash sounds start here
SE_TRANSFORM, SE_YELL = 0x082B0000, 0x082B0021
TONE_OF = {0x00: 'snd_se_Littlemac_Final01_c1', 0x21: 'snd_vc_Littlemac_Final'}   # GM label -> FS bank tone
GM_TONE_INDEX = {0x00: 1, 0x21: 36}                                                # their tones in his bank
FRAMES_SHOWN = [0, 12, 24, 34, 40, 48, 54, FLASH, SWAP - 1, SWAP, SWAP + 6, 75, 85, 95, 105, 119]
ENTRY = {'R': 'FitLittlemacBodyMainJ00EntryR.omo', 'L': 'FitLittlemacBodyMainJ00EntryL.omo'}
LM_FINAL = 'FitLittlemacBodyMainD04Final.omo'
LMG_FINAL = 'FitLittlemacGBodyMainD04Final.omo'
BODY_SHOWN = ['FitLittlemacBodyMainA00Wait1.omo', 'FitLittlemacBodyMainA01WalkFast.omo',
              'FitLittlemacBodyMainC03AttackS4S.omo']


def ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- skeleton
def vbn_full(path):
    """(header counts, [(name, type, parent, hash)], [9 floats bind]) of a little-endian vbn"""
    d = open(path, 'rb').read()
    assert d[:4] == b' NBV', d[:4]
    n, = struct.unpack('<I', d[8:12])
    counts = struct.unpack('<4I', d[12:28])
    bones, binds = [], []
    for i in range(n):
        o = 28 + 76 * i
        name = d[o:o + 64].split(b'\0')[0].decode()
        t, p, h = struct.unpack('<IiI', d[o + 64:o + 76])
        bones.append((name, t, p, h))
    o = 28 + 76 * n
    for i in range(n):
        binds.append(list(struct.unpack('<9f', d[o + 36 * i:o + 36 * i + 36])))
    return counts, bones, binds


def vbn_bytes(bones, binds):
    counts = [sum(1 for b in bones if b[1] == t) for t in range(4)]
    out = struct.pack('<4sHHI4I', b' NBV', 2, 1, len(bones), *counts)
    for name, t, p, h in bones:
        out += name.encode().ljust(64, b'\0') + struct.pack('<IiI', t, p, h)
    for b in binds:
        out += struct.pack('<9f', *b)
    return out


def lm_hash(name):
    return zlib.crc32(('Lm' + name).encode()) & 0xFFFFFFFF


def merged_skeleton(gm_vbn, lm_vbn):
    """(bones, binds, gm index map, lm index map): Giga Mac's 40 normal bones, Little Mac's 40 as Lm copies, then
    Giga Mac's helpers; LM's helpers map to their parent's copy"""
    _c, gb, gbind = vbn_full(gm_vbn)
    _c, lb, lbind = vbn_full(lm_vbn)
    assert [b[0] for b in gb[:NORMAL]] == [b[0] for b in lb[:NORMAL]], 'the 40 normal bones differ'
    assert all(b[1] == 0 for b in gb[:NORMAL] + lb[:NORMAL]) and all(b[1] == 2 for b in gb[NORMAL:] + lb[NORMAL:])
    gmap = {i: i if i < NORMAL else i + NORMAL for i in range(len(gb))}
    bones, binds = list(gb[:NORMAL]), [list(x) for x in gbind[:NORMAL]]
    for i in range(NORMAL):
        name, t, p, _h = lb[i]
        if i == 0:
            parent = 0                      # LmTransN under Giga Mac's TransN
            b = list(lbind[0])
            b[6:9] = [HIDE] * 3
        else:
            parent = NORMAL + p
            b = list(lbind[i])
        bones.append(('Lm' + name, 0, parent, lm_hash(name)))
        binds.append(b)
    for i in range(NORMAL, len(gb)):
        name, t, p, h = gb[i]
        bones.append((name, t, gmap[p], h))
        binds.append(list(gbind[i]))
    lmap = {i: NORMAL + i for i in range(NORMAL)}
    for i in range(NORMAL, len(lb)):
        p = lb[i][2]
        while p >= NORMAL:
            p = lb[p][2]
        lmap[i] = NORMAL + p
    hs = [b[3] for b in bones]
    assert len(set(hs)) == len(hs), 'bone hash clash'
    return bones, binds, gmap, lmap


# ---------------------------------------------------------------- model
def _layout(d):
    _, _v, nmesh, _bs, _be, pstart, psize, vsize, vasize = struct.unpack('>IHhhhiiii', d[4:0x20])
    poly_base = 0x30 + pstart
    vert_base = poly_base + psize
    va_base = vert_base + vsize
    str_base = va_base + vasize
    meshes = []
    for i in range(nmesh):
        o = 0x30 + i * 0x30
        name_off, = struct.unpack('>i', d[o + 32:o + 36])
        npoly, obj = struct.unpack('>hi', d[o + 42:o + 48])
        name = d[str_base + name_off:d.index(b'\0', str_base + name_off)].decode()
        meshes.append((name, o, [obj + j * 0x30 for j in range(npoly)]))
    polys = [q for _n, _o, x in meshes for q in x]
    mat_offs = sorted({struct.unpack('>i', d[q + 16 + 4 * k:q + 20 + 4 * k])[0] for q in polys for k in range(4)} - {0})
    mat_size = {m: (mat_offs[i + 1] if i + 1 < len(mat_offs) else poly_base) - m for i, m in enumerate(mat_offs)}
    return dict(nmesh=nmesh, poly_base=poly_base, vert_base=vert_base, va_base=va_base, str_base=str_base,
                meshes=meshes, polys=polys, mat_start=0x30 + 0x30 * nmesh + 0x30 * len(polys), mat_size=mat_size)


def _remap_bones(ab, nv, st, remap):
    """vertex add bytes with every byte bone index remapped"""
    a = np.frombuffer(ab, np.uint8).reshape(nv, st).copy()
    bi = a[:, st - 8:st - 4]
    a[:, st - 8:st - 4] = np.vectorize(lambda x: remap.get(int(x), int(x)))(bi).astype(np.uint8) if nv else bi
    return a


def _scale_pos(a, scale):
    pos = a[:, :12].copy().view('>f4').reshape(-1, 3).astype(np.float64) * scale
    a[:, :12] = pos.astype('>f4').view(np.uint8).reshape(-1, 12)
    return a


def merge_nud(gm_bytes, lm_bytes, gmap, lmap, top_bone):
    """Giga Mac's .nud with his helper weights moved (gmap) and LM_MESHES of Little Mac's appended (lmap, positions x
    HIDE, textures TEX_MAP); the layout as nud.clone_meshes writes it"""
    packed = gm_bytes[:2] == b'\x78\x9c'
    g = zlib.decompress(gm_bytes) if packed else gm_bytes
    s = zlib.decompress(lm_bytes) if lm_bytes[:2] == b'\x78\x9c' else lm_bytes
    G, L = _layout(g), _layout(s)
    picks = [(L['meshes'][[m[0] for m in L['meshes']].index(src)], new) for src, new in LM_MESHES]
    n_new_mesh = len(picks)
    n_new_poly = sum(len(m[2]) for m, _n in picks)
    sh_poly = 0x30 * n_new_mesh
    sh_mat = sh_poly + 0x30 * n_new_poly
    idx = bytearray(g[G['poly_base']:G['vert_base']])
    vtx = bytearray(g[G['vert_base']:G['va_base']])
    vadd = bytearray(g[G['va_base']:G['str_base']])
    strs = bytearray(g[G['str_base']:])
    out_mesh, out_poly = bytearray(), bytearray()
    for name, o, polys in G['meshes']:
        e = bytearray(g[o:o + 0x30])
        struct.pack_into('>i', e, 44, struct.unpack('>i', e[44:48])[0] + sh_poly)
        bone, = struct.unpack('>h', e[40:42])
        if bone >= 0:
            struct.pack_into('>h', e, 40, gmap[bone])
        out_mesh += e
        for q in polys:
            pe = bytearray(g[q:q + 0x30])
            for k in range(4):
                v, = struct.unpack('>i', pe[16 + 4 * k:20 + 4 * k])
                if v:
                    struct.pack_into('>i', pe, 16 + 4 * k, v + sh_mat)
            _p, _v, vaoff, nv, vs, _us = struct.unpack('>iiiHBB', pe[:16])
            if vs >> 4:
                assert vs >> 4 == 4, 'byte bone indices only'
                st = nud._vertex_add_stride(vs)
                a = _remap_bones(vadd[vaoff:vaoff + nv * st], nv, st, gmap)
                vadd[vaoff:vaoff + nv * st] = a.tobytes()
            out_poly += pe
    old_mats = bytes(g[G['mat_start']:G['poly_base']])
    first_new_poly = 0x30 + 0x30 * (G['nmesh'] + n_new_mesh) + 0x30 * len(G['polys'])
    mats_new_base = G['mat_start'] + sh_mat + len(old_mats)
    new_mesh, new_poly, new_mats = bytearray(), bytearray(), bytearray()
    names_at = {}
    for (name, o, polys), new_name in picks:
        e = bytearray(s[o:o + 0x30])
        strs += b'\0' * (-len(strs) % 16)
        struct.pack_into('>i', e, 32, len(strs))
        strs += new_name.encode() + b'\0'
        struct.pack_into('>i', e, 44, first_new_poly + len(new_poly))
        bone, = struct.unpack('>h', e[40:42])
        if bone >= 0:
            struct.pack_into('>h', e, 40, lmap[bone])
        new_mesh += e
        for q in polys:
            pe = bytearray(s[q:q + 0x30])
            poff, voff, vaoff, nv, vs, us = struct.unpack('>iiiHBB', pe[:16])
            nidx, = struct.unpack('>H', pe[32:34])
            idx += b'\0' * (-len(idx) % 16)
            struct.pack_into('>i', pe, 0, len(idx))
            idx += s[L['poly_base'] + poff:L['poly_base'] + poff + 2 * nidx]
            vtx += b'\0' * (-len(vtx) % 16)
            struct.pack_into('>i', pe, 4, len(vtx))
            vst = nud._vertex_stride(vs, us)
            vb = s[L['vert_base'] + voff:L['vert_base'] + voff + nv * vst]
            if vs >> 4 == 0:                    # positions in the vertex section (single-bound)
                vb = _scale_pos(np.frombuffer(vb, np.uint8).reshape(nv, vst).copy(), HIDE).tobytes()
            vtx += vb
            if vs >> 4:
                assert vs >> 4 == 4, 'byte bone indices only'
                st = nud._vertex_add_stride(vs)
                vadd += b'\0' * (-len(vadd) % 16)
                struct.pack_into('>i', pe, 8, len(vadd))
                ab = s[L['va_base'] + vaoff:L['va_base'] + vaoff + nv * st]
                vadd += _scale_pos(_remap_bones(ab, nv, st, lmap), HIDE).tobytes()
            for k in range(4):
                m, = struct.unpack('>i', pe[16 + 4 * k:20 + 4 * k])
                if not m:
                    continue
                mb = bytearray(s[m:m + L['mat_size'][m]])
                ntex, = struct.unpack('>H', mb[10:12])
                for slot in range(ntex):
                    h, = struct.unpack('>I', mb[0x20 + 0x18 * slot:0x24 + 0x18 * slot])
                    struct.pack_into('>I', mb, 0x20 + 0x18 * slot, TEX_MAP(h))
                o = 0x20 + 0x18 * ntex           # the properties' names: into Giga Mac's string table
                while True:
                    nxt, name_off, _x, cnt, _y = struct.unpack('>iiHHi', mb[o:o + 0x10])
                    if name_off or cnt & 0xFF:
                        a = L['str_base'] + name_off
                        pname = s[a:s.index(b'\0', a)]
                        if pname not in names_at:
                            strs += b'\0' * (-len(strs) % 16)
                            names_at[pname] = len(strs)
                            strs += pname + b'\0'
                        struct.pack_into('>i', mb, o + 4, names_at[pname])
                    if nxt == 0:
                        break
                    o += nxt
                struct.pack_into('>i', pe, 16 + 4 * k, mats_new_base + len(new_mats))
                new_mats += mb
            new_poly += pe
    idx += b'\0' * (-len(idx) % 16)
    vtx += b'\0' * (-len(vtx) % 16)
    vadd += b'\0' * (-len(vadd) % 16)
    head = bytes(out_mesh + new_mesh + out_poly + new_poly) + old_mats + bytes(new_mats)
    head += b'\0' * (-(0x30 + len(head)) % 16)
    out = bytearray(g[:0x30])
    struct.pack_into('>h', out, 0xA, G['nmesh'] + n_new_mesh)
    struct.pack_into('>h', out, 0xE, top_bone)
    struct.pack_into('>iiii', out, 0x10, len(head), len(idx), len(vtx), len(vadd))
    out += head + idx + vtx + vadd + strs
    struct.pack_into('>I', out, 4, len(out))
    return zlib.compress(bytes(out)) if packed else bytes(out)


def lm_textures(lm_nud, lm_nut):
    """[(new id, GX2 format, RGBA)] of the textures LM_MESHES use (the shared one left out)"""
    used = set()
    for m in nud.read(lm_nud):
        if m.name in dict(LM_MESHES):
            for p in m.polygons:
                for mt in p.materials:
                    used |= {t['hash'] for t in mt.textures}
    dn, texs = nut.load(lm_nut)
    out = []
    for t in texs:
        if t.tex_id in used and t.tex_id != SHARED_TEX:
            img = nut.decode(dn, t)
            fmt = t.fmt & 0x3F
            while img.shape[0] > TEX_MAX or img.shape[1] > TEX_MAX:   # box filter halving
                img = img.reshape(img.shape[0] // 2, 2, img.shape[1] // 2, 2, 4).astype(np.float64).mean((1, 3))
                img = np.clip(np.round(img), 0, 255).astype(np.uint8)
            assert fmt in (0x31, 0x33, 0x1A), hex(fmt)
            out.append((TEX_MAP(t.tex_id), fmt, img))
    assert {TEX_MAP(h) for h in used - {SHARED_TEX}} == {x[0] for x in out}, 'a texture is missing'
    return out


def build_model(gm_dir, lm_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(gm_dir):
        if f not in ('model.vbn', 'model.nud', 'model.nut', 'model.moi'):
            shutil.copyfile(os.path.join(gm_dir, f), os.path.join(out_dir, f))
    bones, binds, gmap, lmap = merged_skeleton(os.path.join(gm_dir, 'model.vbn'), os.path.join(lm_dir, 'model.vbn'))
    open(os.path.join(out_dir, 'model.vbn'), 'wb').write(vbn_bytes(bones, binds))
    data = merge_nud(open(os.path.join(gm_dir, 'model.nud'), 'rb').read(),
                     open(os.path.join(lm_dir, 'model.nud'), 'rb').read(), gmap, lmap, len(bones) - 1)
    open(os.path.join(out_dir, 'model.nud'), 'wb').write(data)
    import moi                                   # one table-1 entry per NUD mesh, as every vanilla model's
    n_gm = len(nud.read(os.path.join(gm_dir, 'model.nud')))
    added = [(m.name, i, m.bone) for i, m in enumerate(nud.read(os.path.join(out_dir, 'model.nud'))) if i >= n_gm]
    open(os.path.join(out_dir, 'model.moi'), 'wb').write(
        moi.add_meshes(open(os.path.join(gm_dir, 'model.moi'), 'rb').read(), added))
    texs = lm_textures(os.path.join(lm_dir, 'model.nud'), os.path.join(lm_dir, 'model.nut'))
    open(os.path.join(out_dir, 'model.nut'), 'wb').write(
        nut.append_ntwu(open(os.path.join(gm_dir, 'model.nut'), 'rb').read(), texs))
    print('model: %d bones, %d meshes appended, %d textures appended (%s)' % (
        len(bones), len(LM_MESHES), len(texs), ', '.join('0x%08X %dx%d' % (i, im.shape[1], im.shape[0])
                                                        for i, _f, im in texs)))


# ---------------------------------------------------------------- motions
def _qnorm(q):
    q = np.asarray(q, float)
    return q / np.linalg.norm(q)


def _slerp(a, b, t):
    a, b = _qnorm(a), _qnorm(b)
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        return _qnorm(a + t * (b - a))
    th = np.arccos(d)
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)


def _mix(x, y, t):
    """two local (pos, quat, scale) blended"""
    return (tuple(np.asarray(x[0]) * (1 - t) + np.asarray(y[0]) * t), tuple(_slerp(x[1], y[1], t)),
            tuple(np.asarray(x[2]) * (1 - t) + np.asarray(y[2]) * t))


def _euler_q(rx, ry, rz):
    """the vbn's euler bind rotation (rz ry rx, as nud_preview) as a quaternion"""
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    r = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    r = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ r
    r = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ r
    return omo.mat2q(r.tolist())


def bind_local(b):
    return tuple(b[0:3]), tuple(_euler_q(*b[3:6])), tuple(b[6:9])


class Source:
    """an animation sampled at fractional frames, a bone it lacks at the skeleton's bind"""
    def __init__(self, data, binds_by_hash):
        self.o = omo.Omo(data)
        self.bind = binds_by_hash
        self.hashes = [n[1] for n in self.o.nodes]

    def at(self, h, u):
        u = min(max(u, 0.0), self.o.frames - 1.0)
        f0 = int(np.floor(u))
        f1 = min(f0 + 1, self.o.frames - 1)
        a = self.o.sample(h, f0)
        if a is None:
            return bind_local(self.bind[h])
        b = self.o.sample(h, f1)
        return _mix(a, b, u - f0)


def timeline(f, n):
    """(entry frame or None, Final Smash frame, weight of the Final Smash, second Final Smash frame, its weight)"""
    if f <= JOG_END:
        return f, None, 0.0, None, 0.0
    if f < SWAP:
        u = FIN_START + (f - JOG_END) * FIN_RATE
        return f, u, ss((f - JOG_END) / float(BLEND_IN)), None, 0.0
    if f <= SETTLE:
        return None, FIN_SWAP + (f - SWAP), 1.0, None, 0.0
    t = (f - SETTLE) / float(n - 1 - SETTLE)
    return None, FIN_SETTLE + 2.0 * (f - SETTLE), 1.0, FIN_END, ss(t)


def pose_set(entry, final, h, f, n):
    e, u, w, u2, w2 = timeline(f, n)
    p = entry.at(h, e) if e is not None else None
    if u is not None:
        q = final.at(h, u)
        if u2 is not None:
            q = _mix(q, final.at(h, u2), w2)
        p = q if p is None else _mix(p, q, w)
    return p


def build_entry(gm_entry, lm_entry, lm_final, lmg_final, bones, binds, n, head_from):
    """one intro animation (n frames) on the merged skeleton"""
    gm_bind = {bones[i][3]: binds[i] for i in range(NORMAL)}
    lm_bind = {bones[0][3]: binds[NORMAL]}                     # Little Mac's own hashes -> his bind
    names = {b[0]: b[3] for b in bones}
    for i in range(1, NORMAL):
        lm_bind[names[bones[i][0]]] = binds[NORMAL + i]
    lm_bind[names['TransN']] = list(binds[NORMAL][:6]) + [1.0, 1.0, 1.0]
    GE, GF = Source(gm_entry, gm_bind), Source(lmg_final, gm_bind)
    LE, LF = Source(lm_entry, lm_bind), Source(lm_final, lm_bind)
    o = omo.Omo(head_from)
    o.nodes, o.frames = [], n
    hashes = [b[3] for b in bones[:NORMAL]]
    anim_g = [h for h in hashes if h in GE.hashes or h in GF.hashes]
    anim_l = [h for h in hashes if h in LE.hashes or h in LF.hashes]
    trans, rot = names['TransN'], names['RotN']
    vis_lm = [1.0 if f < SWAP else HIDE for f in range(n)]
    for h in anim_g:
        pos, rq, sc = [], [], []
        for f in range(n):
            if h == trans:
                v = pose_set(LE, LF, h, f, n) if f < SWAP else pose_set(GE, GF, h, f, n)
            else:
                v = pose_set(GE, GF, h, f, n)
            s = np.asarray(v[2])
            if h == rot:
                s = s * (HIDE if f < SWAP else 1.0)
            pos.append(tuple(v[0]))
            rq.append(tuple(_qnorm(v[1])))
            sc.append(tuple(s))
        omo.set_node(o, h, pos, rq, sc)
    lm_names = {b[3]: b[0] for b in bones[:NORMAL]}
    omo.set_node(o, lm_hash('TransN'), [(0.0, 0.0, 0.0)] * n, [(0.0, 0.0, 0.0, 1.0)] * n, [(v, v, v) for v in vis_lm])
    for h in anim_l:
        if h == trans:
            continue
        pos, rq, sc = [], [], []
        for f in range(n):
            v = pose_set(LE, LF, h, f, n)
            pos.append(tuple(v[0]))
            rq.append(tuple(_qnorm(v[1])))
            sc.append(tuple(v[2]))
        omo.set_node(o, lm_hash(lm_names[h]), pos, rq, sc)
    return o.encode()


def build_motions(gm_pac, lm_entry_pac, lm_body_pac, lmg_body_pac, merged_vbn, out):
    _c, bones, binds = vbn_full(merged_vbn)
    assert len(bones) == 93 and bones[NORMAL][0] == 'LmTransN', 'not the merged skeleton'
    G = omo.pac_read(gm_pac)
    LE = dict(omo.pac_read(lm_entry_pac))
    lm_final = dict(omo.pac_read(lm_body_pac))[LM_FINAL]
    lmg_final = dict(omo.pac_read(lmg_body_pac))[LMG_FINAL]
    gd = dict(G)
    new = {}
    for side, name in ENTRY.items():
        n = omo.Omo(gd[name]).frames
        new[name] = build_entry(gd[name], LE[name], lm_final, lmg_final, bones, binds, n, gd[name])
        print('%s: %d frames, %d nodes' % (name, n, len(omo.Omo(new[name]).nodes)))
    omo.pac_write(out, [(k, new.get(k, v)) for k, v in G])


# ---------------------------------------------------------------- scripts
def C(name, *params):
    ident = [k for k, v in acmd.INFO.items() if v['name'] == name]
    assert len(ident) == 1, name
    return acmd.Command(ident[0], list(params))


def flash_offset(lm_body_pac, lm_vbn):
    """(y, z) of Little Mac's WaistN at his Final Smash's frame 46, in TransN's space"""
    o = omo.Omo(dict(omo.pac_read(lm_body_pac))[LM_FINAL])
    import nud_preview
    bones, bind = nud_preview.vbn_bind(lm_vbn)
    w = world_with_bind(o, bones, bind, 46)
    i = [b[0] for b in bones].index('WaistN')
    m = np.linalg.inv(w[0]) @ w[i]
    return round(float(m[1, 3]), 1), round(float(m[2, 3]), 1)


def entry_effect(y, z):
    f = lambda n: C('FRAME', float(n))  # noqa: E731
    out = [f(JOG_END),
           C('Graphic_Effect', 0x1000009, 0, 4.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.35, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0),
           f(FLASH),
           C('External_Graphic_Effect2', 0x3290014, 0, 0.0, y, z, 0.0, 0.0, 0.0, 1.0, 1),
           f(SWAP + 2),
           C('External_Graphic_Effect2', 0x3290004, 0x19, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.5, 1),
           f(SWAP + 3),
           C('External_Graphic_Effect2', 0x3290004, 0x18, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.5, 1),
           f(SWAP + 4),
           C('External_Graphic_Effect2', 0x3290017, 0xC, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1),
           f(SWAP + 57 - FIN_SWAP),
           C('Graphic_Effect3', 0x100000A, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0),
           f(SETTLE + 6),
           C('Terminate_Graphic_Effect', 0x3290004, 0, 0)]
    return out


def entry_sound(v3):
    """v3's jog sounds (its first branch; both play the same ones before JOG_END, and the stop at 39 moves to
    JOG_END), after the two Final Smash sounds at SOUND"""
    out = [C('FRAME', float(SOUND)), C('PLAY_SE_REMAIN', SE_TRANSFORM), C('PLAY_SE_REMAIN', SE_YELL)]
    frames = []
    for c in v3:
        if c.name == 'Else':
            break
        if c.name == 'FRAME':
            frames.append([c.params[0], []])
        elif c.name in ('Sound_Effect', 'Sound_Effect2') and frames:
            frames[-1][1].append(c)
    for fr, cmds in frames:
        fr = JOG_END if fr == 39 else fr
        if SOUND < fr <= JOG_END and cmds:
            out += [C('FRAME', float(fr))] + [acmd.Command(c.ident, list(c.params)) for c in cmds]
    return out


def build_scripts(in_dir, out_dir, lm_body_pac, lm_vbn):
    os.makedirs(out_dir, exist_ok=True)
    y, z = flash_offset(lm_body_pac, lm_vbn)
    eff = acmd.ACMDFile.load(os.path.join(in_dir, 'effect.bin'))
    snd = acmd.ACMDFile.load(os.path.join(in_dir, 'sound.bin'))
    v3 = snd.scripts[acmd.crc('entryr')]
    sounds = entry_sound(v3)
    for name in ('entryr', 'entryl'):
        eff.scripts[acmd.crc(name)] = entry_effect(y, z) + [acmd.Command(acmd.END)]
        snd.scripts[acmd.crc(name)] = [acmd.Command(c.ident, list(c.params)) for c in sounds] + [acmd.Command(acmd.END)]
    eff.save(os.path.join(out_dir, 'effect.bin'))
    snd.save(os.path.join(out_dir, 'sound.bin'))
    print('scripts: flash at frame %d, bone 0 + (0, %.1f, %.1f); swap at %d; sounds from %d' % (FLASH, y, z, SWAP,
                                                                                               SOUND))


# ---------------------------------------------------------------- sound
def build_sound(gm_bank, lm_common, out):
    import minecraft_sound as ms
    gd = open(gm_bank, 'rb').read()
    ld = open(lm_common, 'rb').read()
    secs, tones = ms.tones_of(gd)
    lsecs, ltones = ms.tones_of(ld)
    lpack = dict(lsecs)[b'PACK']
    by_name = {}
    for e in ltones:
        try:
            _h, name, rest = ms.parse_entry(e)
            by_name[name] = rest
        except (IndexError, AssertionError):
            pass
    pack = bytearray(dict(secs)[b'PACK'])
    new_tones = list(tones)
    for label, src in sorted(TONE_OF.items()):
        ti = GM_TONE_INDEX[label]
        head, name, rest = ms.parse_entry(tones[ti])
        srest = by_name[src]
        off, size = struct.unpack('<II', srest[4:12])
        vol, = struct.unpack('<f', srest[12:16])
        b = lpack[off:off + size]
        assert b[:4] == b'IDSP'
        pack += b'\0' * (-len(pack) % 0x20)
        at = len(pack)
        pack += b
        rate, ch, n = ms.idsp_info(b)
        new_tones[ti] = bytes(ms.entry(head, src.replace('Littlemac', 'Gigamac_Intro'),
                                       ms.set_data(rest, at, size, rate, ch, n, False, vol)))
        print('label 0x%02X (tone %d, was %s): %s, %d samples at %d Hz, volume %g' % (label, ti, name, src, n, rate, vol))
    pack += b'\0' * (-len(pack) % 0x20)
    table, body = b'', b''
    first = 4 + 8 * len(new_tones)
    for e in new_tones:
        table += struct.pack('<II', first + len(body), len(e))
        body += e
    tone = struct.pack('<I', len(new_tones)) + table + body
    for s in secs:
        if s[0] == b'TONE':
            s[1] = tone
        elif s[0] == b'PACK':
            s[1] = bytes(pack)
    toc = b''.join(struct.pack('<4sI', nm, len(b)) for nm, b in secs)
    o = b'BANKTOC ' + struct.pack('<II', 4 + len(toc), len(secs)) + toc
    o += b''.join(nm + struct.pack('<I', len(b)) + b for nm, b in secs)
    open(out, 'wb').write(b'NUS3' + struct.pack('<I', len(o)) + o)


# ---------------------------------------------------------------- posing / render
def world_with_bind(o, bones, bind, fr):
    """world matrices (numpy) of every bone at frame fr; a bone the animation lacks at its bind local"""
    out = []
    for i, (name, par, h) in enumerate(bones):
        s = o.sample(h, fr) if o is not None else None
        if s:
            local = np.array(omo.trs(*s))
        else:
            local = np.linalg.inv(bind[par]) @ bind[i] if 0 <= par < len(bones) else bind[i]
        out.append(out[par] @ local if 0 <= par < len(bones) else local)
    return out


def posed(items, bones, bind, o, fr):
    w = world_with_bind(o, bones, bind, fr)
    skin = [w[i] @ np.linalg.inv(bind[i]) for i in range(len(bones))]
    out = []
    for it in items:
        P = np.c_[it['pos'], np.ones(len(it['pos']))]
        Nn = np.c_[it['nrm'], np.zeros(len(it['pos']))]
        pos = np.zeros((len(P), 3))
        nrm = np.zeros((len(P), 3))
        for j in range(it['bi'].shape[1]):
            for b in np.unique(it['bi'][:, j]):
                sel = it['bi'][:, j] == b
                pos[sel] += it['bw'][sel, j:j + 1] * (skin[b] @ P[sel].T).T[:, :3]
                nrm[sel] += it['bw'][sel, j:j + 1] * (skin[b] @ Nn[sel].T).T[:, :3]
        t = np.maximum(it['bw'].sum(1), 1e-6)[:, None]
        out.append(dict(it, pos=pos / t, nrm=nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)))
    return out


def render(model_dir, pac, side, out, frames=None, size=240, cols=8):
    import nud_preview as NP
    from PIL import Image, ImageDraw
    items, bones, bind = NP.load(model_dir)
    o = omo.Omo(dict(omo.pac_read(pac))[ENTRY[side]])
    frames = [f for f in (frames or FRAMES_SHOWN) if f < o.frames]
    tiles = []
    for f in frames:
        ps = posed(items, bones, bind, o, f)
        img = NP.draw(ps, size, (0.0, 14.0, 44.0), 90 if side == 'R' else -90, floor=(0.0, -30, 30))
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im)
        tag = 'Little Mac' if f < SWAP else 'Giga Mac'
        d.text((4, 3), 'Entry%s %d  %s%s' % (side, f, tag, '  (flash)' if f == FLASH else ''), fill=(235, 235, 235))
        tiles.append(im)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * size, rows * size))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * size, (i // cols) * size))
    sheet.save(out)
    print('wrote', out)


# ---------------------------------------------------------------- check
FAILS = []


def ok(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def check(model_dir, pac, animcmd_dir, se_bank, lm_common, body_main=None):
    import nud_preview as NP
    counts, vb, vbind = vbn_full(os.path.join(model_dir, 'model.vbn'))
    ok('vbn: 93 bones, counts 80 / 0 / 13 / 0', len(vb) == 93 and counts == (80, 0, 13, 0), str(counts))
    ok('vbn: LmTransN under TransN, bind scale %g' % HIDE, vb[NORMAL][0] == 'LmTransN' and vb[NORMAL][2] == 0
       and vbind[NORMAL][6:9] == [np.float32(HIDE)] * 3 or abs(vbind[NORMAL][6] - HIDE) < 1e-7)
    ok('vbn: every copy under a copy, every helper under a Giga Mac bone',
       all(NORMAL <= vb[i][2] < 2 * NORMAL for i in range(NORMAL + 1, 2 * NORMAL))
       and all(vb[i][2] < NORMAL or vb[i][2] >= 2 * NORMAL for i in range(2 * NORMAL, len(vb))))
    ok('vbn: hashes unique', len({b[3] for b in vb}) == len(vb))
    meshes = nud.read(os.path.join(model_dir, 'model.nud'))
    data = open(os.path.join(model_dir, 'model.nud'), 'rb').read()
    lm_names = {n for _s, n in LM_MESHES}
    bad = []
    for m in meshes:
        lm = m.name in lm_names
        for p in m.polygons:
            if p.pos is None:
                st = nud._vertex_add_stride(p.vert_size)
                a = np.frombuffer(data, np.uint8, p.nv * st, p.vaoff).reshape(p.nv, st)
                bi, bw = a[:, st - 8:st - 4], a[:, st - 4:]
                used = set(bi[bw > 0].tolist())
            else:
                used = {m.bone}
            want = (lambda b: NORMAL <= b < 2 * NORMAL) if lm else (lambda b: b < NORMAL or b >= 2 * NORMAL)
            if not all(want(b) for b in used):
                bad.append(m.name)
    ok('nud: Little Mac\'s %d meshes weighted to the copies only, Giga Mac\'s never' % len(lm_names),
       not bad and lm_names <= {m.name for m in meshes}, str(sorted(set(bad))))
    import moi
    m1 = moi.read(open(os.path.join(model_dir, 'model.moi'), 'rb').read())['t1']
    ok('moi: one entry per NUD mesh (%d)' % len(meshes), [e['index'] for e in m1] == list(range(len(meshes))))
    dn, texs = nut.load(os.path.join(model_dir, 'model.nut'))
    ids = {t.tex_id for t in texs} | {SHARED_TEX}
    miss = {hex(t['hash']) for m in meshes for p in m.polygons for mt in p.materials for t in mt.textures} - \
        {hex(i) for i in ids}
    ok('nut: every material texture present', not miss, str(sorted(miss)))
    items, bones, bind = NP.load(model_dir)
    lm_items = [i for i, it in enumerate(items) if it['name'] in lm_names]
    P = omo.pac_read(pac)
    for side, name in ENTRY.items():
        o = omo.Omo(dict(P)[name])
        ok('Entry%s: %d frames (as v3\'s)' % (side, o.frames), o.frames == (120 if side == 'R' else 121))
        heights = []
        for f in (0, JOG_END, FLASH, SWAP - 1, SWAP, SETTLE, o.frames - 1):
            ps = posed(items, bones, bind, o, f)
            lm_h = max(np.ptp(ps[i]['pos'][:, 1]) for i in lm_items)
            gm_h = max(np.ptp(ps[i]['pos'][:, 1]) for i in range(len(items)) if i not in lm_items)
            heights.append((f, round(lm_h, 2), round(gm_h, 2)))
            lm_shown = f < SWAP
            ok('Entry%s frame %3d: %s shown (Little Mac %.2f units tall, Giga Mac %.2f)' % (
                side, f, 'Little Mac' if lm_shown else 'Giga Mac', lm_h, gm_h),
                (lm_h > 5 and gm_h < 0.1) if lm_shown else (gm_h > 10 and lm_h < 0.1))
        ps = posed(items, bones, bind, None, 0)
        lm_h = max(np.ptp(ps[i]['pos'][:, 1]) for i in lm_items)
        ok('bind pose / animations without the copies: Little Mac %.3f units (hidden)' % lm_h, lm_h < 0.05)
    if body_main:
        B = dict(omo.pac_read(body_main))
        for name in BODY_SHOWN:
            ps = posed(items, bones, bind, omo.Omo(B[name]), 0)
            lm_h = max(np.ptp(ps[i]['pos'][:, 1]) for i in lm_items)
            gm_h = max(np.ptp(ps[i]['pos'][:, 1]) for i in range(len(items)) if i not in lm_items)
            ok('%s (no copies animated): Giga Mac %.2f units tall, Little Mac %.3f (hidden)' % (name, gm_h, lm_h),
               gm_h > 10 and lm_h < 0.05)
    eff = acmd.ACMDFile.load(os.path.join(animcmd_dir, 'effect.bin'))
    snd = acmd.ACMDFile.load(os.path.join(animcmd_dir, 'sound.bin'))
    for name in ('entryr', 'entryl'):
        e = eff.scripts[acmd.crc(name)]
        got = [(c.name, c.params[0]) for c in e if c.params and c.name != 'FRAME']
        ok('effect %s: the flash, the auras, the dust' % name,
           ('External_Graphic_Effect2', 0x3290014) in got and ('External_Graphic_Effect2', 0x3290004) in got
           and ('External_Graphic_Effect2', 0x3290017) in got and ('Graphic_Effect3', 0x100000A) in got)
        s = [(c.name, c.params[0]) for c in snd.scripts[acmd.crc(name)] if c.params]
        ok('sound %s: 0x%08X and 0x%08X' % (name, SE_TRANSFORM, SE_YELL),
           ('PLAY_SE_REMAIN', SE_TRANSFORM) in s and ('PLAY_SE_REMAIN', SE_YELL) in s)
    import minecraft_sound as ms
    _s, gt = ms.tones_of(open(se_bank, 'rb').read())
    ls, lt = ms.tones_of(open(lm_common, 'rb').read())
    gs = _s
    lp, gp = dict(ls)[b'PACK'], dict(gs)[b'PACK']
    src = {}
    for e in lt:
        try:
            _h, n, r = ms.parse_entry(e)
            o_, z = struct.unpack('<II', r[4:12])
            src[n] = lp[o_:o_ + z]
        except (IndexError, AssertionError):
            pass
    for label, name in TONE_OF.items():
        _h, n, r = ms.parse_entry(gt[GM_TONE_INDEX[label]])
        o_, z = struct.unpack('<II', r[4:12])
        ok('se bank label 0x%02X plays %s' % (label, name), gp[o_:o_ + z] == src[name], n)
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'model' and len(a) == 4:
        build_model(a[1], a[2], a[3])
    elif a[0] == 'motions' and len(a) == 7:
        build_motions(*a[1:])
    elif a[0] == 'scripts' and len(a) == 5:
        build_scripts(a[1], a[2], a[3], a[4])
    elif a[0] == 'sound' and len(a) == 4:
        build_sound(a[1], a[2], a[3])
    elif a[0] == 'check' and len(a) in (6, 7):
        return check(*a[1:])
    elif a[0] == 'render' and len(a) in (4, 5):
        render(a[1], a[2], a[4] if len(a) == 5 else 'R', a[3])
    else:
        sys.exit(__doc__)
    return 0


if __name__ == '__main__':
    sys.exit(main())
