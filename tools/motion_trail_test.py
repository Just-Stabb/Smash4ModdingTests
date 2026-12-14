#!/usr/bin/env python3
"""motion_trail v1's tests (tools/motion_trail_cave.py), in unicorn on the patched executable's own code.

  python3 tools/motion_trail_test.py PATCHED.rpx BASE.rpx      (BASE: got_hit's be400445, the executable it is built on)

1. The executable: the builder's words over BASE and nothing else changed (text and data, word by word); the hooked
   words' old values; Trail_Start / Trail_Stop through the game's command lookup / size loaders / handler fetch
   (indices 3100 / 3101, sizes 28 / 3); every command BASE knows keeps its index and size; Got_Hit_* still resolve.
2. Motion_Get (the game's MSC MotionModule wrappers and the real MotionModule code, vtable 0x1010A3EC; the real
   object-by-id lookup 0x02BF205C over fighter / weapon tables; WorkModule set_float stubbed to a log): Targets 0-12
   (and 300, -1) write exactly what BASE writes; 13 from a fighter (itself), from a projectile (link 0's fighter),
   from a reflected projectile (the original owner, not the reflector), from a nested article (the parent article),
   from an article without a link / whose owner is not live (0); 100 + N the newest live article N in a wrapped ring,
   a missing N (0), the dummy ArticleModule (0); 200 + N from an article (its owner's article N) and from a fighter
   (its own); a dummy MotionModule (0, no crash); What 0 / 1 / 2 / 3; not executed; the state's step.
3. Threads (acmd_ext's h_thread and its runner at the step hooks, the game's interpreter): a fighter's thread reading
   Motion_Get every frame gets the frame the motion is on that frame (the motion phase runs before the update: the
   test writes the frame, then steps), across a motion change, during hitlag (Flags 0: paused, Flags 1: reads the held
   frame), after the starting script is gone; an article's thread reading its owner's frame (13); a fighter's thread
   reading its article's frame (104).
4. Trails (the game's Sword_Glow handler, EffectModule MSC dispatcher and trail create 0x02C2BE54 with status_trail's
   hook, the manager's own find / by-key loops / by-handle terminate and kill / terminate / kill code; the manager's
   create 0x0334CC10 and heap free 0x032F5E7C stubbed: a trail object linked into the manager's list as the game's
   would be): Trail_Start records it (Terminate forced 0: no key bit 0x4000); kept through Terminate_Sword_Glow (the
   game's handler), the action's end (vt +0x33C) and its key ends, Effect_Loop's stop path (vt +0x10C(0, n)), a
   motion change, hitlag's rate change (it still gets the rate); a move's own trail still ends at each; Trail_Stop
   with a fade (terminate-by-handle n), its entry dropped once the manager frees it; restart of the same ID (one
   trail); two IDs at once; Stop(-1); another object's Stop; KO (Dead 0xB1 / Rebirth 0xB2); the set-up (WM_RESET, the
   whole chain); the end-all (EffectModule vt +0x1C) on its object (ended) and on another object (kept); the end-all
   with no persistent trail up ends the same trails as BASE; a weapon set up again leaves no trail; an article removed
   mid-trail; the table full (no trail made); no trail made (the manager full); rollback-style: a trail gone, a handle
   back on another trail, a new manager (dropped, never killed); the handlers keep r14 - r31 (callee-saved).
5. trail_guard (tools/trail_guard_cave.py), with --guard:

     python3 tools/motion_trail_test.py GUARDED.rpx BEFORE.rpx --guard     (BEFORE: the chain step before trail_guard)

   The executable: trail_guard's words over BEFORE and nothing else changed, the five hooked words' old values.
   The draws (the game's sword draw 0x032F804C and tube draw 0x032F7608 on a trail object, the vertex lock 0x036E2A08
   stubbed to return a buffer or 0, the memcpy import stubbed, writes to page 0 trapped): each of the four locks
   failing - BEFORE faults (the sword draw writes through 0 at 0x032F8430: the in-game crash; the tube at
   0x032F7AC4; the second locks memcpy to 0), GUARDED skips to the function's own epilogue with no write to page 0,
   keeps r14 - r31, hides the geometry whose buffer it lost and shows it again the next frame the lock works; every
   lock working - the same vertices as BEFORE. The create cap (the manager's own create 0x032F9128, kill 0x032F8F08,
   draw loop 0x032F9048 and free path): the leak (four Terminate=1 Sword_Glows a frame for 100 frames from one
   fighter, no status change, as the user's up tilt thread) - BEFORE keeps 400 live, GUARDED the newest 12 (the rest
   killed by the create to the dying list, freed after 5 draws), another fighter's kept; motion_trail's persistent
   trails kept over the move's own (and the oldest of them goes when only they are up); 4 fighters, then a create
   with no owner - 48 in all, the oldest overall goes; Trail_Start of the same ID 50 times - one live, recorded once;
   a record dropped without a call (the battle object changed) - its trail kept forever by BEFORE, the first to go
   in GUARDED.
Exit 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import motion_trail_cave as MT  # noqa: E402
import kind_expand as K  # noqa: E402
import line_test_cave as LT  # noqa: E402
from kind_expand_test import Emu, REGS, STACK  # noqa: E402
from stage_slot_test import RET  # noqa: E402
from unicorn import UC_HOOK_CODE  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR  # noqa: E402

FAILS = []
SP0 = STACK + 0xF0000
CRC_TABLE, COUNT, SIZES_T, HANDLERS_T = 0x100FAAB8, 584, 0x100FA198, 0x10350ED8
FRAME_CRC, END_CRC = 0x42ACFE7D, 0x5766F889
VAR0, VAR1, VAR2 = 0x0F000300, 0x0F000301, 0x0F000302
MM_VT, MM_DUMMY_VT, AM_DUMMY_VT = 0x1010A3EC, 0x1010D494, 0x100FEEC4
EM_VT = 0x10105FE8
TERM_SG = 0x02BDDEBC               # Terminate_Sword_Glow's ACMD handler
PSQ_RANGES = ((0x02BEE63C, 0x02BEE9B8), (0x02BE5500, 0x02BE5B00), (0x02C61600, 0x02C64D00), (0x02C2C000, 0x02C31800),
              (0x032F5000, 0x032F9600))


def check(what, got, want):
    ok = got == want
    if not ok:
        FAILS.append(what)
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def bitsf(b):
    return struct.unpack('>f', struct.pack('>I', b & 0xFFFFFFFF))[0]


def dbits(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def bitsd(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


class World(Emu):
    def __init__(self, path, create_at=0x0334CC10, code_at=None):
        super().__init__(path)
        self.create_at = create_at           # the create stub: 0x0334CC10 (r3 the request) or 0x032F912C (r4)
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
        for lo, hi in PSQ_RANGES:            # Gekko psq_st / psq_l: unicorn can't run them (the values are kept)
            for at in range(lo, hi, 4):
                if self.w(at) >> 26 in (4, 56, 57, 60, 61):
                    self.setw(at, 0x60000000)
        self.sets = []                       # set_float calls: (WorkModule, ID, value)
        self.code_at = code_at or MT.LIMIT + 0x1000
        self.code_lim = (code_at or MT.LIMIT) + 0x3000
        self.wm_vt = self.alloc(0x100, b'\0')
        setf, getf = self.alloc(8), self.alloc(8)
        self.stub(setf, lambda e: e.sets.append((e.r(3), e.r(4), round(bitsd(e.mu.reg_read(UC_PPC_REG_FPR1)), 4))))
        self.stub(getf, lambda e: e.mu.reg_write(UC_PPC_REG_FPR1, dbits(0.0)))
        self.setw(self.wm_vt + 0x4C, setf)
        self.setw(self.wm_vt + 0x44, getf)
        self.blr = self.alloc(8)
        self.stub(0x030B2B28, lambda e: 0)  # the MSC WorkModule wrapper (Target 11's last attacker: slot 0 -> 3, P1)
        self.setw(self.blr, 0x4E800020)
        # the object tables ([[0x1035184C] + 4 * category]: +0 entries, +8 count): 4 fighters, 8 weapons
        p = self.alloc(0x20, b'\0')
        self.setw(MT.TABLES, p)
        self.cat = {}
        for cat, stride, n in ((0, 0x76B0, 4), (1, 0x1E20, 8), (2, 0x34D8, 0), (4, 0x3B88, 0)):
            t = self.alloc(0x10, b'\0')
            ents = self.alloc(max(n, 1) * stride, b'\0')
            self.setw(t, ents)
            self.setw(t + 8, n)
            self.setw(p + 4 * cat, t)
            self.cat[cat] = (ents, stride)
        self.setw(MT.OBJMGR, self.alloc(0x40, b'\0'))
        # the trail manager: +0xC the handle counter, +0x10 the list, +0x14 the free list
        self.tmgr = self.alloc(0x40, b'\0')
        self.setw(MT.TMGR, self.tmgr)
        self.setw(self.tmgr + 0xC, 0x100)
        self.battle = self.alloc(0x40, b'\0')
        self.setw(MT.BATTLE, self.battle)
        self.made, self.freed, self.calls = [], [], []
        self.create_fail = False
        self.stub(create_at, self.create)
        self.stub(0x032F5E7C, lambda e: e.freed.append(e.r(3)))
        for fn, name in ((MT.TERM_FN, 'term'), (MT.KILL_FN, 'kill')):
            self.mu.hook_add(UC_HOOK_CODE, lambda mu, a, s, ud, name=name: self.calls.append(
                (name, self.r(4) if name == 'kill' else self.r(3), self.r(4) if name == 'term' else None)),
                None, fn, fn)
        self.fighters = [self.fighter(k) for k in range(4)]

    def code(self):
        """a stub function's address in the text (past the cave: machine() maps the grown text + 0x4000)"""
        a = self.code_at
        self.code_at += 8
        assert a < self.code_lim
        return a

    # ---- the trail manager's create (stub): a trail object (0xD0) at the list's head, as 0x032F9128 links it
    def create(self, e):
        if e.create_fail:
            return 0
        req = e.r(3) if e.create_at == 0x0334CC10 else e.r(4)
        t = e.alloc(0xD0, b'\0')
        h = e.w(e.tmgr + 0xC) + 1
        e.setw(e.tmgr + 0xC, h)
        e.setw(t, h)
        e.setw(t + 0x38, e.w(req + 0x20))
        e.setw(t + 0x3C, fbits(1.0))
        head = e.w(e.tmgr + 0x10)
        e.setw(t + 0xA8, head)
        if head:
            e.setw(head + 0xA4, t)
        e.setw(e.tmgr + 0x10, t)
        e.made.append(t)
        return h

    def trails(self):
        out, t = [], self.w(self.tmgr + 0x10)
        while t and len(out) < 100:
            out.append(t)
            t = self.w(t + 0xA8)
        return out

    # ---- objects
    def modules(self, acc, kind=0x5F, frame=0.0, rate=1.0, mm_vt=MM_VT):
        wm = self.alloc(0x40, b'\0')
        self.setw(wm, self.wm_vt)
        self.setw(acc + 0x28, wm)
        mm = self.alloc(0x100, b'\0')
        self.setw(mm, mm_vt)
        self.setw(mm + 0x38, kind)
        self.setw(mm + 0x3C, fbits(frame))
        self.setw(mm + 0x48, fbits(rate))
        self.setw(acc + 0x44, mm)
        stop = self.alloc(0x20, b'\0')
        self.setw(acc + 0x48, stop)
        am = self.alloc(0x40, b'\0')
        self.setw(am, AM_DUMMY_VT)
        self.setw(acc + 0x4C, am)
        sm = self.alloc(0x100, b'\0')
        self.setw(sm + 0x48, 0)
        self.setw(acc + 0x20, sm)
        return dict(wm=wm, mm=mm, stop=stop, am=am, sm=sm)

    def fighter(self, k):
        ents, stride = self.cat[0]
        F = ents + k * stride
        fid = (k << 16) | 1
        acc = F + 0x230
        self.setw(F, fid)
        self.setw(F + 0xC, acc)
        self.mu.mem_write(F + 0x1E, b'\x04')
        d = dict(F=F, id=fid, acc=acc, slot=k + 1)
        d.update(self.modules(acc, kind=0x10 + k, frame=10.0 + k, rate=1.0 + k / 4))
        return d

    def weapon(self, k, link_id=None, reflector=None, frame=0.0, kind=3, mm_vt=MM_VT):
        ents, stride = self.cat[1]
        bo = ents + k * stride
        oid = (1 << 28) | (k << 16) | 5
        acc = self.alloc(0x100, b'\0')
        self.setw(bo, oid)
        self.setw(bo + 0xC, acc)
        self.mu.mem_write(bo + 0x1E, b'\x04')
        lm, lvt = self.alloc(0x10, b'\0'), self.alloc(0x100, b'\0')
        has, lid = self.code(), self.code()     # (in the text: the cave checks a LinkModule's functions are code)
        self.stub(has, lambda e: 0 if link_id is None else 1)
        self.stub(lid, lambda e: 0x50000000 if link_id is None else link_id)
        self.setw(lvt + 0x5C, has)
        self.setw(lvt + 0x6C, lid)
        self.setw(lm, lvt)
        self.setw(acc + 0x68, lm)
        own = self.alloc(0x40, b'\0')          # the owner module: +0x34 the current owner (a reflector after a reflect)
        self.setw(own + 0x34, reflector if reflector is not None else (link_id or 0x50000000))
        self.setw(acc + 0x6C, own)
        d = dict(bo=bo, id=oid, acc=acc)
        d.update(self.modules(acc, kind=kind, frame=frame, mm_vt=mm_vt))
        return d

    def articles(self, acc, ring, cap, head):
        """a real ArticleModule (vtable 0x10102D08) on acc: ring = [(id, accessor or None for an empty slot)], oldest
        first, laid from head (wrapping at cap)"""
        am = self.alloc(0x40, b'\0')
        arr = self.alloc(4 * cap, b'\0')
        self.setw(am, MT.AM_VT)
        self.setw(am + 8, cap)
        self.setw(am + 0xC, len(ring))
        self.setw(am + 0x10, head)
        self.setw(am + 0x14, (head + len(ring) - 1) % cap)
        self.setw(am + 0x18, arr)
        for i, (aid, a) in enumerate(ring):
            if a is None:
                continue
            rec = self.alloc(0x20, b'\0')
            self.setw(rec, a)
            self.setw(rec + 4, aid)
            self.setw(arr + 4 * ((head + i) % cap), rec)
        self.setw(acc + 0x4C, am)
        return am

    # ---- running
    def go(self, start, regs, until=RET, count=2000000, sp=SP0):
        for i in range(14, 32):
            self.mu.reg_write(REGS[i], 0x5A5A0000 + i)
        self.mu.reg_write(UC_PPC_REG_1, sp)
        self.mu.reg_write(UC_PPC_REG_LR, RET)
        for i, v in regs.items():
            if i == 'f1':
                self.mu.reg_write(UC_PPC_REG_FPR1, dbits(v))
            else:
                self.mu.reg_write(REGS[i], v & 0xFFFFFFFF)
        self.mu.emu_start(start, until, count=count)

    def kept(self):
        return all(self.r(i) == 0x5A5A0000 + i for i in range(14, 32)) and self.mu.reg_read(UC_PPC_REG_1) == SP0

    def handler(self, fn, acc, params, exe=1, running=True):
        """an ACMD handler on acc: -> (r3, the words it stepped)"""
        blk = self.alloc(4 * (len(params) + 1), b'\0')
        for i, v in enumerate(params):
            self.setw(blk + 4 + 4 * i, v)
        state, ctx = self.alloc(0x40, b'\0'), self.alloc(0x20, b'\0')
        self.setw(state + 4, blk)
        self.setw(state + 8, -1 if running else 0)
        self.mu.mem_write(ctx + 8, bytes([exe]))
        self.go(fn, {3: acc, 4: 0, 5: state, 6: ctx, 7: blk + 4})
        return self.r(3), (self.w(state + 4) - blk) // 4


