#!/usr/bin/env python3
""""Add Friend" button on the Online menu (docs/friend-codes.md, section 7), built on the user's own menu files:

  python3 tools/add_friend_button.py WIFI_LM MENU_MSBT BUTTON_SEQ OUT

WIFI_LM: the installed ui/lumen/wifi/wifi.lm; MENU_MSBT: ui/message/menu.msbt; BUTTON_SEQ:
param/ui/ui_button_sequence.bin. Each input is checked against the sha1 it was laid out on (INPUTS; --any-input
skips that for a test on other copies). Writes OUT/ui/lumen/wifi/wifi.lm, OUT/ui/message/menu.msbt and
OUT/param/ui/ui_button_sequence.bin. Deterministic: same inputs, same bytes. No texture is changed (the user's
wifi .nut files are not needed): the title is a text field and the "+" icon is geometry.

- Layout (the user's movie: a UI mod whose Online menu shows btn_01 With Friends (562, 196), btn_04 Share
  (562, 396) and btn_06 Internet Options (562, 596) in a left column; btn_02 / 03 / 05 / 07 are parked off screen
  at x > 5000, btn_08 is an empty shape): btn_07 (lm button 7: no Online entry uses it) becomes a copy of the
  Internet Options button (btn_06, sprite 151) at (562, 796), directly below it, on every frame / keyframe the
  root places btn_07. Only the sprites on the paths to its icon (shape 140) and title (shape 145) are copied
  (anim, base, bg, icon, txt_mc, txt_sel_mc, btn_text_n); the plate, frame, colour and selection pieces stay
  shared, so it highlights like the others.
  - Title: a text field (a copy of the movie's text character 56: its font; its colour black, patch 0224) named
    `MmenWifi_8$3` in place of the baked title shape: the game binds a text field to the msbt label of its
    instance name (the text drawer 0x02891A80 cuts the name at '$', looks an 'M...' label up in the message table
    [0x102F7878] and reads the number after the '$'), so the field shows menu.msbt's MmenWifi_8. Placed with its
    origin at the top left of the text, as the movie's own text fields are (btn_03 / btn_05's sit at the left /
    top of their plates' text bands), at the baked title's left edge; txt_mc's initTxtClr / txt_sel_mc's
    rvsTxtClr colour it as they do the titles.
    Its box is its own bounds row (patch 0222). A text character's word 5 is an F004 row (the box from the
    placement's origin; the runtime's text ctor 0x0325A3E0 reads it through 0x0326E6A0) and word 8's high half its
    alignment (0 left, 1 right, 2 centre; lines laid out at 0x0325B0BC). The user's movie has 51 bounds rows and
    its text characters name row 96, past the table, so the runtime reads the bytes after it (the actions tag) as
    the box: with the "+"'s row added those made a box 2.7e32 wide and about 0 high, and the centred title was
    drawn ~1.3e32 to the right: the button showed no text (0214 / 0221). The title now gets TEXT_BOX as the next
    row after the "+"'s and is left-aligned.
    Its colour (word 4, a colour row) is black (patch 0224): the baked titles are drawn by the shader as
    texel x mult + add, so initTxtClr (x 0.886 + 29) and rvsTxtClr (x -0.886 + 255) give their black glyphs 29
    (the icons' dark grey) when not selected and 255 when selected; a text's colour goes through the host's text
    drawer 0x02891680 as clamp(clamp(colour x mult) + clamp(add)) per channel (each part clamped to 0 - 255 first,
    summed at 0x028918A8), so white text gave 255 in both states (the unselected title white where the others
    are dark: 0222's look), and black text gives 29 and 255: the baked titles' colours. The text ctor reads only
    the row's red, green and blue (0x0325A660; alpha 0x100, 0x0325A6B0): the first row with all three 0 is used
    (row 0 in the user's movie), else one (0, 0, 0, 255) is added.
  - Icon: a new shape "+" (two quads, PLUS_* in the icon sprite's space) in place of the Internet Options
    picture (shape 140), centred on the plate's icon spot (-226, 0 in the button). Every vertex samples one
    texel: the centre of the button plate's own region in atlas 0 (shape 134, the opaque plate), so the shape is
    drawn solid in the icon placement's colour (mult 0, add 29: the dark grey of the other icons).
  New characters get ids after the old ones; the root sprite moves to the new last id (F00C words 3 / 5 keep
  naming it); F00D's shape / sprite / text counts follow; F004 gets the "+"'s row, then the title's.
- ui_button_sequence.bin: entry id 116 [116, 8, 1, 1, 0, 0, 7, -1, 0 x 6] (msbt MmenWifi_8, page category 1, lm
  button 7, not leaving the scene, no filter) after the last entry (the user's table already holds 0-115; 115 is
  Smash Run's), and page 2 (MmenWifi_) lists 9 ids (13-20, 116).
- menu.msbt: MmenWifi_8 "Add Friend", MmenWifi_8h its help line.
- Native (Cemu patch 0214): the Online page's button list gets the 9th entry (button 7, result 10, id 116) and
  result 10 opens Cemu's Smash 4 friends window. Without 0214 the page lists its 8 vanilla buttons only and the
  new art stays on screen as an inert button.
"""
import argparse
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chara_layout as cl  # noqa: E402
import msbt  # noqa: E402
import s3ds_ui as su  # noqa: E402

