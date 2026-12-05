#!/usr/bin/env python3
"""Duck Hunt's float motion (fighters/duckhunt/README.md "Float", v2): the dog's on-its-back part of his back double
jump looped, with the duck's front double jump flaps, in motion slot 0x13.

  python3 tools/duckhunt_float_anim.py DUCKHUNT_DIR OUT_DIR [--render PNG_DIR]

DUCKHUNT_DIR: the fighter folder (motion/body/{main,duckhuntpt1,duckhuntpt2,duckhuntpt3}.pac,
script/animcmd/body/motion.mtable, model/body/c00/model.vbn; the user's own files). OUT_DIR gets the four packs and
motion.mtable at the same paths, each one the input with this motion added. Every animation already in a pack keeps
its bytes. --render: PNGs of the loop and of the frames around its wrap (needs model.nud / model.nut too).
Exits 1 if a check fails.

The slot: an animation is picked by its file name's hash in the executable's motion table, so a new slot would need
an exe change. Slot 0x13 ("runbrake") is the run brake's fallback: the MSC (func_719) plays it only for a fighter
without RunBrakeL (0x15), and Duck Hunt has one. Its table hashes are FitDuckhuntBody{Main,Duckhuntpt1,
Duckhuntpt2,Duckhuntpt3}A02RunBrake, which no pack of his holds, so the animations here take those names. Its
motion.mtable entry is renamed DuckhuntFloat (crc32 0x%08X). No ACMD file has a script by that name, so the hover
plays no effect or sound script: no air jump ring and no "runbrake" dust. Its feathers and its sound come from the
MSC.

The animation (LENGTH = 52 frames, JumpAerialFront's length):
- The dog (main.pac's 26 joints, pt1's head / jaws, pt2's tail) plays JumpAerialBack frames DOG_A-DOG_B, where the
  dog lies on its back under the duck. The pose is ping-ponged on a cosine (two cycles a loop), so it eases in and
  out at both ends: frames between the source's are interpolated (slerp, lerp). The wrap (frame 51 to 0) lands in
  an eased end, so its step is no bigger than the steps inside the loop (checked per bone).
- The duck (pt3): every bone below DuckTransN plays JumpAerialFront as the hover did in v1, frame for frame (its
  flaps and bob). DuckTransN, the duck's place on the dog (its parent is the dog's HipN), is JumpAerialBack's on the
  dog's clock, so the duck stays on the dog's belly as in the back double jump and rides its rocking.
  (JumpAerialFront's own DuckTransN lifts the duck about 8 units off the dog and back: with the dog no longer
  hanging from it, the duck flew off the top of the frame; tried and dropped.) JumpAerialFront is a one-shot jump:
  its last FADE frames are faded into its first (slerp), so the duck's wrap is smooth too.
"""
import math
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo as O  # noqa: E402

SLOT = 0x13
SCRIPT = 'DuckhuntFloat'
SCRIPT_HASH = zlib.crc32(SCRIPT.lower().encode())
__doc__ = __doc__ % SCRIPT_HASH
DOG_SRC, DUCK_SRC = 'A03JumpAerialB', 'A03JumpAerialF'
DOG_A, DOG_B = 6, 10          # JumpAerialBack: the dog on its back, the duck on top
LENGTH, DOG_CYCLE, FADE = 52, 26, 6
PARTS = (('main', 'Main'), ('duckhuntpt1', 'Duckhuntpt1'), ('duckhuntpt2', 'Duckhuntpt2'), ('duckhuntpt3', 'Duckhuntpt3'))
DUCK_PART = 'duckhuntpt3'
NEW_NAME = 'A02RunBrake'      # slot 0x13's animation names in the exe's table (FitDuckhuntBody<part>A02RunBrake)


# ---------------------------------------------------------------- math
def slerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        q = tuple(x + (y - x) * t for x, y in zip(a, b))
    else:
        th = math.acos(d)
        s = math.sin(th)
        wa, wb = math.sin((1 - t) * th) / s, math.sin(t * th) / s
        q = tuple(wa * x + wb * y for x, y in zip(a, b))
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def qangle(a, b):
    """the angle (degrees) between two rotations"""
    d = abs(sum(x * y for x, y in zip(a, b)))
    return math.degrees(2 * math.acos(min(1.0, d)))


def dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def sample_at(o, h, s):
    """(pos, rot, scl) of bone h at fractional frame s"""
    f0 = int(math.floor(s))
    f1 = min(f0 + 1, o.frames - 1)
    t = s - f0
    a, b = o.sample(h, f0), o.sample(h, f1)
    return lerp(a[0], b[0], t), slerp(a[1], b[1], t), lerp(a[2], b[2], t)


def dog_time(f):
    """the JumpAerialBack frame the dog shows on frame f: DOG_A -> DOG_B -> DOG_A every DOG_CYCLE frames, eased"""
    return DOG_A + (DOG_B - DOG_A) * (1 - math.cos(2 * math.pi * f / DOG_CYCLE)) / 2


# ---------------------------------------------------------------- the motion
class Pose:
    """a per-frame local pose source: {bone hash: [(pos, rot, scl)] * LENGTH}"""
    def __init__(self):
        self.t = {}

    def sample(self, h, f):
        v = self.t.get(h)
        return v[f] if v else None


def load(d):
    packs = {p: O.pac_read(os.path.join(d, 'motion', 'body', p + '.pac')) for p, _ in PARTS}
    bones = O.vbn_read(os.path.join(d, 'model', 'body', 'c00', 'model.vbn'))
    return packs, bones


def omos(packs, name):
    """{part: Omo} of an animation"""
    out = {}
    for p, pre in PARTS:
        e = dict(packs[p])
        out[p] = O.Omo(e['FitDuckhuntBody%s%s.omo' % (pre, name)])
    return out


def merged(parts):
    m = O.Omo(parts['main'].encode())
    for p, _ in PARTS[1:]:
        m.nodes += [list(n) for n in parts[p].nodes]
    return m


def build(packs, bones):
    dog, duck = omos(packs, DOG_SRC), omos(packs, DUCK_SRC)
    D, F = merged(dog), merged(duck)
    byname = {n: h for n, _p, h in bones}
    duck_hashes = {n[1] for n in duck[DUCK_PART].nodes}
    pose = Pose()
    # the dog: JumpAerialBack DOG_A - DOG_B, ping-ponged and eased
    for p, _ in PARTS:
        if p == DUCK_PART:
            continue
        for n in dog[p].nodes:
            pose.t[n[1]] = [sample_at(D, n[1], dog_time(f)) for f in range(LENGTH)]
    # the duck: JumpAerialFront frame for frame, its tail faded into its head (all of the duck's bones)
    for n in duck[DUCK_PART].nodes:
        pose.t[n[1]] = [F.sample(n[1], f) for f in range(LENGTH)]
    fade(pose, duck_hashes)
    # DuckTransN (the duck's place on the dog; its parent is the dog's HipN): JumpAerialBack's, on the dog's clock,
    # so the duck rides the dog's rocking where the back double jump has it (on the belly)
    dt = byname['DuckTransN']
    pose.t[dt] = [sample_at(D, dt, dog_time(f)) for f in range(LENGTH)]
    # encode, each part with its source's bones and tracks
    out = {}
    for p, pre in PARTS:
        src = duck[p] if p == DUCK_PART else dog[p]
        o = O.Omo(src.encode())
        o.frames = LENGTH
        o.nodes = []
        for n in src.nodes:
            h = n[1]
            tr = O.tracks(src, h)
            v = pose.t[h]
            o.nodes.append([0, h, b'', [b''] * LENGTH])
            O.set_node(o, h, [x[0] for x in v] if 'pos' in tr else None, [x[1] for x in v] if 'rot' in tr else None,
                       [x[2] for x in v] if 'scl' in tr else None)
        out[p] = ('FitDuckhuntBody%s%s.omo' % (pre, NEW_NAME), o.encode())
    return out, pose, D, F


def world_frac(o, bones, s):
    p = Pose()
    for n in o.nodes:
        p.t[n[1]] = [sample_at(o, n[1], s)]
    return O.world(p, bones, 0)


def fade(pose, hashes):
    for h in hashes:
        v = pose.t[h]
        for i in range(FADE):
            f = LENGTH - FADE + i
            w = (i + 1) / (FADE + 1)
            v[f] = (lerp(v[f][0], v[0][0], w), slerp(v[f][1], v[0][1], w), lerp(v[f][2], v[0][2], w))


