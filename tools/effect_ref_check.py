#!/usr/bin/env python3
"""Check that every fighter effect an install's ACMD names resolves in the bank the game loads for it.

  python3 tools/effect_ref_check.py FIGHTER [FIGHTER ...] --install DIR [DIR ...] [--vanilla DIR]
      [--kind KK=NAME ...] [--ids ID ...]

DIR: a data/ root (holding fighter/...), as the user has it: the base install first, then each package in the order
it was installed (a later one's file wins). --vanilla DIR: the fighters' vanilla files (data/ root) under them all.
--kind KK=NAME: a fighter kind the install adds (past Smash 4's list), its bank under fighter/NAME/effect/NAME (Yuya:
--kind 0x4A=yuya). --ids ID ...: effect ids checked as well (those only the MSC calls: Yuya's Stand flashes and aura).
Every effect.bin of each FIGHTER (fighter/NAME/script/animcmd/body and every weapon/*) is read; each effect command's
id 0x3KKnnnn (a fighter bank: kind KK) is looked up in fighter/<KK's name>/effect/<KK's name>/<name>.010d0000.efc /
.ptcl, the bank the game loads for kind KK: a kind's bank sits under its own name (Mega Lucario's effects are
Lucario's bank 0x31E: fighter/lucario/effect/lucario, not fighter/lucariom).

  ERROR R1 bank-missing    the kind's efc / ptcl is in none of the dirs (e.g. shipped under another fighter's folder)
  ERROR R2 id-past-efc     entry nnnn past the efc's entries
  ERROR R3 set-past-ptcl   the entry's emitter set past the ptcl's sets
  ERROR R4 model-missing   the entry's model folder (effect/<name>/model/<model>/model.nud) in none of the dirs
  WARN  R5 empty-entry     the entry has neither a set nor a model (draws nothing)
  WARN  R6 stray-bank      an efc / ptcl of this kind's bank under a folder the game doesn't load it from
                           (fighter/<other>/effect/<name>: shipped to the wrong path)
The materials of every model an effect names (v1.3 of Lucario's Spirit Bomb: its sphere drew black):
  ERROR R7 tex-missing     a material's texture id is neither in the model's own model.nut nor one of the game's
                           shared ids (GLOBAL_TEX: every vanilla effect model's other textures, 216 uses of 2 ids)
  ERROR R8 blend-unknown   the material's src / dst blend is none vanilla effect models use (KNOWN_BLENDS)
  WARN  R9 flags-unknown   its flags are none vanilla effect models use (KNOWN_FLAGS: 19 values, 471 materials)
  ERROR R10 black          a normal-blend material (dst 0 / 1) whose NU_effColorGain RGB is 0 (< 0.02) at every
                           frame (its model.mta's, else its own): it draws black (an additive one draws nothing);
                           WARN when black on half its frames or more
  ERROR R11 tex-id-clash   one texture id in two model.nut files of the bank's models with different images
                           (size / format / data): the game keeps one, so a model draws another's texture
The shapes (v1.4 of Lucario's Spirit Bomb: Super Spirit Bomb, an open XV2 dome squashed by its bones' scale, read
in game as a flat disc; its regular ball the same):
  ERROR R12 squashed       a mesh drawn flattened by its bones' scale (its thinnest / widest extent under 60% of its
                           own, on half model.omo's frames or more), in a model with no _BILLBOARD bone: a ball from
                           the side is an ellipse, a flat one a disc
  WARN  R13 flat-mesh      a mesh flat in its own space (< 10%) in a model with no _BILLBOARD bone: edge-on from some
                           angles (right for a ring on the ground, a disc where a ball was meant); also a mesh of two
                           or more separate pieces each flat (crossed cards: Yuya's foot flames), not an R15 dome
  ERROR R15 open-dome      a mesh with an open rim as wide as itself (>= 90%: a dome / bowl, XV2's ball halves, the
                           whole mesh on one side of its rim) in a model with no _BILLBOARD bone: from its open side
                           or edge-on it reads as a disc
                           R12 / R15 are ERRORs only for a model the install adds (--vanilla: not in the vanilla bank);
                           vanilla models do both on purpose (Zero Suit Samus's down smash crowns, up tilt arcs): WARN,
                           as R12 on under half the frames and R15 for a rim 50 - 90% of the width
The emitters (with --vanilla: the sets an install adds):
  WARN  R14 sub-blend      an added set's emitter with subtractive blend (ptcl +0x324 2): it darkens the screen by
                           its colour (a light colour draws its complement: the purple shell behind Spirit Bomb v1.3,
                           XV2's subtract converted as is). Vanilla banks keep it for small dark accents (Lucario's 3
                           of 146 emitters)
Exits 1 on an ERROR. Lucario's Spirit Bomb v1.2 (fighters/lucario/README.md) added it: the effects the balls named
were checked against the bank by hand only.
"""
import argparse
import glob
import hashlib
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import efc as E  # noqa: E402
import ptcl as P  # noqa: E402
from fighter_param import KINDS  # noqa: E402

