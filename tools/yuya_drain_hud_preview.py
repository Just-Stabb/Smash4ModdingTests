#!/usr/bin/env python3
"""Animated previews of Yuya's drain HUD (fighters/yuya/README.md "Drain HUD"), every frame from the real parts: his
MSC run in tools/yuya_msc_test.py's interpreter (the drain, the gray health, VAR_16 - VAR_19, both percents), the
executable's cave (tools/yuya_drain_hud_cave.c) run in unicorn on those values (which clip, which frame, which glyphs,
which alpha), and the damage panels drawn by tools/flx_render.py from a dmg folder built with
`tools/yuya_drain_hud.py build ... --preview` (the real dmg.flx art; run-time textures such as portraits and name
plates are grey boxes).

  python3 tools/yuya_drain_hud_preview.py YUYA.mscsb TICO.mscsb YUYA.c TICO.c EXE.rpx DMG_DIR OUT_DIR [SCENARIO...]

Scenarios (60 fps game time; all by default):
  1 1v1 full drain (8 ticks, ended by Yuya's throw, the 180-frame delay, the recovery); also a 2x slow-motion copy
    and one tick close up (3x zoom, 6x slow motion: s1_one_tick_zoom3x_slowmo6x)
  2 Yuya hit mid-recovery (the gray lost at once)
  3 the drain cut by the Stand turning on (the gray kept, recovered after the delay)
  4 four players, Yuya (P1) draining P3
  5 a 3-digit victim and a 0% Yuya (no gray: it can't take him below 0%)
  6 four players, Yuya (P4) draining P1 (the victim three panels away); also its tick close up
  7 1v1, Yuya (P1) left of his victim (P2)
  8 eight players, Yuya (P3) draining P8
A 1v1 (and 3 players) is drawn in dmg_4, the layout a normal 4-player Smash shows (the panel's layout count +0xA0 is 4:
the user's clip); 8 players in dmg_8.
Writes sN_*.mp4 (60 fps, H.264, when ffmpeg is there), .webp (60 fps) and .gif (30 fps: GIF's delays are in 1/100 s),
and sN_still.png (a frame mid-tick).
"""
import fnmatch
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flx  # noqa: E402
import flx_render as FR  # noqa: E402

SCALE = 0.75
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'


class Movie(FR.Movie):
    """flx_render's Movie with per-path alpha (the cave's colour calls)"""
    alpha = {}

    def ops(self, sprite=0, frame=0, over=None, m=(1, 0, 0, 1, 0, 0), ct=FR.IDENT_CT, blend=0, path='', depth=0):
        f, over = self.f, over or {}
        if isinstance(frame, str):
            frame = f.sprite_labels(sprite)[frame]
        out = []
        if depth > 32:
            return out
        for pi in reversed(f.frame_key(sprite, frame).places):
            p = f.places[pi]
            if p.kind in (flx.KIND_IMAGE, flx.KIND_TEXT):
                if p.kind == flx.KIND_TEXT:
                    continue
                r = f.infos[p.info]
                img = self.image(p.char)
                ih, iw = img.shape[:2]
                out.append((p.char, FR._mul(m, (r.w / iw, 0, 0, r.h / ih, r.x, r.y)), ct, blend))
            else:
                name = f.instance_name(p) or '#%d' % p.char
                cpath = (path + '/' if path else '') + name
                cm = FR._mul(m, f.transforms[p.xform].game_matrix()) if p.xform != flx.NONE16 else m
                cc = FR._ctx(ct, f.colors[p.color]) if p.color != flx.NONE16 else ct
                for k, a in self.alpha.items():
                    if fnmatch.fnmatchcase(cpath, k):
                        cc = (cc[0] * np.array([1, 1, 1, a], np.float32), cc[1])
                cf = self._child_frame(sprite, frame, p, cpath, over)
                if cf is None:
                    continue
                out += self.ops(p.char, cf, over, cm, cc, p.blend or blend, cpath, depth + 1)
        return out


