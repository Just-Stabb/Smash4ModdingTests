#!/usr/bin/env python3
"""Checks tools/add_friend_button.py's build against the files it was built from:

  python3 tools/add_friend_button_test.py WIFI_LM MENU_MSBT BUTTON_SEQ [--any-input]

(the user's own files: not in the repo). Builds into a temporary directory, twice:
- inputs: a file whose sha1 is not the expected one is refused (unless --any-input); two builds are byte-identical.
- wifi.lm: parses and rebuilds byte for byte; the root is still the last character and F00C names it; F00D's
  shape / sprite / text counts are the tags'; every placed character exists; every sprite is defined after the
  sprites it places (as in the input); btn_07 is the copy of btn_06 (a sprite with 'in' / 'out') at (562, 796)
  wherever the root gives it a matrix, directly below btn_06 (562, 596); the copy's title is a text field named
  MmenWifi_8$3 (placeholder "Add Friend", size 60, its own box: bounds row TEXT_BOX after the "+"'s, the last, left-
  aligned (0222), one line at that size with bold stand-in fonts; black: F002's first black row (0224); a copy of
  text 56 otherwise) and its icon the "+"
  shape (two quads, every vertex on the plate's centre texel); btn_06 still places its own title / icon; nothing else
  changed: with the
  new characters taken out, every tag is the input's but the symbol / bounds / positions tables (the input's rows
  first), F00C / F00D, the root sprite's id and btn_07's placements (character and matrix only).
- 0224: in tools/lm_render.py's model of the button's two states (anim 'on', 'select' + 8: txt_mc's initTxtClr, txt_sel_mc's
  rvsTxtClr), btn_07's title has btn_06's baked title's colour (its atlas taken as black glyphs: 29, then 255).
- menu.msbt: parses and rebuilds; MmenWifi_8 / 8h added, every old label's text kept.
- ui_button_sequence.bin: group 1 has entry 116 [116, 8, 1, 1, 0, 0, 7, -1, 0 x 6] after the input's 116 entries
  (types as entry 115's), unchanged; group 2 unchanged; group 3 unchanged but page 2 (MmenWifi_): count 9, ids
  13-20, 116.
"""
import os
import shutil
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import add_friend_button as A  # noqa: E402
import chara_layout as cl  # noqa: E402
import msbt  # noqa: E402
import s3ds_ui as su  # noqa: E402

FAILS = []


def check(cond, what):
    print(('ok    ' if cond else 'FAIL  ') + what)
    if not cond:
        FAILS.append(what)


def defs(lm):
    out = {}
    for t, b in lm.tags:
        if t in (cl.T_SPRITE, 0xF022, 0x25):
            out[cl.words(b)[0]] = t
    return out


def place_tree(lm, cid, seen=None):
    """{char: [place words]} of every placement under sprite cid (transitively)"""
    seen = {} if seen is None else seen
    try:
        i, j = A.sprite_range(lm, cid)
    except StopIteration:
        return seen
    for t, b in lm.tags[i + 1:j]:
        if t == cl.T_PLACE:
            w = cl.words(b)
            first = w[0] not in seen
            seen.setdefault(w[0], []).append(w)
            if first:
                place_tree(lm, w[0], seen)
    return seen


def matrix(lm, i):
    pos = cl.table(lm.tags[lm.ti[cl.T_POSITIONS]][1], 2)
    xf = cl.table(lm.tags[lm.ti[cl.T_TRANSFORMS]][1], 6)
    return su.lm_matrix(lm, i, pos, xf)


