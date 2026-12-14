#!/usr/bin/env python3
"""tools/line_guard_cave.py's tests, in unicorn on the executables' own code (the files are only read):

  python3 tools/line_guard_test.py OUT.rpx IN.rpx      (IN: the chain step before line_guard; OUT: line_guard over it)

1. The words: OUT is IN with the builder's words and nothing else (text up to the region, data); the region's header
   keeps the hooked words' old values; no relocation on a hooked word; a second build over OUT is refused.
2. The crash as it happened (session 29 frame 8566): a pool accessor left from a dead weapon with the 0x10-byte
   placeholder GroundModule (vtable 0x100F87C4, its +0x18 past its end 0) still in acmd_ext's cache under a WorkModule
   address a new block now has; the block's LINE_TEST write (world space, every line: mode 1) before its first
   per-frame hook. IN faults reading 0x244 at 0x02C39FEC (the game's ray check, as in the minidump); OUT doesn't.
3. OUT's set-up hook: WM_RESET on the new block clears the dead object's entry (only that one: an entry with the
   object's own accessor, an object set up again, is kept and its LINE_TEST works at once; the chain it hooked
   still runs to the set-up's next word, with the replayed lwz r3, 0x28(r31) and r11 / r31 / r1 kept); LINE_TEST then
   reads 0 (no accessor yet, as for any new object) and, after the block's own per-frame hook, tests its own
   GroundModule. IN's set-up leaves the entry (the fault again).
4. OUT's ray guard through Line_Test (ACMD, the object's own accessor): the six GroundModule classes with the game's
   full ray check are tested (the ray check called, a floor met); the placeholder class, a GroundModule whose +0x18 is 0,
   one outside MEM2 or misaligned, a vtable outside the data: nothing met (the end, the whole length), the ray check
   not called, no fault. IN with the placeholder faults.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd_ext_cave as C  # noqa: E402
import kind_expand as K  # noqa: E402
import line_guard_cave as LG  # noqa: E402
import line_test_cave as L  # noqa: E402
from acmd_ext_test import check, r32, w32, run, fcall, RET  # noqa: E402
import acmd_ext_test  # noqa: E402
from line_test_test import stubs, STUB, FGET, FSET  # noqa: E402
from stage_slot_test import machine  # noqa: E402
from unicorn import UcError  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_3, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_11,  # noqa: E402
                               UC_PPC_REG_31, UC_PPC_REG_1, UC_PPC_REG_PC)

FULL_VTS = (0x100D3178, 0x100DC418, 0x100DD24C, 0x100ED868, 0x10106D74, 0x1012BB74)   # +0x474 = 0x02C39FB4
WEAPON_GM_VT = 0x10106D74        # the weapon kinds' full class (0x02C33460: Mario's fireball's row, the cement kinds')
NULL_GM_VT = LG.NULL_GM_VT
X = lambda i: 0x0F000000 + L.VAR_LO + i               # noqa: E731
FAULT_PC = 0x02C39FEC            # lwz r5, 0x244(r9)


def same_words(img, bimg, words, ranges):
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
                    if struct.unpack('>I', y[i:i + 4])[0] != words.get(at, struct.unpack('>I', x[i:i + 4])[0]):
                        bad.append(hex(at))
    return bad


def exe_tests(out, inp):
    img, bimg = K.Image(out), K.Image(inp)
    words, lab, s = LG.build(bimg.w)
    hooks = LG.hooks(s)
    check('the patched file holds the builder\'s words over IN (%d words)' % len(words),
          [hex(a) for a, w in sorted(words.items()) if img.w(a) != w], [])
    check('nothing else differs from IN (text to 0x%08X, data 0x10000000 - 0x10800000); the rest of the region 0' %
          LG.CAVE, (same_words(img, bimg, words, ((0x02000020, LG.CAVE), (0x10000000, 0x10800000))),
                    [hex(a) for a in range(LG.CAVE, LG.LIMIT, 4) if a not in words and img.w(a)]), ([], []))
    check('the hooks: lt_core\'s ray bctrl 0x04BCA1A4, WM_RESET 0x02BF5864, the trampoline 0x037EE50C',
          [hex(a) for a in hooks], ['0x4bca1a4', '0x2bf5864', '0x37ee50c'])
    check('IN\'s words there: bctrl, a b (the reset chain), 0', [hex(bimg.w(a)) for a in hooks[:1]] +
          [bimg.w(hooks[1]) >> 26, bimg.w(hooks[2])], ['0x4e800421', 18, 0])
    check('OUT: bl lg_ray, b 0x037EE50C, b lg_wmr', [L.bdecode(a, img.w(a) & ~1) for a in hooks] +
          [img.w(hooks[0]) & 3], [lab['lg_ray'], LG.TRAMP, lab['lg_wmr'], 1])
    check('lg_wmr goes on to IN\'s reset chain', s['wm_prev'], L.bdecode(LG.WM_RESET, bimg.w(LG.WM_RESET)))
    check('the old words kept (\'LGD1\', the bctrl, the WM_RESET b)', [hex(img.w(LG.CAVE + 4 * i)) for i in range(3)],
          [hex(LG.MAGIC), hex(bimg.w(hooks[0])), hex(bimg.w(hooks[1]))])
    check('acmd_ext\'s cache found from acc_of: 0x04B97000 x 64', (hex(s['cache']), s['cache_n']), ('0x4b97000', 64))
    check('present() OUT / IN', (LG.present(img.w), LG.present(bimg.w)), (True, False))
    try:
        LG.build(img.w)
        check('building over OUT refused', False, True)
    except AssertionError:
        check('building over OUT refused', True, True)
    rel = bimg.relocs()
    check('relocations: none on a hooked word', [hex(a) for a in hooks if any(a + i in rel for i in range(4))], [])
    check('no writable data: the region is the magic, the old words and the code',
          max(words) < lab['lg_end'] <= LG.LIMIT and min(a for a in words if a >= LG.CAVE) == LG.CAVE, True)
    check('the six full GroundModule vtables hold the game\'s ray check at +0x474; the placeholder\'s is li r3, 0',
          ([hex(bimg.w(v + LG.RAY_VT)) for v in FULL_VTS], hex(bimg.w(NULL_GM_VT + LG.RAY_VT)),
           hex(bimg.w(LG.NULL_GM_RAY))), ([hex(L.RAY_N)] * 6, hex(LG.NULL_GM_RAY), '0x38600000'))
    return lab, s


class World:
    """an executable in unicorn with the objects of session 29's crash: the dead weapon's accessor (the placeholder
    GroundModule), the new block's (a full one), their shared WorkModule address and the cache entry"""
    ACC_OLD, ACC_NEW, WM, WMVT = 0x10380000, 0x10380800, 0x10381000, 0x10381100
    GM_MIN, GM_FULL, GC = 0x10382000, 0x10382100, 0x10382400
    MM_NEW, OTHER_WM, OTHER_ACC = 0x10383000, 0x10384000, 0x10384100

    def __init__(self, path, ray_stub):
        self.mu = pm = machine(path)
        self.st = stubs(pm, 0.0, 0.0, 1.0)
        if not ray_stub:                # the game's own ray check back (only the posture wrapper stubbed)
            img = K.Image(path)
            for i in range(4):
                w32(pm, L.RAY_N + 4 * i, img.w(L.RAY_N + 4 * i))
        pm.mem_write(self.ACC_OLD, b'\0' * 0x5000)
        for acc, gm in ((self.ACC_OLD, self.GM_MIN), (self.ACC_NEW, self.GM_FULL)):
            w32(pm, acc + 0x28, self.WM)
            w32(pm, acc + 0x2C, gm)
        w32(pm, self.WM, self.WMVT)
        w32(pm, self.WMVT + 0x4C, self.st.addr('setf'))
        w32(pm, STUB + 0x1FF0, STUB + 0x2000)
        # the placeholder (0x02BCC788's words: vtable, owner, 1, 0.0), the bytes past its 0x10 zero (the host's)
        pm.mem_write(self.GM_MIN, struct.pack('>IIIf', NULL_GM_VT, self.ACC_OLD, 1, 0.0) + b'\0' * 0x30)
        self.gm(self.GM_FULL, WEAPON_GM_VT)
        w32(pm, self.MM_NEW + 4, self.ACC_NEW)
        w32(pm, self.OTHER_ACC + 0x28, self.OTHER_WM)
        self.cache_clear()

    def gm(self, at, vt, gc=None):
        self.mu.mem_write(at, b'\0' * 0x100)
        w32(self.mu, at, vt)
        w32(self.mu, at + 0x14, self.ACC_NEW)
        w32(self.mu, at + 0x18, self.GC if gc is None else gc)

    def cache_clear(self):
        self.mu.mem_write(C.ACC_CACHE, b'\0' * 0x200)
        # the dead weapon's entry (its WorkModule address is the new block's now) and another object's, apart
        w32(self.mu, C.ACC_CACHE + 8 * 22, self.WM)
        w32(self.mu, C.ACC_CACHE + 8 * 22 + 4, self.ACC_OLD)
        w32(self.mu, C.ACC_CACHE + 8 * 5, self.OTHER_WM)
        w32(self.mu, C.ACC_CACHE + 8 * 5 + 4, self.OTHER_ACC)

    def entries(self):
        return {(r32(self.mu, C.ACC_CACHE + 8 * k), r32(self.mu, C.ACC_CACHE + 8 * k + 4)) for k in range(64)} - {(0, 0)}

    def line_test(self, mode=1.0, pts=(58.6025, 2.8845, 58.6025, -3.1155)):
        """the block's LINE_TEST write (cm_tilt_of(0, 1) from cm_start): -> (fault pc or None, the results)"""
        pm = self.mu
        w32(pm, STUB + 0x1F40, 0xDEAD)
        try:
            for i, v in enumerate(pts):
                fcall(pm, FSET, self.WM, X(i), v)
            fcall(pm, FSET, self.WM, X(4), mode)
            return None, [fcall(pm, FGET, self.WM, X(i)) for i in range(4, 9)]
        except UcError:
            return hex(pm.reg_read(UC_PPC_REG_PC)), None

    def ray_called(self):
        return r32(self.mu, STUB + 0x1F40) != 0xDEAD

    def wm_reset(self, acc):
        """the set-up's hook word (0x02BF5864) for `acc`, through every cave chained there, to the next word"""
        pm = self.mu
        pm.reg_write(UC_PPC_REG_11, 0x1111)
        pm.reg_write(UC_PPC_REG_31, acc)
        try:
            run(pm, LG.WM_RESET, LG.WM_RESET + 4, {UC_PPC_REG_31: acc, UC_PPC_REG_11: 0x1111}, count=2000000)
        except UcError:
            return hex(pm.reg_read(UC_PPC_REG_PC)), None
        return None, dict(pc=hex(pm.reg_read(UC_PPC_REG_PC)), r3=pm.reg_read(UC_PPC_REG_3),
                          r11=pm.reg_read(UC_PPC_REG_11), r31=pm.reg_read(UC_PPC_REG_31),
                          r1=pm.reg_read(UC_PPC_REG_1))

    def frame_hook(self):
        run(self.mu, C.FRAME_HOOK, C.FRAME_HOOK + 4, {UC_PPC_REG_3 + 28: self.MM_NEW}, count=2000000)