EFFECT_CMDS = ('External_Graphic', 'Graphic_Effect', 'EFFECT', 'Terminate_Graphic', 'LAST_EFFECT')
# the vanilla effect models' materials (effect/common, Lucario's, Mario's, Corrin's, Zero Suit Samus's, Byleth's base's:
# 471 materials): their blends, flags and the texture ids they take from outside their own model.nut
KNOWN_BLENDS = {(0, 0), (5, 1), (5, 2), (5, 3), (5, 130)}
KNOWN_FLAGS = {0xB0201000, 0x96011069, 0xB0201100, 0x9801106B, 0xB0271100, 0xB0241100, 0xB0241000, 0xA2001101,
               0xD6090069, 0xB0231000, 0x92001001, 0xB0251100, 0xA2001001, 0xB0261100, 0xD2C01101, 0xB0211000,
               0xB0200100, 0x92C01101, 0xB0209300}
GLOBAL_TEX = {0x10080000, 0x10101000}
BLACK = 0.02


class Overlay:
    def __init__(self, dirs):
        self.dirs = dirs

    def find(self, rel):
        for d in reversed(self.dirs):
            p = os.path.join(d, rel)
            if os.path.exists(p):
                return p
        return None

    def glob(self, pattern):
        out = {}
        for d in self.dirs:
            for p in glob.glob(os.path.join(d, pattern), recursive=True):
                out[os.path.relpath(p, d)] = p
        return out


def effect_ids(path):
    """{id: {script hash, ...}} of the effect commands in an ACMD effect.bin"""
    out = {}
    for h, cmds in acmd.ACMDFile.load(path).scripts.items():
        for c in cmds:
            if c.name.startswith(EFFECT_CMDS) and c.params and isinstance(c.params[0], int):
                g = c.params[0]
                if g >> 24 == 3:
                    out.setdefault(g, set()).add(h)
    return out