INPUTS = {                      # the files the layout was made on (sha1)
    'wifi.lm': '2fb97bcb96fd1f16c9964cf6ee642b9a04517e3b',
    'menu.msbt': '64a7197f82d265f5123188c7058b703c401561df',
    'ui_button_sequence.bin': '28016c92c6d7a6e89866226bf9d258c55d42a09c',
}
SRC_BTN = 151                   # btn_06 (Internet Options)
TEXT_SHAPE, ICON_SHAPE = 145, 140
PLATE_SHAPE = 134               # the button plate (atlas 0): its centre texel is opaque
TEXT_SRC = 56                   # a text character of the movie (font, stroke)
BTN_NAME = 'btn_07'
POS = (562.0, 796.0)            # btn_06 is at (562, 596), the rows 200 apart
TITLE = 'Add Friend'
HELP = "Add a friend with their Friend Code! (Opens Cemu's Smash 4 friends window.)"
LABEL = 'MmenWifi_8'
TEXT_NAME = LABEL + '$3'        # this movie's suffix (MmenMain_6$3, MmenInfo_13$3)
TEXT_SIZE = 60.0
TEXT_X = 20.0                   # from the baked title's left edge (shape 145's quad), in btn_text_n's space
# the title's box (its F004 row) from its origin: to the baked title's right edge (shape 145's quad: x -241 .. 259, so
# 500 - TEXT_X wide), 1.25 lines high. Fixed numbers, so Smash4AddFriendData.h (0222) also repairs the 0214 / 0221 movie
# (its title on the row past the table) into this script's output byte for byte.
TEXT_BOX = (0.0, 0.0, 480.0, 75.0)
TEXT_ALIGN = 0                  # word 8's high half: 0 left, 1 right, 2 centre
BUTTON_ID, MSBT_N, LM_BUTTON = 116, 8, 7
PAGE = 2                        # MmenWifi_ (wifi)
PAGE_IDS = [13, 14, 15, 16, 17, 18, 19, 20]
# the "+" in the icon sprite's space (shape 140 is placed at (0, -10) in it, the icon sprite at scale 1.076 and
# (-226, 3) in the button): centre (0, 7) -> (-226, 0) in the button; 90 x 90 with arms 26 thick there
PLUS_C = (0.0, 7.0)
PLUS_HALF = 42.0
PLUS_ARM = 12.0


def sha1(data):
    return hashlib.sha1(data).hexdigest()


# ---------------------------------------------------------------- the movie
def sprite_range(lm, cid):
    T = lm.tags
    i = next(k for k, (t, b) in enumerate(T) if t == cl.T_SPRITE and cl.words(b)[0] == cid)
    j = i + 1
    while j < len(T) and T[j][0] not in (cl.T_SPRITE, cl.T_END, 0xF022, 0x25):
        j += 1
    return i, j


def shape_range(lm, cid):
    T = lm.tags
    i = next(k for k, (t, b) in enumerate(T) if t == 0xF022 and cl.words(b)[0] == cid)
    j = i + 1
    while j < len(T) and T[j][0] == 0xF024:
        j += 1
    return i, j


def children(lm, cid):
    i, j = sprite_range(lm, cid)
    out = []
    for t, b in lm.tags[i + 1:j]:
        if t == cl.T_PLACE:
            c = cl.words(b)[0]
            if c != cl.NONE and c not in out:
                out.append(c)
    return out


def paths_to(lm, root, targets):
    """sprites under root that contain (transitively) one of targets, root first"""
    memo = {}

    def has(c):
        if c in memo:
            return memo[c]
        memo[c] = False
        try:
            kids = children(lm, c)
        except StopIteration:
            return False
        memo[c] = any(k in targets or has(k) for k in kids)
        return memo[c]
    out, todo = [], [root]
    while todo:
        c = todo.pop()
        if c not in out and has(c):
            out.append(c)
            todo += [k for k in children(lm, c) if k not in targets]
    return out


