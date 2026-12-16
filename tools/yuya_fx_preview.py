#!/usr/bin/env python3
"""Previews of Highway Star's Stand effects (fighters/yuya/README.md "Effects"): the aura on his pose and the Stand
on / off flashes, ours (the built bank) next to the first build's and next to ASBR's data drawn directly.

  python3 -I tools/yuya_fx_preview.py aura NEW_EFFECT_DIR OLD_EFFECT_DIR ECMN_XFBIN TICO_VBN TICO_MAIN_PAC OUT_DIR
  python3 -I tools/yuya_fx_preview.py flash NEW_PTCL OLD_PTCL ECMN_XFBIN OUT_DIR

aura: EffYuyaStandAura (model.nud) of each bank on Highway Star's skeleton (model.vbn, his motions' main.pac), drawn
the way tico.c calls it (the new one on RotN, joint 0x7D1; the old on HipN, 0x7D2) at his size 1.15, front and side
views, plus the ASBR reference: ecmn_stand_aura00's meshes placed on 4hws01t0 at its rest place (0, 1, 102.5) cm by
ASBR's own numbers (mesh bone z -80, loop trall (0, 0, -50) x 0.6, standAuraScale 0.8; Z up -> Smash by
xfbin_skeleton's A), against his bind pose. The shells: ecmn_stand_aura04 by each model's UV (scale, NU_effTransUV
at the frame), the vertex alpha, additive. Writes aura_poses.png (Wait1, FreeWait1, Run, JumpF: first build | fixed)
and aura_bind.png (ASBR reference | fixed), aura_fixed.mp4 (Wait1 looped, the flames' scroll, 2 s) and
aura_first_build.mp4.

flash: PtcYuyaStandOn / PtcYuyaStandOff of each ptcl drawn by tools/fx_render.py (stage 1: its CPU model of eft, BC4
shapes' red as alpha) at the call tico.c makes (his place + 10.25 x 1.15 up, size 1.15), front view, a dark stage
behind, a 21-unit bar for Highway Star's height; the ASBR column: the same records drawn with ASBR's UV scroll
continuous (the texture rebaked each frame) and its held alpha cut at the life's end (no fade: what eft can't do).
Writes flash_on.png / flash_off.png (rows: first build, rebuilt, ASBR data; a column every 2 frames) and
flash_on.mp4 / flash_off.mp4 (the three side by side, 60 fps, slowed 4x).
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yuya_fx as FX  # noqa: E402

SIZE = 1.15                     # yy_scale(): Highway Star's size, the effect calls' size
DARK = np.array([0.08, 0.09, 0.13])


# ------------------------------------------------------------------------------------------------ drawing
class Canvas:
    def __init__(self, x0, x1, y0, y1, ppu, bg=DARK):
        self.x0, self.y1, self.ppu = x0, y1, ppu
        self.w, self.h = int((x1 - x0) * ppu), int((y1 - y0) * ppu)
        self.rgb = np.tile(np.asarray(bg, float), (self.h, self.w, 1))

    def px(self, x, y):
        return (x - self.x0) * self.ppu, (self.y1 - y) * self.ppu

    def tri(self, P, col):
        """P [3, 2] world, col [3, 4] rgb x alpha per vertex (interpolated), added"""
        X, Y = self.px(P[:, 0], P[:, 1])
        xa, xb = max(int(X.min()), 0), min(int(X.max()) + 1, self.w)
        ya, yb = max(int(Y.min()), 0), min(int(Y.max()) + 1, self.h)
        if xa >= xb or ya >= yb:
            return
        den = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        if abs(den) < 1e-9:
            return
        gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
        l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / den
        l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / den
        l2 = 1 - l0 - l1
        inside = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        if not inside.any():
            return
        b = np.stack([l0[inside], l1[inside], l2[inside]], 1)
        c = b @ np.asarray(col, float)
        ys, xs = np.nonzero(inside)
        self.rgb[ys + ya, xs + xa] += c[:, :3] * c[:, 3:4]

    def line(self, a, b, rgb, width=2):
        im = Image.fromarray(self.image())
        ImageDraw.Draw(im).line([self.px(*a), self.px(*b)], fill=tuple(int(v * 255) for v in rgb), width=width)
        self.rgb = np.asarray(im, float) / 255.0

    def image(self):
        return (np.clip(self.rgb, 0, 1) * 255 + 0.5).astype(np.uint8)


def label(arr, text):
    im = Image.fromarray(arr)
    ImageDraw.Draw(im).text((4, 3), text, fill=(255, 230, 120))
    return np.asarray(im)


def save_mp4(frames, path, fps):
    if not shutil.which('ffmpeg'):
        return None
    tmp = tempfile.mkdtemp(prefix='.fx_', dir=os.path.dirname(path))
    try:
        for k, f in enumerate(frames):
            Image.fromarray(f).save(os.path.join(tmp, '%05d.png' % k))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, '%05d.png'),
                        '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16',
                        path], check=True)
    finally:
        shutil.rmtree(tmp)
    return path


# ------------------------------------------------------------------------------------------------ the aura
def skeleton(vbn, pac):
    import omo
    bones = omo.vbn_read(vbn)
    anims = {n: omo.Omo(d) for n, d in omo.pac_read(pac)}
    return bones, anims


def pose(bones, anim, fr):
    import omo
    w = omo.world(anim, bones, fr)
    return {k: np.array(v, float) for k, v in w.items()}


def model_shells(effect_dir):
    import nud
    out = []
    for m in nud.read(os.path.join(effect_dir, 'model', 'EffYuyaStandAura', 'model.nud')):
        for q in m.polygons:
            sv = [p for n, p in q.materials[0].props if n == 'NU_effScaleUV'][0]
            out.append(dict(name=m.name, pos=np.asarray(q.pos, float), uv=np.asarray(q.uvs[0], float),
                            alpha=np.asarray(q.col, float)[:, 3] / 127.0, idx=np.asarray(q.idx).reshape(-1, 3),
                            scale=(sv[0], sv[1])))
    return out


def shell_trans(sh, frame, new):
    """NU_effTransUV at FRAME (the model's track: the fixed one's aura_uv_trans, the first build's (1, 6|7) x t)"""
    key = 'ecmn_stand_aura00_skin0' + sh['name'][-1]
    if new:
        return FX.aura_uv_trans(key, frame % (FX.AURA_FRAMES - 1))
    su, sv = FX.AURA_SCROLL[key]
    t = (frame % (FX.AURA_FRAMES - 1)) / (FX.AURA_FRAMES - 1)
    return su * t, sv * t


def draw_shells(cv, shells, M, frame, gold, new, view):
    """shells (positions in the joint's frame) through M (4x4 joint world x size), drawn additive in VIEW ('front':
    x, y; 'side': z, y) with the effect shader's UV ((u + t.x) s.x, 1 - s.y (1 - (v + t.y)))"""
    gh, gw = gold.shape[:2]
    for sh in shells:
        w = (M[:3, :3] @ sh['pos'].T).T + M[:3, 3]
        P = w[:, [0, 1]] if view == 'front' else w[:, [2, 1]]
        tx, ty = shell_trans(sh, frame, new)
        su, sv = sh['scale']
        u = (sh['uv'][:, 0] + tx) * su
        v = 1 - sv * (1 - (sh['uv'][:, 1] + ty))
        t = gold[((v % 1) * gh).astype(int).clip(0, gh - 1), ((u % 1) * gw).astype(int).clip(0, gw - 1)]
        col = np.concatenate([t[:, :3] * FX.AURA_GAIN[0], (t[:, 3] * sh['alpha'] * FX.AURA_GAIN[1])[:, None]], 1)
        depth = w[:, 2] if view == 'front' else -w[:, 0]
        for f in sorted(sh['idx'], key=lambda f: depth[f].mean()):
            cv.tri(P[f], col[f])


def draw_bones(cv, bones, W, view, rgb=(0.55, 0.6, 0.7)):
    names = [b[0] for b in bones]
    for i, (n, par, _h) in enumerate(bones):
        if par < 0 or par >= len(bones) or n not in W or names[par] not in W:
            continue
        a, b = W[names[par]][:3, 3] * SIZE, W[n][:3, 3] * SIZE
        pa = (a[0], a[1]) if view == 'front' else (a[2], a[1])
        pb = (b[0], b[1]) if view == 'front' else (b[2], b[1])
        cv.line(pa, pb, rgb, 2)


def joint_matrix(W, name):
    M = W[name].copy()
    M[:3, :3] *= SIZE           # the call's size
    M[:3, 3] *= SIZE
    return M


def aura(new_dir, old_dir, ecmn, vbn, pac, out):
    bones, anims = skeleton(vbn, pac)
    new, old = model_shells(new_dir), model_shells(old_dir)
    gold = np.asarray(FX.asbr_textures(ecmn, ('ecmn_stand_aura04',))['ecmn_stand_aura04'], float) / 255.0
    view = (-22, 22, -4, 36)
    rows = []
    picks = [('FitRosettaTicoMainA00Wait1.omo', 'Wait1'), ('FitRosettaTicoMainA00FreeWait1.omo', 'FreeWait1'),
             ('FitRosettaTicoMainA02Run.omo', 'Run'), ('FitRosettaTicoMainA03HsJumpF.omo', 'HsJumpF')]
    for an, title in picks:
        W = pose(bones, anims[an], 10)
        tiles = []
        for shells, jn, is_new, cap in ((old, 'HipN', False, 'first build: HipN (0x7D2)'),
                                        (new, 'RotN', True, 'fixed: RotN (0x7D1)')):
            for vw in ('front', 'side'):
                cv = Canvas(*view, 6)
                draw_bones(cv, bones, W, vw)
                draw_shells(cv, shells, joint_matrix(W, jn), 60, gold, is_new, vw)
                draw_bones(cv, bones, W, vw, (0.9, 0.95, 1.0))
                tiles.append(label(cv.image(), '%s %s, %s' % (title, vw, cap)))
        rows.append(np.concatenate(tiles, 1))
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(out, 'aura_poses.png'))
    # ASBR's numbers at rest against ours on the bind pose
    import xfbin as X
    from xfbin_skeleton import A
    xf = X.load(ecmn)
    raw = []
    for cl in xf.clumps():
        if cl['name'] == 'ecmn_stand_aura00':
            for m in X.all_models(cl):
                if m.type == 'nuccChunkModel' and m.data:
                    me = m.parsed()['nud']['groups'][0]['meshes'][0]
                    raw.append(np.asarray(me['pos'], float)[:, :3])
    t0 = np.array([0.0, 1.0, 102.5])
    ref = [0.1 * SIZE * ((t0 + FX.STAND_AURA_SCALE * (np.array(FX.AURA_LOOP_POS) + FX.AURA_LOOP_SCALE *
                                                       (r + FX.AURA_MESH_BONE))) @ A.T) for r in raw]
    tiles = []
    for vw in ('front', 'side'):
        cv = Canvas(*view, 6)
        for sh, r in zip(new, ref):
            P = r[:, [0, 1]] if vw == 'front' else r[:, [2, 1]]
            for f in sh['idx']:
                cv.tri(P[f], np.tile([1.0, 0.75, 0.2, 0.02], (3, 1)))
        tiles.append(label(cv.image(), 'ASBR data: the rig on t0 (0, 1, 102.5) cm at rest, %s' % vw))
    # ours at bind: RotN's bind world (the vbn's rest transforms)
    import struct
    bind = {}
    data = open(vbn, 'rb').read()
    e = '<' if data[:4] == b' NBV' else '>'
    cnt = struct.unpack(e + 'I', data[8:12])[0]
    off = 28 + 76 * cnt
    for i, (n, par, _h) in enumerate(bones):
        t = struct.unpack(e + '9f', data[off + 36 * i:off + 36 * i + 36])
        cx, sx, cy, sy, cz, sz = (math.cos(t[3]), math.sin(t[3]), math.cos(t[4]), math.sin(t[4]), math.cos(t[5]),
                                  math.sin(t[5]))
        R = (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @
             np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))
        L = np.eye(4)
        L[:3, :3] = R * np.array(t[6:9])
        L[:3, 3] = t[:3]
        bind[n] = L if par < 0 or par >= len(bones) else bind[bones[par][0]] @ L
    for vw in ('front', 'side'):
        cv = Canvas(*view, 6)
        draw_bones(cv, bones, bind, vw)
        draw_shells(cv, new, joint_matrix(bind, 'RotN'), 0, gold, True, vw)
        draw_bones(cv, bones, bind, vw, (0.9, 0.95, 1.0))
        tiles.append(label(cv.image(), 'fixed: on RotN at his bind pose, %s' % vw))
    Image.fromarray(np.concatenate(tiles, 1)).save(os.path.join(out, 'aura_bind.png'))
    for shells, jn, is_new, fn in ((new, 'RotN', True, 'aura_fixed.mp4'), (old, 'HipN', False, 'aura_first_build.mp4')):
        an = anims['FitRosettaTicoMainA00Wait1.omo']
        n = an.frames if hasattr(an, 'frames') else 60
        frames = []
        for fr in range(0, 120):
            W = pose(bones, an, fr % max(int(n), 1))
            tiles = []
            for vw in ('front', 'side'):
                cv = Canvas(*view, 5)
                draw_bones(cv, bones, W, vw)
                draw_shells(cv, shells, joint_matrix(W, jn), fr, gold, is_new, vw)
                draw_bones(cv, bones, W, vw, (0.9, 0.95, 1.0))
                tiles.append(cv.image())
            frames.append(label(np.concatenate(tiles, 1), '%s: Wait1 frame %d' % (fn[:-4], fr)))
        save_mp4(frames, os.path.join(out, fn), 60)
    return [os.path.join(out, f) for f in ('aura_poses.png', 'aura_bind.png', 'aura_fixed.mp4', 'aura_first_build.mp4')]