def check(fighters, dirs, rep, vanilla=None, kinds=None, ids=()):
    names = dict(enumerate(KINDS))
    names.update(kinds or {})
    ov = Overlay(dirs)
    banks = {}
    used = {}
    for g in ids:
        used.setdefault(g, set()).add(('(--ids)', 0))
    models = {}
    for f in fighters:
        for rel, p in sorted(ov.glob('fighter/%s/script/animcmd/**/effect.bin' % f).items()):
            for g, hs in effect_ids(ov.find(rel)).items():
                used.setdefault(g, set()).update((rel, h) for h in hs)
    for g in sorted(used):
        kind, n = (g >> 16) & 0xFF, g & 0xFFFF
        if kind not in names:
            rep('ERROR', 'R1 bank-missing', 'effect 0x%07X: no fighter kind 0x%X (a kind the install adds: --kind)' % (
                g, kind))
            continue
        name = names[kind]
        if kind not in banks:
            base = 'fighter/%s/effect/%s/%s.010d0000' % (name, name, name)
            e, p = ov.find(base + '.efc'), ov.find(base + '.ptcl')
            banks[kind] = (E.Efc(open(e, 'rb').read()) if e else None, P.Ptcl(open(p, 'rb').read()) if p else None)
            if not (e and p):
                rep('ERROR', 'R1 bank-missing', '%s: kind 0x%X\'s bank, its %s in none of the dirs' % (
                    base, kind, ' and '.join(x for x, f in (('.efc', e), ('.ptcl', p)) if not f)))
            for rel in sorted(ov.glob('fighter/*/effect/%s/%s.010d0000.*' % (name, name))):
                if not rel.startswith('fighter/%s/' % name):
                    rep('WARN', 'R6 stray-bank', '%s: the game loads kind 0x%X\'s bank from fighter/%s/effect/%s' % (
                        rel, kind, name, name))
        ef, pt = banks[kind]
        where = sorted(used[g])[0]
        at = '%s %08X%s' % (where[0], where[1], ' (+%d)' % (len(used[g]) - 1) if len(used[g]) > 1 else '')
        if ef is None:
            continue
        if n >= len(ef.entries):
            rep('ERROR', 'R2 id-past-efc', 'effect 0x%07X: entry %d past the efc\'s %d (%s)' % (g, n, len(ef.entries),
                                                                                             at))
            continue
        _flags, s, m, _mf, _mc = ef.entries[n]
        if s and pt is not None and s > len(pt.sets):
            rep('ERROR', 'R3 set-past-ptcl', 'effect 0x%07X: set %d past the ptcl\'s %d (%s)' % (g, s, len(pt.sets), at))
        if m:
            mname = ef.models[m - 1] if m <= len(ef.models) else None
            if mname is None or not ov.find('fighter/%s/effect/%s/model/%s/model.nud' % (name, name, mname)):
                rep('ERROR', 'R4 model-missing', 'effect 0x%07X: model %s (%s) not found under fighter/%s/effect/%s/'
                    'model' % (g, m, mname, name, name))
        if not s and not m:
            rep('WARN', 'R5 empty-entry', 'effect 0x%07X: entry %d has no set and no model (%s)' % (g, n, at))
        if m and mname:
            models.setdefault((name, mname), set()).add(g)
    for (name, mname), gs in sorted(models.items()):
        check_materials(ov, name, mname, sorted(gs), rep)
        check_shape(ov, name, mname, sorted(gs), rep, vanilla)
    if vanilla:
        check_sub_blend(ov, vanilla, banks, used, rep, names)
    for name in sorted({k[0] for k in models}):
        check_clashes(ov, name, rep)
    return len(used)


def nut_textures(path):
    """{texture id: signature} of a model.nut (NTWU or NTP3, zlib or not): the GIDX ids, each with the bytes from
    its texture's header to the next one's (its size, format and, for NTWU, its image) hashed"""
    d = open(path, 'rb').read()
    if d[:2] == b'\x78\x9c':
        d = zlib.decompress(d)
    out = {}
    if d[:4] == b'NTWU':
        import nut
        _d, texs = nut.load_bytes(d)
        for t in texs:
            if t.tex_id is not None:
                body = d[t.data_off:t.data_off + t.image_size]
                out[t.tex_id] = hashlib.sha1(struct.pack('>4i', t.w, t.h, t.fmt, t.levels) + body).hexdigest()
        return out
    i = d.find(b'GIDX')
    while i >= 0:
        j = d.find(b'GIDX', i + 4)
        out[struct.unpack('>I', d[i + 8:i + 12])[0]] = hashlib.sha1(d[max(0, i - 0x40):i]).hexdigest()
        i = j
    return out


