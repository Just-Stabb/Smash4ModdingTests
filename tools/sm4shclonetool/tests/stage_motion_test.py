#!/usr/bin/env python3
"""(2.5) Stage motion (stage_motion.py) in unicorn, on the game's own code: the generic stage's update with the hook,
the link / model / skeleton lookups, the game's ground manager (its constructor, sizing, ground maker, handle pass) and
a fighter's own collision step (the moving-ground carry).

  python3 tools/sm4shclonetool/tests/stage_motion_test.py PATCHED.rpx

PATCHED: an executable the tool patched with at least one stage clone (run_all's build 3). Nothing of the game is
stubbed but the heap allocators, the ground manager's job object, the imports (OS mutex, memcpy, the maths library's
errno; in the file they point into the tool's code space, which the loader never lets them reach) and the base update
0x031415C8 (the models' animations: the test writes the joint's matrix in its place, as the animation would). The
stage, its link manager, its links, its models and their skeletons are made by hand with the layout the game's code
reads (stage_motion.py's docstring); the bound collision is a ground made by the game's ground maker and placed as the
stage load places a rigged lvd collision (pivot and position at its start: 0x02D59F6C, 0x02D59E40, the handle pass).

Checks:
- the load: the platform's line at start + its relative points (Kongo Jungle 64's moving platform's numbers);
- a collision line bound to an animated bone moves with it each frame (a circle like Kongo Jungle 64's, 40 frames:
  every frame's line = the joint's translation + the relative points), through the generic update 0x02D1CF9C itself;
  the base update called once a frame and its result returned;
- the joint's rotation and scale (30 degrees, 2 x 0.5): the line at T + R S p; another joint (link +0xA0 = 1) is
  followed when the collision names it; a joint the skeleton doesn't have: not moved;
- a fighter standing on it is carried: a GroundCollisionObject (the game's maker) lands on the platform, then rides it
  as it moves (each frame on the platform's line, moved by its move);
- a vanilla stage (kind 0x15, and kind 0x7F) is untouched: the same update moves nothing (0x0315F0A0 never runs) and
  returns the base update's result; a kind past the tool's stage clones likewise;
- a stage clone with no bound collision (links naming no model of the stage, a model without a skeleton instance, a
  link without grounds) is unaffected: nothing moved, the update as without the patch.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import stage_motion as SM  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402
from unicorn import Uc, UC_ARCH_PPC, UC_MODE_PPC32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE  # noqa: E402
from unicorn import ppc_const as P  # noqa: E402

FAILS = []
RET = 0x01000000
HEAP, STACK = 0x7E000000, 0x7FF00000
ALLOCS = ((0x03374530, 3), (0x03376098, 3), (0x036C9350, 4))     # the heap allocators (the size's register)
JOB = 0x033264FC                       # the ground manager's job object (its own paired-single maths: not run)
IMPORTS = (0x04B80698, 0x04B80A68, 0x04B80558,                  # OS mutex imports the ground code calls, and
           0x04B810E0)                                           # one the maths library calls on an edge (its errno:
                                                                 # 0 = low memory, mapped)
MEMCPY = 0x04B811C0                    # the memcpy import (the fighter's step copies its touch slots)
CTOR, SIZING, PASS = 0x02D47328, 0x02D48068, 0x02D4A758
MAKER, PIVOT, PLACE = 0x02D49F2C, 0x02D59F6C, 0x02D59E40
MGR_PTR = 0x102F7DB4
STAGE_UPDATE = 0x02D1CF9C              # StageBaseCafe's update (StageBaseEnd's calls it too)
MODELS, MODELS_GUARD = 0x10492EE8, 0x10492F18
GCO_NEW, GCO_RHOMBUS, GCO_STEP = 0x02D60E90, 0x02D644A8, 0x02D62E84
PASSABLE = 0x2000
START = (-12.2, 46.23699)              # Kongo Jungle 64's dyr_MovePlate_01: its start, its two points
REL = ((-11.319859, 1.493908), (11.31986, 1.493908))


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def Rg(n):
    return getattr(P, 'UC_PPC_REG_%d' % n)


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def d2f(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


class M:
    """the patched executable in unicorn, with the ground manager's environment"""

    def __init__(self, path):
        x = Rpx(path)
        self.mu = mu = Uc(UC_ARCH_PPC, UC_MODE_PPC32 | UC_MODE_BIG_ENDIAN)
        spans = [[a & ~0xFFF, (a + len(b) + 0xFFF) & ~0xFFF, a, b] for a, b in x.memory().items()]
        for s in x.secs:
            if s[1] == 8 and s[3]:
                spans.append([s[3] & ~0xFFF, (s[3] + s[5] + 0xFFF) & ~0xFFF, None, None])
        spans.sort()
        merged = []
        for lo, hi, _a, _b in spans:
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        for lo, hi in merged:
            mu.mem_map(lo, hi - lo)
        for _l, _h, a, b in spans:
            if b:
                mu.mem_write(a, b)
        mu.mem_map(RET, 0x1000)
        mu.mem_map(HEAP, 0x2000000)
        try:
            mu.mem_map(0, 0x10000)                       # low memory reads 0 (the manager's init reads [0] once)
        except Exception:
            pass
        mu.reg_write(P.UC_PPC_REG_MSR, mu.reg_read(P.UC_PPC_REG_MSR) | 0x2000)      # floating point on
        self.heap = HEAP
        self.calls = {}
        self.nop_merges()
        for a, reg in ALLOCS:
            self.stub(a, lambda reg=reg: self.alloc((self.r(reg) + 0x1F) & ~0x1F))
        nop = self.code('li r3, 0\nblr')
        vt = self.alloc(0x200)
        for o in range(0, 0x200, 4):
            self.setw(vt + o, nop)
        job = self.alloc(0x100)
        self.setw(job, vt)
        self.stub(JOB, lambda: job)
        for a in IMPORTS:
            self.stub(a, lambda: 0, import_=True)

        def memcpy():
            self.mu.mem_write(self.r(3), bytes(self.mu.mem_read(self.r(4), self.r(5))))
            return self.r(3)
        self.stub(MEMCPY, memcpy, import_=True)
        self.base_result = 0x5EED0001
        self.stub(SM.BASE_UPDATE, lambda: self.base_result, count='base')
        mu.hook_add(UC_HOOK_CODE, lambda uc, a, s, u: self.count('move'), begin=SM.MOVE, end=SM.MOVE)

    # ---- memory and calls
    def r(self, n):
        return self.mu.reg_read(Rg(n))

    def w(self, a):
        return struct.unpack('>I', bytes(self.mu.mem_read(a, 4)))[0]

    def setw(self, a, v):
        self.mu.mem_write(a, struct.pack('>I', v & 0xFFFFFFFF))

    def fl(self, a):
        return struct.unpack('>f', bytes(self.mu.mem_read(a, 4)))[0]

    def setf(self, a, v):
        self.mu.mem_write(a, struct.pack('>f', v))

    def alloc(self, n, fill=b'\0'):
        a = self.heap
        self.heap += (n + 0x3F) & ~0x1F
        self.mu.mem_write(a, fill * n)
        return a

    def code(self, text):
        from ppcasm import Asm
        a = self.alloc(0x40)
        asm = Asm(a)
        asm.asm(text)
        for i, wd in enumerate(asm.words()):
            self.setw(a + 4 * i, wd)
        return a

    def count(self, k):
        self.calls[k] = self.calls.get(k, 0) + 1

    def stub(self, addr, fn, count=None, import_=False):
        """fn's result in r3, back to the caller. import_: an import's address, which the game's code calls with a
        relative bl (in the file it points past the game's code, where the loader would put the import): where the code
        was moved (a console's addresses) the call lands moved by as much, and the page can be unmapped (the cave moved
        away from the tool's code space): hooked there, a page mapped for it"""
        raw = getattr(self.mu, '_uc', self.mu)
        mv = getattr(self.mu, '_mv', None)
        real = addr + ((mv.to(0x02000000) - 0x02000000) if (import_ and mv is not None) else 0) & 0xFFFFFFFF
        if import_:
            try:
                raw.mem_map(real & ~0xFFF, 0x1000)
            except Exception:
                pass

        def cb(uc, a, size, ud):
            if count:
                self.count(count)
            v = fn()
            if v is not None:
                self.mu.reg_write(Rg(3), v & 0xFFFFFFFF)
            self.mu.reg_write(P.UC_PPC_REG_PC, self.mu.reg_read(P.UC_PPC_REG_LR))
        if import_:
            raw.hook_add(UC_HOOK_CODE, cb, None, real, real)
        else:
            self.mu.hook_add(UC_HOOK_CODE, cb, None, addr, addr)

    def nop_merges(self):
        """the game's paired-single self-merges (ps_merge10 fX, fX, fX: prologue / epilogue saves of f14-f31's second
        halves; unicorn has no paired singles) nopped in the emulator's copy of the code"""
        import numpy as np
        lo, hi = 0x02000000, X.VANILLA_TEXT_END & ~3
        w = np.frombuffer(bytes(self.mu.mem_read(lo, hi - lo)), dtype='>u4')
        d, a, b = (w >> 21) & 31, (w >> 16) & 31, (w >> 11) & 31
        m = ((w >> 26) == 4) & (((w >> 1) & 0x3FF) == 592) & (d == a) & (a == b)
        for i in np.nonzero(m)[0]:
            self.mu.mem_write(lo + 4 * int(i), b'\x60\x00\x00\x00')

    def call(self, fn, *args, f=None, stack_args=(), count=5000000):
        for i, v in enumerate(args):
            self.mu.reg_write(Rg(3 + i), v & 0xFFFFFFFF)
        raw = getattr(self.mu, '_uc', self.mu)          # (a float register's 64 bits as they are: no address in them)
        for i, v in enumerate(f or ()):
            raw.reg_write(getattr(P, 'UC_PPC_REG_FPR%d' % (1 + i)), f2d(v))
        self.mu.reg_write(Rg(1), STACK)
        for i, v in enumerate(stack_args):
            self.setw(STACK + 8 + 4 * i, v)
        self.mu.reg_write(P.UC_PPC_REG_LR, RET)
        self.mu.emu_start(fn, RET, count=count)
        return self.r(3)

    # ---- the ground manager
    def manager(self):
        mgr = self.alloc(0x208)
        self.call(CTOR, mgr)
        self.setw(MGR_PTR, mgr)
        for off, v in ((0, 1), (0xC, 10), (0x28, 40), (0x40, 50), (0x94, 4), (0x78, 10), (0x30, 0), (0x34, 0),
                       (0x38, 0)):
            self.setw(mgr + off, v)
        self.call(SIZING, mgr)
        self.mgr = mgr
        return mgr

    def ground(self, rel, start, attr=PASSABLE):
        """a rigged lvd collision as the stage load makes it: the maker with its relative points, then the pivot and
        the position at its start, applied by the handle pass"""
        n = len(rel)
        verts = self.alloc(8 * n)
        for i, (x, y) in enumerate(rel):
            self.setf(verts + 8 * i, x)
            self.setf(verts + 8 * i + 4, y)
        normals, attrs, mats, pos2 = self.alloc(8 * n), self.alloc(4 * n), self.alloc(4 * n), self.alloc(8)
        for i in range(n - 1):
            dx, dy = rel[i + 1][0] - rel[i][0], rel[i + 1][1] - rel[i][1]
            ln = math.hypot(dx, dy)
            self.setf(normals + 8 * i, -dy / ln)
            self.setf(normals + 8 * i + 4, dx / ln)
            self.setw(attrs + 4 * i, attr)
        h = self.call(MAKER, self.mgr, 0xFFFFFFFF, verts, n, normals, pos2, attrs, mats, stack_args=(0,))
        st = self.alloc(8)
        self.setf(st, start[0])
        self.setf(st + 4, start[1])
        self.call(PIVOT, h, st)
        self.call(PLACE, h, st, f=(0.0, 1.0, 1.0))
        self.call(PASS, self.mgr)
        # the ground's "just turned on" flags (+0x77, +0x78: a move then teleports, no carry), which the next frame's
        # object pass (0x02D4996C) and manager update (0x02D48510) clear, as they do for every ground once on
        g = self.w(h)
        self.mu.mem_write(g + 0x77, b'\0\0')
        return h

    def line(self, h):
        """the ground's vertices (current)"""
        g = self.w(h)
        out, v = [], self.w(g + 0x3C)
        for _ in range(self.w(g + 0x34)):
            out.append((self.fl(v + 8), self.fl(v + 0xC)))
            v = self.w(v + 4)
        return out

    def first_line(self, h):
        return self.w(self.w(h) + 0x40)

    # ---- the stage's objects, laid out as the game's code reads them
    def vector(self, items):
        v = self.alloc(0x10 + 4 * len(items))
        arr = v + 0x10
        for i, it in enumerate(items):
            self.setw(arr + 4 * i, it)
        self.setw(v + 4, arr)
        self.setw(v + 8, arr + 4 * len(items))
        self.setw(v + 0xC, arr + 4 * len(items))
        return v

    def link(self, name, handles, joint=-1):
        ln = self.alloc(0x190)
        nm = name.encode()
        self.setw(ln + 4, len(nm))
        self.mu.mem_write(ln + SM.L_NAME, nm + b'\0')
        self.setw(ln + SM.L_JOINT, joint)
        self.setw(ln + SM.L_GROUNDS, self.vector(handles))
        return ln

    def skeleton(self, n_joints):
        sk = self.alloc(0x40)
        res, vt = self.alloc(0x10), self.alloc(0x100)
        self.setw(sk + 0xC, res)
        self.setw(res, vt)
        self.setw(vt + 0x94, self.code('li r3, %d\nblr' % n_joints))
        mats = self.alloc(0x30 * n_joints)
        self.setw(sk + 0x24, mats)
        for j in range(n_joints):
            self.joint(sk, j, (0.0, 0.0))
        return sk

    def joint(self, sk, j, t, rot=0.0, sx=1.0, sy=1.0):
        """joint j's world matrix: translation t, rotation rot (radians, about z), scale sx, sy (3 x 4, row major)"""
        m = self.w(sk + 0x24) + 0x30 * j
        c, s = math.cos(rot), math.sin(rot)
        rows = ((c * sx, -s * sy, 0.0, t[0]), (s * sx, c * sy, 0.0, t[1]), (0.0, 0.0, 1.0, 0.0))
        self.mu.mem_write(m, b''.join(struct.pack('>4f', *r) for r in rows))

    def model(self, folder, skeleton):
        md = self.alloc(0x200)
        self.mu.mem_write(md + 8, ('model/%s' % folder).encode() + b'\0')
        self.setw(md + SM.M_SKELETON, skeleton)
        return md

    def models(self, models):
        self.setw(MODELS_GUARD, 1)
        v = self.vector(models)
        self.setw(MODELS + 4, self.w(v + 4))
        self.setw(MODELS + 8, self.w(v + 8))
        self.setw(MODELS + 0xC, self.w(v + 0xC))

    def stage(self, kind, links):
        st = self.alloc(0x1200)
        self.setw(st, kind)
        self.setw(st + SM.LINKS, self.vector(links))
        return st

    def frame(self, st):
        """the stage's update (its hook: the cave), then the ground manager's handle pass (the manager's update runs
        after the stage's each frame); the update's result"""
        r = self.call(STAGE_UPDATE, st, f=(1.0,))
        self.call(PASS, self.mgr)
        return r