def movie_checks(old_b, new_b):
    old, new = cl.Lm(old_b), cl.Lm(new_b)
    check(new.data() == new_b, 'wifi.lm parses and rebuilds byte for byte (%d tags)' % len(new.tags))
    T = new.tags
    ids = defs(new)
    ci, ra, rb = su.lm_root(new)
    cw = cl.words(T[ci][1])
    root = cl.words(T[ra][1])[0]
    check(root == max(ids) == cw[3] == cw[5], 'root sprite %d = last character = F00C words 3/5' % root)
    dw = cl.words(T[new.ti[0xF00D]][1])
    counts = [sum(1 for t, _ in T if t == k) for k in (0xF022, cl.T_SPRITE, 0x25)]
    check([dw[0], dw[2], dw[4]] == counts, 'F00D counts %s = tags %s' % ([dw[0], dw[2], dw[4]], counts))
    missing = sorted({cl.words(b)[0] for t, b in T if t == cl.T_PLACE} - set(ids) - {cl.NONE, 0})
    check(not missing, 'every placed character exists %s' % missing[:5])
    at = {cl.words(b)[0]: k for k, (t, b) in enumerate(T) if t == cl.T_SPRITE}
    late = [(c, k) for c in at for k in A.children(new, c) if k in at and at[k] > at[c]]
    late_old = [(c, k) for c in defs(old) if defs(old)[c] == cl.T_SPRITE for k in A.children(old, c)
                if defs(old).get(k) == cl.T_SPRITE and A.sprite_range(old, k)[0] > A.sprite_range(old, c)[0]]
    check(len(late) == len(late_old), 'sprites defined after the sprites they place (%d late, input %d)'
          % (len(late), len(late_old)))
    sy = new.sy
    btn7, btn6 = sy.index('btn_07'), sy.index('btn_06')
    p7 = [cl.words(b) for t, b in T[ra:rb] if t == cl.T_PLACE and cl.words(b)[3] == btn7]
    p6 = [cl.words(b) for t, b in T[ra:rb] if t == cl.T_PLACE and cl.words(b)[3] == btn6]
    cid = p7[0][0]
    i, j = A.sprite_range(new, cid)
    labels = {sy[cl.words(b)[0]] for t, b in T[i:j] if t == cl.T_LABEL}
    check(all(w[0] == cid for w in p7) and ids.get(cid) == cl.T_SPRITE and cid not in place_tree(old, A.SRC_BTN) and
          {'in', 'out'} <= labels, 'btn_07 = a new sprite with in / out (%d, %d placements)' % (cid, len(p7)))
    m7 = {tuple(matrix(new, w[7])) for w in p7 if w[7] != cl.NONE}
    m6 = {tuple(matrix(new, w[7])) for w in p6 if w[7] != cl.NONE}
    check(m7 == {(1.0, 0.0, 0.0, 1.0) + A.POS}, 'btn_07 at %s' % sorted(m7))
    check(m6 == {(1.0, 0.0, 0.0, 1.0, 562.0, 596.0)} and A.POS[1] - 596.0 == 200.0,
          'btn_06 (Internet Options) at (562, 596): btn_07 one row (200) below it')
    tree = place_tree(new, cid)
    tree6 = place_tree(new, A.SRC_BTN)
    texts = [c for c in tree if ids.get(c) == 0x25 and c not in defs(old)]
    check(len(texts) == 1 and {sy[w[3]] for w in tree[texts[0]]} == {A.TEXT_NAME} and
          A.TEXT_SHAPE not in tree and A.ICON_SHAPE not in tree,
          'the copy places text %s named %s, not the baked title / icon' % (texts, A.TEXT_NAME))
    tk = next(k for k, (t, b) in enumerate(T) if t == 0x25 and cl.words(b)[0] == texts[0])
    tw = cl.words(T[tk][1])
    sw = cl.words(next(b for t, b in T if t == 0x25 and cl.words(b)[0] == A.TEXT_SRC))
    size = struct.unpack('>f', struct.pack('>I', tw[11]))[0]
    check(sy[tw[2]] == A.TITLE and size == A.TEXT_SIZE and
          [x for k, x in enumerate(tw) if k not in (0, 2, 4, 5, 8, 11)] == [x for k, x in enumerate(sw) if k not in (0, 2, 4, 5, 8, 11)]
          and tw[8] & 0xFFFF == sw[8] & 0xFFFF,
          'text %d: placeholder %r, size %g, the rest text %d\'s' % (texts[0], sy[tw[2]], size, A.TEXT_SRC))
    rows = cl.table(T[new.ti[0xF004]][1], 4)
    old_rows = cl.table(old.tags[old.ti[0xF004]][1], 4)
    cb, ob = T[new.ti[0xF002]][1], old.tags[old.ti[0xF002]][1]
    cols = [struct.unpack_from('>4H', cb, 4 + 8 * r) for r in range(struct.unpack('>I', cb[:4])[0])]
    ocols = [struct.unpack_from('>4H', ob, 4 + 8 * r) for r in range(struct.unpack('>I', ob[:4])[0])]
    blacks = [r for r, c in enumerate(ocols) if c[:3] == (0, 0, 0)]
    check(cols[tw[4]][:3] == (0, 0, 0) and (cols == ocols and tw[4] == blacks[0] if blacks else
                                             cols == ocols + [(0, 0, 0, 255)] and tw[4] == len(ocols)),
          'text %d: colour row %d %s, black (0224; text %d\'s: row %d %s): %s' % (
              texts[0], tw[4], cols[tw[4]], A.TEXT_SRC, sw[4], ocols[sw[4]],
              'the first black row, F002 unchanged' if blacks else 'a new row'))
    check(tw[5] == len(rows) - 1 == len(old_rows) + 1 and rows[tw[5]] == A.TEXT_BOX and tw[8] >> 16 == A.TEXT_ALIGN and
          sw[5] >= len(old_rows),
          'text %d: its own box, bounds row %d %s (the last, after the "+"\'s), aligned %d (text %d\'s: row %d, past the '
          'table\'s %d, aligned %d)' % (texts[0], tw[5], rows[tw[5]], tw[8] >> 16, A.TEXT_SRC, sw[5], len(old_rows), sw[8] >> 16))
    # one line at its size: the line breaker 0x0325ABE0 breaks glyph by glyph past width - margins (autoSize off);
    # the game's font isn't here, so the title is measured with bold stand-ins at the runtime's size (word 11's
    # integer's low byte, 0x0325A684)
    f32 = [struct.unpack('>f', struct.pack('>I', x))[0] for x in tw]
    px = int(f32[11]) & 0xFF
    x0, _y0, x1, _y1 = rows[tw[5]]
    room = x1 - x0 - max(f32[12] + f32[14], 0.0) - f32[13]
    widths = {}
    try:
        from PIL import ImageFont
        for f in ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', '/usr/share/fonts/opentype/inter/Inter-Black.otf',
                  '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
            if os.path.exists(f):
                widths[os.path.basename(f)] = ImageFont.truetype(f, px).getlength(A.TITLE)
    except ImportError:
        pass
    if not widths:
        widths['0.75 em a glyph'] = 0.75 * px * len(A.TITLE)
    check(px == A.TEXT_SIZE and all(v < room for v in widths.values()),
          'text %d: %r one line at size %d: %s, inside width - margins %g' % (
              texts[0], A.TITLE, px, ', '.join('%s %.0f' % kv for kv in widths.items()), room))
    shapes = [c for c in tree if ids.get(c) == 0xF022 and c not in defs(old)]
    ok = len(shapes) == 1
    if ok:
        (atlas, fill, v), = [(a, f, vv) for a, f, vv in A.shape_quads(new, shapes[0])]
        pa, _pf, pu, pv = A.plate_texel(old)
        ok = len(v) == 8 and atlas == pa and all(abs(p[2] - pu) < 1e-6 and abs(p[3] - pv) < 1e-6 for p in v)
        xs, ys = [p[0] for p in v], [p[1] for p in v]
        ok = ok and (min(xs) + max(xs)) / 2 == A.PLUS_C[0] and (min(ys) + max(ys)) / 2 == A.PLUS_C[1]
    check(ok, 'the copy\'s icon: "+" shape %s, 8 vertices on the plate\'s centre texel (atlas %d)' % (shapes, pa))
    icon_places = tree.get(shapes[0], []) if shapes else []
    old_icon = [w for w in place_tree(old, A.SRC_BTN)[A.ICON_SHAPE]]
    check(len(icon_places) == len(old_icon) and all(a[5:] == b[5:] for a, b in zip(icon_places, old_icon)),
          'the "+" placed as the icon was (%d placements, same depth / matrix / colours)' % len(icon_places))
    check(A.TEXT_SHAPE in tree6 and A.ICON_SHAPE in tree6, 'btn_06 still places its own title / icon')
    # nothing else changed
    old_root = cl.words(old.tags[su.lm_root(old)[1]][1])[0]
    new_ids = {c for c in ids if c != root and (c not in defs(old) or c == old_root)}   # the old root's id is reused
    kept, k = [], 0
    while k < len(T):
        t, b = T[k]
        if t in (cl.T_SPRITE, 0xF022, 0x25) and cl.words(b)[0] in new_ids:
            j = k + 1
            if t == cl.T_SPRITE:
                j = A.sprite_range(new, cl.words(b)[0])[1]
            elif t == 0xF022:
                j = A.shape_range(new, cl.words(b)[0])[1]
            k = j
            continue
        kept.append((t, bytes(b)))
        k += 1
    O = [(t, bytes(b)) for t, b in old.tags]
    check(len(kept) == len(O), 'new characters taken out: %d tags, input %d' % (len(kept), len(O)))
    allowed = {cl.T_SYMBOLS, 0xF004, cl.T_POSITIONS, 0xF00C, 0xF00D}
    bad = []
    for (t, b), (ot, ob) in zip(kept, O):
        if (t, b) == (ot, ob):
            continue
        if t != ot:
            bad.append(hex(t))
        elif t in allowed:
            if t in (cl.T_SYMBOLS, 0xF004, cl.T_POSITIONS) and not b[4:].startswith(ob[4:]):
                bad.append('%x rows' % t)
        elif t == cl.T_SPRITE:
            w, ow = cl.words(b), cl.words(ob)
            if not (ow[0] == old_root and w[0] == root and w[1:] == ow[1:]):
                bad.append('sprite %d' % ow[0])
        elif t == cl.T_PLACE:
            w, ow = cl.words(b), cl.words(ob)
            if not (ow[3] == btn7 and [x for n, x in enumerate(w) if n not in (0, 7)] ==
                    [x for n, x in enumerate(ow) if n not in (0, 7)]):
                bad.append('place %s' % ow)
        else:
            bad.append(hex(t))
    check(not bad, 'every other tag as the input\'s %s' % bad[:5])
    old_sy = old.sy
    check(new.sy[:len(old_sy)] == old_sy and new.sy[len(old_sy):] == [A.TEXT_NAME, A.TITLE],
          'symbols: the input\'s, then %s' % new.sy[len(old_sy):])


