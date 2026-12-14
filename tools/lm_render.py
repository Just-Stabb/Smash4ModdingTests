#!/usr/bin/env python3
"""Render a frame of a Lumen menu movie (.lm, with its texlist.lst / img-NNNNN.nut) to PNG, for checking edits
by eye (as tools/flx_render.py does for the HUD movies).

  python3 tools/lm_render.py DIR_OR_LM OUT.png [ROOT_FRAME|LABEL] [--scale S] [--bg RRGGBB] [--boxes] [--msbt M] [--outline]
      [--goto NAME=FRAME|LABEL[+N]]... [--atlas-colour N=RRGGBB]... [--colours]

Read with tools/chara_layout.py: shapes (F022 + F024 graphics: atlas, fill, x y u v vertices, u16 indices; atlas N =
img-0000N.nut), sprites (0x27: frames 0x01 of place 0x04 / remove 0x05, labels 0x2B), texts (0x25: drawn as grey
boxes with their name), transforms F003 (a b c d x y) / positions F103, colours F002 (4 x u16, 256 = 1). A sprite's
display list is played from frame 0 to the frame shown (place mode 1 adds, 2 changes the object at that depth;
remove takes the depth away). A child sprite shows the frame labelled with the nearest ancestor instance name it has
a label for (the menus' buttons do gotoAndStop(_parent._name)), else its first frame; --goto NAME=... shows every
instance named NAME at that frame instead (e.g. anim=on and anim=select+8: the Online menu's buttons not selected
and selected, settled). Colour transforms nest as Flash's do (mult x mult, add x the parent's mult + the parent's
add). Scripts are not run, but for one kind: a frame's action `[this.]CHILD` + `_root.FN` CallMethod where FN is a
root function that sets `target.transform.colorTransform = new flash.geom.ColorTransform(...)` (the menus'
initTxtClr / rvsTxtClr) replaces CHILD's own colour transform from that frame on, as the game does. --boxes outlines
every named instance with its name. --msbt: a text field whose instance name is an msbt label of M (`LABEL$...`, the
game's binding: the text drawer 0x02891A80) is drawn with that text instead, laid out as the runtime does (text ctor
0x0325A3E0, lines 0x0325B0BC): a stand-in font at the field's size (word 11, its low byte as an integer), its colour
(word 4, a colour row) through its colour transform as the text drawer does (below); its box is F004 row word 5 (x0 y0 x1 y1 from the place's
origin), read as 0x0326E6A0 does with no bound (a row past the table reads the bytes after it in the file); lines
from the box's top (word 15 between them), each line at the box's left + margin (word 8's high half 0), its right -
margin - width (1) or centred between them (2) (margins: words 12 + 14, word 13), broken glyph by glyph as the line
breaker 0x0325ABE0 does (autoSize off, as at load: a line that isn't empty gets no glyph that would make it wider
than the box's width - the margins, 0x0325ADE8; word 10's low byte is the HTML flag, not wrapping). A box that isn't
finite isn't drawn, nor is a line that lands off the screen (as in the game). Shapes whose atlas is missing (no .nut
next to the movie) are drawn untextured: white times their colour; with --outline only their quads' outlines (in
that colour, opaque) are drawn, except shapes whose vertices all sample one texel (solid geometry), which are
filled. --atlas-colour N=RRGGBB draws a missing atlas N as that one colour (filled, as solid geometry). Shapes are
coloured as the shader does (texel x mult + add); texts as the host's text drawer does: clamp(clamp(colour x mult) +
clamp(add)) per channel (0x02891680 clamps the two parts to 0 - 255 apart, 0x028918A8 adds them), the text's colour
row (word 4) read as 0 - 255 with alpha 1 (the ctor's 0x0325A660 / 0x0325A6B0). --colours prints each drawn shape's
and text's instance path and colour (0 - 255; a shape's is its --atlas-colour, else white, times its colour
transform: a texture's own texels aren't read for it).
"""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chara_layout as cl  # noqa: E402
import lm_actions  # noqa: E402
import nut  # noqa: E402

