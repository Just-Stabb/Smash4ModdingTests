#!/usr/bin/env python3
"""Previews of Highway Star's Stand effects (fighters/yuya/README.md "Effects"): the aura on his pose and the Stand
on / off flashes, ours (the built bank) next to the first build's and next to ASBR's data drawn directly.

  python3 -I tools/yuya_fx_preview.py aura NEW_EFFECT_DIR OLD_EFFECT_DIR ECMN_XFBIN TICO_VBN TICO_MAIN_PAC OUT_DIR
  python3 -I tools/yuya_fx_preview.py flash NEW_PTCL OLD_PTCL ECMN_XFBIN OUT_DIR
  python3 -I tools/yuya_fx_preview.py extras --bank ... (below)

aura: EffYuyaStandAura (model.nud) of each bank on Highway Star's skeleton (model.vbn, his motions' main.pac), drawn
the way tico.c calls it (the new one on RotN, joint 0x7D1; the old on HipN, 0x7D2) at his size 1.15, front and side
views, plus the ASBR reference: ecmn_stand_aura00's meshes placed on 4hws01t0 at its rest place (0, 1, 102.5) cm by
ASBR's own numbers (mesh bone z -80, loop trall (0, 0, -50) x 0.6, standAuraScale 0.8; Z up -> Smash by
xfbin_skeleton's A), against his bind pose. The shells: ecmn_stand_aura04 by each model's UV (scale, NU_effTransUV
at the frame), the vertex alpha, additive. Writes aura_poses.png (Wait1, FreeWait1, Run, JumpF: first build | fixed)
and aura_bind.png (ASBR reference | fixed), aura_fixed.mp4 (Wait1 looped, the flames' scroll, 2 s) and
aura_first_build.mp4.

extras: the hit sets, the distortion, the effect models (foot flames, move aura, fist copies, onomatopoeia), the
smears and the Stand Rush, next to the user's clips (see `extras` below).

flash: PtcYuyaStandOn / PtcYuyaStandOff of each ptcl drawn by tools/fx_render.py (stage 1: its CPU model of eft, BC4
shapes' red as alpha; the distortion emitter left to `extras`) at the call tico.c makes (his place + 12.76 x 1.15 up:
spine1, size 1.15), front view, a dark stage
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
    ems = [em for em in R.s4_emitters(p, p.find_set(set_name)) if em.name != 'distortion']   # drawn by distortion()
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
        em.start, em.life = pc.get('delay', 0), pc['life']
        # report 2026-12-19: (x, y) half sizes, the records' middle times (scale / colour / alpha)
        sk = [np.broadcast_to(np.asarray(k, float), (2,)) for k in pc['scale']]
        sm, cm_, (a1, a2) = pc.get('smid', 0.5), pc.get('cmid', 0.5), pc.get('asec', (0.5, 0.5))
        if pc['kind'] != FX.STREAK:
            r0 = np.asarray(FX.curve3(sk, 0.0, sm, sm), float)
            em.size = (pc['base'] * r0[0], pc['base'] * r0[1])
            em.size_curve = lambda t, sk=sk, r0=r0, sm=sm: tuple(np.asarray(FX.curve3(sk, t, sm, sm), float) / r0)
        em.alpha_curve = lambda t, a=pc['alpha'], a1=a1, a2=a2: float(FX.curve3(a, t, a1, max(a1, a2)))
        em.colour_curve = lambda t, c=pc['colour'], m=cm_: np.asarray(FX.curve3(c, t, m, m), float)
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
    cm = np.array([[0, 0, -1.0, 0], [0, 1.0, 0, 12.76 * SIZE], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])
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


# ------------------------------------------------------------------------------------------------ extras
# `extras --bank EFFECT_DIR --scripts ANIMCMD (hitfx's output) --model --motion --skeleton --tico-skeleton --rpx --ecmn
# --clips DIR (d2.mp4, e3.mp4) --out OUT --motions JSON... [--only hits,distortion,models,smears,rush]`: the effects
# this build adds, each next to the user's ASBR clips (frames cut from them by ffmpeg):
#   hits.png / hits.mp4        the hit sets L / M / H / rush (flash + ink, fx_render) at the call's size, the frame
#                              they play on; ASBR: clip e3 (a light hit, two heavy ones)
#   distortion.png / .mp4      the Stand on / off flashes' refraction: ecmn_hitsimble07 on its emitter's scale / alpha
#                              keys, ecmn_normal01 shifting a grid as shader 34 does (offset = (rgb - 0.5) x mask x
#                              alpha x a strength: CB4[0].x, not known: a few % of the screen here)
#   models.png / models.mp4    the foot flames on HsAttackDashHit, the move aura on HsSpecialNHit, the side special's
#                              fist after-images (Highway Star's bones from his own motions), the onomatopoeia
#   smears.png / smears.mp4    every Sword_Glow the scripts draw, on the move's own animation (the two points' path,
#                              the newest end at the trail texture's U 1); ASBR: clip e3's 5H, clip d2
#   rush.png / rush.mp4        the Stand Rush overlay on Yuya (Color_Overlay grey, Change_Overlay back over 36
#                              frames) next to clip d2
def clip_frames(clip, t0, t1, crop, width, fps=60):
    """[RGB arrays] of CLIP from t0 to t1 s, cropped (x, y, w, h), scaled to WIDTH"""
    if not shutil.which('ffmpeg') or not os.path.exists(clip):
        return []
    tmp = tempfile.mkdtemp(prefix='.clip_')
    try:
        x, y, w, h = crop
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '%.3f' % t0, '-t', '%.3f' % (t1 - t0), '-i', clip,
                        '-vf', 'fps=%d,crop=%d:%d:%d:%d,scale=%d:-2' % (fps, w, h, x, y, width),
                        os.path.join(tmp, '%04d.png')], check=True)
        return [np.asarray(Image.open(os.path.join(tmp, n)).convert('RGB')) for n in sorted(os.listdir(tmp))]
    finally:
        shutil.rmtree(tmp)


def fit(img, h):
    """IMG scaled to height H"""
    im = Image.fromarray(img)
    return np.asarray(im.resize((max(1, int(im.width * h / im.height)), h), Image.BILINEAR))


def hstack(imgs, h):
    return np.concatenate([fit(i, h) for i in imgs], 1)


def render_sets(ptcl_path, set_names, frames, size, box=12.0, ppu=10):
    """the sets drawn together at the origin (a call of SIZE, front view), {frame: image}"""
    import fx_render as R
    R.BG = DARK
    canv = {f: R.Canvas(-box, box, -box, box, ppu) for f in frames}
    cm = np.array([[0, 0, -1.0, 0], [0, 1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])
    k = 0
    for name in set_names:
        for em in flash_emitters(ptcl_path, name):
            k += 1
            sim = R.simulate(em, (0, cm, size, None), frames, seed=k)
            for f in frames:
                R.draw(canv[f], em, sim[f], np.eye(4))
    return {f: canv[f].image() for f in frames}


def hits(ptcl_path, clips, out):
    import yuya_fx as F
    frames = list(range(0, 22))
    levels = [('L', ['PtcYuyaInkL', 'PtcYuyaHitL'], ''), ('M', ['PtcYuyaInkM', 'PtcYuyaHitM'], ''),
              ('H', ['PtcYuyaInkH', 'PtcYuyaHitH'], ' + QUAKE(3)'), ('rush', ['PtcYuyaHitRush'], '')]   # made in this order
    drawn = [(lv + q, render_sets(ptcl_path, sets, frames, F.HIT_SIZE * SIZE)) for lv, sets, q in levels]
    e3 = os.path.join(clips, 'e3.mp4')
    crop = (850, 180, 640, 640)            # the victim's chest (1908 x 1080)
    refs = [('ASBR e3: light', clip_frames(e3, 1.30, 1.67, crop, 240)),
            ('ASBR e3: heavy', clip_frames(e3, 1.92, 2.29, crop, 240)),
            ('ASBR e3: heavy 2', clip_frames(e3, 2.86, 3.23, crop, 240))]
    rows = []
    for nm, d in drawn:
        rows.append(np.concatenate([label(d[f], '%s f%d' % (nm, f)) for f in frames[::2]], 1))
    for nm, fr in refs:
        if fr:
            rows.append(np.concatenate([label(fit(fr[min(f, len(fr) - 1)], 240), '%s f%d' % (nm, f))
                                        for f in frames[::2]], 1))
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(out, 'hits.png'))
    vid = []
    for f in frames:
        top = np.concatenate([label(d[f], '%s  frame %d' % (nm, f)) for nm, d in drawn], 1)
        bot = [label(fit(fr[min(f, len(fr) - 1)], 240), nm) for nm, fr in refs if fr]
        if bot:
            bot = np.concatenate(bot + [np.zeros((240, top.shape[1] - 240 * len(bot), 3), np.uint8)], 1)
            top = np.concatenate([top, bot], 0)
        vid += [top] * 4
    return [os.path.join(out, 'hits.png'), save_mp4(vid, os.path.join(out, 'hits.mp4'), 60)]


def raster(h, w, P, attrs):
    """triangles P [n, 3, 2] (pixels) -> [h, w, k] of attrs [n, 3, k] interpolated (the last triangle wins), and the
    coverage"""
    out = np.zeros((h, w, attrs.shape[2]))
    cov = np.zeros((h, w), bool)
    for T, A in zip(P, attrs):
        X, Y = T[:, 0], T[:, 1]
        xa, xb = max(int(X.min()), 0), min(int(X.max()) + 1, w)
        ya, yb = max(int(Y.min()), 0), min(int(Y.max()) + 1, h)
        if xa >= xb or ya >= yb:
            continue
        den = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
        l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / den
        l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / den
        l2 = 1 - l0 - l1
        ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        ys, xs = np.nonzero(ins)
        out[ys + ya, xs + xa] = np.stack([l0[ins], l1[ins], l2[ins]], 1) @ A
        cov[ys + ya, xs + xa] = True
    return out, cov


def distortion(ecmn, out):
    import yuya_fx as F
    me = F.eff_meshes(ecmn, 'ecmn_hitsimble07')[0]
    tex = np.asarray(F.asbr_textures(ecmn, ('ecmn_normal01',))['ecmn_normal01'], float) / 255.0
    th, tw = tex.shape[:2]
    pos = np.asarray(me['pos'], float)[:, :2] * 0.1
    mask = me['col'][:, 0]
    life = F.DIST_LIFE
    ppu, half = 12, 14.0
    n = int(2 * half * ppu)
    gy, gx = np.mgrid[0:n, 0:n]
    grid = np.where(((gx // 8) + (gy // 8)) % 2 == 0, 0.75, 0.35)[..., None] * np.array([0.9, 0.85, 0.7])
    strength = 0.04 * n                    # the shift at full mask and alpha: 4 % of the view (CB4[0].x: not known)
    frames = list(range(0, life + 2))
    imgs = {}
    for f in frames:
        t = min(f / float(life - 1), 1.0)
        s = float(F.curve3(F.DIST_SCALE, t)) * F.STAND_AURA * SIZE
        a = float(F.curve3(F.DIST_ALPHA, t)) * F.DIST_MAT_ALPHA if f < life else 0.0
        P = (pos * s) * ppu + n / 2.0
        P[:, 1] = n - P[:, 1]
        att = np.concatenate([me['uv'], mask[:, None]], 1)
        m, cov = raster(n, n, P[me['faces']], att[me['faces']])
        u = (m[..., 0] % 1.0 * tw).astype(int).clip(0, tw - 1)
        v = (m[..., 1] % 1.0 * th).astype(int).clip(0, th - 1)
        rg = tex[v, u, :2] - 0.5
        k = (m[..., 2] * a * cov)[..., None]
        off = rg * k * strength
        sx = (gx + off[..., 0]).round().astype(int).clip(0, n - 1)
        sy = (gy - off[..., 1]).round().astype(int).clip(0, n - 1)
        im = grid[sy, sx]
        imgs[f] = (np.clip(im, 0, 1) * 255).astype(np.uint8)
    row = np.concatenate([label(imgs[f], 'distortion f%d' % f) for f in frames], 1)
    Image.fromarray(row).save(os.path.join(out, 'distortion.png'))
    vid = []
    for f in frames:
        vid += [np.concatenate([label(imgs[f], 'Stand on / off distortion  frame %d' % f), imgs[0]], 1)] * 6
    return [os.path.join(out, 'distortion.png'), save_mp4(vid, os.path.join(out, 'distortion.mp4'), 60)]


class Model:
    """an effect model folder for drawing: meshes, texture, materials' blend / cull, the mta tracks, the bones"""
    def __init__(self, d):
        import mta
        import nud
        import nut
        import omo
        self.meshes = nud.read(os.path.join(d, 'model.nud'))
        nd, texs = nut.load(os.path.join(d, 'model.nut'))
        self.tex = {t.tex_id: nut.decode(nd, t).astype(float) / 255.0 for t in texs}
        self.mta = {m['name']: {q['name']: q['values'] for q in m['props']}
                    for m in mta.read(open(os.path.join(d, 'model.mta'), 'rb').read())['mats']}
        self.bones = omo.vbn_read(os.path.join(d, 'model.vbn'))
        self.omo = omo.Omo(open(os.path.join(d, 'model.omo'), 'rb').read())
        self.frames = self.omo.frames

    def draw(self, cv, frame, M, view='side'):
        """drawn into Canvas CV at FRAME through M (4x4: the model's place); view 'side' (z right, y up)"""
        import omo
        W = omo.world(self.omo, self.bones, max(0, min(self.frames - 1, frame)))
        names = [b[0] for b in self.bones]
        for me in self.meshes:
            B = np.array(W[names[me.bone]] if 0 <= me.bone < len(names) else np.eye(4), float)
            if abs(np.linalg.det(B[:3, :3])) < 1e-9:
                continue
            tr = self.mta.get(me.name, {})
            for q in me.polygons:
                mat = q.materials[0]
                pos = np.asarray(q.pos, float)[:, :3]
                w = (M @ B @ np.concatenate([pos, np.ones((len(pos), 1))], 1).T).T[:, :3]
                P = np.stack([w[:, 2], w[:, 1]], 1) if view == 'side' else w[:, :2]
                gain = tr.get('NU_effColorGain', [None])
                gain = gain[min(frame, len(gain) - 1)] or dict(mat.props).get('NU_effColorGain', [1, 1, 1, 1])
                tuv = tr.get('NU_effTransUV', [None])
                tuv = tuv[min(frame, len(tuv) - 1)] or dict(mat.props).get('NU_effTransUV', [0, 0])
                suv = dict(mat.props).get('NU_effScaleUV', [1, 1])
                tex = self.tex.get(mat.textures[0]['hash'], None) if mat.textures else None
                uv = np.asarray(q.uvs[0], float)
                u = (uv[:, 0] + tuv[0]) * suv[0]
                v = 1 - suv[1] * (1 - (uv[:, 1] + tuv[1]))
                col = np.asarray(q.col, float) / 127.0 if q.col is not None else np.ones((len(pos), 4))
                idx = np.asarray(q.idx).reshape(-1, 3) if q.strip == 0x40 else _strip(q.idx)
                X, Y = cv.px(P[:, 0], P[:, 1])
                S = np.stack([X, Y], 1)
                for f in sorted(idx.tolist(), key=lambda f: w[f, 0].mean()):
                    T = S[f]
                    area = (T[1, 0] - T[0, 0]) * (T[2, 1] - T[0, 1]) - (T[2, 0] - T[0, 0]) * (T[1, 1] - T[0, 1])
                    if mat.cull == 1029 and area > 0:
                        continue
                    att = np.concatenate([np.stack([u[f], v[f]], 1), col[f]], 1)
                    m, cov = raster(cv.h, cv.w, T[None], att[None])
                    ys, xs = np.nonzero(cov)
                    a = m[ys, xs]
                    if tex is not None:
                        th, tw = tex.shape[:2]
                        t = tex[((a[:, 1] % 1) * th).astype(int).clip(0, th - 1),
                                ((a[:, 0] % 1) * tw).astype(int).clip(0, tw - 1)]
                    else:
                        t = np.ones((len(a), 4))
                    rgb = t[:, :3] * a[:, 2:5] * np.asarray(gain[:3])
                    al = (t[:, 3] * a[:, 5] * gain[3]).clip(0, 1)[:, None]
                    if mat.dst == 1:
                        cv.rgb[ys, xs] = cv.rgb[ys, xs] * (1 - al) + rgb * al
                    else:
                        cv.rgb[ys, xs] += rgb * al


