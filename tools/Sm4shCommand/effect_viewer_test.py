#!/usr/bin/env python3
"""The Hitbox Viewer's effects (Sm4shCommand v1.5.0), headless: builds the fighter folders effect_viewer_test.cs reads
and the names / lifetimes it expects (independently, from tools/efc.py and tools/ptcl.py), compiles and runs it.

  python3 tools/Sm4shCommand/effect_viewer_test.py BUILT_DIR WORK_DIR --supamario-base DIR --supamario-build DIR
      --kirby DIR --kirby-pac MAIN.pac --kirby-acmd DIR --brave DIR [--pacman DIR] [--mariod DIR] [--link DIR]
      [--common DIR]

v1.6.3: --pacman / --mariod / --link: real fighter folders (fighter/pacman etc., a full or partial copy; read in place,
never copied into the repository): Pac-Man's visibility groups (VisGroups.txt), part animations and billboard sprites,
his Final Smash bank's original-format textures; every emitter of the given banks drawn without blocks; Dr. Mario's
Cyclone ring and forward air; Link's up special's stripes as ribbons, both facings.

v1.7.1: --common DIR: the game's own common bank (data/effect/common: common.010d0000.efc / .ptcl, model/, trail/; or a
folder above it), read in place (linked, else copied, at WORK/effect/common, outside the repository) instead of the
stand-in (Supamario's bank under the common name): its entries against tools/efc.py + ptcl.py, the fighters' colours
for the common attack arcs / streaks, Dr. Mario's forward-air arc and Pac-Man's jab streak in front of them in both
facings, the texture wraps, rotBasis, the box volume, the XZ plates (the Genesis beam on Link), every emitter drawn
without blocks.

BUILT_DIR: the built Sm4shCommand (SM4SHCommand.exe, SALT.dll, Events.cfg, Tooltips). Supamario: the base folder (Mario's
model, Mario's scripts) and a build (tools/supamario_*_build.py: motion, scripts, effect); Kirby: a folder with model /
motion, the main.pac with the BraveSword animations and the folder with the Kirby sword build's effect.bin; Hero: the
brave folder (effect, script).

v1.6.0 (Level 2) adds the particles (counts on each frame, a particle's path; tools/fx_render.py's simulation as the
reference), the .ptcl textures (tools/ptcl.py), the effect models' frames / colour gain (tools/mta.py) and the trail
textures, written to expect_fx.txt.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import efc as EFC  # noqa: E402
import ptcl as PTCL  # noqa: E402

MONO = '/usr/lib/mono/4.5'
SUPERJUMP = 0x5     # Mario's PtcMarioSuperjumppunch entry: an emitter with a deterministic path (speed 4, gravity, air)
CSC = ['dotnet', '/usr/lib/dotnet/sdk/8.0.134/Roslyn/bincore/csc.dll']


# v1.7.1: common entries the real-bank run names (hit spark, landing / dash smoke, whirlwind, fire puff, spin wind,
# the Gekikara aura, the soccer ball, the attack streak / arcs / impact, the Genesis beam)
COMMON_IDS = [0x1000001, 0x1000006, 0x1000009, 0x100000D, 0x1000011, 0x1000023, 0x1000052, 0x1000072, 0x100008D,
              0x100008E, 0x100008F, 0x1000090, 0x10000A5]


def common_folder(d):
    """the folder with common.010d0000.efc: d itself, d/effect/common, d/common or d/data/effect/common"""
    for c in (d, os.path.join(d, 'effect', 'common'), os.path.join(d, 'common'), os.path.join(d, 'data', 'effect', 'common')):
        if os.path.exists(os.path.join(c, 'common.010d0000.efc')):
            return os.path.abspath(c)
    sys.exit('--common: no common.010d0000.efc in %s' % d)


def arg(a, name):
    return a[a.index(name) + 1]


def copy(src, dst):
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
    elif os.path.exists(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(src, dst)


def lifetime(p, si):
    """the set's play time as the viewer works it out: max over emitters of start + emit start + end + life + random
    life; None when one never stops"""
    best = 0
    ems = [e['data'] for e in p.sets[si]['emitters'] if e['data'] is not None]
    for d in ems:
        one = d[0x2FF] != 0
        start, est, end = (int.from_bytes(d[o:o + 4], 'big', signed=True) for o in (0x448, 0x44C, 0x450))
        life, rnd = (int.from_bytes(d[o:o + 4], 'big', signed=True) for o in (0x4B0, 0x4B4))
        if not one or end >= 0x7FFFFFF or life >= 0x7FFFFFF:
            return None
        best = max(best, max(0, start) + max(0, est) + max(0, end) + max(0, life) + max(0, rnd))
    return best if ems else None


def expect(bank_dir, name, ids):
    e = EFC.Efc(open(os.path.join(bank_dir, name + '.010d0000.efc'), 'rb').read())
    p = PTCL.Ptcl(open(os.path.join(bank_dir, name + '.010d0000.ptcl'), 'rb').read())
    out = []
    for i in ids:
        fl, st, md, _a, _b = e.entries[i & 0xFFFF]
        parts = []
        if st:
            parts.append(p.set_name(st - 1))
        if md:
            parts.append('model ' + e.models[md - 1])
        life = lifetime(p, st - 1) if st else None
        if md and (life is not None or not st):
            # (v1.6.0) a model's animation counts too: a model-only entry plays as long as it
            life = max(life or 0, model_frames(bank_dir, e.models[md - 1])) or None
        out.append('0x%X\t%s\t%d' % (i, ' + '.join(parts), max(1, life) if life is not None else -1))
    return out


def particles(bank_dir, name, ids, frames=30):
    """v1.6.0: what the viewer's particles must come out as, from tools/fx_render.py's own simulation (s4_emitters,
    simulate; its CPU particles, no shaders) of each id's set placed at (0, 5, 2), size 1.5: per emitter whose counts
    don't depend on the random generator (no life / interval random) its live particles on frames 0 .. frames - 1;
    for emitters whose first particle's path doesn't either (point volume, no spread, no random speed, no all-direction
    speed) that particle's place on some frames; texture slot 0 of the first emitter (ptcl.py decode_texture: size,
    mean red / alpha); an effect model's frame count and its first material's colour gain on frame 10 (tools/mta.py)."""
    import fx_render
    import mta as MTA
    import numpy as np
    fx_render.S4_SHADERS = False
    e = EFC.Efc(open(os.path.join(bank_dir, name + '.010d0000.efc'), 'rb').read())
    p = PTCL.Ptcl(open(os.path.join(bank_dir, name + '.010d0000.ptcl'), 'rb').read())
    out = []
    cm = fx_render.call_matrix((0, 5, 2), (0, 0, 0), 1.5)
    for i in ids:
        _fl, st, md, _a, _b = e.entries[i & 0xFFFF]
        if st:
            ems = fx_render.s4_emitters(p, st - 1)
            datas = [x['data'] for x in p.sets[st - 1]['emitters'] if x['data'] is not None]
            for k, (em, d) in enumerate(zip(ems, datas)):
                f = lambda n, d=d: p.field(d, n)    # noqa: E731
                sim = fx_render.simulate(em, (0, cm, 1.5, None), list(range(frames)), seed=k + 1)
                if f('ptcl_life_random') <= 0 and f('emit_interval_random') <= 1:     # (a gap random of 1 adds int(U x 1) = 0)
                    out.append('count\t0x%X\t%d\t%s' % (i, k, ' '.join(str(len(sim[t])) for t in range(frames))))
                if (f('volume_type') == 0 and f('dispersion_angle') == 0 and f('init_velocity_random') == 0
                        and f('figure_velocity') == 0 and not any(a['target'] in (0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 16)
                                                                 for a in p.key_anims(d))):
                    for t in range(frames):
                        if sim[t]:
                            pos = sim[t][0][0]
                            out.append('pos\t0x%X\t%d\t%d\t%.5f %.5f %.5f' % (i, k, t, pos[0], pos[1], pos[2]))
            d0 = datas[0]
            img = p.decode_texture(d0, 0)
            if img is not None:
                out.append('tex\t0x%X\t0\t%d %d %.3f %.3f' % (i, img.shape[1], img.shape[0], img[..., 0].mean(), img[..., 3].mean()))
        if md:
            mdir = os.path.join(bank_dir, 'model', e.models[md - 1])
            om = open(os.path.join(mdir, 'model.omo'), 'rb').read()
            omo_frames = int.from_bytes(om[0x10:0x12], 'big')
            m = MTA.read(open(os.path.join(mdir, 'model.mta'), 'rb').read())
            mat = m['mats'][0]
            gain = [pp for pp in mat['props'] if pp['name'] == 'NU_effColorGain'][0]['values']
            g10 = gain[min(10, len(gain) - 1)]
            out.append('model\t0x%X\t%d\t%d\t0x%08X\t%s' % (i, omo_frames, m['frames'], mat['hash'], ' '.join('%.4f' % x for x in g10)))
    return out


def visibility(model_dir, motion, frames):
    """v1.6.2: what the model's visibility animations (material_anime_face / eye / eyelid.pac, read with tools/omo.py
    pac_read and tools/mta.py read) show on a motion's frames: each track's last key at or before the frame"""
    import omo as OMO
    import mta as MTA
    out = []
    state = {}
    for pac in ('material_anime_face.pac', 'material_anime_eye.pac', 'material_anime_eyelid.pac'):
        path = os.path.join(model_dir, pac)
        if not os.path.exists(path):
            continue
        for name, data in OMO.pac_read(path):
            if name == motion + '.mta':
                for v in MTA.read(data)['vis']:
                    state[v['name']] = v['keys']
    for f in frames:
        for mesh, keys in sorted(state.items()):
            on = keys[0][1] if keys else 0
            for k in keys:
                if k[0] <= f:
                    on = k[1]
            out.append('vis\t%s\t%d\t%s\t%d' % (motion, f, mesh, 1 if on else 0))
    return out


def model_frames(bank_dir, model):
    """an effect model's animation length: the longer of model.omo's frames and model.mta's (the viewer's
    EffectModel.Frames)"""
    mdir = os.path.join(bank_dir, 'model', model)
    n = 0
    if os.path.exists(os.path.join(mdir, 'model.omo')):
        n = int.from_bytes(open(os.path.join(mdir, 'model.omo'), 'rb').read()[0x10:0x12], 'big')
    if os.path.exists(os.path.join(mdir, 'model.mta')):
        n = max(n, int.from_bytes(open(os.path.join(mdir, 'model.mta'), 'rb').read()[8:12], 'big'))
    return n


# ---- v1.7.37: sword trails as the game builds them (cross_f.rpx v288), float32, written from the disassembly -------------
# tick 0x032F6624, the points between two keys 0x032F5F00, the arc point 0x032F5FA8, Terminate 0x032F5DF8, draw 0x032F804C /
# 0x032F84D0 (docs/native-notes.md "The trail's code"); independent of TrailSim.cs, compared with it row by row
def trail_reference(blades, blur, end_frame, fade_frames):
    """blades: [(A, B)] one a game frame (None: no blade); Terminate on end_frame (before that frame's tick). Returns
    [(frame, fade, [(A, B, t, u)])], each frame's drawn points newest first."""
    import numpy as np
    f = np.float32
    cap = blur * 16 + 1
    ring = [None] * cap        # [A, B, count, dt, link]
    st = {'cur': -1, 'keys': 0, 'fade': f(1), 'slide': f(0), 'left': f(0), 'per': f(0), 'fading': False, 'dead': False}

    def acos_c(c):
        if not np.isfinite(c):
            return None
        return f(np.arccos(f(min(max(c, f(-1)), f(1)))))

    def divisions(angle, step):
        if angle < f(0.049087387) or step < f(0.125):
            return 0
        if angle < f(0.09817477) or step < f(0.25):
            return 1
        if angle < f(0.19634955) or step < f(0.5):
            return 3
        if angle < f(0.3926991) or step < f(1):
            return 7
        return 15

    def mid(a, b):
        va, vb = a[1] - a[0], b[1] - b[0]
        dot = f(np.dot(vb, va))
        ln = f(np.sqrt(f(np.dot(vb, vb)) * f(np.dot(va, va))))
        with np.errstate(all='ignore'):
            c = f(dot / ln)
        ac = acos_c(c)
        h = f(0) if ac is None else f(ac * f(0.5))
        if abs(h) < f(0.001):
            return [(b[0] + a[0]) * f(0.5), (b[1] + a[1]) * f(0.5), a[2], f(0), -1]
        if abs(dot) > f(0.9997):
            n = vb * f(0.5) + va * f(0.5)
        else:
            th = f(np.arccos(f(abs(dot))))
            s = f(np.sin(f(0.5) * th))
            wb = -s if dot < 0 else s
            n = (vb * wb + va * s) * f(f(1) / f(np.sin(th)))
        l2 = f(np.dot(n, n))
        if l2 != 0:
            n = n * f(f(1) / f(np.sqrt(l2)))
        sh, ch = f(np.sin(h)), f(np.cos(h))
        out = []
        for e in (0, 1):
            k = f(f(np.sqrt(f(np.dot(a[e] - b[e], a[e] - b[e])))) * f(0.5) / sh)
            k = f(k - k * ch)
            out.append(n * k + (b[e] + a[e]) * f(0.5))
        return [out[0], out[1], a[2], f(0), -1]

    def fill(hi, lo):
        if hi - lo <= 1:
            return
        m = (hi + lo) // 2
        ring[m % cap] = mid(ring[hi % cap], ring[lo % cap])
        fill(hi, m)
        fill(m, lo)

    def tick(A, B):
        s = f(1)
        if st['fading'] and st['left'] != 0:
            st['left'] = f(st['left'] - s / f(60))
            if st['left'] <= 0:
                st['dead'] = True
                return
            st['fade'] = f(st['fade'] - st['per'] * s)
            st['slide'] = f(st['slide'] + st['per'] * s)
        if st['cur'] < 0:
            st['cur'], st['keys'] = 0, 1
            ring[0] = [A, B, 1, s, -1]
            return
        pk = ring[st['cur']]
        if np.array_equal(pk[0], A) and np.array_equal(pk[1], B):
            return
        p, c = pk[1] - pk[0], B - A
        with np.errstate(all='ignore'):
            cs = f(f(np.dot(p, c)) / f(np.sqrt(f(np.dot(p, p)) * f(np.dot(c, c)))))
        ang = acos_c(cs)
        n = divisions(f(0) if ang is None else ang, s)
        f0, end, k, newer, keys = s, f(blur - 1), st['cur'], -1, 2
        while True:
            if f0 == end:
                st['keys'] = keys
                ring[k][4], ring[k][2] = -1, 1
                break
            if f0 > end:
                st['keys'] = keys - 1
                if newer < 0:
                    st['dead'] = True
                    return
                ring[newer][4], ring[newer][2] = -1, 1
                break
            f0 = f(f0 + ring[k][3])
            if ring[k][4] < 0:
                st['keys'] = keys
                break
            newer, k, keys = k, ring[k][4], keys + 1
        prev = st['cur']
        idx = (prev + n + 1) % cap
        st['cur'] = idx
        ring[idx] = [A, B, n + 1, s, prev]
        if n:
            fill(idx + cap, idx + cap - (n + 1))

    def rows():
        if st['dead'] or st['cur'] < 0 or st['keys'] < 2:
            return []
        total, count, k = f(0), 0, st['cur']
        while k >= 0:
            if ring[k][4] >= 0:
                total = f(total + ring[k][3])
            count += ring[k][2]
            k = ring[k][4]
        if count < 2:
            return []
        it, ib = f(f(1) / total), f(f(1) / f(blur - 1))
        t, pp, k, out = f(0), st['slide'], st['cur'], []
        while k >= 0:
            key = ring[k]
            dt, dp = f(it * key[3] / f(key[2])), f(key[3] * ib / f(key[2]))
            for j in range(key[2]):
                sl = ring[(k - j) % cap]
                out.append((sl[0], sl[1], t, f(1) - min(pp, f(1))))
                t, pp = f(t + dt), f(pp + dp)
            k = key[4]
        return out

    res = []
    for g, ab in enumerate(blades):
        if g == end_frame:
            st['left'], st['fading'], st['per'] = f(f(fade_frames) / f(60)), True, f(f(1) / f(fade_frames))
        if st['dead']:
            break
        if ab is not None:
            tick(np.array(ab[0], dtype=f), np.array(ab[1], dtype=f))
        if st['dead']:
            break
        res.append((g, st['fade'], rows()))
    return res


def trail_expect(path):
    """A blade turning about its hilt (0, 10, 0) in the Y-Z plane (1.5 to 14.4 out, Kirby's BraveSword17 offsets), its
    turn each frame picking 0 / 1 / 3 / 7 / 15 points between keys, a still frame (no key), blur 7, Terminate(4) on frame
    13. Writes the inputs and the game's points for TrailSim to match."""
    import numpy as np
    turns = [0, 5, 10, 20, 30, 40, 40, 40, 0, 0, 25, 12, 3, 2, 1, 6, 8]
    blades, deg = [], 0.0
    for t in turns:
        deg += t
        r = np.radians(deg)
        d = np.array([0, np.cos(r), np.sin(r)], dtype=np.float32)
        hilt = np.array([0, 10, 0], dtype=np.float32)
        blades.append((hilt + d * np.float32(1.5), hilt + d * np.float32(14.4)))
    blur, end, fade = 7, 13, 4
    out = ['trail %d %d %d' % (blur, end, fade)]
    for g, (a, b) in enumerate(blades):
        out.append('in %d %s' % (g, ' '.join('%.9g' % x for x in list(a) + list(b))))
    for g, fd, rs in trail_reference(blades, blur, end, fade):
        out.append('frame %d %.9g %d' % (g, fd, len(rs)))
        for a, b, t, u in rs:
            out.append('row ' + ' '.join('%.9g' % x for x in list(a) + list(b) + [t, u]))
    open(path, 'w').write('\n'.join(out) + '\n')
    return path


def main():
    a = sys.argv[1:]
    built, work = a[0], a[1]
    if '--trails-only' in a:
        # v1.7.37: the trail check alone (no fighter folders): TrailSim against the game's formula
        shutil.rmtree(work, ignore_errors=True)
        os.makedirs(work)
        exp_trail = trail_expect(os.path.abspath(os.path.join(work, 'expect_trail.txt')))
        test = os.path.join(work, 'run')
        copy(built, test)
        refs = ['-r:SALT.dll', '-r:SM4SHCommand.exe', '-r:FastColoredTextBox.dll'] + ['-r:%s/%s.dll' % (MONO, n) for n in (
            'mscorlib', 'System', 'System.Core', 'System.Windows.Forms', 'System.Drawing')]
        subprocess.check_call(CSC + ['-nologo', '-out:EvTest.exe', '-nostdlib'] + refs +
                              [os.path.join(HERE, 'effect_viewer_test.cs')], cwd=test)
        cmd = ['mono', 'EvTest.exe', 'Events.cfg', '-', '-', 'trails=%s' % exp_trail]
        if not os.environ.get('DISPLAY') and shutil.which('xvfb-run'):
            cmd = ['xvfb-run', '-a'] + cmd
        sys.exit(subprocess.run(cmd, cwd=test).returncode)
    fighters = os.path.join(work, 'fighter')
    shutil.rmtree(work, ignore_errors=True)
    sm = os.path.join(fighters, 'supamario')
    base, build = arg(a, '--supamario-base'), arg(a, '--supamario-build')
    for sub in ('model', 'motion', 'script', 'effect'):
        copy(os.path.join(base, sub), os.path.join(sm, sub))
    for sub in ('motion', 'script', 'effect'):
        copy(os.path.join(build, sub), os.path.join(sm, sub))
    kb = os.path.join(fighters, 'kirby')
    copy(os.path.join(arg(a, '--kirby'), 'model'), os.path.join(kb, 'model'))
    copy(arg(a, '--kirby-pac'), os.path.join(kb, 'motion', 'body', 'main.pac'))
    copy(os.path.join(arg(a, '--kirby-acmd'), 'effect.bin'), os.path.join(kb, 'script', 'animcmd', 'body', 'effect.bin'))
    copy(os.path.join(arg(a, '--kirby-acmd'), 'motion.mtable'), os.path.join(kb, 'motion', 'body', 'motion.mtable'))
    br = os.path.join(fighters, 'brave')
    copy(arg(a, '--brave'), br)
    lines = expect(os.path.join(sm, 'effect', 'supamario'), 'supamario',
                   [0x341002F, 0x3410034, 0x3410056, 0x3410031, 0x341002C, 0x341000B])
    lines += expect(os.path.join(br, 'effect', 'brave'), 'brave', [0x32C0025, 0x32C000F])
    lines += expect(os.path.join(br, 'effect', 'brave'), 'brave', [0x3450078 & 0xFFFF])
    lines[-1] = '0x3450078\t' + lines[-1].split('\t', 1)[1]
    exp = os.path.join(work, 'expect.txt')
    open(exp, 'w').write('\n'.join(lines) + '\n')
    fx = particles(os.path.join(sm, 'effect', 'supamario'), 'supamario',
                   [0x341002F, 0x3410031, 0x3410040, 0x3410057, 0x3410034, 0x3410049, 0x3410000 + SUPERJUMP])
    # v1.6.1: a stand-in common bank where the game keeps it (data/effect/common next to data/fighter: WORK/effect/common):
    # the game's own common.010d0000.* aren't in this repository, so Supamario's bank is copied under the common name
    # (the lookup, loading and drawing are what's tested; ids 0x0100nnnn then mean his entries nnnn)
    smfx = os.path.join(sm, 'effect', 'supamario')
    common = os.path.join(work, 'effect', 'common')
    real_common = None
    if '--common' in a:
        # v1.7.1: the game's own bank (game files: never in the repository), linked where the game keeps it, else copied
        real_common = common_folder(arg(a, '--common'))
        os.makedirs(os.path.dirname(common), exist_ok=True)
        try:
            os.symlink(real_common, common, target_is_directory=True)
        except OSError:
            copy(real_common, common)
        exp_common = os.path.join(work, 'expect_common.txt')
        open(exp_common, 'w').write('\n'.join(expect(real_common, 'common', COMMON_IDS)) + '\n')
    else:
        os.makedirs(common, exist_ok=True)
        for ext in ('efc', 'ptcl'):
            shutil.copy(os.path.join(smfx, 'supamario.010d0000.' + ext), os.path.join(common, 'common.010d0000.' + ext))
        copy(os.path.join(smfx, 'model'), os.path.join(common, 'model'))
    fx += visibility(os.path.join(sm, 'model', 'body', 'c00'), 'FitMarioBodyMainF00DamageHi1', (0, 3, 11))
    exp_fx = os.path.join(work, 'expect_fx.txt')
    open(exp_fx, 'w').write('\n'.join(fx) + '\n')
    print('expect_fx: %d lines (%d counts, %d positions)' % (len(fx), sum(x.startswith('count') for x in fx),
                                                            sum(x.startswith('pos') for x in fx)))
    for l in lines:
        print('expect', l)
    test = os.path.join(work, 'run')
    copy(built, test)
    src = os.path.join(HERE, 'effect_viewer_test.cs')
    refs = ['-r:SALT.dll', '-r:SM4SHCommand.exe', '-r:FastColoredTextBox.dll'] + ['-r:%s/%s.dll' % (MONO, n) for n in (
        'mscorlib', 'System', 'System.Core', 'System.Windows.Forms', 'System.Drawing')]
    subprocess.check_call(CSC + ['-nologo', '-out:EvTest.exe', '-nostdlib'] + refs + [src], cwd=test)
    # (Runtime and the Viewport are WinForms: an X display, xvfb-run when there's none)
    cmd = ['mono', 'EvTest.exe', 'Events.cfg', fighters, exp, exp_fx]
    # v1.6.3: the user's own fighter folders (game files: never copied into the repository; read where they are)
    for k in ('pacman', 'mariod', 'link'):
        if '--' + k in a:
            cmd.append('%s=%s' % (k, os.path.abspath(arg(a, '--' + k))))
    if real_common:
        cmd += ['common=%s' % common, 'commonexp=%s' % exp_common]
    cmd.append('trails=%s' % trail_expect(os.path.abspath(os.path.join(work, 'expect_trail.txt'))))
    cmd.append('visgroups=%s' % os.path.join(HERE, 'SM4SHCommand', 'VisGroups.txt'))
    if not os.environ.get('DISPLAY') and shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a'] + cmd
    r = subprocess.run(cmd, cwd=test)
    sys.exit(r.returncode)


if __name__ == '__main__':
    main()