IDENT = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
FONTS = ['/usr/share/fonts/opentype/inter/Inter-Bold.otf', '/usr/share/fonts/opentype/inter/Inter-Black.otf',
         '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']


def mul(m, n):
    """m after n (both a b c d tx ty: x' = a x + c y + tx, y' = b x + d y + ty)"""
    a, b, c, d, tx, ty = m
    e, f, g, h, ux, uy = n
    return (a * e + c * f, b * e + d * f, a * g + c * h, b * g + d * h, a * ux + c * uy + tx, b * ux + d * uy + ty)


class Movie:
    def __init__(self, path):
        d = path if os.path.isdir(path) else os.path.dirname(path)
        lm_path = path if not os.path.isdir(path) else next(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.lm'))
        self.data = open(lm_path, 'rb').read()
        self.lm = cl.Lm(self.data)
        T = self.lm.tags
        self.pos = cl.table(T[self.lm.ti[cl.T_POSITIONS]][1], 2)
        self.xf = cl.table(T[self.lm.ti[cl.T_TRANSFORMS]][1], 6)
        b = T[self.lm.ti[0xF002]][1]
        n = struct.unpack('>I', b[:4])[0]
        self.colors = [np.array(struct.unpack('>4H', b[4 + 8 * i:12 + 8 * i]), float) / 256.0 for i in range(n)]
        self.tex = {}
        self.msbt = None
        self.outline = False
        self.goto = {}              # instance name -> frame (int) or label[+N]
        self.atlas_colour = {}      # missing atlas -> RGBA 0 - 1
        self.drawn = []             # (instance path, character, 'shape' / 'text', RGBA 0 - 255)
        self.actions = lm_actions.actions(self.lm)
        self.cx_funcs = self._colour_functions()
        for f in os.listdir(d):
            if f.startswith('img-') and f.endswith('.nut'):
                dn, ts = nut.load(os.path.join(d, f))
                im = nut.decode(dn, ts[0]).astype(np.float32) / 255.0
                if ts[0].fmt & 0x3F == 0x35:        # BC5: luminance (R) and alpha (G)
                    im = np.dstack([im[..., 0], im[..., 0], im[..., 0], im[..., 1]])
                elif ts[0].fmt & 0x3F == 0x34:      # BC4: alpha, white
                    im = np.dstack([np.ones_like(im[..., 0])] * 3 + [im[..., 0]])
                self.tex[int(f[4:9])] = im
        self.shapes, self.sprites, self.texts = {}, {}, {}
        i = 0
        while i < len(T):
            t, body = T[i]
            w = cl.words(body)
            if t == 0xF022:
                graphics, j = [], i + 1
                while j < len(T) and T[j][0] == 0xF024:
                    graphics.append(self._graphic(T[j][1]))
                    j += 1
                self.shapes[w[0]] = graphics
                i = j
                continue
            if t == 0x25:
                self.texts[w[0]] = (self.lm.sy[w[2]] if w[2] < len(self.lm.sy) else '', w)
            if t == cl.T_SPRITE:
                frames, labels, j = [], {}, i + 1
                while j < len(T) and T[j][0] not in (cl.T_SPRITE, cl.T_END, 0xF022, 0x25):
                    tt, bb = T[j]
                    ww = cl.words(bb)
                    if tt == cl.T_LABEL:
                        labels[self.lm.sy[ww[0]]] = ww[1]
                    elif tt == cl.T_FRAME:
                        frames.append([T[k] for k in range(j + 1, j + 1 + ww[1])])
                        j += 1 + ww[1]
                        continue
                    elif tt == 0xF105:
                        j += 1 + ww[1]
                        continue
                    j += 1
                self.sprites[w[0]] = (frames, labels)
                i = j
                continue
            i += 1
        self.root = cl.words(T[self.lm.ti[0xF00C]][1])[3]
        cw = cl.words(T[self.lm.ti[0xF00C]][1])
        self.size = tuple(int(v) for v in struct.unpack('>2f', struct.pack('>2I', cw[8], cw[9])))

    def _pushes(self, a, o, ln):
        """the values of a Push (AVM1 0x96) payload: symbols as strings, numbers, registers as ('r', n)"""
        out, q, sy = [], o, self.lm.sy
        while q < o + ln:
            ty = a[q]
            q += 1
            if ty in (0, 9):
                v = struct.unpack_from('<H', a, q)[0]
                q += 2
                out.append(sy[v] if v < len(sy) else None)
            elif ty == 8:
                out.append(sy[a[q]] if a[q] < len(sy) else None)
                q += 1
            elif ty == 7:
                out.append(struct.unpack_from('<i', a, q)[0])
                q += 4
            elif ty == 1:
                out.append(struct.unpack_from('<f', a, q)[0])
                q += 4
            elif ty == 6:
                out.append(struct.unpack_from('<d', a, q)[0])
                q += 8
            elif ty in (4, 5):
                out.append(('r', a[q]) if ty == 4 else bool(a[q]))
                q += 1
            else:
                out.append(None)
        return out

    def _ops(self, a):
        """[(op, pushed values or None)] of an action"""
        o, out = 0, []
        while o < len(a):
            op = a[o]
            o += 1
            vals = None
            if op >= 0x80:
                ln = struct.unpack_from('<H', a, o)[0]
                if op == 0x96:
                    vals = self._pushes(a, o + 2, ln)
                elif op == 0x8E:
                    vals = [self.lm.sy[struct.unpack_from('<H', a, o + 2)[0]]]
                o += 2 + ln
            out.append((op, vals))
        return out

    def _colour_functions(self):
        """{name: (mult RGBA, add RGBA 0 - 1)}: the root functions `function F(target) { target.transform.colorTransform
        = new flash.geom.ColorTransform(rm, gm, bm, am, ro, go, bo, ao) }` (DefineFunction2, then Push 'colorTransform',
        the 8 arguments last first, 8, 'flash')"""
        out = {}
        for a in self.actions:
            ops = self._ops(a)
            for k, (op, vals) in enumerate(ops):
                if op != 0x8E or k + 3 >= len(ops):
                    continue
                push = next((v for o2, v in ops[k + 1:k + 4] if o2 == 0x96 and v and v[0] == 'colorTransform'), None)
                if push and len(push) == 11 and push[9] == 8 and push[10] == 'flash':
                    args = [float(x) for x in reversed(push[1:9])]
                    out[vals[0]] = (np.array(args[:4]), np.array(args[4:]) / 255.0)
        return out

    def _action_cx(self, idx):
        """(child name, function) when action idx is `[this.]CHILD` + `_root.FN` CallMethod with FN a colour function"""
        if idx >= len(self.actions):
            return None
        names = [v for op, vals in self._ops(self.actions[idx]) if op == 0x96 for v in vals]
        fns = [v for v in names if isinstance(v, str) and v in self.cx_funcs]
        kids = [v for v in names if isinstance(v, str) and v not in self.cx_funcs and v not in ('this', '_root')]
        if len(fns) == 1 and len(kids) == 1 and any(op == 0x52 for op, _ in self._ops(self.actions[idx])):
            return kids[0], fns[0]
        return None

    def _graphic(self, b):
        atlas = struct.unpack('>I', b[:4])[0]
        fill, nv = struct.unpack('>HH', b[4:8])
        ni = struct.unpack('>I', b[8:12])[0]
        v = np.array(struct.unpack('>%df' % (4 * nv), b[12:12 + 16 * nv]), np.float32).reshape(nv, 4)
        idx = np.array(struct.unpack('>%dH' % ni, b[12 + 16 * nv:12 + 16 * nv + 2 * ni]), int).reshape(-1, 3)
        return atlas, fill, v, idx

    def matrix(self, i):
        if i == cl.NONE:
            return IDENT
        if i & cl.POS_FLAG:
            x, y = self.pos[i & 0xFFFF]
            return (1.0, 0.0, 0.0, 1.0, x, y)
        return tuple(self.xf[i])

    def display(self, cid, frame):
        """{depth: [char, name, matrix, colour mult, colour add]} after playing frames 0..frame of sprite cid"""
        frames, _ = self.sprites[cid]
        dl = {}
        cx = {}
        for f in frames[:frame + 1]:
            for t, body in f:
                w = cl.words(body)
                if t == 0x0C:
                    hit = self._action_cx(w[0])
                    if hit:
                        cx[hit[0]] = self.cx_funcs[hit[1]]
                if t == cl.T_PLACE:
                    depth, mode = w[5] >> 16, w[4] >> 16
                    name = self.lm.sy[w[3]] if w[3] else None
                    e = dl.get(depth)
                    if mode == 1 or e is None:
                        e = dl[depth] = [w[0], name, IDENT, None, None]
                    elif w[0] != 0xFFFFFFFF and w[0] != e[0] and mode != 2:
                        e[0] = w[0]
                    if name:
                        e[1] = name
                    if w[7] != cl.NONE or mode == 1:
                        e[2] = self.matrix(w[7])
                    if w[8] != cl.NONE and w[8] < len(self.colors):
                        e[3] = self.colors[w[8]]
                    if w[9] != cl.NONE and w[9] < len(self.colors):
                        e[4] = self.colors[w[9]]
                elif t == 0x05:
                    dl.pop(struct.unpack('>H', bytes(body[4:6]))[0], None)
        for e in dl.values():
            if e[1] in cx:
                e[3], e[4] = cx[e[1]]
        return dl

    def frame_of(self, cid, name):
        """the frame --goto gives instance `name` of sprite cid (None: not named, or a label it hasn't)"""
        g = self.goto.get(name)
        if g is None:
            return None
        if isinstance(g, int):
            return g
        label, _, n = g.partition('+')
        labels = self.sprites[cid][1]
        return labels[label] + int(n or 0) if label in labels else None

    def draw(self, img, cid, m, mulc, addc, path, frame, boxes):
        if cid in self.shapes:
            for atlas, fill, v, idx in self.shapes[cid]:
                xy = np.c_[v[:, 0] * m[0] + v[:, 1] * m[2] + m[4], v[:, 0] * m[1] + v[:, 1] * m[3] + m[5]]
                tex = self.tex.get(atlas)
                if tex is None and atlas in self.atlas_colour:
                    tex = np.array(self.atlas_colour[atlas], np.float32).reshape(1, 1, 4)
                tc = tex[tex.shape[0] // 2, tex.shape[1] // 2] if tex is not None and tex.size == 4 else np.ones(4)
                self.drawn.append((tuple(path), cid, 'shape', np.round(np.clip(tc * mulc + addc, 0, 1) * 255)))
                if tex is None and self.outline and np.ptp(v[:, 2:4], axis=0).max() > 1e-6:
                    col = np.clip(np.ones(4) * mulc + addc, 0, 1)
                    if col[3] > 0:
                        col[3] = 1.0
                        boxes.append(('outline', xy if len(v) == 4 else xy[idx.reshape(-1)], col))
                    continue
                for tri in idx:
                    self.raster(img, xy[tri], v[tri, 2:4], tex, fill, mulc, addc)
            return
        if cid in self.texts:
            name, w = self.texts[cid]
            self.drawn.append((tuple(path), cid, 'text', np.round(self.text_colour(w, mulc, addc) * 255)))
            p = [(m[4], m[5])]
            inst = path[-1] if path else ''
            label = inst.split('$')[0]
            if self.msbt is not None and label in self.msbt.labels:
                boxes.append(('msbt', self.msbt.text(label), (m, mulc, addc, w)))
            else:
                boxes.append(('text', name, p))
            return
        if cid not in self.sprites:
            return
        _frames, labels = self.sprites[cid]
        if frame is None and path:
            frame = self.frame_of(cid, path[-1])
        if frame is None:
            frame = 0
            for anc in reversed(path):
                if anc in labels:
                    frame = labels[anc]
                    break
        dl = self.display(cid, frame)
        for depth in sorted(dl):
            c, name, mm, cm, ca = dl[depth]
            m2 = mul(m, mm)
            cm2 = mulc * (cm if cm is not None else 1.0)
            ca2 = addc + (ca * mulc if ca is not None else 0.0)
            if name and boxes is not None:
                boxes.append(('inst', name, [(m2[4], m2[5])]))
            self.draw(img, c, m2, cm2, ca2, path + ([name] if name else []), None, boxes)

    def raster(self, img, xy, uv, tex, fill, mulc, addc):
        h, w = img.shape[:2]
        x0, y0 = np.floor(xy.min(0)).astype(int)
        x1, y1 = np.ceil(xy.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
        if x0 >= x1 or y0 >= y1:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1] + 0.5
        (ax, ay), (bx, by), (cx, cy) = xy
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            return
        l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not inside.any():
            return
        if tex is not None and tex.size == 4:
            col = np.broadcast_to(tex[0, 0], xs.shape + (4,))
        elif tex is not None and fill != 0:
            u = l1 * uv[0, 0] + l2 * uv[1, 0] + l3 * uv[2, 0]
            v = l1 * uv[0, 1] + l2 * uv[1, 1] + l3 * uv[2, 1]
            th, tw = tex.shape[:2]
            px = np.clip((u * tw).astype(int), 0, tw - 1)
            py = np.clip((v * th).astype(int), 0, th - 1)
            col = tex[py, px]
        else:
            col = np.ones(xs.shape + (4,), np.float32)
        col = np.clip(col * mulc + addc, 0, 1)
        a = col[..., 3:4] * inside[..., None]
        reg = img[y0:y1, x0:x1]
        reg[..., :3] = reg[..., :3] * (1 - a) + col[..., :3] * a
        reg[..., 3:4] = reg[..., 3:4] * (1 - a) + a

    def text_box(self, w):
        """a text character's box (x0, y0, x1, y1) from its place's origin: F004 row w[5], read as the runtime's 0x0326E6A0
        does (the table's first row + 16 * row, no bound), so a row past the table is the bytes after it; None past the file"""
        o = cl.HEADER
        for t, b in self.lm.tags:
            if t == 0xF004:
                break
            o += 8 + len(b)
        at = o + 12 + 16 * w[5]
        if at + 16 > len(self.data):
            return None
        return struct.unpack('>4f', self.data[at:at + 16])

    def text_colour(self, w, mulc, addc):
        """RGBA 0 - 1 of a text character drawn under colour transform (mulc, addc): the host's text drawer
        0x02891680 / 0x028918A8: clamp(clamp(colour x mult) + clamp(add)), the colour row read as 0 - 255, alpha 1"""
        raw = self.colors[w[4]] * 256.0 / 255.0 if w[4] < len(self.colors) else np.ones(4)
        col = np.r_[raw[:3], 1.0]
        return np.clip(np.clip(col * mulc, 0, 1) + np.clip(addc, 0, 1), 0, 1)

    def draw_text(self, out, text, m, mulc, addc, w):
        from PIL import ImageFont
        f32 = [struct.unpack('>f', struct.pack('>I', x))[0] for x in w]
        size = float(int(f32[11]) & 0xFF) if np.isfinite(f32[11]) else 0.0
        box = self.text_box(w)
        if not size or box is None or not all(np.isfinite(box)):
            return
        x0, y0, x1, y1 = box
        align = w[8] >> 16
        left = f32[12] + f32[14]
        left = left if left >= 0 else 0.0
        right, leading = f32[13], f32[15]
        scale = abs(m[0]) or 1.0
        font = None
        for f in FONTS:
            if os.path.exists(f):
                font = ImageFont.truetype(f, max(int(round(size * scale * 0.8)), 1))
                break
        if font is None:
            font = ImageFont.load_default()
        fill = self.text_colour(w, mulc, addc)
        if fill[3] <= 0:
            return
        dr = ImageDraw.Draw(out)

        def width(s):
            return dr.textlength(s, font=font) / scale
        # 0x0325ABE0: a line that isn't empty takes no glyph that would make it wider than width - margins
        # (0x0325ADE8 - 0x0325AE04, autoSize +0x13E off); 0x0A / 0x0D end a line
        room = np.float32(np.float32(np.float32(x1) - np.float32(x0)) - np.float32(left)) - np.float32(right)
        lines = []
        for para in text.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
            cur = ''
            for ch in para:
                if cur and width(cur + ch) > room:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
            lines.append(cur)
        y = y0
        for line in lines:
            lw = width(line)
            if align == 2:
                x = x0 + left + (x1 - right - (x0 + left)) * 0.5 - lw * 0.5
            elif align == 1:
                x = x1 - right - lw
            else:
                x = x0 + left
            sx, sy = x * m[0] + y * m[2] + m[4], x * m[1] + y * m[3] + m[5]
            if -4096 < sx < 8192 and -4096 < sy < 8192:
                dr.text((sx, sy), line, font=font, fill=tuple(int(c * 255) for c in fill))
            y += size + leading

    def render(self, frame=0, scale=1.0, bg=(0, 0, 0, 0), show_boxes=False):
        w, h = self.size
        img = np.zeros((h, w, 4), np.float32)
        img[...] = np.array(bg, np.float32) / 255.0
        boxes = []
        if isinstance(frame, str):
            frame = self.sprites[self.root][1][frame]
        self.draw(img, self.root, IDENT, np.ones(4, np.float32), np.zeros(4, np.float32), [], frame, boxes)
        out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA')
        dr = ImageDraw.Draw(out)
        for kind, name, p in boxes:
            if kind == 'outline':
                xy, col = name, p
                pts = [tuple(q) for q in xy]
                dr.line(pts + pts[:1], fill=tuple(int(c * 255) for c in col), width=2)
            elif kind == 'msbt':
                self.draw_text(out, name, *p)
            elif kind == 'text':
                x, y = p[0]
                dr.rectangle([x - 4, y - 4, x + 4, y + 4], outline=(255, 255, 0, 255))
                dr.text((x + 6, y - 6), name, fill=(255, 255, 0, 255))
            elif show_boxes and name:
                x, y = p[0]
                dr.text((x, y), name, fill=(0, 255, 255, 255))
        if scale != 1.0:
            out = out.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
        return out


def main():
    args = sys.argv[1:]
    scale, bg, boxes = 1.0, (0, 0, 0, 0), False
    if '--scale' in args:
        i = args.index('--scale')
        scale = float(args[i + 1])
        del args[i:i + 2]
    if '--bg' in args:
        i = args.index('--bg')
        v = int(args[i + 1], 16)
        bg = (v >> 16, v >> 8 & 255, v & 255, 255)
        del args[i:i + 2]
    if '--boxes' in args:
        args.remove('--boxes')
        boxes = True
    outline = '--outline' in args
    if outline:
        args.remove('--outline')
    gotos, atlas_colour = {}, {}
    while '--goto' in args:
        i = args.index('--goto')
        k, _, v = args[i + 1].partition('=')
        gotos[k] = int(v) if v.isdigit() else v
        del args[i:i + 2]
    while '--atlas-colour' in args:
        i = args.index('--atlas-colour')
        k, _, v = args[i + 1].partition('=')
        c = int(v, 16)
        atlas_colour[int(k)] = (c >> 16 & 255, c >> 8 & 255, c & 255, 255)
        del args[i:i + 2]
    report = '--colours' in args
    if report:
        args.remove('--colours')
    msbt_path = None
    if '--msbt' in args:
        i = args.index('--msbt')
        msbt_path = args[i + 1]
        del args[i:i + 2]
    if len(args) < 2:
        raise SystemExit(__doc__)
    frame = args[2] if len(args) > 2 else 0
    frame = int(frame) if str(frame).isdigit() else frame
    mv = Movie(args[0])
    mv.outline = outline
    mv.goto = gotos
    mv.atlas_colour = {k: tuple(x / 255.0 for x in v) for k, v in atlas_colour.items()}
    if msbt_path:
        import msbt
        mv.msbt = msbt.Msbt(open(msbt_path, 'rb').read())
    mv.render(frame, scale, bg, boxes).save(args[1])
    if report:
        for path, c, kind, rgba in mv.drawn:
            if rgba[3] > 0:
                print('%s %d %s %s' % ('/'.join(path), c, kind, tuple(int(x) for x in rgba)))


if __name__ == '__main__':
    main()
