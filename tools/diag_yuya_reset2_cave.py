#!/usr/bin/env python3
"""TEMPORARY diagnostic executable, second build (Yuya: Training Mode's Reset crashes with the Stand on, with it off
and with the Stand-off down special latched on an opponent; 8 frames of `GX2RSetAttributeBuffer(): Offset exceeds
buffer size`, five a frame, then Cemu stops with a Luma sound looping; fighters/yuya/README.md "Training reset").
OSReport lines `S4YR2 ...` in Cemu's log.txt. Not for the normal chain build: it goes on the release executable
(d0e095e6, exe_chain's last step yuya_motions2, Cemu RPXHash 35aea223) and takes the text past its last region
(0x04C3D000 - 0x04C3F000, the text grown to it). The first build (tools/diag_yuya_reset_cave.py, 0x04C37000) no longer
fits: yuya_motions2 holds that space now.

  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/diag_yuya_reset2_cave.py --rpx IN.rpx)
  python3 tools/diag_yuya_reset2_test.py OUT.rpx IN.rpx                    (unicorn: every hook, both ways)

Lines (`S4YR2 <tag> ...`, hex words; ra0..: return addresses up the stack's back chain, 0 past its end; float values
are their bits: 0x42940000 = 74.0):
  gx2   as the first build (NU's attribute-buffer setter 0x036F3DA4, a bad offset only): off, size, buf, is (stream <<
        16 | stride), ra0 - ra2; for the first GX2_DEEP lines a `gxc` line after it, ra3 - ra9 (who draws: the 2D
        layout, a model, an effect). At most GX2_MAX.
  req / made / kill   as the first build (effect requests of banks 0x34A / 0x327 / not registered, their instance,
        0x34A kills).
  rst   the training restart step (0x02FBA350, entry): this, r4, ra0 - ra2; arms the post-reset lines (armed = the
        number of resets seen). Then the fighters' state (`yv` / `yw` / `yp` below).
  rsv   the battle sequence's restart virtual (0x02FF5E7C, entry; calls the clear-all 0x02FB3498): this, r4, ra0 - ra2;
        arms as rst does; the fighters' state.
  yv    every live fighter-table entry ([[0x1035184C]], what the MSC's slots are) at rst / rsv: s, its kind
        (0x0F0000BD + 8 s, the position variables' kind), VAR_24 (Stand), VAR_25 (hidden), VAR_26 (claim), VAR_30 (the
        footprints' data: the down special's victim slot), VAR_31 (the footprint mode: 13 the down special on a victim)
  yw    s, VAR_27 (Yuya's motion), VAR_28, VAR_29, VAR_16 (the drain HUD's effect frame), VAR_17 (its victim + 1),
        VAR_19 (gray health)
  yp    s, its status (0x0F0000BA + 8 s), x, y, z, live (0x0F000020 - 23 + 4 s), the accessor
        (Read through the entry's WorkModule get_float, vtable +0x44, as the drain HUD cave reads VAR_16 - 19.)
  mot   Highway Star's MotionModule change (0x02C5D730, entry; only a module whose table is weapon kind 0x1AB's): the
        motion, the one before, his status (StatusModule +0x4C), his SoundModule (accessor +0xA4: matches `snd`'s sm),
        ra0 - ra2. Every status of his is MSC's yy_main, which asks motion 0x3D first: a 0x3D line is a status start.
        At most MOT_U before the first reset, MOT_A after.
  snd   a sound request of Rosalina's rows (0x4A4 se, 0x4A5 voice: Luma's) at SoundModule's common start
        (0x02C71B24, entry: all four play variants call it): id, sm (the SoundModule: Highway Star's if a `mot` line
        has it), ra0 (which variant), ra1 - ra3, armed. At most SND_U before the first reset, SND_A after.
  free  a refcounted resource's release reaching 0 (0x030BF05C in 0x030BF00C, the node freed next), after a reset
        only: id (the ResourceSystem id: kind x 9 + n for a fighter's motion folders), holder, node, its count, ra0 -
        ra2. At most FREE_MAX.
  kal   the effect manager's kill-all (0x032EE7F8, entry: the clear-all's, every live effect record reset): this,
        armed, ra0 - ra3 (the reset's clear-all, or a scene change). At most KAL_MAX.
  fst   a fighter's status change (StatusModule vt +0x16C, 0x02E88B28, entry), after a reset only: the new status, the
        current one (+0x4C), the accessor (matches a `yp` line's acc: which fighter), ra0 - ra2, armed. At most FST_MAX.
  col   an effect's colour set by handle (0x0334C938, entry: the call LAST_EFFECT_SET_COLOR, EffectModule vt +0x27C and
        the attack-effect colour lookup make; report 2026-12-19, Highway Star's aura turning magenta after a hit): the
        handle (matches a `made` line's h: which effect), r, g, b (float bits: 0x3F800000 = 1.0), ra0 - ra2 (who).
        At most COL_MAX.
Every line counts against MAX_LINES. The stub is diag_stomp_cave.py's (OSReport through the game's veneer 0x0288B4D4;
r0, r2-r12, LR, CTR, XER, CR, f0-f13 saved; the replaced word replayed).
"""
import argparse
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diag_stomp_cave as B  # noqa: E402
from ppcasm import Asm  # noqa: E402

