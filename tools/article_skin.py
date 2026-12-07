#!/usr/bin/env python3
"""Articles drawn with a fighter's model: the skinning an article never computes (docs/ultimate-port-guide.md bug
catalogue: "a fighter model on an article"; port_check A1 article-skin).

A fighter's frame poses every bone of its model: its main.pac motion, its part motions (lhand / rhand.pac: the
fingers; a fighter's pt / sw packs), its swing bones (model.sb, stepped by MotionModule's swing update 0x02C67064) and
its helper bones (HLP_*: elbow / knee / shoulder correctives the fighter computes). An article (weapon object) only
plays its own motion folder's main.pac: the weapons' templates call the motion updates (0x02C5C2BC, 0x02C5D2B4,
0x02C5D464, 0x02C5C4C8), never the swing or the helpers. So every vertex on a bone no main.pac motion keys is drawn
with that bone's matrix left at a world placement or the origin: stretched toward the stage's centre. The same bug:
Greninja's clones v8 (the tongue on the floor, the water stretched back: fighters/gekkouga/README.md "Clones v9" -
"Clones v10"), Giga Mac Platinum v24 (the fingers and the HLP elbow / knee / shoulder / bust regions: README "GigaMac
v25").

The fixes (in this order of preference):
- key the bones in every motion (gekkouga_build.full_motions: the part packs' bones merged into main.pac; the stand's
  fingers from his hand pack);
- rebind: the vertices on a bone still unkeyed (helpers, swing drops) moved to its nearest keyed ancestor (exact while
  the bone would sit at its bind offset from it);
- swing bones the motions key: unswing_sb (the model.sb entries pointed at no bone, count / size kept: an empty
  model.sb froze Greninja's clones' match load, clones v9) or the exe steps the swing (Greninja's clones v15).

  python3 tools/article_skin.py MODEL_DIR MOTION_PAC [MOTION_PAC ...]      the check (exit 1 on a problem)
"""
import math
import os
import struct
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def _mesh_name(d, str_base, name_off):
    return bytes(d[str_base + name_off:d.index(b'\0', str_base + name_off)]).decode('latin1')


def vertex_bones(nud):
    """{mesh name: Counter(bone index: vertices weighted to it)} for a model.nud (bytes): rigged polygons' influences
    (weight > 0); a polygon with no vertex weights counts its vertices on the mesh's single-bind bone. Meshes whose
    every polygon has no indices (hidden by zeroed indices) are left out"""
    d = bytes(nud)
    assert d[:4] == b'NDP3'
    _, _v, nmesh, _bs, _be, pstart, psize, vsize, vasize = struct.unpack('>IHhhhiiii', d[4:0x20])
    poly_base = 0x30 + pstart
    va_base = poly_base + psize + vsize
    str_base = poly_base + psize + vsize + vasize
    out = {}
    for i in range(nmesh):
        o = 0x30 + i * 0x30
        name_off, _z, _bind, bone, npoly, obj = struct.unpack('>iHHhhi', d[o + 32:o + 48])
        name = _mesh_name(d, str_base, name_off)
        c = Counter()
        drawn = False
        for j in range(npoly):
            q = obj + j * 0x30
            po, _vo, vaoff, nv, vs, _us = struct.unpack('>iiiHBB', d[q:q + 16])
            nidx, = struct.unpack('>H', d[q + 32:q + 34])
            idx = struct.unpack('>%dH' % nidx, d[poly_base + po:poly_base + po + 2 * nidx]) if nidx else ()
            if any(idx):
                drawn = True
            else:
                continue
            if vs >> 4 == 0:
                c[bone] += nv
                continue
            assert vs >> 4 == 4, 'bone type %d' % (vs >> 4)
            st = 12 + {0: 4, 1: 20, 3: 52, 6: 8, 7: 24}[vs & 0xF] + 8
            for k in range(nv):
                at = va_base + vaoff + k * st + st - 8
                for b in range(4):
                    if d[at + 4 + b]:
                        c[d[at + b]] += 1
        if drawn:
            out[name] = c
    return out


def rebind(nud, bones, posed):
    """a model.nud whose rigged vertices on bones not in posed (hashes) are on their nearest posed ancestor instead
    (bones: omo.vbn_read): (bytes, {bone name: the ancestor's}). Greninja's clones v9.1 / v10 (gekkouga_build)"""
    d = bytearray(nud)
    assert d[:4] == b'NDP3'
    _, _v, nmesh, _bs, _be, pstart, psize, vsize, vasize = struct.unpack('>IHhhhiiii', bytes(d[4:0x20]))
    poly_base = 0x30 + pstart
    va_base = poly_base + psize + vsize
    target = {}
    for i, (name, parent, h) in enumerate(bones):
        j = i
        while j >= 0 and bones[j][2] not in posed:
            j = bones[j][1] if 0 <= bones[j][1] < len(bones) else -1
        target[i] = j
    moved = {}
    for i in range(nmesh):
        o = 0x30 + i * 0x30
        npoly, obj = struct.unpack('>hi', bytes(d[o + 42:o + 48]))
        for j in range(npoly):
            q = obj + j * 0x30
            _po, _vo, vaoff, nv, vs, _us = struct.unpack('>iiiHBB', bytes(d[q:q + 16]))
            if vs >> 4 == 0:
                continue
            assert vs >> 4 == 4, 'bone type %d' % (vs >> 4)
            st = 12 + {0: 4, 1: 20, 3: 52, 6: 8, 7: 24}[vs & 0xF] + 8
            for k in range(nv):
                at = va_base + vaoff + k * st + st - 8
                for b in range(4):
                    bi, w = d[at + b], d[at + 4 + b]
                    if w and target.get(bi, bi) != bi:
                        assert target[bi] >= 0, bones[bi][0]
                        moved[bones[bi][0]] = bones[target[bi]][0]
                        d[at + b] = target[bi]
    return bytes(d), moved


