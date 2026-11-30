"""(2.5) Stage motion: on the tool's stage clones, every collision bound to a part (an lvd collision with the rig flag
whose link, its subname, names a model folder of the stage) follows that part's animated bone each frame, the way the
game binds collision to a model joint.

What the game does (v288, read in its code):
- Loading a stage (setup_collision 0x03142CC8), a collision with the rig flag is filed in a link of the stage's link
  manager (stage +0x1C8; 0x03142BA4 -> 0x0315CF34 by its subname; the link's name at +4 (length) / +8, its joint index
  +0xA0 (the lvd entry's unk3, -1 = none), its ground list +0xEC (a vector: +4 begin, +8 end, the grounds' handles)),
  and its ground gets a pivot and a position at the entry's start (0x02D59F6C, 0x02D59E40): its vertices are kept as
  offsets from there (the lvd's relative points), so a position / rotation / scale set later places every vertex at
  position + R(rotation) x (scale x offset) (the manager's handle pass 0x02D4A758 -> 0x02D5CE2C, which copies current
  to previous first: the game's moving-ground carry takes whoever stands on it along).
- Following a model joint: the game's object 0x0312CD5C (its model +0x38, its ground list +0x34, its joint +0x70) reads
  the joint's world matrix (0x0330A380(model +0xF4, joint): the skeleton's matrices, +0x24, 0x30 bytes each, 3 x 4 row
  major), and moves the ground list with 0x0315F0A0(grounds, &(m03, m13), &(|column 0|, |column 1|), atan2(m10, m00)).
- The generic stage class every new slot runs (StageBaseCafe; StageBaseEnd for Omega, whose update 0x0264CEBC calls
  StageBaseCafe's) never does that for its links: its update 0x02D1CF9C calls the base update (0x031415C8: the models'
  animations) and moves no link, so a stage clone's bound collision stayed at its start while its model moved.

The patch: the generic update's call of the base update (0x02D1CFDC `bl 0x031415C8`, shape B: a call hook) calls
MOTION instead, which makes that call (its result returned as it was) and then, only when the stage's kind (stage +0)
is one of the tool's stage clones (0x80 .. 0x80 + 2 x stages - 1: normal and Omega forms; vanilla stages, which call
the same update, are left as they were), for each link of the link manager:
- with grounds (0x0315C7A4), whose name is a model of the stage (0x03141D2C(stage, name): the folder after the last
  '/' of the model's path), whose model has a skeleton instance (+0xF4) and whose joint (the link's +0xA0, the first
  joint when -1) is one of its joints (0x0330A300, the joint count),
- the ground list moved to the joint's world transform exactly as the game's own object does it (0x0330A380, sqrt
  0x04ADEAB8, atan2 0x04ADF57C, 0x0315F0A0).
The handle pass applies it in the same frame (the manager's update runs after the stage's), so the collision moves with
the model the frame its animation does. A collision whose link names no model of the stage (Battlefield's Omega
"Ring", collisions an editor didn't bind) is never touched; a bound collision's points are its bone's local space (the
editor writes them relative to the bone's rest place, a rest with no rotation and scale 1 being the vanilla stages').

Its words: the hook (0x02D1CFDC, checked to be the game's `bl 0x031415C8`) and MOTION in the 'stage motion' part of
the code space (exe.layout). No data, no state: nothing to reset between stages.
"""
from . import _paths  # noqa: F401
from ppcasm import Asm  # noqa: E402

HOOK = 0x02D1CFDC                # StageBaseCafe's update 0x02D1CF9C: bl 0x031415C8 (the base update)
BASE_UPDATE = 0x031415C8
HAS_GROUNDS = 0x0315C7A4         # (link) -> 1 when its ground list holds a ground
MODEL_BY_NAME = 0x03141D2C       # (stage, name) -> the model whose folder is name, or 0
JOINT_COUNT = 0x0330A300         # (skeleton) -> its joint count
JOINT_MATRIX = 0x0330A380        # (skeleton, joint) -> its world matrix (3 x 4 floats, row major)
SQRT = 0x04ADEAB8                # f1 = sqrt(f1)
ATAN2 = 0x04ADF57C               # f1 = atan2(f1, f2)
MOVE = 0x0315F0A0                # (ground list, &pos, &scale, f1 rotation): every ground's handle (0x02D59E40)
FIRST_KIND = 0x80                # the tool's stage kinds: 0x80 + 2i normal, 0x81 + 2i Omega
LINKS = 0x1C8                    # stage: the link manager (+4 / +8 its links)
L_NAME, L_JOINT, L_GROUNDS = 8, 0xA0, 0xEC
M_SKELETON = 0xF4
ORIGINAL = (HOOK, 'bl 0x%08X' % BASE_UPDATE)
SIZE = 0x400                     # the part's room in the code space (MOTION is about 0x130 bytes)