# ------------------------------------------------------------------------------------------------ the flashes
def flash_emitters(ptcl_path, set_name):
    import fx_render as R
    import ptcl
    R.S4_SHADERS = False
    p = ptcl.Ptcl(open(ptcl_path, 'rb').read())
    ems = R.s4_emitters(p, p.find_set(set_name))
    for em in ems:
        em.alpha_from_red = True            # the BC4 shape templates: red is the shape
    return ems


def asbr_emitters(ptcl_path, set_name, pieces, tex):
    """ASBR's records drawn directly: one emitter a piece (the rebuilt bank's first part of it for the shape and
    motion), its whole life, keys at 0 / 50 / 100 %, held alpha cut at the end; a scrolled piece's texture rebaked at
    each frame from its billboard's UV track (returned as {emitter index: piece})"""
    ems = flash_emitters(ptcl_path, set_name)
    out, scrolled = [], {}
    k = 0
    for pc in pieces:
        parts = FX.slices(pc)
        em = ems[k]
        k += len(parts)
        em.start, em.life = 0, pc['life']
        sk = pc['scale']
        if pc['kind'] not in (FX.LINES, FX.STREAK):
            r0 = float(FX.curve3(sk, 0.0))
            em.size = (pc['base'] * r0, pc['base'] * r0)
            em.size_curve = lambda t, sk=sk, r0=r0: (float(FX.curve3(sk, t)) / r0,) * 2
        em.alpha_curve = lambda t, a=pc['alpha']: float(FX.curve3(a, t))
        em.colour_curve = lambda t, c=pc['colour']: np.asarray(FX.curve3(c, t), float)
        em.colour1_curve = lambda t, c=pc['colour']: np.asarray(c[0], float)
        if pc.get('uv'):
            scrolled[len(out)] = pc
        out.append(em)
    return out, scrolled