def state_checks(lm_path):
    """0224: btn_07's title coloured as btn_06's baked one, not selected (anim 'on') and selected ('select' + 8, settled),
    in lm_render's model (txt_mc's initTxtClr / txt_sel_mc's rvsTxtClr run, shapes texel x mult + add, texts as the host's
    text drawer: clamp(clamp(colour x mult) + clamp(add))), the baked title's atlas taken as black glyphs"""
    import lm_render
    atlas = A.shape_quads(cl.Lm(open(lm_path, 'rb').read()), A.TEXT_SHAPE)[0][0]
    for state in ('on', 'select+8'):
        mv = lm_render.Movie(lm_path)
        mv.goto = {'anim': state}
        mv.atlas_colour = {atlas: (0.0, 0.0, 0.0, 1.0)}
        mv.render('in_end')
        seen = {(p[0], c, k): tuple(int(x) for x in rgba) for p, c, k, rgba in mv.drawn if p and rgba[3] > 0}
        baked = [v for (b, c, k), v in seen.items() if b == 'btn_06' and c == A.TEXT_SHAPE]
        ours = [v for (b, c, k), v in seen.items() if b == A.BTN_NAME and k == 'text']
        check(len(baked) == 1 and ours == baked,
              'anim %s: btn_07\'s title %s, btn_06\'s baked one %s (atlas %d as black glyphs)' % (state, ours, baked, atlas))


