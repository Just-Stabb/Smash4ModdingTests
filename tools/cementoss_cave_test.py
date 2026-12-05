#!/usr/bin/env python3
"""Runs tools/cementoss_cave.py's cave in unicorn, on the game's own ground manager code (docs/runtime-collision.md's
test plan), in a patched executable.

  python3 tools/cementoss_cave_test.py BASE.rpx PATCHED.rpx [ALSO_ARGS.txt]

ALSO_ARGS: other rpx_patch.py arguments built into PATCHED (Cementoss v2's weapon kinds: weapon_expand_append.py's):
their words must be in PATCHED too and are not counted as differences.

BASE: the executable the cave was built on (exe_v46z_gkb21_cem2); PATCHED: BASE + tools/cementoss_cave.py's arguments.
Nothing of the ground manager is stubbed but the heap allocator (0x03374530: a bump allocator here) and the OS mutex
imports; the variables go through the acmd_ext cave's user_entry (the hv_var chain: Line_Test's IDs still Line_Test's).

Checks:
- words: every replaced word was the game's (or the chained branch), nothing else differs but the cave and the grown
  text; the pools' slack immediates (+48 grounds / handles, +240 lines / vertices on both paths); the damage panel's
  update chain (tools/exe_layout.py): Mewtwo's hook (when PATCHED has his cave laid over: the builder's default) ->
  cem_panel_hook -> Greninja's -> the trait badge -> the game's; the builder run again over PATCHED (--over its own
  args) and Mewtwo's run again: the same words (his hook once);
- a real manager: the game's constructor (0x02D47328) and the computed-path sizing (0x02D48068 -> init 0x02D47B28,
  through our init hook): the caps (stage totals + the game's slack + our reserve);
- create (CEM_OP 1): the game's ground maker (0x02D49F2C): 1 ground, 1 handle, 5 vertices, 4 lines used; the lines'
  attributes / normals (Mario Maker's block); the ray test (0x02D4CD68, the game's line query) meets its top from above
  and its side from the left, nothing past it;
- grow: the vertices moved to the new box (current = the new box, previous = the old one: what carries riders), the
  lines' lengths recomputed, the ray meets the new top; read back (CEM_Y1 = the top);
- the passable platform (CEM_OP 2): one line, attribute 0x2000 (drop-through), the ray test with passable lines left
  out (0x02D4E724, mask 0x102000: the game's ground checks) does not meet it;
- remove (CEM_OP 0): the ground off at once, freed by the manager's update (0x02D48510, through our frame hook): every
  pool counter back where it started; the entry free;
- the full pool: with the manager's room used up (a margin left), CEM_OP 1 reads 3 (refused) and nothing is made;
  CEM_FREE counts down to 0; the cap CEM_MAX;
- the safety pass: a fighter beside a growing right side stops it (held, the side at his feet - 4); one on top lets
  the top rise (he rides); a fighter inside is put on the top; a box that would be made in a fighter waits;
- the stale sweep: an entry not touched for 21 frames is removed (the manager's update then frees it);
- the reset per stage: the manager's init clears the table (a new stage: the old handles never touched);
- HUD: the words per WorkModule, the sweep frame map, cem_panel on a fake panel (a Cementoss slot shown, clips sent
  to the frames, a Mario slot untouched).
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cementoss_cave as C  # noqa: E402
import exe_layout as R  # noqa: E402
import kind_expand as K  # noqa: E402
import mewtwo_cave as M  # noqa: E402
import line_test_cave as LT  # noqa: E402
from kind_expand_test import Emu, REGS  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_MSR, UC_PPC_REG_FPR1  # noqa: E402

fails = 0
checks = 0
ALLOC = 0x03374530                 # the heap allocator (size, align) under 0x03374A1C / 0x03374578
ALLOC2 = 0x03376098                # operator new (size) (the vectors' reserve)
ALLOC3 = 0x036C9350                # (heap, size, align) (the init's 0x58-byte object, 0x033264FC)
JOB = 0x033264FC                   # the manager's job object (its own paired-single maths: not run)
FREES = ()                         # (frees: none needed so far)
MUTEX = (0x04B80698, 0x04B80A68, 0x04B80558)
CTOR = 0x02D47328
SIZING = 0x02D48068
UPDATE = 0x02D48510
RAY = 0x02D4CD68                   # (mgr, out, area mask, from, to) -> line
RAY_SOLID = 0x02D4E724             # (mgr, out, area mask, from, to, mask) -> line (0x102000: passable left out)
MGR_PTR = 0x102F7DB4
VAR = {n: 0x0F000000 + i for i, n, _d in C.VARS}


def flat(v):
    """nested tuples / lists of numbers as one flat list (v3.3.6: tolerances over points)"""
    if isinstance(v, (list, tuple)):
        return [x for i in v for x in flat(i)]
    return [v]


def check(what, got, want, tol=None):
    global fails, checks
    checks += 1
    if tol is not None:
        got_, want_ = flat(got), flat(want)
        ok = len(got_) == len(want_) and all(a == b if isinstance(a, str) or isinstance(b, str) else abs(a - b) <= tol
                                             for a, b in zip(got_, want_))
    else:
        ok = got == want
    if not ok:
        fails += 1
    print('%s %s: %r%s' % ('ok  ' if ok else 'FAIL', what, got, '' if ok else ' (want %r)' % (want,)))


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def d2f(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


class Run(Emu):
    def __init__(self, path):
        super().__init__(path)
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
        self.stub(ALLOC, lambda e: e.alloc((e.r(3) + 0x1F) & ~0x1F, b'\0'))
        self.stub(ALLOC2, lambda e: e.alloc((e.r(3) + 0x1F) & ~0x1F, b'\0'))
        self.stub(ALLOC3, lambda e: e.alloc((e.r(4) + 0x1F) & ~0x1F, b'\0'))
        # the manager's job object (0x033264FC, kept at +0x1F4: its vtable +0x14 / +0x60's +4 are called by the init):
        # a fake whose methods all return 0
        nop = self.alloc(0x10, b'\0')
        self.mu.mem_write(nop, struct.pack('>2I', 0x38600000, 0x4E800020))
        vt = self.alloc(0x200, b'\0')
        for o in range(0, 0x200, 4):
            self.setw(vt + o, nop)
        job = self.alloc(0x100, b'\0')
        self.setw(job, vt)
        self.stub(JOB, lambda e: job)
        for a in FREES:
            self.stub(a, lambda e: 0)
        for m in MUTEX:
            try:
                self.stub(m, lambda e: 0)
            except Exception:
                pass
        self.nop_merges()
        try:
            self.mu.mem_map(0, 0x10000)                  # low memory reads 0 (the init's node pop reads [0] once)
        except Exception:
            pass
        self.setw(0x102F7020, self.alloc(0x2000, b'\0'))   # the stage manager ([+0] 0: not Stage Builder's flag)
        self.fighters = []
        tab = self.alloc(0x20, b'\0')
        self.ents = self.alloc(0x76B0 * 8, b'\0')
        self.setw(tab, self.ents)
        self.setw(tab + 8, 8)
        holder = self.alloc(0x10, b'\0')
        self.setw(holder, tab)
        self.setw(C_FIGHTERS, holder)

    def call(self, fn, *args, until=None, count=2000000):
        import collections
        from unicorn import UC_HOOK_CODE
        from unicorn.ppc_const import UC_PPC_REG_PC
        last = collections.deque(maxlen=24)
        h = self.mu.hook_add(UC_HOOK_CODE, lambda mu, a, sz, u: last.append(a))
        try:
            if until is None:
                return Emu.call(self, fn, *args, count=count)
            return Emu.call(self, fn, *args, until=until, count=count)
        except Exception:
            print('!! 0x%08X stopped at 0x%08X after %s' % (fn, self.mu.reg_read(UC_PPC_REG_PC),
                                                         ' '.join('%X' % a for a in last)))
            print('   r3-r12 %s' % ' '.join('%X' % self.r(i) for i in range(3, 13)))
            raise
        finally:
            self.mu.hook_del(h)

    def nop_merges(self):
        """the game's paired-single self-merges (ps_merge10 fX, fX, fX: the prologues' / epilogues' saves of f14-f31's
        second halves, the only paired-single words in the ground code; unicorn has no paired singles) nopped in the
        emulator's copy of the code"""
        import numpy as np
        lo, hi = 0x02000000, 0x04B78000
        w = np.frombuffer(bytes(self.mu.mem_read(lo, hi - lo)), dtype='>u4')
        d, a, b = (w >> 21) & 31, (w >> 16) & 31, (w >> 11) & 31
        m = ((w >> 26) == 4) & (((w >> 1) & 0x3FF) == 592) & (d == a) & (a == b)
        for i in np.nonzero(m)[0]:
            self.mu.mem_write(lo + 4 * int(i), b'\x60\x00\x00\x00')

    def fcall(self, fn, *args, f=None):
        if f is not None:
            self.mu.reg_write(UC_PPC_REG_FPR1, f2d(f))
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
        r = self.call(fn, *args, count=2000000)
        return r, d2f(self.mu.reg_read(UC_PPC_REG_FPR1))

    def fl(self, a):
        return struct.unpack('>f', bytes(self.mu.mem_read(a, 4)))[0]

    def setf(self, a, v):
        self.mu.mem_write(a, struct.pack('>f', v))

    def fighter(self, slot, x, y, live=4):
        ent = self.ents + 0x76B0 * slot
        acc = self.alloc(0x100, b'\0')
        pm = self.alloc(0x100, b'\0')
        self.setw(ent + 0xC, acc)
        self.setw(acc + 0x18, pm)
        self.mu.mem_write(ent + 0x1E, bytes([live]))
        self.setf(pm + 0x10, x)
        self.setf(pm + 0x14, y)
        return pm


C_FIGHTERS = 0x1035184C


def find_user_entry(img):
    sig = (0x9421FFC0, 0x7C0802A6, 0x90010044, 0xBF61001C, 0xD0210018, 0x7C7F1B78)
    for a in range(0x04B90000, 0x04BA0000, 4):
        if all(img.w(a + 4 * i) == w for i, w in enumerate(sig)):
            return a
    raise SystemExit('user_entry not found')


def chain_checks(pimg, words, syms, mewtwo):
    """the damage panel's update chain (tools/exe_layout.py): Mewtwo's hook (when laid over) -> cem_panel_hook ->
    Greninja's -> the trait badge -> the game's; this builder run again over PATCHED (--over its own args) and Mewtwo's
    builder run again over it give the same words: his hook stays in the chain, once"""
    chain = R.panel_chain(pimg)
    check('panel chain: %s' % ' -> '.join(n for n, _a in chain), [n for n, _a in chain],
          (['mewtwo'] if mewtwo else []) + ['cementoss', 'greninja', 'trait_badge', 'game'])
    check('panel chain: the Cementoss hook in it is cem_panel_hook', [a for n, a in chain if n == 'cementoss'],
          [syms['cem_panel_hook']])
    if not mewtwo:
        return
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        prev = os.path.join(td, 'args.txt')
        open(prev, 'w').write(' '.join(C.args(None, words, True)))
        again, _info = C.build_all(pimg, prev, True)
    check('rebuilt over PATCHED (--over its own args): the same words, Mewtwo\'s hook once',
          (again == words, sorted(a for a, w in again.items() if pimg.w(a) != w)[:4]), (True, []))
    mw, mwinfo = M.build(pimg)
    check('Mewtwo\'s cave laid over again: no word changes (it chains cem_panel_hook)',
          ({a: w for a, w in mw.items() if pimg.w(a) != w}, mwinfo['prev'], mwinfo['again']),
          ({}, syms['cem_panel_hook'], True))