PREFIX = 'S4YR2'
CAVE, LIMIT = 0x04C3D000, 0x04C3F000     # past exe_layout.py's last region (yuya_motions2, 0x04C37000 - 0x04C3D000)
MAX_LINES = 4000
GX2_MAX, GX2_DEEP = 96, 16
RST_MAX = 64
MOT_U, MOT_A = 24, 160
SND_U, SND_A = 64, 160
FREE_MAX = 64
KAL_MAX = 24
FST_MAX = 128
COL_MAX = 256
DUMP_MAX = 12                           # yv dumps (rst / rsv)
FRAME = B.FRAME
SLOT, ld = B.SLOT, B.ld
GX2_AT = 0x036F3DA4
WMINFO = 0x04C2C008                     # weapon kind 0x1AB's motion info (+0: its entries, the module's +0x1C)
FIGHTERS = 0x1035184C
ENTRY = 0x76B0
VARS = 0x0F000318                       # VAR_24 + k
VAR_HUD = 0x0F000310                    # VAR_16 + k

NAMES = {'gx2': ('off', 'size', 'buf', 'is', 'ra0', 'ra1', 'ra2'),
         'gxc': ('ra3', 'ra4', 'ra5', 'ra6', 'ra7', 'ra8', 'ra9'),
         'req': ('id', 'slot', 'ra0', 'ra1', 'ra2', 'ra3'),
         'made': ('id', 'h'),
         'kill': ('id', 'mask', 'r6', 'r7', 'r8', 'ra0', 'ra1'),
         'rst': ('this', 'r4', 'ra0', 'ra1', 'ra2'),
         'rsv': ('this', 'r4', 'ra0', 'ra1', 'ra2'),
         'yv': ('s', 'kind', 'v24', 'v25', 'v26', 'v30', 'v31'),
         'yw': ('s', 'v27', 'v28', 'v29', 'v16', 'v17', 'v19'),
         'yp': ('s', 'st', 'x', 'y', 'z', 'live', 'acc'),
         'mot': ('mot', 'old', 'st', 'sm', 'ra0', 'ra1', 'ra2'),
         'snd': ('id', 'sm', 'ra0', 'ra1', 'ra2', 'ra3', 'armed'),
         'free': ('id', 'holder', 'node', 'n', 'ra0', 'ra1', 'ra2'),
         'kal': ('this', 'armed', 'ra0', 'ra1', 'ra2', 'ra3'),
         'fst': ('new', 'cur', 'acc', 'ra0', 'ra1', 'ra2', 'armed'),
         'col': ('h', 'r', 'g', 'b', 'ra0', 'ra1', 'ra2')}
