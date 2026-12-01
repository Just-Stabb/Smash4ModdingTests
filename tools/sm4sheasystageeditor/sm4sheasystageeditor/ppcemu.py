"""(1.14) The game's executable (cross_f.rpx, v288) in unicorn, as the stage previews (stagesim.py) run it: its code and
data mapped where the loader puts them, the heap allocators and the imports (coreinit's memory and string calls, the
rest returning 0) stood in for, and what unicorn's PowerPC can't run done here:

- paired singles (the Espresso's two-float registers: psq_l / psq_st and the ps_ arithmetic the game's maths library and
  model code use): each one stops the emulator (an invalid instruction), is done in Python on the floating-point
  registers (ps0) and a shadow of their second halves (ps1), and the run goes on after it;
- a call through a null pointer (an engine object the fake doesn't make) returns 0 to its caller;
- a read or write of unmapped memory maps a page of zeros there (an engine object the fake doesn't make reads 0), up to
  a limit (`Machine.faults`).

Nothing of the game is kept: the executable is the user's own file, read when a stage opens.
"""
import math
import struct

try:
    from unicorn import Uc, UcError, UC_ARCH_PPC, UC_MODE_PPC32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE, \
        UC_HOOK_MEM_UNMAPPED, UC_ERR_INSN_INVALID, UC_ERR_FETCH_UNMAPPED, UC_ERR_READ_UNMAPPED, \
        UC_ERR_WRITE_UNMAPPED, UC_ERR_EXCEPTION, UC_MEM_FETCH_UNMAPPED, UC_ERR_WRITE_PROT, \
        UC_PROT_READ, UC_PROT_EXEC
    from unicorn import ppc_const as P
    HAVE = True
except Exception:                   # noqa: BLE001
    HAVE = False

RET = 0x01000000                    # the return address of a call from Python
HEAP, HEAP_SIZE = 0x60000000, 0x10000000
STACK = 0x7FF00000
IMPORT_LO, IMPORT_HI = 0x04B77E00, 0x04C00000
TEXT_LO = 0x02000000
# the game's heap allocators (the size's register), its free
ALLOCS = ((0x03374578, 3), (0x03374530, 3), (0x03376098, 3), (0x036C9350, 4))
FREES = (0x0337460C, 0x03376198, 0x033760C4)
ABORTS = (0x04AD396C, 0x04AD3904, 0x04ADC364)   # std::terminate / abort with a message (a C++ exception nobody catches)


class EmuError(Exception):
    pass


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', float(v)))[0]


def d2f(q):
    return struct.unpack('>d', struct.pack('>Q', q & 0xFFFFFFFFFFFFFFFF))[0]


def single(v):
    """v rounded to a float32 as a double"""
    try:
        return struct.unpack('>f', struct.pack('>f', v))[0]
    except (OverflowError, struct.error):
        return math.copysign(math.inf, v) if not math.isnan(v) else v


def _sx(v, bits):
    return v - (1 << bits) if v & (1 << (bits - 1)) else v


