#!/usr/bin/env python3
"""GigaMac v14 / v15: the guard point of his side special (fighters/gigamac/README.md "GigaMac v14", "GigaMac v15"),
the native part, and (v15) the punch's catch.
Giga Mac (kind 0x49) runs Little Mac's native code (specializer vtable 0x10138058). For kind 0x49 ONLY (the fighter's
kind, [fighter + 4]; Little Mac (0x29), his Final Smash Giga Mac (0x3C) and every other kind run the game's words as
before) this adds a third group of shield shapes and reports hits on it to his MSC. Prints rpx_patch.py arguments for
an executable of the GigaMac chain (tools/gigamac_exe_build.py step 7); on an executable that has it, prints nothing.

  python3 tools/gigamac_guard_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/gigamac_guard_cave_test.py OUT.rpx IN.rpx      (unicorn: the hooks on Little Mac's own code)

A guard point is a shield shape that isn't the guard bubble (docs/native-notes.md "Sephiroth's counter shape"): the
fighter's kind-2 ShieldModule ([acc + 0x72F4]) has 5 shapes / 5 groups (constructor 0x02E52960); group 0 is the guard
bubble (1 shape), Little Mac's own setup (his slot 0) builds group 1 (1 shape, from his vl group 16), so 3 shapes are
free. An attack that meets an "on" shape is a shield hit (event 0x10, 0x02E35794): outside the guard statuses
(0x1B - 0x1E) the victim takes no damage, no knockback, no hitstun and no hitstop; the attacker gets the shield
hitlag and pushback of a shielded hit (the group's byte +0x2A is 0: Marth's counter's bytes 0, 0, 0, 1), and the
attack is spent on him (the body isn't hit). Event 0x12 (the shield DAMAGE after it, 0x02E35EE4) asks slot 43, which
returns 0 here: no shield damage and no shield reaction. Grabs never meet a shield shape (a catch box isn't a
hitbox), so he can still be grabbed; a projectile that meets it is blocked as by a shield (not reflected: a shield
group, not a reflector).

1. SETUP: Little Mac's slot 0 (0x02F0AF70 `mflr r0`) branches here. Other kinds: the replaced `mflr r0`, back to
   0x02F0AF74. Kind 0x49: Little Mac's own setup runs first (called through a trampoline: `mflr r0; b 0x02F0AF74`,
   so it returns here), then group 2 is built with the ShieldModule's group init 0x0200C858(M, &desc, 2) (desc
   {&shapes, 3, bytes 0, 0, 0, 1}) and its three shapes switched off (0x0200BD8C(M, shape, 0, 2)); his MSC switches
   them on for the punch (ShieldModule(0, 2, shape, 1, 2)) and off after it.
   The shapes (offsets in the joint's own frame; joints are the hitboxes' (model.jtb table 0)):
     0  the front of his core: joint 0 (x sideways, y up, z forward), (0, CORE_Y1, CORE_Z) - (0, CORE_Y2, CORE_Z),
        radius CORE_R: a capsule in front of his body's middle plane, his chest and belly from the front
     1  the punching arm's upper arm: joint 0xE (LShoulderJ), (0, 0, 0) - (UPPER_LEN, 0, 0) (LArmJ's place in
        it, model.vbn), radius UPPER_R
     2  the forearm and the fist: joint 0xF (LArmJ, the punch hitbox's 2nd bone), (0, 0, 0) - (FORE_LEN, 0, 0)
        (LHandN at 5.56, then the fist: the punch's main hitbox, bone 0x10 X 3 x 1.278), radius FORE_R
2. SLOT42 (0x02F0C274 `stwu r1, -0x40(r1)`, the shield-hit event's call): kind 0x49, a hit on group 2 (message
   +0x14 == 2): status float 0x01000006 = the hit's damage (message +0xC), 0x01000007 = its hitlag multiplier (the
   attacker AttackModule's hit data, vt +0x194(id, part): +0x34; 1.0 without hit data), flag 0x21000010 on (his MSC
   gives him the hitstop the attacker gets: StopModule(2, n), n = floor(min((damage x 0.3846154 + 5) x mult, 30)),
   then clears the flag). Anything else: the replaced `stwu`, back to 0x02F0C278 (Little Mac's code).
3. SLOT43 (0x02F0C534 `stwu r1, -0x70(r1)`, event 0x12's call): kind 0x49 in status 0x160 (SpecialAirSBlow, the
   punch) or (v15) 0x15E (the leap: the guard point from its apex) with flag 0x21000010 on: message +8 |= 1 (the
   handled bit, Marth's) and 0: no shield damage, no reaction. Anything else: the replaced `stwu`, back to 0x02F0C538.
4. SLOT38 (v15, 0x02F0CF04 `li r3, 1`, Little Mac's own slot 38: a stub, only his vtable names it): the catch. A
   grab box's capture asks the capturer first: the victim's CaptureModule (vt +0xBC, 0x02E5E37C) links to him and
   sends him link event 8 (0x02C55A14) with the grab box's TargetStatus at +0x20; it is captured (its status set to
   it) only if he answers with +0x18 = 1, else it unlinks (0x02E5E794) and nothing happens. His event handler
   (0x02E31A90) asks his specializer's slot 38 first (0 = handled), then answers event 8 only in Catch / CatchDash /
   CatchTurn (0x02E31F68: +0x1C = 0x1A, the ThrowN joint, +0x18 = 1, CatchPull). Ganondorf's (0x02EEBB30: 0x154 and
   0xB8) and Bowser's (0x02F06314: 0x15C / 0x15D and 0xBE) slot 38 answer for their command grabs; Little Mac's
   returns 1. Here: kind 0x49 in 0x160 with TargetStatus 0x3F (the punch's grab boxes): +0x1C = 0x1A, +0x18 = 1,
   flag 0x21000011 on (his MSC goes to the command throw, 0x15F) and 0 (handled). Anything else: 1, as the stub.

Space: tools/exe_layout.py region 'gigamac_guard' (0x04C17000 - 0x04C18000; the text grows to it):
  +0x000 'GMG2' (v14: 'GMGP'), +0x010 the code, then the shapes and the desc.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402

try:
    import exe_layout as XL  # noqa: E402
    CAVE, LIMIT = XL.span('gigamac_guard')
except (ImportError, KeyError):  # an exe_layout.py without the region (it is 0x04C17000 - 0x04C18000 there)
    XL = None
    CAVE, LIMIT = 0x04C17000, 0x04C18000
MAGIC = 0x474D4732               # 'GMG2' (v15; v14's cave was 'GMGP')
OLD_MAGIC = 0x474D4750           # 'GMGP': v14's (no slot 38, slot 43 in 0x160 only)
CODE_AT = CAVE + 0x10
KIND = 0x49
STATUS = 0x160                   # SpecialAirSBlow: the punch
LEAP = 0x15E                     # the leap (v15: the guard point from its apex)
CAPTURE = 0x3F                   # the punch's grab boxes' TargetStatus (CapturePulled)
THROWN_JOINT = 0x1A              # the joint the victim is held at (ThrowN: the common Catch's, Bowser's)
CATCH_EVENT = 8
F_CATCH = 0x11                   # status flag 0x21000011: a fighter caught (v15)
GROUP = 2

# the hooks: address -> the game's word there (Little Mac's specializer, vtable 0x10138058)
SETUP_HOOK = 0x02F0AF70          # slot 0 (entry 0x10138064): mflr r0
SLOT42_HOOK = 0x02F0C274         # slot 42 (entry 0x101381B4): stwu r1, -0x40(r1)
SLOT43_HOOK = 0x02F0C534         # slot 43 (entry 0x101381BC): stwu r1, -0x70(r1)
SLOT38_HOOK = 0x02F0CF04         # slot 38 (entry 0x10138194): li r3, 1 (v15)
ORIGINAL = {SETUP_HOOK: 0x7C0802A6, SLOT42_HOOK: 0x9421FFC0, SLOT43_HOOK: 0x9421FF90, SLOT38_HOOK: 0x38600001}
VTABLE = 0x10138058

GROUP_INIT = 0x0200C858          # ShieldModule: (M, desc, group) -> builds the group's shapes
GROUP_STATE = 0x0200BD8C         # ShieldModule vt +0x6C: (M, shape, on, group)
ACC = 0x28                       # fighter -> module accessor
KIND_AT = 4                      # fighter -> its kind
SHIELD = 0x72F4                  # accessor -> kind-2 ShieldModule
STATUS_MOD = 0x7264              # accessor -> StatusModule (+0x48 the status kind)
WORK = 0x726C                    # accessor -> WorkModule ([+8] categories, [1] = status work: +4 floats, +0x14 flags)
F_DAMAGE, F_MULT = 6, 7          # status floats 0x01000006 / 0x01000007

# the shapes (model units; see above). Joint 0's frame: x sideways, y up, z forward (his feet at 0)
CORE_Y1, CORE_Y2, CORE_Z, CORE_R = 5.0, 11.5, 4.0, 3.5
UPPER_LEN, UPPER_R = 5.99, 2.4
FORE_LEN, FORE_R = 9.4, 3.0
SHAPES = [
    dict(joint=0x0, p1=(0.0, CORE_Y1, CORE_Z), p2=(0.0, CORE_Y2, CORE_Z), radius=CORE_R),
    dict(joint=0xE, p1=(0.0, 0.0, 0.0), p2=(UPPER_LEN, 0.0, 0.0), radius=UPPER_R),
    dict(joint=0xF, p1=(0.0, 0.0, 0.0), p2=(FORE_LEN, 0.0, 0.0), radius=FORE_R),
]
SHAPE_TYPE = 2                   # a capsule
DESC_BYTES = (0, 0, 0, 1)        # group +0x28, +0x29, +0x2A, +0x2C (Marth's counter): +0x2A 0 = the attacker's shield
#                                  hitlag and pushback


def slo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def branch(src, dst):
    off = dst - src
    assert -0x2000000 <= off < 0x2000000 and off % 4 == 0, (hex(src), hex(dst))
    return (18 << 26) | (off & 0x3FFFFFC)


def call(fn):
    return 'lis r12, 0x%X\n ori r12, r12, 0x%X\n mtctr r12\n bctrl' % (fn >> 16, fn & 0xFFFF)


def build():
    """(words from CODE_AT, labels)"""
    p = dict(kind=KIND, kind_at=KIND_AT, acc=ACC, shield=SHIELD, st=STATUS_MOD, work=WORK, group=GROUP,
             status=STATUS, leap=LEAP, capture=CAPTURE, joint=THROWN_JOINT, ev=CATCH_EVENT,
             fcatch_hi=(1 << F_CATCH) >> 16, nshapes=len(SHAPES), setup_back=SETUP_HOOK + 4, s42_back=SLOT42_HOOK + 4,
             s43_back=SLOT43_HOOK + 4, fdmg=4 * F_DAMAGE, fmult=4 * F_MULT,
             init=call(GROUP_INIT), state=call(GROUP_STATE))
    a = Asm(CODE_AT)
    a.asm("""