def main():
    over = None
    if '--over' in sys.argv:                # v3.1: BASE already has the cave (cem8), PREV its args: seen as before it
        i = sys.argv.index('--over')
        over = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    base, patched = sys.argv[1], sys.argv[2]
    pimg = K.Image(patched)
    mewtwo = M.find(pimg) is not None              # built with Mewtwo's cave laid over (the builder's default from cem16 on)
    words, info = C.build_all(base, over, mewtwo)  # (BASE read without Mewtwo's cave, and with --over without this one)
    bimg = info['view']
    syms = info['syms']
    # ---- words
    also = {}
    if len(sys.argv) > 3:
        for t in open(sys.argv[3]).read().split():
            if '=' in t and not t.startswith(('grow', 'textregion')):
                a_, w_ = t.split('=')
                also[int(a_, 16)] = int(w_, 16)
    check('words: the other arguments\' words are in PATCHED (%d)' % len(also),
          sum(1 for a, w in also.items() if pimg.w(a) != w), 0)
    bad = [a for a, w in words.items() if pimg.w(a) != w]
    check('words: every word of the cave and its hooks is in PATCHED%s' % (' (and Mewtwo\'s cave laid over)' if mewtwo
                                                                             else ''), len(bad), 0)
    chain_checks(pimg, words, syms, mewtwo)
    hv = info['hv']
    check('hook: hvv_zero was a b (Line_Test\'s lt_var) and chains there', LT.bdecode(hv['hvv_zero'],
          bimg.w(hv['hvv_zero'])) == info['var_prev'], True)
    check('hook: 0x02FF4F18 was the game\'s bl 0x02D48510', bimg.w(C.FRAME_SITE), C.bl(C.FRAME_SITE, C.MGR_UPDATE))
    check('hook: 0x02D47B28 was the game\'s stwu r1, -0x40(r1)', bimg.w(C.INIT_SITE), 0x9421FFC0)
    check('hook: 0x02C0F2E4 was the game\'s b 0x02C1118C (the hit log search), now b cem_log_hook (v3.3.2)',
          (bimg.w(C.LOG_SITE), pimg.w(C.LOG_SITE)), (C.bl(C.LOG_SITE, C.LOG_SEARCH, link=False),
                                                     C.bl(C.LOG_SITE, syms['cem_log_hook'], link=False)))
    for a, w, what, n in C.SLACK:
        check('slack: %s + %d' % (what, n), (bimg.w(a), pimg.w(a) & 0xFFFF), (w, (w & 0xFFFF) + n))
    mt = info['mtable']
    check('motions: kind 0x48\'s table slots get his animations (%d), Mario\'s before' % len(C.MOTIONS),
          [(pimg.w(mt + 8 * k) == C.anim_hash(n), bimg.w(mt + 8 * k) == C.anim_hash(o)) for k, (o, n) in
           sorted(C.MOTIONS.items())], [(True, True)] * len(C.MOTIONS))
    check('motions: the crawl slots 0x37 / 0x38 (empty in Mario\'s table) get SquatF / SquatB and the crawlers\' flags',
          [((bimg.w(mt + 8 * k), bimg.w(mt + 8 * k + 4)), (pimg.w(mt + 8 * k), pimg.w(mt + 8 * k + 4)))
           for k in sorted(C.CRAWL)],
          [((0, 0), (C.anim_hash(n), fl)) for k, (n, fl) in sorted(C.CRAWL.items())])
    diff = 0
    for base_, data in bimg.mem:
        for o in range(0, len(data) - 3, 4):
            a = base_ + o
            if a in words or a in also:
                continue
            try:
                if pimg.w(a) != struct.unpack_from('>I', data, o)[0]:
                    diff += 1
            except KeyError:
                diff += 1
    check('words: nothing else differs between BASE and PATCHED', diff, 0)

    e = Run(patched)
    ue = find_user_entry(pimg)

    def var(name, value=None, wm=None):  # noqa: E306
        """a read, or a write (user_entry returns the written value to a write: CEM_OP's result is read back)"""
        wm = wm or WM
        if value is None:
            return round(e.fcall(ue, wm, VAR[name], 0, f=0.0)[1], 4)
        got = round(e.fcall(ue, wm, VAR[name], 1, f=float(value))[1], 4)
        return var(name, None, wm) if name == 'CEM_OP' else got

    # a WorkModule the acmd_ext cave accepts (user_entry's null check only)
    WM = e.alloc(0x40, b'\0')
    WM2 = e.alloc(0x40, b'\0')
    # ---- a real manager
    mgr = e.alloc(0x208, b'\0')
    e.call(CTOR, mgr, count=2000000)
    e.setw(MGR_PTR, mgr)
    # the stage's totals as 0x02D47AA8 leaves them (one lvd: 1 layer, 10 collisions, 40 lines, 50 vertices, 4 cliffs)
    for off, v in ((0, 1), (0xC, 10), (0x28, 40), (0x40, 50), (0x94, 4), (0x78, 10), (0x30, 0), (0x34, 0), (0x38, 0)):
        e.setw(mgr + off, v)
    e.call(SIZING, mgr, count=5000000)
    caps = tuple(e.w(mgr + o) for o in (0xC, 0x78, 0x28, 0x40))
    check('manager: caps (grounds, handles, lines, vertices) = stage + the game\'s slack + our reserve', caps,
          (10 + 22 + 48, 10 + 22 + 48, 40 + 184 + 240, 50 + 206 + 240))
    check('manager: our init hook ran (the table cleared: reset count 1)', e.w(syms['cem_count'] + 24), 1)
    used0 = tuple(e.w(mgr + o) for o in (0x10, 0x7C, 0x2C, 0x44))
    check('manager: nothing used yet', used0, (0, 0, 0, 0))

    def used():
        return tuple(e.w(mgr + o) - u for o, u in zip((0x10, 0x7C, 0x2C, 0x44), used0))

    def ent_of(wm):
        for i in range(48):
            a = syms['cem_tab'] + 0x40 * i
            if e.w(a) == wm:
                return a
        return 0

    def verts(g):
        out, v = [], e.w(g + 0x3C)
        for _ in range(e.w(g + 0x34)):
            out.append(tuple(round(e.fl(v + o), 3) for o in (8, 0xC, 0x10, 0x14)))
            v = e.w(v + 4)
        return out

    def line_ptrs(g):
        out, ln = [], e.w(g + 0x40)
        for _ in range(e.w(g + 0x38)):
            out.append(ln)
            ln = e.w(ln + 4)
        return out

    def lines(g):
        out, ln = [], e.w(g + 0x40)
        for _ in range(e.w(g + 0x38)):
            out.append(('%X' % (e.w(ln + 0x5C) & 0xFFFF), round(e.fl(ln + 0x58), 3),
                        round(e.fl(ln + 0x48), 3), round(e.fl(ln + 0x4C), 3)))
            ln = e.w(ln + 4)
        return out

    pts = e.alloc(0x40, b'\0')

    def ray(x0, y0, x1, y1, solid=False):
        for i, v in enumerate((x0, y0, x1, y1)):
            e.setf(pts + 4 * i, v)
        out = pts + 0x20
        if solid:
            ln = e.call(RAY_SOLID, mgr, out, 0xFFFFFFFF, pts, pts + 8, 0x102000, count=2000000)
        else:
            ln = e.call(RAY, mgr, out, 0xFFFFFFFF, pts, pts + 8, count=2000000)
        return (round(e.fl(out), 1), round(e.fl(out + 4), 1)) if ln else None

    upd_calls = []
    e.stub(UPDATE, lambda e_: upd_calls.append(e_.r(3)))

    def frame(n=1):
        """our frame hook (its tail call to the manager's update recorded: that update needs the whole battle), then
        the update's own removal loop (0x02D48694 - 0x02D486CC: each queued ground freed by 0x02D48438), run as the
        game's code with r30 = the manager"""
        for _ in range(n):
            e.call(syms['cem_frame_hook'], mgr, count=5000000)
            e.mu.reg_write(REGS[30], mgr)
            e.mu.reg_write(REGS[1], 0x70000000 + 0xF0000)
            e.mu.emu_start(0x02D48694, 0x02D486CC, count=5000000)   # (through its stw: the queue emptied)

    # ---- create
    for n, v in (('CEM_X0', -5), ('CEM_Y0', 0), ('CEM_X1', 5), ('CEM_Y1', 2)):
        var(n, v)
    st = var('CEM_OP', 1)
    check('create: CEM_OP 1 -> 1 (live)', st, 1.0)
    check('create: one box used (grounds, handles, lines, vertices)', used(), (1, 1, 4, 5))
    ent = ent_of(WM)
    g = e.w(ent + 8)
    check('create: the entry has the game\'s handle / ground (handle +0 = ground, ground +0xC = handle)',
          (e.w(e.w(ent + 4)) == g, e.w(g + 0xC) == e.w(ent + 4)), (True, True))
    check('create: the 5 vertices (v2.5, bug 35: the top the middle line, both its ends shared with a side)',
          [v[:2] for v in verts(g)], [(-5, 0), (-5, 2), (5, 2), (5, 0), (-5, 0)])
    check('create: the 4 lines: attribute / length / normal (left, top, right, bottom)', lines(g),
          [('1200', 2.0, -1.0, 0.0), ('800', 10.0, 0.0, 1.0), ('1100', 2.0, 1.0, 0.0), ('400', 10.0, 0.0, -1.0)])
    lv = [(e.w(ln + 0x40), e.w(ln + 0x44)) for ln in line_ptrs(g)]
    top = lv[1]
    check('create: the top line\'s two vertices are its sides\' own (left side\'s upper, right side\'s upper): no end '
          'joined to nothing', (top[0] in lv[0], top[1] in lv[2]), (True, True))
    # (the game's line set-up adds 0x1000 to the sides and keeps 0x800 on the top: Mario Maker's words come out the same)
    check('create: the ground is on (masks -1, +0x72 1)', ('%08X' % e.w(g + 0x68), e.mu.mem_read(g + 0x72, 1)[0]),
          ('FFFFFFFF', 1))
    check('ray: down onto it meets its top at y 2', ray(0, 10, 0, -10), (0.0, 2.1))
    # (the game's ray test gives the point a little off the line along its normal: 0.08 above the top, 0.15 left of a side)
    check('ray: from the left meets its left side at x -5', ray(-20, 1, 20, 1), (-5.1, 1.0))
    check('ray: past it, nothing', ray(10, 10, 10, -10), None)
    check('read: CEM_Y1 = 2 (the box applied)', var('CEM_Y1'), 2.0)
    # ---- grow
    var('CEM_Y1', 12)
    st = var('CEM_OP', 1)
    check('grow: CEM_OP 1 -> 1', st, 1.0)
    check('grow: current = the new top, previous = the old one (top-left / top-right)', [verts(g)[i] for i in (1, 2)],
          [(-5, 12, -5, 2), (5, 12, 5, 2)])
    check('grow: the sides\' lengths recomputed (12)', [ln[1] for ln in lines(g)], [12.0, 10.0, 12.0, 10.0])
    check('grow: the ray meets the new top', ray(0, 30, 0, -10), (0.0, 12.2))
    check('grow: still one box used', used(), (1, 1, 4, 5))
    # ---- the passable platform
    for n, v in (('CEM_X0', 20), ('CEM_Y0', 9), ('CEM_X1', 30), ('CEM_Y1', 10)):
        var(n, v, WM2)
    check('platform: CEM_OP 2 -> 1', var('CEM_OP', 2, WM2), 1.0)
    g2 = e.w(ent_of(WM2) + 8)
    check('platform: one line, drop-through (0x2000; the game adds the floor bit 0x800), normal up', lines(g2), [('2800', 10.0, 0.0, 1.0)])
    check('platform: 2 more vertices / 1 more line', used(), (2, 2, 5, 7))
    check('platform: the ray meets it', ray(25, 20, 25, 0), (25.0, 10.1))
    check('platform: the solid-ground ray (passable left out) does not', ray(25, 20, 25, 0, solid=True), None)
    check('live: CEM_LIVE 2', var('CEM_LIVE'), 2.0)
    # ---- v3.1 (cem9): the ramp (CEM_OP 4): one floor line at 40 degrees, not drop-through, grown along its slope
    WM8 = e.alloc(0x40, b'\0')
    import math as _m
    c40, s40 = _m.cos(_m.radians(40)), _m.sin(_m.radians(40))
    for n, v in (('CEM_X0', 40), ('CEM_Y0', 0), ('CEM_X1', 40 + 10 * c40), ('CEM_Y1', 10 * s40)):
        var(n, v, WM8)
    check('ramp: CEM_OP 4 -> 1', var('CEM_OP', 4, WM8), 1.0)
    g8 = e.w(ent_of(WM8) + 8)
    nx, ny = round(-s40, 3), round(c40, 3)
    check('ramp: one line, a floor (0x800), length 10, its normal up and square to the 40-degree slope', lines(g8),
          [('800', 10.0, nx, ny)])
    check('ramp: 2 vertices / 1 line more', used(), (3, 3, 6, 9))
    check('ramp: its two points as written', [v[:2] for v in verts(g8)], [(40.0, 0.0), (round(40 + 10 * c40, 3),
                                                                                round(10 * s40, 3))])
    hit = ray(40 + 5 * c40, 20, 40 + 5 * c40, -5)
    # (the ray stops a little off the line, as on the platform's 10.1: within 0.25 above y = 5 sin 40 on the slope)
    hs = ray(40 + 5 * c40, 20, 40 + 5 * c40, -5, solid=True)
    check('ramp: the ray from above meets it half way up (y = 5 sin 40, the stop within 0.25 above)',
          bool(hit) and abs(hit[0] - (40 + 5 * c40)) < 0.1 and 0 <= hit[1] - 5 * s40 < 0.25, True)
    check('ramp: the solid-ground ray (passable left out) meets it too: not drop-through', hs == hit, True)
    check('ramp: nothing from below (a floor line is one-sided)', ray(40 + 5 * c40, -5, 40 + 5 * c40, 20) is None or
          ray(40 + 5 * c40, -5, 40 + 5 * c40, 20, solid=True) is None, True)
    for n, v in (('CEM_X1', 40 + 30 * c40), ('CEM_Y1', 30 * s40)):
        var(n, v, WM8)
    check('ramp: grown to 30 along the slope (its tip moved, its base kept)', (var('CEM_OP', 4, WM8),
          [v[:2] for v in verts(g8)], lines(g8)), (1.0, [(40.0, 0.0), (round(40 + 30 * c40, 3), round(30 * s40, 3))],
                                                   [('800', 30.0, nx, ny)]))
    check('ramp: read back (CEM_X1, CEM_Y1)', (var('CEM_X1', None, WM8), var('CEM_Y1', None, WM8)),
          (round(40 + 30 * c40, 4), round(30 * s40, 4)))
    WM9 = e.alloc(0x40, b'\0')
    for n, v in (('CEM_X0', 120), ('CEM_Y0', 0), ('CEM_X1', 120 - 10 * c40), ('CEM_Y1', 10 * s40)):
        var(n, v, WM9)
    check('ramp, built to the left: made left to right, its normal up (+x side)', (var('CEM_OP', 4, WM9),
          [v[:2] for v in verts(e.w(ent_of(WM9) + 8))], lines(e.w(ent_of(WM9) + 8))),
          (1.0, [(round(120 - 10 * c40, 3), round(10 * s40, 3)), (120.0, 0.0)], [('800', 10.0, round(s40, 3), ny)]))
    # the belt (CEM_BELT, 0x3E6): the line stays put, each vertex's previous position the belt behind its current one
    # (the game's moving-ground carry: a vertex move copies current to previous, riders follow current - previous)
    var('CEM_BELT', 0.84, WM8)
    check('belt: CEM_BELT reads back', var('CEM_BELT', None, WM8), 0.84)
    check('belt: CEM_OP 4 with the same points -> 1', var('CEM_OP', 4, WM8), 1.0)
    tip = (round(40 + 30 * c40, 3), round(30 * s40, 3))
    vb = verts(g8)
    check('belt: the line kept (current = the points, length 30, normal up)', ([v[:2] for v in vb], lines(g8)),
          ([(40.0, 0.0), tip], [('800', 30.0, nx, ny)]))
    check('belt: each vertex\'s previous 0.84 behind along the slope (up it: + toward (X1, Y1))',
          [(round(v[0] - v[2], 3), round(v[1] - v[3], 3)) for v in vb],
          [(round(0.84 * c40, 3), round(0.84 * s40, 3))] * 2)
    check('belt: the ground marked moved (+0x76)', e.mu.mem_read(g8 + 0x76, 1)[0], 1)
    var('CEM_BELT', -0.84, WM8)
    var('CEM_OP', 4, WM8)
    check('belt: -0.84 carries down the slope (previous above)', [(round(v[0] - v[2], 2), round(v[1] - v[3], 2))
                                                                  for v in verts(g8)],
          [(round(-0.84 * c40, 2), round(-0.84 * s40, 2))] * 2)
    for n, v in (('CEM_X1', 40 + 31 * c40), ('CEM_Y1', 31 * s40)):
        var(n, v, WM8)
    var('CEM_BELT', 0.84, WM8)
    var('CEM_OP', 4, WM8)
    check('belt while growing: the tip at its new place, every previous the belt behind (no growth in the carry)',
          [(round(v[0], 3), round(v[1], 3), round(v[0] - v[2], 3), round(v[1] - v[3], 3)) for v in verts(g8)],
          [(40.0, 0.0, round(0.84 * c40, 3), round(0.84 * s40, 3)),
           (round(40 + 31 * c40, 3), round(31 * s40, 3), round(0.84 * c40, 3), round(0.84 * s40, 3))])
    var('CEM_BELT', 0, WM8)
    var('CEM_OP', 4, WM8)
    check('belt off: previous = current (nobody carried)', [(round(v[0] - v[2], 3), round(v[1] - v[3], 3))
                                                            for v in verts(g8)], [(0.0, 0.0)] * 2)
    var('CEM_BELT', 0.84, WM9)
    var('CEM_OP', 4, WM9)
    check('belt on the left-built ramp: + carries toward (X1, Y1) (up it, to the left)',
          [(round(v[0] - v[2], 3), round(v[1] - v[3], 3)) for v in verts(e.w(ent_of(WM9) + 8))],
          [(round(-0.84 * c40, 3), round(0.84 * s40, 3))] * 2)
    for w_ in (WM8, WM9):
        var('CEM_OP', 0, w_)
    frame()
    check('ramp: removed, its line / vertices freed', used(), (2, 2, 5, 7))
    # ---- remove
    check('remove: CEM_OP 0 -> 0', var('CEM_OP', 0, WM2), 0.0)
    check('remove: the ground off at once (masks 0)', '%08X%08X' % (e.w(g2 + 0x68), e.w(g2 + 0x6C)), '0' * 16)
    frame()
    check('remove: freed by the manager\'s update (the counters back to one box)', used(), (1, 1, 4, 5))
    check('remove: the entry free', ent_of(WM2), 0)
    check('remove: the platform\'s ray meets nothing now', ray(25, 20, 25, 0), None)
    # ---- the safety pass
    pm = e.fighter(0, 8.5, 0.0)                 # standing right of the box (its right side at 5)
    var('CEM_X1', 15)
    check('safety v2.2: a right side growing into a fighter: it grows on (2: he was pushed)', var('CEM_OP', 1), 2.0)
    check('safety v2.2: ... the side at 15 as asked (growth never stops for a fighter)', var('CEM_X1'), 15.0)
    check('safety v2.2: ... he is pushed out of the nearer side (15 + 4 = 19)', round(e.fl(pm + 0x10), 2), 19.0)
    var('CEM_X1', 5)
    var('CEM_OP', 1)
    e.setf(pm + 0x10, 30.0)
    var('CEM_X1', 15)
    check('safety: ... and past where he was once he is gone', (var('CEM_OP', 1), var('CEM_X1')), (1.0, 15.0))
    e.setf(pm + 0x10, 0.0)
    e.setf(pm + 0x14, 12.0)                     # standing on the top (12)
    var('CEM_Y1', 14)
    check('safety v2.3: a fighter on top: the top rises and he is carried on it (2, his feet on 14.05)',
          (var('CEM_OP', 1), var('CEM_Y1'), round(e.fl(pm + 0x14), 2)), (2.0, 14.0, 14.05))
    e.setf(pm + 0x14, 9.0)                      # inside (a carry that failed), 5 under the top
    var('CEM_OP', 1)
    check('safety: a fighter inside near the top is put on it (v2.4: carried, 14.05)', round(e.fl(pm + 0x14), 2), 14.05)
    e.mu.mem_write(e.ents + 0x1E, bytes([0]))   # not live: ignored
    WM3 = e.alloc(0x40, b'\0')
    e.mu.mem_write(e.ents + 0x1E, bytes([4]))
    e.setf(pm + 0x10, 50.0)
    e.setf(pm + 0x14, 0.0)
    for n, v in (('CEM_X0', 45), ('CEM_Y0', 0), ('CEM_X1', 55), ('CEM_Y1', 6)):
        var(n, v, WM3)
    check('safety v2.2: a new box that would start in a fighter is made at once (2: he was pushed)',
          (var('CEM_OP', 1, WM3), used()[0]), (2.0, 2))
    check('safety v2.3: ... he stands where it starts: carried on its top (6.05)', round(e.fl(pm + 0x14), 2), 6.05)
    for n, v in (('CEM_Y1', 20),):
        var(n, v, WM3)
    check('safety v2.3: it grows under him: he rides it up (his feet on the new top 20.05: bug 20)',
          (var('CEM_OP', 1, WM3), round(e.fl(pm + 0x14), 2)), (2.0, 20.05))
    e.setf(pm + 0x10, 56.0)
    e.setf(pm + 0x14, 0.0)
    var('CEM_X1', 57, WM3)
    var('CEM_OP', 1, WM3)
    check('safety v2.3: one beside it on the ground (its side grows into him) is pushed out sideways, not lifted',
          (round(e.fl(pm + 0x10), 2), round(e.fl(pm + 0x14), 2)), (61.0, 0.0))
    # v3.3.2 (cem12; the user's clip: the wall run up a standing pillar): beside a side that doesn't move, never
    # pushed: his wall run's feet on the right side (57.05, 10 up) and a fighter standing against the left side,
    # the box re-sent unchanged and growing upward only; then its right side grows into him: pushed as before
    for fx, fy, what in ((57.05, 10.0, 'his feet on its right side, 10 up (the wall run)'),
                         (43.5, 0.0, 'one standing against its left side')):
        e.setf(pm + 0x10, fx)
        e.setf(pm + 0x14, fy)
        r = [var('CEM_OP', 1, WM3)]
        var('CEM_Y1', 22, WM3)
        r.append(var('CEM_OP', 1, WM3))
        var('CEM_Y1', 20, WM3)
        var('CEM_OP', 1, WM3)
        check('safety v3.3.2 (cem12): %s, the box unchanged / growing up: left where he is' % what,
              (r, round(e.fl(pm + 0x10), 2), round(e.fl(pm + 0x14), 2)), ([1.0, 1.0], fx, fy))
    e.setf(pm + 0x10, 57.05)
    e.setf(pm + 0x14, 5.0)                      # (15 under the top: not put on it)
    var('CEM_X1', 58, WM3)
    check('safety v3.3.2 (cem12): ... its right side grows into him: pushed out (58 + 4)',
          (var('CEM_OP', 1, WM3), round(e.fl(pm + 0x10), 2)), (2.0, 62.0))
    var('CEM_X1', 57, WM3)
    var('CEM_OP', 1, WM3)
    WM5 = e.alloc(0x40, b'\0')
    e.setf(pm + 0x10, 310.0)
    e.setf(pm + 0x14, 0.0)
    for n, v in (('CEM_X0', 300), ('CEM_Y0', 0), ('CEM_X1', 320), ('CEM_Y1', 3)):
        var(n, v, WM5)
    check('safety v2.3: a platform (gamma\'s slab) made at his feet carries him onto its top (bug 20)',
          (var('CEM_OP', 2, WM5), round(e.fl(pm + 0x14), 2)), (2.0, 3.05))
    var('CEM_OP', 0, WM5)
    frame()
    # v2.4 (bug 24): a grounded fighter the game puts back on the stage floor each frame is still carried (not pushed)
    WM6 = e.alloc(0x40, b'\0')
    e.setf(pm + 0x10, 410.0)
    e.setf(pm + 0x14, 0.0)
    for n, v in (('CEM_X0', 400), ('CEM_Y0', 0), ('CEM_X1', 420), ('CEM_Y1', 1)):
        var(n, v, WM6)
    var('CEM_OP', 1, WM6)
    e.setf(pm + 0x14, 0.0)                      # the game snapped him back onto the stage floor
    var('CEM_Y1', 8, WM6)
    check('safety v2.4: a grounded fighter at the base (snapped to the floor) is carried onto the rising top, not '
          'pushed aside (bug 24)', (var('CEM_OP', 1, WM6), round(e.fl(pm + 0x10), 2), round(e.fl(pm + 0x14), 2)),
          (2.0, 410.0, 8.05))
    var('CEM_OP', 0, WM6)
    frame()
    # v2.4 (bug 25): gamma's slab: solid sides / underside, a drop-through top; one who dropped into it stays there
    WM7 = e.alloc(0x40, b'\0')
    e.setf(pm + 0x10, -500.0)
    for n, v in (('CEM_X0', 500), ('CEM_Y0', 20), ('CEM_X1', 540), ('CEM_Y1', 26)):
        var(n, v, WM7)
    check('slab v2.4: made (op 3)', var('CEM_OP', 3, WM7), 1.0)
    check('slab v2.4: its side stops a ray (a wall)', ray(490, 23, 520, 23) is not None, True)
    check('slab v2.4: its underside stops a ray from below (a ceiling)', ray(520, 10, 520, 30) is not None, True)
    check('slab v2.4: its top is drop-through (left out of the solid-ground test)', ray(520, 40, 520, 23, solid=True), None)
    e.setf(pm + 0x10, 520.0)
    e.setf(pm + 0x14, 23.0)                     # dropped into it
    var('CEM_X1', 545, WM7)
    var('CEM_OP', 3, WM7)
    check('slab v2.4: a fighter who dropped into it is left alone (falls on through)', round(e.fl(pm + 0x14), 2), 23.0)
    var('CEM_OP', 0, WM7)
    frame()
    e.setf(pm + 0x10, -500.0)
    var('CEM_OP', 0, WM3)
    frame()
    # ---- the stale sweep
    WM4 = e.alloc(0x40, b'\0')
    for n, v in (('CEM_X0', 60), ('CEM_Y0', 0), ('CEM_X1', 62), ('CEM_Y1', 3)):
        var(n, v, WM4)
    check('sweep: a box made (live)', (var('CEM_OP', 1, WM4), used()[0]), (1.0, 2))
    var('CEM_OP', 1)                            # the first box kept alive
    frame(20)
    var('CEM_OP', 1)
    check('sweep: 20 frames untouched: still there', (ent_of(WM4) != 0, used()[0]), (True, 2))
    frame(1)
    check('sweep: the 21st: removed (entry free)', ent_of(WM4), 0)
    frame(1)
    var('CEM_OP', 1)
    check('sweep: ... and freed by the manager (one box used)', used(), (1, 1, 4, 5))
    # ---- the full pool
    live_before = var('CEM_LIVE')
    free = var('CEM_FREE')
    check('pool: CEM_FREE with the reserve (min(the cap left, the pools past the margin))', free,
          float(min(40 - live_before, (80 - 8 - 1) - 0)))
    made = []
    i = 0
    while True:
        w = e.alloc(0x40, b'\0')
        for n, v in (('CEM_X0', 100 + 10 * i), ('CEM_Y0', 0), ('CEM_X1', 102 + 10 * i), ('CEM_Y1', 3)):
            var(n, v, w)
        st = var('CEM_OP', 1, w)
        if st != 1.0:
            break
        made.append(w)
        i += 1
        if i > 100:
            break
    check('pool: boxes made up to the cap (CEM_MAX 40 alive)', len(made) + 1, 40)
    check('pool: the next is refused (3), nothing made', (st, used()[0]), (3.0, 40))
    check('pool: CEM_FREE 0', var('CEM_FREE'), 0.0)
    for w in made:
        var('CEM_OP', 0, w)
    frame()
    check('pool: all removed and freed', used(), (1, 1, 4, 5))
    # the manager's own room nearly used (other users): the margin is kept
    e.setw(mgr + 0x10, e.w(mgr + 0xC) - 8)
    w = e.alloc(0x40, b'\0')
    for n, v in (('CEM_X0', 300), ('CEM_Y0', 0), ('CEM_X1', 302), ('CEM_Y1', 3)):
        var(n, v, w)
    check('pool: grounds with only the margin (8) free: refused, CEM_FREE 0', (var('CEM_OP', 1, w), var('CEM_FREE')),
          (3.0, 0.0))
    e.setw(mgr + 0x10, 1)
    var('CEM_OP', 0, w)
    grounded_checks(e, syms, var, mgr, ent_of)
    hitid_checks(e, var, hv['acc_of'])
    hitgroup_checks(e, var, hv['acc_of'], syms)
    hitgroup_pass_checks(e, var, syms)
    check('hook v3.3.4: 0x02FF5118 was the game\'s bl 0x02C117F4 (the battle step\'s pair pass), now bl cem_pair_hook',
          (bimg.w(C.PAIR_SITE), pimg.w(C.PAIR_SITE)), (C.bl(C.PAIR_SITE, C.PAIR_UPDATE),
                                                       C.bl(C.PAIR_SITE, syms['cem_pair_hook'])))
    hitpass_checks(e, var, syms, ent_of)
    sweep_place_checks(e, var, syms, ent_of)
    platform_checks(e, var, syms, ent_of, mgr, ray)
    tilt_checks(e, var, syms, ent_of, mgr, ray, verts, lines)
    pushout_checks(e, var)
    # ---- the reset per stage
    old_ent = ent_of(WM)
    check('reset: before, the first box\'s entry is there', old_ent != 0, True)
    e.call(C.INIT_SITE, mgr, 0, 80, 424, 496, 18, 0x100, 80, count=5000000)
    check('reset: the manager\'s init clears the table', (ent_of(WM), e.w(syms['cem_live'])), (0, 0))
    check('reset: a write after it makes a new entry (no stale handle used)', (var('CEM_OP', 0), ent_of(WM)), (0.0, 0))
    # ---- the HUD words and frames
    hw = 5 + 8 * 7 + 64 * 40 + 6464 * 0 + 12928 * 1
    var('CEM_HUD_A', hw)
    check('hud: the word kept per WorkModule (read back)', var('CEM_HUD_A'), float(hw))
    sweep = syms['cem_sweep_frame']
    got = [e.call(sweep, 64 * left) for left in (0, 1, 50, 99, 100)]
    check('hud: sweep frames (reload left 0 / 1 / 50 / 99 / 100 -> 1 / 2 / 13 / 25 / 25)', got, [1, 2, 13, 25, 25])
    check('hud: fill frames (0 / 3 / 5 of 5, 6 of 7 -> 1 / 11 / 17 / 15)',
          [e.call(syms['cem_fill_frame'], w) for w in (8 * 5, 3 + 8 * 5, 5 + 8 * 5, 6 + 8 * 7)], [1, 11, 17, 15])
    hud_checks(e, syms, ue, var)
    print('%d checks, %d failures' % (checks, fails))
    return fails