# the yv / yw / yp values: (format, [(kind, value)]): 's' the slot, 'id' a get_float id (+ 8 s / + 4 s: 'id8' / 'id4'),
# 'acc' the accessor
DUMP = [('yv', [('s', 0), ('id8', 0x0F0000BD), ('id', VARS), ('id', VARS + 1), ('id', VARS + 2), ('id', VARS + 6),
                ('id', VARS + 7)]),
        ('yw', [('s', 0), ('id', VARS + 3), ('id', VARS + 4), ('id', VARS + 5), ('id', VAR_HUD), ('id', VAR_HUD + 1),
                ('id', VAR_HUD + 3)]),
        ('yp', [('s', 0), ('id8', 0x0F0000BA), ('id4', 0x0F000020), ('id4', 0x0F000021), ('id4', 0x0F000022),
                ('id4', 0x0F000023), ('acc', 0)])]
LOCAL = ('skip', 'go', 'ch_end', 'nacc', 'nst', 'unarm', 'capd')


def chain(dst, entry=False, skip=0):
    """return addresses into dst (registers): at a function's entry (entry: LR not saved yet) the first is LR, then
    the back chain from the caller's frame; elsewhere the back chain from the function's own frame (r1 + FRAME at the
    stub); `skip` frames passed over first. Each frame pointer checked (non-zero, word-aligned); past the end the rest
    read 0. r11 / r12 used."""
    out = ['li %s, 0' % r for r in dst]
    i = 0
    if entry and not skip:
        out.append('lwz %s, %d(r1)' % (dst[0], B.LR_S))
        i = 1
    out.append('addi r12, r1, 0x%X' % FRAME)
    for _ in range(skip - (1 if entry else 0)):
        out += ['lwz r12, 0(r12)', 'cmpwi r12, 0', 'beq ch_end', 'andi. r11, r12, 3', 'bne ch_end']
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


def cap2(unarmed, nu, armed, na):
    """one cap before the first reset, another after (r11 / r12)"""
    return """
        lis r12, armed@ha
        lwz r11, armed@l(r12)
        cmpwi r11, 0
        beq unarm
    """ + cap(armed, na) + """
        b capd
    unarm:
    """ + cap(unarmed, nu) + """
    capd:
    """


def arm():
    return """
        lis r12, armed@ha
        lwz r11, armed@l(r12)
        addi r11, r11, 1
        stw r11, armed@l(r12)
    """


def mot_body():
    return cap2('motu', MOT_U, 'mota', MOT_A) + """
        lwz r12, %(s3)d(r1)
        lwz r5, 0x38(r12)
        lwz r11, 4(r12)
        li r6, -1
        li r7, 0
        cmpwi r11, 0
        beq nacc
        lwz r12, 0x20(r11)
        cmpwi r12, 0
        beq nst
        lwz r6, 0x4C(r12)
    nst:
        lwz r7, 0xA4(r11)
    nacc:
        %(r4)s
    """ % dict(s3=SLOT(3), r4=ld('r4', 4)) + chain(['r8', 'r9', 'r10'], entry=True)


def mot_filter(table):
    """before the cap: only weapon kind 0x1AB's module ([module + 0x1C] its entries)"""
    return """
        lwz r12, %d(r1)
        lwz r12, 0x1C(r12)
        lis r11, 0x%X
        ori r11, r11, 0x%X
        cmplw r12, r11
        bne skip
    """ % (SLOT(3), table >> 16, table & 0xFFFF)