setup:  lwz r12, %(kind_at)d(r4)        # (spec, fighter, ...)
        cmpwi r12, %(kind)d
        beq setup_gm
        mflr r0                         # the replaced instruction
        b 0x%(setup_back)08X
setup_gm:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        stw r30, 0x18(r1)
        stw r4, 0xC(r1)
        bl lm_setup                     # Little Mac's setup first (its group 1), back here
        stw r3, 0x8(r1)
        lwz r4, 0xC(r1)
        lwz r12, %(acc)d(r4)
        lwz r31, %(shield)d(r12)        # M: the kind-2 ShieldModule
        cmpwi r31, 0
        beq setup_done
        mr r3, r31                      # 0x0200C858(M, &desc, 2)
        lis r4, desc@ha
        addi r4, r4, desc@l
        li r5, %(group)d
        %(init)s
        li r30, 0
setup_off:
        mr r3, r31                      # 0x0200BD8C(M, shape, 0, 2): off
        mr r4, r30
        li r5, 0
        li r6, %(group)d
        %(state)s
        addi r30, r30, 1
        cmpwi r30, %(nshapes)d
        blt setup_off
setup_done:
        lwz r3, 0x8(r1)
        lwz r30, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr
lm_setup:
        mflr r0                         # Little Mac's first word; his prologue saves this LR
        b 0x%(setup_back)08X

