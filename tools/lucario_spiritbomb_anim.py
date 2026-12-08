#!/usr/bin/env python3
"""Lucario's Spirit Bomb and Mega Lucario's Super Spirit Bomb (neutral special; fighters/lucario/README.md "Spirit
Bomb"): the SpecialN* / SpecialAirN* animations retargeted from Dragon Ball Xenoverse 2's own skill EANs with the
repo's XV2 pipeline (tools/xv2ean.py `retarget`: each body bone turned by its XV2 bone's world-space turn, Lucario's
own proportions kept; XV2's -Z facing mirrored onto Smash's +Z), as Supamario's ports did
(tools/supamario_corebreaker_anim.py).

  python3 -I tools/lucario_spiritbomb_anim.py build FORM MOTION_DIR MODEL_VBN SKILL.ean OUT_DIR [--json T.json]
  python3 -I tools/lucario_spiritbomb_anim.py sheet FORM MOTION_PAC MODEL_VBN SKILL.ean OUT.png
  python3 -I tools/lucario_spiritbomb_anim.py rise lucariom SKILL.ean     (prints lucariom.c's ssb_rise())

FORM: lucario (004_GOK_GKD.ean, Spirit Bomb) or lucariom (040_GKG_GKD.ean, Super Spirit Bomb). MOTION_DIR: the form's
motion/body/ (main / lhand / rhand and Lucario's lucariopt1 / lucariopt2 / lucariosw1 .pac). Writes OUT_DIR/<part>.pac
with the motions below replaced (the air ones the same as the ground ones), every other entry byte for byte the input's.
`sheet`: the retargeted pose (side view, facing right) beside XV2's skeleton at the same source frame, for every
segment's first / middle / last frame.

The EANs (each has one animation; its BAC: tools/xv2bac.py, tools/lucario_spiritbomb_xv2.py inventory):
  004 #0 GOK_SPA_GKD_C (359): 0-24 both arms raised (BAC entry 0), 24-120 the gathering (arms up), 120-180 the bomb
     brought over the head, 184-294 its loop (entry 0 loops 184), 295-358 the throw (entry 1; the projectile at 309).
  040 #0 GKG_ULT_GKD_C (477): 0-75 the crouch, 75-135 the rise (b_C_Base 0 -> 9.16 m), 135-330 floating, arms up (the
     bomb forming: effects at 150 / 160), 330-358 the wind-up, 358 the throw (the projectile, BSA 0), 358-476 the
     follow-through (0.7 m down by 390, floating).
SEGMENTS: (motion, source start, source end, output frames, on the ground). The root (b_C_Base) stays out of the
motion (TransN 0): the fighter's place is the MSC's (Mega Lucario's rise: lucariom.c ssb_*, from root_table()); the
pelvis height over the root moves RotN, and on the ground segments the lower foot is put on the floor.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import omo  # noqa: E402
import xv2ean as X  # noqa: E402

WORLD_SCALE = 5.04          # units a metre for distances in the world (the repo's XV2 scale: xv2_smash_fx.UNIT)

# Spirit Bomb: "slightly slower" than Aura Sphere (vanilla SpecialNStart 14, the release at SpecialNShoot frame 6, its
# 65 frames; the charge 90 frames): start 18, the hold over the 112-frame charge (lucario.c SB_SLOW 1.25), the release
# at frame 9 of 70
SEGMENTS = {
    'lucario': [
        ('SpecialNStart', 0, 24, 18, True),
        ('SpecialNHold', 24, 184, 112, True),
        ('SpecialNMax', 184, 294, 110, True),        # loops (XV2 entry 0 loops at 184)
        ('SpecialNShoot', 295, 309, 9, True),        # frame 9: the release (XV2 309)
        ('SpecialNShoot', 309, 358, 61, True),
    ],
    # Super Spirit Bomb: 238 frames, the throw at 179 (XV2 358). v1 - v1.3 played all of XV2 at x2 (the user, v1.3:
    # "there is no toss animation and the rise is still stiff": XV2's arm swing, 356-372, was 8 frames, the arms
    # forward and back in 0.1 s; the rise 0.5 s). v1.4: the rise at x1.5, the wind-up and the throw at XV2's own speed
    # (the swing over 16 frames from the release), the static float (XV2 135-330: the hands move < 0.2 units) shorter
    'lucariom': [
        ('SpecialNStart', 0, 75, 37, True),          # the crouch
        ('SpecialNStart', 75, 135, 40, False),       # the rise (the MSC lifts him from 39: ssb_rise, root_table())
        ('SpecialNStart', 135, 330, 74, False),      # floating, the bomb forming over his hands (made at 75)
        ('SpecialNStart', 330, 358, 28, False),      # the wind-up (x1); frame 179: the throw
        ('SpecialNStart', 358, 394, 36, False),      # the throw's swing and follow-through (x1)
        ('SpecialNStart', 394, 476, 23, False),      # settling
    ],
}
LOOPS = {'SpecialNMax'}
AIR_EASE = 8                # v1.4: the crouch's floor offset let go over this many frames once airborne
THROW = {'lucario': ('SpecialNShoot', 9), 'lucariom': ('SpecialNStart', 179)}
PARTS = {'lucario': ('main', 'lhand', 'rhand', 'lucariopt1', 'lucariopt2', 'lucariosw1'),
         'lucariom': ('main', 'lhand', 'rhand')}
FLOOR = {'HeadN': 3.0, 'LHandN': 1.0, 'RHandN': 1.0, 'LFootJ': 1.0, 'RFootJ': 1.0, 'LToeN': 0.3, 'RToeN': 0.3,
         'LKneeJ': 1.5, 'RKneeJ': 1.5}


def motions(form):
    out = []
    for s in SEGMENTS[form]:
        if s[0] not in out:
            out.append(s[0])
    return out


def timeline(form, motion):
    """[(out_start, out_end_exclusive, seg)] of one motion"""
    out, f = [], 0
    for s in SEGMENTS[form]:
        if s[0] == motion:
            out.append((f, f + s[3], s))
            f += s[3]
    return out


def length(form, motion):
    return sum(s[3] for s in SEGMENTS[form] if s[0] == motion)


def source(form, motion, f):
    """(segment, fractional XV2 frame) at output frame f"""
    tl = timeline(form, motion)
    for a, b, s in tl:
        if a <= f < b:
            n = s[3]
            loop = motion in LOOPS
            t = (f - a) / float(n if loop or n <= 1 else n - 1)
            if not loop and b < tl[-1][1]:
                t = (f - a) / float(n)            # segments joined: the next one starts where this one ends
            return s, s[1] + (s[2] - s[1]) * min(1.0, t)
    s = tl[-1][2]
    return s, float(s[2])


def _local(ean, name, f):
    bi = {b.name: i for i, b in enumerate(ean.bones)}
    return ean.local(ean.animations[0], bi[name], f)[0]


def xv2_world(ean, f):
    """{XV2 bone: world position (m)} at XV2 frame f (Smash axes)"""
    a = ean.animations[0]
    out = []
    for i, b in enumerate(ean.bones):
        p, q, _s = ean.local(a, i, f)
        if b.parent < 0:
            out.append((p, q))
        else:
            pp, pq = out[b.parent]
            r = X.qrot(pq, p)
            out.append(((pp[0] + r[0], pp[1] + r[1], pp[2] + r[2]), X.qmul(pq, q)))
    return {ean.bones[i].name: o[0] for i, o in enumerate(out)}


def body_scale(ean, smash):
    """units a metre for the pose: Lucario's hip height (rest) over XV2's pelvis height (the animation's frame 0)"""
    rest = {b[0]: (b[3], b[4], b[5]) for b in smash}
    hs = world([rest], smash, 0)['HipN'][1][3]
    return hs / xv2_world(ean, 0)['b_C_Pelvis'][1]   # XV2's rest pelvis is at 0: frame 0's stance


def frames_of(form, motion, ean, smash):
    scale = body_scale(ean, smash)
    out = []
    srcs = [source(form, motion, f) for f in range(length(form, motion))]
    ref = _local(ean, 'b_C_Pelvis', 0)[1]
    for f, (s, sf) in enumerate(srcs):
        fr = X.retarget(ean, ean.animations[0], smash, at=[sf], root_scale=scale)[0]
        base_y = _local(ean, 'b_C_Base', sf)[1]
        pel = _local(ean, 'b_C_Pelvis', sf)[1]
        rot = fr['RotN']
        fr['TransN'] = ((0.0, 0.0, 0.0), fr['TransN'][1], fr['TransN'][2])
        fr['RotN'] = ((rot[0][0], rot[0][1] + (pel - ref) * scale, rot[0][2]), rot[1], rot[2])
        del base_y
        out.append(fr)
    return out, srcs, scale


def world(frames, smash, f):
    """{bone: 4x4} of frame f (parents first, whatever the VBN's order: Mega Lucario's lists a swing bone before its
    parent)"""
    names = [b[0] for b in smash]
    par = {b[0]: b[1] for b in smash}
    w = {}

    def get(n):
        if n not in w:
            pp, q, s = frames[f][n]
            local = omo.trs(pp, q, s)
            w[n] = omo.mul(get(names[par[n]]), local) if par[n] >= 0 else local
        return w[n]
    for n in names:
        get(n)
    return w


def stand_foot(smash):
    rest = {b[0]: (b[3], b[4], b[5]) for b in smash}
    w = world([rest], smash, 0)
    return min(w['LFootJ'][1][3], w['RFootJ'][1][3])


def floor_fix(frames, srcs, smash):
    """RotN moved so the lower foot is on the floor on the ground segments (never a joint under FLOOR); in the air
    the pose as XV2's (its pelvis over the root), eased over AIR_EASE frames from the last ground frame"""
    sf = stand_foot(smash)
    offs, last, since = [], 0.0, 99
    for f in range(len(frames)):
        s = srcs[f][0]
        w = world(frames, smash, f)
        y = {n: w[n][1][3] for n in FLOOR}
        if s[4]:
            v = max(sf - min(y['LFootJ'], y['RFootJ']), max(FLOOR[n] - y[n] for n in FLOOR))
            offs.append(v)
            last, since = v, 0
        else:
            since += 1
            k = min(1.0, since / float(AIR_EASE))
            offs.append(last * (1.0 - k * k * (3.0 - 2.0 * k)))     # v1.4: smoothstep over AIR_EASE (was 4, linear)
    for f, fr in enumerate(frames):
        p, q, sc = fr['RotN']
        fr['RotN'] = ((p[0], p[1] + offs[f], p[2]), q, sc)
    return offs


def root_table(form, ean):
    """Mega Lucario's rise: the root's height (units, WORLD_SCALE) at every frame of SpecialNStart, from its frame 0"""
    out = []
    for f in range(length(form, 'SpecialNStart')):
        _s, sf = source(form, 'SpecialNStart', f)
        out.append(round((_local(ean, 'b_C_Base', sf)[1] - _local(ean, 'b_C_Base', 0)[1]) * WORLD_SCALE, 3))
    return out


def rise_c(form, ean, step=4, flat=0.05):
    """lucariom.c ssb_rise() from root_table(): linear 4-frame pieces, flat runs merged"""
    t = root_table(form, ean)
    n = len(t)
    start = next(i for i, v in enumerate(t) if abs(v) > 1e-6) - 1
    pts = list(range(start, n, step)) + ([n] if (n - start) % step else [])
    val = lambda f: t[min(f, n - 1)]
    segs = []
    for a, b in zip(pts, pts[1:]):
        va, vb = round(val(a), 1), round(val(b), 1)
        if segs and abs(vb - va) < flat and segs[-1][4] and abs(segs[-1][3] - va) < flat:
            segs[-1] = (segs[-1][0], b, va, va, True)
        else:
            segs.append((a, b, va, vb, abs(vb - va) < flat))
    lines = ['float ssb_rise(float f)', '{', '    if (f < %d.0f) { return 0.0f; }' % start]
    for a, b, va, vb, fl in segs:
        if fl:
            lines.append('    if (f < %d.0f) { return %.1ff; }' % (b, va))
        else:
            lines.append('    if (f < %d.0f) { return ssb_seg(f, %d.0f, %.1ff, %d.0f, %.1ff); }' % (b, a, va, b, vb))
    lines += ['    return %.1ff;' % segs[-1][3], '}']
    return '\n'.join(lines)


def joints(frames, smash, names=('RHandN', 'LHandN', 'HeadN', 'HipN')):
    out = []
    for f in range(len(frames)):
        w = world(frames, smash, f)
        out.append({n: (round(w[n][2][3], 2), round(w[n][1][3], 2)) for n in names})
    return out


# v1.3 ("stiffer than it should be"): bones XV2 has no counterpart for whose vanilla motion moves them (Lucario's tail,
# lucariopt2, and its swing helpers, lucariosw1: rotations up to 80 degrees in vanilla SpecialNHold) were held at their
# rest / first frame; they now play the vanilla motion of the same name, stretched over the new length (looped for a
# looping motion)
SECONDARY = ('Tail',)


def base_at(base, h, t, loop):
    """the base motion's bone h at fractional frame t (pos / scale lerped, rotation slerped)"""
    n = base.frames
    if loop:
        t = t % n
        a, k = int(t), t - int(t)
        b = (a + 1) % n
    else:
        t = max(0.0, min(n - 1.0, t))
        a, k = int(t), t - int(t)
        b = min(a + 1, n - 1)
    pa, qa, sa = base.sample(h, a)
    pb, qb, sb = base.sample(h, b)
    lerp = lambda u, v: tuple(x + (y - x) * k for x, y in zip(u, v))
    return lerp(pa, pb), X.slerp(qa, qb, k), lerp(sa, sb)


def stretched(base, h, count, loop):
    if loop:
        return [base_at(base, h, f * base.frames / float(count), True) for f in range(count)]
    return [base_at(base, h, f * (base.frames - 1) / float(max(1, count - 1)), False) for f in range(count)]


def _angle(a, b):
    import math
    d = abs(sum(x * y for x, y in zip(a, b)))
    return 2.0 * math.degrees(math.acos(min(1.0, d)))


def to_omo(frames, base_data, smash, loop=False):
    """an OMO with the base motion's node list and order (xv2ean.to_omo). v1.3: a retargeted bone gets a rotation track
    whenever its rotation moves or leaves the base's, whatever tracks the base motion has (v1 kept only the base's
    tracks: the vanilla Start's right-hand fingers have none, so XV2's finger curls were dropped, the hand flat and
    still for the whole move); a node the skeleton doesn't name (a part's own swing helpers) or a SECONDARY bone (the
    tail) plays the base motion itself, stretched to the new length (v1: held at its first frame / rest)"""
    o = omo.Omo(base_data)
    base = omo.Omo(base_data)
    o.frames = len(frames)
    for n in o.nodes:
        n[3] = [b''] * o.frames
    byhash = {b[2]: b[0] for b in smash}
    held, added = [], []
    for n in list(o.nodes):
        name = byhash.get(n[1])
        tr = set(omo.tracks(o, n[1]))
        if name is None or name.startswith(SECONDARY):
            vals = stretched(base, n[1], len(frames), loop)
            held.append(name or '0x%08X' % n[1])
        else:
            vals = [fr[name] for fr in frames]
            r0 = base.sample(n[1], 0)[1]
            if 'rot' not in tr and any(_angle(v[1], r0) > 0.5 for v in vals):
                tr.add('rot')
                added.append(name)
        omo.set_node(o, n[1], [v[0] for v in vals] if 'pos' in tr else None,
                     [v[1] for v in vals] if 'rot' in tr else None, [v[2] for v in vals] if 'scl' in tr else None)
    return o, (held, added)


def parents_first(smash):
    """the VBN's bones reordered so every parent comes before its children (xv2ean.retarget walks them in order;
    Mega Lucario's VBN lists SWG_TailbaseN1__swing's children first), parent indices remapped"""
    order, seen = [], set()

    def add(i):
        if i in seen:
            return
        p = smash[i][1]
        if p >= 0:
            add(p)
        seen.add(i)
        order.append(i)
    for i in range(len(smash)):
        add(i)
    new = {old: k for k, old in enumerate(order)}
    return [(smash[i][0], new[smash[i][1]] if smash[i][1] >= 0 else -1) + tuple(smash[i][2:]) for i in order]


def build(form, motion_dir, vbn_path, ean_path, out_dir):
    ean = X.Ean(open(ean_path, 'rb').read(), smash_axes=True)
    smash = parents_first(X.vbn_rest(vbn_path))
    made = {}
    for m in motions(form):
        frames, srcs, scale = frames_of(form, m, ean, smash)
        offs = floor_fix(frames, srcs, smash)
        made[m] = (frames, offs, scale)
    os.makedirs(out_dir, exist_ok=True)
    out, notes = {}, {}
    for part in PARTS[form]:
        path = os.path.join(motion_dir, part + '.pac')
        entries = omo.pac_read(path)
        repl = {}
        for name, data in entries:
            for m, (frames, _o, _s) in made.items():
                for mm in (m, m.replace('SpecialN', 'SpecialAirN')):
                    if name.endswith('D00' + mm + '.omo'):
                        o, (held, added) = to_omo(frames, data, smash, loop=m in LOOPS)
                        if held or added:
                            notes.setdefault(part, {})[mm] = {'vanilla_stretched': held, 'rotation_added': added}
                        assert [n[1] for n in o.nodes] == [n[1] for n in omo.Omo(data).nodes]
                        repl[name] = o.encode()
                        out[(part, mm)] = o
        for m in made:
            for mm in (m, m.replace('SpecialN', 'SpecialAirN')):
                assert (part, mm) in out, (part, mm)
        omo.pac_write(os.path.join(out_dir, part + '.pac'), [(n, repl.get(n, d)) for n, d in entries])
    info = {'form': form, 'ean': os.path.basename(ean_path), 'motions': {}}
    for m, (frames, offs, scale) in made.items():
        info['motions'][m] = {'frames': len(frames), 'body_scale': round(scale, 4), 'loop': m in LOOPS,
                              'segments': [{'out': [a, b - 1], 'xv2': [s[1], s[2]], 'ground': s[4]}
                                           for a, b, s in timeline(form, m)],
                              'rotn_offset_range': [round(min(offs), 2), round(max(offs), 2)],
                              'joints': joints(frames, smash)}
    info['throw'] = THROW[form]
    info['tracks'] = notes
    if form == 'lucariom':
        info['rise'] = root_table(form, ean)
    return out, info


# ---------------------------------------------------------------- previews
SKIP = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Finger', 'HLP', 'Have', 'SWG', 'Ear', 'Tail')
XV2_DRAW = [('b_C_Pelvis', 'b_C_Spine1'), ('b_C_Spine1', 'b_C_Chest'), ('b_C_Chest', 'b_C_Neck1'),
            ('b_C_Neck1', 'b_C_Head')] + [(a.replace('%s', s), b.replace('%s', s)) for s in 'LR' for a, b in (
                ('b_C_Chest', 'b_%s_Shoulder'), ('b_%s_Shoulder', 'b_%s_Arm1'), ('b_%s_Arm1', 'b_%s_Arm2'),
                ('b_%s_Arm2', 'b_%s_Hand'), ('b_C_Pelvis', 'b_%s_Leg1'), ('b_%s_Leg1', 'b_%s_Leg2'),
                ('b_%s_Leg2', 'b_%s_Foot'), ('b_%s_Foot', 'b_%s_Toe'))]


def _col(n):
    side = n[2] if n.startswith('b_') else n[0]
    return {'L': (40, 90, 230), 'R': (220, 50, 40)}.get(side, (30, 30, 30))


def omo_world(o, bones, fr):
    """omo.world, parents first whatever the order"""
    w = {}
    ident = ((0, 0, 0), (0, 0, 0, 1), (1, 1, 1))

    def get(i):
        name, parent, h = bones[i]
        if name not in w:
            local = omo.trs(*(o.sample(h, fr) or ident))
            w[name] = omo.mul(get(parent), local) if 0 <= parent < len(bones) else local
        return w[name]
    for i in range(len(bones)):
        get(i)
    return w


def panel_pair(o, bones, f, ean, sf, label, size=220):
    """Lucario (side view, facing right, units) beside XV2 (the same view, metres x 9), centred on the hips"""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (size * 2, size + 18), (246, 246, 246))
    d = ImageDraw.Draw(im)
    w = omo_world(o, bones, f)
    hz, hy = w['HipN'][2][3], w['HipN'][1][3]
    sc = 5.0

    def pt(m):
        return size / 2 + (m[2][3] - hz) * sc, size * 0.55 - (m[1][3] - hy) * sc
    for n, p, _h in bones:
        if p < 0 or any(k in n for k in SKIP) or n in ('RotN', 'TransN', 'ThrowN'):
            continue
        if bones[p][0] in ('RotN', 'TransN'):
            continue
        d.line([pt(w[bones[p][0]]), pt(w[n])], fill=_col(n if n[0] in 'LR' and n[1].isupper() else 'C'), width=3)
    hx, hy2 = pt(w['HeadN'])
    d.ellipse([hx - 6, hy2 - 6, hx + 6, hy2 + 6], outline=(0, 0, 0))
    xw = xv2_world(ean, sf)
    pz, py = xw['b_C_Pelvis'][2], xw['b_C_Pelvis'][1]
    xs = 45.0

    def xp(v):
        return size + size / 2 + (v[2] - pz) * xs, size * 0.55 - (v[1] - py) * xs
    for a, b in XV2_DRAW:
        d.line([xp(xw[a]), xp(xw[b])], fill=_col(b), width=3)
    hx, hy2 = xp(xw['b_C_Head'])
    d.ellipse([hx - 6, hy2 - 6, hx + 6, hy2 + 6], outline=(0, 0, 0))
    d.line([(size, 0), (size, size)], fill=(200, 200, 200))
    d.text((4, size + 2), label, fill=(0, 0, 0))
    d.text((size + 4, 2), 'XV2 %.0f' % sf, fill=(90, 90, 90))
    d.text((4, 2), 'Lucario (retargeted)', fill=(90, 90, 90))
    return im


