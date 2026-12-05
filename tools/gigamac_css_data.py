#!/usr/bin/env python3
"""Giga Mac (fighter/gigamac, kind 0x49; GigaMac v3) on the character select screen: the data side (the executable
gives character id 67 its name "Gigamac", save record and random entry natively: tools/kind_expand.py's "gigamac"
record). Builds his rows on top of the UI databases given, his melee.msbt names and his portraits, rendered from his
model and framed as Little Mac's.

  python3 -I tools/gigamac_css_data.py --param-ui DIR [--param-ui DIR ...] --msbt melee.msbt --chr CHR_DIR
          --model MODEL_DIR --pac main.pac --out OUT [--rpx RPX] [--fits FITS.json] [--preview PNG]

--param-ui  folders holding ui_character_db.bin, ui_layout_db.bin, ui_skill_db.bin, ui_sound_call_voice_db.bin (the
            user's own first: each file is read from the first folder that has it). Their files from before
            GigaMac_playable_v2 (no id 67): v2's own row 67 (kind 0x3C) is not built on
--msbt      ui/message/melee.msbt (the user's, from before v2: v2's MmelChara*_01_Littlemacg labels are not kept)
--chr       the UI's ui/replace/chr folder as the game shows it (Little Mac's portraits and every fighter's name
            plates: the user's): its sets decide his (the ones Little Mac has an _01 of)
--model     the vanilla fighter/littlemacg/model/body/c00 (his only costume; fighter/gigamac's model is a copy),
            --pac its motion/body/main.pac (the pose: Wait1)
--rpx       the executable he goes with: its id -> UI name function (0x0293DCCC, run in unicorn) must give the
            database's id his UI name
OUT         param/ui/<the four databases>, ui/message/melee.msbt, ui/replace/chr/<set>/<set>_Gigamac_01.nut and
            gigamac_css.json (what was built and from what); every file a complete replacement of the input's.
Untrusted data in, so run it with -I; it only reads them.

The rows (tools/add_fighter.py's, for a fighter kind the game already has; his id U = the database's next: the first
position holding a special id >= 200, which must be the executable's):
- ui_character_db.bin: Little Mac's entry (id 39, kind 0x29) copied to position U (ids <= 0xC7 are found by position):
  id U, kind 0x49, shown, a fighter (kind -> id finds it), not Mii / DLC, 1 costume (only c00 exists), the sort keys
  after every fighter; the series, name / voice indices, everything else Little Mac's;
- ui_layout_db.bin: Little Mac's rows (the portraits' framing) with id U, after the last fighter row;
- ui_skill_db.bin: Little Mac's row with id U at position U (no custom moves: tools/base_customs_cave.py maps only
  extra_kinds.json's ids, so U owns none and the menu shows the defaults);
- ui_sound_call_voice_db.bin: the announcer's call, Little Mac's row (narration 0x00380033, "Little Mac!") with id U at
  position U - 1: Giga Mac has no call of his own in Smash 4. This is the file the game reads for the call (loaded
  with ui_sound_db.bin into the sound database, 0x02948538: a narration id per costume); ui_sound_voice_chara_db.bin
  (0x0294A568, 128 rows: ids 0-62 then 500+, the Vault's voice lists) is not keyed by the select screen's ids (none of
  the added fighters has a row) and is left as it is;
- melee.msbt: MmelChara{N,C,R,A}_01_Gigamac next to Little Mac's: "Giga Mac", "GIGA MAC", "GIGA MAC", and Little
  Mac's title (MmelCharaA).
The portraits (each _01, the format, size and tiling of Little Mac's _01 of the set, texture ids from 0x28010000 +
0x100 * (U - 59) not used in --chr): his c00 model posed in Wait1 frame 0 (his select pose: the hunched guard),
turned YAW degrees, rendered (a software rasterizer: textures, per-pixel normals, key / fill / rim light, 2x2
supersampling) to RENDER px; then tools/ultimate_portraits.py frames that render as Little Mac's Smash 4 art frames his
(his face square LM_FACE in chr_90_Littlemac_01 = Giga Mac's head square in the render: hair top to chin, the same
proportion), hexagons, backgrounds, the stock icon's outline and the name plates (Giga Mac in the game's lettering)
included; chr_10 by a fit set by hand (SET_FITS); the stock icon (stock_90) is his head alone with Little Mac's icon's
outline and shadow (--stock-icon: Little Mac's stock_90 isn't a crop of his chr_90). The art is a model render, not
Nintendo's CG: an approximation until there is real art.
chr_10 (the select screen's grid icon) from the render brightened (CHR10_GAMMA / CHR10_GAIN on its luminance, the
colour scaled by the same ratio, so hue and saturation stay:
v2's icon read darker than every other one, its face mean 54 / 255 against Little Mac's 75 and 100-160 for the rest);
every other set from the render as it is.
"""
import argparse
import copy
import json
import math
import os
import shutil
import struct
import sys
import tempfile
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import add_fighter as AF  # noqa: E402
import s4param  # noqa: E402
from add_stage import texture_ids, used_texture_ids  # noqa: E402