# (tag, address, the word there, body, post): body sets r4.. = the line's values or branches to `skip`; post runs
# after the line (the original r3-r12 at SLOT(n)(r1), r13-r31 as they were)
def hooks(table):
    return [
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
        """ % (ld('r4', 6), ld('r6', 3), ld('r7', 5)) + chain(['r8', 'r9', 'r10']),
         """
            lis r12, gxn@ha
            lwz r11, gxn@l(r12)
            cmplwi r11, %d
            bgt skip
        """ % GX2_DEEP + chain(['r4', 'r5', 'r6', 'r7', 'r8', 'r9', 'r10'], skip=3).replace('ch_end', 'ch2_end') + """
            lis r3, fmt_gxc@ha
            addi r3, r3, fmt_gxc@l
            bl emit
        """),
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
        """ % (ld('r12', 3), ld('r5', 3)) + chain(['r6', 'r7', 'r8', 'r9']), ''),
        ('made', 0x032F0254, 0xBA810018, """
            srwi r11, r29, 16
            cmplwi r11, 0x34A
            beq go
            cmplwi r11, 0x327
            bne skip
        go:
            mr r4, r29
            %s
        """ % ld('r5', 3), ''),
        ('kill', 0x032F0454, 0x9421FFD0, """
            %s
            srwi r11, r4, 16
            cmplwi r11, 0x34A
            bne skip
            %s
            %s
            %s
            %s
        """ % (ld('r4', 4), ld('r5', 5), ld('r6', 6), ld('r7', 7), ld('r8', 8)) + chain(['r9', 'r10'], entry=True), ''),
        ('rst', 0x02FBA350, 0x9421FFD8, arm() + cap('rsn', RST_MAX) + """
            %s
            %s
        """ % (ld('r4', 3), ld('r5', 4)) + chain(['r6', 'r7', 'r8'], entry=True), 'bl yvdump'),
        ('rsv', 0x02FF5E7C, 0x7C0802A6, arm() + cap('rvn', RST_MAX) + """
            %s
            %s
        """ % (ld('r4', 3), ld('r5', 4)) + chain(['r6', 'r7', 'r8'], entry=True), 'bl yvdump'),
        ('mot', 0x02C5D730, 0x9421FF50, mot_filter(table) + mot_body(), ''),
        ('snd', 0x02C71B24, 0x9421FFC8, """
            %s
            cmpwi r12, 0
            beq skip
            andi. r11, r12, 3
            bne skip
            lwz r4, 0(r12)
            srwi r11, r4, 16
            cmplwi r11, 0x4A4
            beq go
            cmplwi r11, 0x4A5
            bne skip
        go:
        """ % ld('r12', 4) + cap2('sndu', SND_U, 'snda', SND_A) + """
            %s
        """ % ld('r5', 3) + chain(['r6', 'r7', 'r8', 'r9'], entry=True) + """
            lis r12, armed@ha
            lwz r10, armed@l(r12)
        """, ''),
        ('free', 0x030BF05C, 0x2C1E0000, """
            lis r12, armed@ha
            lwz r11, armed@l(r12)
            cmpwi r11, 0
            beq skip
        """ + cap('frn', FREE_MAX) + """
            lwz r4, %d(r1)
            mr r5, r29
            mr r6, r30
            lwz r7, 0(r30)
        """ % (FRAME + 8) + chain(['r8', 'r9', 'r10']), ''),
        ('kal', 0x032EE7F8, 0x7C0802A6, cap('kln', KAL_MAX) + """
            %s
            lis r12, armed@ha
            lwz r5, armed@l(r12)
        """ % ld('r4', 3) + chain(['r6', 'r7', 'r8', 'r9'], entry=True), ''),
        ('fst', 0x02E88B28, 0x9421FFA0, """
            lis r12, armed@ha
            lwz r11, armed@l(r12)
            cmpwi r11, 0
            beq skip
        """ + cap('fsn', FST_MAX) + """
            %s
            lwz r12, %d(r1)
            lwz r5, 0x4C(r12)
            lwz r6, 0x9C(r12)
        """ % (ld('r4', 4), SLOT(3)) + chain(['r7', 'r8', 'r9'], entry=True) + """
            lis r12, armed@ha
            lwz r10, armed@l(r12)
        """, ''),
        ('col', 0x0334C938, 0x7C641B78, cap('cln', COL_MAX) + """
            %s
            lis r12, colt@ha
            lfd f0, %d(r1)
            frsp f0, f0
            stfs f0, colt@l(r12)
            lwz r5, colt@l(r12)
            lfd f0, %d(r1)
            frsp f0, f0
            stfs f0, colt@l(r12)
            lwz r6, colt@l(r12)
            lfd f0, %d(r1)
            frsp f0, f0
            stfs f0, colt@l(r12)
            lwz r7, colt@l(r12)
        """ % (ld('r4', 3), B.FPR_S + 8, B.FPR_S + 16, B.FPR_S + 24) + chain(['r8', 'r9', 'r10'], entry=True), ''),
    ]