class Machine:
    """the executable in unicorn: `call(fn, *args, f=floats)`, memory helpers, `stub(addr, fn)`"""

    def __init__(self, rpx_path=None, rpx=None, max_faults=4000):
        if not HAVE:
            raise EmuError('the unicorn module is not installed (pip install unicorn)')
        from . import _paths  # noqa: F401
        from sm4shclonetool.rpx import Rpx
        x = rpx if rpx is not None else Rpx(rpx_path)
        self.x = x
        self.mu = mu = Uc(UC_ARCH_PPC, UC_MODE_PPC32 | UC_MODE_BIG_ENDIAN)
        try:                         # a 750 (no AltiVec): the paired singles' opcode 4 traps instead of running as
            mu.ctl_set_cpu_model(P.UC_CPU_PPC32_750CL_V2_0)        # AltiVec instructions
        except Exception:           # noqa: BLE001
            pass
        spans = []
        for i in x.loadable():
            a = x.secs[i][3]
            if a < 0xC0000000:
                spans.append([a & ~0xFFF, (a + len(x.data(i)) + 0xFFF) & ~0xFFF, a, bytes(x.data(i))])
        for s in x.secs:
            if s[1] == 8 and s[3]:
                spans.append([s[3] & ~0xFFF, (s[3] + s[5] + 0xFFF) & ~0xFFF, None, None])
        spans.append([IMPORT_LO & ~0xFFF, IMPORT_HI, None, None])
        spans.sort(key=lambda s: s[0])
        merged = []
        for lo, hi, _a, _b in spans:
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        for lo, hi in merged:
            mu.mem_map(lo, hi - lo)
        self.mapped = [tuple(m) for m in merged]
        for _l, _h, a, b in spans:
            if b:
                mu.mem_write(a, b)
        self.text_end = max(a + len(b) for _l, _h, a, b in spans if b and TEXT_LO <= a < 0x10000000)
        mu.mem_map(RET, 0x1000)
        mu.mem_map(HEAP, HEAP_SIZE)
        mu.mem_map(STACK - 0x100000, 0x110000)
        mu.mem_map(0, 0x10000, UC_PROT_READ | UC_PROT_EXEC)     # low memory reads 0 (a null object's fields); a
        self.null_writes = 0                         # write there is skipped (run: UC_ERR_WRITE_PROT)
        self.on_null_write = None
        self.call_seconds = 30.0                     # a call that runs longer is stopped (a loop on the fake engine)
        mu.mem_map(0xFFFF0000, 0x10000, UC_PROT_READ | UC_PROT_EXEC)     # and just below 0 (a null list's [-1])
        mu.reg_write(P.UC_PPC_REG_MSR, mu.reg_read(P.UC_PPC_REG_MSR) | 0x2000)      # floating point on
        self.heap = HEAP + 0x1000
        self.ps1 = [0.0] * 32
        self.ps0_seen = [None] * 32               # ps0 as the shadow last saw it (half())
        self.faults = 0
        self.max_faults = max_faults
        self.zero_pages = 0
        self.null_calls = 0
        self.ps_count = 0
        self.stubs = {}
        self.imports = self._imports()
        self._nop_merges()
        for a, reg in ALLOCS:
            self.stub(a, lambda reg=reg: self.alloc(self.r(reg)))
        for a in FREES:
            self.stub(a, lambda: 0)
        for a in ABORTS:
            self.stub(a, self._abort)
        mu.hook_add(UC_HOOK_CODE, self._import_hook, None, IMPORT_LO, IMPORT_HI)
        mu.hook_add(UC_HOOK_MEM_UNMAPPED, self._unmapped)

    # ------------------------------------------------------------------ the file
    def _imports(self):
        """{address the code calls: import name}, from the code's relocations (R_PPC_REL24 to an import symbol)"""
        x = self.x
        out = {}
        try:
            symtab = next(i for i, s in enumerate(x.secs) if s[1] == 2)
            strtab = x.secs[symtab][6]
            st, sn = x.data(symtab), x.data(strtab)
            syms = []
            for i in range(0, len(st), 16):
                nm, val, _sz, _info, _oth, sh = struct.unpack('>IIIBBH', st[i:i + 16])
                end = sn.index(b'\0', nm)
                syms.append((bytes(sn[nm:end]).decode('latin1'), sh))
            imp = {i for i, s in enumerate(x.secs) if s[1] == 0x80000002}
            text = x.text_index()
            for i, s in enumerate(x.secs):
                if s[1] != 4 or s[7] != text:
                    continue
                rel = x.data(i)
                for o in range(0, len(rel), 12):
                    off, info, _add = struct.unpack('>IIi', rel[o:o + 12])
                    sym, typ = info >> 8, info & 0xFF
                    if typ != 10 or sym >= len(syms) or syms[sym][1] not in imp:
                        continue
                    w = x.r32(off)
                    li = _sx(w & 0x03FFFFFC, 26)
                    out[(off + li) & 0xFFFFFFFF] = syms[sym][0]
        except Exception:           # noqa: BLE001
            pass
        return out

    def _nop_merges(self):
        """the paired-single self-merges (ps_merge10 fX, fX, fX: the prologues' and epilogues' saves of f14-f31's
        second halves) nopped in the emulator's copy of the code: the shadow keeps them"""
        import numpy as np
        lo, hi = TEXT_LO, self.text_end & ~3
        w = np.frombuffer(bytes(self.mu.mem_read(lo, hi - lo)), dtype='>u4')
        d, a, b = (w >> 21) & 31, (w >> 16) & 31, (w >> 11) & 31
        m = ((w >> 26) == 4) & (((w >> 1) & 0x3FF) == 592) & (d == a) & (a == b)
        for i in np.nonzero(m)[0]:
            self.mu.mem_write(lo + 4 * int(i), b'\x60\x00\x00\x00')

    # ------------------------------------------------------------------ memory
    def r(self, n):
        return self.mu.reg_read(P.UC_PPC_REG_0 + n)

    def setr(self, n, v):
        self.mu.reg_write(P.UC_PPC_REG_0 + n, v & 0xFFFFFFFF)

    def fpr(self, n):
        return d2f(self.mu.reg_read(P.UC_PPC_REG_FPR0 + n))

    def setfpr(self, n, v):
        self.mu.reg_write(P.UC_PPC_REG_FPR0 + n, f2d(v))

    def w(self, a):
        return struct.unpack('>I', bytes(self.mu.mem_read(a & 0xFFFFFFFF, 4)))[0]

    def setw(self, a, v):
        self.mu.mem_write(a & 0xFFFFFFFF, struct.pack('>I', v & 0xFFFFFFFF))

    def h(self, a):
        return struct.unpack('>H', bytes(self.mu.mem_read(a, 2)))[0]

    def b(self, a):
        return self.mu.mem_read(a, 1)[0]

    def fl(self, a):
        return struct.unpack('>f', bytes(self.mu.mem_read(a & 0xFFFFFFFF, 4)))[0]

    def setf(self, a, v):
        self.mu.mem_write(a & 0xFFFFFFFF, struct.pack('>f', v))

    def read(self, a, n):
        return bytes(self.mu.mem_read(a & 0xFFFFFFFF, n))

    def write(self, a, data):
        self.mu.mem_write(a & 0xFFFFFFFF, bytes(data))

    def cstr(self, a, n=256):
        if not a:
            return ''
        try:
            d = self.read(a, n)
        except Exception:           # noqa: BLE001
            return ''
        return d.split(b'\0')[0].decode('latin1')

    def alloc(self, n, fill=0):
        n = max(int(n), 4)
        if n > 0x4000000:
            raise EmuError('an allocation of 0x%X bytes (%s)' % (n, self._bt()))
        a = (self.heap + 0x3F) & ~0x3F
        if a + n >= HEAP + HEAP_SIZE:
            raise EmuError('the emulator\'s heap is full')
        self.heap = a + n
        self.mu.mem_write(a, bytes([fill]) * n)
        return a

    def string(self, s):
        b = s.encode('latin1') + b'\0'
        a = self.alloc(len(b))
        self.write(a, b)
        return a

    def code(self, words):
        a = self.alloc(4 * len(words))
        for i, wd in enumerate(words):
            self.setw(a + 4 * i, wd)
        return a

    def ret_const(self, v):
        """a function returning v (li / lis + ori; blr)"""
        v &= 0xFFFFFFFF
        return self.code([0x3C600000 | (v >> 16), 0x60630000 | (v & 0xFFFF), 0x4E800020])

    # ------------------------------------------------------------------ calls
    def stub(self, addr, fn):
        """fn() (registers read through the machine) stands in for the function at addr: its result in r3 (None:
        r3 as it is), back to the caller"""
        self.stubs[addr] = fn
        if not (IMPORT_LO <= addr < IMPORT_HI):
            self.mu.hook_add(UC_HOOK_CODE, self._stub_hook, None, addr, addr)

    def _stub_hook(self, uc, a, size, ud):
        fn = self.stubs.get(a)
        if fn is None:
            return
        v = fn()
        if v is not None:
            self.setr(3, v)
        uc.reg_write(P.UC_PPC_REG_PC, uc.reg_read(P.UC_PPC_REG_LR))

    def _import_hook(self, uc, a, size, ud):
        fn = self.stubs.get(a)
        if fn is not None:
            v = fn()
        else:
            v = self._import(self.imports.get(a, ''))
        if v is not None:
            self.setr(3, v)
        uc.reg_write(P.UC_PPC_REG_PC, uc.reg_read(P.UC_PPC_REG_LR))

    def _import(self, name):
        r = self.r
        if name in ('memcpy', 'OSBlockMove', 'memmove'):
            n = r(5)
            if n and n < 0x1000000:
                self.write(r(3), self.read(r(4), n))
            return r(3)
        if name in ('memset', 'OSBlockSet'):
            n = r(5)
            if n and n < 0x1000000:
                self.write(r(3), bytes([r(4) & 0xFF]) * n)
            return r(3)
        if name == 'OSGetTime':
            self.setr(4, 0)
            return 0
        return 0

    def _unmapped(self, uc, access, addr, size, value, ud):
        if self.faults >= self.max_faults or access == UC_MEM_FETCH_UNMAPPED:
            return False
        page = addr & ~0xFFF
        try:
            uc.mem_map(page, 0x1000)
        except Exception:           # noqa: BLE001
            return False
        self.faults += 1
        self.zero_pages += 1
        return True

    def call(self, fn, *args, f=(), budget=20000000):
        """the function at fn with r3.. = args, f1.. = f; r3 after it"""
        for i, v in enumerate(args):
            self.setr(3 + i, v)
        for i, v in enumerate(f):
            self.setfpr(1 + i, v)
        sp = self.r(1)
        if not (STACK - 0x100000 < sp <= STACK):
            sp = STACK
        sp = (sp - 0x400) & ~0xF
        self.setr(1, sp)
        self.mu.reg_write(P.UC_PPC_REG_LR, RET)
        self.clean_low()
        self.faults = 0                  # (a limit per call)
        import time
        self.deadline = time.time() + self.call_seconds
        self.run(fn, budget)
        self.setr(1, sp + 0x400)
        return self.r(3)

    def clean_low(self):
        """low memory zeroed again: a null object's fields written by one piece of code don't become another null
        object's (its vtable) for the next"""
        self.mu.mem_write(0, b'\0' * 0x10000)

    def run(self, pc, budget):
        import time
        n = 0
        while True:
            n += 1
            if n % 256 == 0 and time.time() > getattr(self, 'deadline', float('inf')):
                raise EmuError('a call ran longer than %g s (a loop on what the fake engine left out; %s)' % (
                    self.call_seconds, self._bt()))
            try:
                self.mu.emu_start(pc, RET, count=budget)
                return
            except UcError as e:
                pc = self.mu.reg_read(P.UC_PPC_REG_PC)
                if e.errno == UC_ERR_WRITE_PROT:          # a null object's field written: skipped (an update
                    w = self.w(pc)                        # form's base register still moves)
                    op = w >> 26
                    if op in (37, 39, 45, 53, 55):
                        a = (w >> 16) & 31
                        self.setr(a, self.r(a) + _sx(w & 0xFFFF, 16))
                    self.null_writes += 1
                    if self.on_null_write is not None:
                        self.on_null_write(pc)
                    pc += 4
                    continue
                if e.errno in (UC_ERR_INSN_INVALID, UC_ERR_EXCEPTION) or pc < 0x10000:
                    if pc < 0x10000:           # a call through a null pointer: returns 0
                        self.null_calls += 1
                        self.clean_low()
                        self.faults += 1
                        if self.faults > self.max_faults:
                            raise EmuError('too many faults (a call through a null pointer at the end)')
                        self.setr(3, 0)
                        pc = self.mu.reg_read(P.UC_PPC_REG_LR)
                        continue
                    # unicorn reports the instruction after the one that trapped (a program exception's)
                    at = pc - 4 if e.errno == UC_ERR_EXCEPTION else pc
                    w = self.w(at)
                    if self.paired(at, w):
                        pc = at + 4
                        continue
                    raise EmuError('an instruction the emulator can\'t run at 0x%08X (0x%08X; %s)' % (
                        at, w, self._bt()))
                raise EmuError('%s at 0x%08X (%s)' % (e, pc, self._bt()))

    def _abort(self):
        raise EmuError('the game\'s code gave up (terminate: an exception nobody catches; %s)' % self._bt())

    def _bt(self):
        return 'calls ' + ' < '.join('%08X' % a for a in self.backtrace(16))

    def backtrace(self, n=12):
        """the return addresses on the stack (the back chain), innermost first"""
        out = [self.mu.reg_read(P.UC_PPC_REG_PC), self.mu.reg_read(P.UC_PPC_REG_LR)]
        sp = self.r(1)
        for _ in range(n):
            try:
                sp = self.w(sp)
                if not sp or sp > STACK:
                    break
                out.append(self.w(sp + 4))
            except Exception:       # noqa: BLE001
                break
        return out

    # ------------------------------------------------------------------ paired singles
    def half(self, r):
        """ps1 of fr: the shadow, unless the register was written since by an instruction unicorn ran (lfs, fmuls,
        fadds ... set ps1 = ps0 on the Espresso: so does this)"""
        v = self.fpr(r)
        if self.ps0_seen[r] is None or not (self.ps0_seen[r] == v or (v != v and self.ps0_seen[r] != self.ps0_seen[r])):
            return v
        return self.ps1[r]

    def set_pair(self, r, v0, v1):
        self.setfpr(r, v0)
        self.ps1[r] = v1
        self.ps0_seen[r] = self.fpr(r)

    def paired(self, pc, w):
        """one paired-single instruction (or dcbz_l): True when done"""
        op = w >> 26
        d, a, b, c = (w >> 21) & 31, (w >> 16) & 31, (w >> 11) & 31, (w >> 6) & 31
        self.ps_count += 1
        ra = (lambda: self.r(a) if a else 0)
        if op in (56, 57, 60, 61):     # psq_l, psq_lu, psq_st, psq_stu
            wbit = (w >> 15) & 1
            off = _sx(w & 0xFFF, 12)
            ea = (ra() + off) & 0xFFFFFFFF
            self._psq(op in (60, 61), d, ea, wbit, (w >> 12) & 7)
            if op in (57, 61):
                self.setr(a, ea)
            return True
        if op != 4:
            return False
        xo10, xo5, xo6 = (w >> 1) & 0x3FF, (w >> 1) & 0x1F, (w >> 1) & 0x3F
        if xo6 in (6, 7, 38, 39):          # psq_lx / stx / lux / stux
            ea = (ra() + self.r(b)) & 0xFFFFFFFF
            self._psq(xo6 in (7, 39), d, ea, (w >> 10) & 1, (w >> 7) & 7)
            if xo6 in (38, 39):
                self.setr(a, ea)
            return True
        A = (self.fpr(a), self.half(a))
        B = (self.fpr(b), self.half(b))
        C = (self.fpr(c), self.half(c))
        out = None
        if xo5 in (10, 11, 12, 13, 14, 15, 18, 20, 21, 23, 24, 25, 26, 28, 29, 30, 31):
            div = lambda x, y: x / y if y else (math.copysign(math.inf, x) if x else math.nan)  # noqa: E731
            if xo5 == 18:
                out = (div(A[0], B[0]), div(A[1], B[1]))
            elif xo5 == 20:
                out = (A[0] - B[0], A[1] - B[1])
            elif xo5 == 21:
                out = (A[0] + B[0], A[1] + B[1])
            elif xo5 == 23:
                out = (C[0] if A[0] >= 0 else B[0], C[1] if A[1] >= 0 else B[1])
            elif xo5 == 24:
                out = (div(1.0, B[0]), div(1.0, B[1]))
            elif xo5 == 25:
                out = (A[0] * C[0], A[1] * C[1])
            elif xo5 == 26:
                rs = (lambda v: 1.0 / math.sqrt(v) if v > 0 else (math.inf if v == 0 else math.nan))  # noqa: E731
                out = (rs(B[0]), rs(B[1]))
            elif xo5 == 28:
                out = (A[0] * C[0] - B[0], A[1] * C[1] - B[1])
            elif xo5 == 29:
                out = (A[0] * C[0] + B[0], A[1] * C[1] + B[1])
            elif xo5 == 30:
                out = (-(A[0] * C[0] - B[0]), -(A[1] * C[1] - B[1]))
            elif xo5 == 31:
                out = (-(A[0] * C[0] + B[0]), -(A[1] * C[1] + B[1]))
            elif xo5 == 10:
                out = (A[0] + B[1], C[1])
            elif xo5 == 11:
                out = (C[0], A[0] + B[1])
            elif xo5 == 12:
                out = (A[0] * C[0], A[1] * C[0])
            elif xo5 == 13:
                out = (A[0] * C[1], A[1] * C[1])
            elif xo5 == 14:
                out = (A[0] * C[0] + B[0], A[1] * C[0] + B[1])
            elif xo5 == 15:
                out = (A[0] * C[1] + B[0], A[1] * C[1] + B[1])
        elif xo10 in (40, 72, 136, 264, 528, 560, 592, 624):
            if xo10 == 40:
                out = (-B[0], -B[1])
            elif xo10 == 72:
                out = B
            elif xo10 == 136:
                out = (-abs(B[0]), -abs(B[1]))
            elif xo10 == 264:
                out = (abs(B[0]), abs(B[1]))
            elif xo10 == 528:
                out = (A[0], B[0])
            elif xo10 == 560:
                out = (A[0], B[1])
            elif xo10 == 592:
                out = (A[1], B[0])
            elif xo10 == 624:
                out = (A[1], B[1])
        elif xo10 in (0, 32, 64, 96):        # ps_cmpu0 / cmpo0 / cmpu1 / cmpo1 into cr field d >> 2
            k = 0 if xo10 in (0, 32) else 1
            x, y = A[k], B[k]
            bits = 1 if (math.isnan(x) or math.isnan(y)) else (8 if x < y else (4 if x > y else 2))
            fld = d >> 2
            cr = self.mu.reg_read(P.UC_PPC_REG_CR)
            sh = 28 - 4 * fld
            cr = (cr & ~(0xF << sh)) | (bits << sh)
            self.mu.reg_write(P.UC_PPC_REG_CR, cr)
            return True
        elif xo10 == 1014:                  # dcbz_l: zero 32 bytes
            self.write((ra() + self.r(b)) & ~31, b'\0' * 32)
            return True
        if out is None:
            return False
        self.set_pair(d, single(out[0]), single(out[1]))
        return True

    def _psq(self, store, d, ea, wbit, gqr):
        """float32 pairs (the game's maths library uses GQR 0: floats)"""
        if store:
            if ea < 0x10000:
                self.null_writes += 1
                return
            v0 = single(self.fpr(d))
            if wbit:
                self.write(ea, struct.pack('>f', v0))
            else:
                self.write(ea, struct.pack('>ff', v0, single(self.half(d))))
        else:
            if wbit:
                self.set_pair(d, struct.unpack('>f', self.read(ea, 4))[0], 1.0)
            else:
                v0, v1 = struct.unpack('>ff', self.read(ea, 8))
                self.set_pair(d, v0, v1)