# ------------------------------------------------------------------------------------------------ the cave
class Cave:
    """the executable's cave over fake panels: slot i = fighter entry i = fighter-table entry i (Yuya's kind 0x4A), all
    live (panel i = dmg_(i+1)), the panel's layout count (+0xA0, the root label dmg_n the game shows) `layout`"""

    def __init__(self, exe, kinds, layout):
        import kind_expand as K
        import kind_expand_test as KT
        import yuya_drain_hud_cave as C
        from unicorn.ppc_const import UC_PPC_REG_MSR, UC_PPC_REG_FPR1
        _w, info = C.build_all(K.Image(exe))
        self.syms = info['syms']
        e = self.e = KT.Emu(exe)
        e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
        atoms, self.children = {}, {}

        def intern(e_):
            n = bytes(e_.mu.mem_read(e_.r(4), e_.r(5))).decode()
            atoms.setdefault(n, 0x7000 + len(atoms))
            return atoms[n]

        def find(e_):
            atom = e_.w(e_.r(4))
            name = [k for k, v in atoms.items() if v == atom][0]
            return self.children.get((e_.r(3), name), 0)
        for a, fn in ((0x032CB1B8, intern), (0x032CCAA0, find), (0x032CDFFC, lambda e_: None),
                      (0x032CCC44, lambda e_: None), (0x032CDF80, lambda e_: None),
                      (self.syms['yd_prev'], lambda e_: 0)):
            e.stub(a, fn)
        e.setw(0x102FCAA4, e.alloc(0x40, b'\0'))
        self.vals = {}
        gf = e.alloc(0x10, b'\0')

        def get_float(e_):
            v = self.vals.get((e_.r(3), e_.r(4)), 0.0)
            e_.mu.reg_write(UC_PPC_REG_FPR1, struct.unpack('>Q', struct.pack('>d', v))[0])
        e.stub(gf, get_float)
        self.panel = e.alloc(0x186D0, b'\0')
        e.setw(self.panel + 0xA0, layout)
        fm = e.alloc(0x100, b'\0')
        e.setw(0x102F7024, fm)
        e.setw(fm + 0x18, len(kinds))
        tab, ents, holder = e.alloc(0x20, b'\0'), e.alloc(0x76B0 * 8, b'\0'), e.alloc(0x10, b'\0')
        e.setw(tab, ents)
        e.setw(tab + 8, len(kinds))
        e.setw(holder, tab)
        e.setw(0x1035184C, holder)
        self.wm = []
        for i, kind in enumerate(kinds):
            slot = self.panel + 0xC0 + 0x30C0 * i
            e.mu.mem_write(slot, struct.pack('>h', i))
            e.mu.mem_write(slot + 0xA, bytes([kind]))
            e.mu.mem_write(slot + 0x250, struct.pack('>f', 1.0))
            root = e.alloc(0x100, b'\0')
            e.setw(slot + 0x5C, root)
            fe, obj, acc, wm, vt = (e.alloc(n, b'\0') for n in (0x2000, 0x40, 0x40, 0x40, 0x200))
            e.setw(fm + 0x24 + 4 * i, fe)
            e.setw(fe + 0xDB4, 1)
            e.setw(fe + 0xDC0, obj)
            e.setw(obj + 4, kind)
            e.setw(obj + 0xC, acc)
            e.setw(acc + 0x28, wm)
            e.setw(wm, vt)
            e.setw(vt + 0x44, gf)
            e.setw(ents + 0x76B0 * i + 0xC, acc)
            e.mu.mem_write(ents + 0x76B0 * i + 0x1E, bytes([4]))
            dh, row, sp = e.alloc(0x100, b'\0'), e.alloc(0x100, b'\0'), e.alloc(0x100, b'\0')
            self.children[(root, 'yydh_mc')] = dh
            self.children[(root, 'yydhrib_mc')] = sp
            self.children[(sp, 'yydhribfx_mc')] = e.alloc(0x100, b'\0')
            self.children[(dh, 'yydhnum_mc')] = row
            for g in range(7):
                self.children[(row, 'yydhg%d_mc' % g)] = e.alloc(0x100, b'\0')
            self.wm.append(wm)
        self.n = len(kinds)

    def frame(self, yuya, hud):
        """the cave's tables after one panel update with Yuya (slot `yuya`)'s VAR_16 - VAR_19 = hud"""
        self.vals.clear()
        for k, v in enumerate(hud):
            self.vals[(self.wm[yuya], 0x0F000310 + k)] = float(v)
        self.e.call(self.syms['yd_panel_hook'], self.panel, 0, 0, 0, count=4000000)
        s, e = self.syms, self.e
        out = []
        for i in range(self.n):
            out.append(dict(span=e.w(s['yd_rib_frame'] + 4 * i), rib=e.w(s['yd_rib_k'] + 4 * i),
                            rib_alpha=e.w(s['yd_rib_alpha'] + 4 * i),
                            glyphs=list(e.mu.mem_read(s['yd_glyph'] + 7 * i, 7)),
                            text_alpha=e.w(s['yd_text_alpha'] + 4 * i), alpha=e.w(s['yd_alpha'] + 4 * i)))
        return out