KIND, BASE_KIND, BASE_ID = 0x49, 0x29, 39
UI_NAME, BASE_UI, TITLE = 'Gigamac', 'Littlemac', 'Giga Mac'
DBS = ['ui_character_db.bin', 'ui_layout_db.bin', 'ui_skill_db.bin', 'ui_sound_call_voice_db.bin']
NEW_TEXTURE_IDS = 0x28010000
# Little Mac's face square in his chr_90_Littlemac_01 (2048 x 1024): x0, y0, side; his hair top (y 15) to his chin
# (y 330), centred on his head (the back of his hair x 990 to his nose 1260), side 330 = 1.048 x that height
LM_FACE = (960, 7, 330)
FACE_FRAME = 330.0 / 315.0
# F_set by hand where Little Mac's picture isn't a crop of his chr_90 render (matched, chr_10 landed on his shorts at
# 0.98): chr_10_01 is chr_00's face zoomed out (his eye-to-ear 0.657 x chr_00's: 2.3023 / 0.657 chr_90 px a pixel),
# from his near eye (chr_00 (88.6, 52.3) = chr_10 (106, 64.7)) through chr_00's fit (2.3023, 963.3, 96.0)
SET_FITS = {'chr_10': '3.50,796.3,-10.1'}
POSE = ('Wait1', 0)
YAW, PITCH = 48.0, -6.0
RENDER = 1800                  # the render's side (px); his head ends up ~330 px, as Little Mac's in chr_90
SS = 2
CHR10_GAMMA, CHR10_GAIN = 0.65, 1.12     # chr_10 only: luminance L -> min(1, GAIN x L ^ GAMMA), the colour scaled with it
VISIBLE = ('Gamemodel', 'FaceN', 'Eye', 'openblink')      # the meshes shown in Wait1 (the other faces: expressions)
KEY = np.array([-0.45, 0.55, 0.70])
FILL = np.array([0.75, 0.05, 0.45])
RIM = np.array([0.35, 0.40, -0.85])
AMBIENT = 0.22


# ---------------------------------------------------------------- the databases
def find(dirs, name):
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise SystemExit('%s: not in %s' % (name, ', '.join(dirs)))


class Db(AF.ParamEdit):
    """add_fighter.ParamEdit on a file found in one of dirs, written to OUT/param/ui/NAME"""

    def __init__(self, dirs, name):
        d = os.path.dirname(find(dirs, name))
        super().__init__([d], name)
        self.rel = 'ui/' + name


def setv(e, i, v):
    e[i] = (e[i][0], v)