def flash_texture(tex, pc, age):
    t = FX.piece_textures(tex, FX.uv_at(pc, min(age / pc['life'], 1.0)))[pc['kind']]
    return np.stack([t, t, t, np.ones_like(t)], -1)


def render_flash(ems, frames, cm, scrolled=None, tex=None):
    import fx_render as R
    R.BG = DARK
    canv = {f: R.Canvas(-40, 40, -30, 50, 3) for f in frames}
    for k, em in enumerate(ems):
        sim = R.simulate(em, (0, cm, SIZE, None), frames, seed=k + 1)
        for f in frames:
            if scrolled and k in scrolled:
                em.tex = flash_texture(tex, scrolled[k], f - em.start)
            R.draw(canv[f], em, sim[f], np.eye(4))
    out = {}
    for f in frames:
        im = canv[f].image()
        cv = Canvas(-40, 40, -30, 50, 3)
        cv.rgb = im.astype(float) / 255.0
        cv.line((34, 0), (34, 21 * SIZE / 1.15), (0.4, 0.8, 1.0), 3)       # Highway Star's height
        cv.line((-40, 0), (40, 0), (0.35, 0.35, 0.4), 1)                     # the floor
        out[f] = cv.image()
    return out


def flash(new_ptcl, old_ptcl, ecmn, out):
    tex = FX.asbr_textures(ecmn, FX.ASBR_TEXTURES)
    # front view: fx_render draws top's Z to the right, so the call's X is turned onto it (Y up kept)
    cm = np.array([[0, 0, -1.0, 0], [0, 1.0, 0, 10.25 * SIZE], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])
    written = []
    for set_name, pieces, tag in (('PtcYuyaStandOn', FX.STAND_ON, 'on'), ('PtcYuyaStandOff', FX.STAND_OFF, 'off')):
        frames = list(range(0, 26))
        rows = []
        ref, scrolled = asbr_emitters(new_ptcl, set_name, pieces, tex)
        drawn = [render_flash(flash_emitters(old_ptcl, set_name), frames, cm),
                 render_flash(flash_emitters(new_ptcl, set_name), frames, cm),
                 render_flash(ref, frames, cm, scrolled, tex)]
        names = ('first build', 'rebuilt', 'ASBR data (continuous scroll, cut at life)')
        for d, nm in zip(drawn, names):
            rows.append(np.concatenate([label(d[f], '%s f%d' % (nm, f)) for f in frames[::2]], 1))
        Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(out, 'flash_%s.png' % tag))
        written.append(os.path.join(out, 'flash_%s.png' % tag))
        vid = []
        for f in frames:
            row = np.concatenate([label(d[f], '%s  frame %d' % (nm, f)) for d, nm in zip(drawn, names)], 1)
            vid += [row] * 4
        p = save_mp4(vid, os.path.join(out, 'flash_%s.mp4' % tag), 60)
        if p:
            written.append(p)
    return written


def main():
    a = sys.argv[1:]
    if a[:1] == ['aura'] and len(a) == 7:
        os.makedirs(a[6], exist_ok=True)
        print('\n'.join(aura(*a[1:7])))
    elif a[:1] == ['flash'] and len(a) == 5:
        os.makedirs(a[4], exist_ok=True)
        print('\n'.join(flash(*a[1:5])))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