def _strip(idx):
    out, run = [], []
    for v in list(idx):
        if v == 0xFFFF:
            run = []
            continue
        run.append(v)
        if len(run) >= 3:
            a, b, c = run[-3:]
            if a != b and b != c and a != c:
                out.append((a, b, c) if len(run) % 2 else (b, a, c))
    return np.array(out, int).reshape(-1, 3)


def place(x=0.0, y=0.0, z=0.0, ry=0.0, s=1.0):
    c, n = math.cos(math.radians(ry)), math.sin(math.radians(ry))
    M = np.array([[c, 0, n, x], [0, 1, 0, y], [-n, 0, c, z], [0, 0, 0, 1.0]])
    M[:3, :3] *= s
    return M


def scaled(W, s=SIZE):
    M = np.array(W, float)
    M[:3, :] *= s
    return M


def skeleton_side(cv, rig, W, s=SIZE, rgb=(0.55, 0.6, 0.7)):
    for n, par in rig.parent.items():
        if par and n in W and par in W:
            a, b = W[par][:3, 3] * s, W[n][:3, 3] * s
            cv.line((a[2], a[1]), (b[2], b[1]), rgb, 2)


def find_rec(recs, kind, clip):
    import yuya_fx as F
    for r in recs:
        if r['kind'] == kind and r.get('clips') and F.clip_of(r) == clip:
            return r
    return None