def same_words(img, bimg, words, ranges=((0x02000020, 0x04C1F000), (0x10000000, 0x10800000))):
    """[address] where PATCHED differs from BASE + the builder's words, over BASE's sections"""
    bad = []
    for lo, hi in ranges:
        for a in range(lo, hi, 0x10000):
            n = min(0x10000, hi - a)
            try:
                x, y = bimg.blob(a, n), img.blob(a, n)
            except Exception:  # noqa: BLE001
                continue
            if x == y:
                continue
            for i in range(0, n, 4):
                if x[i:i + 4] != y[i:i + 4]:
                    at = a + i
                    want = words.get(at, struct.unpack('>I', x[i:i + 4])[0])
                    if struct.unpack('>I', y[i:i + 4])[0] != want:
                        bad.append(hex(at))
    return bad


# ==== 1. the executable ===========================================================================================
def exe_tests(path, base):
    img, bimg = K.Image(path), K.Image(base)
    words, L, s = MT.build(bimg.w)
    check('the patched file holds the builder\'s words over BASE (%d words)' % len(words),
          [hex(a) for a, w in sorted(words.items()) if img.w(a) != w], [])
    check('... and nothing else differs from BASE (text to 0x04C1F000, data 0x10000000 - 0x10800000)',
          same_words(img, bimg, words), [])
    old = {s['mg_slot']: s['h_mget'], MT.CAP_AT: 0x7FE3FB78, MT.TERM_AT: 0x4BFFCA01, MT.KILL_AT: 0x4BFFFA6D,
           MT.EMEND_AT: 0x7C0802A6, MT.TICK_AT: LT.branch(MT.TICK_AT, s['sh_tick']) | 1,
           MT.WM_RESET: LT.branch(MT.WM_RESET, MT.GH_TRAMP), MT.MT_TRAMP: 0}
    check('BASE\'s words at the hooks (Motion_Get\'s handler h_mget, the create\'s mr r3, r31, the two key loops\' bl, '
          'the end-all\'s mflr r0, status_trail\'s bl sh_tick, got_hit\'s b to its trampoline, 0x037EE518 free)',
          {hex(a): hex(bimg.w(a)) for a in old}, {hex(a): hex(w) for a, w in old.items()})
    check('present() patched / BASE; building over itself refused', (MT.present(img.w), MT.present(bimg.w)),
          (True, False))
    try:
        MT.build(img.w)
        check('building over the patched file refused', False, True)
    except AssertionError:
        check('building over the patched file refused', True, True)
    check('relocations: none on a hooked word', [hex(a) for a in old if a in bimg.relocs() or a + 2 in bimg.relocs()],
          [])
    check('the code ends before the table; the table ends at the region\'s end',
          (L['mt_hands'] + 8 <= MT.TABLE_AT, MT.TABLE_AT + MT.N_TR * MT.TENT), (True, MT.LIMIT))
    return words, L, s


