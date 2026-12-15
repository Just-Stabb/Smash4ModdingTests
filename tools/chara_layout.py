#!/usr/bin/env python3
"""Character select grid arrangements in ui/lumen/chara/chara.lm (Lumen LMB): rewrite the
`num_NNN` frames of the face-layout sprite so every count from FIRST up has a clean grid.

  python3 tools/chara_layout.py IN.lm OUT.lm [--first 58] [--last N] [--style user4|user5|user5c|big|big4|big5|big5v]
                                [--face-char auto|ID] [--png sheet.png]

--last: only the counts up to N (the file grows ~3 KB a count; all of 58-96 is +130 KB)

The game shows `num_%03d` with the number of character select entries (0x028BEE20) and binds
face_001.. face_NNN in list order (0x028BE920). Each num_ frame of the layout sprite (the one with
the num_ labels whose placements are named face_NNN) is a delta on the previous frame; here every
face of a rewritten frame gets an explicit placement (existing tags re-aimed, move tags added),
so each rewritten frame no longer depends on the one before it.

Each num_ frame also has a keyframe (tag 0xF105, after the sprite's last frame): its full state,
which a goto shows; a rewritten frame's keyframe gets the same placements (v2 left them alone and,
reading the last frame's children up to the sprite's end, gave every keyframe num_096's).

Style user4 (the user's honeycomb CSS): 4 rows, odd rows from x -869.5, even rows from -807.5,
124.5 apart, rows at y -156.5 / -51 / 54.5 / 160 (their num_057); 15 + 14 + 15 + 14 = 58 fit at
scale 1, the last two entries at the right end of rows 3 and 4 (as their num_057). Above 58 the
grid gets more columns and is scaled down to the same width (transform matrices).

Style user5 (Squirtle on, `--first 63`): 5 rows in the 4 rows' height, icons at 0.75, rows of c / c - 1
(c >= 13) centred on the 4-row grid's centre, the last two entries at the right ends of rows 4 and 5;
past 19 columns (93 entries) narrower again to the 4-row grid's width.

Style user5c (GigaMac v3, `--first 66 --last 66`: the user's own 5-row file): user5's rows and spacing, filled in
order, the rows full but the last, which is centred and contiguous (on the honeycomb when its free slots are even,
else half a slot over): the select list's last two entries (the Mii tile, then random) right after the last
fighter instead of at the row ends.

Face symbols (--face-char): each count range's frames place their faces with their own face sprite, sized for that
range's grid (the user's file, vanilla's ranges; the chr_10 hexagon, hover frame and hit area at scale 1, footprint()):
  0x21d (541) num_013-016  hexagon 128 x 147      0x239 (569) num_049-052  hexagon 126 x 142
  0x225 (549) num_017-027  hexagon 114 x 131      0x241 (577) num_053-056  hexagon 126 x 142
  0x229 (553) num_028-033  hexagon  92 x 106      0x249 (585) num_057-065  hexagon 126 x 142, area 138 x 90
  0x231 (561) num_034-048  hexagon  85 x  97      0x251 (593) num_066-075  hexagon  68 x  78, area 120 x 90
                                                  0x259 (601) num_076-084  67 x 72;  0x261 (609) num_085-096  64 x 72
A range's first frame removes every face and places them anew with its symbol; the frames after it move them (deltas).
The user's honeycomb (57-65 at scale 0.75, 124.5 x 105.5 per unit: hexagons touching, hit areas overlapping, which
works in game) was drawn for 0x249; 0x251's art is half as wide, so at the same placements num_066 showed small icons
with gaps (GigaMac v3 - CSS big icons v1; user: "In previous versions all of the icons were connected"). --face-char
auto (the default): a count whose frame places every face anew keeps the previous count's symbol when its own
hexagon is smaller (num_066 -> 0x249), else its own; an ID forces one. A delta frame can't change symbol here (that
needs remove + place tags with new placement ids: refused). Only the keyframes are what the game shows (a goto); the
frames after a switched one (num_067-075) play through with the switched symbol, their keyframes untouched.

CSS icons v2 (`--first 66 --last 66 --style user5c`, auto -> 0x249): num_065's look plus one icon.

Style big (CSS big icons v1; user: "The CSS is still extremely small"): the icons as big as the free screen area
allows. The honeycomb of user5c (rows of c / c - 1 filled in list order, the last row centred, the Mii tile then
random right after the last fighter) with the row count that gives the biggest scale, scaled to fill the free area
(FREE_X / FREE_Y: measured on the user's Training screenshot, between the banner / back button and the player
panels' top line, between the panels' outer edges) and centred in it, with the chosen face symbol's footprint.
Spacing (spacing()): 'connected' (124.5 x 105.5, the user's: for a symbol whose hexagon fills it, 0x249), 'tight'
(hit areas overlap only in the gaps between hexagons) or 'vanilla' (no hit areas overlap). For 66 entries
(big_table, printed by the big styles): 0x249 connected 4 rows of 17 / 16 / 17 / 16 at 0.848 (hexagons 107 x 121
px of 1080p, touching; spans the panels' outer edges), 5 rows 0.815; 0x251 tight 4 rows 1.119 (76 x 87, gaps 31:
CSS big icons v1 shipped this at 1.12, superseded by v2), 5 rows 1.009. num_065 / v2 at 0.75 with 0x249: 95 x 107.

A keyframe that already differs from its frame in the input (the user's num_073) is left as it is; only the
rewritten frames' must match.
"""
import math
import struct
import sys

HEADER = 0x40
T_SYMBOLS, T_TRANSFORMS, T_POSITIONS = 0xF001, 0xF003, 0xF103
T_SPRITE, T_FRAME, T_LABEL, T_PLACE, T_REMOVE, T_END = 0x27, 0x1, 0x2B, 0x4, 0x5, 0xFF00
T_KEYFRAME = 0xF105
NONE = 0xFFFFFFFF
POS_FLAG = 0x80000000