# ---------------------------------------------------------------- checks
def steps(o, h, frames):
    """(rotation degrees, translation) between each frame and the next, frames a list (wrapping)"""
    out = []
    for i in range(len(frames)):
        a, b = o.sample(h, frames[i]), o.sample(h, frames[(i + 1) % len(frames)])
        out.append((qangle(a[1], b[1]), dist(a[0], b[0])))
    return out


def check(out, bones, packs):
    """the wrap step of every bone against its largest step inside the loop (sampled from the encoded files)"""
    built = {p: O.Omo(d) for p, (_n, d) in out.items()}
    names = {h: n for n, _p, h in bones}
    ok = True
    rows = []
    for p, o in built.items():
        for n in o.nodes:
            st = steps(o, n[1], list(range(LENGTH)))
            wrap, inner = st[-1], st[:-1]
            mr, mt = max(s[0] for s in inner), max(s[1] for s in inner)
            good = wrap[0] <= mr + 1e-3 and wrap[1] <= mt + 1e-4
            ok &= good
            rows.append((p, names.get(n[1], hex(n[1])), wrap[0], mr, wrap[1], mt, good))
    return ok, rows


def mtable(src, dst):
    d = bytearray(open(src, 'rb').read())
    old = int.from_bytes(d[4 * SLOT:4 * SLOT + 4], 'big')
    d[4 * SLOT:4 * SLOT + 4] = SCRIPT_HASH.to_bytes(4, 'big')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(bytes(d))
    return old


def render(d, out_dir, pose_parts, label):
    import nud_preview as P
    from PIL import Image
    items, bones, bind = P.load(os.path.join(d, 'model', 'body', 'c00'))
    m = O.Omo(pose_parts['main'].encode())
    for p, _ in PARTS[1:]:
        m.nodes += pose_parts[p].nodes
    size = 240
    view = P.fit(P.pose(items, bones, bind, m, 0), 90.0, 1.7)

    def sheet(frames, path):
        imgs = [Image.fromarray(P.label(P.draw(P.pose(items, bones, bind, m, f), size, view, 90.0), '%s %d' % (label, f)))
                for f in frames]
        cols = min(6, len(imgs))
        rows = (len(imgs) + cols - 1) // cols
        s = Image.new('RGB', (cols * size, rows * size))
        for i, im in enumerate(imgs):
            s.paste(im, ((i % cols) * size, (i // cols) * size))
        s.save(path)
        return path
    os.makedirs(out_dir, exist_ok=True)
    return [sheet(list(range(LENGTH - 3, LENGTH)) + [0, 1, 2], os.path.join(out_dir, 'float_wrap.png')),
            sheet(list(range(0, LENGTH, 4)), os.path.join(out_dir, 'float_loop.png'))]


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    d, outd = a[0], a[1]
    png = a[a.index('--render') + 1] if '--render' in a else None
    packs, bones = load(d)
    out, pose, D, F = build(packs, bones)
    for p, _ in PARTS:
        entries = [e for e in packs[p] if e[0] != out[p][0]]
        assert len(entries) == len(packs[p]), 'already has ' + out[p][0]
        path = os.path.join(outd, 'motion', 'body', p + '.pac')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        O.pac_write(path, entries + [out[p]])
        back = dict(O.pac_read(path))
        assert all(back[n] == b for n, b in packs[p]), p + ': an animation changed'
        print('%s: + %s (%d bytes)' % (path, out[p][0], len(out[p][1])))
    old = mtable(os.path.join(d, 'script', 'animcmd', 'body', 'motion.mtable'),
                 os.path.join(outd, 'script', 'animcmd', 'body', 'motion.mtable'))
    print('motion.mtable 0x%X: %08X -> %08X (%s)' % (SLOT, old, SCRIPT_HASH, SCRIPT))
    ok, rows = check(out, bones, packs)
    print('wrap (frame %d -> 0) per bone: rotation step / largest inside (deg), translation step / largest inside'
          % (LENGTH - 1))
    for p, n, wr, mr, wt, mt, good in rows:
        print('  %-11s %-16s %7.3f / %7.3f   %7.4f / %7.4f  %s' % (p, n, wr, mr, wt, mt, 'ok' if good else 'FAIL'))
    print('wrap check:', 'ok' if ok else 'FAIL')
    if png:
        built = {p: O.Omo(b) for p, (_n, b) in out.items()}
        for f in render(d, png, built, 'DuckhuntFloat'):
            print(f)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