def table_tests(e, b):
    def run(m, start, stop, regs):
        m.go(start, regs, until=stop, count=400000)

    def lookup(m, c):
        run(m, 0x02BEE154, RET, {3: c})
        return m.r(3)

    def size_of(m, c):
        buf = m.alloc(0x40, b'\0')
        m.setw(buf, c)
        run(m, 0x02BEE2B4, 0x02BEE2D8, {28: buf, 29: 0, 30: 1, 4: SIZES_T})
        a = m.r(29)
        m.setw(buf, c)
        m.setw(buf + 4, 0)
        run(m, 0x02BEE3B4, 0x02BEE3D8, {28: buf, 4: 0, 29: 1, 30: SIZES_T})
        return a, m.r(4)

    def fetch(m, i):
        run(m, 0x02BEE84C, 0x02BEE854, {7: i, 29: HANDLERS_T, 12: 0x55})
        return m.r(0)
    new = {MT.crc(n): MT.INDEX + k for k, n in enumerate(MT.NAMES)}
    pairs = [(b.w(CRC_TABLE + 8 * i), b.w(CRC_TABLE + 8 * i + 4)) for i in range(COUNT)]
    check('CRCs 0x%08X / 0x%08X not game commands' % tuple(new), [c for c in new if c in dict(pairs)], [])
    check('Trail_Start / Trail_Stop -> 3100 / 3101; unknown to BASE; an unknown CRC -1',
          ([lookup(e, c) for c in new], [lookup(b, c) for c in new], lookup(e, 0x12345678)),
          (list(new.values()), [0xFFFFFFFF] * 2, 0xFFFFFFFF))
    check('sizes in both loaders: 28, 3', [size_of(e, c) for c in new], [(28, 28), (3, 3)])
    check('handlers: h_tst, h_tsp', [fetch(e, i) for i in new.values()], [e.L['h_tst'], e.L['h_tsp']])
    import json
    labels = json.load(open(os.path.join(HERE, 'Sm4shCommand', 'param_labels.json')))
    known = sorted(int(k, 16) for k in labels if int(k, 16) not in new)
    idx = {c: lookup(b, c) for c in known}
    idx = {c: i for c, i in idx.items() if i != 0xFFFFFFFF}
    check('every command BASE knows (%d) keeps its index' % len(idx), [hex(c) for c, i in idx.items()
                                                                        if lookup(e, c) != i], [])
    check('... and its size in both loaders', [hex(c) for c in idx if size_of(e, c) != size_of(b, c)], [])
    mg = MT.crc('Motion_Get')
    check('... and its handler (Motion_Get\'s: mg_wrap; BASE h_mget)',
          [hex(c) for c, i in idx.items() if fetch(e, i) != fetch(b, i) and c != mg],
          [])
    check('Motion_Get\'s handler: mg_wrap (BASE: acmd_ext\'s h_mget)', (fetch(e, idx[mg]), fetch(b, idx[mg])),
          (e.L['mg_wrap'], e.s['h_mget']))
    gh = [MT.crc(n) for n in ('Got_Hit_Check', 'Got_Hit_Get', 'Got_Hit_Reset')]
    check('Got_Hit_* (the cave chained behind) still 3000 - 3002', [lookup(e, c) for c in gh], [3000, 3001, 3002])


# ==== 2. Motion_Get ==============================================================================================
def motion_tests(e, b):
    def world(m):
        P = m.fighters
        w = {}
        w['W'] = m.weapon(0, link_id=P[0]['id'], frame=7.0, kind=2)                 # P1's projectile
        w['R'] = m.weapon(1, link_id=P[0]['id'], reflector=P[2]['id'], frame=8.0)    # P1's, reflected by P3
        w['N'] = m.weapon(2, link_id=w['W']['id'], frame=9.0)                       # an article of W's
        w['L'] = m.weapon(3, link_id=None, frame=11.0)                              # no link
        w['G'] = m.weapon(4, link_id=P[3]['id'], frame=12.0)                        # P4's, P4 not live
        w['D'] = m.weapon(5, link_id=P[0]['id'], mm_vt=MM_DUMMY_VT)                 # no animation (dummy module)
        w['A4o'] = m.weapon(6, link_id=P[1]['id'], frame=20.0)                      # P2's article 4 (older)
        w['A4n'] = m.weapon(7, link_id=P[1]['id'], frame=21.0)                      # P2's article 4 (newest)
        m.mu.mem_write(P[3]['F'] + 0x1E, b'\x02')
        # P2's ArticleModule: a ring of 6, head 4, oldest first: 4 (older), 5, (empty), 4 (newest), 2 (wraps)
        m.articles(P[1]['acc'], [(4, w['A4o']['acc']), (5, w['W']['acc']), (9, None), (4, w['A4n']['acc']),
                                 (2, w['R']['acc'])], 6, 4)
        m.articles(w['W']['acc'], [(1, w['N']['acc'])], 4, 0)     # W's own article 1 (a nested one)
        m.setw(m.w(w['W']['acc'] + 0x68), m.w(m.w(w['W']['acc'] + 0x68)))
        return w
    we, wb = world(e), world(b)
    mg_e, mg_b = e.L['mg_wrap'], e.s['h_mget']

    def get(m, wd, who, target, what, exe=1, running=True, fn=None):
        acc = m.fighters[who]['acc'] if isinstance(who, int) else wd[who]['acc']
        m.sets = []
        r = m.handler(fn or (mg_e if m is e else mg_b), acc, [target, what, VAR0], exe=exe, running=running)
        vals = [v for _wm, _i, v in m.sets]
        return vals[0] if len(vals) == 1 else (vals or None), r
    # targets 0 - 12 (+ a few others) on both: the same writes and steps
    same = []
    for who in (0, 1, 'W'):
        for t in list(range(0, 13)) + [14, 99, 300, -1]:
            for what in (0, 1, 2, 3):
                ge, gb = get(e, we, who, t, what), get(b, wb, who, t, what, fn=mg_b)
                if ge != gb:
                    same.append((who, t, what, ge, gb))
    check('Targets 0-12, 14, 99, 300, -1 (What 0-3; from P1, P2, a projectile): what BASE\'s h_mget writes and steps',
          same, [])
    check('... e.g. Target 0 What 0 / 1 / 2 from P1: its kind, frame, rate', [get(e, we, 0, 0, k)[0] for k in (0, 1, 2)],
          [0x10, 10.0, 1.0])
    P = e.fighters
    check('13 from a fighter: itself (P2: kind 0x11, frame 11, rate 1.25)',
          [get(e, we, 1, 13, k)[0] for k in (0, 1, 2)], [0x11, 11.0, 1.25])
    check('13 from P1\'s projectile: P1 (frame 10)', get(e, we, 'W', 13, 1), (10.0, (2, 4)))
    check('13 from a projectile P3 reflected: its original owner P1 (frame 10), not P3 (12)', get(e, we, 'R', 13, 1)[0],
          10.0)
    check('13 from a nested article: its parent article (W: frame 7, kind 2)', [get(e, we, 'N', 13, k)[0] for k in (1, 0)],
          [7.0, 2.0])
    check('13 from an article with no link: 0 written', get(e, we, 'L', 13, 1)[0], 0.0)
    check('13 from an article whose owner is not live (P4): 0', get(e, we, 'G', 13, 1)[0], 0.0)
    check('104 from P2: its newest live article 4 (frame 21, not the older 20; the ring wraps)',
          [get(e, we, 1, 104, k)[0] for k in (1, 0)], [21.0, 3.0])
    check('105 / 102 from P2: article 5 (W, frame 7) / 2 (R, frame 8)', [get(e, we, 1, 105, 1)[0], get(e, we, 1, 102, 1)[0]],
          [7.0, 8.0])
    check('109 (only an empty slot), 103 (none), 199 from P2: 0', [get(e, we, 1, t, 1)[0] for t in (109, 103, 199)],
          [0.0, 0.0, 0.0])
    check('104 from P1 (the dummy ArticleModule 0x100FEEC4: no articles): 0', get(e, we, 0, 104, 1)[0], 0.0)
    check('101 from W (its own nested article 1: frame 9)', get(e, we, 'W', 101, 1)[0], 9.0)
    check('204 from P2\'s article A4o (its owner P2\'s newest article 4: frame 21)', get(e, we, 'A4o', 204, 1)[0], 21.0)
    check('204 from P2 itself (a fighter: its own, as 104)', get(e, we, 1, 204, 1)[0], 21.0)
    check('201 from N (its owner W\'s article 1: N itself, frame 9)', get(e, we, 'N', 201, 1)[0], 9.0)
    check('204 from an article with no link: 0', get(e, we, 'L', 204, 1)[0], 0.0)
    check('13 from an article with the dummy MotionModule (its owner P1 read)', get(e, we, 'D', 13, 1)[0], 10.0)
    e.articles(P[2]['acc'], [(6, we['D']['acc'])], 2, 1)
    check('106 from P3 (its article 6 has the dummy MotionModule): 0', get(e, we, 2, 106, 1)[0], 0.0)
    check('What 3 with a new target: nothing written, stepped', get(e, we, 1, 104, 3), (None, (2, 4)))
    check('not executed (fast-forward): nothing written, stepped 4 words', get(e, we, 1, 104, 1, exe=0), (None, (2, 4)))
    r = get(e, we, 1, 104, 1, running=False)
    check('state +8 not -1: written, not stepped', (r[0], r[1][1]), (21.0, 0))
    e.sets = []
    e.handler(mg_e, P[1]['acc'], [104, 1, VAR2])
    check('the variable written is the running object\'s (its WorkModule), the ID given',
          [(wm, i) for wm, i, _v in e.sets], [(P[1]['wm'], VAR2)])
    e.go(mg_e, {3: P[1]['acc'], 4: 0, 5: e.alloc(0x40, b'\0'), 6: e.alloc(0x20, b'\1'), 7: e.alloc(0x10, b'\0')})
    check('registers r14 - r31 and the stack kept', e.kept(), True)
    return we


