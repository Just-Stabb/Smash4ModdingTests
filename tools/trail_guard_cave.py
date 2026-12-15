#!/usr/bin/env python3
"""trail_guard v1: the sword-trail draw's vertex locks checked, and a cap on live trails (per object and in all):
prints rpx_patch.py arguments for an executable of tools/exe_chain.py's chain.

  python3 tools/trail_guard_cave.py --rpx IN.rpx [--out ARGS.txt]

The crash (2026-12-13 / 14, three times, both netplay PCs at the same frame: writing guest 0 from 0x032F8430, lr
0x032F8280): the trail manager's sword draw 0x032F804C asks its geometry for a vertex buffer (vt +0xCC, 0x036E2A08:
from the geometry's transient allocator [geom +0xC] vt +0x1C) and never checks the answer; when the allocator is out of
room the lock returns 0 and the draw writes the trail's vertices through it. The tube draw 0x032F7608 has the same two
unchecked locks. A failed lock returns before it touches the geometry (0x036E2A90: the previous buffer +0x104 / +0x108,
its user buffer +0xC8 untouched, nothing allocated): nothing is leaked by it, but the geometry still names last frame's
transient buffer, so a failed geometry is hidden for the frame (drawing it would read a reused buffer).

What runs out: live trails. A Sword_Glow (or Trail_Start) always makes a new trail (the manager's create 0x032F9128
links a new one at its list's head, no limit), and one made with Terminate=1 lives until the move's effects end. The
user's Corrin up tilt (effect.bin AttackHi3) runs a Thread_Start block with Set_Loop(-1) that makes four Terminate=1
Sword_Glows every frame while the overdrive flag 0x200000B6 is on: the thread outlives the move (threads run until
Thread_Stop or the set-up, docs "Thread_Start"), so from the first up tilt on, every frame of overdrive adds four trails
(BlurLength 20, each with its Graphic flare), and only a status change that ends the move's effects removes them: a
long status (Dragon Lunge stuck in the wall, Counter Surge, standing) piles up hundreds, each drawn every frame, until
the vertex allocator fails.

The words (all read from the input and asserted):
- the four locks' `bctrl` -> `b` a check (each does the bctrl, then on 0 goes to the draw's own epilogue):
  0x032F81B8 sword +0xAC (r27 the trail; both geometries were hidden at the draw's entry, 0x032F8104 / 0x032F8124) ->
  0x032F86FC; 0x032F86D8 sword +0xB4 (hidden again) -> 0x032F86FC; 0x032F7780 tube +0xAC (r15 the trail; +0xAC and
  +0xB0 hidden) -> 0x032F7FBC; 0x032F7EA8 tube +0xB0 (hidden) -> 0x032F7FBC. On success the sword ones go back as
  before; the tube ones show their geometry (vt +0x34(1): a live tube trail's geometries are shown at its set-up
  0x032F5BB4 / 0x032F5CFC and hidden only by its kill 0x032F5E7C, so this is a no-op unless a failed frame hid it) and
  go back with the lock's r3. The epilogues depend only on r29 (set in the prologue, never changed: lmw / lfd from
  r29), the same epilogue the draws' own early exits take (0x032F819C `blt 0x032F86FC`, 0x032F76E0 `blt 0x032F7FBC`).
- the manager's create 0x032F9128 `mflr r0` -> `b tg_mk`: before the new trail, the live list is walked: while this
  object (key & 0x01003FFF, the EffectModule's bits, for a key with the EffectModule's 0x10000) has OCAP trails or more,
  or the list GCAP, the oldest one goes (kill 0x032F8F08: its flare ended, to the dying list, freed 5 frames later) -
  never a trail motion_trail holds (its table) while another one would do. Then `mflr r0` and on to 0x032F912C.

No writable data: the checks read the manager's list and motion_trail's table only (nothing new in the snapshot).
Region trail_guard in tools/exe_layout.py (0x04C28000 - 0x04C29000; the text grows to it): 'TGD1', the five hooked
words' old values, the code.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import motion_trail_cave as MT  # noqa: E402

CAVE, LIMIT = XL.span('trail_guard')
MAGIC = 0x54474431               # 'TGD1'
CODE_AT = CAVE + 0x20
BCTRL, MFLR_R0 = 0x4E800421, 0x7C0802A6

SWORD_A, SWORD_B = 0x032F81B8, 0x032F86D8        # sword draw 0x032F804C: +0xAC / +0xB4 vt +0xCC (r27 the trail)
SWORD_END = 0x032F86FC
TUBE_A, TUBE_B = 0x032F7780, 0x032F7EA8          # tube draw 0x032F7608: +0xAC / +0xB0 vt +0xCC (r15 the trail)
TUBE_END = 0x032F7FBC
CREATE = 0x032F9128                              # the manager's create (r3 manager, r4 the request: +0x20 key)
KILL = 0x032F8F08                                # (r3 manager, r4 trail): flare ended, to the dying list, hidden
LOCKS = (SWORD_A, SWORD_B, TUBE_A, TUBE_B)
HOOKS = LOCKS + (CREATE,)
OCAP, GCAP = 12, 48              # live trails per object (an EffectModule's key) / in all
OWNER_MASK, EM_BIT = 0x01003FFF, 0x00010000
WALK_MAX = 1024                  # (a list longer than this is not walked: left to the game)

# the words around the hooks that the code relies on (asserted on the input)
CONTEXT = {
    0x032F8100: 0x7C7B1B78,      # mr r27, r3 (the sword trail)
    0x032F8104: 0x807B00AC,      # lwz r3, 0xac(r27) ... vt +0x34(0): +0xAC hidden at entry
    0x032F811C: 0x38800000,
    0x032F8124: 0x807B00B4,      # +0xB4 hidden at entry
    0x032F813C: 0x38800000,
    0x032F819C: 0x41800560,      # blt 0x032F86FC (the draw's own early exit)
    0x032F81A0: 0x807B00AC,
    0x032F81BC: 0x1D7F0009,
    0x032F81C4: 0x7C7E1B78,      # mr r30, r3 (the lock's buffer)
    0x032F86C4: 0x41820038,      # beq 0x032F86FC (+0xB4 null)
    0x032F86DC: 0xA01B00C2,
    0x032F86FC: 0x397D0030,      # addi r11, r29, 0x30 (the epilogue)
    0x032F8700: 0xBA8BFFD0,      # lmw r20, -0x30(r11)
    0x032F76CC: 0x7C6F1B78,      # mr r15, r3 (the tube trail)
    0x032F76D0: 0x3BA102A0,      # addi r29, r1, 0x2a0
    0x032F76E0: 0x418008DC,      # blt 0x032F7FBC
    0x032F775C: 0x806F00AC,      # lwz r3, 0xac(r15)
    0x032F7784: 0x834F0014,
    0x032F7E88: 0x806F00B0,      # lwz r3, 0xb0(r15)
    0x032F7EAC: 0x808F0014,
    0x032F7FBC: 0x397D0048,      # addi r11, r29, 0x48 (the epilogue)
    0x032F7FC0: 0xB9CBFFB8,      # lmw r14, -0x48(r11)
    0x032F80F0: 0x3BA100C0,      # addi r29, r1, 0xc0
    0x032F912C: 0x9421FFE0,      # stwu r1, -0x20(r1) (after the create's mflr r0)
    0x032F8F08: MFLR_R0,         # the kill's entry
    0x032F8F18: 0x7C9E2378,      # mr r30, r4
    0x032F8F1C: 0x7C7F1B78,      # mr r31, r3
    0x0334CC1C: 0x4BFAC50C,      # b 0x032F9128 (the create's wrapper)
}


def src():
    D = dict(sb=SWORD_A + 4, sb2=SWORD_B + 4, se=SWORD_END, ta=TUBE_A + 4, tb=TUBE_B + 4, te=TUBE_END,
             back=CREATE + 4, kill=KILL, ocap=OCAP, gcap=GCAP, om_h=OWNER_MASK >> 16, om_l=OWNER_MASK & 0xFFFF,
             walk=WALK_MAX, ntr=MT.N_TR, tent=MT.TENT, et=MT.E_T)
    return """