def build_dbs(dirs, out, log):
    dbs = {n: Db(dirs, n) for n in DBS}
    ch = dbs['ui_character_db.bin']
    ents = ch.entries()
    uid = next(i for i, e in enumerate(ents) if e[0][1] >= 200)
    if [e[0][1] for e in ents[:uid]] != list(range(uid)):
        raise SystemExit('ui_character_db.bin: positions 0-%d are not ids 0-%d' % (uid - 1, uid - 1))
    if any(e[0][1] == uid for e in ents) or any(e[5][1] == 1 and e[6][1] == KIND for e in ents):
        raise SystemExit('ui_character_db.bin: id %d or a fighter entry of kind 0x%X is there already' % (uid, KIND))
    base = [e for e in ents if e[0][1] < 200 and e[5][1] == 1 and e[6][1] == BASE_KIND]
    assert len(base) == 1 and base[0][0][1] == BASE_ID, 'Little Mac\'s entry'
    e = copy.deepcopy(base[0])
    fighters = [x for x in ents if x[0][1] < 200]
    sort = [max(x[13 + j][1] for x in fighters) + 1 for j in range(3)]
    for i, v in ((0, uid), (2, 1), (5, 1), (6, KIND), (7, 1), (9, 0), (10, 0)):
        setv(e, i, v)
    for j in range(3):
        setv(e, 13 + j, sort[j])
    ch.insert(uid, e, 'id %d (Little Mac\'s entry: kind 0x%X, 1 costume, sort %s)' % (uid, KIND, sort))

    lay = dbs['ui_layout_db.bin']
    le = lay.entries()
    pos = max(i for i, x in enumerate(le) if x[0][1] < 200) + 1
    for x in [x for x in le if x[0][1] == BASE_ID]:
        x = copy.deepcopy(x)
        setv(x, 0, uid)
        lay.insert(pos, x, 'id %d variant %d (Little Mac\'s)' % (uid, x[1][1]))
        pos += 1

    sk = dbs['ui_skill_db.bin']
    if len(sk.entries()) != uid or sk.entries()[BASE_ID][0][1] != BASE_ID:
        raise SystemExit('ui_skill_db.bin: %d entries; id %d must be the next' % (len(sk.entries()), uid))
    x = copy.deepcopy(sk.entries()[BASE_ID])
    setv(x, 0, uid)
    sk.insert(uid, x, 'id %d (Little Mac\'s)' % uid)

    cv = dbs['ui_sound_call_voice_db.bin']
    if len(cv.entries()) != uid - 1 or cv.entries()[BASE_ID - 1][0][1] != BASE_ID:
        raise SystemExit('ui_sound_call_voice_db.bin: %d entries; id %d must be the next' % (len(cv.entries()), uid))
    x = copy.deepcopy(cv.entries()[BASE_ID - 1])
    setv(x, 0, uid)
    cv.insert(uid - 1, x, 'id %d (Little Mac\'s call, narration 0x%08X)' % (uid, x[1][1]))

    files = {}
    for n, d in dbs.items():
        path, n0, n1 = d.write(out)
        files['param/ui/' + n] = {'from': d.src, 'rows': d.notes, 'bytes': [n0, n1]}
        log.append('param/ui/%s: %s (%d -> %d bytes, from %s; re-read: the rest byte-identical)'
                   % (n, '; '.join(d.notes), n0, n1, d.src))
    return uid, files


def build_msbt(src, out, uid, log):
    a = argparse.Namespace(msbt=src, ui=None, out=out)
    rec = {'id': uid, 'base_ui': BASE_UI, 'ui_name': UI_NAME, 'title': TITLE, 'subtitle': None}
    AF.edit_msbt([rec], a, log)
    return log[-1]


# ---------------------------------------------------------------- the render
def head_bones(bones):
    kids = {}
    for i, (_n, par, _h) in enumerate(bones):
        kids.setdefault(par, []).append(i)
    head = next(i for i, (n, _p, _h) in enumerate(bones) if n == 'HeadN')
    out, todo = set(), [head]
    while todo:
        b = todo.pop()
        out.add(b)
        todo += kids.get(b, [])
    return out