def fmt_bytes(tag):
    return ('%s %s ' % (PREFIX, tag) + ' '.join('%s=%%X' % k for k in NAMES[tag]) + '\n').encode() + b'\0'


def dump_asm():
    """yvdump: every live fighter-table entry's yv / yw / yp lines (callee-saved r20 - r31 kept, its own frame);
    getf: r24 the WorkModule, r4 the id -> r3 the float's bits"""
    a = ["""
    getf:
        mflr r0
        stw r0, 4(r1)
        stwu r1, -0x20(r1)
        lwz r12, 0(r24)
        lwz r12, 0x44(r12)
        mtctr r12
        mr r3, r24
        bctrl
        stfs f1, 8(r1)
        lwz r3, 8(r1)
        addi r1, r1, 0x20
        lwz r0, 4(r1)
        mtlr r0
        blr
    emit:
        lis r12, lines@ha
        lwz r11, lines@l(r12)
        cmplwi r11, %(max)d
        bgelr
        addi r11, r11, 1
        stw r11, lines@l(r12)
        b report
    yvdump:
        mflr r0
        stw r0, 4(r1)
        stwu r1, -0x60(r1)
        stmw r20, 0x10(r1)
        lis r12, yvn@ha
        lwz r11, yvn@l(r12)
        cmplwi r11, %(dmax)d
        bge yv_done
        addi r11, r11, 1
        stw r11, yvn@l(r12)
        lis r31, 0x%(fh)X
        lwz r31, 0x%(fl)X(r31)
        cmpwi r31, 0
        beq yv_done
        andi. r0, r31, 3
        bne yv_done
        lwz r31, 0(r31)
        cmpwi r31, 0
        beq yv_done
        andi. r0, r31, 3
        bne yv_done
        lwz r30, 8(r31)
        lwz r29, 0(r31)
        cmpwi r29, 0
        beq yv_done
        li r28, 0
    yv_loop:
        cmpw r28, r30
        bge yv_done
        cmpwi r28, 8
        bge yv_done
        mulli r26, r28, 0x%(ent)X
        add r26, r26, r29
        lbz r0, 0x1E(r26)
        cmplwi r0, 4
        blt yv_next
        lwz r25, 0xC(r26)
        cmpwi r25, 0
        beq yv_next
        andi. r0, r25, 3
        bne yv_next
        lwz r24, 0x28(r25)
        cmpwi r24, 0
        beq yv_next
        andi. r0, r24, 3
        bne yv_next
        lwz r0, 0(r24)
        cmpwi r0, 0
        beq yv_next
    """ % dict(max=MAX_LINES, dmax=DUMP_MAX, fh=(FIGHTERS + 0x8000) >> 16, fl=FIGHTERS & 0xFFFF, ent=ENTRY)]
    for tag, vals in DUMP:
        for k, (kind, v) in enumerate(vals):
            off = 0x40 + 4 * k
            if kind == 's':
                a.append('stw r28, 0x%X(r1)' % off)
            elif kind == 'acc':
                a.append('stw r25, 0x%X(r1)' % off)
            else:
                a.append('lis r4, 0x%X\nori r4, r4, 0x%X' % (v >> 16, v & 0xFFFF))
                if kind in ('id8', 'id4'):
                    a.append('slwi r0, r28, %d\nadd r4, r4, r0' % (3 if kind == 'id8' else 2))
                a.append('bl getf\nstw r3, 0x%X(r1)' % off)
        a.append('\n'.join('lwz r%d, 0x%X(r1)' % (4 + k, 0x40 + 4 * k) for k in range(len(vals))))
        a.append('lis r3, fmt_%s@ha\naddi r3, r3, fmt_%s@l\nbl emit' % (tag, tag))
    a.append("""
    yv_next:
        addi r28, r28, 1
        b yv_loop
    yv_done:
        lmw r20, 0x10(r1)
        addi r1, r1, 0x60
        lwz r0, 4(r1)
        mtlr r0
        blr
    """)
    return '\n'.join(a)