def msbt_checks(old_b, new_b):
    old, new = msbt.Msbt(old_b), msbt.Msbt(new_b)
    check(new.build() == new_b, 'menu.msbt rebuilds byte for byte')
    check(new.text(A.LABEL) == A.TITLE and new.text(A.LABEL + 'h') == A.HELP, '%s = %r, %sh = its help'
          % (A.LABEL, new.text(A.LABEL), A.LABEL))
    lost = [k for k in old.labels if new.text(k) != old.text(k)]
    check(not lost and set(new.labels) - set(old.labels) == {A.LABEL, A.LABEL + 'h'},
          'every old label kept (%d), 2 new' % len(old.labels))


def bseq_checks(old_b, new_b):
    ov, nv = A.parse_values(old_b), A.parse_values(new_b)
    og = [k for k, v in enumerate(ov) if v[1] == 0x20]
    ng = [k for k, v in enumerate(nv) if v[1] == 0x20]
    n1 = ov[og[0]][2]
    check(nv[ng[0]][2] == n1 + 1 and ng[1] - ng[0] - 1 == (n1 + 1) * 14, 'group 1: %d entries (was %d)'
          % (nv[ng[0]][2], n1))
    same = all((a[1], a[2]) == (b[1], b[2]) for a, b in zip(ov[og[0] + 1:og[1]], nv[ng[0] + 1:ng[0] + 1 + n1 * 14]))
    check(same, 'group 1: the input\'s %d entries unchanged' % n1)
    e = nv[ng[1] - 14:ng[1]]
    vals = [A.int_value(v) for v in e]
    check(vals == [116, 8, 1, 1, 0, 0, 7, -1, 0, 0, 0, 0, 0, 0] and
          [v[1] for v in e] == [v[1] for v in ov[og[1] - 14:og[1]]], 'entry 116: %s' % vals)
    g2 = [(v[1], v[2]) for v in ov[og[1]:og[2]]] == [(v[1], v[2]) for v in nv[ng[1]:ng[2]]]
    check(g2, 'group 2 unchanged')
    per = 24
    diffs = [k for k, (a, b) in enumerate(zip(ov[og[2]:], nv[ng[2]:])) if (a[1], a[2]) != (b[1], b[2])]
    pg = 1 + A.PAGE * per
    check(len(ov) - og[2] == len(nv) - ng[2] and diffs == [pg + 12, pg + 21], 'group 3: only page 2\'s count '
          'and slot 9 differ %s' % diffs)
    ids = [A.int_value(v) for v in nv[ng[2] + pg + 13:ng[2] + pg + 24]]
    check(A.int_value(nv[ng[2] + pg + 12]) == 9 and ids[:9] == [13, 14, 15, 16, 17, 18, 19, 20, 116] and
          ids[9:] == [-1, -1], 'page 2 (%s): 9 ids %s' % (nv[ng[2] + pg + 1][2].rstrip(b'\0').decode(), ids))