def sample(img, u, v, wrap):
    """bilinear texel fetch: RGBA 0..1"""
    h, w = img.shape[:2]
    from nud_preview import _wrap
    x = _wrap(u, wrap[0]) * w - 0.5
    y = _wrap(v, wrap[1]) * h - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]

    def at(yy, xx):
        if wrap[0] == 1:
            xx = np.mod(xx, w)
        if wrap[1] == 1:
            yy = np.mod(yy, h)
        return img[np.clip(yy, 0, h - 1), np.clip(xx, 0, w - 1)].astype(np.float32) / 255
    return (at(y0, x0) * (1 - fx) * (1 - fy) + at(y0, x0 + 1) * fx * (1 - fy) +
            at(y0 + 1, x0) * (1 - fx) * fy + at(y0 + 1, x0 + 1) * fx * fy)


def render(model_dir, pac, log, size=RENDER, ss=SS):
    """(premultiplied RGBA float [size, size, 4], head mask [size, size], the head square (x0, y0, side))"""
    import nud_preview as N
    import omo
    items, bones, bind = N.load(model_dir)
    items = [it for it in items if any(k in it['name'] for k in VISIBLE)]
    entries = dict(omo.pac_read(pac))
    key = next(k for k in entries if k.endswith(POSE[0] + '.omo'))
    posed = N.pose(items, bones, bind, omo.Omo(entries[key]), POSE[1])
    hb = head_bones(bones)
    ty, tp = math.radians(YAW), math.radians(PITCH)
    Ry = np.array([[math.cos(ty), 0, math.sin(ty)], [0, 1, 0], [-math.sin(ty), 0, math.cos(ty)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(tp), -math.sin(tp)], [0, math.sin(tp), math.cos(tp)]])
    R = Rx @ Ry
    allp = np.concatenate([it['pos'] for it in posed]) @ R.T
    lo, hi = allp.min(0), allp.max(0)
    span = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.08
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    S = size * ss
    col = np.zeros((S, S, 3), np.float32)
    cov = np.zeros((S, S), np.float32)
    headm = np.zeros((S, S), np.float32)
    zb = np.full((S, S), -1e9, np.float32)
    lights = [(KEY / np.linalg.norm(KEY), 0.85), (FILL / np.linalg.norm(FILL), 0.18)]
    rim = RIM / np.linalg.norm(RIM)
    hy = []
    for it in posed:
        p = it['pos'] @ R.T
        n = it['nrm'] @ R.T
        sx = ((p[:, 0] - cx) / span + 0.5) * S
        sy = (0.5 - (p[:, 1] - cy) / span) * S
        sz = p[:, 2]
        dom = it['bi'][np.arange(len(p)), it['bw'].argmax(1)]
        is_head = np.isin(dom, list(hb))
        hy += [(sx[i], sy[i]) for i in np.nonzero(is_head)[0]]
        for t in it['tri']:
            x0, y0 = sx[t], sy[t]
            area = (x0[1] - x0[0]) * (y0[2] - y0[0]) - (x0[2] - x0[0]) * (y0[1] - y0[0])
            if abs(area) < 1e-9:
                continue
            if it['cull'] == 1029 and area > 0 or it['cull'] == 1028 and area < 0:
                continue
            lx, hx_ = int(max(0, x0.min())), int(min(S - 1, x0.max()) + 1)
            ly, hy_ = int(max(0, y0.min())), int(min(S - 1, y0.max()) + 1)
            if hx_ <= lx or hy_ <= ly:
                continue
            ys, xs = np.mgrid[ly:hy_, lx:hx_] + 0.5
            w0 = ((x0[1] - xs) * (y0[2] - ys) - (x0[2] - xs) * (y0[1] - ys)) / area
            w1 = ((x0[2] - xs) * (y0[0] - ys) - (x0[0] - xs) * (y0[2] - ys)) / area
            w2 = 1 - w0 - w1
            ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not ins.any():
                continue
            z = w0 * sz[t[0]] + w1 * sz[t[1]] + w2 * sz[t[2]]
            yi, xi = (ys - 0.5).astype(int), (xs - 0.5).astype(int)
            sel = ins & (z > zb[yi, xi])
            if not sel.any():
                continue
            W0, W1, W2 = w0[sel], w1[sel], w2[sel]
            u = W0 * it['uv'][t[0], 0] + W1 * it['uv'][t[1], 0] + W2 * it['uv'][t[2], 0]
            v = W0 * it['uv'][t[0], 1] + W1 * it['uv'][t[1], 1] + W2 * it['uv'][t[2], 1]
            tex = sample(it['img'], u, v, it['wrap'])
            keep = tex[:, 3] > 0.5                       # alpha-tested (hair cards)
            if not keep.any():
                continue
            nn = W0[:, None] * n[t[0]] + W1[:, None] * n[t[1]] + W2[:, None] * n[t[2]]
            nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
            if area > 0:                                 # a back face shown (double-sided): its normal turned
                nn = -nn
            lit = AMBIENT + sum(k * np.clip(nn @ d, 0, 1) ** 1.2 for d, k in lights)
            lit = lit + 0.35 * np.clip(1 - np.abs(nn[:, 2]), 0, 1) ** 3 * np.clip(nn @ rim * 0.5 + 0.6, 0, 1)
            c = tex[:, :3] * lit[:, None]
            yy, xx = yi[sel][keep], xi[sel][keep]
            zb[yy, xx] = z[sel][keep]
            col[yy, xx] = c[keep]
            cov[yy, xx] = 1
            headm[yy, xx] = float(is_head[t].sum() >= 2)
    # downsample (box ss x ss): premultiplied
    pm = np.concatenate([col * cov[..., None], cov[..., None]], 2)
    pm = pm.reshape(size, ss, size, ss, 4).mean((1, 3))
    pm[..., :3] = np.clip(pm[..., :3], 0, pm[..., 3:4])
    hm = headm.reshape(size, ss, size, ss).mean((1, 3))
    hy = np.array(hy) / ss
    x0, x1 = hy[:, 0].min(), hy[:, 0].max()
    y0, y1 = hy[:, 1].min(), hy[:, 1].max()
    side = FACE_FRAME * (y1 - y0)
    sq = ((x0 + x1) / 2 - side / 2, (y0 + y1) / 2 - side / 2, side)
    log.append('render: %s frame %d, yaw %.0f, pitch %.0f, %d px (x%d); head box (%.0f, %.0f)-(%.0f, %.0f), its '
               'square (%.0f, %.0f, %.0f)' % (key, POSE[1], YAW, PITCH, size, ss, x0, y0, x1, y1, *sq))
    return pm.astype(np.float32), hm.astype(np.float32), sq