def graphic(atlas, fill, verts, idx):
    b = struct.pack('>IHHI', atlas, fill, len(verts), len(idx))
    b += b''.join(struct.pack('>4f', *v) for v in verts)
    b += struct.pack('>%dH' % len(idx), *idx)
    return bytearray(b + b'\0' * (-len(b) % 4))


def shape_quads(lm, sid):
    """[(atlas, fill, [(x, y, u, v)])] of a shape's graphics"""
    i, j = shape_range(lm, sid)
    out = []
    for t, b in lm.tags[i + 1:j]:
        atlas, fill, nv = struct.unpack('>IHH', b[:8])
        v = [struct.unpack('>4f', b[12 + 16 * k:28 + 16 * k]) for k in range(nv)]
        out.append((atlas, fill, v))
    return out


def plate_texel(lm):
    """(atlas, fill, u, v): the centre of the plate shape's texture region"""
    (atlas, fill, v), = shape_quads(lm, PLATE_SHAPE)
    us = [p[2] for p in v]
    vs = [p[3] for p in v]
    return atlas, fill, (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2


def plus_graphic(atlas, fill, u, v):
    cx, cy = PLUS_C
    h, a = PLUS_HALF, PLUS_ARM
    verts, idx = [], []
    for x0, y0, x1, y1 in ((cx - h, cy - a, cx + h, cy + a), (cx - a, cy - h, cx + a, cy + h)):
        n = len(verts)
        verts += [(x0, y1, u, v), (x0, y0, u, v), (x1, y0, u, v), (x1, y1, u, v)]
        idx += [n, n + 1, n + 2, n, n + 2, n + 3]
    return graphic(atlas, fill, verts, idx)


def black_row(lm):
    """(row, added): the first colour row (F002: a count, then r g b a u16 each) whose red, green and blue are 0, else
    a new last row (0, 0, 0, 255)"""
    tag = lm.tags[lm.ti[0xF002]]
    n = struct.unpack('>I', tag[1][:4])[0]
    for r in range(n):
        if struct.unpack_from('>3H', tag[1], 4 + 8 * r) == (0, 0, 0):
            return r, False
    tag[1] += struct.pack('>4H', 0, 0, 0, 255)
    struct.pack_into('>I', tag[1], 0, n + 1)
    return n, True


def add_symbol(lm, s):
    tag = lm.tags[0]
    assert tag[0] == cl.T_SYMBOLS
    n = struct.unpack('>I', tag[1][:4])[0]
    b = s.encode('cp932')
    tag[1] += struct.pack('>I', len(b)) + b + b'\0' * (((len(b) + 4) & ~3) - len(b))
    struct.pack_into('>I', tag[1], 0, n + 1)
    lm.sy.append(s)
    return n


def f2w(x):
    return struct.unpack('>I', struct.pack('>f', x))[0]


def edit_movie(lm):
    T = lm.tags
    sy = lm.sy
    copy = paths_to(lm, SRC_BTN, {TEXT_SHAPE, ICON_SHAPE})
    assert copy and copy[0] == SRC_BTN, copy
    ci, ra, rb = su.lm_root(lm)
    cw = cl.words(T[ci][1])
    root = cl.words(T[ra][1])[0]
    assert cw[3] == root and cw[5] == root, cw
    ids = sorted({cl.words(b)[0] for t, b in T if t in (cl.T_SPRITE, 0xF022, 0x25)})
    assert ids[-1] == root, (ids[-1], root)
    for c in copy:
        assert all(k in copy or sprite_range(lm, k)[0] < sprite_range(lm, c)[0]
                   for k in children(lm, c) if k in copy), 'a sprite defined before what it places'
    # in the movie's own definition order (a sprite after what it places), ids ascending in it
    order = sorted(copy, key=lambda c: sprite_range(lm, c)[0])
    nxt = root                  # the root's id is reused: it moves to the new last id
    remap = {}
    for c in order:
        remap[c] = nxt
        nxt += 1
    plus_id, text_id = nxt, nxt + 1
    remap[ICON_SHAPE], remap[TEXT_SHAPE] = plus_id, text_id
    new_root = nxt + 2
    # symbols
    name_sym = add_symbol(lm, TEXT_NAME)
    text_sym = add_symbol(lm, TITLE)
    # the "+" shape (bounds row in F004)
    bt = T[lm.ti[0xF004]]
    cx, cy = PLUS_C
    bounds_i = cl.append_rows(bt, [(cx - PLUS_HALF, cy - PLUS_HALF, cx + PLUS_HALF, cy + PLUS_HALF)], 4)[0]
    i, _j = shape_range(lm, ICON_SHAPE)
    sw = cl.words(T[i][1])
    sw[0], sw[2], sw[4] = plus_id, bounds_i, 1
    atlas, fill, u, v = plate_texel(lm)
    new_tags = [[0xF022, cl.pack(sw)], [0xF024, plus_graphic(atlas, fill, u, v)]]
    # the title's box: the next bounds row (after the "+"'s)
    text_bounds = cl.append_rows(bt, [TEXT_BOX], 4)[0]
    # the title's place: its text origin at the baked title's left edge, top at its centre - size / 2
    (_a, _f, tv), = shape_quads(lm, TEXT_SHAPE)
    tx0 = min(p[0] for p in tv)
    tcy = (min(p[1] for p in tv) + max(p[1] for p in tv)) / 2
    pos_tag = T[lm.ti[cl.T_POSITIONS]]
    text_pos, btn_pos = cl.append_rows(pos_tag, [(tx0 + TEXT_X, tcy - TEXT_SIZE / 2), POS], 2)
    # sprites on the paths, children remapped
    n_text = 0
    for c in order:
        i, j = sprite_range(lm, c)
        for k in range(i, j):
            t, b = T[k]
            b = bytearray(b)
            w = cl.words(b)
            if k == i:
                w[0] = remap[c]
                b = cl.pack(w)
            elif t == cl.T_PLACE and w[0] == TEXT_SHAPE:
                w[0], w[3], w[7] = text_id, name_sym, cl.POS_FLAG | text_pos
                b = cl.pack(w)
                n_text += 1
            elif t == cl.T_PLACE and w[0] in remap:
                w[0] = remap[w[0]]
                b = cl.pack(w)
            new_tags.append([t, b])
    assert n_text, 'no title placement copied'
    # btn_07: the copy, below Internet Options, wherever the root places it with a matrix
    btn = sy.index(BTN_NAME)
    n_btn = 0
    for k in range(ra + 1, rb):
        t, b = T[k]
        if t != cl.T_PLACE:
            continue
        w = cl.words(b)
        if w[3] != btn:
            continue
        w[0] = remap[SRC_BTN]
        if w[7] != cl.NONE:
            w[7] = cl.POS_FLAG | btn_pos
        T[k][1] = cl.pack(w)
        n_btn += 1
    assert n_btn, 'btn_07 not placed by the root'
    # the root keeps being the last character
    rw = cl.words(T[ra][1])
    rw[0] = new_root
    T[ra][1] = cl.pack(rw)
    cw[3] = cw[5] = new_root
    T[ci][1] = cl.pack(cw)
    di = lm.ti[0xF00D]
    dw = cl.words(T[di][1])
    dw[0] += 1
    dw[2] += len(copy)
    dw[4] += 1
    T[di][1] = cl.pack(dw)
    # the text character: after its source, as the movie keeps its texts (after the root sprite)
    k = next(n for n, (t, b) in enumerate(T) if t == 0x25 and cl.words(b)[0] == TEXT_SRC)
    tw = cl.words(T[k][1])
    tw[0], tw[2], tw[11] = text_id, text_sym, f2w(TEXT_SIZE)
    tw[5] = text_bounds
    tw[8] = TEXT_ALIGN << 16 | (tw[8] & 0xFFFF)
    tw[4] = black_row(lm)[0]                    # 0224: black, as the baked titles' glyphs
    T.insert(k + 1, [0x25, cl.pack(tw)])
    # definitions before the root's
    T[ra:ra] = new_tags
    lm.ti = {t: i for i, (t, _) in reversed(list(enumerate(T)))}
    return {'copy': copy, 'remap': remap, 'root': new_root, 'plus': plus_id, 'text': text_id,
            'btn_places': n_btn, 'texel': (atlas, u, v), 'text_bounds': text_bounds}


# ---------------------------------------------------------------- button table
def parse_values(data):
    """[(offset, type, value bytes or count, size)] of ui_button_sequence.bin's typed values"""
    assert data[:4] == b'\xff\xff\x00\x00'
    vals = []
    i = 8
    while i < len(data):
        t = data[i]
        if t == 0x20:
            vals.append((i, t, struct.unpack('>I', data[i + 1:i + 5])[0], 5))
            i += 5
        elif t == 8:
            n = struct.unpack('>I', data[i + 1:i + 5])[0]
            vals.append((i, t, data[i + 5:i + 5 + n], 5 + n))
            i += 5 + n
        else:
            n = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 4}[t]
            vals.append((i, t, data[i + 1:i + 1 + n], 1 + n))
            i += 1 + n
    assert i == len(data)
    return vals