def check_materials(ov, name, mname, gs, rep):
    import nud
    import mta
    folder = 'fighter/%s/effect/%s/model/%s/' % (name, name, mname)
    p = ov.find(folder + 'model.nud')
    if not p:
        return
    who = '%s (effect %s)' % (mname, ', '.join('0x%07X' % g for g in gs[:3]) + (' ...' if len(gs) > 3 else ''))
    try:
        meshes = nud.read(p)
    except Exception as e:      # noqa: BLE001
        rep('ERROR', 'R7 tex-missing', '%s: model.nud unreadable (%s)' % (who, e))
        return
    tp = ov.find(folder + 'model.nut')
    own = nut_textures(tp) if tp else {}
    mp = ov.find(folder + 'model.mta')
    anim = {}
    if mp:
        try:
            for mm in mta.read(open(mp, 'rb').read())['mats']:
                for pr in mm['props']:
                    if pr['name'] == 'NU_effColorGain':
                        anim[mm['hash']] = pr['values']
        except Exception:       # noqa: BLE001
            anim = {}
    for mesh in meshes:
        for k, poly in enumerate(mesh.polygons):
            for mat in poly.materials:
                where = '%s mesh %s/%d' % (who, mesh.name, k)
                for t in mat.textures:
                    if t['hash'] not in own and t['hash'] not in GLOBAL_TEX:
                        rep('ERROR', 'R7 tex-missing', '%s: texture 0x%08X in neither its model.nut (%s) nor the '
                            'game\'s shared ids' % (where, t['hash'], ', '.join('0x%08X' % x for x in sorted(own)) or
                                                      'none'))
                if (mat.src, mat.dst) not in KNOWN_BLENDS:
                    rep('ERROR', 'R8 blend-unknown', '%s: blend src %d / dst %d (vanilla effect models: %s)' % (
                        where, mat.src, mat.dst, sorted(KNOWN_BLENDS)))
                if mat.flags not in KNOWN_FLAGS:
                    rep('WARN', 'R9 flags-unknown', '%s: flags 0x%08X (none of the vanilla effect models\')' % (
                        where, mat.flags))
                if mat.dst not in (0, 1):
                    continue
                props = dict(mat.props)
                h = props.get('NU_materialHash', [None])[0]
                hb = struct.unpack('>I', struct.pack('>f', h))[0] if h is not None else None
                gains = anim.get(hb) or ([props['NU_effColorGain']] if 'NU_effColorGain' in props else [])
                black = [g for g in gains if max(g[:3]) < BLACK]
                if gains and len(black) == len(gains):
                    rep('ERROR', 'R10 black', '%s: normal blend (dst %d) with NU_effColorGain RGB %s%s: drawn black' % (
                        where, mat.dst, [round(x, 3) for x in gains[0][:3]],
                        ' at all %d frames (model.mta)' % len(gains) if len(gains) > 1 else ''))
                elif gains and len(black) * 2 >= len(gains):
                    rep('WARN', 'R10 black', '%s: normal blend (dst %d), NU_effColorGain RGB 0 on %d of %d frames '
                        '(model.mta): black there' % (where, mat.dst, len(black), len(gains)))


SQUASH = 0.6
FLAT = 0.10
OPEN_RIM = 0.5


def _extent_ratio(pts):
    ext = pts.max(0) - pts.min(0)
    return (ext.min() / ext.max()) if ext.max() > 1e-6 else None