# ------------------------------------------------------------------------------------------------ the MSC
def msc(paths):
    import yuya_msc_test as T
    return T


class Sim:
    """Yuya's MSC in the interpreter: Yuya drains the fighter-table entry `victim`"""

    def __init__(self, T, paths, own, victim, vdmg):
        self.T = T
        y = self.y = T.spec_yuya(paths[0], paths[2], on=0.0)
        y.own = own
        self.s = victim
        y.floats[T.POS + 4 * victim + 3] = 1.0
        y.floats[T.POS + 4 * victim], y.floats[T.POS + 4 * victim + 1] = 30.0, 0.0
        y.floats[T.SLOTIN + 0x20 * (victim + 3) + 0x17] = vdmg

    def start(self):
        self.y.floats[self.T.VAR + 7], self.y.floats[self.T.VAR + 6] = 13.0, float(self.s)

    def step(self):
        self.y.calls = []
        self.y.run('func_82')

    def hud(self):
        return [self.y.floats.get(0x0F000310 + k, 0.0) for k in range(4)]

    def victim_dmg(self):
        return self.y.floats[self.T.SLOTIN + 0x20 * (self.s + 3) + 0x17]

    def mode(self):
        return self.y.var(7)


# ------------------------------------------------------------------------------------------------ drawing
def digits(path, n):
    n = max(0, min(999, int(n)))
    s = str(n)
    over = {'%s/num_mc' % path: 'num_%d' % len(s)}
    for k, ch in enumerate(reversed(s)):
        over['%s/num_mc/col_%d/*' % (path, k + 1)] = 'num_' + ch
    return over


HIDE = ('*/shtdwn_mc', '*/ko_mc', '*/score_mc', '*/sp_mc', '*/mnd_mc', '*/lv_mc')


def state_key(layout, pcts, cave):
    return (layout, tuple(int(p) for p in pcts), tuple((c['span'], c['rib'], c['rib_alpha'], tuple(c['glyphs']),
                                                        c['text_alpha'], c['alpha']) for c in cave))


def draw(mv, layout, pcts, cave, crop, scale=None):
    over = {k: '-' for k in HIDE}
    for i in range(len(pcts), 8):
        over['dmg_%d' % (i + 1)] = '-'          # no player: the game hides the panel
    alpha = {}
    for i, (p, c) in enumerate(zip(pcts, cave)):
        path = 'dmg_%d' % (i + 1)
        over.update(digits(path, p))
        over['%s/yydhrib_mc' % path] = c['span'] - 1
        over['%s/yydhrib_mc/yydhribfx_mc' % path] = c['rib'] - 1
        alpha['%s/yydhrib_mc' % path] = c['rib_alpha'] / 100.0
        for g in range(7):
            over['%s/yydh_mc/yydhnum_mc/yydhg%d_mc' % (path, g)] = c['glyphs'][g] - 1
        alpha['%s/yydh_mc' % path] = c['alpha'] / 100.0
        alpha['%s/yydh_mc/yydhnum_mc' % path] = c['text_alpha'] / 100.0
    mv.alpha = alpha
    im = mv.render(0, layout, over, scale or SCALE, (48, 64, 80, 255))
    return im.crop(crop)


def label(im, title, lines, fno, font, small):
    w, h = im.size
    out = Image.new('RGB', (w, h + 64), (20, 24, 34))
    out.paste(im.convert('RGB'), (0, 64))
    d = ImageDraw.Draw(out)
    d.text((10, 6), title, font=font, fill=(235, 235, 240))
    d.text((10, 34), '  |  '.join(lines), font=small, fill=(190, 200, 215))
    d.text((w - 150, 6), 'frame %4d  %5.2f s' % (fno, fno / 60.0), font=small, fill=(150, 160, 175))
    return out