slot42: lwz r12, %(kind_at)d(r4)        # (spec, fighter, message)
        cmpwi r12, %(kind)d
        bne s42_lm
        lwz r12, 0x14(r5)               # the shield group hit
        cmpwi r12, %(group)d
        bne s42_lm
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r29, 0x24(r1)
        lwz r12, %(acc)d(r4)
        lwz r11, %(work)d(r12)
        lwz r11, 8(r11)
        lwz r29, 4(r11)                 # status work
        mr r30, r5                      # message
        lis r12, one@ha
        lfs f0, one@l(r12)
        stfs f0, 0x10(r1)               # the multiplier without hit data
        lwz r31, 0x10(r5)               # the collision record
        lwz r3, 8(r5)                   # the attacker's AttackModule: vt +0x194(id, part) = hit data
        cmpwi r3, 0
        beq s42_store
        lwz r12, 0(r3)
        lwz r12, 0x194(r12)
        lbz r4, 0x26(r31)
        lbz r5, 0x29(r31)
        mtctr r12
        bctrl
        cmpwi r3, 0
        beq s42_store
        lfs f0, 0x34(r3)                # its hitlag multiplier
        stfs f0, 0x10(r1)
s42_store:
        lwz r11, 4(r29)                 # status floats
        lfs f0, 0xC(r30)
        stfs f0, %(fdmg)d(r11)          # 0x01000006 = the damage
        lfs f0, 0x10(r1)
        stfs f0, %(fmult)d(r11)         # 0x01000007 = the hitlag multiplier
        lwz r11, 0x14(r29)
        lwz r0, 0(r11)
        oris r0, r0, 1                  # 0x21000010 on
        stw r0, 0(r11)
        lmw r29, 0x24(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr
s42_lm: stwu r1, -0x40(r1)              # the replaced instruction
        b 0x%(s42_back)08X

slot43: lwz r12, %(kind_at)d(r4)        # (spec, fighter, message) -> 0: no shield damage / reaction
        cmpwi r12, %(kind)d
        bne s43_lm
        lwz r12, %(acc)d(r4)
        lwz r11, %(st)d(r12)
        lwz r11, 0x48(r11)
        cmpwi r11, %(status)d
        beq s43_st
        cmpwi r11, %(leap)d
        bne s43_lm
s43_st: lwz r11, %(work)d(r12)
        lwz r11, 8(r11)
        lwz r11, 4(r11)
        lwz r11, 0x14(r11)
        lwz r11, 0(r11)
        rlwinm. r11, r11, 0, 15, 15     # 0x21000010: a guard-point hit this frame
        beq s43_lm
        lbz r0, 8(r5)                   # the message's handled bit (Marth's)
        ori r0, r0, 1
        stb r0, 8(r5)
        li r3, 0
        blr
s43_lm: stwu r1, -0x70(r1)              # the replaced instruction
        b 0x%(s43_back)08X

slot38: lwz r12, %(kind_at)d(r4)        # (spec, fighter, event) -> 0 handled, 1 not (the stub's)
        cmpwi r12, %(kind)d
        bne s38_one
        lwz r12, 8(r5)                  # the event: 8, a capture asked
        cmpwi r12, %(ev)d
        bne s38_one
        lwz r12, 0x20(r5)               # the grab box's TargetStatus
        cmpwi r12, %(capture)d
        bne s38_one
        lwz r12, %(acc)d(r4)
        lwz r11, %(st)d(r12)
        lwz r11, 0x48(r11)
        cmpwi r11, %(status)d           # the punch
        bne s38_one
        lwz r11, %(work)d(r12)
        lwz r11, 8(r11)
        lwz r11, 4(r11)
        lwz r11, 0x14(r11)
        lwz r0, 0(r11)
        oris r0, r0, %(fcatch_hi)d      # 0x21000011 on: caught
        stw r0, 0(r11)
        li r0, %(joint)d                # held at his ThrowN
        stw r0, 0x1C(r5)
        li r0, 1                        # accepted: the victim goes to the TargetStatus
        stb r0, 0x18(r5)
        li r3, 0
        blr
s38_one:
        li r3, 1
        blr

""" % p)
    lines = ['one: .float 1.0', 'shapes:']
    for s in SHAPES:
        lines += ['.float %r' % float(v) for v in s['p1'] + s['p2'] + (s['radius'],)]
        lines.append('.word 0x%08X' % ((s['joint'] << 16) | (SHAPE_TYPE << 8)))
    a.asm('\n'.join(lines))
    a.asm('desc: .word 0x%08X\n.word %d\n.word 0x%08X' % (a.labels['shapes'], len(SHAPES),
                                                          int.from_bytes(bytes(DESC_BYTES), 'big')))
    words = a.words()
    assert CODE_AT + 4 * len(words) <= LIMIT, 'cave too long'
    return words, dict(a.labels)


def patches():
    """{address: word}: the magic, the cave and the four hooks"""
    words, labels = build()
    out = {CAVE: MAGIC}
    out.update({CODE_AT + 4 * i: w for i, w in enumerate(words)})
    for hook, label in ((SETUP_HOOK, 'setup'), (SLOT42_HOOK, 'slot42'), (SLOT43_HOOK, 'slot43'),
                        (SLOT38_HOOK, 'slot38')):
        out[hook] = branch(hook, labels[label])
    return out


def patched(w):
    try:
        m = w(CAVE)
    except KeyError:
        return False
    assert m != OLD_MAGIC, 'v14\'s guard cave (GMGP) is in this executable: build from the one before it (step 7)'
    return m == MAGIC


def words(w):
    """{address: (old, new)} (asserts the hooks' words and the free region)"""
    assert not patched(w), 'already applied'
    out = {}
    for a, x in sorted(patches().items()):
        try:
            o = w(a)
        except KeyError:            # past the text: the grown part reads zero
            o = 0
        if a in ORIGINAL:
            assert o == ORIGINAL[a], '0x%08X: 0x%08X, not Little Mac\'s (0x%08X)' % (a, o, ORIGINAL[a])
        elif CAVE <= a < LIMIT:
            assert o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
        out[a] = (o, x)
    return out


def grow_args(end):
    if XL is not None:
        return XL.grow_args(end)
    return ['textregion:0x%X' % (end - 0x02000000), 'grow:0x%08X' % end]


def args(w):
    """the rpx_patch.py arguments ([] when the executable has the cave)"""
    if patched(w):
        return []
    return grow_args(LIMIT) + ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of the GigaMac chain')
    p.add_argument('--out', help='write the arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    out = args(K.Image(a.rpx).w)
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    sys.stderr.write('gigamac guard point: %s\n' % ('%d words' % (len(out) - 2) if out else 'already applied'))


if __name__ == '__main__':
    main()