def one(addr, text):
    a = Asm(addr)
    a.asm(text)
    return a.words()[0]


def source(n_kinds):
    return '''
motion:                                 # bl from 0x02D1CFDC: r3 the stage, f1 the frame rate (for the base update)
        stwu r1, -0x60(r1)
        mflr r0
        stw r0, 0x64(r1)
        stmw r25, 0x3C(r1)
        mr r31, r3
        bl 0x%(base)08X
        stw r3, 0x38(r1)                # the base update's result: returned as it was
        lwz r12, 0(r31)                 # the stage's kind (not r0: addi reads it as 0)
        addi r12, r12, -0x%(first)X
        cmplwi r12, %(n)d
        bge m_done                      # not a stage clone of the tool: nothing more
        lwz r30, 0x%(links)X(r31)
        cmpwi r30, 0
        beq m_done
        lwz r29, 4(r30)                 # the links (a vector: +4 begin, +8 end)
m_loop: lwz r0, 8(r30)
        cmplw r29, r0
        bge m_done
        lwz r28, 0(r29)
        cmpwi r28, 0
        beq m_next
        mr r3, r28
        bl 0x%(has)08X
        cmpwi r3, 0
        beq m_next
        mr r3, r31
        addi r4, r28, %(lname)d
        bl 0x%(model)08X
        cmpwi r3, 0
        beq m_next
        lwz r27, 0x%(skel)X(r3)
        cmpwi r27, 0
        beq m_next
        lwz r26, 0x%(joint)X(r28)
        cmpwi r26, 0
        bge m_joint
        li r26, 0
m_joint: mr r3, r27
        bl 0x%(count)08X
        cmplw r26, r3
        bge m_next
        mr r3, r27
        mr r4, r26
        bl 0x%(matrix)08X
        mr r25, r3
        lfs f0, 0xC(r25)                # the position: the matrix's translation
        stfs f0, 0x10(r1)
        lfs f0, 0x1C(r25)
        stfs f0, 0x14(r1)
        lfs f0, 0(r25)                  # scale x: |column 0|
        fmuls f1, f0, f0
        lfs f0, 0x10(r25)
        fmadds f1, f0, f0, f1
        lfs f0, 0x20(r25)
        fmadds f1, f0, f0, f1
        bl 0x%(sqrt)08X
        stfs f1, 0x18(r1)
        lfs f0, 4(r25)                  # scale y: |column 1|
        fmuls f1, f0, f0
        lfs f0, 0x14(r25)
        fmadds f1, f0, f0, f1
        lfs f0, 0x24(r25)
        fmadds f1, f0, f0, f1
        bl 0x%(sqrt)08X
        stfs f1, 0x1C(r1)
        lfs f1, 0x10(r25)               # the rotation: atan2(m10, m00)
        lfs f2, 0(r25)
        bl 0x%(atan2)08X
        lwz r3, 0x%(grounds)X(r28)
        addi r4, r1, 0x10
        addi r5, r1, 0x18
        bl 0x%(move)08X
m_next: addi r29, r29, 4
        b m_loop
m_done: lwz r3, 0x38(r1)
        lmw r25, 0x3C(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        blr
''' % dict(base=BASE_UPDATE, first=FIRST_KIND, n=n_kinds, links=LINKS, has=HAS_GROUNDS, lname=L_NAME,
           model=MODEL_BY_NAME, skel=M_SKELETON, joint=L_JOINT, count=JOINT_COUNT, matrix=JOINT_MATRIX, sqrt=SQRT,
           atan2=ATAN2, grounds=L_GROUNDS, move=MOVE)


def check(read):
    """the hooked word is the game's"""
    a, t = ORIGINAL
    if read(a) != one(a, t):
        raise AssertionError('stage motion: 0x%08X is 0x%08X, expected 0x%08X (%s)' % (a, read(a), one(a, t), t))


def build(read, stages, cave, limit):
    """({address: word}, info) for the registry's stage clones (none: nothing); read(addr) -> the view's word"""
    if not stages:
        return {}, {'labels': {}}
    check(read)
    a = Asm(cave)
    a.asm(source(2 * len(stages)))
    cw = a.words()
    assert cave + 4 * len(cw) <= limit, 'stage motion part full (%d bytes)' % (4 * len(cw))
    words = {cave + 4 * i: w for i, w in enumerate(cw)}
    words[HOOK] = one(HOOK, 'bl 0x%08X' % a.labels['motion'])
    return words, {'labels': dict(a.labels), 'kinds': (FIRST_KIND, FIRST_KIND + 2 * len(stages))}


def size_for(reg):
    return SIZE if (reg or {}).get('stages') else 0