GCO_NEW = 0x02D60E90               # the GroundCollisionObject's maker (0x2C0 bytes, put in the manager's object list +0x68)
GCO_RHOMBUS = 0x02D644A8           # its set_rhombus(gco, float[8]: top, bottom, left, right points from the feet)
GCO_STEP = 0x02D62E84              # its collision step (gco, mgr): the manager's object pass 0x02D4996C runs it each frame
MEMCPY = 0x04B811C0                # an import (the step copies its touch slots)


def grounded_checks(e, syms, var, mgr, ent_of):
    """v3.3.1 (cem11): a fighter standing on a floor is put onto a cement surface made / grown at his feet, on the game's
    own collision step: a real GroundCollisionObject (the game's maker, a fighter-sized rhombus) lands on a stage floor
    and then stands there; each frame as in the game: the cave's op (which may move his posture), the GroundModule's
    pre-step (the step's target = his posture + his motion), the game's step, the posture back from it. Without cem11's
    cem_ground the step kept him on the floor line under a rising pillar (cem10: y 0.01 every frame, the user's bug)."""
    def memcpy(e_):
        e_.mu.mem_write(e_.r(3), bytes(e_.mu.mem_read(e_.r(4), e_.r(5))))
        return e_.r(3)
    e.stub(MEMCPY, memcpy)
    walls = []

    def wall(x0, y0, x1, y1, op=1):
        w = e.alloc(0x40, b'\0')
        for n, v in (('CEM_X0', x0), ('CEM_Y0', y0), ('CEM_X1', x1), ('CEM_Y1', y1)):
            var(n, v, w)
        st = var('CEM_OP', op, w)
        walls.append(w)
        return w, st

    def top_line(w, k=1):
        ln = e.w(e.w(ent_of(w) + 8) + 0x40)
        for _ in range(k):
            ln = e.w(ln + 4)
        return ln

    floor, _st = wall(900, -20, 1300, 0)                # the stage floor (a box: its top line at y 0)
    floor_line = top_line(floor)
    rh = e.alloc(0x20, b'\0')
    for i, v in enumerate((0.0, 12.0, 0.0, 0.0, -3.0, 6.0, 3.0, 6.0)):
        e.setf(rh + 4 * i, v)

    def fighter(slot, x, y):
        pm = e.fighter(slot, x, y)
        gco = e.call(GCO_NEW, 0, 0, count=2000000)
        e.call(GCO_RHOMBUS, gco, rh, count=2000000)
        e.setw(gco + 0x144, 1)
        e.setw(gco + 0x244, 0xFFFFFFFF)              # every layer (a fighter's area mask)
        e.setw(gco + 0x238, 2)                       # airborne
        e.setw(gco + 0x248, e.w(gco + 0x248) & ~1)    # platforms land him (bit 0: through drop-through lines, as the maker
                                                      # leaves it; set_passable clears it for a standing fighter)
        e.setf(gco + 0x1D0, x)
        e.setf(gco + 0x1D4, y)
        acc = e.w(e.ents + 0x76B0 * slot + 0xC)
        gm = e.alloc(0x100, b'\0')
        e.setw(acc + 0x2C, gm)
        e.setw(gm + 0x18, gco)
        return pm, gco

    def step(pm, gco, dx=0.0, dy=0.0):
        e.setf(gco + 0x1E0, e.fl(pm + 0x10) + dx)
        e.setf(gco + 0x1E4, e.fl(pm + 0x14) + dy)
        e.mu.mem_write(gco + 0x2B6, b'\1')
        e.call(GCO_STEP, gco, mgr, count=5000000)
        e.setf(pm + 0x10, e.fl(gco + 0x1D0))
        e.setf(pm + 0x14, e.fl(gco + 0x1D4))

    def at(gco):
        return round(e.fl(gco + 0x1D0), 2), round(e.fl(gco + 0x1D4), 2)

    pm, gco = fighter(5, 1000.0, 30.0)
    for _ in range(30):
        step(pm, gco, 0.0, -2.0)
        if e.w(gco + 0x30):
            break
    check('grounded: the game\'s step lands him on the floor (contact line = the floor\'s top, +0x238 1, y 0.01)',
          (e.w(gco + 0x30) == floor_line, e.w(gco + 0x238), at(gco)[1]), (True, 1, 0.01))
    step(pm, gco)
    check('grounded: and he stands there', (e.w(gco + 0x30) == floor_line, at(gco)), (True, (1000.0, 0.01)))
    n0 = e.w(syms['cem_count'] + 32)
    # a pillar from his feet, its top 1 a frame higher
    pil = e.alloc(0x40, b'\0')
    walls.append(pil)
    path = []
    for k in range(8):
        for n, v in (('CEM_X0', 995), ('CEM_Y0', 0), ('CEM_X1', 1005), ('CEM_Y1', 0.25 + k)):
            var(n, v, pil)
        var('CEM_OP', 1, pil)
        step(pm, gco)
        path.append((e.w(gco + 0x30) == top_line(pil), at(gco)[1]))
    check('grounded: a pillar rising from his feet: on its top line every frame, carried up with it (top + 0.01 once '
          'on it: the game\'s own carry)', path, [(True, 0.3)] + [(True, round(k + 0.26, 2)) for k in range(1, 8)])
    check('grounded: put on it once (cem_count[8])', e.w(syms['cem_count'] + 32) - n0, 1)
    path = []
    for k in range(30):                                 # the pillar grown: its op every frame (its whole life)
        var('CEM_OP', 1, pil)
        step(pm, gco, 0.0, -0.1)
        path.append((e.w(gco + 0x30) == top_line(pil), e.w(gco + 0x238), at(gco)[1]))
    check('grounded: the pillar grown (its op still every frame): he stays grounded on its top (Wait-able: contact '
          'line its top, +0x238 1, y top + 0.01), never lifted off it', set(path), {(True, 1, 7.26)})
    # one airborne on the grown pillar's top (feet at top + 0.05: where the cave puts riders): lands, though its op runs
    e.setw(gco + 0x238, 2)
    e.setw(gco + 0x30, 0)
    e.setf(gco + 0x1D4, 7.30)
    e.setf(pm + 0x14, 7.30)
    path = []
    for k in range(6):
        var('CEM_OP', 1, pil)
        step(pm, gco, 0.0, -0.3)
        path.append(e.w(gco + 0x30) == top_line(pil))
    check('grounded: airborne on its top (0.04 over it) with its op every frame: he lands on it (cem10 lifted him 0.04 '
          'every frame: a fall pose until he jumped)', (path[-1], e.w(gco + 0x238), at(gco)[1]), (True, 1, 7.26))
    # a second fighter on the floor beside the pillar: left on the floor
    pm2, gco2 = fighter(6, 1020.0, 5.0)
    for _ in range(5):
        step(pm2, gco2, 0.0, -2.0)
    var('CEM_OP', 1, pil)
    step(pm2, gco2)
    check('grounded: a fighter on the floor beside it is left on the floor', (e.w(gco2 + 0x30) == floor_line,
                                                                              at(gco2)), (True, (1020.0, 0.01)))
    # an airborne fighter in its footprint is left to the game (he lands on it himself)
    e.setf(pm2 + 0x10, 1001.0)
    e.setf(gco2 + 0x1D0, 1001.0)
    e.setf(gco2 + 0x1D4, 20.0)
    e.setf(pm2 + 0x14, 20.0)
    e.setw(gco2 + 0x238, 2)
    e.setw(gco2 + 0x30, 0)
    var('CEM_OP', 1, pil)
    check('grounded: an airborne fighter over it is not touched', (e.w(gco2 + 0x30), at(gco2)), (0, (1001.0, 20.0)))
    for _ in range(8):
        step(pm2, gco2, 0.0, -2.0)
    check('grounded: ... and lands on its top by the game\'s step', (e.w(gco2 + 0x30) == top_line(pil),
                                                                    at(gco2)[1]), (True, 7.26))
    var('CEM_OP', 0, pil)
    e.setf(pm2 + 0x10, -2000.0)
    e.setf(gco2 + 0x1D0, -2000.0)
    # the floor again: down by the game's step (the pillar gone)
    for _ in range(8):
        step(pm, gco, 0.0, -2.0)
        if e.w(gco + 0x30) == floor_line:
            break
    check('grounded: (the pillar removed: he falls back onto the floor)', (e.w(gco + 0x30) == floor_line, at(gco)),
          (True, (1000.0, 0.01)))
    # gamma's slab (op 3: solid sides / underside, a drop-through top) made on the floor at his feet, 6.5 thick
    slab, st = wall(990, 0, 1010, 6.5, 3)
    step(pm, gco)
    check('grounded: a slab made at his feet (op 3: 2, he was carried): he is on its top', (st, e.w(gco + 0x30) ==
          top_line(slab), at(gco)), (2.0, True, (1000.0, 6.55)))
    var('CEM_OP', 3, slab)
    step(pm, gco)
    check('grounded: ... and stays there', (e.w(gco + 0x30) == top_line(slab), at(gco)), (True, (1000.0, 6.55)))
    # a fighter falling onto the slab from above lands on its top
    pm3, gco3 = fighter(7, 1005.0, 25.0)
    for _ in range(15):
        var('CEM_OP', 3, slab)
        step(pm3, gco3, 0.0, -2.0)
    check('grounded: a fighter falling onto the slab from above lands on its top (its op every frame)',
          (e.w(gco3 + 0x30) == top_line(slab), e.w(gco3 + 0x238), at(gco3)), (True, 1, (1005.0, 6.51)))
    e.setf(pm3 + 0x10, -3000.0)
    e.setf(gco3 + 0x1D0, -3000.0)
    var('CEM_OP', 0, slab)
    for _ in range(8):
        step(pm, gco, 0.0, -2.0)
    # the stairs (op 4, a ramp from his feet at 40 degrees, its belt 1.1): he walks at 1.1 a frame along it
    c40, s40 = 0.76604444, 0.64278761
    stairs = e.alloc(0x40, b'\0')
    walls.append(stairs)
    trace = []
    for k in range(10):
        ln = 1.1 * (k + 3)
        for n, v in (('CEM_X0', 1000.0), ('CEM_Y0', 0.0), ('CEM_X1', 1000.0 + ln * c40), ('CEM_Y1', ln * s40),
                     ('CEM_BELT', 0.0)):
            var(n, v, stairs)
        var('CEM_OP', 4, stairs)
        step(pm, gco, 1.1 * c40, 0.0)
        x, y = at(gco)
        trace.append((e.w(gco + 0x30) == top_line(stairs, 0), round(y - (x - 1000.0) * s40 / c40, 1)))
    check('grounded: stairs built from his feet: once his feet are 0.2 under them he is on their line (rising with it: '
          'his feet on the slope)', trace[2:], [(True, 0.0)] * 8)
    check('grounded: (he got off the floor: y %.2f after 10 frames, x %.2f)' % at(gco)[::-1], at(gco)[1] > 5.0, True)
    # v3.3.1: down in the ride: new descending stairs from his feet on the old ones (the old ones kept, stopped)
    tx, ty = e.fl(gco + 0x1D0), e.fl(gco + 0x1D4)      # his position, as his MSC spawns the stairs at it
    d2 = e.alloc(0x40, b'\0')
    walls.append(d2)
    trace = []
    for k in range(8):
        var('CEM_OP', 4, stairs)                         # the old stairs (as they were) every frame too
        for n, v in (('CEM_X0', tx + 30 * c40), ('CEM_Y0', ty - 30 * s40), ('CEM_X1', tx), ('CEM_Y1', ty),
                     ('CEM_BELT', 0.0)):
            var(n, v, d2)
        var('CEM_OP', 4, d2)
        var('CEM_OP', 4, stairs)                         # (either order)
        step(pm, gco, 1.1 * c40, 0.0)
        x, y = at(gco)
        trace.append((e.w(gco + 0x30) == top_line(d2, 0), round(y - (ty - (x - tx) * s40 / c40), 1)))
    # (its first frame the game's step puts him back on the old ones: they rise through his body just ahead, a floor
    # 1.4 above his feet, and the game steps up onto it; from the next frame they are past its reach)
    check('grounded: new descending stairs built from his feet on the stairs he rides: on the new ones (their top at '
          'his feet: the newer stairs take him), down their slope, never taken back by the old ones',
          (trace[0][0] or trace[0][1] < 1.5, trace[1:]), (True, [(True, 0.0)] * 7))
    var('CEM_OP', 0, d2)
    var('CEM_OP', 0, stairs)
    # descending stairs off a ledge: a floor ending at 1100, he stands at its edge; the ramp from his feet down
    ledge, _st = wall(1080, -20, 1100, 30)
    e.setf(pm + 0x10, 1099.5)
    e.setf(pm + 0x14, 40.0)
    e.setf(gco + 0x1D0, 1099.5)
    e.setf(gco + 0x1D4, 40.0)
    e.setw(gco + 0x238, 2)
    e.setw(gco + 0x30, 0)
    for _ in range(10):
        step(pm, gco, 0.0, -2.0)
    on_ledge = (e.w(gco + 0x30) == top_line(ledge), at(gco))
    down = e.alloc(0x40, b'\0')
    walls.append(down)
    trace = []
    for k in range(10):
        for n, v in (('CEM_X0', 1099.5 + 30 * c40), ('CEM_Y0', 30.0 - 30 * s40), ('CEM_X1', 1099.5), ('CEM_Y1', 30.0),
                     ('CEM_BELT', 0.0)):
            var(n, v, down)
        var('CEM_OP', 4, down)
        step(pm, gco, 1.1 * c40, 0.0)
        x, y = at(gco)
        trace.append((e.w(gco + 0x30) == top_line(down, 0), round(y - (30.0 - (x - 1099.5) * s40 / c40), 1)))
    check('grounded: descending stairs from his feet at a ledge (stood on it: %r): on their line, down the slope' %
          (on_ledge,), (on_ledge[0], trace[1:]), (True, [(True, 0.0)] * 9))
    var('CEM_OP', 0, down)
    var('CEM_OP', 0, ledge)
    ramp_carry_checks(e, var, walls, fighter, step, at, top_line, floor_line, c40, s40)
    for w in walls:
        var('CEM_OP', 0, w)
    for slot in (5, 6, 7):
        e.mu.mem_write(e.ents + 0x76B0 * slot + 0x1E, b'\0')