def local(text, i):
    for lb in LOCAL + ('ch2_end',):
        text = re.sub(r'\b%s\b' % lb, '%s%d' % (lb, i), text)
    return text


def build(orig):
    """(words, labels, hooks {address: word}, HOOKS); orig(address) -> the executable's word"""
    table = orig(WMINFO)
    assert 0x04C2E000 <= table < CAVE, 'weapon kind 0x1AB\'s motion entries at 0x%08X: not yuya_motions\' tables' % table
    hk_list = hooks(table)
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
    a.asm(dump_asm())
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
    hk = {}
    for i, (tag, at, w0, body, post) in enumerate(hk_list):
        w = orig(at)
        assert w == w0, '%s: 0x%08X is 0x%08X, expected 0x%08X' % (tag, at, w, w0)
        assert w >> 26 not in (16, 18, 19), 'a branch at 0x%08X' % at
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
        a.asm(local("""
            lis r12, lines@ha
            lwz r11, lines@l(r12)
            cmplwi r11, %d
            bge skip
        """ % MAX_LINES, i))
        a.asm(local(body, i))
        a.asm(local("""
            lis r3, fmt_%s@ha
            addi r3, r3, fmt_%s@l
            bl emit
        """ % (tag, tag), i))
        a.asm(local(post, i))
        a.asm('skip%d:' % i)
        a.asm('\n'.join(rest))
        a.asm('%s\nb 0x%X' % (B.word(w), at + 4))
        hk[at] = 'gxpre' if tag == 'gx2' else 'hook%d' % i
    a.asm('armed:\n.word 0\nlines:\n.word 0\ngxn:\n.word 0\nrsn:\n.word 0\nrvn:\n.word 0\nmotu:\n.word 0\n'
          'mota:\n.word 0\nsndu:\n.word 0\nsnda:\n.word 0\nfrn:\n.word 0\nyvn:\n.word 0\nkln:\n.word 0\nfsn:\n.word 0\n'
          'cln:\n.word 0\ncolt:\n.word 0')
    pos = a.pc
    out = bytearray()
    for tag in NAMES:
        a.labels['fmt_%s' % tag] = pos + len(out)
        out += fmt_bytes(tag)
        while len(out) % 4:
            out += b'\0'
    code = a.words()
    words = code + list(struct.unpack('>%dI' % (len(out) // 4), bytes(out)))
    assert CAVE + 4 * len(words) <= LIMIT, 'cave full'
    branches = {at: B.branch(at, a.labels[lb]) for at, lb in hk.items()}
    return words, dict(a.labels), branches, hk_list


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
    words, _labels, branches, _h = build(img.w)
    out = R.grow_args(LIMIT)
    out += ['0x%08X=0x%08X' % (CAVE + 4 * i, w) for i, w in enumerate(words)]
    out += ['0x%08X=0x%08X' % (at, w) for at, w in sorted(branches.items())]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True, help='the executable it goes on: hook words checked')
    ap.add_argument('--hooks', action='store_true', help='print the hook addresses (for rpx_reloc_at.py)')
    a = ap.parse_args()
    if a.hooks:
        import kind_expand as K
        img = K.Image(a.rpx)
        print(' '.join('0x%08X' % at for _t, at, _w, _b, _p in hooks(img.w(WMINFO))))
        return
    print(' '.join(args(a.rpx)))


if __name__ == '__main__':
    main()
