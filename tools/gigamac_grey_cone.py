#!/usr/bin/env python3
"""Giga Mac's own effect bank (v28.5): a neutral grey copy of the common hit shockwave cone for the down special's pull.

  python3 tools/gigamac_grey_cone.py COMMON_BASE OUT_DIR [--check]

COMMON_BASE: the common bank without its extension (.../effect/common/common.010d0000: its .efc, .ptcl and model/).
OUT_DIR gets, as the package installs them under fighter/gigamac/effect/gigamac/:
  gigamac.010d0000.efc    one entry (index 0: effect id 0x3490000): emitter set 1, model 1, flags as common's
  gigamac.010d0000.ptcl   one emitter set, PtcGigamacShockWaveGrey: common set 128 (PtcCommonHitNormalShockWave, its
                          three spark emitters) with every colour key grey
  model/EffGigamacShockWaveGrey/   common's EffCommonHitNormalShockWave with every NU_effColorGain grey

Why his own bank (fighters/gigamac/README.md "GigaMac v28.5"): kind 0x49 already registers bank 0x349 from
fighter/gigamac/effect/gigamac/ natively (docs/kind-expansion.md, tools/base_effects_cave.py: the own folder, then the
base's, Little Mac's 0x329); v3 - v28.4 shipped no folder there. A copy there leaves common 0x1000001 (Little Mac's and
everyone's hit shockwave) untouched, with no executable change.

The grey: the cone's own colours are its materials' NU_effColorGain (model.mta, per frame, and the NUD's static value:
impact2 yellow 1.58 / 1.4 / 0.59, impact1 violet 1.09 / 0.82 / 1.6, wind1 1.2 going lavender) and its sparks' colour
keys (white with a cyan / blue second colour: v28.3's "blue marks"). Its textures (BC3, 0x15000016 / 17: grey, the
largest channel spread 7 of 255) and vertex colours (127 / 134 grey) are neutral already, so they are kept byte for
byte (same ids and images as common's: no clash). Each colour becomes its Rec. 601 luminance (0.299 R + 0.587 G +
0.114 B) on R, G and B, alpha kept: the same brightness, no hue. The MSC's call colour (150 / 150 / 150) then darkens
it evenly to a grey.
"""
import argparse
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import efc as E  # noqa: E402
import ptcl as P  # noqa: E402

SRC_ENTRY = 1                       # common 0x1000001
SET_NAME = 'PtcGigamacShockWaveGrey'
MODEL = 'EffGigamacShockWaveGrey'
BANK = 'gigamac.010d0000'
EFFECT_ID = 0x3490000               # bank 0x300 + kind 0x49, entry 0
LUMA = (0.299, 0.587, 0.114)
GAIN = 'NU_effColorGain'


def grey(rgb):
    return sum(w * c for w, c in zip(LUMA, rgb[:3]))


def grey_rgba(v):
    g = grey(v)
    return [g, g, g] + list(v[3:])


def mta_gain_slots(d):
    """[(offset, value count, frame count)] of every NU_effColorGain track's float data in a model.mta (the layout
    tools/mta.py reads)"""
    out = []
    _unk, _frames, _s, _e, _rate, mc, mo = struct.unpack('>7I', d[4:32])
    for i in range(mc):
        e = struct.unpack('>I', d[mo + 4 * i:mo + 4 * i + 4])[0]
        _no, _mh, pc, pp = struct.unpack('>IIII', d[e:e + 16])
        for k in range(pc):
            q = struct.unpack('>I', d[pp + 4 * k:pp + 4 * k + 4])[0]
            pn, _u1, count, fc, _u2, _typ, do = struct.unpack('>IIIIHHI', d[q:q + 24])
            if d[pn:d.index(b'\0', pn)] == GAIN.encode():
                out.append((do, count, fc))
    return out


def grey_mta(d):
    d = bytearray(d)
    for do, count, fc in mta_gain_slots(d):
        assert count == 4, count
        for j in range(fc):
            o = do + 16 * j
            struct.pack_into('>4f', d, o, *grey_rgba(struct.unpack_from('>4f', d, o)))
    return bytes(d)


def grey_nud(path):
    """the NUD's static NU_effColorGain values made grey in place (each value's 16 bytes found exactly once)"""
    import nud
    d = bytearray(open(path, 'rb').read())
    for m in nud.read(path):
        for pg in m.polygons:
            for mat in pg.materials:
                for name, v in mat.props:
                    if name != GAIN:
                        continue
                    raw = struct.pack('>4f', *v)
                    assert d.count(raw) == 1, (name, v)
                    o = d.index(raw)
                    d[o:o + 16] = struct.pack('>4f', *grey_rgba(v))
    return bytes(d)


def grey_keys(p, em):
    for track in (0, 1):
        keys = p.color_keys(em, track)
        p.set_color_keys(em, track, [tuple(grey_rgba(k)) for k in keys])