def ramp_carry_checks(e, var, walls, fighter, step, at, top_line, floor_line, c40, s40):
    """v3.4.4 (cem17; the user: "opponents next to Cementoss don't get moved up the stairs if they are on the ground",
    "Please make the grounded up special change also apply to airborne opponents"): his rising stairs (a ramp from
    (1000, 0) at 40 degrees, built 1.1 a frame, its belt +1.1: walking up) take a fighter standing on the floor ahead of
    their foot once the head passes him and his feet are in its steps (8.5 under the line: 2 / 5 / 8 ahead, the line
    1.7 / 4.2 / 6.7 over his feet; cem16 took only 3 under), onto the line, carried up it after; 11 ahead (9.2 under:
    under the stairs) is left on the floor. An airborne one whose feet are inside a step is put on its tread and lands;
    one above the line is never moved (he lands on it himself, falling); one past the head is left alone"""
    def put(pm, gco, x, y, air):
        e.setf(pm + 0x10, x)
        e.setf(pm + 0x14, y)
        e.setf(gco + 0x1D0, x)
        e.setf(gco + 0x1D4, y)
        e.setw(gco + 0x238, 2)
        e.setw(gco + 0x30, 0)
        if not air:
            for _ in range(10):
                step(pm, gco, 0.0, -2.0)

    def line_y(x):
        return (x - 1000.0) * s40 / c40

    for d, want in ((2.0, True), (5.0, True), (8.0, True), (11.0, False)):
        st = e.alloc(0x40, b'\0')
        walls.append(st)
        pm, gco = fighter(6, 1000.0 + d, 5.0)
        put(pm, gco, 1000.0 + d, 5.0, False)
        on_floor = e.w(gco + 0x30) == floor_line
        trace, ys = [], []
        for k in range(24):
            ln = 1.1 * (k + 1)
            for n, v in (('CEM_X0', 1000.0), ('CEM_Y0', 0.0), ('CEM_X1', 1000.0 + ln * c40), ('CEM_Y1', ln * s40),
                         ('CEM_BELT', 1.1)):
                var(n, v, st)
            var('CEM_OP', 4, st)
            step(pm, gco)
            x, y = at(gco)
            trace.append(e.w(gco + 0x30) == top_line(st, 0))
            ys.append((x, y))
        x, y = ys[-1]
        if want:
            k0 = trace.index(True) if True in trace else None
            ok = (on_floor and k0 is not None and all(trace[k0:]) and
                  all(abs(b_ - line_y(a_)) < 0.1 for a_, b_ in ys[k0:]) and
                  all(abs(a_ - (1000.0 + d)) < 0.6 or a_ > 1000.0 for a_, b_ in ys[:k0]) and
                  k0 is not None and 1.1 * (k0 + 1) * c40 >= d - 0.5)
            check('v3.4.4 ramp carry: a grounded fighter %.0f ahead of the stairs\' foot (the line %.1f over his feet) is '
                  'put on their line once the head passes him (from frame %s), and stays on it, his feet on the slope '
                  'every frame after (then the belt carries him as anyone on it: cem9, the game\'s ground carry, not '
                  'in this step), end (%.2f, %.2f), line there %.2f' % (d, d * s40 / c40, k0, x, y, line_y(x)),
                  ok, True)
        else:
            check('v3.4.4 ramp carry: a grounded fighter %.0f ahead (the line %.1f over his feet: under the stairs, '
                  'past their 8.5 deep steps) is left on the floor' % (d, d * s40 / c40),
                  (any(trace), e.w(gco + 0x30) == floor_line, round(y, 2)), (False, True, 0.01))
        var('CEM_OP', 0, st)
        put(pm, gco, -2000.0, 50.0, True)
    # airborne: feet inside a step (5 ahead, 2.0 up: the line 4.2 there) once the head is past: put on its tread, lands
    for d, fy, what in ((5.0, 2.0, 'inside a step (2.2 under the line)'), (8.0, 0.5, 'inside a step (6.2 under)'),
                        (5.0, 4.1, 'just under the tread (0.1 under)')):
        st = e.alloc(0x40, b'\0')
        walls.append(st)
        pm, gco = fighter(6, 1000.0 + d, fy)
        put(pm, gco, 1000.0 + d, fy, True)
        trace, ys = [], []
        for k in range(24):
            ln = min(1.1 * (k + 1), 20.0)
            for n, v in (('CEM_X0', 1000.0), ('CEM_Y0', 0.0), ('CEM_X1', 1000.0 + ln * c40), ('CEM_Y1', ln * s40),
                         ('CEM_BELT', 0.0)):
                var(n, v, st)
            var('CEM_OP', 4, st)
            head = 1000.0 + ln * c40
            step(pm, gco, 0.0, 0.0 if head < 1000.0 + d + 0.5 else -0.5)   # hovering until the head passes, then falling
            x, y = at(gco)
            trace.append(e.w(gco + 0x30) == top_line(st, 0))
            ys.append(y)
        x, y = at(gco)
        check('v3.4.4 ramp carry: an airborne fighter %.0f ahead, feet %s, as the head passes: put on its tread and '
              'lands on the line (contact the stairs, grounded, y on the slope): (%.2f, %.2f), line %.2f'
              % (d, what, x, y, line_y(x)), (trace[-1], e.w(gco + 0x238), abs(y - line_y(x)) < 0.1), (True, 1, True))
        var('CEM_OP', 0, st)
        put(pm, gco, -2000.0, 50.0, True)
    # airborne above the line: never moved up; falling, he lands on it by the game's own step
    st = e.alloc(0x40, b'\0')
    walls.append(st)
    pm, gco = fighter(6, 1005.0, 10.0)
    put(pm, gco, 1005.0, 10.0, True)
    path = []
    for k in range(24):
        ln = min(1.1 * (k + 1), 20.0)
        for n, v in (('CEM_X0', 1000.0), ('CEM_Y0', 0.0), ('CEM_X1', 1000.0 + ln * c40), ('CEM_Y1', ln * s40),
                     ('CEM_BELT', 0.0)):
            var(n, v, st)
        var('CEM_OP', 4, st)
        step(pm, gco)
        path.append(at(gco))
    check('v3.4.4 ramp carry: an airborne fighter above the line (feet 10 up, the line 4.2 under them) is never moved',
          set(path), {(1005.0, 10.0)})
    for _ in range(10):
        var('CEM_OP', 4, st)
        step(pm, gco, 0.0, -1.0)
    x, y = at(gco)
    check('v3.4.4 ramp carry: ... falling, he lands on the stairs himself (the game\'s step)',
          (e.w(gco + 0x30) == top_line(st, 0), e.w(gco + 0x238), abs(y - line_y(x)) < 0.1), (True, 1, True))
    var('CEM_OP', 0, st)
    # airborne past the head (walked / fallen off its top end): left alone
    st = e.alloc(0x40, b'\0')
    walls.append(st)
    pm, gco = fighter(6, 1000.0 + 20.0 * c40 + 0.3, 20.0 * s40 - 1.0)
    put(pm, gco, 1000.0 + 20.0 * c40 + 0.3, 20.0 * s40 - 1.0, True)
    for n, v in (('CEM_X0', 1000.0), ('CEM_Y0', 0.0), ('CEM_X1', 1000.0 + 20.0 * c40), ('CEM_Y1', 20.0 * s40),
                 ('CEM_BELT', 0.0)):
        var(n, v, st)
    var('CEM_OP', 4, st)
    check('v3.4.4 ramp carry: an airborne fighter just past the head, 1 under its top (falling off its end), is left '
          'alone', round(e.fl(pm + 0x14), 2), round(20.0 * s40 - 1.0, 2))
    var('CEM_OP', 0, st)
    put(pm, gco, -2000.0, 50.0, True)
    # boxes keep their range: a fighter on the floor beside a pillar's growth is still left there (the -3 / RIDE)



def pushout_checks(e, var):
    """v3.4.5 (the user: "it's ok if it 'traps fighters' as long as they get pushed out of it"): blocks are now made where
    their ball met the surface, overlapping other blocks and fighters. The safety pass (cem_safety, each box's CEM_OP write:
    every frame its article sends it) already takes any fighter whose feet are over a solid box's footprint from its
    base - 2.5 up to its top onto its top, and pushes one a growing side or a hanging box's body meets out of its nearer
    side; a fighter pushed into another block is taken out of that one by its own pass on its next write. Run here on
    the cave's own code: each fighter is out (his feet and body, 14 up, in no box) within 2 frames and stays out"""
    for slot in range(8):
        e.mu.mem_write(e.ents + 0x76B0 * slot + 0x1E, bytes([0]))
    HEAD = 14.0

    def stuck(pm, boxes):
        x, y = e.fl(pm + 0x10), e.fl(pm + 0x14)
        return [b for b in boxes if b[0] + 0.05 < x < b[2] - 0.05 and y < b[3] - 0.05 and y + HEAD > b[1] + 0.05]

    def box(wm, b, op=1):
        for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), b):
            var(n, v, wm)
        return var('CEM_OP', op, wm)

    def run(what, pm, seq, frames=6, within=2):
        """seq: per frame, the boxes written in order ([(wm, box)]); out: the first frame after which he is in no box"""
        out, trail = None, []
        for f in range(frames):
            for wm, b in seq(f):
                box(wm, b)
            live = [b for _wm, b in seq(f)]
            trail.append((round(e.fl(pm + 0x10), 2), round(e.fl(pm + 0x14), 2)))
            if stuck(pm, live):
                out = None
            elif out is None:
                out = f + 1
        check('push-out v3.4.5: %s: out of every block within %d frames and kept out (frame %s): %s'
              % (what, within, out, trail[:3] + ['...'] + trail[-1:]), out is not None and out <= within, True)
        for wm, _b in seq(0):
            var('CEM_OP', 0, wm)

    # 1. a block made at once (its full size) where he stands / where he is airborne, over him
    for feet, what in ((0.0, 'a grounded fighter inside a new block made at its full size over him'),
                       (20.0, 'an airborne fighter (feet 20 up) inside a new block made at its full size')):
        pm = e.fighter(7, 1015.0, feet)
        w1 = e.alloc(0x40, b'\0')
        run(what, pm, lambda f: [(w1, (1000.0, 0.0, 1031.0, 47.0))])
    # 2. a growing block (a pillar from the floor) made where he stands: carried on its top every frame
    pm = e.fighter(7, 1415.0, 0.0)
    w1 = e.alloc(0x40, b'\0')
    run('a fighter standing where a pillar is made in place (growing 0.3 -> 47 over 8 frames)', pm,
        lambda f: [(w1, (1400.0, 0.0, 1431.0, min(47.0, 0.3 + 6.0 * f)))], frames=9, within=1)
    # 3. between two blocks: A standing, B (a pillar out of a wall at his body height, 2 over his feet) growing left
    # through him into A: pushed out of B's nearer side into A, then onto A's top
    pm = e.fighter(7, 1122.0, 0.0)
    wa, wb = e.alloc(0x40, b'\0'), e.alloc(0x40, b'\0')
    run('a fighter between a standing block and one growing through him into it (made overlapping it)', pm,
        lambda f: [(wb, (max(1110.0, 1140.0 - 8.0 * f), 2.0, 1170.0, 33.0)), (wa, (1100.0, 0.0, 1120.0, 40.0))],
        frames=8, within=4)
    # 4. a block made overlapping two others with him between them (no room: made as it is): onto its top
    pm = e.fighter(7, 1250.0, 0.0)
    wa, wb, wc = e.alloc(0x40, b'\0'), e.alloc(0x40, b'\0'), e.alloc(0x40, b'\0')
    run('a fighter in the gap between two pillars where a third is made overlapping both', pm,
        lambda f: [(wa, (1210.0, 0.0, 1241.0, 47.0)), (wb, (1259.0, 0.0, 1290.0, 47.0)),
                   (wc, (1234.5, 0.0, 1265.5, min(47.0, 0.3 + 6.0 * f)))], frames=9, within=1)
    # 5. airborne under a block made over his head (its body in his): out of its nearer side
    pm = e.fighter(7, 1315.0, 20.0)
    w1 = e.alloc(0x40, b'\0')
    run('an airborne fighter whose body a block made over him (bottom 30, his feet 20) overlaps', pm,
        lambda f: [(w1, (1300.0, 30.0, 1331.0, 60.0))])
    e.mu.mem_write(e.ents + 0x76B0 * 7 + 0x1E, bytes([0]))