def int_value(v):
    _o, t, x, _n = v
    return int.from_bytes(x, 'big', signed=t in (1, 3, 5))


def edit_button_sequence(data):
    vals = parse_values(data)
    groups = [k for k, v in enumerate(vals) if v[1] == 0x20]
    g1, g2, g3 = groups
    n1 = vals[g1][2]
    assert (g2 - g1 - 1) == n1 * 14, 'group 1 is not 14 values an entry'
    have = {int_value(vals[g1 + 1 + 14 * e]) for e in range(n1)}
    assert BUTTON_ID not in have and BUTTON_ID == n1, 'id %d taken or not next (%d entries)' % (BUTTON_ID, n1)
    last = vals[g2 - 14:g2]
    entry_vals = [BUTTON_ID, MSBT_N, 1, 1, 0, 0, LM_BUTTON, 0xFFFFFFFF, 0, 0, 0, 0, 0, 0]
    entry = bytearray()
    for (_o, t, _v, n), val in zip(last, entry_vals):
        size = n - 1
        entry += bytes([t]) + (val & ((1 << (8 * size)) - 1)).to_bytes(size, 'big')
    # page 2 in group 3: entries of 24 values: [index, prefix, 0, movie, movie2, ..., count, 11 ids]
    per = (len(vals) - g3 - 1) // vals[g3][2]
    pg = g3 + 1 + PAGE * per
    assert vals[pg + 1][2].rstrip(b'\0') == b'MmenWifi_', vals[pg + 1]
    cnt_k = pg + 12                     # u8 count, then 11 u32 ids
    assert vals[cnt_k][1] == 1 and vals[cnt_k][2] == bytes([len(PAGE_IDS)]), vals[cnt_k]
    assert [int_value(vals[cnt_k + 1 + k]) for k in range(len(PAGE_IDS))] == PAGE_IDS
    out = bytearray(data)
    out[vals[cnt_k][0] + 1] = len(PAGE_IDS) + 1
    o, t, v, n = vals[cnt_k + 1 + len(PAGE_IDS)]
    assert t in (5, 6) and struct.unpack('>I', v)[0] == 0xFFFFFFFF
    out[o + 1:o + 5] = struct.pack('>I', BUTTON_ID)
    o = vals[g1][0]
    out[o + 1:o + 5] = struct.pack('>I', n1 + 1)
    ins = vals[g2][0]
    return bytes(out[:ins] + entry + out[ins:])