def main():
    args = sys.argv[1:]
    any_input = '--any-input' in args
    if any_input:
        args.remove('--any-input')
    if len(args) != 3:
        raise SystemExit(__doc__)
    wifi, menu, bseq = args
    tmp = tempfile.mkdtemp(prefix='afb_test_')
    try:
        a, b = os.path.join(tmp, 'a'), os.path.join(tmp, 'b')
        _info, sums_a = A.build(wifi, menu, bseq, a, not any_input)
        _info, sums_b = A.build(wifi, menu, bseq, b, not any_input)
        check(sums_a == sums_b, 'two builds byte-identical')
        bad = os.path.join(tmp, 'bad.msbt')
        d = bytearray(open(menu, 'rb').read())
        d[-1] ^= 1
        open(bad, 'wb').write(d)
        try:
            A.build(wifi, bad, bseq, os.path.join(tmp, 'c'))
            refused = False
        except SystemExit as e:
            refused = 'sha1' in str(e)
        check(refused, 'an input with another sha1 is refused')
        if not any_input:
            check(all(A.sha1(open(p, 'rb').read()) == A.INPUTS[k] for p, k in
                      ((wifi, 'wifi.lm'), (menu, 'menu.msbt'), (bseq, 'ui_button_sequence.bin'))),
                  'inputs are the expected files')

        def out(rel):
            return open(os.path.join(a, rel), 'rb').read()
        movie_checks(open(wifi, 'rb').read(), out(os.path.join('ui', 'lumen', 'wifi', 'wifi.lm')))
        state_checks(os.path.join(a, 'ui', 'lumen', 'wifi', 'wifi.lm'))
        msbt_checks(open(menu, 'rb').read(), out(os.path.join('ui', 'message', 'menu.msbt')))
        bseq_checks(open(bseq, 'rb').read(), out(os.path.join('param', 'ui', 'ui_button_sequence.bin')))
    finally:
        shutil.rmtree(tmp)
    print('%d failed' % len(FAILS) if FAILS else 'all passed')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