def read_tags(d):
    out, o = [], HEADER
    while o < len(d):
        t, n = struct.unpack('>II', d[o:o + 8])
        out.append([t, bytearray(d[o + 8:o + 8 + 4 * n])])
        o += 8 + 4 * n
        if t == T_END:
            break
    assert o == len(d), (hex(o), len(d))
    return out


def write(head, tags):
    body = b''.join(struct.pack('>II', t, len(b) // 4) + bytes(b) for t, b in tags)
    h = bytearray(head)
    struct.pack_into('>I', h, 0x1C, HEADER + len(body))
    return bytes(h) + body


def words(b):
    return list(struct.unpack('>%dI' % (len(b) // 4), b))


def pack(w):
    return bytearray(struct.pack('>%dI' % len(w), *w))


def symbols(b):
    n = struct.unpack('>I', b[:4])[0]
    o, s = 4, []
    for _ in range(n):
        ln = struct.unpack('>I', b[o:o + 4])[0]
        o += 4
        s.append(bytes(b[o:o + ln]).decode('cp932', 'replace'))
        o += (ln + 4) & ~3
    return s


def table(b, k):
    n = struct.unpack('>I', b[:4])[0]
    return [struct.unpack('>%df' % k, bytes(b[4 + 4 * k * j:4 + 4 * k * (j + 1)])) for j in range(n)]


def append_rows(tag, rows, k):
    """append float rows to a positions (k=2) / transforms (k=6) table tag; return their indices"""
    n = struct.unpack('>I', tag[1][:4])[0]
    for r in rows:
        tag[1] += struct.pack('>%df' % k, *r)
    struct.pack_into('>I', tag[1], 0, n + len(rows))
    return list(range(n, n + len(rows)))


class Lm:
    def __init__(self, data):
        self.head = data[:HEADER]
        self.tags = read_tags(data)
        self.sy = symbols(self.tags[0][1])
        self.ti = {t: i for i, (t, _) in reversed(list(enumerate(self.tags)))}
        assert self.tags[self.ti[T_POSITIONS]][0] == T_POSITIONS

    def data(self):
        return write(self.head, self.tags)

    def layout_sprite(self):
        """tag index range of the sprite whose labels are num_NNN and whose places are face_NNN"""
        i = 0
        while i < len(self.tags):
            if self.tags[i][0] == T_SPRITE:
                j = i + 1
                while j < len(self.tags) and self.tags[j][0] in (T_FRAME, T_LABEL, T_PLACE, T_REMOVE, 0xC, 0xF105, 0xF014):
                    j += 1
                labs = [self.sy[words(b)[0]] for t, b in self.tags[i + 1:j] if t == T_LABEL]
                names = [self.sy[words(b)[3]] for t, b in self.tags[i + 1:j] if t == T_PLACE and words(b)[3]]
                if any(x.startswith('num_') for x in labs) and any(x.startswith('face_0') for x in names):
                    return i, j
                i = j
            else:
                i += 1
        raise SystemExit('no face layout sprite')

    def frames(self):
        """[(frame tag index, [tag indices of its children])], labels {frame: name}; a frame's
        children are the T_FRAME's count of tags after it (the sprite's keyframes follow its last
        frame: keyframes())"""
        a, b = self.layout_sprite()
        fr, labels = [], {}
        i = a + 1
        while i < b:
            t, body = self.tags[i]
            if t == T_LABEL:
                w = words(body)
                labels[w[1]] = self.sy[w[0]]
            elif t in (T_FRAME, T_KEYFRAME):
                n = words(body)[1]
                if t == T_FRAME:
                    fr.append([i, list(range(i + 1, i + 1 + n))])
                i += 1 + n
                continue
            i += 1
        return fr, labels

    def keyframes(self):
        """{frame: [tag indices of its keyframe's placements]}: the full display state of each frame,
        which a goto (the game's gotoAndStop num_NNN) shows"""
        a, b = self.layout_sprite()
        out = {}
        i = a + 1
        while i < b:
            t, body = self.tags[i]
            if t in (T_FRAME, T_KEYFRAME):
                w = words(body)
                if t == T_KEYFRAME:
                    out[w[0]] = list(range(i + 1, i + 1 + w[1]))
                i += 1 + w[1]
                continue
            i += 1
        return out

    def keyframe_state(self, f):
        """{depth: transform reference} of frame f's keyframe placements"""
        return {words(self.tags[i][1])[5] >> 16: words(self.tags[i][1])[7]
                for i in self.keyframes()[f] if self.tags[i][0] == T_PLACE}

    def simulate(self):
        """the display state after each frame: [{depth: {char, name, m}}]"""
        pos = table(self.tags[self.ti[T_POSITIONS]][1], 2)
        xf = table(self.tags[self.ti[T_TRANSFORMS]][1], 6)

        def mat(i):
            if i == NONE:
                return None
            if i & POS_FLAG:
                x, y = pos[i & 0xFFFF]
                return (1.0, 0.0, 0.0, 1.0, x, y)
            return xf[i]
        state, out = {}, []
        fr, _ = self.frames()
        for _fi, kids in fr:
            for i in kids:
                t, body = self.tags[i]
                w = words(body)
                if t == T_REMOVE:
                    state.pop(w[1] >> 16, None)
                elif t == T_PLACE:
                    d, mode = w[5] >> 16, w[4] >> 16
                    if mode == 1 or d not in state:
                        state[d] = dict(char=w[0], name=self.sy[w[3]] if w[3] else '', m=mat(w[7]))
                    elif w[7] != NONE:
                        state[d] = dict(state[d], m=mat(w[7]))
            out.append({d: dict(e) for d, e in state.items()})
        return out


def keyframes_match(lm, states, frames=None):
    """every keyframe (of `frames`, default all) = the state its frames build (the user's file holds to it)"""
    pos = table(lm.tags[lm.ti[T_POSITIONS]][1], 2)
    xf = table(lm.tags[lm.ti[T_TRANSFORMS]][1], 6)

    def mat(i):
        if i == NONE:
            return None
        if i & POS_FLAG:
            x, y = pos[i & 0xFFFF]
            return (1.0, 0.0, 0.0, 1.0, x, y)
        return xf[i]
    return all({d: mat(r) for d, r in lm.keyframe_state(f).items()} == {d: e['m'] for d, e in states[f].items()}
               for f in (range(len(states)) if frames is None else frames))


def faces(st):
    return {int(e['name'][5:]): (d, e) for d, e in st.items() if e['name'].startswith('face_0')}


# ---------------------------------------------------------------- the select list
def css_entries(db_data):
    """the character select's entries in list order, from ui_character_db.bin's bytes (the list builder 0x028BF6AC,
    docs/new-fighter-slot.md): the shown (+0x05), non-Mii (+0x1C) rows but random (id 0), sorted by the first sort key
    (+0x20), the DLC ones (+0x1D) after them sorted the same, then the one Mii tile (when a Mii row is shown) and random
    -> [character id, 'mii', 'random']; the layout frame shown is num_<len>"""
    import s4param
    items = s4param.parse(db_data)
    g = [x for x in items if isinstance(x, list) and x[0] == 'group'][0][2]
    rows = [(e[0][1], e[2][1], e[9][1], e[10][1], e[13][1]) for e in g]
    shown = [r for r in rows if r[1] == 1 and r[2] == 0 and r[0] != 0]
    main = sorted((r for r in shown if not r[3]), key=lambda r: r[4])
    dlc = sorted((r for r in shown if r[3]), key=lambda r: r[4])
    miis = any(r[1] == 1 and r[2] == 1 for r in rows)
    return [r[0] for r in main + dlc] + (['mii'] if miis else []) + ['random']


def grid(lm, count):
    """{face number: (x, y, scale)} of frame num_<count>'s keyframe (what the game's goto shows), or None"""
    fr, labels = lm.frames()
    f = {v: k for k, v in labels.items()}.get('num_%03d' % count)
    if f is None:
        return None
    pos = table(lm.tags[lm.ti[T_POSITIONS]][1], 2)
    xf = table(lm.tags[lm.ti[T_TRANSFORMS]][1], 6)
    st = lm.simulate()[f]
    key = lm.keyframe_state(f)
    out = {}
    for d, e in st.items():
        if e['name'].startswith('face_0') and d in key and key[d] != NONE:
            r = key[d]
            m = (1.0, 0.0, 0.0, 1.0) + pos[r & 0xFFFF] if r & POS_FLAG else xf[r]
            out[int(e['name'][5:])] = (m[4], m[5], m[0])
    return out


def grid_problems(faces, count):
    """(errors, warnings) of a face grid for `count` entries: faces missing / overlapping, a gap inside a row, random
    (the last entry) not right after the one before it"""
    err, warn = [], []
    missing = [k for k in range(1, count + 1) if k not in faces]
    if missing:
        err.append('faces missing: %s' % missing)
    ks = [k for k in range(1, count + 1) if k in faces]
    if not ks:
        return err, warn
    rows = {}
    for k in ks:
        rows.setdefault(round(faces[k][1]), []).append(k)
    gaps = []
    for r in rows.values():
        xs = sorted(faces[k][0] for k in r)
        gaps += [b - a for a, b in zip(xs, xs[1:]) if b - a > 1]
    gaps.sort()
    step = gaps[len(gaps) // 2] if gaps else DX * min(faces[k][2] for k in ks)     # the usual spacing in a row
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            (xa, ya, _), (xb, yb, _) = faces[a], faces[b]
            if math.hypot(xa - xb, ya - yb) < 0.7 * step:
                err.append('faces %d and %d overlap (%.0f, %.0f) / (%.0f, %.0f)' % (a, b, xa, ya, xb, yb))
    for y, r in sorted(rows.items()):
        r.sort(key=lambda k: faces[k][0])
        for a, b in zip(r, r[1:]):
            if faces[b][0] - faces[a][0] > 1.5 * step:
                err.append('row y %d: an empty slot between faces %d and %d (x %.0f -> %.0f, a step is %.0f)'
                           % (y, a, b, faces[a][0], faces[b][0], step))
    if count >= 2 and count in faces and count - 1 in faces:
        (xa, ya, _), (xb, yb, _) = faces[count - 1], faces[count]
        if abs(ya - yb) > 1 or not 0.5 * step < xb - xa < 1.5 * step:
            warn.append('random (face %d) is not right after face %d: (%.0f, %.0f) / (%.0f, %.0f)'
                        % (count, count - 1, xb, yb, xa, ya))
    return err, warn


# ---------------------------------------------------------------- layouts
ROWS_Y = [-156.5, -51.0, 54.5, 160.0]
ODD_X0, EVEN_X0, DX = -869.5, -807.5, 124.5


def user4(n):
    """[(x, y, scale)] for faces 1..n: the user's 4-row honeycomb, scaled down past 58"""
    c = max(15, math.ceil((n + 2) / 4))           # odd-row columns; capacity 4c - 2
    s = 14.0 / (c - 1)
    cx, cy = (ODD_X0 + ODD_X0 + 14 * DX) / 2, (ROWS_Y[0] + ROWS_Y[3]) / 2
    dx, dy = DX * s, (ROWS_Y[1] - ROWS_Y[0]) * s

    def slot(r, k):
        if s == 1.0:
            return ((ODD_X0 if r % 2 == 0 else EVEN_X0) + k * DX, ROWS_Y[r])
        x0 = cx - (c - 1) * dx / 2 + (dx / 2 if r % 2 else 0)
        return (x0 + k * dx, cy + (r - 1.5) * dy)
    caps = [c, c - 1, c, c - 1]
    # the last two entries at the right ends of rows 3 and 4 (as the user's num_057)
    ends = [slot(2, caps[2] - 1), slot(3, caps[3] - 1)]
    fill = caps[:2] + [caps[2] - 1, caps[3] - 1]
    out, rest = [], n - 2
    for r in range(4):
        for k in range(fill[r]):
            if len(out) < rest:
                out.append(slot(r, k))
    assert len(out) == rest, (n, len(out))
    return [(x, y, s) for x, y in out + ends]


def user5(n):
    """[(x, y, scale)] for faces 1..n: the honeycomb in 5 rows in the 4 rows' height (icons at 0.75),
    rows of c / c - 1 centred on the 4-row grid's centre, narrower still past 19 columns"""
    c = max(13, math.ceil((n + 2) / 5))           # odd-row columns; capacity 5c - 2
    s = min(0.75, 14.0 / (c - 1))
    cx, cy = (ODD_X0 + ODD_X0 + 14 * DX) / 2, (ROWS_Y[0] + ROWS_Y[3]) / 2
    dx, dy = DX * s, (ROWS_Y[3] - ROWS_Y[0]) / 4

    def slot(r, k):
        x0 = cx - (c - 1) * dx / 2 + (dx / 2 if r % 2 else 0)
        return (x0 + k * dx, cy + (r - 2) * dy)
    caps = [c, c - 1, c, c - 1, c]
    # the last two entries at the right ends of rows 4 and 5, as user4 keeps them on its last two rows
    ends = [slot(3, caps[3] - 1), slot(4, caps[4] - 1)]
    fill = caps[:3] + [caps[3] - 1, caps[4] - 1]
    out, rest = [], n - 2
    for r in range(5):
        for k in range(fill[r]):
            if len(out) < rest:
                out.append(slot(r, k))
    assert len(out) == rest, (n, len(out))
    return [(x, y, s) for x, y in out + ends]


def user5c(n):
    """[(x, y, scale)] for faces 1..n: user5's grid filled row by row in list order, the last row centred"""
    c = max(13, math.ceil((n + 2) / 5))
    s = min(0.75, 14.0 / (c - 1))
    cx, cy = (ODD_X0 + ODD_X0 + 14 * DX) / 2, (ROWS_Y[0] + ROWS_Y[3]) / 2
    dx, dy = DX * s, (ROWS_Y[3] - ROWS_Y[0]) / 4
    caps = [c, c - 1, c, c - 1, c]
    out, left = [], n
    for r in range(5):
        m = min(left, caps[r])
        x0 = cx - (m - 1) * dx / 2          # centred: a full row is user5's
        out += [(x0 + k * dx, cy + (r - 2) * dy) for k in range(m)]
        left -= m
    assert left == 0, (n, 'more entries than 5 rows hold')
    return [(round(x, 4), round(y, 4), s) for x, y in out]


# ---------------------------------------------------------------- face symbols and their footprints
# The chr_10 icons' hexagon inside the face_rep quad (190 x 126, uv 0.004-0.996 of the 192 x 128 icon): opaque texels
# 41-150 x 1-126, every roster icon of the user's (Omakase for random, Miiall for the Mii tile too).
HEX_FRAC = (109.75 / 190.0, 126.07 / 126.0)


def char_tags(lm):
    """{character id: tag index} of the shapes (F022) and sprites (0x27)"""
    if not hasattr(lm, '_defs'):
        lm._defs = {}
        for i, (t, b) in enumerate(lm.tags):
            if t in (0xF022, T_SPRITE):
                lm._defs.setdefault(words(b)[0], i)
    return lm._defs


def char_bounds(lm, cid, depth=0):
    """(x0, y0, x1, y1) of a shape, or of a sprite's first frame (its children's bounds, transformed)"""
    i = char_tags(lm).get(cid)
    if i is None or depth > 6:
        return None
    t, b = lm.tags[i]
    if t == 0xF022:
        return table(lm.tags[lm.ti[0xF004]][1], 4)[words(b)[2]]
    box = None
    for _cid, m, _name in first_frame(lm, i):
        c = char_bounds(lm, _cid, depth + 1)
        if c and m:
            xs = [m[0] * x + m[4] for x in (c[0], c[2])]
            ys = [m[3] * y + m[5] for y in (c[1], c[3])]
            c = (min(xs), min(ys), max(xs), max(ys))
            box = c if box is None else (min(box[0], c[0]), min(box[1], c[1]), max(box[2], c[2]), max(box[3], c[3]))
    return box


def first_frame(lm, i):
    """[(char, matrix, name)] that sprite tag i's first frame places"""
    pos = table(lm.tags[lm.ti[T_POSITIONS]][1], 2)
    xf = table(lm.tags[lm.ti[T_TRANSFORMS]][1], 6)
    out, j = [], i + 1
    while lm.tags[j][0] != T_FRAME:           # past its labels
        j += 1
    n = words(lm.tags[j][1])[1]
    for k in range(j + 1, j + 1 + n):
        t, b = lm.tags[k]
        w = words(b)
        if t == T_PLACE and w[0] and (w[4] >> 16) == 1:
            r = w[7]
            m = None if r == NONE else ((1.0, 0.0, 0.0, 1.0) + tuple(pos[r & 0xFFFF]) if r & POS_FLAG else xf[r])
            out.append((w[0], m, lm.sy[w[3]] if w[3] else ''))
    return out


def footprint(lm, cid):
    """a face symbol's parts at scale 1, in layout units: hex (x0, y0, x1, y1: the chr_10 hexagon, from face_rep's
    transform), frame (the hover frame's bounds), area (the hit area's)"""
    parts = {name: (c, m) for c, m, name in first_frame(lm, char_tags(lm)[cid])}
    c, m = parts['face_rep']
    q = char_bounds(lm, c)
    hw, hh = (q[2] - q[0]) * HEX_FRAC[0] * m[0] / 2, (q[3] - q[1]) * HEX_FRAC[1] * m[3] / 2
    out = {'char': cid, 'hex': (m[4] - hw, m[5] - hh, m[4] + hw, m[5] + hh)}
    for k in ('frame', 'area'):
        c, m = parts[k]
        b = char_bounds(lm, c)
        out[k] = (m[0] * b[0] + m[4], m[3] * b[1] + m[5], m[0] * b[2] + m[4], m[3] * b[3] + m[5])
    return out


def fp_size(fp):
    return {k: (round(v[2] - v[0], 1), round(v[3] - v[1], 1)) for k, v in fp.items() if k != 'char'}


# 0x251 (593), the symbol the user's file gives num_066-075, measured as above (big() without a file)
FP_593 = {'char': 593, 'hex': (-34.05, -43.99, 34.05, 33.99), 'frame': (-59.05, -43.97, 59.05, 43.97),
          'area': (-60.0, -45.0, 60.0, 45.0)}


# ---------------------------------------------------------------- big: as big as the free screen area allows
# The free screen area in layout units, measured on the user's 1254 x 720 Training screenshot (48 icon centres of
# user5c's num_066 fit px = 631.52 + 0.66658 u, py = 248.74 + 0.66712 v, residuals < 0.7 px: a unit is one pixel of
# 1920 x 1080): the banner ends at y 79 px, the back button (x 34-95) at 81, the P1 / CPU panels start at y 407 at
# x 33-328 / 937-1231 (their art up to ~398) and every player panel of a 4-player screen sits on that line too.
# Hexes stay between the panels' outer edges (x 33-1231 px), hex tops 6 px under the banner, hover frames 6 px over
# the panels' art (y 85-392 px).
FREE_X = (-897.9, 899.3)
FREE_Y = (-245.4, 214.7)
# The user's own honeycomb for 57-65 (and vanilla's spacing): 124.5 x 105.5 per unit of scale, 0x249's hexagons
# (126.2 x 142.5) touching.
CONNECTED = (124.5, 105.5)


def spacing(fp, kind):
    """(dx, dy) per unit of scale. 'connected': CONNECTED, the hexagons touching (for a symbol whose art fills it).
    'tight': hit areas may overlap, but only in the gaps between hexagons: no hexagon reaches into another face's hit
    area and a hover frame covers no other hexagon (dx > the area's / the frame's half width + the hexagon's; dy > the
    area's height: the next row's hexagon tip clears this area's lower edge and the rows' areas stay apart), nor into
    another hexagon (dx >= its width, dy >= 3/4 of its height), 2 to spare. 'vanilla': no two hit areas overlap at
    all either."""
    hw, hh = fp['hex'][2] - fp['hex'][0], fp['hex'][3] - fp['hex'][1]
    aw, ah = fp['area'][2] - fp['area'][0], fp['area'][3] - fp['area'][1]
    fw = max(-fp['frame'][0], fp['frame'][2])
    tight = (max(aw / 2 + hw / 2, fw + hw / 2, hw) + 2, max(ah, 0.75 * hh) + 2)
    if kind == 'connected':
        return CONNECTED
    if kind == 'tight':
        return tight
    return (max(aw, tight[0]), tight[1])


def default_spacing(fp):
    """'connected' when the symbol's hexagon fills the honeycomb (0x249: 126 wide), else 'tight' (0x251: 68)"""
    return 'connected' if fp['hex'][2] - fp['hex'][0] >= 0.95 * CONNECTED[0] else 'tight'


def big_fit(n, rows, kind=None, fp=FP_593):
    """(scale, odd-row columns) of the biggest honeycomb of `rows` rows (c / c - 1 icons) holding n faces in FREE_X / FREE_Y"""
    kx, ky = spacing(fp, kind or default_spacing(fp))
    c = math.ceil((n + rows // 2) / rows)
    top, bottom = min(fp['hex'][1], fp['frame'][1]), max(fp['hex'][3], fp['frame'][3])
    wide = (c - 1) * kx + fp['hex'][2] - fp['hex'][0]                # hex edge to hex edge, a full odd row
    tall = (rows - 1) * ky + bottom - top                            # first row's top to last row's bottom
    s = min((FREE_X[1] - FREE_X[0]) / wide, (FREE_Y[1] - FREE_Y[0]) / tall)
    return math.floor(s * 1000) / 1000, c


def big(n, rows=None, kind=None, fp=None):
    """[(x, y, scale)] for faces 1..n: the honeycomb (rows of c / c - 1, filled in list order, the last row centred) with
    the row count that gives the biggest icons, scaled to fill FREE_X / FREE_Y, centred in them"""
    fp = fp or FP_593
    kind = kind or default_spacing(fp)
    if rows is None:
        rows = max(range(2, 9), key=lambda r: big_fit(n, r, kind, fp)[0])
    s, c = big_fit(n, rows, kind, fp)
    kx, ky = spacing(fp, kind)
    dx, dy = kx * s, ky * s
    top, bottom = min(fp['hex'][1], fp['frame'][1]), max(fp['hex'][3], fp['frame'][3])
    cx, cy = sum(FREE_X) / 2, sum(FREE_Y) / 2 - (top + bottom) * s / 2  # [first row's top, last row's bottom] centred
    caps = [c - (r % 2) for r in range(rows)]
    out, left = [], n
    for r in range(rows):
        m = min(left, caps[r])
        x0 = cx - (m - 1) * dx / 2
        out += [(x0 + k * dx, cy + (r - (rows - 1) / 2) * dy) for k in range(m)]
        left -= m
    assert left == 0, (n, rows)
    return [(round(x, 4), round(y, 4), s) for x, y in out]


def big_table(n, fp=FP_593):
    """the scale each row count / spacing gives n faces with face symbol fp (printed by --style big*)"""
    out = []
    hw, hh = fp['hex'][2] - fp['hex'][0], fp['hex'][3] - fp['hex'][1]
    for sp in ('connected', 'tight', 'vanilla'):
        kx, ky = spacing(fp, sp)
        for r in range(3, 7):
            s, c = big_fit(n, r, sp, fp)
            fill, left = [], n
            for k in range(r):
                fill.append(min(left, c - k % 2))
                left -= fill[-1]
            out.append('0x%x %-9s %d rows (%s): scale %.3f, hexagons %.0f x %.0f (1080p px), %s'
                       % (fp['char'], sp, r, '/'.join(map(str, fill)), s, hw * s, hh * s,
                          'touching' if abs(kx - hw) < 0.05 * hw else 'gap %.0f' % ((kx - hw) * s) if kx > hw
                          else 'overlap %.0f' % ((hw - kx) * s)))
    return out


def _big(rows=None, kind=None):
    f = lambda n, fp=None: big(n, rows, kind, fp)        # noqa: E731
    f.footprint = True
    return f


STYLES = {'user4': user4, 'user5': user5, 'user5c': user5c, 'big': _big(), 'big4': _big(4), 'big5': _big(5),
          'big5v': _big(5, 'vanilla')}


def frame_symbol(states, labels, n):
    """the face symbol frame num_<n> shows (its faces' character), or None"""
    f = {v: k for k, v in labels.items()}.get('num_%03d' % n)
    if f is None:
        return None
    chars = {e['char'] for _d, e in faces(states[f]).values()}
    return chars.pop() if len(chars) == 1 else None


# ---------------------------------------------------------------- what each face shows (port_check U4)
SCREEN = (960.0, 540.0)          # the layout's half size: faces are placed about the screen's centre (x -870 .. 610)


def texlist_names(data):
    """{texture name: atlas index} of a lumen texlist.lst (ui/lumen/chara/texlist.lst: chara_face_rep_01 .. 96 are
    atlases 3 .. 98; the face binder 0x028BE920 replaces the texture named chara_face_rep_%02d, the 1-based face
    number, with the entry's chr_10 portrait)"""
    _na, ne, _fo, eo, no = struct.unpack('>IHHHH', data[4:16])
    out = {}
    for k in range(ne):
        o = eo + 0x20 * k
        n1 = struct.unpack('>I', data[o:o + 4])[0]
        atlas = struct.unpack('>H', data[o + 0x1C:o + 0x1E])[0]
        e = data.index(b'\0', no + n1)
        out[data[no + n1:e].decode('latin1')] = atlas
    return out


def sprite_frames(lm, cid):
    """(labels {name: frame}, frames [[tag index]], keyframes {frame: [tag index]}) of sprite cid"""
    i = char_tags(lm).get(cid)
    if i is None or lm.tags[i][0] != T_SPRITE:
        return None
    labels, frames, keys = {}, [], {}
    j = i + 1
    while j < len(lm.tags) and lm.tags[j][0] in (T_FRAME, T_LABEL, T_PLACE, T_REMOVE, 0xC, T_KEYFRAME, 0xF014):
        t, body = lm.tags[j]
        w = words(body)
        if t == T_LABEL:
            labels[lm.sy[w[0]]] = w[1]
        elif t in (T_FRAME, T_KEYFRAME):
            kids = list(range(j + 1, j + 1 + w[1]))
            if t == T_FRAME:
                frames.append(kids)
            else:
                keys[w[0]] = kids
            j += 1 + w[1]
            continue
        j += 1
    return labels, frames, keys


def shape_atlases(lm):
    """{shape id: {atlas index}} (a shape's F024 graphics)"""
    if not hasattr(lm, '_atl'):
        lm._atl, cur = {}, None
        for t, b in lm.tags:
            if t == 0xF022:
                cur = words(b)[0]
            elif t == 0xF024 and cur is not None:
                lm._atl.setdefault(cur, set()).add(words(b)[0])
            else:
                cur = None
    return lm._atl


def face_problems(lm, count, tex=None):
    """errors of what the select screen's faces 1 .. count show at frame num_<count>'s keyframe (the game's goto):
    a face not placed, placed with a symbol that has no face_rep (no portrait), a transform that hides it (scale ~0,
    not finite) or puts its centre off the screen; the portrait sprite (face_rep's rep_lock_mc: labels face_NNN, each
    showing one texlist image) without face_NNN, or showing another image than chara_face_rep_NN (the texture the face
    binder replaces with entry NN's chr_10); with tex (texlist_names()), no chara_face_rep_NN. [] when all is well."""
    err = []
    fr, labels = lm.frames()
    f = {v: k for k, v in labels.items()}.get('num_%03d' % count)
    if f is None:
        return ['no frame num_%03d' % count]
    pos = table(lm.tags[lm.ti[T_POSITIONS]][1], 2)
    xf = table(lm.tags[lm.ti[T_TRANSFORMS]][1], 6)
    st = lm.simulate()[f]
    names = {d: e['name'] for d, e in st.items()}
    placed = {}
    for i in lm.keyframes().get(f, []):
        t, b = lm.tags[i]
        if t != T_PLACE:
            continue
        w = words(b)
        d = w[5] >> 16
        nm = lm.sy[w[3]] if w[3] else names.get(d, '')
        if nm.startswith('face_0'):
            placed[int(nm[5:])] = (w[0] or st.get(d, {}).get('char'), w[7])
    rep_sprites = set()
    for k in range(1, count + 1):
        if k not in placed:
            err.append('face_%03d: not placed in the keyframe (no portrait)' % k)
            continue
        cid, r = placed[k]
        parts = {name: c for c, _m, name in first_frame(lm, char_tags(lm)[cid])} if cid in char_tags(lm) else {}
        if 'face_rep' not in parts:
            err.append('face_%03d: its symbol 0x%x has no face_rep (no portrait)' % (k, cid or 0))
        else:
            rep_sprites.add(parts['face_rep'])
        if r == NONE:
            continue
        m = (1.0, 0.0, 0.0, 1.0) + tuple(pos[r & 0xFFFF]) if r & POS_FLAG else tuple(xf[r])
        if not all(math.isfinite(v) for v in m):
            err.append('face_%03d: transform not finite %s' % (k, m))
            continue
        if abs(m[0] * m[3] - m[1] * m[2]) < 1e-4:
            err.append('face_%03d: scale 0 (%g, %g): drawn at no size' % (k, m[0], m[3]))
        if abs(m[4]) > SCREEN[0] or abs(m[5]) > SCREEN[1]:
            err.append('face_%03d: centre (%.0f, %.0f) off the screen' % (k, m[4], m[5]))
    for rs in sorted(rep_sprites):
        lock = {name: c for c, _m, name in first_frame(lm, char_tags(lm)[rs])}.get('rep_lock_mc') \
            if rs in char_tags(lm) and lm.tags[char_tags(lm)[rs]][0] == T_SPRITE else None
        sf = sprite_frames(lm, lock) if lock is not None else None
        if sf is None:
            err.append('face_rep 0x%x: no rep_lock_mc sprite (the portrait)' % rs)
            continue
        labs, frames, keys = sf
        atl = shape_atlases(lm)
        for k in range(1, count + 1):
            want = tex.get('chara_face_rep_%02d' % k) if tex is not None else None
            if tex is not None and want is None:
                err.append('face_%03d: texlist.lst has no chara_face_rep_%02d (nothing for the binder to replace)' % (k, k))
            fi = labs.get('face_%03d' % k)
            if fi is None:
                err.append('face_%03d: rep_lock_mc 0x%x has no label face_%03d' % (k, lock, k))
                continue
            tags = keys.get(fi, frames[fi] if fi < len(frames) else [])
            shown = set()
            for i in tags:
                t, b = lm.tags[i]
                if t == T_PLACE and words(b)[0]:
                    shown |= atl.get(words(b)[0], set())
            if not shown:
                err.append('face_%03d: rep_lock_mc frame face_%03d shows no image' % (k, k))
            elif want is not None and shown != {want}:
                err.append('face_%03d: rep_lock_mc frame face_%03d shows atlas %s, chara_face_rep_%02d is atlas %d'
                           % (k, k, sorted(shown), k, want))
    return err


def relayout(lm, first, style, last=None, face_char='auto'):
    """rewrite frames num_<first>..num_<last>; face_char: the face symbol (character id) their faces get, or 'auto':
    a count whose frame places every face anew (a symbol range's first count: num_066 ...) keeps the previous count's
    symbol when its own hexagon is smaller (0x251's in the user's file is half 0x249's), else its own"""
    fr, labels = lm.frames()
    states = lm.simulate()
    changed, chosen, fps = [], {}, {}

    def fp_of(c):
        if c not in fps:
            fps[c] = footprint(lm, c)
        return fps[c]

    def hex_area(c):
        h = fp_of(c)['hex']
        return (h[2] - h[0]) * (h[3] - h[1])
    for fi in range(len(fr)):
        fr, labels = lm.frames()          # tag indices move with every insert
        ftag, kids = fr[fi]
        lab = labels.get(fi, '')
        if not lab.startswith('num_'):
            continue
        n = int(lab[4:])
        if n < first or (last and n > last):
            continue
        st = faces(states[fi])
        assert sorted(st) == list(range(1, n + 1)), (lab, sorted(st)[:5], len(st))
        own = frame_symbol(states, labels, n)
        if own is None:
            # a delta frame (its faces moved, not placed anew) that still places a new face (num_067 in the user's
            # file: face 67 added to num_066's faces; Yuya phase 1's CSS): the new face takes the symbol the frame's
            # other faces show, the last symbol chosen or placed before it
            m = n - 1
            while m > 0 and own is None:
                own = chosen.get(m) or frame_symbol(states, labels, m)
                m -= 1
        new_at = {words(lm.tags[i][1])[5] >> 16 for i in kids
                  if lm.tags[i][0] == T_PLACE and (words(lm.tags[i][1])[4] >> 16) == 1 and words(lm.tags[i][1])[0]}
        fresh = all(d in new_at for d, _e in st.values())          # every face placed anew in this frame
        if face_char == 'auto':
            prev = chosen.get(n - 1) or frame_symbol(states, labels, n - 1)
            sym = prev if fresh and prev and own and hex_area(prev) > hex_area(own) else own
        else:
            sym = int(face_char, 0) if isinstance(face_char, str) else face_char
        if sym != own and not fresh:
            raise SystemExit('%s: its faces are moved, not placed anew (a delta on num_%03d): a new face symbol there '
                             'needs remove + place tags, not written by this tool' % (lab, n - 1))
        chosen[n] = sym
        want = style(n, fp_of(sym)) if getattr(style, 'footprint', False) else style(n)
        pos_rows, xf_rows, keys = [], [], []
        for k in range(1, n + 1):
            x, y, s = want[k - 1]
            if s == 1.0:
                keys.append(('p', len(pos_rows)))
                pos_rows.append((x, y))
            else:
                keys.append(('x', len(xf_rows)))
                xf_rows.append((s, 0.0, 0.0, s, x, y))
        pidx = append_rows(lm.tags[lm.ti[T_POSITIONS]], pos_rows, 2)
        xidx = append_rows(lm.tags[lm.ti[T_TRANSFORMS]], xf_rows, 6)
        ref = {}
        for k, (kind, j) in zip(range(1, n + 1), keys):
            ref[k] = (POS_FLAG | pidx[j]) if kind == 'p' else xidx[j]
        by_depth = {d: k for k, (d, _e) in st.items()}
        touched = set()
        for i in kids:
            t, body = lm.tags[i]
            if t != T_PLACE:
                continue
            w = words(body)
            d = w[5] >> 16
            if d in by_depth:
                w[7] = ref[by_depth[d]]
                if (w[4] >> 16) == 1 and w[0]:
                    w[0] = sym                      # the face symbol (fresh frames only: checked above)
                lm.tags[i][1] = pack(w)
                touched.add(d)
        add = []
        for k in range(1, n + 1):
            d = st[k][0]
            if d not in touched:
                add.append([T_PLACE, pack([0, NONE, 0, 0, 0x20000, d << 16, 0, ref[k], NONE, NONE, 0, 0])])
        fw = words(lm.tags[ftag][1])
        fw[1] += len(add)
        lm.tags[ftag][1] = pack(fw)
        at = (kids[-1] + 1) if kids else ftag + 1
        lm.tags[at:at] = add
        # the frame's keyframe (its full state, what a goto shows): the same placements
        moved = set()
        for i in lm.keyframes()[fi]:
            t, body = lm.tags[i]
            w = words(body)
            if t == T_PLACE and (w[5] >> 16) in by_depth:
                w[7] = ref[by_depth[w[5] >> 16]]
                w[0] = sym
                lm.tags[i][1] = pack(w)
                moved.add(w[5] >> 16)
        assert moved == set(by_depth), (lab, 'faces missing from the keyframe')
        changed.append((lab, len(add), sym))
        lm.ti = {t: i for i, (t, _) in reversed(list(enumerate(lm.tags)))}
    return changed


def sheet(lm, counts, path):
    from PIL import Image, ImageDraw
    states = lm.simulate()
    fr, labels = lm.frames()
    lab2f = {v: k for k, v in labels.items()}
    W, H = 520, 190
    img = Image.new('RGB', (W, H * len(counts)), (30, 30, 40))
    d = ImageDraw.Draw(img)
    for r, n in enumerate(counts):
        st = faces(states[lab2f['num_%03d' % n]])
        oy = r * H
        d.text((4, oy + 2), 'num_%03d: %d faces' % (n, len(st)), fill=(255, 255, 0))
        for k, (_dep, e) in st.items():
            m = e['m']
            x, y, s = W / 2 + m[4] * 0.25, oy + H / 2 + 8 + m[5] * 0.33, m[0]
            hw = 15 * s
            col = (255, 90, 90) if k > n - 2 else (170, 210, 255)
            d.rectangle((x - hw, y - hw, x + hw, y + hw), outline=col)
            d.text((x - 8, y - 5), str(k), fill=col)
    img.save(path)


def main():
    a = sys.argv[1:]
    src, dst = a[0], a[1]
    first = int(a[a.index('--first') + 1]) if '--first' in a else 58
    last = int(a[a.index('--last') + 1]) if '--last' in a else None
    style_name = a[a.index('--style') + 1] if '--style' in a else 'user4'
    style = STYLES[style_name]
    face_char = a[a.index('--face-char') + 1] if '--face-char' in a else 'auto'
    data = open(src, 'rb').read()
    lm = Lm(data)
    assert lm.data() == data, 'round trip'
    lm0 = Lm(data)
    fr0, labels0 = lm0.frames()
    todo = [fi for fi in range(len(fr0))
            if first <= int(labels0[fi][4:]) and (last is None or int(labels0[fi][4:]) <= last)]
    assert keyframes_match(lm0, lm0.simulate(), todo), 'the input: a rewritten frame\'s keyframe differs from it'
    odd = [labels0[fi] for fi in range(len(fr0)) if not keyframes_match(lm0, lm0.simulate(), [fi])]
    if odd:
        print('input: keyframe != frame already (left as they are): %s' % ', '.join(odd))
    before = lm.simulate()
    changed = relayout(lm, first, style, last, face_char)
    out = lm.data()
    open(dst, 'wb').write(out)
    after = Lm(out).simulate()
    assert len(before) == len(after)
    fr, labels = Lm(out).frames()
    def kept(fi):
        n = int(labels[fi][4:])
        return n < first or (last is not None and n > last)
    # frames past --last are deltas on the rewritten ones, so their played-through state can move;
    # the game jumps to num_<count> (its keyframe), and those keyframes are checked unchanged below
    same = sum(1 for fi in range(len(before)) if kept(fi) and before[fi] == after[fi])
    below = [fi for fi in range(len(before)) if int(labels[fi][4:]) < first]
    assert all(before[fi] == after[fi] for fi in below), 'a frame below the range changed'
    upto = [fi for fi in range(len(after)) if (last is None or int(labels[fi][4:]) <= last) and labels[fi] not in odd]
    assert keyframes_match(Lm(out), after, upto), 'a keyframe differs from its frame'
    lm1 = Lm(out)
    kf0, kf1 = lm0.keyframes(), lm1.keyframes()
    assert all([lm0.tags[i] for i in kf0[f]] == [lm1.tags[i] for i in kf1[f]] for f in range(len(before))
               if kept(f)), 'a keyframe outside the range changed'
    for f in upto:              # the keyframe's face symbols = the frame's (what a goto shows = what plays)
        kc = {words(lm1.tags[i][1])[5] >> 16: words(lm1.tags[i][1])[0] for i in kf1[f] if lm1.tags[i][0] == T_PLACE}
        assert all(kc.get(d) == e['char'] for d, e in after[f].items()), (labels[f], 'keyframe symbols differ')
    print('%s: %d frames rewritten (%s), %d other frames unchanged, %d -> %d bytes' % (
        dst, len(changed), ', '.join('%s +%d face symbol 0x%x' % c for c in changed[:4])
        + (' ...' if len(changed) > 4 else ''), same, len(data), len(out)))
    if style_name.startswith('big'):
        for lab, _k, sym in changed:
            print('%s sizes:\n  %s' % (lab, '\n  '.join(big_table(int(lab[4:]), footprint(lm1, sym)))))
    if '--png' in a:
        sheet(Lm(out), [57, 58, 59, 60, 62, 66], a[a.index('--png') + 1])


if __name__ == '__main__':
    main()