NOTHING = [0.0, 6.0, 58.6025, -3.1155, 0.0]      # LINE_TEST, DIST (the whole length), HIT_X / Y (the end), KIND


def crash_tests(out, inp):
    # 2. the crash: the stale entry, the block's first LINE_TEST
    b = World(inp, ray_stub=False)
    check('IN: the dead weapon\'s accessor from the cache -> the placeholder -> fault at 0x02C39FEC (reading 0x244)',
          b.line_test()[0], hex(FAULT_PC))
    a = World(out, ray_stub=True)
    fault, res = a.line_test()
    check('OUT, the same objects (no set-up run): no fault, nothing met (the end, the whole length), the ray check '
          'not called', (fault, res, a.ray_called()), (None, NOTHING, False))
    # 3. the set-up
    a = World(out, ray_stub=True)
    fault, regs = a.wm_reset(World.ACC_NEW)
    check('OUT: the set-up of the new block runs the chain to 0x02BF5868 (lwz r3, 0x28(r31) replayed; r11 r31 r1 '
          'kept)', (fault, regs and (regs['pc'], hex(regs['r3']), regs['r11'], hex(regs['r31']), hex(regs['r1']))),
          (None, ('0x2bf5868', hex(World.WM), 0x1111, hex(World.ACC_NEW), hex(0x7F00F000))))
    check('... the dead object\'s entry under that WorkModule cleared; the other object\'s kept',
          a.entries(), {(World.OTHER_WM, World.OTHER_ACC)})
    fault, res = a.line_test()
    check('... LINE_TEST before the block\'s per-frame hook: no accessor, 0 (as for any new object)',
          (fault, res and res[0], a.ray_called()), (None, 0.0, False))
    a.frame_hook()
    check('... its per-frame hook: its own entry', a.entries(),
          {(World.OTHER_WM, World.OTHER_ACC), (World.WM, World.ACC_NEW)})
    fault, res = a.line_test(pts=(0.0, 10.0, 0.0, -100.0))
    check('... then LINE_TEST tests its own GroundModule (the stub: the floor at y -20 met)',
          (fault, res, a.ray_called()), (None, [1.0, 30.0, 0.0, -20.0, 1.0], True))
    a = World(out, ray_stub=True)
    w32(a.mu, C.ACC_CACHE + 8 * 30, World.WM)             # the object's own entry too (set up again, alive)
    w32(a.mu, C.ACC_CACHE + 8 * 30 + 4, World.ACC_NEW)
    fault, regs = a.wm_reset(World.ACC_NEW)
    check('OUT: the set-up of an object with its own entry: the stale one cleared, its own kept',
          (fault, regs and regs['pc'], a.entries()),
          (None, '0x2bf5868', {(World.OTHER_WM, World.OTHER_ACC), (World.WM, World.ACC_NEW)}))
    fault, res = a.line_test(pts=(0.0, 10.0, 0.0, -100.0))
    check('... its LINE_TEST at once (no per-frame hook between): its own GroundModule tested',
          (fault, res, a.ray_called()), (None, [1.0, 30.0, 0.0, -20.0, 1.0], True))
    a = World(out, ray_stub=True)
    a.wm_reset(World.OTHER_ACC)
    check('OUT: another object\'s set-up leaves the entry', (World.WM, World.ACC_OLD) in a.entries(), True)
    b = World(inp, ray_stub=False)
    fault, regs = b.wm_reset(World.ACC_NEW)
    check('IN: the set-up runs (to 0x02BF5868) but keeps the dead entry', (fault, regs and regs['pc'],
                                                                         (World.WM, World.ACC_OLD) in b.entries()),
          (None, '0x2bf5868', True))
    check('IN: ... and the block\'s LINE_TEST faults again', b.line_test()[0], hex(FAULT_PC))