# ------------------------------------------------------------------------------------------------ scenarios
SCEN = {
    # n: (title, kinds (slot order), Yuya's slot, the victim's, (Yuya's %, the victim's), ticks, the others' %)
    1: ('1v1 full drain', [0x01, 0x4A], 1, 0, (38.0, 47.0), 8, {}),
    2: ('Yuya hit mid-recovery', [0x01, 0x4A], 1, 0, (38.0, 47.0), 8, {}),
    3: ('drain cut by the Stand turning on', [0x01, 0x4A], 1, 0, (38.0, 47.0), 3, {}),
    4: ('four players: Yuya (P1) drains P3', [0x4A, 0x01, 0x05, 0x07], 0, 2, (61.0, 22.0), 5, {1: 74.0, 3: 12.0}),
    5: ('3-digit victim, 0% Yuya', [0x01, 0x4A], 1, 0, (0.0, 145.0), 6, {}),
    6: ('four players: Yuya (P4) drains P1, three panels away', [0x01, 0x05, 0x07, 0x4A], 3, 0, (54.0, 33.0), 5,
        {1: 88.0, 2: 15.0}),
    7: ('1v1: Yuya (P1) left of his victim (P2)', [0x4A, 0x01], 0, 1, (21.0, 64.0), 5, {}),
    8: ('eight players: Yuya (P3) drains P8', [0x01, 0x05, 0x4A, 0x07, 0x04, 0x02, 0x03, 0x06], 2, 7, (40.0, 71.0), 5,
        {0: 12.0, 1: 130.0, 3: 5.0, 4: 47.0, 5: 99.0, 6: 63.0}),
}


LAYOUT = {1: 4, 2: 4, 3: 4, 5: 4, 7: 4}    # the root label dmg_n the game shows (else the player count)


def scenario(n, T, paths):
    """[(caption, [percents], hud, mode)] a frame each, the player kinds, Yuya's slot, the layout, the title, the
    frame the first tick's effect starts on"""
    frames = []
    title, kinds, ys, vs, (own, vd), ticks, others = SCEN[n]
    sim = Sim(T, paths, own, vs, vd)
    t = 0

    def run(k, what):
        nonlocal t
        for _ in range(k):
            sim.step()
            pc = [0.0] * len(kinds)
            for i, v in others.items():
                pc[i] = v
            pc[ys], pc[vs] = sim.y.own, sim.victim_dmg()
            frames.append((what, pc, sim.hud(), sim.mode()))
            t += 1
    run(20, 'Yuya\'s footprints have caught the victim')
    sim.start()
    run(ticks * 20, 'the drain: 0.8% a tick (20 frames) into the victim; Yuya at 0%: no gray to take' if n == 5 else
        'the drain: 0.8% a tick (20 frames) from the victim to Yuya, 0.8% gray on Yuya')
    if n == 3:
        sim.y.floats[T.VAR] = 1.0
        run(12, 'the Stand turns on: the drain stops (the gray stays)')
        run(180 + 30 + 40, 'gray: 180 frames after the last tick, then 0.2% a frame back')
    else:
        sim.y.shift(0x3E)
        sim.y.shift(0)
        if n == 5:
            run(90, 'Yuya at 0%: no gray (it can\'t take him below 0%)')
        elif n == 2:
            run(180 + 12, 'the drain ended (Yuya\'s throw): the 180-frame delay, then the recovery')
            sim.y.own += 9.0
            sim.y.shift(0x45)
            run(6, 'Yuya hit (+9%): the gray is lost at once')
            sim.y.shift(0)
            run(60, 'the gray is gone')
        elif n in (1, 4):
            g = ticks * 0.8
            run(180 + int(g / 0.2) + 40, 'the drain ended (Yuya\'s throw): the 180-frame delay, then 0.2% a frame')
        else:
            run(60, 'the drain ended (Yuya\'s throw)')
    first = next(k for k, fr in enumerate(frames) if fr[2][0] >= 1)
    return frames, kinds, ys, 'dmg_%d' % LAYOUT.get(n, len(kinds)), '%d  %s' % (n, title), first


def layout_x(mv, layout):
    """the panels' x (root units) in a layout"""
    f = mv.f
    k = f.frame_key(0, f.sprite_labels(0)[layout])
    out = {}
    for pi in k.places:
        nm = f.instance_name(f.places[pi])
        if nm and nm.startswith('dmg_'):
            out[int(nm[4:]) - 1] = f.transforms[f.places[pi].xform].matrix()[4]
    return out