# ==== 3. threads =================================================================================================
def thread_tests(e, we):
    import hitbox_kb_cave as KB
    labels, _built, C = KB._acmd()
    idx = {e.w(CRC_TABLE + 8 * i): e.w(CRC_TABLE + 8 * i + 4) for i in range(COUNT)}
    new = {c[0]: C.NEW_BASE + k for k, c in enumerate(C.COMMANDS)}
    FRAME, END = idx[FRAME_CRC], idx[END_CRC]
    holder = e.alloc(0x10, b'\0')

    def start(acc, flags, reads, n=12):
        """Thread_Start(Offset, 9, flags){ [reads..., FRAME(k)] x n } on acc (the script that started it is not run
        again: as after it ended)"""
        block = []
        for k in range(1, n + 1):
            for target, what, var in reads:
                block += [new['Motion_Get'], target, what, var]
            block += [FRAME, fbits(float(k))]
        block += [END]
        words = [new['Thread_Start'], 4 + len(block), 9, flags] + block + [END]
        script = e.alloc(4 * len(words), b'\0')
        for i, w in enumerate(words):
            e.setw(script + 4 * i, w)
        state, ctx = e.alloc(0x40, b'\0'), e.alloc(0x20, b'\0')
        e.setw(state + 4, script)
        e.setw(state + 8, -1)
        e.mu.mem_write(ctx + 8, b'\1')
        e.go(labels['h_thread'], {3: acc, 4: e.alloc(0x40, b'\0'), 5: state, 6: ctx, 7: script + 4})
        return e.r(3)

    def step(acc, k):
        e.setw(holder, acc)
        e.sets = []
        e.go(C.STEP_HOOKS[k], {4: holder}, until=C.STEP_HOOKS[k] + 4)
        return {i: v for _wm, i, v in e.sets}

    def frame(mm, f, kind=None):
        e.setw(mm + 0x3C, fbits(f))
        if kind is not None:
            e.setw(mm + 0x38, kind)
    P = e.fighters
    f1 = P[0]
    e.go(MT.WM_RESET, {31: f1['acc']}, until=MT.WM_RESET + 4)            # (no threads of this object yet)
    check('a fighter\'s Thread_Start(Flags 0) reading Motion_Get(0, 0 / 1) every frame: started (2)',
          start(f1['acc'], 0, [(0, 0, VAR0), (0, 1, VAR1)]), 2)
    seen = []
    for n, (f, kind) in enumerate([(1.0, None), (2.0, None), (3.0, None), (0.0, 0x20), (1.0, None), (2.0, None)]):
        frame(f1['mm'], f, kind)
        got = step(f1['acc'], 0)
        seen.append((got.get(VAR0), got.get(VAR1)))
    check('frame by frame (the motion phase writes the frame, then the step runs the thread; the script that started '
          'it is not run again: as after it ended): the live frame each frame, the new motion (0x20) from the frame it '
          'changed', seen,
          [(0x10, 1.0), (0x10, 2.0), (0x10, 3.0), (0x20, 0.0), (0x20, 1.0), (0x20, 2.0)])
    e.mu.mem_write(f1['stop'] + 0x10, b'\1')
    frame(f1['mm'], 2.0)
    held = [step(f1['acc'], 0) for _ in range(2)]
    e.mu.mem_write(f1['stop'] + 0x10, b'\0')
    frame(f1['mm'], 3.0)
    after = step(f1['acc'], 0)
    check('hitlag, Flags 0: the thread doesn\'t run (no reads); after it, the live frame again', (held, after.get(VAR1)),
          ([{}, {}], 3.0))
    e.go(MT.WM_RESET, {31: f1['acc']}, until=MT.WM_RESET + 4)
    start(f1['acc'], 1, [(0, 1, VAR1)])
    e.mu.mem_write(f1['stop'] + 0x10, b'\1')
    frame(f1['mm'], 5.0)
    held = [step(f1['acc'], 0).get(VAR1) for _ in range(3)]
    e.mu.mem_write(f1['stop'] + 0x10, b'\0')
    check('hitlag, Flags 1: it runs every hitlag frame and reads the held frame (5, the motion paused)', held,
          [5.0, 5.0, 5.0])
    e.go(MT.WM_RESET, {31: f1['acc']}, until=MT.WM_RESET + 4)
    # an article's thread reading its owner's frame (13) / P2's thread reading its article 4's (104)
    W, P2, A4n = we['W'], P[1], we['A4n']
    start(W['acc'], 0, [(13, 1, VAR0)])
    start(P2['acc'], 0, [(104, 1, VAR0), (104, 0, VAR1)])
    a, c = [], []
    for f in (4.0, 5.0, 6.0):
        frame(f1['mm'], f)
        frame(A4n['mm'], f + 30)
        a.append(step(W['acc'], 1).get(VAR0))
        c.append(step(P2['acc'], 0).get(VAR0))
    check('a projectile\'s thread (weapon step) reading Motion_Get(13, 1): its owner P1\'s live frame', a, [4.0, 5.0, 6.0])
    check('P2\'s thread reading Motion_Get(104, 1): its newest article 4\'s live frame', c, [34.0, 35.0, 36.0])
    for x in (W, P2):
        e.go(MT.WM_RESET, {31: x['acc']}, until=MT.WM_RESET + 4)


# ==== 4. trails ==================================================================================================
GLOW = [4, 143, 4, 1000, fbits(0.0), fbits(0.0), fbits(0.0), 1000, fbits(0.0), fbits(13.0), fbits(0.0), 1, 0, 0,
        fbits(0.0), fbits(0.0), fbits(0.0), fbits(0.0), fbits(0.0), fbits(0.0), fbits(1.0), 0, 0, 0, 11, 1]