def models(bank, rigs, recs, clips, out):
    import yuya_fx as F
    tico = rigs['tico']
    rows, vids = [], []
    # the foot flames: HsAttackDashHit (spa_09_hit), on TransN (2000), a new one every 28 frames
    ff, ma = Model(os.path.join(bank, 'model', 'EffYuyaFootFlame')), Model(os.path.join(bank, 'model', 'EffYuyaMoveAura'))
    r9, r8 = find_rec(recs, 'tico', '4hws01_spa_09_hit'), find_rec(recs, 'tico', '4hws01_spa_08_hit')
    r5 = find_rec(recs, 'tico', '4hws01_spa_05')
    arms = {s: Model(os.path.join(bank, 'model', 'EffYuyaArm' + s.upper())) for s in 'lr'}
    hand = {'l': 'LHandN', 'r': 'RHandN'}
    gions = [Model(os.path.join(bank, 'model', n)) for n, _c in F.GION_MODELS]
    frames = list(range(0, 60))
    panels = {k: [] for k in ('flames', 'aura', 'arms', 'gion')}
    for f in frames:
        cv = Canvas(-25, 25, -4, 30, 6)
        if r9:
            W = tico.world(r9['motion'], f)
            skeleton_side(cv, tico, W)
            ff.draw(cv, f % F.FLAME_LOOP, scaled(W['TransN']))
        panels['flames'].append(label(cv.image(), 'foot flames (HsAttackDashHit) f%d' % f))
        cv = Canvas(-25, 25, -4, 30, 6)
        if r8:
            W = tico.world(r8['motion'], f)
            skeleton_side(cv, tico, W)
            for leg in ('LLegJ', 'RLegJ'):
                if leg in W:
                    M = np.eye(4)
                    M[:3, 3] = W[leg][:3, 3] * SIZE
                    ma.draw(cv, f, M @ np.diag([SIZE, SIZE, SIZE, 1.0]))     # 0x2717: the bone's place only
        panels['aura'].append(label(cv.image(), 'move aura (HsSpecialNHit) f%d' % f))
        cv = Canvas(-12, 38, -4, 30, 6)
        if r5:
            W = tico.world(r5['motion'], f)
            skeleton_side(cv, tico, W)
            for f0 in F.ARM_FRAMES:
                age = f - int(f0)
                if 0 <= age < arms['l'].frames:
                    W0 = tico.world(r5['motion'], int(f0))
                    for s_ in 'lr':
                        if hand[s_] in W0:
                            arms[s_].draw(cv, age, scaled(W0[hand[s_]]))
        panels['arms'].append(label(cv.image(), 'fist after-images (side special) f%d' % f))
        cv = Canvas(-25, 25, -6, 28, 6)
        for k, g in enumerate(gions):
            g.draw(cv, f % F.GION_LIFE, place(z=-16 + 16 * k, y=8.0, ry=90.0, s=SIZE))
        panels['gion'].append(label(cv.image(), 'onomatopoeia: swing / attack / stand on  f%d' % (f % F.GION_LIFE)))
    d2 = clip_frames(os.path.join(clips, 'd2.mp4'), 0.75, 1.75, (700, 150, 900, 800), 264)
    e3 = clip_frames(os.path.join(clips, 'e3.mp4'), 2.86, 3.86, (460, 50, 800, 700), 264)
    for k in panels:
        rows.append(np.concatenate(panels[k][::6], 1))
    refrow = [label(fit(x, rows[0].shape[0]), 'ASBR d2 (side special)') for x in d2[::6]] + \
        [label(fit(x, rows[0].shape[0]), 'ASBR e3 (letters)') for x in e3[::6]]
    w = max(r.shape[1] for r in rows)
    if refrow:
        rr = hstack(refrow, rows[0].shape[0])[:, :w]
        rows.append(np.concatenate([rr, np.zeros((rr.shape[0], w - rr.shape[1], 3), np.uint8)], 1))
    rows = [np.concatenate([r, np.zeros((r.shape[0], w - r.shape[1], 3), np.uint8)], 1) for r in rows]
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(out, 'models.png'))
    for f in frames:
        a = np.concatenate([panels['flames'][f], panels['aura'][f]], 1)
        b = np.concatenate([panels['arms'][f], panels['gion'][f]], 1)
        b = b[:, :a.shape[1]] if b.shape[1] >= a.shape[1] else np.concatenate(
            [b, np.zeros((b.shape[0], a.shape[1] - b.shape[1], 3), np.uint8)], 1)
        top = np.concatenate([a, b], 0)
        refs = []
        if d2:
            refs.append(label(fit(d2[min(f, len(d2) - 1)], 300), 'ASBR d2'))
        if e3:
            refs.append(label(fit(e3[min(f, len(e3) - 1)], 300), 'ASBR e3'))
        if refs:
            rr = np.concatenate(refs, 1)
            rr = rr[:, :top.shape[1]]
            rr = np.concatenate([rr, np.zeros((rr.shape[0], top.shape[1] - rr.shape[1], 3), np.uint8)], 1)
            top = np.concatenate([top, rr], 0)
        vids += [top] * 2
    return [os.path.join(out, 'models.png'), save_mp4(vids, os.path.join(out, 'models.mp4'), 60)]