def _save(ims, base, fps, gif=True):
    """ims (PIL) -> base.mp4 (fps, when ffmpeg is there), .webp, .gif (at most 30 fps); the paths"""
    outs = []
    tmp = tempfile.mkdtemp(prefix='.frames_', dir=os.path.dirname(base))
    try:
        for k, im in enumerate(ims):
            im.save(os.path.join(tmp, '%05d.png' % k))
        if shutil.which('ffmpeg'):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i',
                            os.path.join(tmp, '%05d.png'), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264',
                            '-pix_fmt', 'yuv420p', '-crf', '16', base + '.mp4'], check=True)
            outs.append(base + '.mp4')
    finally:
        shutil.rmtree(tmp)
    if fps == 60:
        durs = [17 if k % 3 != 2 else 16 for k in range(len(ims))]
    else:
        durs = int(round(1000.0 / fps))
    ims[0].save(base + '.webp', save_all=True, append_images=ims[1:], duration=durs, loop=0, quality=82, method=4)
    outs.append(base + '.webp')
    if gif:
        step = 2 if fps > 30 else 1
        g = [im.convert('P', palette=Image.ADAPTIVE, colors=255) for im in ims[::step]]
        d = [30 if k % 3 else 40 for k in range(len(g))] if fps == 60 else int(round(100.0 / fps)) * 10
        g[0].save(base + '.gif', save_all=True, append_images=g[1:], duration=d, loop=0)
        outs.append(base + '.gif')
    return outs


def make(n, T, paths, exe, dmg, out_dir, slow=False, zoom=False):
    frames, kinds, ys, layout, title, first = scenario(n, T, paths)
    cave = Cave(exe, kinds, int(layout[4:]))
    mv = Movie(dmg)
    crop = (int(250 * SCALE), int(780 * SCALE), int(1670 * SCALE), int(1080 * SCALE)) if layout == 'dmg_2' else \
        (0, int(780 * SCALE), int(1920 * SCALE), int(1080 * SCALE))
    font = ImageFont.truetype(FONT, 22)
    small = ImageFont.truetype(FONT, 15)
    cache = {}
    ims = []
    cv = []
    for fno, (what, pc, hud, mode) in enumerate(frames):
        c = cave.frame(ys, hud)
        cv.append(c)
        key = state_key(layout, pc, c)
        if key not in cache:
            cache[key] = draw(mv, layout, pc, c, crop)
        g = hud[3] / 10.0
        lines = [what, 'Yuya %d%%  gray %.1f' % (int(pc[ys]), g)]
        ims.append(label(cache[key], title, lines, fno, font, small))
    slug = title.split('  ')[1].replace(' ', '_')
    for a_, b_ in ((':', ''), ('(', ''), (')', ''), (',', ''), ('%', 'pc'), ('\'', '')):
        slug = slug.replace(a_, b_)
    base = os.path.join(out_dir, 's%d_%s' % (n, slug))
    outs = _save(ims, base, 60)
    ims[first + 24].save(base + '_still.png')
    outs.append(base + '_still.png')
    if slow:
        outs += _save(ims, base + '_slowmo_2x', 30, gif=False)
    if zoom:
        outs += tick_zoom(n, mv, layout, frames, cv, first, base, title, font, small)
    return outs, len(frames), len(cache)


def tick_zoom(n, mv, layout, frames, cv, first, base, title, font, small, z=3.0, slow=6):
    """the first tick's 50 frames close up (z x the preview's scale) and slow (slow x: 60 / slow fps), cropped to the
    two panels' percents: the ribbon leaving the victim's and arriving at Yuya's"""
    xs = layout_x(mv, layout)
    _t, kinds, ys, vs = SCEN[n][:4]
    sc = SCALE * z
    x0 = min(xs[ys], xs[vs]) - 150
    x1 = max(xs[ys], xs[vs]) + 200
    crop = (int(x0 * sc), int(860 * sc), int(x1 * sc), int(1040 * sc))
    ims = []
    for fno in range(first, first + 50):
        what, pc, hud, mode = frames[fno]
        im = draw(mv, layout, pc, cv[fno], crop, sc)
        k = (int(hud[0]) + 1) // 2
        lines = ['one tick, %dx zoom, %dx slow motion' % (z, slow), 'effect frame %d of 50 (anm frame %d of 25)' % (
            int(hud[0]), k), 'P%d -> P%d (Yuya)' % (vs + 1, ys + 1)]
        ims.append(label(im, title, lines, fno, font, small))
    return _save(ims, base + '_one_tick_zoom3x_slowmo%dx' % slow, 60 // slow)


def main():
    a = sys.argv[1:]
    if len(a) < 7:
        sys.exit(__doc__)
    paths, exe, dmg, out = a[:4], a[4], a[5], a[6]
    which = [int(x) for x in a[7:]] or sorted(SCEN)
    os.makedirs(out, exist_ok=True)
    T = msc(paths)
    for n in which:
        outs, nf, nr = make(n, T, paths, exe, dmg, out, slow=n == 1, zoom=n in (1, 6))
        print('scenario %d: %d frames (%d drawn), %s' % (n, nf, nr, ' '.join(outs)))


if __name__ == '__main__':
    main()