def hitid_checks(e, var, acc_of):
    """v3.3.1 (cem11): CEM_HITID (0x3E7) reads which hitbox ids of the object's AttackModule hit a hurtbox, from the
    game's hit logs (entries 0x174 each at AttackModule +0x14, count +0x18; an entry's log [+0x130] a ring of nodes,
    +0x23 what it hit: 1 a hurtbox, 2 a shield). v3.4.5 (cem18): the entries are one per hitbox PART (a fighter's
    hitboxes are Part 0 unless their command says otherwise) and a record's +0x27 is the id of the hitbox that made it:
    the sum of 2^(that id) over every Part's records. cem11 - cem17 read entry n as id n: Cementoss's down air (all Part
    0) read 1 for any hit, its sourspot (ids 4 / 5) never 16 / 32 / 48"""
    wm = e.alloc(0x40, b'\0')
    acc = e.alloc(0x100, b'\0')
    am = e.alloc(0x40, b'\0')
    ents = e.alloc(0x174 * 22, b'\0')
    e.acc_map = {wm: acc}                       # (v3.3.2: one stub; hitgroup_checks adds its objects)
    e.stub(acc_of, lambda e_: e_.acc_map.get(e_.r(3), 0))
    e.setw(acc + 0x50, am)
    e.setw(am + 0x14, ents)
    e.setw(am + 0x18, 21)                       # a fighter's 21 Parts

    def ring(part, recs):
        """Part's log: records (type, id)"""
        head = e.alloc(0x10, b'\0')
        nodes = [e.alloc(0x30, b'\0') for _ in recs]
        chain = [head] + nodes
        for a_, b_ in zip(chain, chain[1:] + [head]):
            e.setw(a_ + 4, b_)
        for n_, (t, i) in zip(nodes, recs):
            e.mu.mem_write(n_ + 0x23, bytes([t]))
            e.mu.mem_write(n_ + 0x27, bytes([i]))
        e.setw(ents + 0x174 * part + 0x130, head)
    check('hitid: no logs -> 0', var('CEM_HITID', None, wm), 0.0)
    ring(0, [(1, 4)])                           # the down air's sourspot (id 4, Part 0) hit a fighter
    check('hitid v3.4.5 (cem18): Part 0\'s log, id 4 hit a hurtbox -> 16 (cem17: 1)', var('CEM_HITID', None, wm), 16.0)
    ring(0, [(1, 4), (1, 5)])
    check('hitid v3.4.5: ids 4 and 5 (both sourspots) -> 48', var('CEM_HITID', None, wm), 48.0)
    ring(0, [(1, 1)])
    check('hitid v3.4.5: id 1 (a sweetspot) -> 2', var('CEM_HITID', None, wm), 2.0)
    ring(0, [(2, 0), (1, 2)])
    check('hitid v3.4.5: id 0 only a shield, id 2 a fighter -> 4', var('CEM_HITID', None, wm), 4.0)
    ring(0, [(2, 0), (1, 0), (1, 5)])
    ring(3, [(1, 2)])                           # Part 3's log: id 2
    ring(20, [(1, 9)])                          # the last Part (20): id 9
    check('hitid v3.4.5: Part 0 ids 0 and 5, Part 3 id 2, Part 20 id 9 -> 1 + 32 + 4 + 512 = 549',
          var('CEM_HITID', None, wm), 549.0)
    ring(0, [])
    ring(3, [])
    ring(20, [(2, 3)])
    check('hitid v3.4.5: only a shield record left -> 0', var('CEM_HITID', None, wm), 0.0)
    check('hitid: another object (no accessor) -> 0', var('CEM_HITID', None, e.alloc(0x40, b'\0')), 0.0)


def hitgroup_checks(e, var, acc_of, syms):
    """v3.3.2 (cem12): CEM_HITGROUP (0x3E8): beta's sections share their hits. Four sections (objects with an
    AttackModule, one entry each) in one group, a fighter (object id 0x10010000) passing through all four: the game asks
    each section's entry (0x02C0F2D0's tail call, now cem_log_hook) before its hit; only the first is let through (the
    game's own search: no record yet), its record is put in that section's log as the game would, and the other three
    are answered 1 (already hit). Another fighter is still hit; another group (the next use) is not affected; a section
    that left (its detector phase) keeps the group's victim; the fighter's object as a shield (type 2) is skipped too"""
    secs = []
    for k in range(5):
        wm = e.alloc(0x40, b'\0')
        acc = e.alloc(0x100, b'\0')
        am = e.alloc(0x40, b'\0')
        ents = e.alloc(0x174 * 2, b'\0')
        e.setw(acc + 0x50, am)
        e.setw(am + 0x14, ents)
        e.setw(am + 0x18, 2)
        for j in range(2):
            head = e.alloc(0x10, b'\0')
            e.setw(head + 4, head)
            e.setw(head, head)
            e.setw(ents + 0x174 * j + 0x130, head)
            e.setw(ents + 0x174 * j + 0x134, head)
        secs.append((wm, acc, ents))
    e.acc_map.update({wm: acc for wm, acc, _e in secs})
    hook = syms['cem_log_hook']
    hits = []

    def ask(k, obj, typ=1, container=0x7777):
        """the game's question for section k's entry 0: 1 skip; 0 hit (then its record appended, as the game does)"""
        ents = secs[k][2]
        r = e.call(hook, ents, container, obj, typ) & 0xFFFFFFFF
        if r == 0:
            head = e.w(ents + 0x130)
            node = e.alloc(0x30, b'\0')
            last = e.w(head)
            e.setw(node + 4, head)
            e.setw(node, last)
            e.setw(last + 4, node)
            e.setw(head, node)
            e.setw(node + 0x14, container)
            e.setw(node + 0x18, obj)
            e.mu.mem_write(node + 0x23, bytes([typ]))
            e.setw(head + 8, e.w(head + 8) + 1)
            hits.append((k, obj))
        return r
    key = 1 + 2 + 8 * 5                         # his slot 2, use 5
    for k in range(4):
        var('CEM_HITGROUP', key, secs[k][0])
    r = [ask(k, 0x10010000) for k in range(4)]
    check('hitgroup v3.3.2: a fighter through 4 sections of one use: hit once (the first), the other 3 skip it: %s'
          % r, (r, hits), ([0, 1, 1, 1], [(0, 0x10010000)]))
    check('hitgroup: ... each section asked again (the next frames): still once', [ask(k, 0x10010000) for k in range(4)],
          [1, 1, 1, 1])
    check('hitgroup v3.3.3.1: ... his shield (type 2): the group doesn\'t answer (the game\'s own search: this section has '
          'no record of it, 0)', ask(2, 0x10010000, 2), 0)
    check('hitgroup: another fighter: hit by the first section that meets him, then skipped',
          [ask(3, 0x10020000), ask(1, 0x10020000)], [0, 1])
    var('CEM_HITGROUP', 0, secs[0][0])          # section 0 stands (its detector): out of the group, its hit kept
    for k in range(1, 4):
        var('CEM_HITGROUP', key, secs[k][0])
    check('hitgroup: the section that hit him left the group (standing): the group still skips him',
          [ask(k, 0x10010000) for k in range(1, 4)], [1, 1, 1])
    var('CEM_HITGROUP', key + 8, secs[4][0])     # the next use: its own group
    check('hitgroup: the next use (another key) hits him again', ask(4, 0x10010000), 0)
    check('hitgroup: a fighter the group hasn\'t hit: the game\'s own search (no record: 0)',
          e.call(hook, secs[4][2] + 0x174, 0x7777, 0x10030000, 1) & 0xFFFFFFFF, 0)


PAIR_PASS = 0x02C0F6F0              # the collision pair pass (A, B, flag): the log checks 0x02C0F2D0 both ways, then
PASS_FACING = 0x02C0F2E8            # the facing test (reached only when both log checks let the pair through)
PASS_POOL = 0x10338CB0              # the record pools' owner the pass reads


def hitgroup_pass_checks(e, var, syms):
    """v3.3.3.1 (cem13; the user: "Side special's wall doesn't hit opponents anymore"): beta's hit groups on the game's own
    pair pass 0x02C0F6F0 (the shield / attack pair (2, 0) before the attack / hurtbox pair (0, 1), as 0x02C117F8 runs
    them), frame by frame: 8 sections of a use rising one after another (members while they rise, 9 frames each, the
    next every 6), a fighter standing where sections 2 - 4 rise (each one's hitbox meets him all its rise). The pass's
    containers have no shapes, so it stops at the facing test 0x02C0F2E8, reached only when both log questions let the
    pair through: there the test makes the records the game would (a hurtbox hit: a hit, type 1; a shield met: type 2),
    on the attack entry's log. cem12 let a shield met by one section (a CPU shielding the wall) make the whole use pass
    through him: here his shield is up for section 2's first 4 frames"""
    acc_map = e.acc_map

    def ring():
        h = e.alloc(0x10, b'\0')
        e.setw(h, h)
        e.setw(h + 4, h)
        return h

    def obj(oid, typ):
        wm, acc, am = e.alloc(0x40, b'\0'), e.alloc(0x100, b'\0'), e.alloc(0x40, b'\0')
        ents = e.alloc(0x174, b'\0')
        for o in (0x130, 0x134, 0x138):
            e.setw(ents + o, ring())
        e.setw(ents + 0x154, oid ^ 0x5A5A)                  # the entry's key (a record's +0x14 on the other side)
        e.setw(acc + 0x50, am)
        e.setw(am + 0x14, ents)
        e.setw(am + 0x18, 1)
        acc_map[wm] = acc
        cont = e.alloc(0x40, b'\0')
        for o, v in ((0xC, ents), (0x10, 1), (0x14, typ), (0x18, oid)):
            e.setw(cont + o, v)
        e.mu.mem_write(cont + 0x26, b'\x01')               # 0x02C0F180: not one team (no skip)
        return dict(wm=wm, ents=ents, cont=cont, oid=oid)

    def clear(o):
        h = e.w(o['ents'] + 0x130)
        e.setw(h, h)
        e.setw(h + 4, h)
        e.setw(h + 8, 0)

    def record(entry, key, oid, typ):
        head = e.w(entry + 0x130)
        node = e.alloc(0x30, b'\0')
        last = e.w(head)
        e.setw(node + 4, head)
        e.setw(node, last)
        e.setw(last + 4, node)
        e.setw(head, node)
        e.setw(node + 0x14, key)
        e.setw(node + 0x18, oid)
        e.mu.mem_write(node + 0x23, bytes([typ]))
        e.setw(head + 8, e.w(head + 8) + 1)
    if e.w(PASS_POOL) == 0:
        e.setw(PASS_POOL, e.alloc(0x200, b'\0'))
    from unicorn import UC_HOOK_CODE
    met = []
    h = e.mu.hook_add(UC_HOOK_CODE, lambda mu, a, sz, u: met.append((e.r(3), e.r(4), e.r(5))), begin=PASS_FACING,
                      end=PASS_FACING)
    tick = syms['cem_frame']

    def use(key, secs, victim, shield, shield_frames, frames=60):
        """one use: the sections' frames; returns (body hits per section, shield records)"""
        hits, shields = [], []
        for s_ in secs:
            clear(s_)
        for f in range(frames):
            e.setw(tick, e.w(tick) + 1)                     # cem_frame (the manager's update)
            for k, s_ in enumerate(secs):
                if 6 * k <= f < 6 * k + 9:
                    var('CEM_HITGROUP', key, s_['wm'])      # rising: its hitbox remade, the key written
                elif f == 6 * k + 9:
                    var('CEM_HITGROUP', 0, s_['wm'])        # stands: leaves
            for k, s_ in enumerate(secs):
                if not (6 * k <= f < 6 * k + 9) or k not in (1, 2, 3):
                    continue                                # his hitbox only while it rises; it meets him: 2 - 4
                if (k, f - 6 * k) in shield_frames:
                    del met[:]
                    e.call(PAIR_PASS, shield['cont'], s_['cont'], 0)      # (2, 0): his shield vs the section
                    if met:
                        record(s_['ents'], e.w(shield['ents'] + 0x154), victim['oid'], 2)
                        shields.append((k, f))
                    continue                                # shielded: the body behind it isn't met
                del met[:]
                e.call(PAIR_PASS, s_['cont'], victim['cont'], 1)          # (0, 1): the section vs his hurtboxes
                if met:
                    record(s_['ents'], e.w(victim['ents'] + 0x154), victim['oid'], 1)
                    hits.append((k, f))
        return hits, shields
    secs = [obj(0x40010000 + k, 0) for k in range(8)]
    him = obj(0x10010000, 1)
    his_shield = obj(0x10010000, 2)
    key = 1 + 0 + 8 * 7
    hits, sh = use(key, secs, him, his_shield, ())
    check('hitgroup pass v3.3.3.1: a fighter standing where sections 2 - 4 rise: hit once a use (section 2, its first '
          'frame), the others pass him on the game\'s own pass: %s' % hits, [k for k, _f in hits], [1])
    secs2 = [obj(0x40020000 + k, 0) for k in range(8)]
    hits, sh = use(key + 8, secs2, him, his_shield, ())
    check('hitgroup pass: a second use later (its own key): hit once again', [k for k, _f in hits], [1])
    secs3 = [obj(0x40030000 + k, 0) for k in range(8)]
    hits, sh = use(key + 16, secs3, him, his_shield, {(1, t) for t in range(4)})
    check('hitgroup pass v3.3.3.1: his shield up for section 2\'s first 4 frames (it meets the shield), then down: his body '
          'is hit once, by section 3 (section 2 met his shield: the game keeps it off his body); cem12 never hit him: '
          '%s / shield %s' % (hits, sh), ([k for k, _f in hits], len(sh) >= 1), ([2], True))
    other = obj(0x10020000, 0)                          # another fighter's attack / an item's: never a member
    item = obj(0x40990000, 0)
    del met[:]
    for o in (other, item):
        e.call(PAIR_PASS, o['cont'], him['cont'], 1)
    check('hitgroup pass: another fighter\'s and an item\'s attack against the same fighter (hit by the group): the '
          'pass lets both through (not members: the game\'s own search)', len(met), 2)
    e.mu.hook_del(h)


def stub_ret(e, value):
    """a function returning value (lis / ori r3; blr)"""
    a = e.alloc(0x10, b'\0')
    e.mu.mem_write(a, struct.pack('>3I', 0x3C600000 | (value >> 16), 0x60630000 | (value & 0xFFFF), 0x4E800020))
    return a


def team_obj(e, team, owner, hits_self=0):
    """the team object a collision container keeps at +0x20 (0x02C0F180 calls its vt +0x44, +0x14 the team, +0x34 the
    owner)"""
    vt = e.alloc(0x60, b'\0')
    for o, v in ((0x14, team), (0x34, owner), (0x44, hits_self)):
        e.setw(vt + o, stub_ret(e, v & 0xFFFFFFFF))
    t = e.alloc(0x10, b'\0')
    e.setw(t, vt)
    return t