def trail_tex(bank, tid):
    import nut
    import yuya_fx as F
    (_i, _f, img), = nut.read_ntp3(open(os.path.join(bank, 'trail', F.TRAIL_NAMES[tid] + '.nut'), 'rb').read())
    return img.astype(float) / 255.0


def smears(bank, scripts, rigs, recs, clips, out, rpx):
    """every Sword_Glow in the scripts, on its move: the segment's two points each frame (joint world x offset), the
    ribbon over the last `samples` frames, the texture's U 1 at the newest, faded over Terminate_Sword_Glow's frames"""
    import acmd
    import mtable
    import yuya_acmd as Y
    import yuya_fx as F
    mo = Y.Motions(rpx)
    shown = []
    for kind, sub in (('body', 'body'), ('tico', os.path.join('weapon', 'tico'))):
        eff = acmd.ACMDFile.load(os.path.join(scripts, sub, 'effect.bin'))
        table = mtable.read(os.path.join(scripts, sub, 'motion.mtable'))
        by_script = F.records_by_script(kind, eff, table, mo.body if kind == 'body' else mo.tico, recs)
        rig = rigs[kind]
        by_joint = {Y.acmd_joint(j): n for n, j in rig.joints.items()}
        for h, sc in sorted(eff.scripts.items()):
            tl = [(f, c) for f, cs in (F.segments(sc) or []) for c in cs]
            glows = [(f, c) for f, c in tl if c.name == 'Sword_Glow']
            ends = [f for f, c in tl if c.name == 'Terminate_Sword_Glow']
            if not glows:
                continue
            rec = by_script.get(h)
            if rec is None or rec['motion'] not in rig.omos:
                continue
            for f0, c in glows:
                f1 = min([e for e in ends if e > f0] or [f0 + 6])
                shown.append((kind, rec, rig, by_joint, f0, f1, c))
    tiles, vids = [], {}
    span = 14
    for kind, rec, rig, by_joint, f0, f1, c in shown:
        tex = trail_tex(bank, c.params[0])
        samples = int(c.params[2])
        j1, o1, j2, o2 = c.params[3], np.array(c.params[4:7], float), c.params[7], np.array(c.params[8:11], float)
        hist = []
        imgs = []
        for f in range(int(f0) - 2, int(f1) + F.TRAIL_FADE + 4):
            W = rig.world(rec['motion'], max(f, 0))
            cv = Canvas(-span, span + 10, -6, span + 18, 8)
            skeleton_side(cv, rig, W, rgb=(0.35, 0.4, 0.5))
            if f0 <= f <= f1:
                pts = []
                for j, o in ((j1, o1), (j2, o2)):
                    B = W.get(by_joint.get(j, 'TransN'), np.eye(4))
                    R_ = B[:3, :3] / np.linalg.norm(B[:3, :3], axis=0, keepdims=True)
                    pts.append((B[:3, 3] + R_ @ o) * SIZE)
                hist.append(pts)
            fade = 1.0 if f <= f1 else max(0.0, 1.0 - (f - f1) / float(F.TRAIL_FADE))
            seg = hist[-samples:] if f <= f1 else hist[-samples:] if fade > 0 else []
            for k in range(len(seg) - 1):
                (a0, b0), (a1, b1) = seg[k], seg[k + 1]
                u0, u1 = k / float(max(len(seg) - 1, 1)), (k + 1) / float(max(len(seg) - 1, 1))
                quad = [(a0, u0, 0.0), (b0, u0, 1.0), (b1, u1, 1.0), (a1, u1, 0.0)]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    P = np.array([[quad[i][0][2], quad[i][0][1]] for i in tri])
                    X, Yp = cv.px(P[:, 0], P[:, 1])
                    att = np.array([[quad[i][1], quad[i][2]] for i in tri])
                    m, cov = raster(cv.h, cv.w, np.stack([X, Yp], 1)[None], att[None])
                    ys, xs = np.nonzero(cov)
                    th, tw = tex.shape[:2]
                    t = tex[((m[ys, xs, 1]) * (th - 1)).astype(int).clip(0, th - 1),
                            ((m[ys, xs, 0]) * (tw - 1)).astype(int).clip(0, tw - 1)]
                    cv.rgb[ys, xs] += t[:, :3] * t[:, 3:4] * fade
            imgs.append(label(cv.image(), '%s %s f%d (Sword_Glow %d - %d, id %d)' % (
                kind, F.clip_of(rec), f, f0, f1, c.params[0])))
        tiles.append(imgs)
    rows = []
    for imgs in tiles:
        rows.append(np.concatenate(imgs[::2][:8], 1))
    w = max(r.shape[1] for r in rows)
    rows = [np.concatenate([r, np.zeros((r.shape[0], w - r.shape[1], 3), np.uint8)], 1) for r in rows]
    e3 = clip_frames(os.path.join(clips, 'e3.mp4'), 2.70, 2.95, (300, 100, 1000, 800), 240, fps=30)
    if e3:
        rr = hstack([label(x, 'ASBR e3 5H: the smears') for x in e3], rows[0].shape[0])[:, :w]
        rows.append(np.concatenate([rr, np.zeros((rr.shape[0], w - rr.shape[1], 3), np.uint8)], 1))
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(out, 'smears.png'))
    n = max(len(t) for t in tiles)
    cols = 4
    vid = []
    for f in range(n):
        cells = [t[min(f, len(t) - 1)] for t in tiles]
        while len(cells) % cols:
            cells.append(np.zeros_like(cells[0]))
        grid = np.concatenate([np.concatenate(cells[i:i + cols], 1) for i in range(0, len(cells), cols)], 0)
        vid += [grid] * 6
    return [os.path.join(out, 'smears.png'), save_mp4(vid, os.path.join(out, 'smears.mp4'), 60)]