def build_ptcl(common_ptcl, src_set):
    """common's .ptcl reduced to the one set: its emitters, their shaders, textures and shader parameters; no key
    animations (the three use none) and an empty primitive table (they use none: vanilla's 12-byte form)"""
    p = P.Ptcl(common_ptcl)
    s = p.sets[src_set]
    for x in s['emitters']:
        em = x['data']
        assert P.be32(em, 0x2D0) == 0 and struct.unpack_from('>i', em, 0x2DC)[0] == -1 and not p.has_child(em)
    sparam = bytearray()
    for x in s['emitters']:
        em = x['data']
        size, pos = P.be32(em, 0x2EC), P.be32(em, 0x2F0)
        at = P.align(len(sparam), 4)
        sparam += bytes(at - len(sparam)) + p.sparam[pos:pos + size]
        struct.pack_into('>I', em, 0x2F0, at if size else 0)
        struct.pack_into('>II', em, 0x2CC, 0, 0)
        grey_keys(p, em)
    s['name_pos'] = p.add_name(SET_NAME)
    p.file_name_pos = p.add_name('gigamac')         # (vanilla banks name their fighter; cementoss's 'mario' works too)
    s['rt'] = (0, 0)
    p.sets = [s]
    p.keyanim = bytearray()
    p.prim = bytearray(struct.pack('>3I', 0, 12, 12))
    p.sparam = sparam
    p.eof_short = 0 if sparam else -4
    p.tail = b''
    p.dirty_layout = True
    p.drop_unused_shaders(0)
    p.drop_unused_textures()
    errs = p.validate()
    assert not errs, errs
    return p.build()


def build(common_base, out):
    common_efc = E.Efc(open(common_base + '.efc', 'rb').read())
    flags, src_set, src_model, _mf, _mc = common_efc.entries[SRC_ENTRY]
    model_src = os.path.join(os.path.dirname(common_base), 'model', common_efc.models[src_model - 1])
    os.makedirs(out, exist_ok=True)
    data = build_ptcl(open(common_base + '.ptcl', 'rb').read(), src_set - 1)
    open(os.path.join(out, BANK + '.ptcl'), 'wb').write(data)
    f = E.Efc(b'EFCF' + struct.pack('>HHHHHH', 0, 7, 0, 0, 0, 0))
    assert f.add(1, model=MODEL, flags=flags) == EFFECT_ID & 0xFFFF
    open(os.path.join(out, BANK + '.efc'), 'wb').write(f.build())
    md = os.path.join(out, 'model', MODEL)
    if os.path.isdir(md):
        shutil.rmtree(md)
    os.makedirs(md)
    for fn in sorted(os.listdir(model_src)):
        shutil.copyfile(os.path.join(model_src, fn), os.path.join(md, fn))
    open(os.path.join(md, 'model.mta'), 'wb').write(grey_mta(open(os.path.join(model_src, 'model.mta'), 'rb').read()))
    open(os.path.join(md, 'model.nud'), 'wb').write(grey_nud(os.path.join(model_src, 'model.nud')))
    return out


def check(out):
    """the bank as written: one entry, its set's colour keys and the model's gains grey (R = G = B)"""
    import mta
    import nud
    f = E.Efc(open(os.path.join(out, BANK + '.efc'), 'rb').read())
    p = P.Ptcl(open(os.path.join(out, BANK + '.ptcl'), 'rb').read())
    md = os.path.join(out, 'model', MODEL)
    bad = []
    if f.entries != [[f.entries[0][0], 1, 1, 0, 0]] or f.models != [MODEL]:
        bad.append('efc %s %s' % (f.entries, f.models))
    if len(p.sets) != 1 or p.set_name(0) != SET_NAME or p.validate():
        bad.append('ptcl sets / validate')
    for x in p.sets[0]['emitters']:
        for t in (0, 1):
            for k in p.color_keys(x['data'], t):
                if max(k[:3]) - min(k[:3]) > 1e-5:
                    bad.append('key %s' % (k,))
    for mm in mta.read(open(os.path.join(md, 'model.mta'), 'rb').read())['mats']:
        for pr in mm['props']:
            for v in pr['values']:
                if pr['name'] == GAIN and max(v[:3]) - min(v[:3]) > 1e-5:
                    bad.append('mta %s %s' % (mm['name'], v))
    for m in nud.read(os.path.join(md, 'model.nud')):
        for pg in m.polygons:
            for mat in pg.materials:
                for name, v in mat.props:
                    if name == GAIN and max(v[:3]) - min(v[:3]) > 1e-5:
                        bad.append('nud %s' % (v,))
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('common_base')
    ap.add_argument('out')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    build(a.common_base, a.out)
    bad = check(a.out)
    for fn in sorted(os.listdir(a.out)):
        print(fn)
    print('grey check: %s' % ('ok' if not bad else '; '.join(bad[:6])))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