def trail_world(m):
    """EffectModules (a copy of the real vtable: +0x7C / +0x9C / +0xCC / +0x1EC blr; the MSC dispatcher, trail create,
    +0x10C / +0x33C / +0x1C the game's) on every fighter and weapon"""
    vt = m.alloc(0x400, b'\0')
    m.mu.mem_write(vt, bytes(m.mu.mem_read(EM_VT, 0x400)))
    for o in (0x7C, 0x9C, 0xCC, 0x1EC):
        m.setw(vt + o, m.blr)
    m.stub(0x02003F14, lambda e: None)
    m.stub(0x0334C9FC, lambda e: None)           # the effects' rate (not trails)
    n = [0x120]

    def em(acc):
        x = m.alloc(0x100, b'\0')
        m.setw(x, vt)
        m.setw(x + 0x10, n[0])
        n[0] += 1
        m.setw(x + 0x6C, fbits(1.0))
        m.setw(x + 0x74, fbits(1.0))
        m.mu.mem_write(x + 0xA2, b'\1')
        m.setw(x + 0x58, -1)                     # (no effect script running)
        m.setw(acc + 0xA0, x)
        return x
    return em


def trail_tests(e, b, we):
    em_e, em_b = trail_world(e), trail_world(b)
    P = e.fighters
    for x in P + [we[k] for k in we]:
        x['em'] = em_e(x['acc'])
    for x in b.fighters:
        x['em'] = em_b(x['acc'])
    TS, TP = e.L['h_tst'], e.L['h_tsp']

    def ents(acc=None):
        out = []
        for k in range(MT.N_TR):
            a = MT.TABLE_AT + k * MT.TENT
            if e.w(a) and (acc is None or e.w(a) == acc):
                out.append(dict(at=a, acc=e.w(a), id=e.w(a + MT.E_ID), h=e.w(a + MT.E_H), t=e.w(a + MT.E_T),
                                fl=e.w(a + MT.E_FL)))
        return out

    def start(x, ident, glow=None):
        e.made = []
        r = e.handler(TS, x['acc'], [ident] + list(glow or GLOW))
        return r, (e.made[0] if e.made else None)

    def stop(x, ident, fade=0):
        e.calls = []
        return e.handler(TP, x['acc'], [ident, fade])

    def glow(m, x, terminate=1):
        """a move's own Sword_Glow (the game's handler, Terminate as given)"""
        m.made = []
        g = list(GLOW)
        g[MT.GLOW_TERM] = terminate
        m.handler(MT.SWORD_GLOW, x['acc'], g)
        return m.made[0] if m.made else None

    def up(t, m=e):
        return t in m.trails()

    def tick(m=e):
        m.calls = []
        m.go(MT.TICK_AT, {3: 0x1234}, until=e.s['sh_tick'])      # (to status_trail's sh_tick: the frame fill after)
        return m.calls

    def vt10c(m, x, flags, frames):
        m.calls = []
        m.go(0x02C2C0A4, {3: x['em'], 4: flags, 5: frames})
        return m.calls

    def term_sg(m, x, n=5):
        m.calls = []
        m.handler(TERM_SG, x['acc'], [n, 0])
        return m.calls

    def endall(m, x):
        m.calls = []
        m.go(MT.EMEND_AT, {3: x['em']})
        return m.calls

    def unlink(t):                              # a restored state without trail t (not killed: just not there)
        nxt, prv = e.w(t + 0xA8), e.w(t + 0xA4)
        if prv:
            e.setw(prv + 0xA8, nxt)
        else:
            e.setw(e.tmgr + 0x10, nxt)
        if nxt:
            e.setw(nxt + 0xA4, prv)

    def kill_after_fade(t):                     # the manager's own end of a faded trail (its kill)
        e.go(MT.KILL_FN, {3: e.tmgr, 4: t})
    P1, P2 = P[0], P[1]
    r, t1 = start(P1, 1)
    en = ents(P1['acc'])
    check('Trail_Start(1, ...) on P1: returns 2, steps 28 words; a trail made and recorded (ID 1, its handle, '
          'pointer)', (r, len(en), en[0]['id'] if en else None, en and (en[0]['t'], en[0]['h']) == (t1, e.w(t1))),
          ((2, 28), 1, 1, True))
    key = e.w(t1 + 0x38)
    check('its key: the EffectModule\'s bits + 0x10000, without 0x4000 (Terminate given 1, forced 0)',
          (key & 0x3FFF, bool(key & 0x10000), bool(key & 0x4000)), (e.w(P1['em'] + 0x10), True, False))
    mv = glow(e, P1, 1)
    check('a move\'s own Sword_Glow (the game\'s handler, Terminate 1) next to it: the same key + 0x4000, not recorded',
          (hex(e.w(mv + 0x38)), len(ents())), (hex(key | 0x4000), 1))
    c = vt10c(e, P1, 0x4000, 0)
    check('the action\'s end\'s trail call (vt +0x10C(0x4000, 0)): the move\'s trail killed, the persistent one up',
          (c, up(t1), up(mv)), ([('kill', mv, None)], True, False))
    mv0 = glow(e, P1, 0)
    c = term_sg(e, P1, 5)
    check('Terminate_Sword_Glow(5) (the game\'s handler): the move\'s Terminate 0 trail fades (n 5), the persistent one '
          'is skipped', (c, up(t1), e.w(t1 + 0xCC) >> 16 & 0xFF), ([('term', mv0, 5)], True, 0))
    e.go(MT.KILL_FN, {3: e.tmgr, 4: mv0})
    mv0 = glow(e, P1, 0)
    c = vt10c(e, P1, 0, 0)
    check('Effect_Loop\'s stop / vt +0x10C(0, 0) (kill by key): the move\'s trail killed, the persistent one kept',
          (c, up(t1), up(mv0)), ([('kill', mv0, None)], True, False))
    e.calls = []
    e.go(0x02C3163C, {3: P1['em']})
    check('the action\'s end itself (EffectModule vt +0x33C, as a status change runs it): the persistent trail up',
          (up(t1), [x for x in e.calls if x[1] == t1]), (True, []))
    e.setw(P1['mm'] + 0x38, 0x44)
    check('a motion change, then the frame tick: still up, still recorded', (tick(), up(t1), len(ents(P1['acc']))),
          ([], True, 1))
    rate0 = e.w(t1 + 0x3C)
    e.mu.mem_write(P1['em'] + 0x1F, b'\1')            # (this EffectModule made a trail)
    e.go(0x02C2CC00, {3: P1['em'], 'f1': 0.25})
    check('hitlag\'s rate (the EffectModule\'s rate 0x02C2CC00, by key): it reaches the persistent trail too',
          (hex(rate0), hex(e.w(t1 + 0x3C))), (hex(fbits(1.0)), hex(fbits(0.25))))
    e.go(0x02C2CC00, {3: P1['em'], 'f1': 1.0})
    r, t1b = start(P1, 1)
    en = ents(P1['acc'])
    check('Trail_Start(1) again: the old one killed, one trail of ID 1 (the new one)',
          (up(t1), up(t1b), [(x['id'], x['t']) for x in en]), (False, True, [(1, t1b)]))
    r, t2 = start(P1, 2)
    check('ID 2 next to it: two persistent trails', sorted(x['id'] for x in ents(P1['acc'])), [1, 2])
    _r, q2 = start(P2, 1)
    stop(P2, 2)
    check('Trail_Stop(2) on P2 (it has no 2): nothing', (e.calls, up(q2), len(ents())), ([], True, 3))
    stop(P1, 2, 0)
    check('Trail_Stop(2, 0): killed at once, ID 1 kept', (e.calls, up(t2), up(t1b), [x['id'] for x in ents(P1['acc'])]),
          ([('kill', t2, None)], False, True, [1]))
    r = stop(P1, 1, 8)
    en = ents(P1['acc'])
    check('Trail_Stop(1, 8): returns 2, steps 3; terminate-by-handle with n 8 (it fades), the entry kept (fading)',
          (r, e.calls, up(t1b), [x['fl'] for x in en]), ((2, 3), [('term', t1b, 8)], True, [1]))
    check('... a key end while it fades: still skipped (its fade stands)', vt10c(e, P1, 0, 0), [])
    check('... Trail_Stop(1) again: nothing (it is fading)', stop(P1, 1)[0] and e.calls, [])
    kill_after_fade(t1b)
    tick()
    check('... the manager frees it at its fade\'s end: the tick drops the entry (no call)', (e.calls, ents(P1['acc'])),
          ([], []))
    _r, a1 = start(P1, 1)
    _r, a2 = start(P1, 7)
    stop(P1, -1, 0)
    check('Trail_Stop(-1): every persistent trail of P1, not P2\'s',
          (sorted(e.calls), up(q2), ents(P1['acc'])), (sorted([('kill', a1, None), ('kill', a2, None)]), True, []))
    check('not executed: Trail_Start makes nothing (stepped)', (e.handler(TS, P1['acc'], [3] + GLOW, exe=0), ents(P1['acc'])),
          ((2, 28), []))
    # KO / set-up / end-all
    _r, k1 = start(P1, 1)
    e.setw(P1['sm'] + 0x48, 0xB1)
    c = tick()
    e.setw(P1['sm'] + 0x48, 0)
    check('KO: the fighter in Dead (0xB1): the tick kills it', (c, up(k1), ents(P1['acc'])), ([('kill', k1, None)], False, []))
    _r, k2 = start(P1, 1)
    e.setw(P1['sm'] + 0x48, 0xB2)
    c = tick()
    e.setw(P1['sm'] + 0x48, 0)
    check('Rebirth (0xB2): killed', (c, up(k2)), ([('kill', k2, None)], False))
    _r, k3 = start(P1, 1)
    e.calls = []
    e.go(MT.WM_RESET, {31: P1['acc']}, until=MT.WM_RESET + 4)
    check('the set-up (WM_RESET -> 0x037EE518 -> mt_wmr -> got_hit\'s chain -> back): killed, the entry freed, r31 '
          'kept, r3 its WorkModule (the replayed word)', (e.calls, up(k3), ents(P1['acc']), e.r(31) == P1['acc'],
                                                          e.r(3) == P1['wm']), ([('kill', k3, None)], False, [], True, True))
    _r, k4 = start(P1, 1)
    _r, q3 = start(P2, 3)
    c = endall(e, P2)
    check('the end-all (EffectModule vt +0x1C) on another object (P2): P1\'s trail up; P2\'s persistent ones ended',
          (up(k4), up(q2), up(q3), [x['id'] for x in ents(P2['acc'])]), (True, False, False, []))
    mvk = glow(e, P1, 1)
    c = endall(e, P1)
    check('the end-all on P1: its persistent trail ended with the rest (the move\'s), the entry freed',
          (sorted(c), up(k4), up(mvk), ents(P1['acc'])), (sorted([('kill', k4, None), ('kill', mvk, None)]), False,
                                                         False, []))
    check('... and Terminate_Sword_Glow after it ends nothing more (none left)', term_sg(e, P1), [])
    note = e.L['mt_note']
    check('the end-all\'s note: none before / after', e.w(note), 0)
    _r, k5 = start(P1, 1)
    e.setw(note, P1['em'])                          # as inside P1's own end-all: another object's end-all nested in it
    c = endall(e, P2)
    check('an end-all nested in another\'s (P2\'s inside P1\'s): the outer note put back after (not cleared)',
          (e.w(note), up(k5)), (P1['em'], True))
    c = vt10c(e, P1, 0, 0)
    e.setw(note, 0)
    check('... and back in the outer one, P1\'s key end ends its persistent trail', (c, up(k5), ents(P1['acc'])),
          ([('kill', k5, None)], False, []))
    e.go(MT.EMEND_AT, {3: P2['em'], 4: 0x44, 5: 0x55, 'f1': 2.5})
    check('mt_emend: r14 - r31, the stack kept; returns where called', (e.kept(), e.mu.reg_read(UC_PPC_REG_LR) != 0), (True, True))
    # the end-all with no persistent trail up: the same as BASE
    res = []
    for m in (e, b):
        x = m.fighters[2]
        t_a, t_b = glow(m, x, 1), glow(m, x, 0)
        c = endall(m, x)
        res.append((sorted(n for n, _t, _ in c), up(t_a, m), up(t_b, m), m.r(3) == x['em'],
                    round(bitsd(m.mu.reg_read(UC_PPC_REG_FPR1)), 3), m.kept()))
    check('the end-all with no persistent trail up (P3: two move trails): the same calls, trails ended, r3, f1 and '
          'saved registers as BASE',
          res[0], res[1])
    # a weapon set up again: its trail ended, nothing drawing from it
    W = we['W']
    _r, wt = start(W, 1)
    check('Trail_Start on a projectile: recorded', [x['id'] for x in ents(W['acc'])], [1])
    endall(e, W)
    e.go(MT.WM_RESET, {31: W['acc']}, until=MT.WM_RESET + 4)
    check('the projectile set up again (its end-all, its WM_RESET): no trail left of it, no entry',
          (up(wt), ents(W['acc'])), (False, []))
    _r, wt2 = start(W, 1)
    e.mu.mem_write(W['bo'] + 0x1E, b'\x01')
    c = tick()
    check('an article removed mid-trail (its battle object no longer live): the tick kills it', (c, up(wt2), ents(W['acc'])),
          ([('kill', wt2, None)], False, []))
    e.mu.mem_write(W['bo'] + 0x1E, b'\x04')
    _r, wt3 = start(W, 1)
    e.setw(W['bo'], W['id'] + 0x100)                # the slot reused by another object
    c = tick()
    e.setw(W['bo'], W['id'])
    check('... or its slot holding another object (id changed): killed', (c, up(wt3)), ([('kill', wt3, None)], False))
    # the table full; no trail made
    for x in ents():
        e.go(MT.KILL_H, {3: e.tmgr, 4: x['h']})
    tick()
    made = [start(P1 if k % 2 else P2, k)[1] for k in range(MT.N_TR)]
    check('16 persistent trails up (the table full)', (len(ents()), all(up(t) for t in made)), (16, True))
    r, t17 = start(P1, 99)
    check('a 17th Trail_Start: no trail made, nothing recorded (safe no-op), stepped', (r, t17, len(ents())),
          ((2, 28), None, 16))
    stop(P1, -1)
    stop(P2, -1)
    check('Stop(-1) on both: the table empty', ents(), [])
    e.create_fail = True
    r, tf = start(P1, 1)
    e.create_fail = False
    check('the manager makes no trail (create 0): nothing recorded', (tf, ents()), (None, []))
    # rollback-style changes: never kill what isn't recorded
    _r, r1 = start(P1, 1)
    unlink(r1)                                      # a restore without it (unlinked; not killed)
    c = tick()
    check('rollback: the trail gone from the manager (a restored state): the tick drops the entry, no call',
          (c, ents()), ([], []))
    _r, r2 = start(P1, 1)
    other = glow(e, P2, 0)
    h = e.w(r2)
    unlink(r2)                                      # r2 gone; its handle now on another trail
    e.setw(other, h)
    c = tick()
    check('rollback: its handle back on another trail: dropped, that trail not killed', (c, up(other), ents()),
          ([], True, []))
    e.setw(other, 0x7777)
    _r, r3 = start(P1, 1)
    save = e.w(MT.TMGR)
    e.setw(MT.TMGR, e.alloc(0x40, b'\0'))
    c = tick()
    e.setw(MT.TMGR, save)
    check('a new trail manager (a new battle / a restore): dropped without a call', (c, ents(), up(r3)), ([], [], True))
    stop(P1, 1)
    check('... Trail_Stop then: nothing (not ours any more)', e.calls, [])
    _r, r4 = start(P1, 1)
    save_bat = e.w(MT.BATTLE)
    e.setw(MT.BATTLE, e.alloc(0x40, b'\0'))
    c = tick()
    check('a new battle object: dropped without a call', (c, ents()), ([], []))
    # the ABI: the handlers give back r14 - r31 and the stack (the interpreter's callers keep r20 / r21 live)
    e.setw(MT.BATTLE, save_bat)
    _r, _t = start(P1, 7)
    k1 = e.kept()
    stop(P1, 7)
    check('Trail_Start / Trail_Stop: r14 - r31 and the stack kept (callee-saved)', (k1, e.kept()), (True, True))
    e.go(MT.TICK_AT, {3: 0x1234}, until=e.s['sh_tick'])
    check('the tick: on to status_trail\'s sh_tick with r3 (its argument), r14 - r31 and the stack kept, LR the bl\'s '
          'return', (e.r(3), e.kept(), e.mu.reg_read(UC_PPC_REG_LR)), (0x1234, True, MT.TICK_AT + 4))