def _triangles(poly):
    import numpy as np
    idx = np.asarray(poly.idx, np.int64)
    if poly.strip == 0x40:
        return idx[:len(idx) // 3 * 3].reshape(-1, 3)
    out, run = [], []
    for v in idx.tolist():
        if v == 0xFFFF:
            run = []
            continue
        run.append(v)
        if len(run) >= 3:
            a, b, c = run[-3:]
            if a != b and b != c and a != c:
                out.append((a, b, c) if len(run) % 2 else (b, a, c))
    return np.array(out, np.int64).reshape(-1, 3)


def _flat_pieces(pts, tris):
    """the number of separate pieces (vertices welded by position) when a mesh is two or more, each flat: crossed
    cards (ASBR's foot flames: a flame quad in each of two planes), seen face-on from one side or the other, not a
    dome; else 0"""
    import numpy as np
    key = {}
    weld = [key.setdefault(tuple(np.round(p, 3)), len(key)) for p in pts.tolist()]
    up = list(range(len(key)))

    def root(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    for t in tris.tolist():
        for a, b in ((t[0], t[1]), (t[1], t[2])):
            ra, rb = root(weld[a]), root(weld[b])
            if ra != rb:
                up[ra] = rb
    used = sorted({i for t in tris.tolist() for i in t})
    pieces = {}
    for i in used:
        pieces.setdefault(root(weld[i]), []).append(i)
    if len(pieces) < 2:
        return 0
    for idx in pieces.values():
        r = _extent_ratio(pts[idx])
        if r is None or r >= FLAT:
            return 0
    return len(pieces)


def _open_rim(pts, tris):
    """the extent of a mesh's open rim (edges of one triangle, vertices welded by position) over its own widest"""
    import numpy as np
    key = {}
    weld = np.array([key.setdefault(tuple(np.round(p, 3)), len(key)) for p in pts.tolist()], np.int64)
    edges = {}
    for t in weld[tris].tolist():
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if a != b:
                e = (min(a, b), max(a, b))
                edges[e] = edges.get(e, 0) + 1
    rim = sorted({v for e, n in edges.items() if n == 1 for v in e})
    if len(rim) < 3:
        return 0.0
    first = {}
    for i, w in enumerate(weld.tolist()):
        first.setdefault(w, i)
    rp = pts[[first[v] for v in rim]]
    ext = pts.max(0) - pts.min(0)
    width = max(ext.max(), 1e-9)
    # a seam, not an opening: the mesh goes on past the rim's plane on both sides (a ball of two halves a hair apart)
    ax = int(np.argmin(rp.max(0) - rp.min(0)))
    c = rp[:, ax].mean()
    if (pts[:, ax].max() - c) > 0.25 * width and (c - pts[:, ax].min()) > 0.25 * width:
        return 0.0
    return float((rp.max(0) - rp.min(0)).max() / width)


def check_shape(ov, name, mname, gs, rep, vanilla=None):
    """R12 / R13 / R15: a model's meshes seen from the side (no _BILLBOARD bone to turn them to the camera). Vanilla
    models do all of these on purpose (Zero Suit Samus's down smash crowns, squashed rings; her up tilt's open arcs):
    an ERROR only for a model the install adds (with --vanilla: not in the vanilla bank), else WARN"""
    import numpy as np
    import nud
    import omo
    folder = 'fighter/%s/effect/%s/model/%s/' % (name, name, mname)
    p, vp, op = ov.find(folder + 'model.nud'), ov.find(folder + 'model.vbn'), ov.find(folder + 'model.omo')
    if not p:
        return
    bones = omo.vbn_read(vp) if vp else []
    if any('_BILLBOARD' in b[0] for b in bones):
        return
    try:
        meshes = nud.read(p)
        o = omo.Omo(open(op, 'rb').read()) if op and bones else None
    except Exception:       # noqa: BLE001
        return
    who = '%s (effect %s)' % (mname, ', '.join('0x%07X' % g for g in gs[:3]) + (' ...' if len(gs) > 3 else ''))
    added = bool(vanilla) and not os.path.exists(os.path.join(vanilla, folder, 'model.nud'))
    frames = list(range(0, o.frames, max(1, o.frames // 32))) if o is not None and o.frames else []
    worlds = [omo.world(o, bones, f) for f in frames]
    for mesh in meshes:
        pts, tris, base = [], [], 0
        for poly in mesh.polygons:
            x = poly.pos if poly.pos is not None else getattr(poly, 'rpos', None)
            if x is None or not len(x):
                continue
            x = np.asarray(x, np.float64)[:, :3]
            t = _triangles(poly)
            tris.append(t[(t < len(x)).all(1)] + base)
            pts.append(x)
            base += len(x)
        if not pts:
            continue
        pts = np.concatenate(pts)
        tris = np.concatenate(tris) if tris else np.zeros((0, 3), np.int64)
        r0 = _extent_ratio(pts)
        if r0 is None:
            continue
        if r0 < FLAT:
            rep('WARN', 'R13 flat-mesh', '%s mesh %s: flat in its own space (thinnest %.0f%% of its widest), no '
                '_BILLBOARD bone: edge-on from some angles' % (who, mesh.name, 100 * r0))
            continue
        cards = _flat_pieces(pts, tris) if len(tris) else 0
        if cards:
            rep('WARN', 'R13 flat-mesh', '%s mesh %s: %d crossed flat pieces, no _BILLBOARD bone: each edge-on from '
                'some angles' % (who, mesh.name, cards))
            continue
        rim = _open_rim(pts, tris) if len(tris) else 0.0
        if rim >= OPEN_RIM:
            rep('ERROR' if rim >= 0.9 and added else 'WARN', 'R15 open-dome', '%s mesh %s: open, its rim %.0f%% of its width (a dome / bowl), no _BILLBOARD '
                'bone: a disc from its open side' % (who, mesh.name, 100 * rim))
        if not worlds:
            continue
        b = mesh.bone if 0 <= mesh.bone < len(bones) else 0
        bad, seen = [], 0
        for f, w in zip(frames, worlds):
            m = np.array(w[bones[b][0]], np.float64)
            if abs(np.linalg.det(m[:3, :3])) < 1e-9:
                continue                                    # hidden (scaled to 0) at this frame
            seen += 1
            r = _extent_ratio(pts @ m[:3, :3].T)
            if r is not None and r < SQUASH * r0:
                bad.append((f, r))
        if bad:
            lvl = 'ERROR' if len(bad) * 2 >= seen and added else 'WARN'
            f, r = min(bad, key=lambda t: t[1])
            rep(lvl, 'R12 squashed', '%s mesh %s: %.0f%% thick in its own space, flattened to %.0f%% by its bones\' '
                'scale at frame %d (%d of %d frames) and no _BILLBOARD bone: a disc from the side' % (
                    who, mesh.name, 100 * r0, 100 * r, f, len(bad), seen))


def check_sub_blend(ov, vanilla, banks, used, rep, names=None):
    """R14: subtractive emitters in the sets an install adds to a bank (set names not in the vanilla bank)"""
    import struct as st
    for kind, (ef, pt) in sorted(banks.items()):
        if ef is None or pt is None:
            continue
        name = (names or dict(enumerate(KINDS)))[kind]
        vp = os.path.join(vanilla, 'fighter/%s/effect/%s/%s.010d0000.ptcl' % (name, name, name))
        van = set()
        if os.path.exists(vp):
            vpt = P.Ptcl(open(vp, 'rb').read())
            van = {vpt.set_name(i) for i in range(len(vpt.sets))}
        sets = set()
        for g in used:
            n = g & 0xFFFF
            if (g >> 16) & 0xFF == kind and n < len(ef.entries) and ef.entries[n][1]:
                sets.add(ef.entries[n][1] - 1)
        for si in sorted(sets):
            if si >= len(pt.sets) or pt.set_name(si) in van:
                continue
            for em in pt.sets[si]['emitters']:
                d = em.get('data')
                if d is not None and len(d) >= 0x328 and st.unpack_from('>I', d, 0x324)[0] == 2:
                    rep('WARN', 'R14 sub-blend', '%s/%s (bank 0x%X): subtractive blend in an added set: it darkens by '
                        'its colour (a light one draws its complement)' % (pt.set_name(si), pt.emitter_name(d), kind))


def check_clashes(ov, name, rep):
    seen = {}
    for rel, p in sorted(ov.glob('fighter/%s/effect/%s/model/*/model.nut' % (name, name)).items()):
        p = ov.find(rel)
        model = rel.split('/')[-2]
        for tid, sig in nut_textures(p).items():
            seen.setdefault(tid, {}).setdefault(sig, []).append(model)
    for tid, sigs in sorted(seen.items()):
        if len(sigs) > 1:
            rep('ERROR', 'R11 tex-id-clash', 'texture 0x%08X: %d different images under one id (%s): the game keeps '
                'one' % (tid, len(sigs), '; '.join(', '.join(ms) for ms in sigs.values())))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('fighters', nargs='+')
    ap.add_argument('--install', nargs='+', required=True)
    ap.add_argument('--vanilla')
    ap.add_argument('--kind', nargs='+', default=[], help='KK=NAME: a kind the install adds')
    ap.add_argument('--ids', nargs='+', default=[], help='effect ids to check as well (MSC-called)')
    a = ap.parse_args()
    kinds = {int(k, 0): v for k, v in (x.split('=', 1) for x in a.kind)}
    dirs = ([a.vanilla] if a.vanilla else []) + a.install
    out = []

    def rep(level, code, msg):
        out.append((level, code, msg))
        print('%-5s %s: %s' % (level, code, msg))
    n = check(a.fighters, dirs, rep, a.vanilla, kinds, [int(x, 0) for x in a.ids])
    errs = sum(1 for lv, _c, _m in out if lv == 'ERROR')
    print('%d effect ids checked, %d ERROR, %d WARN' % (n, errs, len(out) - errs))
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