def sheet(form, pac, vbn, ean_path, out_png, cols=4):
    from PIL import Image
    ean = X.Ean(open(ean_path, 'rb').read(), smash_axes=True)
    bones = omo.vbn_read(vbn)
    e = dict(omo.pac_read(pac))
    ims = []
    for m in motions(form):
        name = [n for n in e if n.endswith('D00' + m + '.omo')][0]
        o = omo.Omo(e[name])
        for a, b, s in timeline(form, m):
            for f in sorted({a, (a + b - 1) // 2, b - 1}):
                ims.append(panel_pair(o, bones, f, ean, source(form, m, f)[1], '%s f%d' % (m, f)))
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (w * cols, h * rows), (255, 255, 255))
    for i, im in enumerate(ims):
        sh.paste(im, ((i % cols) * w, (i // cols) * h))
    sh.save(out_png)
    return len(ims)


def main():
    a = sys.argv[1:]
    js = None
    if '--json' in a:
        i = a.index('--json')
        js = a[i + 1]
        del a[i:i + 2]
    if len(a) == 6 and a[0] == 'build':
        out, info = build(a[1], a[2], a[3], a[4], a[5])
        for m, v in info['motions'].items():
            print('%s: %d frames, body scale %.2f units/m, RotN %s' % (m, v['frames'], v['body_scale'],
                                                                     v['rotn_offset_range']))
        for part, ms in info['tracks'].items():
            for mm, v in ms.items():
                if v['rotation_added'] or mm.startswith('SpecialN') and v['vanilla_stretched']:
                    print('  %s %s: rotation added %s; vanilla motion stretched %d' % (
                        part, mm, v['rotation_added'], len(v['vanilla_stretched'])))
        if js:
            with open(js, 'w') as fh:
                json.dump(info, fh)
    elif len(a) == 3 and a[0] == 'rise':
        print(rise_c(a[1], X.Ean(open(a[2], 'rb').read(), smash_axes=True)))
    elif len(a) == 6 and a[0] == 'sheet':
        print('%d panels -> %s' % (sheet(a[1], a[2], a[3], a[4], a[5]), a[5]))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