# --- the lock checks (each replaces the draw's bctrl: r3 the geometry, r4 the size, ctr vt +0xCC) ---------------
tg_sa:                                  # sword +0xAC (0x032F81B8; r27 the trail)
        bctrl
        cmpwi r3, 0
        bne tg_sa_ok
        b 0x%(se)08X                    # no buffer: nothing drawn (+0xAC / +0xB4 were hidden at the draw's entry)
tg_sa_ok:
        b 0x%(sb)08X
tg_sb:                                  # sword +0xB4 (0x032F86D8)
        bctrl
        cmpwi r3, 0
        bne tg_sb_ok
        lwz r3, 0xB4(r27)
        li r4, 0
        bl tg_vis                       # hidden again (+0xAC drawn as it is)
        b 0x%(se)08X
tg_sb_ok:
        b 0x%(sb2)08X
tg_ta:                                  # tube +0xAC (0x032F7780; r15 the trail)
        bctrl
        cmpwi r3, 0
        bne tg_ta_ok
        lwz r3, 0xAC(r15)
        li r4, 0
        bl tg_vis
        lwz r3, 0xB0(r15)
        li r4, 0
        bl tg_vis
        b 0x%(te)08X
tg_ta_ok:
        stwu r1, -0x10(r1)
        stw r3, 8(r1)
        lwz r3, 0xAC(r15)
        li r4, 1
        bl tg_vis                       # shown (as it already is, unless a failed frame hid it)
        lwz r3, 8(r1)
        addi r1, r1, 0x10
        b 0x%(ta)08X