# ---------------------------------------------------------------- build
def build(wifi_lm, menu_msbt, button_seq, out, check_inputs=True):
    data = {}
    for key, path in (('wifi.lm', wifi_lm), ('menu.msbt', menu_msbt), ('ui_button_sequence.bin', button_seq)):
        data[key] = open(path, 'rb').read()
        if check_inputs and sha1(data[key]) != INPUTS[key]:
            raise SystemExit('%s: sha1 %s, not the %s this layout was made on (%s)'
                             % (path, sha1(data[key]), key, INPUTS[key]))
    lm = cl.Lm(data['wifi.lm'])
    info = edit_movie(lm)
    m = msbt.Msbt(data['menu.msbt'])
    m.set(LABEL, TITLE)
    m.set(LABEL + 'h', HELP)
    files = {
        os.path.join('ui', 'lumen', 'wifi', 'wifi.lm'): lm.data(),
        os.path.join('ui', 'message', 'menu.msbt'): m.build(),
        os.path.join('param', 'ui', 'ui_button_sequence.bin'): edit_button_sequence(data['ui_button_sequence.bin']),
    }
    for rel, b in files.items():
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(b)
    return info, {rel: sha1(b) for rel, b in files.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('wifi_lm')
    ap.add_argument('menu_msbt')
    ap.add_argument('button_seq')
    ap.add_argument('out')
    ap.add_argument('--any-input', action='store_true', help='skip the input sha1 check')
    a = ap.parse_args()
    info, sums = build(a.wifi_lm, a.menu_msbt, a.button_seq, a.out, not a.any_input)
    print('copied %s -> %s; "+" shape %d, text %d, root %d; btn_07 placements %d' % (
        info['copy'], [info['remap'][c] for c in info['copy']], info['plus'], info['text'], info['root'],
        info['btn_places']))
    for rel, s in sorted(sums.items()):
        print('%s  %s' % (s, rel))


if __name__ == '__main__':
    main()