def hitpass_checks(e, var, syms, ent_of):
    """v3.3.4 (cem14; the user: "the cement blocks aren't breakable to opponents"): cem_hitpass over a collision manager's
    attack list (list 0: +4 / +8), each container an AttackModule + 8 (+0x14 type 0, +0x18 the object, +0x20 its team
    object; the AttackModule's +0x3C hitboxes of 0x84 at +0x40: +0x18 damage, +0x68 the node, +0x6C on, +0x74 the Part;
    a node's box +0x18 - +0x24, +0x3C on); the team test is the game's own 0x02C0F180 against the owner's hurt container
    (his HitModule [acc +0x58] + 8). A pillar, a slab and the stairs (real boxes), owned by slot 0"""
    mgr = e.alloc(0x40, b'\0')
    lst = e.alloc(0x100, b'\0')
    tick = syms['cem_frame']
    # the owner (slot 0): his hurt container, team 1
    own_id = 0x10000000
    ent = e.ents
    acc = e.w(ent + 0xC)
    if not acc:
        e.fighter(0, -900.0, 0.0)
        acc = e.w(ent + 0xC)
    e.mu.mem_write(ent + 0x1E, b'\x04')
    hm = e.alloc(0x80, b'\0')
    e.setw(acc + 0x58, hm)
    hurt = hm + 8
    e.setw(hurt + 0x14, 1)
    e.setw(hurt + 0x18, own_id)
    e.setw(hurt + 0x20, team_obj(e, 1, own_id))
    blocks = {}
    for name, op, box in (('pillar', 1, (100.0, 0.0, 130.0, 47.0)), ('slab', 3, (200.0, 10.0, 265.0, 16.5)),
                          ('stairs', 4, (300.0, 0.0, 340.0, 33.6))):
        wm = e.alloc(0x40, b'\0')
        for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), box):
            var(n, v, wm)
        var('CEM_OP', op, wm)
        var('CEM_DMG', 0, wm)                                       # its owner: slot 0
        blocks[name] = wm

    def attack(oid, team, owner, hbs, ff=0):
        """an attack container: hbs = [(damage, part, (cx, cy, r) or a box (x0, y0, x1, y1), on)]"""
        am = e.alloc(0x60, b'\0')
        cont = am + 8
        data = e.alloc(0x84 * len(hbs), b'\0')
        e.setw(cont + 0x14, 0)
        e.setw(cont + 0x18, oid)
        e.setw(cont + 0x20, team_obj(e, team, owner))
        e.mu.mem_write(cont + 0x26, bytes([ff]))
        e.setw(am + 0x3C, len(hbs))
        e.setw(am + 0x40, data)
        nodes = []
        for i, (dmg, part, shp, on) in enumerate(hbs):
            h = data + 0x84 * i
            node = e.alloc(0x50, b'\0')
            e.setf(h + 0x18, dmg)
            e.setw(h + 0x68, node)
            e.setw(h + 0x6C, 1 if on else 0)
            e.setw(h + 0x74, part)
            bx = (shp[0] - shp[2], shp[1] - shp[2], shp[0] + shp[2], shp[1] + shp[2]) if len(shp) == 3 else shp
            for k, v in enumerate(bx):
                e.setf(node + 0x18 + 4 * k, v)
            e.mu.mem_write(node + 0x3C, b'\x01' if on else b'\x00')
            nodes.append((h, node))
        return dict(cont=cont, nodes=nodes)

    def run(*atts):
        e.setw(tick, e.w(tick) + 1)
        for i, a in enumerate(atts):
            e.setw(lst + 4 * i, a['cont'])
        e.setw(mgr + 4, lst)
        e.setw(mgr + 8, lst + 4 * len(atts))
        e.call(syms['cem_hitpass'], mgr)
        return {n: (var('CEM_DMG', None, wm), var('CEM_DMG_OWN', None, wm)) for n, wm in blocks.items()}

    def off(a, on=False):
        for h, node in a['nodes']:
            e.setw(h + 0x6C, 1 if on else 0)
            e.mu.mem_write(node + 0x3C, b'\x01' if on else b'\x00')
    opp = 0x10010000
    jab = attack(opp, 2, opp, [(3.0, 0, (98.0, 10.0, 4.0), 1)])
    got = [run(jab)['pillar'][0] for _ in range(3)]
    off(jab)
    got.append(run(jab)['pillar'][0])
    off(jab, True)
    got.append(run(jab)['pillar'][0])
    check('hitpass v3.3.4: an opponent\'s jab (3 %%, a sphere r 4 over the pillar\'s left side) hurts it once while its '
          'hitbox stays out, again after a frame without it: %s' % got, got, [3.0, 0.0, 0.0, 0.0, 3.0])
    off(jab)
    run(jab)
    corner = attack(opp, 2, opp, [(3.0, 0, (97.0, 50.0, 4.0), 1)])
    check('hitpass: a sphere whose box meets the pillar\'s top-left corner but whose circle doesn\'t (4.24 from it): no '
          'hit', run(corner)['pillar'][0], 0.0)
    smash = attack(opp, 2, opp, [(15.0, 0, (125.0, 30.0, 8.0), 1), (12.0, 0, (128.0, 30.0, 6.0), 1),
                                 (10.0, 1, (126.0, 20.0, 5.0), 1)])
    r = [run(smash)['pillar'][0] for _ in range(2)]
    check('hitpass: a smash: two hitboxes of one Part (15, 12) hit once (the lower id\'s 15), a hitbox of another Part '
          '(10) on its own: %s' % r, r, [25.0, 0.0])
    off(smash)
    run()
    shot = attack(0x40050000, 2, opp, [(6.0, 0, (210.0, 18.0, 3.0), 1)])
    got = run(shot)
    check('hitpass: an opponent\'s projectile (a weapon\'s container, its team / owner the opponent\'s) hurts the slab it '
          'meets (its top), nothing else: %s' % got, (got['slab'], got['pillar'], got['stairs']), ((6.0, 0.0), (0.0, 0.0),
                                                                                                    (0.0, 0.0)))
    check('hitpass: the hit point (CEM_HIT_X / Y): the hitbox\'s centre put into the slab', (var('CEM_HIT_X', None,
          blocks['slab']), var('CEM_HIT_Y', None, blocks['slab'])), (210.0, 16.5))
    off(shot)
    run()
    over = attack(opp, 2, opp, [(5.0, 0, (320.0, 20.0, 1.5), 1)])                 # the line at x 320: y 16.8
    under = attack(opp, 2, opp, [(5.0, 0, (330.0, 22.0, 2.0), 1)])                # x 330: y 25.2 (over: 20 - 24)
    got = (run(over)['stairs'][0], run(under)['stairs'][0])
    check('hitpass: the stairs: a hitbox over their line (y 18.5 - 21.5 over 16.8) misses, one on the band under it (20 '
          '- 24 at 25.2) hits: %s' % (got,), got, (0.0, 5.0))
    off(over)
    off(under)
    run()
    mine = attack(own_id, 1, own_id, [(8.0, 0, (110.0, 40.0, 5.0), 1)])
    got = run(mine)['pillar']
    check('hitpass: his own attack (his own object\'s container) is CEM_DMG_OWN (his MSC: x 2), not CEM_DMG: %s' % (got,),
          got, (0.0, 8.0))
    off(mine)
    run()
    mate = attack(0x10020000, 1, 0x10020000, [(9.0, 0, (110.0, 30.0, 5.0), 1)])
    ball = attack(0x40060000, 1, own_id, [(5.0, 0, (110.0, 20.0, 5.0), 1)])
    got = run(mate, ball)['pillar']
    check('hitpass: a teammate\'s attack (friendly fire off: the game\'s team test 0x02C0F180 skips him) and his own '
          'ball (owner him) do nothing: %s' % (got,), got, (0.0, 0.0))
    off(mate)
    off(ball)
    run()
    mate_ff = attack(0x10020000, 1, 0x10020000, [(9.0, 0, (110.0, 30.0, 5.0), 1)], ff=1)
    check('hitpass: a teammate\'s attack with friendly fire on (the container\'s +0x26) hurts it', run(mate_ff)['pillar'],
          (9.0, 0.0))
    off(mate_ff)
    run()
    wide = attack(opp, 2, opp, [(7.0, 0, (90.0, 5.0, 210.0, 12.0), 1)])           # a long capsule's box over both
    got = run(wide)
    check('hitpass: one hitbox over two blocks hurts each once: %s' % ((got['pillar'][0], got['slab'][0]),),
          (got['pillar'][0], got['slab'][0]), (7.0, 7.0))
    off(wide)
    run()
    idle = attack(opp, 2, opp, [(7.0, 0, (110.0, 20.0, 5.0), 0), (0.0, 1, (110.0, 20.0, 5.0), 1)])
    check('hitpass: a hitbox not out (+0x6C 0) and a 0-damage one (a windbox, his blocks\' detector): nothing',
          run(idle)['pillar'], (0.0, 0.0))
    jab2 = attack(opp, 2, opp, [(3.0, 0, (98.0, 10.0, 4.0), 1)])
    e.setw(tick, e.w(tick) + 1)
    e.setw(lst, jab2['cont'])
    e.setw(mgr + 4, lst)
    e.setw(mgr + 8, lst + 4)
    e.call(syms['cem_pair_hook'], mgr, until=C.PAIR_UPDATE)
    r3 = e.r(3)
    check('hitpass: the hook (cem_pair_hook) runs the pass, then goes on to the game\'s pair pass with r3 the manager',
          (var('CEM_DMG', None, blocks['pillar']), r3), (3.0, mgr))
    for wm in blocks.values():
        var('CEM_OP', 0, wm)
    check('hitpass: the blocks removed: their entries free', [ent_of(wm) for wm in blocks.values()], [0, 0, 0])


def sweep_place_checks(e, var, syms, ent_of):
    """v3.3.4 (cem14; the user: "throwing a pillar projectile into a pillar while another one is forming results in a 2nd
    pillar being made inside of the first one"): CEM_SWEEP (a ball's step against the live boxes, a start inside one
    included) and CEM_FINAL / CEM_PLACE (a new block moved out of the others' full size)"""
    box = e.alloc(0x40, b'\0')
    for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), (500.0, 0.0, 530.0, 40.0)):
        var(n, v, box)
    var('CEM_OP', 1, box)
    slab = e.alloc(0x40, b'\0')
    for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), (400.0, 10.0, 465.0, 16.5)):
        var(n, v, slab)
    var('CEM_OP', 3, slab)

    def sweep(x0, y0, x1, y1, mode=1):
        b = e.alloc(0x40, b'\0')
        for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), (x0, y0, x1, y1)):
            var(n, v, b)
        var('CEM_SWEEP', mode, b)
        r = (var('CEM_SWEEP', None, b),) + tuple(var(n, None, b) for n in ('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'))
        var('CEM_OP', 0, b)
        return r, ent_of(b)
    got = [sweep(515, 60, 515, 30), sweep(515, 20, 515, 15), sweep(510, 20, 514, 20), sweep(526, 30, 534, 34),
           sweep(600, 20, 600, 0)]
    check('sweep v3.3.4: from above onto the box (11 floor at (515, 40), 2/3 of the step); a start inside it falling: its '
          'top, where it came in (fraction 0); inside moving right: its left side (12, normal -1); inside moving out '
          'of its right side: the left side it came in through; nothing in the way: 0. The ball\'s entry freed: %s' % got,
          got, [((11.0, 515.0, 40.0, 0.0, 0.6667), 0), ((11.0, 515.0, 40.0, 0.0, 0.0), 0),
                ((12.0, 500.0, 20.0, -1.0, 0.0), 0), ((12.0, 500.0, 17.0, -1.0, 0.0), 0),
                ((0.0, 0.0, 0.0, 0.0, 0.0), 0)])
    got = [sweep(430, 30, 430, 0, 1)[0][:3], sweep(430, 30, 430, 0, 3)[0][:3], sweep(430, 0, 430, 30, 1)[0][:3]]
    check('sweep: the slab: falling onto its drop-through top passes (mode 1), met with mode 3 (falling, the ball\'s '
          'line test\'s own rule); rising into its solid underside: a ceiling (13): %s' % got, got,
          [(0.0, 0.0, 0.0), (11.0, 430.0, 16.5), (13.0, 430.0, 10.0)])
    var('CEM_OP', 0, box)
    var('CEM_OP', 0, slab)

    def final(x0, y0, x1, y1, fam=0):
        b = e.alloc(0x40, b'\0')
        for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), (x0, y0, x1, y1)):
            var(n, v, b)
        var('CEM_FINAL', fam, b)
        return b

    def place(x0, y0, x1, y1, base, way, fam=None):
        b = e.alloc(0x40, b'\0')
        for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), (x0, y0, x1, y1)):
            var(n, v, b)
        if fam is not None:
            var('CEM_FINAL', fam, b)
        var('CEM_PLACE', base + 8 * way, b)
        return (var('CEM_PLACE', None, b),) + tuple(var(n, None, b) for n in ('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1')), b
    old = final(600, 0, 631, 47)
    made = [old]
    r1, b1 = place(605, 20, 636, 67, 3, 5)        # its ball straight down onto the growing one's top (20 now)
    r2, b2 = place(590, 0, 621, 47, 3, 9)         # its ball flying right (0 degrees) onto the floor overlapping it
    r3, b3 = place(620, 0, 651, 47, 3, 1)         # its ball flying left (180) onto the floor overlapping its right half
    made += [b1, b2, b3]
    check('place v3.3.4: a pillar asked inside a growing one\'s full size (600 - 631, 0 - 47): its ball from above -> '
          'moved onto its full top (2: 47 - 94); a ball from the left onto the floor overlapping it -> beside it on '
          'the left (569 - 600); one from the right -> on the right (631 - 662): %s' % ([r1, r2, r3],), [r1, r2, r3],
          [(2.0, 605.0, 47.0, 636.0, 94.0), (2.0, 569.0, 0.0, 600.0, 47.0), (2.0, 631.0, 0.0, 662.0, 47.0)])
    r4, b4 = place(700, 0, 731, 47, 3, 5)
    made.append(b4)
    check('place: nothing in the way: placed as it is (1)', r4, (1.0, 700.0, 0.0, 731.0, 47.0))
    r5, b5 = place(640, 30, 671, 77, 3, 5)
    made.append(b5)
    check('place: the placed blocks\' full sizes count too (the one moved right, 631 - 662): onto its top', r5,
          (2.0, 640.0, 47.0, 671.0, 94.0))
    wa = final(800, 0, 826.9, 32.6, fam=17)
    made.append(wa)
    r6, b6 = place(820, 0, 846.9, 32.6, 3, 0, fam=17)
    r7, b7 = place(820, 0, 846.9, 32.6, 3, 0, fam=18)
    made += [b6, b7]
    check('place: a wall section of the same use (its family) beside one it overlaps: as it is; of another use (no ball: '
          'its growth, up): onto its top (eighths of a unit: 32.6 -> 32.625): %s' % ([r6, r7],), list(r6 + r7),
          [1.0, 820.0, 0.0, 846.9, 32.6, 2.0, 820.0, 32.625, 846.9, 65.225], tol=0.02)
    row = [final(1000 - 31 * k, 0, 1031 - 31 * k, 47) for k in range(7)]
    made += row
    r8, b8 = place(1010, 0, 1041, 47, 3, 9)
    made.append(b8)
    check('place: a ball from the left into a row of 7 blocks: moved left past one after another, still inside after 6 '
          'moves: refused (3)', r8[0], 3.0)
    for b in made:
        var('CEM_OP', 0, b)
    r9, b9 = place(605, 20, 636, 67, 3, 5)
    var('CEM_OP', 0, b9)
    check('place: the blocks gone (CEM_OP 0: their entries freed): nothing in the way any more', r9[0], 1.0)


