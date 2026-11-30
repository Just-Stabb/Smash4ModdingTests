#!/usr/bin/env python3
"""(2.6) Stage gimmicks (stage_gimmicks.py) in unicorn, on the game's own code: the damage floors' answer through the
fighter's entry 0x03142764, and the generic setup's epilogue making the stage file's ladders, springs and water with
the game's own gimmick classes.

  python3 tools/sm4shclonetool/tests/stage_gimmicks_test.py PATCHED.rpx

PATCHED: an executable the tool patched with at least one stage clone (run_all's build 3). The machine is
stage_motion_test's (the heap allocators, the imports and the paired-single saves stubbed). The stage, its lvd
records (stage +0x1D4 / +0x1D8, 0x9C bytes each, the holder's +8 the document) and the documents (general shapes
+0x6C / +0x70, general points +0x74 / +0x78, 0x10C-byte elements: the tag at +0x40, the type at +0xEC, the values at
+0xF0) are made by hand with the layout the game's code reads (stage_gimmicks.py's docstring); the stage's vtable
(+0x111C) is the game's StageBaseCafe one (0x1011D27C). Everything from the hooks down is the game's code: the lvd
walk (0x0314C5B8 / 0x0314C5F0), the floor fills (0x0314C218, 0x0314C330), GconEventLadder / GconEventSpring /
GconArea with their data, place and start functions, GimmickControllerBase, the gimmick module's area code. Only the
battle object world under them is stood in for: the battle object maker 0x02BF1E6C (a battle object whose module
accessor gives a gimmick module of 0x400 bytes, every virtual a `li r3, 0`), its module set-up 0x0312E850 and the
manager's registrations 0x02BF21FC / 0x02BF223C / 0x02BFDD4C / 0x02BFEA2C (counted). The areas are then read back
with the game's own getters, as the fighter reads them: the event area (0x0313709C) and the water (0x03137064).

Checks:
- the hooks: 0x0314279C and 0x02D1CF64 are branches into the patch;
- floors (0x03142764, as the fighter's ground code calls it): on a stage clone with `_tag_DMG0001` (damage, angle,
  growth) and `_tag_DMK0001` (base, set knockback, effect) spikes answer 1 with those values and every other field the
  generic stage's own default (0x0314C218's fill); lava with only `_tag_DMG0002`: those three, the rest the default;
  frostbite without settings: the generic answer (0, untouched default) as before; the hurt floor (type 4) answers 1
  with damage 25.0, angle 361, growth 100, base 50 on a new stage slot (StageBase's +0x364: the 1.6 note confirmed);
  a vanilla stage (0x15, 0x7F) and a kind past the tool's with the same file: exactly as the unpatched game (0, the
  default); the settings found in a second lvd file of the stage too;
- setup (from the hook, the epilogue's frame as the setup leaves it): a `_tag_LDR` rectangle makes a GconEventLadder
  (its class's vtable, the data its class gets on Angeland / 75m, bottom at the rectangle's bottom centre, top at its
  top, its event area 0x10 around the rectangle), a `_tag_SPR` rectangle a GconEventSpring (Flat Zone X's data, size
  given, centred; the power from the point with the same tag, else the game's 2.0; event 0xE), a `_tag_WTR` rectangle
  a GconArea with Delfino Plaza's water data (group 0x1B, the rectangle's centre and size; the swim getter: on, 0.0,
  0.0, 1); one battle object each (category 3, kind 0xA), each started; the setup's result and r26-r31 as the
  epilogue restores them; a point / circle tagged so, other tags and the Final Smash points make nothing;
- a vanilla stage and a stage clone with no tags: nothing made, the result as it was.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import stage_motion_test as MT  # noqa: E402
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import stage_gimmicks as G  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402
from unicorn import Uc, UC_HOOK_CODE  # noqa: E402,F401

FAILS = []
STAGE_VT = 0x1011D27C                  # StageBaseCafe's vtable (stage +0x111C)
LADDER_VT, SPRING_VT, AREA_VT = 0x100CEEE4, 0x101680A4, 0x10167AEC     # the classes' vtables (+0x30)
LADDER_DATA, SPRING_DATA = 0x02A87E0C, 0x0312BB48                        # their vtable +0x94
EVENT_GET, WATER_GET = 0x0313709C, 0x03137064
BO_NEW, BO_MODULES = 0x02BF1E6C, 0x0312E850
BO_CALLS = {'bo_msg': 0x02BF21FC, 'bo_on': 0x02BF223C, 'coll_a': 0x02BFDD4C, 'coll_b': 0x02BFEA2C}


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def near(a, b, tol=1e-4):
    return len(a) == len(b) and all(abs(p - q) <= tol for p, q in zip(a, b))


class M(MT.M):
    """stage_motion_test's machine with a battle object world for the gimmicks"""

    def __init__(self, path):
        super().__init__(path)
        self.bos = []
        self.stub(BO_NEW, self.new_bo, count='bo')
        self.stub(BO_MODULES, lambda: None, count='modules')
        for k, a in BO_CALLS.items():
            self.stub(a, lambda: None, count=k)
        self.data_seen = []
        for a in (LADDER_DATA, SPRING_DATA):
            self.mu.hook_add(UC_HOOK_CODE, lambda uc, addr, s, u: self.data_seen.append(
                (addr, bytes(self.mu.mem_read(self.r(4), 0x2C)), self.r(5))), begin=a, end=a)

    def ga(self, a):
        """a game data address where this image has it (a console's loader moves the game)"""
        mv = getattr(self.mu, '_mv', None)
        return mv.to(a) if mv is not None else a

    def new_bo(self):
        bo, acc, x, vt, mod, mvt = (self.alloc(n) for n in (0x200, 0x200, 0x40, 0x400, 0x400, 0x400))
        nop = self.code('li r3, 0\nblr')
        for o in range(0, 0x400, 4):
            self.setw(vt + o, nop)
            self.setw(mvt + o, nop)
        self.setw(vt + 0x16C, self.code('lis r3, 0x%04X\nori r3, r3, 0x%04X\nblr' % (mod >> 16, mod & 0xFFFF)))
        self.setw(x, vt)
        self.setw(mod, mvt)
        self.setw(bo + 0x28, acc)
        self.setw(acc + 0xE4, x)
        self.setw(bo, 0x30000000 | len(self.bos))
        self.bos.append({'bo': bo, 'mod': mod, 'args': [self.r(i) for i in range(4, 7)]})
        return bo

    # ---- the stage's lvd files
    def elem(self, tag, typ, v):
        e = self.alloc(G.E_SIZE)
        self.mu.mem_write(e + G.E_TAG, tag.encode() + b'\0')
        self.setw(e + G.E_TYPE, typ)
        for i, x in enumerate(v):
            self.setf(e + G.E_V + 4 * i, x)
        return e

    def doc(self, shapes=(), points=()):
        d = self.alloc(0x100)
        for off, lst in ((G.SHAPES, shapes), (G.POINTS, points)):
            arr = self.alloc(G.E_SIZE * max(1, len(lst)))
            for i, e in enumerate(lst):
                self.mu.mem_write(arr + G.E_SIZE * i, bytes(self.mu.mem_read(e, G.E_SIZE)))
            self.setw(d + off, len(lst))
            self.setw(d + off + 4, arr)
        return d

    def stage(self, kind, docs):
        st = self.alloc(0x1400)
        self.setw(st, kind)
        self.setw(st + 0x111C, self.ga(STAGE_VT))
        recs = self.alloc(0x9C * len(docs) + 4)
        for i, d in enumerate(docs):
            h = self.alloc(0x20)
            self.setw(h + 8, d)
            self.setw(recs + 0x9C * i, h)
        for o in (0x1D4, 0x1D8, 0x1DC):
            self.setw(st + o, recs + (0 if o == 0x1D4 else 0x9C * len(docs)))
        return st

    # ---- runs
    def floor(self, st, typ):
        atk = self.alloc(0x80, b'\xEE')
        r = self.call(G.FLOOR_ENTRY, st, typ, atk)
        return r, atk

    def attack(self, atk):
        b = lambda o: self.mu.mem_read(atk + o, 1)[0]  # noqa: E731
        return {'damage': round(self.fl(atk + 0x1C), 4), 'angle': self.w(atk + 0x24), 'growth': self.w(atk + 0x28),
                'set': self.w(atk + 0x2C), 'base': self.w(atk + 0x30), 'effect': b(0x47)}

    def setup(self, st, r3=0x1234ABCD):
        """the setup's epilogue from its hook, with its frame: r26-r31 saved at 0x240, the return address at 0x29C"""
        fr = MT.STACK - 0x800
        self.mu.mem_write(fr, bytes(0x2A0))
        saved = [0x26000000 + i for i in range(6)]
        for i, v in enumerate(saved):
            self.setw(fr + 0x240 + 4 * i, v)
        self.setw(fr + 0x29C, MT.RET)
        self.mu.reg_write(MT.Rg(30), st)
        self.mu.reg_write(MT.Rg(3), r3)
        self.mu.reg_write(MT.Rg(1), fr)
        self.mu.emu_start(G.SETUP_HOOK, MT.RET, count=5000000)
        return self.r(3), [self.r(26 + i) for i in range(6)] == saved

    def objects(self, vt):
        """the gimmicks whose class vtable (+0x30) is vt, in the order made"""
        import numpy as np
        mem = bytes(self.mu.mem_read(MT.HEAP, self.heap - MT.HEAP))
        a = np.frombuffer(mem[:len(mem) // 4 * 4], dtype='>u4')
        return [MT.HEAP + 4 * int(i) - 0x30 for i in np.nonzero(a == self.ga(vt))[0]]

    def area(self, bo):
        """(header, x, y, w, h) of the gimmick module's first area, its event params, its water params"""
        mod = bo['mod']
        out = self.alloc(0x40)
        ev = self.call(EVENT_GET, mod, out)
        evp = [self.w(out + 4 * i) for i in range(7)]
        wa = self.call(WATER_GET, mod, out)
        wap = (self.mu.mem_read(out, 2), round(self.fl(out + 4), 4), round(self.fl(out + 8), 4),
               self.mu.mem_read(out + 12, 1)[0])
        return ((self.w(mod + 0x2C) >> 16) & 0xFF, [round(self.fl(mod + 0x3C + 4 * i), 4) for i in range(4)],
                (ev, evp), (wa, (int.from_bytes(bytes(wap[0]), 'big'),) + wap[1:]))

    def vec(self, a, n=3):
        return [round(self.fl(a + 4 * i), 4) for i in range(n)]


def main():
    patched = sys.argv[1]
    base, rec = X.find_marker(Rpx(patched))
    reg = rec['registry']
    n = len(reg['stages'])
    check('the registry has stage clones (%d): kinds 0x80-0x%X' % (n, 0x80 + 2 * n - 1), n > 0)
    m = M(patched)
    first = G.FIRST_KIND
    for a, what in ((G.FLOOR_HOOK, 'floor answer (was lwz r0, 0x35C(r12))'), (G.SETUP_HOOK, 'setup (was lmw r26)')):
        w = m.w(a)
        check('the hook 0x%08X (%s) is a branch into the patch' % (a, what), (w >> 26, w != G.one(a, dict(
            G.ORIGINAL)[a])), (18, True))

    lay = X.layout(base, reg)
    lo, hi = lay['stage_gimmicks']
    from sm4shclonetool import areas as A
    clash = [k for k, (a, b) in lay.items() if k != 'stage_gimmicks' and b > a and a < hi and lo < b]
    hub = (A.HUB[0] - A.AREAS[A.CLONETOOL][1] + base, A.HUB[0] - A.AREAS[A.CLONETOOL][1] + base + A.HUB[1])
    check('the part\'s room (0x%X bytes after stage motion): inside Sm4shCloneTool\'s area, clear of the hub and of every '
          'other part; its hooks above the lowest catalogued hook (the hub in their reach)' % (hi - lo),
          (0 < lo - base and hi - base <= A.AREAS[A.CLONETOOL][2], clash, hi <= hub[0] or lo >= hub[1],
           min(G.FLOOR_HOOK, G.SETUP_HOOK) >= A.LOWEST_HOOK), (True, [], True, True))

    # ---- damage floors
    pts = [m.elem('_tag_DMG0001_Spikes', 4, (12.0, 45.0, 80.0)), m.elem('_tag_DMK0001_Spikes', 4, (30.0, 10.0, 5.0)),
           m.elem('_tag____0000_KirifudaPikmin', 4, (0.0, 90.0, 0.0)), m.elem('_tag_DMG0002_Lava', 4, (8.5, 70.0, 95.0))]
    st = m.stage(first, [m.doc(points=pts)])
    vs = m.stage(0x15, [m.doc(points=pts)])
    van = {t: m.attack(m.floor(vs, t)[1]) for t in (1, 2, 3)}
    r, atk = m.floor(st, 1)
    want = dict(van[1], damage=12.0, angle=45, growth=80, base=30, set=10, effect=5)
    check('spikes on the stage clone: answer 1, the settings\' damage / angle / growth / base / set knockback / effect',
          (r, m.attack(atk)), (1, want))
    raw = bytes(m.mu.mem_read(atk, 0x78))
    base_fill = bytes(m.mu.mem_read(m.floor(vs, 1)[1], 0x78))
    diff = sorted({i & ~3 for i in range(0x78) if raw[i] != base_fill[i]})
    check('spikes: every other byte of the attack the generic stage\'s own fill (0x0314C218)', diff,
          [0x1C, 0x24, 0x28, 0x2C, 0x30, 0x44])
    r, atk = m.floor(st, 2)
    check('lava with only _tag_DMG0002: answer 1, its three values, the rest the generic default',
          (r, m.attack(atk)), (1, dict(van[2], damage=8.5, angle=70, growth=95)))
    r, atk = m.floor(st, 3)
    check('frostbite without settings: the generic answer as before (0, the default attack)', (r, m.attack(atk)),
          (0, van[3]))
    r, atk = m.floor(st, 4)
    check('hurt floor (type 4) on a new stage slot: answer 1, damage 25.0, angle 361, growth 100, base 50 '
          '(StageBase +0x364, 0x0314C330)', (r, [m.attack(atk)[k] for k in ('damage', 'angle', 'growth', 'base')]),
          (1, [25.0, 361, 100, 50]))
    for kind in (0x15, 0x7F, first + 2 * n):
        ks = m.stage(kind, [m.doc(points=pts)])
        got = [(m.floor(ks, t)[0], m.attack(m.floor(ks, t)[1])) for t in (1, 2, 3)]
        check('kind 0x%X (%s) with the same file: spikes / lava / frostbite as the unpatched game (0, the default)' % (
            kind, 'not a stage clone' if kind < first else 'past the tool\'s stage clones'),
            got, [(0, van[t]) for t in (1, 2, 3)])
    two = m.stage(first + 1, [m.doc(points=pts[2:3]), m.doc(points=pts[:2])])
    r, atk = m.floor(two, 1)
    check('Omega form, the settings in the stage\'s second lvd file: found (answer 1, damage 12.0)',
          (r, m.attack(atk)['damage']), (1, 12.0))

    # ---- setup: ladders, springs, water
    shapes = [m.elem('_tag_LDR0001_Ladder', 3, (40.0, 60.0, 20.0, 80.0)),
              m.elem('_tag_SPR0001_Spring', 3, (-30.0, -6.0, 0.0, 8.0)),
              m.elem('_tag_WTR0001_Water', 3, (-100.0, 100.0, -60.0, -10.0)),
              m.elem('_tag_SPR0002_Spring', 3, (0.0, 13.0, 0.0, 7.0)),
              m.elem('_tag_LDR0002_NotARect', 1, (5.0, 5.0, 0.0, 0.0)),
              m.elem('_tag_WTR0002_Circle', 2, (0.0, 0.0, 30.0, 0.0)),
              m.elem('_tag_AIR0001_00_Wind01', 3, (-50.0, 50.0, 0.0, 10.0))]
    sp = [m.elem('_tag_SPR0001_Power', 4, (3.5, 0.0, 0.0))] + pts[2:3]
    st = m.stage(first, [m.doc(shapes=shapes[:2]), m.doc(shapes=shapes[2:], points=sp)])
    nb = len(m.bos)
    res, kept = m.setup(st)
    check('setup on the stage clone: the setup\'s result returned, r26-r31 as the epilogue restores them',
          (res, kept), (0x1234ABCD, True))
    made = m.bos[nb:]
    check('one battle object each (category 3, kind 0xA: GconArea\'s), 4 made (ladder, spring, water, spring), each '
          'started (0x03133E4C -> the manager, 0x02BF223C)',
          ([b['args'][:2] for b in made], m.calls.get('bo_on', 0)), ([[3, 0xA]] * 4, 4))
    lad, spr, wat = m.objects(LADDER_VT), m.objects(SPRING_VT), m.objects(AREA_VT)
    check('the objects are the game\'s classes: 1 GconEventLadder, 2 GconEventSpring, 1 GconArea',
          (len(lad), len(spr), len(wat)), (1, 2, 1))
    L = lad[0]
    check('ladder: placed at the rectangle\'s bottom centre (50, 20), top (50, 80), bottom (50, 20)',
          (m.vec(L + 0x38), m.vec(L + 0xA0), m.vec(L + 0xAC)), ([50.0, 20.0, 0.0], [50.0, 80.0, 0.0],
                                                                 [50.0, 20.0, 0.0]))
    d = [x for x in m.data_seen if x[0] == LADDER_DATA][0][1]
    check('ladder: its data as Angeland / 75m give theirs (0, 0, width 20, height 60, 0, 0, 0, 0, 0x50000000, -1, 0, '
          '0, 0x50000000)', list(struct.unpack('>4f2I4I2HI', d[:0x2C])) if False else
          [struct.unpack_from('>f', d, o)[0] for o in (0, 4, 8, 12)] + [struct.unpack_from('>I', d, o)[0] for o in (
              0x10, 0x14, 0x18, 0x1C, 0x20, 0x24, 0x28)],
          [0.0, 0.0, 20.0, 60.0, 0, 0, 0x50000000, 0xFFFFFFFF, 0, 0, 0x50000000])
    group, rect, (ev, evp), (wa, _w) = m.area(made[0])
    check('ladder: its event area as the fighter reads it (0x0313709C): event 0x10, kind 2; the area centred at +30 '
          'above its place, 20 x 60 (the rectangle)', (ev, evp[1], rect, wa), (1, 0x00100200, [0.0, 30.0, 20.0, 60.0], 0))
    s1, s2 = spr
    check('springs: centred on their rectangles ((-18, 4), (6.5, 3.5)), power 3.5 from _tag_SPR0001\'s point, the '
          'game\'s 2.0 for the other', [m.vec(s1 + 0x38, 2) + [round(m.fl(s1 + 0xAC), 4)],
                                        m.vec(s2 + 0x38, 2) + [round(m.fl(s2 + 0xAC), 4)]],
          [[-18.0, 4.0, 3.5], [6.5, 3.5, 2.0]])
    sd = [x for x in m.data_seen if x[0] == SPRING_DATA]
    check('springs: their data as Flat Zone X gives its spring (0, 0, width, height, 0..., the size given: r5 1)',
          [([struct.unpack_from('>f', x[1], o)[0] for o in (0, 4, 8, 12)], x[2]) for x in sd],
          [([0.0, 0.0, 24.0, 8.0], 1), ([0.0, 0.0, 13.0, 7.0], 1)])
    a1, a3 = m.area(made[1]), m.area(made[3])
    check('springs: event 0xE areas of their size around their place, as the fighter reads them',
          [(a[2][0], a[2][1][1], a[1]) for a in (a1, a3)],
          [(1, 0x000E0200, [0.0, 0.0, 24.0, 8.0]), (1, 0x000E0200, [0.0, 0.0, 13.0, 7.0])])
    group, rect, (ev, _e), (wa, wap) = m.area(made[2])
    check('water: a GconArea with Delfino Plaza\'s water data: group 0x1B at the rectangle\'s centre (0, -35), '
          '200 x 50; the swim getter (0x03137064): on 1, 0.0, 0.0, 1; no event', (group, rect, wa, wap, ev),
          (0x1B, [0.0, -35.0, 200.0, 50.0], 1, (1, 0.0, 0.0, 1), 0))

    # ---- nothing on vanilla stages and on stage clones without tags
    for kind, docs, what in ((0x15, [m.doc(shapes=shapes, points=sp)], 'a vanilla stage (0x15) with the same file'),
                             (0x7F, [m.doc(shapes=shapes, points=sp)], 'kind 0x7F with the same file'),
                             (first + 2 * n, [m.doc(shapes=shapes)], 'a kind past the tool\'s with the same file'),
                             (first, [m.doc(shapes=shapes[4:], points=pts)], 'a stage clone with only other shapes'),
                             (first + 1, [], 'a stage clone without lvd files')):
        nb = len(m.bos)
        res = m.setup(m.stage(kind, docs), r3=0x0BADF00D)
        check('setup, %s: nothing made, the result and r26-r31 as they were' % what, (len(m.bos) - nb, res),
              (0, (0x0BADF00D, True)))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