# ==== 5. trail_guard (--guard: PATCHED is tools/exe_chain.py's trail_guard step over BASE, its input) ==============
MEMCPY = 0x04B811C0                # the import stub the draws' memcpy calls (bl, REL24 -> coreinit::memcpy)
SWORD_DRAW, TUBE_DRAW = 0x032F804C, 0x032F7608


def guard_exe_tests(path, base):
    import trail_guard_cave as TG
    img, bimg = K.Image(path), K.Image(base)
    words, L = TG.build(bimg.w)
    check('trail_guard: the patched file holds the builder\'s words over BASE (%d words)' % len(words),
          [hex(a) for a, w in sorted(words.items()) if img.w(a) != w], [])
    check('... nothing else differs from BASE (text to 0x%08X, data 0x10000000 - 0x10800000); the rest of the region '
          '0' % TG.CAVE,
          (same_words(img, bimg, words, ((0x02000020, TG.CAVE), (0x10000000, 0x10800000))),
           [hex(a) for a in range(TG.CAVE, TG.LIMIT, 4) if a not in words and img.w(a)]), ([], []))
    check('BASE\'s words at the hooks: the four locks\' bctrl, the create\'s mflr r0',
          [hex(bimg.w(a)) for a in TG.HOOKS], [hex(TG.BCTRL)] * 4 + [hex(TG.MFLR_R0)])
    check('the old words kept in the region (\'TGD1\', then the five hooked words)',
          [hex(img.w(TG.CAVE + 4 * i)) for i in range(6)], [hex(TG.MAGIC)] + [hex(bimg.w(a)) for a in TG.HOOKS])
    check('present() patched / BASE', (TG.present(img.w), TG.present(bimg.w)), (True, False))
    try:
        TG.build(img.w)
        check('building over the patched file refused', False, True)
    except AssertionError:
        check('building over the patched file refused', True, True)
    rel = bimg.relocs()
    check('relocations: none on a hooked word', [hex(a) for a in TG.HOOKS if any(a + i in rel for i in range(4))], [])
    check('no writable data: every word the builder writes is code, the magic or the old words (the region is not '
          'written at run time)', TG.CODE_AT + 4 * (len(words) - 6 - len(TG.HOOKS)) <= TG.LIMIT, True)
    return TG, L