def platform_checks(e, var, syms, ent_of, mgr, ray):
    """v3.3.5 (cem15; the user: "make cement formable over platforms and follow the platform", "If the platform
    disappears, the block should break as if it wasn't on the ground"): CEM_PLAT / CEM_PDX / CEM_PDY on the game's own
    ground code: the line under a block found by the game's line query (drop-through lines in, its own passed over),
    its move each frame by the game's vertex moves and by the handle pass (a moving stage platform: 0x02D59F6C pivot,
    0x02D59E40 position, 0x02D4A758 the manager's handle pass), the line gone when its ground is removed (switched off),
    a block on a block, a block on a wall, the stairs (a ramp) by their higher end, its full size moved with it"""
    def mk(kind, b, wm=None):
        wm = wm or e.alloc(0x40, b'\0')
        for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), b):
            var(n, v, wm)
        var('CEM_OP', kind, wm)
        return wm

    def rd(wm):
        return tuple(round(v, 3) + 0.0 for v in (var('CEM_PLAT', None, wm), var('CEM_PDX', None, wm),
                                                  var('CEM_PDY', None, wm)))

    plat = mk(2, (700.0, 50.0, 760.0, 50.0))                    # a drop-through platform (its line at 50.25: a
    blk = mk(1, (720.02, 50.27, 729.98, 80.0))                   # platform's box is 0.25 tall at least, the line its
                                                                 # top); a pillar standing on it (the MSC's inset)
    var('CEM_PLAT', 1, blk)
    got = [rd(blk)]

    mk(2, (703.0, 51.0, 763.0, 51.0), plat)                      # the platform moved (+3, +1): the game's vertex moves
    got.append(rd(blk))
    mk(2, (703.0, 51.0, 763.0, 51.0), plat)                      # not moved
    got.append(rd(blk))
    mk(2, (701.5, 49.5, 761.5, 49.5), plat)
    got.append(rd(blk))
    check('platform: a pillar on a drop-through platform finds it (1, no move yet), then reads its moves: +3 +1, none, '
          '-1.5 -1.5: %s' % got, got, [(1.0, 0.0, 0.0), (1.0, 3.0, 1.0), (1.0, 0.0, 0.0), (1.0, -1.5, -1.5)])
    # its full size moves with it (CEM_FINAL, in eighths)
    fb = mk(1, (705.02, 49.77, 709.98, 60.0))
    var('CEM_FINAL', 0, fb)
    var('CEM_PLAT', 1, fb)
    rd(fb)
    mk(2, (705.5, 51.5, 765.5, 51.5), plat)
    m = rd(fb)
    x = ent_of(fb)
    fin = [struct.unpack('>h', bytes(e.mu.mem_read(syms['cem_xt'] + 20 * ((x - syms["cem_tab"]) // 0x40) + 8 + 2 * k,
                                                   2)))[0] / 8.0 for k in range(4)]
    check('platform: the block\'s full size moves with it (+4, +2: %s): %s' % (m, fin), fin, [709.0, 51.75, 714.0, 62.0],
          tol=0.13)
    # the read that finds the line puts the face back on it: a pillar made 0.6 under a platform's line (a contact a
    # frame old on a rising platform) and one 0.9 over another's: moved +0.6 / -0.9 (to 0.02 off it); 0.05 off: as is
    sn = [mk(1, (735.02, 51.77 - 0.6, 739.98, 70.0)), mk(1, (745.02, 51.77 + 0.9, 749.98, 70.0)),
          mk(1, (755.02, 51.77 + 0.05, 759.98, 70.0))]
    got = []
    for wm in sn:
        var('CEM_PLAT', 1, wm)
        got.append(rd(wm))
    check('platform: found 0.6 under / 0.9 over its line: snapped back onto it (+0.6 / -0.9), 0.05 off: left: %s' % got,
          got, [(1.0, 0.0, 0.6), (1.0, 0.0, -0.9), (1.0, 0.0, 0.0)])
    for wm in sn:
        var('CEM_OP', 0, wm)
    # a block on that block: found through the lower block's top (cement), its moves are the lower one's
    top = mk(1, (722.02, 80.02, 727.98, 90.0))
    var('CEM_PLAT', 1, top)
    a = rd(top)
    mk(1, (724.02, 52.02, 733.98, 82.0), blk)                    # the lower pillar carried (+4, +2) by its MSC
    b_ = rd(top)
    check('platform: a block on a block: found on the lower one\'s top, carried by its moves: %s %s' % (a, b_),
          [a, b_], [(1.0, 0.0, 0.0), (1.0, 4.0, 2.0)])
    # the handle pass (how every stage platform moves: pivot, position, the manager's pass)
    h = e.w(ent_of(plat) + 4)
    pv = e.alloc(0x10, b'\0')
    hp = None
    try:
        e.call(0x02D59F6C, h, pv, count=2000000)                # the pivot at its position (0, 0): offsets = vertices
        e.call(0x02D4A758, mgr, count=5000000)
        e.setf(pv, 5.0)
        e.setf(pv + 4, -2.0)
        from unicorn.ppc_const import UC_PPC_REG_FPR2, UC_PPC_REG_FPR3
        e.mu.reg_write(UC_PPC_REG_FPR1, f2d(0.0))
        e.mu.reg_write(UC_PPC_REG_FPR2, f2d(1.0))
        e.mu.reg_write(UC_PPC_REG_FPR3, f2d(1.0))
        e.call(0x02D59E40, h, pv, count=2000000)                # position (5, -2), rotation 0, scale 1
        e.call(0x02D4A758, mgr, count=5000000)
        g_ = e.w(h)
        v_ = e.w(g_ + 0x3C)
        print('   (the platform\'s vertices after the handle pass: (%.2f, %.2f) - (%.2f, %.2f))' % (
            e.fl(v_ + 8), e.fl(v_ + 0xC), e.fl(e.w(v_ + 4) + 8), e.fl(e.w(v_ + 4) + 0xC)))
        hp = rd(blk)
    except Exception as ex:                                     # noqa: BLE001
        print('   (the handle pass not run here: %s)' % ex)
    check('platform: moved by the handle pass (how stage platforms move: pivot, then position (5, -2); the pass put '
          'its line at y 49.75): the first pillar (last read before the +4 +2 move) reads both moves since: +9 +0.25: '
          '%s' % (hp,), hp, (1.0, 9.0, 0.25), tol=0.3)
    check('ray: the platform is where the handle pass put it (the ray meets it at y 49.5)', ray(740, 60, 740, 40) or (),
          (740.0, 49.6), tol=0.35)
    # the platform removed (its ground off at once): gone (2), sticky; the block on the block: gone too
    var('CEM_OP', 0, plat)
    got = [rd(blk), rd(blk), rd(fb)]
    check('platform: removed (its ground switched off): the pillars read 2 (gone), every read after too: %s' % got,
          got, [(2.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 0.0, 0.0)])
    # a block on a wall (way 2: its left face against a wall) and nothing found (floating: 0 each read, given up)
    wall = mk(1, (800.0, 0.0, 810.0, 100.0))
    side = mk(1, (810.02, 40.0, 830.0, 46.0))
    var('CEM_PLAT', 2, side)
    a = rd(side)
    mk(1, (800.0, 3.0, 810.0, 103.0), wall)
    b_ = rd(side)
    fl = mk(1, (900.0, 40.0, 910.0, 60.0))
    var('CEM_PLAT', 1, fl)
    c = [rd(fl)[0] for _ in range(70)]
    check('platform: a block on a wall (way 2) follows it (+0 +3); a floating one reads 0 (looked for 60 reads, then '
          'not): %s %s %s' % (a, b_, set(c)), [a, b_, set(c)], [(1.0, 0.0, 0.0), (1.0, 0.0, 3.0), {0.0}])
    # the stairs (a ramp, CEM_OP 4): found from their higher end (descending stairs: his feet on a platform)
    p2 = mk(2, (1000.0, 30.0, 1100.0, 30.0))
    st = mk(4, (1050.0, 30.05, 1020.0, 4.88))                   # descending from (1050, 30) down to the left
    var('CEM_PLAT', 1, st)
    a = rd(st)
    mk(2, (1002.0, 30.0, 1102.0, 30.0), p2)
    b_ = rd(st)
    check('platform: descending stairs from a platform: found by their higher end (on the platform, not the air under '
          'their foot), carried: %s %s' % (a, b_), [a, b_], [(1.0, 0.0, 0.0), (1.0, 2.0, 0.0)])
    # a teleport (more than 40 in a frame): gone
    mk(2, (1202.0, 30.0, 1302.0, 30.0), p2)
    check('platform: its line jumping 200 in a frame: gone (2)', rd(st)[0], 2.0)
    # CEM_PLAT 0: forgotten; an object's entry freed: its platform cleared with it
    var('CEM_PLAT', 0, side)
    check('platform: CEM_PLAT 0: nothing (0)', rd(side), (0.0, 0.0, 0.0))
    for wm in (blk, fb, top, wall, side, fl, p2, st):
        var('CEM_OP', 0, wm)
    check('platform: the entries freed (and their platforms with them)', [ent_of(wm) for wm in (blk, side, st)],
          [0, 0, 0])


def tilt_checks(e, var, syms, ent_of, mgr, ray, verts, lines):
    """v3.3.6 (cem16; the user: "Pillars, walls, and slabs should all follow the slope of whatever it is made on"):
    CEM_TILT / CEM_PIVX / CEM_PIVY on the game's own ground code: a box turned about its pivot (its vertices, its lines'
    normals and floor / wall / ceiling attributes), grown by vertex moves; the ray meets its turned faces; the safety
    pass in its frame (a rider lifted along its normal, one inside pushed out of its turned side); the hit test (the
    game's hitbox box against the turned box); the balls' sweep (the turned top a floor, a side a wall, its normal);
    the full-size placement (the separating axis test, moved back along the ball's way); a tilted pillar on a sloped
    moving line (found along its turned way, carried, snapped along its normal); tilt 0 as before"""
    import math

    def rot(px, py, a, x, y):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        return (round(px + c * (x - px) - s_ * (y - py), 2), round(py + s_ * (x - px) + c * (y - py), 2))

    def mk(kind, b, wm=None, tilt=None, piv=None):
        wm = wm or e.alloc(0x40, b'\0')
        if tilt is not None:
            var('CEM_TILT', tilt, wm)
            var('CEM_PIVX', piv[0], wm)
            var('CEM_PIVY', piv[1], wm)
        for n, v in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), b):
            var(n, v, wm)
        var('CEM_OP', kind, wm)
        return wm

    def gnd(wm):
        return e.w(e.w(ent_of(wm) + 4))

    # a 20-degree slope (a ramp line from (2000, 0) up to the right) and a pillar on it at x 2050, tilted +20 (its
    # normal (-sin 20, cos 20): counter-clockwise), its pivot its base point on the slope
    t20 = math.tan(math.radians(20))
    slope = mk(4, (2000.0, 0.0, 2100.0, 100.0 * t20))
    px, py = 2050.0, 50.0 * t20
    loc = (px - 15.47, py + 0.02, px + 15.47, py + 47.0)
    pil = mk(1, loc, tilt=20.0, piv=(px, py))
    g = gnd(pil)
    want = [rot(px, py, 20, x, y) for x, y in ((loc[0], loc[1]), (loc[0], loc[3]), (loc[2], loc[3]), (loc[2], loc[1]),
                                               (loc[0], loc[1]))]
    got = [(round(v[0], 2), round(v[1], 2)) for v in verts(g)]
    check('tilt v3.3.6: a pillar tilted +20 about its base on a 20-degree slope: its 5 vertices the upright box turned '
          'about the pivot: %s' % got, got, want, tol=0.02)
    ln = lines(g)
    a20 = math.radians(20)
    check('tilt: its lines\' attributes and normals turned (left side a wall 0x200, the top a floor 0x800, right side '
          '0x100, the bottom a ceiling 0x400): %s' % ln, [(l_[0], l_[2], l_[3]) for l_ in ln],
          [('200', round(-math.cos(a20), 3), round(-math.sin(a20), 3)), ('800', round(-math.sin(a20), 3),
           round(math.cos(a20), 3)), ('100', round(math.cos(a20), 3), round(math.sin(a20), 3)),
           ('400', round(math.sin(a20), 3), round(-math.cos(a20), 3))], tol=0.002)
    check('tilt: read back: CEM_TILT 20, the pivot, the box as written (upright, local)',
          [var('CEM_TILT', None, pil), var('CEM_PIVX', None, pil), var('CEM_PIVY', None, pil),
           var('CEM_Y1', None, pil)], [20.0, px, round(py, 4), py + 47.0], tol=0.001)
    # the ray (the game's line query) meets its top along its normal, its right side from the right
    tc = rot(px, py, 20, px, py + 47.0)
    nx, ny = -math.sin(a20), math.cos(a20)
    r1 = ray(tc[0] + 10 * nx, tc[1] + 10 * ny, tc[0] - 5 * nx, tc[1] - 5 * ny)
    sc = rot(px, py, 20, px + 15.47, py + 20.0)
    r2 = ray(sc[0] + 10 * math.cos(a20), sc[1] + 10 * math.sin(a20), sc[0] - 5 * math.cos(a20),
             sc[1] - 5 * math.sin(a20))
    check('tilt: the ray meets its turned top at its middle %s and its turned right side %s: %s %s' % (tc, sc, r1, r2),
          [r1, r2], [(round(tc[0], 1), round(tc[1], 1)), (round(sc[0], 1), round(sc[1], 1))], tol=0.15)
    # grown (a vertex move each frame): the top moved along its normal
    loc2 = loc[:3] + (py + 60.0,)
    mk(1, loc2, pil, tilt=20.0, piv=(px, py))
    v = verts(g)
    check('tilt: grown to 60: the top corners moved along its normal (previous = the old ones: riders carried)',
          [(round(v[1][0], 2), round(v[1][1], 2)), (round(v[1][2], 2), round(v[1][3], 2))],
          [rot(px, py, 20, loc[0], py + 60.0), rot(px, py, 20, loc[0], py + 47.0)], tol=0.02)
    # 40 degrees: the top still a floor, the sides walls (the dominant axis), the bottom a ceiling
    p40 = mk(1, (3000 - 15.0, 0.02, 3000 + 15.0, 47.0), tilt=-40.0, piv=(3000.0, 0.0))
    check('tilt: -40 (clockwise): the top a floor, the sides walls, the bottom a ceiling: %s' % [l_[0] for l_ in
          lines(gnd(p40))], [l_[0] for l_ in lines(gnd(p40))], ['200', '800', '100', '400'])
    # the safety pass in its frame: a fighter standing on its top as it grows is lifted along its normal; one inside
    # it near its base is pushed out of its nearer turned side
    top_l = (px + 5.0, py + 60.0 + 0.01)
    on = rot(px, py, 20, *top_l)
    pm = e.fighter(5, on[0], on[1])
    mk(1, loc[:3] + (py + 70.0,), pil, tilt=20.0, piv=(px, py))
    qv = (2500.0, 0.0)                              # another tilted pillar made with a fighter 2 beside its right side
    ins = rot(qv[0], qv[1], 20, qv[0] + 15.47 + 2.0, qv[1] + 5.0)
    pm2 = e.fighter(6, ins[0], ins[1])
    side = mk(1, (qv[0] - 15.47, qv[1] + 0.02, qv[0] + 15.47, qv[1] + 30.0), tilt=20.0, piv=qv)
    got = [(round(e.fl(pm + 0x10), 2), round(e.fl(pm + 0x14), 2)), (round(e.fl(pm2 + 0x10), 2),
                                                                      round(e.fl(pm2 + 0x14), 2))]
    check('tilt: the safety pass in its frame: a rider on the top (grown 60 -> 70) lifted along its normal to its new '
          'top %s; a new tilted pillar made with a fighter 2 beside its turned right side: he is put 4 out of it along '
          'its turned normal %s: %s' % (rot(px, py, 20, px + 5.0, py + 70.05),
                                       rot(qv[0], qv[1], 20, qv[0] + 15.47 + 4.0, qv[1] + 5.0), got),
          got, [rot(px, py, 20, px + 5.0, py + 70.05), rot(qv[0], qv[1], 20, qv[0] + 15.47 + 4.0, qv[1] + 5.0)],
          tol=0.03)
    var('CEM_OP', 0, side)
    e.mu.mem_write(e.ents + 0x76B0 * 5 + 0x1E, bytes([0]))
    e.mu.mem_write(e.ents + 0x76B0 * 6 + 0x1E, bytes([0]))
    # the hit test (the hit pass's box against the block): a hitbox over its turned top hits it (the point on it);
    # the same hitbox where the upright box's corner would be (outside the turned one) misses
    ent = ent_of(pil)
    nb = e.alloc(0x20, b'\0')
    hp = e.alloc(0x10, b'\0')

    def hit(cx, cy, r):
        for k, v_ in enumerate((cx - r, cy - r, cx + r, cy + r)):
            e.setf(nb + 4 * k, v_)
        ok = e.call(syms['cem_hit_box'], ent, nb, hp, hp + 4)
        return ok, (round(e.fl(hp), 2), round(e.fl(hp + 4), 2))
    tp = rot(px, py, 20, px, py + 72.0)
    h1 = hit(tp[0], tp[1], 3.0)
    corner = (px + 15.47 - 1.0, py + 69.0)          # inside the upright box's top right, outside the turned one
    h2 = hit(corner[0], corner[1], 1.0)
    check('tilt: the hit test: a round hitbox 2 over the turned top hits at the top %s; one inside the upright box\'s '
          'corner but outside the turned box misses: %s %s' % (rot(px, py, 20, px, py + 70.0), h1, h2),
          [h1[0], h1[1], h2[0]], [1, rot(px, py, 20, px, py + 70.0), 0], tol=0.05)
    # the sweep: a ball falling straight down onto the turned top: a floor (11) at the top's line, its normal X; a ball
    # flying left into its turned right side: a wall (12), normal X cos 20
    def sweep(x0, y0, x1, y1, mode=1):
        b = e.alloc(0x40, b'\0')
        for n, v_ in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), (x0, y0, x1, y1)):
            var(n, v_, b)
        var('CEM_SWEEP', mode, b)
        r = (var('CEM_SWEEP', None, b),) + tuple(var(n, None, b) for n in ('CEM_X0', 'CEM_Y0', 'CEM_X1'))
        var('CEM_OP', 0, b)
        return r
    xs = px - 25.0                                  # the top over x: the turned top line's height there
    tl0, tl1 = rot(px, py, 20, loc[0], py + 70.0), rot(px, py, 20, loc[2], py + 70.0)
    yt = tl0[1] + (tl1[1] - tl0[1]) * (xs - tl0[0]) / (tl1[0] - tl0[0])
    s1 = sweep(xs, yt + 10.0, xs, yt - 10.0)
    sm = rot(px, py, 20, px + 15.47, py + 30.0)
    s2 = sweep(sm[0] + 20.0, sm[1], sm[0] - 5.0, sm[1])
    check('tilt: the sweep: falling onto the turned top: a floor (11) at (%.2f, %.2f), normal X -sin 20; flying left '
          'into the turned right side: a wall (12) at %s, normal X cos 20: %s %s' % (xs, yt, sm, s1, s2),
          [s1, s2], [(11.0, round(xs, 2), round(yt, 2), round(-math.sin(a20), 4)),
                     (12.0, sm[0], sm[1], round(math.cos(a20), 4))], tol=0.03)
    # the full-size placement: a tilted pillar's full size; a new upright pillar asked overlapping it, its ball from
    # above (way 5: straight down): moved back up (along the way) until clear of the turned box (separating axes);
    # then one tilted the same, its ball from the right (way 9 back: -X): moved right out of it, its pivot with it
    var('CEM_FINAL', 0, pil)                           # its full size: its box now (local: py + 70)
    def place(b, base, way, tilt=None, piv=None):
        wm = e.alloc(0x40, b'\0')
        if tilt is not None:
            var('CEM_TILT', tilt, wm)
            var('CEM_PIVX', piv[0], wm)
            var('CEM_PIVY', piv[1], wm)
        for n, v_ in zip(('CEM_X0', 'CEM_Y0', 'CEM_X1', 'CEM_Y1'), b):
            var(n, v_, wm)
        var('CEM_PLACE', base + 8 * way, wm)
        return (var('CEM_PLACE', None, wm),) + tuple(var(n, None, wm) for n in ('CEM_X0', 'CEM_Y0', 'CEM_X1',
                                                                                 'CEM_Y1', 'CEM_PIVX', 'CEM_PIVY')), wm

    def corners(b, a, pv):
        return [rot(pv[0], pv[1], a, x, y) for x, y in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3]))]

    def sep(qa, qb):                                 # the overlap along the 4 axes (the least: <= 0.25 is apart)
        axes = []
        for q in (qa, qb):
            for i in range(2):
                dx, dy = q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]
                n_ = math.hypot(dx, dy)
                axes.append((-dy / n_, dx / n_))
        best = 1e9
        for ax, ay in axes:
            pa = [x * ax + y * ay for x, y in qa]
            pb = [x * ax + y * ay for x, y in qb]
            best = min(best, min(max(pa) - min(pb), max(pb) - min(pa)))
        return best
    fin_q = corners([round(v_ * 8) / 8 for v_ in (loc[0], loc[1], loc[2], py + 70.0)], 20, (px, py))  # (eighths)
    nbx = (px - 10.0, py + 40.0, px + 21.0, py + 87.0)
    r1, w1 = place(nbx, 3, 5)
    q1 = corners(r1[1:5], 0, (0, 0))
    check('tilt: an upright pillar asked in the tilted one\'s full size, its ball from above: moved straight up (2) '
          'until clear (overlap %.3f, flush) and no further than that: %s' % (sep(q1, fin_q), r1[:5]),
          (r1[0], r1[1], r1[3], abs(sep(q1, fin_q)) < 0.02), (2.0, nbx[0], nbx[2], True), tol=0.01)
    var('CEM_OP', 0, w1)
    pv2 = (px + 20.0, py + 20.0 * t20)
    b2 = (pv2[0] - 15.47, pv2[1], pv2[0] + 15.47, pv2[1] + 47.0)
    r2, w2 = place(b2, 3, 1, tilt=20.0, piv=pv2)    # its ball flying left (way 1: 180 degrees): moved back right
    q2 = corners(r2[1:5], 20, r2[5:7])
    mv = (r2[5] - pv2[0], r2[6] - pv2[1])
    check('tilt: a tilted pillar asked overlapping it, its ball flying left: moved back right (2), its box and pivot '
          'alike (%s), flush with it (%.3f): %s' % (mv, sep(q2, fin_q), r2),
          (r2[0], round(mv[1], 3), mv[0] > 0, abs(sep(q2, fin_q)) < 0.02, round(r2[1] - b2[0] - mv[0], 3)),
          (2.0, 0.0, True, True, 0.0), tol=0.01)
    var('CEM_OP', 0, w2)
    r3, w3 = place((px + 60.0, py, px + 90.0, py + 47.0), 3, 5, tilt=20.0, piv=(px + 75.0, py))
    check('tilt: one asked clear of it: placed as it is (1)', r3[0], 1.0)
    var('CEM_OP', 0, w3)
    # a tilted pillar on a sloped line that moves (a ramp moved by vertex moves): found along its turned way (down its
    # normal, from its base's middle), carried by the line's moves; one made 0.6 off the slope (along its normal):
    # snapped back along its normal
    var('CEM_OP', 0, pil)
    var('CEM_OP', 0, p40)
    ms = mk(4, (4000.0, 0.0, 4100.0, 100.0 * t20))
    qx, qy = 4050.0, 50.0 * t20
    pt = mk(1, (qx - 15.45, qy + 0.02, qx + 15.45, qy + 47.0), tilt=20.0, piv=(qx, qy))
    var('CEM_PLAT', 1, pt)

    def rd(wm):
        return tuple(round(v_, 3) + 0.0 for v_ in (var('CEM_PLAT', None, wm), var('CEM_PDX', None, wm),
                                                    var('CEM_PDY', None, wm)))
    a = rd(pt)
    mk(4, (4002.0, 1.0, 4102.0, 1.0 + 100.0 * t20), ms)
    b_ = rd(pt)
    off = 0.6                                       # 0.6 off the moved line along its normal (the MSC's inset 0.02 on)
    ox_, oy_ = qx + 32.0 + off * (-math.sin(a20)), qy + 30.0 * t20 + 1.0 + off * math.cos(a20)
    p6 = mk(1, (ox_ - 15.45, oy_ + 0.02, ox_ + 15.45, oy_ + 47.0), tilt=20.0, piv=(ox_, oy_))
    var('CEM_PLAT', 1, p6)
    c_ = rd(p6)
    check('tilt: a tilted pillar on a moving 20-degree line: found (1) down its turned way, carried +2 +1 by the line\'s '
          'move; one made 0.6 off the slope along its normal: snapped back along it (%s): %s %s %s' % (
              (round(0.6 * math.sin(a20), 3), round(-0.6 * math.cos(a20), 3)), a, b_, c_),
          [a, b_, c_], [(1.0, 0.0, 0.0), (1.0, 2.0, 1.0), (1.0, round(0.6 * math.sin(a20), 3),
                                                            round(-0.6 * math.cos(a20), 3))], tol=0.02)
    # v3.3.6: a block sunk in its line by less than the 0.1 snap (made a frame late on a line moving across itself) is
    # snapped too (cem15 left it: its support probes, 0.01 over its base, started under the line and it broke); one
    # floating as much is left (a ball's contact sits ~0.08 off its line)
    fl_ = mk(4, (6000.0, 0.0, 6100.0, 0.0))
    sk = [mk(1, (6020.02, 0.02 - 0.05, 6030.0, 30.0)), mk(1, (6040.02, 0.02 + 0.05, 6050.0, 30.0))]
    got = []
    for wm in sk:
        var('CEM_PLAT', 1, wm)
        got.append(rd(wm))
    tk = mk(1, (6070.0 - 15.45, 0.02 - 0.05, 6070.0 + 15.45, 30.0), tilt=10.0, piv=(6070.0, -0.05))
    var('CEM_PLAT', 1, tk)
    got.append(rd(tk))
    a10 = math.radians(10.0)
    g10 = 0.05 * math.cos(a10)                       # its face's depth under the line along its normal
    check('tilt: sunk 0.05 in its line: snapped back up (+0.05; cem15 left it); 0.05 over it: left; a tilted one sunk: '
          'snapped along its normal: %s' % got, got,
          [(1.0, 0.0, 0.05), (1.0, 0.0, 0.0), (1.0, round(-g10 * math.sin(a10), 3), round(g10 * math.cos(a10), 3))],
          tol=0.004)
    for wm in sk + [tk, fl_]:
        var('CEM_OP', 0, wm)
    # tilt 0 written: upright as before (the same vertices as an untilted box)
    z0 = mk(1, (5000.0, 0.0, 5010.0, 20.0), tilt=0.0, piv=(5005.0, 0.0))
    check('tilt: a tilt of 0 written: the upright box\'s vertices', [(round(v_[0], 2), round(v_[1], 2)) for v_ in
                                                                      verts(gnd(z0))],
          [(5000.0, 0.0), (5000.0, 20.0), (5010.0, 20.0), (5010.0, 0.0), (5000.0, 0.0)])
    # a huge / NaN tilt written (a bad script value): none (0, upright; never a long range reduction or a NaN vertex)
    hg = mk(1, (5100.0, 0.0, 5110.0, 20.0), tilt=1e30, piv=(5105.0, 0.0))
    nn = mk(1, (5200.0, 0.0, 5210.0, 20.0), tilt=float('nan'), piv=(5205.0, 0.0))
    check('tilt: a tilt of 1e30 or NaN written: read 0, the box upright: %s' % [var('CEM_TILT', None, hg),
                                                                              var('CEM_TILT', None, nn)],
          [var('CEM_TILT', None, hg), var('CEM_TILT', None, nn)] + [(round(v_[0], 2), round(v_[1], 2))
                                                                     for v_ in verts(gnd(hg))[:2]],
          [0.0, 0.0, (5100.0, 0.0), (5100.0, 20.0)])
    for wm in (slope, ms, pt, p6, z0, hg, nn):
        var('CEM_OP', 0, wm)
    check('tilt: the entries freed (their tilt with them: a new entry there reads 0)', [ent_of(wm) for wm in (pt, z0)] +
          [var('CEM_TILT', None, pt)], [0, 0, 0.0])