def near(a, b, tol=2e-3):
    return all(abs(p - q) <= tol for p, q in zip(a, b))


def placed(t, rot=0.0, sx=1.0, sy=1.0, rel=REL):
    c, s = math.cos(rot), math.sin(rot)
    return [(t[0] + c * sx * x - s * sy * y, t[1] + s * sx * x + c * sy * y) for x, y in rel]


def main():
    patched = sys.argv[1]
    base, rec = X.find_marker(Rpx(patched))
    reg = rec['registry']
    n = len(reg['stages'])
    check('the registry has stage clones (%d): their kinds 0x80-0x%X' % (n, 0x80 + 2 * n - 1), n > 0)
    m = M(patched)
    first = SM.FIRST_KIND
    hook = m.w(SM.HOOK)
    check('the hook: 0x02D1CFDC is a branch into the patch (was bl 0x031415C8; a bl into the cave, or a ba to '
          'FunctionPatcher\'s jump stub on the Aroma plugin)', (hook >> 26, hook != 0x484245ED), (18, True))
    m.manager()
    h = m.ground(REL, START)
    flat = [(round(x, 3), round(y, 3)) for x, y in m.line(h)]
    check('load: the bound platform where the game puts a rigged lvd collision (start + its relative points)',
          near(sum(m.line(h), ()), sum(placed(START), ())), True)
    print('   (its points %s)' % flat)
    sk = m.skeleton(2)
    plate = m.model('dyr_MovePlate_01', sk)
    other = m.model('stc_BattleStage_set', 0)
    m.models([other, plate])
    lk = m.link('dyr_MovePlate_01', [h])
    st = m.stage(first, [lk])

    # ---- a line bound to an animated bone moves with it each frame (Kongo Jungle 64's circle)
    path, bad, bases = [], [], m.calls.get('base', 0)
    for k in range(40):
        a = 2 * math.pi * k / 40
        t = (START[0] + 12.0 * math.sin(a), START[1] - 13.0 + 13.0 * math.cos(a))
        m.joint(sk, 0, t)
        m.base_result = 0x5EED0000 + k
        r = m.frame(st)
        got = m.line(h)
        if r != 0x5EED0000 + k or not near(sum(got, ()), sum(placed(t), ())):
            bad.append((k, r, got, placed(t)))
        path.append(got[0])
    check('bound line: on the joint\'s place every frame (40 frames of a circle through the generic update '
          '0x02D1CF9C, the base update\'s result returned)', bad[:2], [])
    check('bound line: the base update called once a frame', m.calls.get('base', 0) - bases, 40)
    check('bound line: it really moved (x %.1f .. %.1f, y %.1f .. %.1f)' % (
        min(p[0] for p in path), max(p[0] for p in path), min(p[1] for p in path), max(p[1] for p in path)),
        max(p[1] for p in path) - min(p[1] for p in path) > 20, True)

    # ---- rotation and scale; another joint; a joint the skeleton doesn't have
    m.joint(sk, 0, (5.0, 60.0), math.radians(30), 2.0, 0.5)
    m.frame(st)
    check('rotation 30 degrees, scale 2 x 0.5: the line at T + R S p (the game\'s atan2 / sqrt, the handle pass)',
          near(sum(m.line(h), ()), sum(placed((5.0, 60.0), math.radians(30), 2.0, 0.5), ())), True)
    m.joint(sk, 0, (5.0, 60.0))
    m.joint(sk, 1, (-30.0, 20.0), math.radians(-90))
    m.setw(lk + SM.L_JOINT, 1)
    m.frame(st)
    check('the link\'s joint (+0xA0 = 1): the second joint followed', near(sum(m.line(h), ()), sum(
        placed((-30.0, 20.0), math.radians(-90)), ())), True)
    before, moves = m.line(h), m.calls.get('move', 0)
    m.setw(lk + SM.L_JOINT, 2)
    m.joint(sk, 1, (0.0, 0.0))
    m.frame(st)
    check('a joint the skeleton doesn\'t have (+0xA0 = 2 of 2): not moved', (m.line(h) == before,
                                                                             m.calls.get('move', 0) - moves), (True, 0))
    m.setw(lk + SM.L_JOINT, 0xFFFFFFFF)

    # ---- a fighter standing on it is carried
    m.joint(sk, 0, (0.0, 40.0))
    m.frame(st)
    rh = m.alloc(0x20)
    for i, v in enumerate((0.0, 12.0, 0.0, 0.0, -3.0, 6.0, 3.0, 6.0)):
        m.setf(rh + 4 * i, v)
    gco = m.call(GCO_NEW, 0, 0)
    m.call(GCO_RHOMBUS, gco, rh)
    m.setw(gco + 0x144, 1)
    m.setw(gco + 0x244, 0xFFFFFFFF)                      # every layer
    m.setw(gco + 0x238, 2)                               # airborne
    m.setw(gco + 0x248, m.w(gco + 0x248) & ~1)           # lands on drop-through lines
    m.setf(gco + 0x1D0, 2.0)
    m.setf(gco + 0x1D4, 50.0)
    pos = [2.0, 50.0]

    def step(dx=0.0, dy=0.0):
        m.setf(gco + 0x1E0, pos[0] + dx)
        m.setf(gco + 0x1E4, pos[1] + dy)
        m.mu.mem_write(gco + 0x2B6, b'\1')
        m.call(GCO_STEP, gco, m.mgr)
        pos[0], pos[1] = m.fl(gco + 0x1D0), m.fl(gco + 0x1D4)

    for _ in range(30):
        step(0.0, -2.0)
        if m.w(gco + 0x30):
            break
    line = m.first_line(h)
    top = 40.0 + REL[0][1]
    check('fighter: lands on the bound platform (contact line = its line, grounded, y on it)',
          (m.w(gco + 0x30) == line, m.w(gco + 0x238), round(pos[1] - top, 1)), (True, 1, 0.0))
    ride = []
    for k in range(1, 21):
        t = (0.5 * k, 40.0 + 0.4 * k)
        m.joint(sk, 0, t)
        x0 = pos[0]
        m.frame(st)
        step()
        ride.append((m.w(gco + 0x30) == line, round(pos[0] - x0, 2), round(pos[1] - (t[1] + REL[0][1]), 1)))
    check('fighter: carried by it as it moves (20 frames of +0.5 x, +0.4 y: on its line, moved with it, on its top)',
          set(ride), {(True, 0.5, 0.0)})

    # ---- a vanilla stage is untouched (and kinds past the tool's)
    for kind in (0x15, 0x7F, first + 2 * n):
        vs = m.stage(kind, [lk])
        m.joint(sk, 0, (-50.0, 10.0))
        before, moves, bases = m.line(h), m.calls.get('move', 0), m.calls.get('base', 0)
        m.base_result = 0x0BA5E000 + kind
        r = m.frame(vs)
        check('kind 0x%X (%s): the update moves nothing, calls the base update once and returns its result' % (
            kind, 'not a stage clone' if kind < first else 'past the tool\'s stage clones'),
            (m.line(h) == before, m.calls.get('move', 0) - moves, m.calls.get('base', 0) - bases, r),
            (True, 0, 1, 0x0BA5E000 + kind))

    # ---- a stage clone with no bound collision is unaffected
    h2 = m.ground(REL, (100.0, 20.0), attr=0)
    sk2 = m.skeleton(1)
    m.joint(sk2, 0, (130.0, 25.0))
    still = m.model('dyr_Still', 0)                                  # a model without a skeleton instance
    m.models([other, plate, still, m.model('dyr_Bird', sk2)])
    cases = (('a link naming no model of the stage', [m.link('00_Floor01', [h2])]),
             ('a link naming a model without a skeleton instance', [m.link('dyr_Still', [h2])]),
             ('a link without grounds (its model animated)', [m.link('dyr_Bird', [])]),
             ('no links', []))
    for what, links in cases:
        cs = m.stage(first + 1, links)
        before, moves = m.line(h2), m.calls.get('move', 0)
        m.base_result = 0x0C0FFEE0
        r = m.frame(cs)
        check('stage clone (Omega kind 0x%X), %s: unaffected (nothing moved, the base update\'s result)' % (
            first + 1, what), (m.line(h2) == before, m.calls.get('move', 0) - moves, r), (True, 0, 0x0C0FFEE0))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