tg_tb:                                  # tube +0xB0 (0x032F7EA8)
        bctrl
        cmpwi r3, 0
        bne tg_tb_ok
        lwz r3, 0xB0(r15)
        li r4, 0
        bl tg_vis
        b 0x%(te)08X
tg_tb_ok:
        stwu r1, -0x10(r1)
        stw r3, 8(r1)
        lwz r3, 0xB0(r15)
        li r4, 1
        bl tg_vis
        lwz r3, 8(r1)
        addi r1, r1, 0x10
        b 0x%(tb)08X

# --- tg_vis(r3 geometry or 0, r4 0 / 1): its vt +0x34 (visible) ---------------------------------------------------
tg_vis:
        cmpwi r3, 0
        beqlr
        mflr r0
        stwu r1, -0x10(r1)
        stw r0, 0x14(r1)
        lwz r12, 0(r3)
        lwz r12, 0x34(r12)
        mtctr r12
        bctrl
        lwz r0, 0x14(r1)
        mtlr r0
        addi r1, r1, 0x10
        blr

# --- tg_mk: the manager's create 0x032F9128 (r3 manager, r4 request; lr the caller's) ------------------------------
tg_mk:
        mflr r0
        stwu r1, -0x40(r1)
        stw r0, 0x44(r1)
        stmw r22, 0x10(r1)
        mr r31, r3
        mr r30, r4
        rlwinm. r0, r31, 0, 30, 31
        bne mk_out
        rlwinm. r0, r30, 0, 30, 31
        bne mk_out
        lis r0, 0x1000
        cmplw r31, r0
        blt mk_out
        cmplw r30, r0
        blt mk_out
        lis r0, 0x9000
        cmplw r31, r0
        bge mk_out
        cmplw r30, r0
        bge mk_out
        lwz r29, 0x20(r30)              # the key
        rlwinm. r0, r29, 0, 15, 15      # (0x10000: an EffectModule's trail)
        lis r0, %(om_h)d
        ori r0, r0, %(om_l)d
        and r29, r29, r0                # the object's bits
        bne mk_walk
        li r29, -1                      # (not an EffectModule's: the overall cap only)
mk_walk:
        li r27, 0                       # trails in the list
        li r26, 0                       # this object's
        li r25, 0                       # the oldest of this object's not held by motion_trail
        li r24, 0                       # the oldest of this object's
        li r23, 0                       # the oldest not held by motion_trail
        li r22, 0                       # the oldest
        lwz r28, 0x10(r31)
mk_next:
        cmpwi r28, 0
        beq mk_counted
        rlwinm. r0, r28, 0, 30, 31
        bne mk_out
        lis r0, 0x1000
        cmplw r28, r0
        blt mk_out
        lis r0, 0x9000
        cmplw r28, r0
        bge mk_out
        cmplwi r27, %(walk)d
        bge mk_out                      # (not a list we know: left alone)
        addi r27, r27, 1
        mr r22, r28
        # held by motion_trail? (its table: an entry in use whose trail is this one)
        lis r11, 0x%(tab_h)04X
        ori r11, r11, 0x%(tab_l)04X
        li r12, %(ntr)d
        mtctr r12