def hud_checks(e, syms, ue, var):
    """cem_panel on a fake damage panel: a Cementoss slot's clips sent to their frames (the game's flx calls stubbed),
    a Mario slot's never touched"""
    atoms, children, calls = {}, {}, []

    def intern(e_):
        n = bytes(e_.mu.mem_read(e_.r(4), e_.r(5))).decode()
        atoms.setdefault(n, 0x7000 + len(atoms))
        return atoms[n]

    def find(e_):
        atom = e_.w(e_.r(4))
        name = [k for k, v in atoms.items() if v == atom][0]
        return children.get((e_.r(3), name), 0)
    e.stub(0x032CB1B8, intern)
    e.stub(0x032CCAA0, find)
    e.stub(0x032CDFFC, lambda e_: calls.append(('visible', e_.r(3), e_.r(4))))
    e.stub(0x032CCC44, lambda e_: calls.append(('goto', e_.r(3), e_.r(4))))
    e.stub(0x032CDF80, lambda e_: calls.append(('colour', e_.r(3), tuple(e_.mu.mem_read(e_.r(4), 4)))))
    e.setw(0x102FCAA4, e.alloc(0x40, b'\0'))
    # v3.1.1: the fade's game calls: the fighter's position (0x02E4FB54(&pos, FM, entry, -1): pos.x = the entry) and the
    # projection (0x03024C84(&x, &y, &pos, ...): the screen point the test gives that entry; default far off)
    screen = {}

    def pos_of(e_):
        e_.mu.mem_write(e_.r(3), struct.pack('>3f', float(e_.r(5)), 0.0, 0.0))

    def project(e_):
        ent = int(struct.unpack('>f', bytes(e_.mu.mem_read(e_.r(5), 4)))[0])
        x, y = screen.get(ent, (5000, 5000))
        e_.mu.mem_write(e_.r(3), struct.pack('>i', x))
        e_.mu.mem_write(e_.r(4), struct.pack('>i', y))
    e.stub(0x02E4FB54, pos_of)
    e.stub(0x03024C84, project)
    clip = lambda: e.alloc(0x100, b'\0')                  # noqa: E731
    panel = e.alloc(0xC0 + 0x30C0 * 8, b'\0')
    fm = e.alloc(0x100, b'\0')
    e.setw(0x102F7024, fm)
    e.setw(fm + 0x18, 2)
    named = {}
    for i, kind in ((0, 0x48), (1, 0x01)):
        slot = panel + 0xC0 + 0x30C0 * i
        e.mu.mem_write(slot, struct.pack('>h', i))
        e.mu.mem_write(slot + 8, struct.pack('>h', 0))
        e.mu.mem_write(slot + 0xA, bytes([kind]))
        e.mu.mem_write(slot + 0x250, struct.pack('>f', 1.0))      # the panel's fade: shown (the game's start)
        root = clip()
        e.setw(slot + 0x5C, root)
        fe = e.alloc(0x2000, b'\0')
        e.setw(fm + 0x24 + 4 * i, fe)
        e.setw(fe + 0xDB4, 1)
        obj = e.alloc(0x40, b'\0')
        e.setw(fe + 0xDC0, obj)
        e.setw(obj + 4, kind)
        acc = e.alloc(0x40, b'\0')
        e.setw(obj + 0xC, acc)
        wm = e.alloc(0x40, b'\0')
        e.setw(acc + 0x28, wm)
        hud = clip()
        children[(root, 'cemhud_mc')] = hud
        named[(i, 'hud')] = hud
        for k in range(4):
            sk = clip()
            children[(hud, 'cem_sk%d_mc' % k)] = sk
            for c in ('cem_ic_mc', 'cem_sw_mc', 'cem_n_mc', 'cem_lv_mc')[:2 if k == 3 else 4]:
                children[(sk, c)] = named[(i, k, c)] = clip()
        if i == 0:
            wm0 = wm
    # alpha: 3 of 5, reload 50 left, level 4; beta: 0 of 1, penalty, level 9; gamma: full 2, level 1
    var('CEM_HUD_A', 3 + 8 * 5 + 64 * 50 + 12928 * 4, wm=wm0)
    var('CEM_HUD_B', 0 + 8 * 1 + 64 * 100 + 6464 + 12928 * 9, wm=wm0)
    var('CEM_HUD_G', 2 + 8 * 2 + 12928 * 1, wm=wm0)
    var('CEM_HUD_U', 64 * 25, wm=wm0)       # v3.1: the up special's cooldown, a quarter left
    e.call(syms['cem_panel'], panel, count=2000000)
    got = {c[1]: c[2] for c in calls if c[0] == 'goto'}
    want = {named[(0, 0, 'cem_ic_mc')]: 2, named[(0, 0, 'cem_sw_mc')]: 13, named[(0, 0, 'cem_n_mc')]: 11,
            named[(0, 0, 'cem_lv_mc')]: 4, named[(0, 1, 'cem_ic_mc')]: 3, named[(0, 1, 'cem_sw_mc')]: 25,
            named[(0, 1, 'cem_n_mc')]: 1, named[(0, 1, 'cem_lv_mc')]: 9, named[(0, 2, 'cem_ic_mc')]: 1,
            named[(0, 2, 'cem_sw_mc')]: 1, named[(0, 2, 'cem_n_mc')]: 17, named[(0, 2, 'cem_lv_mc')]: 1,
            named[(0, 3, 'cem_ic_mc')]: 1, named[(0, 3, 'cem_sw_mc')]: 7}
    check('hud panel: his slot\'s clips on their frames (picture variation, reload bar, magazine bar, level)',
          sorted(got.items()), sorted(want.items()))
    check('hud panel: cemhud_mc shown on his slot, the penalty skill\'s picture dimmed, the up special\'s while its '
          'cooldown runs', (('visible', named[(0, 'hud')], 1) in calls,
                           ('colour', named[(0, 1, 'cem_ic_mc')], (100, 45, 45, 50)) in calls,
                           ('colour', named[(0, 3, 'cem_ic_mc')], (100, 45, 45, 50)) in calls), (True, True, True))
    check('hud: CEM_HUD_U reads back (0x3E5)', var('CEM_HUD_U', None, wm=wm0), 64 * 25.0)
    check('hud panel: the Mario slot untouched', [c for c in calls if c[1] in [v for k, v in named.items()
                                                                            if k[0] == 1]], [])
    n = len(calls)
    e.call(syms['cem_panel'], panel, count=2000000)
    check('hud panel: the next frame sends the same frames again (14 gotos: the clips may have been rebuilt)',
          sorted((c[1], c[2]) for c in calls[n:] if c[0] == 'goto'), sorted(want.items()))
    fade_checks(e, syms, panel, named, calls, screen)


def fade_checks(e, syms, panel, named, calls, screen):
    """v3.1.1 (cem10): the column fades as the game fades a damage panel (cem_fade_step): a fighter projected inside the
    column's screen rect (cemhud_mc's world matrix x COL_BOX) eases its alpha from 75 to 75 x 0.2 at (1 - 0.2) / 10 a
    frame (damage_info_param's min / frames, here written where the game's struct has them), back when it leaves; the
    off-screen bubbles' rects too; the panel's own fade (slot +0x250) followed, the lower of the two (no double fade)"""
    hud = named[(0, 'hud')]
    e.mu.mem_write(0x10576970 + 0x2E8, struct.pack('>ff', 0.2, 10.0))
    # cemhud_mc's world matrix: scale 0.5, at (300, 800): the rect x 225 - 385, y 666.75 - 877.25
    e.mu.mem_write(hud + 0x5C, struct.pack('>6f', 0.5, 0.0, 0.0, 0.5, 300.0, 800.0))
    slot0 = panel + 0xC0

    def frame():
        n = len(calls)
        e.call(syms['cem_panel'], panel, count=2000000)
        got = [c[2][0] for c in calls[n:] if c[0] == 'colour' and c[1] == hud]
        return got[-1] if got else None
    frame()
    rect = list(struct.unpack('>4f', bytes(e.mu.mem_read(syms['cem_fade_rect'], 16))))
    check('fade: the column\'s screen rect from cemhud_mc\'s world matrix (x0, x1, y0, y1)', rect,
          [225.0, 385.0, 666.75, 877.25], 1e-3)
    screen[1] = (100, 300)                                  # the Mario slot's fighter: far from it
    screen[0] = (1500, 900)
    check('fade: nobody in the rect -> 75 (full)', frame(), 75)
    screen[1] = (300, 700)                                  # inside
    got = [frame() for _ in range(12)]
    want = [int(75 * (1 - 0.08 * k) + 0.5) for k in range(1, 6)] + [40] * 7
    check('fade: a fighter inside -> 0.08 a frame down to v3.3.1\'s floor (cem11: 40 alpha, not the game\'s 0.2 x 75 = '
          '15: it never disappears), then held', got, want)
    check('fade: cem_fade_in set', e.w(syms['cem_fade_in']), 1)
    screen[1] = (386, 700)                                  # just right of the rect: outside
    got = [frame() for _ in range(11)]
    check('fade: out of it -> back up 0.08 a frame to 75', got, [int(75 * (40 / 75 + 0.08 * k) + 0.5) for k in range(1, 6)]
          + [75] * 6)
    screen[1] = (385, 877)                                  # on the rect's corner: inside (inclusive, as 0x03094F28)
    check('fade: on the rect\'s edge counts (inclusive)', frame(), 69)
    screen[1] = (100, 300)
    frame()
    check('fade: his own fighter counts too (the game tests every player, his own panel included)',
          (screen.__setitem__(0, (230, 870)), frame())[1], 69)
    screen[0] = (1500, 900)
    frame()
    # the panel's own fade followed as a target (v3.3.1, cem11: eased at 0.08 a frame, never a jump; cem10 took it at
    # once, the user's "fades almost instantly"): slot +0x250 = 0.5 -> down to 0.533 (the floor, 40) in 0.08 steps
    e.mu.mem_write(slot0 + 0x250, struct.pack('>f', 0.5))
    got = [frame() for _ in range(7)]
    check('fade: the panel faded (0.5, a jump) -> the column eases after it, 0.08 a frame, to its floor (40)', got,
          [69, 63, 57, 51, 45, 40, 40])
    screen[1] = (300, 700)
    got = [frame() for _ in range(4)]
    check('fade: both: never under the floor (40)', got, [40] * 4)
    e.mu.mem_write(slot0 + 0x250, struct.pack('>f', 0.0))
    screen[1] = (100, 300)
    check('fade: the panel at 0 (gone / not set yet): still the floor, never less', [frame() for _ in range(3)], [40] * 3)
    e.mu.mem_write(slot0 + 0x250, struct.pack('>f', 1.0))
    got = [frame() for _ in range(7)]
    check('fade: back: up 0.08 a frame to 75', got, [46, 52, 58, 64, 70, 75, 75])
    e.mu.mem_write(slot0 + 0x250, struct.pack('>f', 1.0))
    screen[1] = (100, 300)
    for _ in range(12):
        frame()
    # an off-screen bubble (the game's second test): gadget [[panel] + 0x75C], player 3's at +0xC0 + 0x740 x 3
    owner = e.alloc(0x800, b'\0')
    g = e.alloc(0xC0 + 0x740 * 8, b'\0')
    e.setw(panel, owner)
    e.setw(owner + 0x75C, g)
    b = g + 0xC0 + 0x740 * 3
    e.mu.mem_write(b, b'\1')
    e.mu.mem_write(b + 0x6F0, struct.pack('>4f', 370.0, 470.0, 600.0, 700.0))   # overlaps the rect's top right
    check('fade: an off-screen bubble over the column fades it too', frame(), 69)
    e.mu.mem_write(b + 0x710, b'\1')
    check('fade: a bubble flagged off (+0x710) does not', frame(), 75)
    e.mu.mem_write(b + 0x710, b'\0')
    e.mu.mem_write(b + 0x6F0, struct.pack('>4f', 385.0, 470.0, 600.0, 700.0))   # touching only: no overlap (strict)
    check('fade: a bubble only touching the rect does not (strict overlap, as 0x03094ED8)', frame(), 75)
    e.mu.mem_write(b, b'\0')
    # a new fighter in the slot (a new WorkModule): shown again at once
    screen[1] = (300, 700)
    for _ in range(10):
        frame()
    screen[1] = (100, 300)
    acc = e.w(e.w(e.w(e.w(0x102F7024) + 0x24) + 0xDC0) + 0xC)
    e.setw(acc + 0x28, e.alloc(0x40, b'\0'))
    check('fade: a new fighter in his slot starts shown (75, then the steps)', frame(), 75)
    check('fade: the Mario slot\'s clips still untouched', [c for c in calls if c[1] in [v for k, v in named.items()
                                                                                     if k[0] == 1]], [])


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