# ---------------------------------------------------------------- the portraits
def templates(chr_dir, uid, tmp, log):
    """Little Mac's _01 of every set he has, renamed, with new texture ids: ultimate_portraits.py's templates"""
    used = used_texture_ids(chr_dir)
    tex = NEW_TEXTURE_IDS + 0x100 * (uid - 59)
    sets = []
    for st in sorted(os.listdir(chr_dir)):
        src = os.path.join(chr_dir, st, '%s_%s_01.nut' % (st, BASE_UI))
        if not os.path.exists(src):
            continue
        data = open(src, 'rb').read()
        if data[:2] == b'\x78\x9c':
            data = zlib.decompress(data)
        data = bytearray(data)
        ids = []
        for off, _t in texture_ids(data):
            while tex in used:
                tex += 1
            used.add(tex)
            struct.pack_into('>I', data, off, tex)
            ids.append(tex)
        dst = os.path.join(tmp, st, '%s_%s_01.nut' % (st, UI_NAME))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(bytes(data))
        sets.append((st, ids))
    log.append('templates (Little Mac\'s _01 with new ids): %s' % ', '.join('%s %s' % (s, ['0x%08X' % i for i in ids])
                                                                         for s, ids in sets))
    return [s for s, _ in sets]


class FakeUI:
    """ultimate_portraits.py's UltUI: Little Mac's Smash 4 chr_90 as the base's chara_3 (its face square chara_0);
    Giga Mac's render as his chara_3, its head square chara_0, its head alone chara_4 (the stock icon's cut)"""

    def __init__(self, P, chr_dir, art, head, sq):
        lm = P.to_float(P.load_s4(os.path.join(chr_dir, 'chr_90', 'chr_90_%s_01.nut' % BASE_UI)))
        self.pics = {(3, 'littlemac', 0): lm, (0, 'littlemac', 0): self.square(P, lm, *LM_FACE),
                     (3, 'littlemacg', 0): art, (0, 'littlemacg', 0): self.square(P, art, *sq)}
        x0, y0, side = sq
        c4 = art * head[..., None]
        x0i, y0i = int(max(0, x0 - 0.1 * side)), int(max(0, y0 - 0.1 * side))
        x1i, y1i = int(min(art.shape[1], x0 + 1.1 * side)), int(min(art.shape[0], y0 + 1.1 * side))
        self.pics[(4, 'littlemacg', 0)] = np.ascontiguousarray(c4[y0i:y1i, x0i:x1i])
        self.pics[(2, 'littlemacg', 0)] = self.stock(P, self.pics[(4, 'littlemacg', 0)])

    @staticmethod
    def stock(P, head, n=256):
        """his stock icon (Ultimate's chara_2: a finished icon): the head alone, fitted into n x n, with Little Mac's
        icon's style measured by ultimate_portraits.py on his stock_90 (64 px: outline r 3, colour (57, 56, 49); shadow
        r 4 at (2, 6)), at n / 64 times that"""
        from PIL import Image, ImageFilter
        ys, xs = np.nonzero(head[..., 3] > 0.02)
        h = head[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = n / 64.0
        pad = int(10 * k)
        sc = (n - 2 * pad) / max(h.shape[:2])
        w_, h_ = max(1, int(round(h.shape[1] * sc))), max(1, int(round(h.shape[0] * sc)))
        h = P.resize_f(h, w_, h_)
        out = np.zeros((n, n, 4), np.float32)
        ox, oy = (n - w_) // 2, (n - h_) // 2
        out[oy:oy + h_, ox:ox + w_] = h
        a = Image.fromarray((out[..., 3] > 0.5).astype(np.uint8) * 255)

        def grow(img, r):
            for _ in range(max(1, int(round(r)))):
                img = img.filter(ImageFilter.MaxFilter(3))
            return img
        ring = np.asarray(grow(a, 3 * k)).astype(np.float32) / 255
        shadow = np.roll(np.roll(np.asarray(grow(a, 4 * k)).astype(np.float32) / 255, int(6 * k), 0), int(2 * k), 1)
        col = np.array([57, 56, 49], np.float32) / 255
        under = np.zeros_like(out)
        under[..., :3] = col * np.maximum(ring, shadow)[..., None]
        under[..., 3] = np.maximum(ring, shadow)
        return out + under * (1 - out[..., 3:4])

    @staticmethod
    def square(P, f, x0, y0, side, n=256):
        a = side / n
        return P.warp(f, a, x0 + 0.5 * a - 0.5, a, y0 + 0.5 * a - 0.5, n, n)

    def has(self, n, name, c):
        return (n, name, c) in self.pics

    def chara(self, n, name, c):
        return self.pics.get((n, name, c))


def brighten(art, gamma=CHR10_GAMMA, gain=CHR10_GAIN):
    """premultiplied RGBA art lifted: luminance L -> min(1, gain x L ^ gamma), the straight colour scaled by L' / L"""
    a = art[..., 3:4]
    rgb = np.where(a > 1e-4, art[..., :3] / np.maximum(a, 1e-4), 0)
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    ratio = np.clip(np.clip(gain * lum ** gamma, 0, 1) / np.maximum(lum, 1e-3), 1.0, 3.0)[..., None]
    rgb = np.clip(rgb * ratio, 0, 1)
    return np.concatenate([rgb * a, a], -1).astype(np.float32)


def build_portraits(chr_dir, uid, art, head, sq, out, fits, log, contact=None):
    import ultimate_portraits as P
    tmp = tempfile.mkdtemp(prefix='gigamac_tpl_')
    try:
        sets = templates(chr_dir, uid, tmp, log)
        made = [s for s in sets if s in P.SETS]
        x0, y0, side = LM_FACE
        sc = side / 256.0
        # chr_10 (the grid icon) from the brightened render, every other set from the render
        for group, pic in (([s for s in made if s != 'chr_10'], art), ([s for s in made if s == 'chr_10'], brighten(art))):
            if not group:
                continue
            ui = FakeUI(P, chr_dir, pic, head, sq)
            P.UltUI = lambda _path, ui=ui: ui
            argv = ['ultimate_portraits.py', '--ult-ui', '-', '--s4-chr', chr_dir, '--templates', tmp, '--ult',
                    'littlemacg', '--ult-base', 'littlemac', '--ui-name', UI_NAME, '--s4-base', BASE_UI, '--name-text',
                    TITLE, '--out', out, '--costumes', '1-1', '--sets', ','.join(group),
                    '--cross', '%.6f,%.3f,%.3f' % (sc, x0 + 0.5 * sc - 0.5, y0 + 0.5 * sc - 0.5), '--no-tone',
                    '--stock-icon']
            for st, fit in SET_FITS.items():
                argv += ['--set-fit', '%s=%s' % (st, fit)]
            if fits:
                argv += ['--fits', fits]
            if contact and pic is art:
                argv += ['--contact', contact]
            old = sys.argv
            sys.argv = argv
            try:
                P.main()
            finally:
                sys.argv = old
        log.append('chr_10 from the render brightened (gamma %.2f, gain %.2f)' % (CHR10_GAMMA, CHR10_GAIN))
        missing = [s for s in sets if s not in P.SETS]
        if missing:
            log.append('sets Little Mac has that the framing doesn\'t make: %s (left out)' % missing)
        return sets
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--param-ui', action='append', required=True)
    ap.add_argument('--msbt', required=True)
    ap.add_argument('--chr', required=True)
    ap.add_argument('--model', required=True)
    ap.add_argument('--pac', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--rpx')
    ap.add_argument('--fits')
    ap.add_argument('--preview')
    ap.add_argument('--no-portraits', action='store_true')
    a = ap.parse_args()
    log = []
    uid, files = build_dbs(a.param_ui, a.out, log)
    if a.rpx:
        from kind_expand_test import Emu
        E = Emu(a.rpx)
        have = E.cstr(E.call(0x0293DCCC, uid)) if E.call(0x0293DCCC, uid) else None
        if have != UI_NAME:
            raise SystemExit('the executable names id %d %r, not %r (its kind_expand "gigamac" record\'s id must be the '
                             'database\'s)' % (uid, have, UI_NAME))
        log.append('%s: id %d -> %r (0x0293DCCC)' % (a.rpx, uid, have))
    build_msbt(a.msbt, a.out, uid, log)
    sets = []
    if not a.no_portraits:
        art, head, sq = render(a.model, a.pac, log)
        if a.preview:
            from PIL import Image
            import ultimate_portraits as P
            Image.fromarray(P.to_straight(art)).save(os.path.splitext(a.preview)[0] + '_render.png')
        sets = build_portraits(a.chr, uid, art, head, sq, a.out, a.fits, log, a.preview)
    json.dump({'id': uid, 'kind': KIND, 'ui_name': UI_NAME, 'title': TITLE, 'files': files, 'msbt': a.msbt,
               'chr': a.chr, 'sets': sets, 'model': a.model, 'pac': a.pac, 'pose': POSE, 'yaw': YAW, 'pitch': PITCH,
               'log': log}, open(os.path.join(a.out, 'gigamac_css.json'), 'w'), indent=1)
    print('\n'.join(log))


if __name__ == '__main__':
    main()