def guard_tests(out, inp, lab_line):
    # 4. Line_Test (ACMD) on an object's own accessor, its GroundModule of each kind
    def line(path, gm_kind, ray_stub=True):
        m = World(path, ray_stub=ray_stub)
        pm = m.mu
        acc = World.ACC_NEW
        if gm_kind == 'placeholder':
            w32(pm, acc + 0x2C, World.GM_MIN)
        elif gm_kind == 'no +0x18':
            m.gm(World.GM_FULL, WEAPON_GM_VT, gc=0)
        elif gm_kind == 'low':
            w32(pm, acc + 0x2C, 0x00000040)
        elif gm_kind == 'odd':
            w32(pm, acc + 0x2C, World.GM_FULL + 2)
        elif gm_kind == 'vt out':
            m.gm(World.GM_FULL, 0x04B97000)
        elif gm_kind == 'vt high':
            m.gm(World.GM_FULL, 0x2E000000)
        elif gm_kind.startswith('0x'):
            m.gm(World.GM_FULL, int(gm_kind, 16))
        state, flag, params = 0x10373000, 0x10374000, 0x10375000
        w32(pm, STUB + 0x1FF0, STUB + 0x2000)
        w32(pm, STUB + 0x1F40, 0xDEAD)
        w32(pm, state + 4, 0x1000)
        w32(pm, state + 8, 0xFFFFFFFF)
        pm.mem_write(flag + 8, b'\1')
        V = (0x0F000300, 0x0F000301, 0x0F000302, 0x0F000303)
        pm.mem_write(params, struct.pack('>iffffi4I', 1, 0.0, 10.0, 0.0, -100.0, 0, *V))
        try:
            run(pm, lab_line, RET, {UC_PPC_REG_3: acc, UC_PPC_REG_5: state, UC_PPC_REG_6: flag, UC_PPC_REG_7: params})
        except UcError:
            return hex(pm.reg_read(UC_PPC_REG_PC)), None, None
        n = (r32(pm, STUB + 0x1FF0) - STUB - 0x2000) // 8
        log = {r32(pm, STUB + 0x2000 + 8 * i): round(struct.unpack('>f', pm.mem_read(STUB + 0x2004 + 8 * i, 4))[0], 3)
               for i in range(n)}
        return None, [log.get(v) for v in V], m.ray_called()
    hit, none = [30.0, 0.0, -20.0, 1.0], [110.0, 0.0, -100.0, 0.0]
    for vt in FULL_VTS:
        check('OUT: Line_Test, a GroundModule of class 0x%08X: tested (the ray check called, the floor met)' % vt,
              line(out, '0x%08X' % vt), (None, hit, True))
    for kind in ('placeholder', 'no +0x18', 'low', 'odd', 'vt out', 'vt high', '0x%08X' % NULL_GM_VT):
        check('OUT: Line_Test, GroundModule %s: nothing met, the ray check not called, no fault' % kind,
              line(out, kind), (None, none, False))
    check('IN: Line_Test with the placeholder (the real ray check) faults at 0x02C39FEC',
          line(inp, 'placeholder', ray_stub=False)[0], hex(FAULT_PC))


def main():
    out, inp = sys.argv[1], sys.argv[2]
    lab, s = exe_tests(out, inp)
    crash_tests(out, inp)
    guard_tests(out, inp, line_handler(out))
    print('%d failures' % acmd_ext_test.fails)
    sys.exit(1 if acmd_ext_test.fails else 0)


def line_handler(path):
    """Line_Test's handler (line_test_cave's h_line) from the command index LT_BASE's handler fetch"""
    from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_29, UC_PPC_REG_12
    from acmd_ext_test import HANDLERS
    mu = machine(path)
    run(mu, 0x02BEE84C, 0x02BEE854, {UC_PPC_REG_7: L.LT_BASE, UC_PPC_REG_29: HANDLERS, UC_PPC_REG_12: 0x55})
    return mu.reg_read(UC_PPC_REG_0)


if __name__ == '__main__':
    main()