def posed_bones(pac_entries):
    """the bone hashes any motion of a pac keys"""
    import omo as O
    return {nd[1] for nm, data in pac_entries if nm.endswith('.omo') for nd in O.Omo(data).nodes}


def sb_bones(sb):
    """the bone hashes a model.sb's swing entries name ([] for the 12-byte empty form)"""
    if not sb or sb[:4] != b' BWS' or len(sb) < 12:
        return []
    n = struct.unpack('<I', sb[8:12])[0]
    if len(sb) != 12 + 0x8C * n:
        return []
    return [struct.unpack('<I', sb[12 + 0x8C * i:16 + 0x8C * i])[0] for i in range(n)]


def unswing_sb(sb, bones, keyed):
    """v10: model.sb with its entries for bones the motions key (keyed: hashes) pointed at no bone: the model library's
    swing parser (0x036B8040, version 0x10005: 0x8C-byte entries from +0xC, the bone hash first, little-endian) looks
    each entry's bone up (0x036B0318) and skips one it doesn't find (0x036B8474), and its second pass skips an entry
    never set up (byte +4 0); the count and size stay (v9's count 0 froze the load). -> (bytes, [bone names unswung])"""
    assert sb[:4] == b' BWS' and struct.unpack('<HH', sb[4:8]) == (5, 1), sb[:8]
    n = struct.unpack('<I', sb[8:12])[0]
    assert len(sb) == 12 + 0x8C * n, len(sb)
    names = {h: nm for nm, _p, h in bones}
    out, done = bytearray(sb), []
    for i in range(n):
        at = 12 + 0x8C * i
        h = struct.unpack('<I', sb[at:at + 4])[0]
        if h in keyed:
            g = (~h) & 0xFFFFFFFF
            assert g not in names and g != 0x0FFFFFFF
            struct.pack_into('<I', out, at, g)
            done.append(names.get(h, hex(h)))
    return bytes(out), done


def track_faults(pac_entries):
    """[(motion, bone hash, what)] for NaN / infinite values or a zero scale in any keyed track of any frame"""
    import omo as O
    out = []
    for nm, data in pac_entries:
        if not nm.endswith('.omo'):
            continue
        m = O.Omo(data)
        for nd in m.nodes:
            h = nd[1]
            for fr in range(max(1, m.frames)):
                p, q, s = m.sample(h, fr)
                vals = list(p) + list(q) + list(s)
                if any(not math.isfinite(v) for v in vals):
                    out.append((nm, h, 'NaN / inf on frame %d' % fr))
                    break
                if any(abs(v) < 1e-6 for v in s):
                    out.append((nm, h, 'a zero scale on frame %d' % fr))
                    break
    return out


def check(bones, nud, pac_entries, sb=None):
    """the article's model (bones: omo.vbn_read, nud bytes, sb bytes or None) against its motions (main.pac's entries):
    {'unkeyed': {bone name: vertices} on bones no motion keys and no swing entry names, 'swing': {bone name: vertices}
    on unkeyed bones model.sb names (only right where the exe steps the article's swing), 'faults': track_faults,
    'motions': number of motions}"""
    keyed = posed_bones(pac_entries)
    swing = set(sb_bones(sb))
    unk, sw = Counter(), Counter()
    for _mesh, c in vertex_bones(nud).items():
        for bi, n in c.items():
            if not 0 <= bi < len(bones):
                continue
            name, _p, h = bones[bi]
            if h in keyed:
                continue
            (sw if h in swing else unk)[name] += n
    return dict(unkeyed=dict(unk), swing=dict(sw), faults=track_faults(pac_entries),
                motions=sum(1 for n, _d in pac_entries if n.endswith('.omo')))


def main():
    import omo as O
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    mdir = sys.argv[1]
    bones = O.vbn_read(os.path.join(mdir, 'model.vbn'))
    nud = open(os.path.join(mdir, 'model.nud'), 'rb').read()
    sbp = os.path.join(mdir, 'model.sb')
    sb = open(sbp, 'rb').read() if os.path.isfile(sbp) else None
    ents = [e for p in sys.argv[2:] for e in O.pac_read(p)]
    r = check(bones, nud, ents, sb)
    print('%d motions, %d bones' % (r['motions'], len(bones)))
    bad = 0
    for k, what in (('unkeyed', 'FAIL vertices on bones no motion keys (drawn at the origin / stretched)'),
                    ('swing', 'NOTE vertices on unkeyed swing bones (need the article\'s swing stepped)')):
        if r[k]:
            print('%s: %s' % (what, ', '.join('%s %d' % kv for kv in sorted(r[k].items()))))
            bad += k == 'unkeyed'
    for f in r['faults'][:20]:
        print('FAIL track %s 0x%08X: %s' % f)
    bad += len(r['faults'])
    print('%d problem(s)' % bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