def rush(ptcl_path, rigs, recs, clips, out):
    """Yuya (his bones, drawn in his suit's dark grey) under the Rush overlay: Color_Overlay (160, 160, 170, 200)
    then Change_Overlay to alpha 0 over 36 frames, the colour blended in by its alpha; beside him the Rush flash
    (PtcYuyaStandRush, size 1, as the script calls it on his spine1)"""
    import yuya_fx as F
    body = rigs['body']
    rec = find_rec(recs, 'body', '4fgm01_spa_05') or find_rec(recs, 'body', '4fgm01_spa_04')
    base = np.array([0.16, 0.17, 0.2])
    ov = np.array(F.RUSH_OVERLAY[:3]) / 255.0
    frames = list(range(0, 50))
    flash = render_sets(ptcl_path, ['PtcYuyaStandRush'], frames, 1.0, box=27.0, ppu=8)
    imgs = []
    for f in frames:
        a = F.RUSH_OVERLAY[3] / 255.0 * max(0.0, 1.0 - f / F.RUSH_FADE)
        rgb = base * (1 - a) + ov * a
        cv = Canvas(-15, 25, -3, 24, 8)
        if rec:
            skeleton_side(cv, body, body.world(rec['motion'], 10 + f), rgb=tuple(rgb))
        imgs.append(np.concatenate([label(cv.image(), 'Rush overlay f%d (alpha %.2f)' % (f, a)),
                                    label(fit(flash[f], cv.h), 'PtcYuyaStandRush f%d' % f)], 1))
    d2 = clip_frames(os.path.join(clips, 'd2.mp4'), 0.80, 1.63, (0, 150, 800, 850), 240, fps=60)
    rows = [np.concatenate(imgs[::6][:5], 1), np.concatenate(imgs[::6][5:], 1)]
    if d2:
        rows.append(hstack([label(x, 'ASBR d2 t+%d' % (6 * k)) for k, x in enumerate(d2[::6])], rows[0].shape[0]))
    w = max(r.shape[1] for r in rows)
    rows = [np.concatenate([r, np.zeros((r.shape[0], w - r.shape[1], 3), np.uint8)], 1) for r in rows]
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(out, 'rush.png'))
    vid = []
    for f in frames:
        top = imgs[f]
        if d2:
            top = np.concatenate([top, fit(d2[min(f, len(d2) - 1)], top.shape[0])], 1)
        vid += [top] * 3
    return [os.path.join(out, 'rush.png'), save_mp4(vid, os.path.join(out, 'rush.mp4'), 60)]