mk_tab:
        lwz r12, 0(r11)
        cmpwi r12, 0
        beq mk_tab_n
        lwz r12, %(et)d(r11)
        cmplw r12, r28
        beq mk_held
mk_tab_n:
        addi r11, r11, %(tent)d
        bdnz mk_tab
        mr r23, r28                     # not held
        li r12, 0
        b mk_own
mk_held:
        li r12, 1
mk_own:
        cmpwi r29, -1
        beq mk_adv
        lwz r0, 0x38(r28)
        rlwinm. r11, r0, 0, 15, 15
        beq mk_adv
        lis r11, %(om_h)d
        ori r11, r11, %(om_l)d
        and r0, r0, r11
        cmplw r0, r29
        bne mk_adv
        addi r26, r26, 1
        mr r24, r28
        cmpwi r12, 0
        bne mk_adv
        mr r25, r28
mk_adv:
        lwz r28, 0xA8(r28)
        b mk_next
mk_counted:
        cmplwi r26, %(ocap)d
        blt mk_all
        mr r4, r25
        cmpwi r4, 0
        bne mk_kill
        mr r4, r24
        b mk_kill
mk_all:
        cmplwi r27, %(gcap)d
        blt mk_out
        mr r4, r23
        cmpwi r4, 0
        bne mk_kill
        mr r4, r22
mk_kill:
        cmpwi r4, 0
        beq mk_out
        mr r3, r31
        bl 0x%(kill)08X
        b mk_walk
mk_out:
        mr r3, r31
        mr r4, r30
        lmw r22, 0x10(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        mflr r0                         # the create's own first word
        b 0x%(back)08X
tg_end:
""" % dict(D, tab_h=MT.TABLE_AT >> 16, tab_l=MT.TABLE_AT & 0xFFFF)


def build(w):
    """{address: word}, the labels: over an executable of the chain with motion_trail (v1.1) and without this cave"""
    from line_test_cave import branch
    assert not present(w), 'trail_guard is already in this executable'
    assert MT.present(w), 'motion_trail\'s region (\'MTR1\' at 0x%08X) is missing' % MT.CAVE
    for at in LOCKS:
        assert w(at) == BCTRL, 'lock 0x%08X: 0x%08X (not the bctrl)' % (at, w(at))
    assert w(CREATE) == MFLR_R0, 'the create 0x%08X: 0x%08X (not mflr r0)' % (CREATE, w(CREATE))
    for at, want in CONTEXT.items():
        assert w(at) == want, '0x%08X: 0x%08X (want 0x%08X)' % (at, w(at), want)
    for a in range(CAVE, LIMIT, 4):
        try:
            v = w(a)
        except Exception:  # noqa: BLE001
            break
        assert v == 0, 'the region 0x%08X is not empty (0x%08X)' % (a, v)
    a = Asm(CODE_AT)
    a.asm(src())
    code = a.words()
    L = dict(a.labels)
    assert CODE_AT + 4 * len(code) <= LIMIT, 'trail_guard: the cave is full'
    out = {CAVE: MAGIC}
    for i, at in enumerate(HOOKS):
        out[CAVE + 4 + 4 * i] = w(at)
    out.update({CODE_AT + 4 * i: x for i, x in enumerate(code)})
    for at, lab in ((SWORD_A, 'tg_sa'), (SWORD_B, 'tg_sb'), (TUBE_A, 'tg_ta'), (TUBE_B, 'tg_tb'), (CREATE, 'tg_mk')):
        out[at] = branch(at, L[lab])
    return out, L


def present(w):
    try:
        return w(CAVE) == MAGIC
    except Exception:  # noqa: BLE001
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of tools/exe_chain.py\'s chain')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    if present(img.w):
        text = ''
    else:
        words, L = build(img.w)
        rel = img.relocs()
        for at in HOOKS:
            assert not any(at + i in rel for i in range(4)), 'hooked word 0x%08X has a relocation' % at
        text = ' '.join(XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())])
        sys.stderr.write('trail_guard: code 0x%08X - 0x%08X; locks 0x%08X / 0x%08X / 0x%08X / 0x%08X checked; the create '
                         '0x%08X -> tg_mk (per object %d, in all %d)\n' % (
                             CODE_AT, L['tg_end'], SWORD_A, SWORD_B, TUBE_A, TUBE_B, CREATE, OCAP, GCAP))
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)


if __name__ == '__main__':
    main()