def tg_labels(m):
    """motion_trail's handlers, tick and status_trail's sh_tick from the executable (its region as v1.1 left it)"""
    hands = None
    for a in range(MT.CAVE, MT.TABLE_AT - 12, 4):
        if m.w(a) == 28 and m.w(a + 4) == 3 and all(MT.CAVE < m.w(a + k) < MT.TABLE_AT for k in (8, 12)):
            hands = (m.w(a + 8), m.w(a + 12))
            break
    tick = LT.bdecode(MT.TICK_AT, m.w(MT.TICK_AT) & ~1)
    a = tick
    while True:
        w = m.w(a)
        if w >> 26 == 18 and not w & 3 and not MT.CAVE <= LT.bdecode(a, w) < MT.LIMIT:
            break
        a += 4
    return dict(h_tst=hands[0], h_tsp=hands[1], mt_tick=tick), dict(sh_tick=LT.bdecode(a, m.w(a)))


def draw_world(TG, path):
    from unicorn import UC_HOOK_MEM_WRITE
    m = World(path, code_at=TG.LIMIT + 0x100)
    m.stub(0x033730A0, lambda e: None)   # (the tube draw's psq matrix helper: it only feeds the vertices)
    m.memcpy, m.low = [], []
    m.stub(MEMCPY, lambda e: e.memcpy.append(e.r(3)))
    m.mu.hook_add(UC_HOOK_MEM_WRITE, lambda mu, acc, a, sz, v, ud: m.low.append(a), None, 0, 0xFFFF)
    return m


def draw_trail(m, tube):
    """a live trail for the sword (0x032F804C: +0xAC / +0xB4) or tube (0x032F7608: +0xAC / +0xB0) draw: two nodes of
    4 points; each geometry a vtable of logs (+0x34 visible, +0xCC lock: a fresh buffer or 0, +0x12C / +0x15C)"""
    t = m.alloc(0x100, b'\0')
    geoms = {}
    for off in ((0xAC, 0xB0) if tube else (0xAC, 0xB4)):
        g, vt = m.alloc(0x200, b'\0'), m.alloc(0x200, b'\0')
        m.setw(g, vt)
        st = dict(log=[], fail=False, bufs=[])

        def vis(e, st=st):
            st['log'].append(('vis', e.r(4)))

        def lock(e, st=st):
            st['log'].append('lock')
            if st['fail']:
                return 0
            b = e.alloc(0x2000, b'\0')
            st['bufs'].append(b)
            return b
        for o, f in ((0x34, vis), (0xCC, lock), (0x12C, lambda e, st=st: st['log'].append('12c')),
                     (0x15C, lambda e, st=st: st['log'].append('15c'))):
            a = m.alloc(8)
            m.stub(a, f)
            m.setw(vt + o, a)
        m.setw(t + off, g)
        geoms[off] = st
    if tube:
        m.setw(t + 0x14, 1)
        m.mu.mem_write(t + 0xCE, b'\1')
    m.setw(t + 0x10, 2)
    nodes = m.alloc(0x60, b'\0')
    m.setw(t + 0xB8, nodes)
    m.setw(nodes + 0x2C, nodes + 0x30)
    for n in (nodes, nodes + 0x30):
        m.setw(n + 0x24, 4)
        m.setw(n + 0x28, fbits(1.0))
    return t, geoms


def draw(m, fn, t, geoms):
    """one frame of the draw: -> (fault pc or None, writes to page 0, memcpy destinations, saved regs kept)"""
    from unicorn import UcError
    from unicorn.ppc_const import UC_PPC_REG_PC
    m.low[:], m.memcpy[:] = [], []
    for st in geoms.values():
        st['log'][:] = []
    try:
        m.go(fn, {3: t})
        return None, list(m.low), list(m.memcpy), m.kept()
    except UcError:
        return hex(m.mu.reg_read(UC_PPC_REG_PC)), list(m.low), list(m.memcpy), False


def guard_draw_tests(TG, path, base):
    for fn, tube, name in ((SWORD_DRAW, False, 'sword draw 0x032F804C'), (TUBE_DRAW, True, 'tube draw 0x032F7608')):
        second = 0xB0 if tube else 0xB4
        res = {}
        for which, pth in (('base', base), ('patched', path)):
            for mode in ('ok', 'first', 'second'):
                m = draw_world(TG, pth)
                t, g = draw_trail(m, tube)
                if mode == 'first':
                    g[0xAC]['fail'] = True
                if mode == 'second':
                    g[second]['fail'] = True
                r = draw(m, fn, t, g)
                bufs = [bytes(m.mu.mem_read(b, 0x400)) for off in sorted(g) for b in g[off]['bufs']]
                res[which, mode] = (r, {o: list(g[o]['log']) for o in g}, bufs)
                if which == 'patched' and mode == 'first':
                    g[0xAC]['fail'] = False         # the next frame: room again
                    res['again'] = (draw(m, fn, t, g), {o: list(g[o]['log']) for o in g})
        b_ok, p_ok = res['base', 'ok'], res['patched', 'ok']
        want_logs = b_ok[1] if not tube else {o: [x for y in b_ok[1][o] for x in ([y, ('vis', 1)] if y == 'lock' else
                                                                                  [y])] for o in b_ok[1]}
        check('%s, the locks succeed: patched draws as BASE (the same vertices; the same calls%s), returns, r14 - r31 '
              'and the stack kept' % (name, ', + each tube lock\'s show' if tube else ''),
              (p_ok[0], p_ok[1], p_ok[2] == b_ok[2], len(p_ok[2])), (b_ok[0], want_logs, True, 2))
        bf = res['base', 'first'][0]
        check('%s, the first lock (+0xAC) returns 0: BASE writes through it (faults writing page 0 at %s, the game\'s '
              'crash)' % (name, bf[0]), (bf[0] is not None, bf[1][:1]), (True, [0]))
        pf, logs, _b = res['patched', 'first']
        hidden = {0xAC: ['lock', ('vis', 0)], second: [('vis', 0)]} if tube else \
            {0xAC: [('vis', 0), 'lock'], second: [('vis', 0)]}
        check('... patched: no write to page 0, no memcpy, back from its epilogue (r14 - r31, stack kept); both '
              'geometries hidden for the frame', (pf, logs if not tube else {o: [x for x in logs[o] if x != '12c']
                                                                             for o in logs}),
              ((None, [], [], True), hidden))
        if tube:
            ag, alogs = res['again']
            check('... the next frame the lock has room: both drawn and shown again (each lock, then its show)',
                  (ag, [alogs[o][alogs[o].index('lock') + 1] for o in (0xAC, 0xB0)]),
                  ((None, [], ag[2], True), [('vis', 1), ('vis', 1)]))
        bs = res['base', 'second'][0]
        check('%s, the second lock (+0x%X) returns 0: BASE copies the vertices to it (memcpy to 0)' % (name, second),
              bs[2], [0])
        ps, logs, _b = res['patched', 'second']
        check('... patched: no memcpy, no write to page 0; +0x%X hidden, +0xAC drawn as BASE draws it; registers kept'
              % second, (ps, logs[second][-1:], logs[0xAC] == res['base', 'second'][1][0xAC] +
                         ([('vis', 1)] if tube else [])), ((None, [], [], True), [('vis', 0)], True))