def extras(argv):
    import argparse
    import json
    import yuya_acmd as Y
    ap = argparse.ArgumentParser(prog='yuya_fx_preview.py extras')
    for k in ('--bank', '--scripts', '--model', '--motion', '--skeleton', '--tico-skeleton', '--ecmn', '--clips',
              '--out', '--rpx'):
        ap.add_argument(k, required=True)
    ap.add_argument('--motions', nargs='+', required=True)
    ap.add_argument('--only', default='hits,distortion,models,smears,rush', help='a comma list of the parts')
    a = ap.parse_args(argv)
    only = set(a.only.split(','))
    os.makedirs(a.out, exist_ok=True)
    recs = []
    for path in a.motions:
        d = json.load(open(path))
        recs += d['body'] + d['tico']
    rigs = {'body': Y.Rig(a.skeleton, os.path.join(a.model, 'body', 'c00', 'model.vbn'),
                          os.path.join(a.motion, 'body', 'main.pac')),
            'tico': Y.Rig(a.tico_skeleton, os.path.join(a.model, 'tico', 'c00', 'model.vbn'),
                          os.path.join(a.motion, 'tico', 'main.pac'))}
    ptcl_path = os.path.join(a.bank, 'yuya.010d0000.ptcl')
    out = []
    if 'hits' in only:
        out += hits(ptcl_path, a.clips, a.out)
    if 'distortion' in only:
        out += distortion(a.ecmn, a.out)
    if 'models' in only:
        out += models(a.bank, rigs, recs, a.clips, a.out)
    if 'smears' in only:
        out += smears(a.bank, a.scripts, rigs, recs, a.clips, a.out, a.rpx)
    if 'rush' in only:
        out += rush(ptcl_path, rigs, recs, a.clips, a.out)
    return [p for p in out if p]


def main():
    a = sys.argv[1:]
    if a[:1] == ['aura'] and len(a) == 7:
        os.makedirs(a[6], exist_ok=True)
        print('\n'.join(aura(*a[1:7])))
    elif a[:1] == ['flash'] and len(a) == 5:
        os.makedirs(a[4], exist_ok=True)
        print('\n'.join(flash(*a[1:5])))
    elif a[:1] == ['extras']:
        print('\n'.join(extras(a[1:])))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
