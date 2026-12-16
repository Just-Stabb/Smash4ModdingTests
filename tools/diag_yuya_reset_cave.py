#!/usr/bin/env python3
"""TEMPORARY diagnostic executable (Yuya: Training Mode's Reset with the Stand on crashes after 8 frames of
`GX2RSetAttributeBuffer(): Offset exceeds buffer size`, five a frame; fighters/yuya/README.md "Training reset").
OSReport lines, so Cemu's log.txt shows what is drawn out of its vertex buffer, and what the reset and Yuya's effects
do around it. Not for the normal chain build: it goes on the release executable (86e4a2a9, exe_chain's last step) and
takes the text past its last region (0x04C37000 - 0x04C38000, the text grown to it).

  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/diag_yuya_reset_cave.py --rpx IN.rpx)
  python3 tools/diag_yuya_reset_test.py OUT.rpx IN.rpx                     (unicorn: every hook, both ways)
  python3 tools/diag_yuya_reset_cave.py --sizes NUD...                     (each polygon's vertex buffer sizes)

Lines (`S4YR <tag> ...`, hex words; ra0..: return addresses up the stack's back chain, 0 past its end):
  gx2   NU's attribute-buffer setter (0x036F3CE4, at 0x036F3DA4 before its `bl GX2RSetAttributeBuffer`) when the
        offset is at or past the buffer's size (GX2RBuffer +4 element size x +8 count), Cemu's warning: off, size,
        buf (the GX2RBuffer), is (stream index << 16 | stride), ra0 - ra2 (who draws: an effect model, a fighter's or
        a weapon's model, the 2D layout). --sizes gives the size each of our models' polygons should have, so the
        line names the polygon (or shows the buffer is not one of ours). A fast check runs first (r11 / r12 / cr0,
        dead before the `bl`), only a bad offset takes the full stub. At most GX2_MAX lines.
  req   an effect request reaching the bank lookup (0x032F00A0 at 0x032F011C) for Yuya's bank 0x34A, Rosalina's
        0x327, or any bank not registered (slot >= 0x7F): id, slot, ra0 - ra3 (MSC's EffectModule or Luma's native
        code).
  made  the request's end (0x032F0254, past 0x032F0250 `mr r3, r30`) for banks 0x34A / 0x327: id, h (the instance; 0 not made).
  kill  the effect manager's kill-by-id (0x032F0454, entry: MSC EffectModule 0x2723) of a 0x34A id: id, mask, r6,
        r7, r8, ra0 - ra1.
  rst   the training restart step (0x02FBA350, entry; docs/hot-reload-research.md section 4): this, r4, ra0 - ra2.
        At most RST_MAX lines. (ArticleModule's removes, 0x02C0xxxx, are out of a `b`'s reach from the cave.)
Every line counts against MAX_LINES. The stub is diag_stomp_cave.py's (OSReport through the game's veneer 0x0288B4D4;
r0, r2-r12, LR, CTR, XER, CR, f0-f13 saved; the replaced word replayed).
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diag_stomp_cave as B  # noqa: E402
from ppcasm import Asm  # noqa: E402

CAVE, LIMIT = 0x04C37000, 0x04C38000     # past exe_layout.py's last region (yuya_drain_hud, 0x04C36000 - 0x04C37000)
MAX_LINES = 4000
GX2_MAX = 96
RST_MAX = 64
FRAME = B.FRAME
SLOT, ld = B.SLOT, B.ld
GX2_AT = 0x036F3DA4                     # mr r4, r23 (r3 the GX2RBuffer, r5 stride, r6 offset, r23 the stream)

NAMES = {'gx2': ('off', 'size', 'buf', 'is', 'ra0', 'ra1', 'ra2'),
         'req': ('id', 'slot', 'ra0', 'ra1', 'ra2', 'ra3'),
         'made': ('id', 'h'),
         'kill': ('id', 'mask', 'r6', 'r7', 'r8', 'ra0', 'ra1'),
         'rst': ('this', 'r4', 'ra0', 'ra1', 'ra2')}


def chain(dst, entry=False):
    """return addresses into dst (registers): at a function's entry (entry: LR not saved yet) the first is LR, then
    the back chain from the caller's frame; elsewhere the back chain from the function's own frame (r1 + FRAME at the
    stub). Each frame pointer checked (non-zero, word-aligned); past the end the rest read 0. r11 / r12 used."""
    out = ['li %s, 0' % r for r in dst]
    i = 0
    if entry:
        out.append('lwz %s, %d(r1)' % (dst[0], B.LR_S))
        i = 1
    out.append('addi r12, r1, 0x%X' % FRAME)
    for r in dst[i:]:
        out += ['lwz r12, 0(r12)', 'cmpwi r12, 0', 'beq ch_end', 'andi. r11, r12, 3', 'bne ch_end',
                'lwz %s, 4(r12)' % r]
    out.append('ch_end:')
    return '\n'.join(out)


def cap(counter, n):
    return """
        lis r12, %(c)s@ha
        lwz r11, %(c)s@l(r12)
        cmplwi r11, %(n)d
        bge skip
        addi r11, r11, 1
        stw r11, %(c)s@l(r12)
    """ % dict(c=counter, n=n)


# (tag, address, the word there, body: r4.. = the line's values, `skip` when no line; the original r3-r12 at
# SLOT(n)(r1), r13-r31 as they were)
HOOKS = [
    ('gx2', GX2_AT, 0x7EE4BB78, cap('gxn', GX2_MAX) + """
        %s
        %s
        lwz r11, 4(r6)
        lwz r12, 8(r6)
        mullw r5, r11, r12
        %s
        rlwinm r7, r7, 0, 16, 31
        slwi r11, r23, 16
        or r7, r7, r11
    """ % (ld('r4', 6), ld('r6', 3), ld('r7', 5)) + chain(['r8', 'r9', 'r10'])),
    ('req', 0x032F011C, 0x2803007F, """
        srwi r11, r29, 16
        cmplwi r11, 0x34A
        beq go
        cmplwi r11, 0x327
        beq go
        %s
        cmplwi r12, 0x7F
        blt skip
    go:
        mr r4, r29
        %s
    """ % (ld('r12', 3), ld('r5', 3)) + chain(['r6', 'r7', 'r8', 'r9'])),
    # the word after 0x032F0250 (`mr r3, r30`), which the rollback Cemu patches compare (RB_FX_OK_SITE)
    ('made', 0x032F0254, 0xBA810018, """
        srwi r11, r29, 16
        cmplwi r11, 0x34A
        beq go
        cmplwi r11, 0x327
        bne skip
    go:
        mr r4, r29
        %s
    """ % ld('r5', 3)),
    ('kill', 0x032F0454, 0x9421FFD0, """
        %s
        srwi r11, r4, 16
        cmplwi r11, 0x34A
        bne skip
        %s
        %s
        %s
        %s
    """ % (ld('r4', 4), ld('r5', 5), ld('r6', 6), ld('r7', 7), ld('r8', 8)) + chain(['r9', 'r10'], entry=True)),
    ('rst', 0x02FBA350, 0x9421FFD8, cap('rsn', RST_MAX) + """
        %s
        %s
    """ % (ld('r4', 3), ld('r5', 4)) + chain(['r6', 'r7', 'r8'], entry=True)),
]


def fmt_bytes(tag):
    return ('S4YR %s ' % tag + ' '.join('%s=%%X' % k for k in NAMES[tag]) + '\n').encode() + b'\0'


def build(orig):
    """(words, labels, hooks {address: word}); orig(address) -> the executable's word"""
    a = Asm(CAVE)
    a.asm("""
    report:
        mflr r0
        stw r0, 4(r1)
        stwu r1, -0x20(r1)
        lis r12, 0x%(vh)X
        ori r12, r12, 0x%(vl)X
        mtctr r12
        %(crclr)s
        bctrl
        addi r1, r1, 0x20
        lwz r0, 4(r1)
        mtlr r0
        blr
    """ % dict(vh=B.OSREPORT_VENEER >> 16, vl=B.OSREPORT_VENEER & 0xFFFF, crclr=B.word(B.CRCLR_CR1EQ)))
    save = ['stwu r1, -0x%X(r1)' % FRAME, 'stw r0, %d(r1)' % SLOT(0)]
    save += ['stw r%d, %d(r1)' % (n, SLOT(n)) for n in range(2, 13)]
    save += ['mflr r0', 'stw r0, %d(r1)' % B.LR_S, B.word(B.MFCTR), 'stw r0, %d(r1)' % B.CTR_S, B.word(B.MFXER),
             'stw r0, %d(r1)' % B.XER_S, 'mfcr r0', 'stw r0, %d(r1)' % B.CR_S]
    save += ['stfd f%d, %d(r1)' % (n, B.FPR_S + 8 * n) for n in range(14)]
    rest = ['lfd f%d, %d(r1)' % (n, B.FPR_S + 8 * n) for n in range(14)]
    rest += ['lwz r0, %d(r1)' % B.CR_S, 'mtcrf 0xFF, r0', 'lwz r0, %d(r1)' % B.XER_S, B.word(B.MTXER),
             'lwz r0, %d(r1)' % B.CTR_S, 'mtctr r0', 'lwz r0, %d(r1)' % B.LR_S, 'mtlr r0']
    rest += ['lwz r%d, %d(r1)' % (n, SLOT(n)) for n in range(2, 13)]
    rest += ['lwz r0, %d(r1)' % SLOT(0), 'addi r1, r1, 0x%X' % FRAME]
    hooks = {}
    for i, (tag, at, w0, body) in enumerate(HOOKS):
        w = orig(at)
        assert w == w0, '%s: 0x%08X is 0x%08X, expected 0x%08X' % (tag, at, w, w0)
        assert w >> 26 not in (16, 18, 19), 'a branch at 0x%08X' % at
        b = body
        for lb in ('skip', 'go', 'ch_end'):
            b = b.replace(lb + '\n', '%s%d\n' % (lb, i)).replace(lb + ':', '%s%d:' % (lb, i))
        if tag == 'gx2':
            # the fast check: r11 / r12 / cr0 are dead here (the `bl GX2RSetAttributeBuffer` right after clobbers
            # them, nothing reads them before), so a good offset costs five words and goes straight back
            a.asm("""
            gxpre:
                lwz r11, 4(r3)
                lwz r12, 8(r3)
                mullw r11, r11, r12
                cmplw r6, r11
                blt gxok
                b hook%d
            gxok:
                %s
                b 0x%X
            """ % (i, B.word(w), at + 4))
        a.asm('hook%d:' % i)
        a.asm('\n'.join(save))
        a.asm("""
        lis r12, lines@ha
        lwz r11, lines@l(r12)
        cmplwi r11, %d
        bge skip%d
        """ % (MAX_LINES, i))
        a.asm(b)
        a.asm("""
        lis r12, lines@ha
        lwz r11, lines@l(r12)
        addi r11, r11, 1
        stw r11, lines@l(r12)
        lis r3, fmt%d@ha
        addi r3, r3, fmt%d@l
        bl report
    skip%d:
        """ % (i, i, i))
        a.asm('\n'.join(rest))
        a.asm('%s\nb 0x%X' % (B.word(w), at + 4))
        hooks[at] = 'gxpre' if tag == 'gx2' else 'hook%d' % i
    a.asm('lines:\n.word 0\ngxn:\n.word 0\nrsn:\n.word 0')
    pos = a.pc
    out = bytearray()
    for i, (tag, _at, _w, _b) in enumerate(HOOKS):
        a.labels['fmt%d' % i] = pos + len(out)
        out += fmt_bytes(tag)
        while len(out) % 4:
            out += b'\0'
    code = a.words()
    words = code + list(struct.unpack('>%dI' % (len(out) // 4), bytes(out)))
    assert CAVE + 4 * len(words) <= LIMIT, 'cave full'
    hk = {at: B.branch(at, a.labels[lb]) for at, lb in hooks.items()}
    return words, dict(a.labels), hk


def args(rpx):
    import kind_expand as K
    import exe_layout as R
    img = K.Image(rpx)
    assert R.REGIONS[-1][2] <= CAVE, 'a region past 0x%08X now: move the diagnostic cave' % CAVE
    for x in range(CAVE, LIMIT, 4):
        try:
            assert img.w(x) == 0, 'the diagnostic cave space is in use in %s (0x%08X)' % (rpx, x)
        except KeyError:
            break                                   # past the text: grown
        except Exception as e:                      # noqa: BLE001
            if 'not in the RPX' in str(e):
                break
            raise
    vw = [img.w(B.OSREPORT_VENEER + 4 * i) for i in range(len(B.VENEER_WORDS))]
    assert all(w == x for w, x in zip(vw, B.VENEER_WORDS) if x is not None) and vw[2] >> 16 == 0x3FE0 and \
        vw[3] >> 16 == 0x3BFF, 'not the OSReport veneer at 0x%08X' % B.OSREPORT_VENEER
    words, _labels, hooks = build(img.w)
    out = R.grow_args(LIMIT)
    out += ['0x%08X=0x%08X' % (CAVE + 4 * i, w) for i, w in enumerate(words)]
    out += ['0x%08X=0x%08X' % (at, w) for at, w in sorted(hooks.items())]
    return out


def sizes(paths):
    """each polygon's vertex buffer sizes (bytes) as NU uploads them: unrigged one buffer (nv x stride), rigged two
    (the UV / colour section, the position / weight section)"""
    import nud
    import zlib
    for p in paths:
        d = open(p, 'rb').read()
        if d[:2] == b'\x78\x9c':
            d = zlib.decompress(d)
        vsize, vasize = struct.unpack('>ii', d[0x18:0x20])
        print('%s  (whole sections: vertex 0x%X, vertex add 0x%X)' % (p, vsize, vasize))
        for m in nud.read(p):
            for j, q in enumerate(m.polygons):
                if q.vert_size >> 4 == 0:
                    sz = ['0x%X' % (q.nv * nud._vertex_stride(q.vert_size, q.uv_size))]
                else:
                    sz = ['0x%X' % (q.nv * nud._vertex_stride(q.vert_size, q.uv_size)),
                          '0x%X' % (q.nv * nud._vertex_add_stride(q.vert_size))]
                print('  %-28s poly %d  nv %5d  vs 0x%02X us 0x%02X  sizes %s' % (m.name, j, q.nv, q.vert_size,
                                                                                q.uv_size, ' '.join(sz)))


def main():
    if '--sizes' in sys.argv:
        sizes(sys.argv[sys.argv.index('--sizes') + 1:])
        return
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True, help='the executable it goes on: hook words checked')
    a = ap.parse_args()
    print(' '.join(args(a.rpx)))


if __name__ == '__main__':
    main()