def guard_cap_tests(TG, path, base):
    def world(pth):
        m = World(pth, create_at=0x032F912C, code_at=TG.LIMIT + 0x100)
        m.L, m.s = tg_labels(m)
        em = trail_world(m)
        for x in m.fighters:
            x['em'] = em(x['acc'])
        m.destroyed = []
        m.stub(0x032F50C0, lambda e: e.destroyed.append(e.r(3)))
        return m
    p, b = world(path), world(base)

    def glows(m, x, n, terminate=1):
        g = list(GLOW)
        g[MT.GLOW_TERM] = terminate
        out = []
        for _k in range(n):
            m.made = []
            m.handler(MT.SWORD_GLOW, x['acc'], g)
            out += m.made
        return out

    def start(m, x, ident):
        m.made = []
        m.handler(m.L['h_tst'], x['acc'], [ident] + list(GLOW))
        return m.made[0] if m.made else None

    def chain(m, at):
        out, t = [], m.w(at)
        while t and len(out) < 2000:
            out.append(t)
            t = m.w(t + 0xA8)
        return out

    def live(m, x=None):
        return [t for t in chain(m, m.tmgr + 0x10) if x is None or m.w(t + 0x38) & 0x3FFF == m.w(x['em'] + 0x10)]

    def dying(m):
        return chain(m, m.tmgr + 0x14)

    def tick(m):
        m.calls = []
        m.go(MT.TICK_AT, {3: 0x1234}, until=m.s['sh_tick'])
        return m.calls

    def recorded(m):
        return sorted((m.w(MT.TABLE_AT + k * MT.TENT + MT.E_ID), m.w(MT.TABLE_AT + k * MT.TENT + MT.E_T))
                      for k in range(MT.N_TR) if m.w(MT.TABLE_AT + k * MT.TENT))

    def clear(m):
        for t in list(m.trails()):
            m.go(MT.KILL_FN, {3: m.tmgr, 4: t})
        tick(m)
    P = [x for x in p.fighters]
    B = [x for x in b.fighters]
    # the leak: a thread making four Terminate=1 Sword_Glows a frame, no status change
    other = glows(p, P[1], 3), glows(b, B[1], 3)
    made_p = glows(p, P[0], 400)
    made_b = glows(b, B[0], 400)
    check('the leak (the user\'s up tilt thread: four Terminate=1 Sword_Glows a frame for 100 frames, no status '
          'change): BASE keeps all 400 of the fighter\'s trails live', len(live(b, B[0])), 400)
    check('... patched: %d live (the newest), the rest killed by the create (to the dying list), another fighter\'s '
          '3 kept' % TG.OCAP, (live(p, P[0]) == made_p[::-1][:TG.OCAP], len(dying(p)), [t in live(p) for t in other[0]]),
          (True, 400 - TG.OCAP, [True] * 3))
    check('... BASE kept the other fighter\'s too', [t in live(b) for t in other[1]], [True] * 3)
    # the dying list: freed by the draw loop's countdown (5 frames: 0x032F9084 on, the game's own code)
    frame = SP0 - 0x100
    p.setw(frame + 0x1C, RET)
    for _f in range(5):
        p.go(0x032F9084, {29: p.tmgr}, sp=frame)
    check('... the killed ones freed by the draw loop after 5 frames (0x032F88F0 -> the destroy 0x032F50C0), the dying '
          'list empty', (len(p.destroyed), dying(p)), (400 - TG.OCAP, []))
    clear(p)
    # motion_trail's persistent trails are the last to go
    held = [start(p, P[2], k) for k in (1, 2, 3, 4)]
    g = glows(p, P[2], 40)
    check('Trail_Start(1 - 4) then 40 Sword_Glows on one fighter: the four persistent trails kept (and recorded), '
          'the newest 8 glows with them', (all(t in p.trails() for t in held), [i for i, _t in recorded(p)],
                                          sorted(live(p, P[2])) == sorted(held + g[-(TG.OCAP - 4):])),
          (True, [1, 2, 3, 4], True))
    held4 = [start(p, P[3], k) for k in range(1, TG.OCAP + 1)]
    check('%d persistent trails on another (the table: 16 in all)' % TG.OCAP, len(recorded(p)), 4 + TG.OCAP)
    g4 = glows(p, P[3], 1)
    c = tick(p)
    check('... a Sword_Glow there with only persistent ones up: the oldest of them goes (ID 1), its entry dropped by '
          'the tick (no call)', (held4[0] in p.trails(), g4[0] in p.trails(), len(live(p, P[3])),
                                 sorted(i for i, t in recorded(p) if t in held4), c),
          (False, True, TG.OCAP, list(range(2, TG.OCAP + 1)), []))
    clear(p)
    for x in p.fighters:
        p.handler(p.L['h_tsp'], x['acc'], [-1, 0])
    tick(p)
    # the overall cap
    for x in P:
        glows(p, x, TG.OCAP)
    first = live(p, P[0])[-1]
    check('4 fighters x %d: %d live' % (TG.OCAP, 4 * TG.OCAP), len(p.trails()), 4 * TG.OCAP)
    req = p.alloc(0x40, b'\0')
    p.setw(req + 0x20, 0)                                        # (a key without the EffectModule's 0x10000)
    p.made = []
    p.go(0x0334CC10, {3: req})
    check('... one more from elsewhere (the create with a key of 0): the oldest overall goes, %d live, the new one up; '
          'r14 - r31 and the stack kept, r3 its handle' % TG.GCAP,
          (first in p.trails(), len(p.trails()), p.made[0] in p.trails(), p.kept(), p.r(3) == p.w(p.made[0])),
          (False, TG.GCAP, True, True, True))
    clear(p)
    # the replace: the same ID again (a script looping Trail_Start) never piles up
    d0 = len(dying(p))
    ts = [start(p, P[0], 1) for _k in range(50)]
    check('Trail_Start(1) 50 times: one live (the last), recorded once; 49 more on the dying list', (
        p.trails(), [i for i, _t in recorded(p)], len(dying(p)) - d0), ([ts[-1]], [1], 49))
    p.handler(p.L['h_tsp'], P[0]['acc'], [-1, 0])
    tick(p)
    # a record dropped without a call (a new battle object / a restore): its trail is an ordinary Terminate 0 one
    for m, x in ((p, P[1]), (b, B[1])):
        clear(m) if m is p else None
        x['orphan'] = start(m, x, 5)
        save = m.w(MT.BATTLE)
        m.setw(MT.BATTLE, m.alloc(0x40, b'\0'))
        tick(m)
        m.setw(MT.BATTLE, save)
        for _k in range(5):                                    # five moves: their trails end at each action end
            glows(m, x, 3)
            m.go(0x02C2C0A4, {3: x['em'], 4: 0x4000, 5: 0})
    check('a record dropped without a call (the battle object changed): the trail left live, the action ends never '
          'end it (no 0x4000 in its key): BASE and patched alike',
          (B[1]['orphan'] in b.trails(), P[1]['orphan'] in p.trails(), recorded(p)), (True, True, []))
    glows(b, B[1], 40, terminate=0)
    glows(p, P[1], TG.OCAP, terminate=0)
    check('... BASE: it stays up for good (40 more trails, still there); patched: %d more trails on that object and '
          'it is the first to go' % TG.OCAP, (B[1]['orphan'] in b.trails(), P[1]['orphan'] in p.trails(),
                                             len(live(p, P[1]))), (True, False, TG.OCAP))


def main():
    path, base = sys.argv[1], sys.argv[2]
    if '--guard' in sys.argv[3:]:
        TG, _L = guard_exe_tests(path, base)
        guard_draw_tests(TG, path, base)
        guard_cap_tests(TG, path, base)
        print('%d failure(s)' % len(FAILS))
        sys.exit(1 if FAILS else 0)
    words, L, s = exe_tests(path, base)
    e, b = World(path), World(base)
    e.L, e.s = L, s
    table_tests(e, b)
    we = motion_tests(e, b)
    thread_tests(e, we)
    trail_tests(e, b, we)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
