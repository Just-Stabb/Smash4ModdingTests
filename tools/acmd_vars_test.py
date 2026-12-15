#!/usr/bin/env python3
"""Tests acmd_vars (tools/acmd_vars_cave.py: variables in the number fields of the effect, speed, motion-rate,
position / rotation and the mod's own ACMD commands) in unicorn, on the executables themselves.

  python3 tools/acmd_vars_test.py PATCHED.rpx BASE.rpx [--only NAME ...] [--later ARGS.txt ...] [-v]

PATCHED is BASE with acmd_vars_cave.py's words (exe_chain.py's acmd_vars step: OUT IN). --later: PATCHED is a later
step's output (the chain's out.rpx); each file holds a later step's rpx_patch.py arguments (its tool's --out), whose
words are not counted as changes and whose region the text may grow to. Checked:
- the words: PATCHED holds every word the cave builds from BASE, and no other word of BASE's text changed; the
  hooked words held what the cave expects; PATCHED resolves every covered command to the same index and handler;
- the descriptors: every vanilla field covered is read by its handler as what the descriptor says (lfs a float, lwz
  an int), or handed on as it is;
- every covered command, through the interpreter's own fetch and call (0x02BEE84C: the fetch chain, FETCH_AT's
  hook, the call) and its real handler (vanilla or the mod's) on a fake fighter whose modules log every call (module,
  vtable entry, the registers, pointers to the stack as what they point at, MSC argument lists decoded; the volatile
  registers that aren't arguments and the stack below the handler zeroed at its entry in both executables, so the
  wrapper's own leftovers don't count) and whose WorkModule's get_float / get_int give a table's values:
  - numbers: the same calls, script words, script state (or the same fault, where the fake fighter runs out) as
    BASE, executed or skipped, and with a FOLLOW entry live (the full path) too; no variable read;
  - each covered field from each kind of variable (VAR_n, a float New_Var, an int New_Var, one of the mod's read-only
    variables, a game float, a game int through get_int): the same calls as BASE given the number it holds; the
    command's words put back; the variable read once; skipped: nothing read, the same as BASE;
  - |NEG; |WORLD on the horizontal fields (facing left: the value times -1), ignored on the others; int fields
    rounded (halves away from 0); |FOLLOW on a read-once command: ignored (no entry);
- commands that aren't covered: variable-looking words passed on as they are, nothing read;
- FOLLOW mode 1 (every mode-1 command): FRAME_AT runs it again every frame with the FOLLOW field read again (the same
  calls as BASE given the new number), a read-once variable field as first read, no script stepped; other objects'
  frames and set-ups leave it; a new motion kind, the same command again with numbers, the object's set-up
  (WM_RESET) end it; the table holds 24 (a 25th takes the next in turn);
- FOLLOW mode 2 (the LAST_EFFECT setters): again on the recorded effect (the last-effect handle set to it for the
  call and put back), each effect its own entry, ending when the manager's record no longer holds the handle or the
  same command runs again on that effect with numbers; no effect: no entry.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd_vars_cave as V  # noqa: E402
import kind_expand as K  # noqa: E402
from unicorn import UcError, UC_HOOK_CODE, UC_HOOK_MEM_WRITE  # noqa: E402
from unicorn import ppc_const as P  # noqa: E402

FAKE = 0x70000000
ACC, ACC2 = FAKE, FAKE + 0x1000
MODS, MODS2 = FAKE + 0x10000, FAKE + 0x20000      # + 0x40 x (slot / 4): the module at accessor slot `slot`
GEN = FAKE + 0x30000             # what the stubs return (an object: the generic vtable)
VT_GEN, VT_WM, VT_EM = FAKE + 0x40000, FAKE + 0x42000, FAKE + 0x44000
STUBZ, STUBW = FAKE + 0x50000, FAKE + 0x52000      # a blr for each vtable entry
SCRIPT, STATE, EXEC, MM = FAKE + 0x60000, FAKE + 0x61000, FAKE + 0x61100, FAKE + 0x61200
BACK = FAKE + 0x62000            # where the handler returns to (its caller's registers put back there)
MGR = FAKE + 0x80000             # the fake effect manager (record i at +0x4040 + 0x1C0 i)
STACK_LO, STACK = FAKE + 0xC00000, FAKE + 0xFF0000
RET = 0x01000000
GLOBALS = (0x102F7020, 0x102F6C30, 0x1035184C)   # managers the handlers read (0x02BE1530's, the object lookup
                                                  # Set_Frame_Duration's, the variable getter 0x02BF205C's)
MOD_CAVES = 0x04B77E20
WM_SLOT, EM_SLOT = 0x28, 0xA0
GM_SLOT, GM_REAL_VT = 0x2C, 0x10106D74   # Line_Test's GroundModule: a real class (the weapons' base, +0x474 the game's
                                          # full ray check 0x02C39FB4), as every real object's; line_guard (a later
                                          # step) tests no other, and the stub vtable isn't one
MSC_LR = {0x030B2B14, 0x030B2A6C}  # the MSC wrappers' vtable calls (PostureModuleF, MotionModule): who called them
VAR = lambda k: 0x0F000300 + k   # noqa: E731
KINDS = [('VAR_5', VAR(5)), ('a float New_Var', 0x0F000383), ('an int New_Var', 0x1F000384),
         ('a mod variable', 0x0F0003C0), ('a game float', 0x0200011A), ('a game int', 0x10000065)]
FPRS = [getattr(P, 'UC_PPC_REG_FPR%d' % i) for i in range(32)]
GPR = lambda i: getattr(P, 'UC_PPC_REG_%d' % i)  # noqa: E731
KEYS = ('given', 'calls', 'writes', 'state', 'fault')   # given: the parameter words the handler gets
fails = 0
checks = 0
VERBOSE = False


def check(what, ok, detail=''):
    global fails, checks
    checks += 1
    fails += not ok
    if VERBOSE or not ok:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': ' + str(detail)[:1500]))
    return ok


def r32(mu, a):
    return struct.unpack('>I', mu.mem_read(a, 4))[0]


def w32(mu, a, v):
    mu.mem_write(a, struct.pack('>I', v & 0xFFFFFFFF))


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def bitsf(w):
    return struct.unpack('>f', struct.pack('>I', w & 0xFFFFFFFF))[0]


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def d2f(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


class Machine:
    def __init__(self, path, labels):
        from stage_slot_test import machine
        import numpy as np
        self.path = path
        self.mu = mu = machine(path)
        taken = [(lo, hi) for lo, hi, _p in mu.mem_regions()]
        for page in range(0x10000000, 0x10E00000, 0x1000):        # .bss
            if not any(lo <= page <= hi for lo, hi in taken):
                mu.mem_map(page, 0x1000)
        mu.mem_map(FAKE, 0x1000000)
        # the paired-single instructions (Espresso psq_l / psq_st / ps_*: primary opcodes 4, 56, 57, 60, 61) unicorn
        # can't run: nop, in both executables alike (the halves they keep are not what is compared); the game's own
        # code only (the mod's caves, from 0x04B77E20, hold data too and use none)
        text = np.frombuffer(bytes(mu.mem_read(0x02000000, MOD_CAVES - 0x02000000)), dtype='>u4').copy()
        text[np.isin(text >> 26, (4, 56, 57, 60, 61))] = 0x60000000
        mu.mem_write(0x02000000, text.astype('>u4').tobytes())
        self.L = labels
        self.log, self.reads, self.writes, self.undo, self.vars = [], [], [], [], {}
        self.facing, self.mkind = 1.0, 0x30
        self.hook = self.hooked = self.ret = self.sp = None
        self.nwords, self.given = 0, None
        self.real_gm = None             # the command index whose run gets a real-class GroundModule (Line_Test)
        blr = struct.pack('>I', 0x4E800020)
        mu.mem_write(STUBZ, blr * 0x800)
        mu.mem_write(STUBW, blr * 0x800)
        for i in range(0x800):
            w32(mu, VT_GEN + 4 * i, STUBZ + 4 * i)
            w32(mu, VT_WM + 4 * i, STUBW + 4 * i)
            w32(mu, VT_EM + 4 * i, STUBZ + 4 * i)
        w32(mu, VT_EM + 0x2FC, 0x02C32068)                       # the game's last-effect getter (lwz r3, 0x14(r3))
        mu.hook_add(UC_HOOK_CODE, self.stub, begin=STUBZ, end=STUBZ + 0x2000 - 4)
        mu.hook_add(UC_HOOK_CODE, self.wm, begin=STUBW, end=STUBW + 0x2000 - 4)
        mu.hook_add(UC_HOOK_MEM_WRITE, self.write)
        mu.mem_write(BACK, blr)
        mu.hook_add(UC_HOOK_CODE, self.back, begin=BACK, end=BACK)
        # GEN: every word points back at it (its vtable the generic one), so the handlers' chains of pointers off what
        # the stubs return keep going; the globals the handlers read their managers from (null in a bare executable)
        mu.mem_write(GEN, struct.pack('>I', GEN) * 0x400)
        w32(mu, GEN, VT_GEN)
        for g in GLOBALS:
            w32(mu, g, GEN)
        for acc, mods in ((ACC, MODS), (ACC2, MODS2)):
            for off in range(0, 0x400, 4):
                obj = mods + 0x40 * (off // 4)
                w32(mu, acc + off, obj)
                mu.mem_write(obj, struct.pack('>I', GEN) * 0x10)  # (its fields: GEN, as GEN's)
                w32(mu, obj, VT_WM if off == WM_SLOT else VT_EM if off == EM_SLOT else VT_GEN)
            w32(mu, acc, 0)
            w32(mu, mods + 0x40 * (EM_SLOT // 4) + 0x14, 0)         # no last effect
        w32(mu, V.EFFECT_MGR, MGR)

    def em(self, acc=ACC):
        return r32(self.mu, acc + EM_SLOT)

    # --- the fake modules
    def mine(self, lr):
        if lr in MSC_LR:
            lr = r32(self.mu, self.mu.reg_read(P.UC_PPC_REG_1) + 0x14)
        return V.CAVE <= lr < V.LIMIT

    def ptr(self, v, depth=0):
        if STACK_LO <= v <= STACK:
            if depth:
                return 'stk'
            # (the words below the handler's own entry sp: what's above it is its caller's, the wrapper's frame)
            top = self.sp or STACK
            return tuple(self.ptr(w, 1) if v + 4 * i < top else '^'
                         for i, w in enumerate(struct.unpack('>32I', self.mu.mem_read(v, 0x80))))
        if v == BACK:
            return 'ret'
        return v

    def regs(self):
        mu = self.mu
        return ([self.ptr(mu.reg_read(GPR(i))) for i in range(4, 11)],
                [round(d2f(mu.reg_read(FPRS[i])), 4) for i in range(1, 9)])

    def modname(self, this):
        for acc, mods in ((ACC, MODS), (ACC2, MODS2)):
            if mods <= this < mods + 0x40 * 0x100:
                return '%s+0x%X' % ('acc' if acc == ACC else 'acc2', (this - mods) // 0x40 * 4)
        return 'gen' if this == GEN else '0x%08X' % this

    def stub(self, mu, addr, *_):
        off = addr - STUBZ
        this, lr = mu.reg_read(P.UC_PPC_REG_3), mu.reg_read(P.UC_PPC_REG_LR)
        r3, args = GEN, None
        if off in (0x154, 0x2D4, 0x14C):                         # MSC-style module calls: (this, {list, count})
            lst = mu.reg_read(P.UC_PPC_REG_4)
            try:
                n = r32(mu, lst + 4)
                args = [r32(mu, r32(mu, lst) + 4 * i) for i in range(min(n, 16))]
            except UcError:
                args = None
            if off == 0x154 and args and args[0] == 0:
                r3 = fbits(self.facing)
            if off == 0x2D4 and args and args[0] == 7:
                r3 = self.mkind
        if not self.mine(lr):
            self.log.append((self.modname(this), off, args) + tuple(map(tuple, self.regs())))
        mu.reg_write(P.UC_PPC_REG_3, r3)
        mu.reg_write(P.UC_PPC_REG_FPR1, f2d(1.0))
        mu.reg_write(P.UC_PPC_REG_PC, lr)

    def wm(self, mu, addr, *_):
        off = addr - STUBW
        ident, lr = mu.reg_read(P.UC_PPC_REG_4), mu.reg_read(P.UC_PPC_REG_LR)
        if off in (0x44, 0x84):
            v = self.vars.get(ident, 0)
            if off == 0x44:
                mu.reg_write(P.UC_PPC_REG_FPR1, f2d(float(v)))
            else:
                mu.reg_write(P.UC_PPC_REG_3, int(v) & 0xFFFFFFFF)
            if self.mine(lr):
                self.reads.append((off, ident))
            else:
                self.log.append(('wm', off, ident))
        else:
            if not self.mine(lr):
                self.log.append(('wm', off, None) + tuple(map(tuple, self.regs())))
            mu.reg_write(P.UC_PPC_REG_3, 0)
            mu.reg_write(P.UC_PPC_REG_FPR1, f2d(0.0))
        mu.reg_write(P.UC_PPC_REG_PC, lr)

    def write(self, mu, _access, addr, size, value, _data):
        """what the code writes, but to the stack and by the cave itself (its table, its parameter words)"""
        pc = mu.reg_read(P.UC_PPC_REG_PC)
        if not (STACK_LO <= addr < STACK + 0x10000 or V.CAVE <= pc < V.LIMIT):    # (the stack, its caller slots)
            self.writes.append((addr, size, value & ((1 << 8 * size) - 1)))
            self.undo.append((addr, bytes(mu.mem_read(addr, size))))

    def undone(self):
        """each run from the same state: what the handlers wrote (their statics, counters, tables) put back"""
        for addr, old in reversed(self.undo):
            self.mu.mem_write(addr, old)
        self.undo = []

    def entry(self, mu, addr, *_):
        """the handler's entry: the volatile registers that aren't its arguments and the stack below it zeroed (in
        both executables alike: what the wrapper's own work left there isn't the handler's)"""
        sp = mu.reg_read(P.UC_PPC_REG_1)
        r7 = mu.reg_read(P.UC_PPC_REG_7)
        self.given = list(struct.unpack('>%dI' % self.nwords, mu.mem_read(r7, 4 * self.nwords))) if self.nwords else []
        mu.mem_write(sp - 0x4000, b'\0' * 0x4000)
        for i in (0, 8, 9, 10, 11, 12):
            mu.reg_write(GPR(i), 0)
        for i in range(14):
            mu.reg_write(FPRS[i], 0)
        # the caller's non-volatile registers (its own, saved by the handler where it can see them) alike too: put
        # back when the handler returns (through BACK)
        self.saved = [mu.reg_read(GPR(i)) for i in range(14, 32)] + [mu.reg_read(FPRS[i]) for i in range(14, 32)]
        for i in range(14, 32):
            mu.reg_write(GPR(i), 0x5A000000 + i)
            mu.reg_write(FPRS[i], 0)
        self.ret = mu.reg_read(P.UC_PPC_REG_LR)
        mu.reg_write(P.UC_PPC_REG_LR, BACK)
        self.sp = sp

    def back(self, mu, addr, *_):
        for i in range(14, 32):
            mu.reg_write(GPR(i), self.saved[i - 14])
            mu.reg_write(FPRS[i], self.saved[18 + i - 14])
        mu.reg_write(P.UC_PPC_REG_PC, self.ret)

    def at_handler(self, handler):
        if self.hooked != handler:
            if self.hook is not None:
                self.mu.hook_del(self.hook)
            self.hook = self.mu.hook_add(UC_HOOK_CODE, self.entry, begin=handler, end=handler)
            self.hooked = handler

    def run(self, start, stop, regs, count=3000000):
        mu = self.mu
        mu.mem_write(STACK - 0x8000, b'\0' * 0x8000)
        mu.reg_write(P.UC_PPC_REG_1, STACK)
        for r, v in regs.items():
            mu.reg_write(r, v & 0xFFFFFFFF)
        mu.reg_write(P.UC_PPC_REG_LR, RET)
        mu.reg_write(P.UC_PPC_REG_MSR, mu.reg_read(P.UC_PPC_REG_MSR) | 0x2000)     # FP on
        try:
            mu.emu_start(start, stop, count=count)
            return None
        except UcError as e:
            return '%s at 0x%08X' % (e, mu.reg_read(P.UC_PPC_REG_PC))

    def command(self, cmd, words, exe=1, acc=ACC, r4=0x7E000000):
        """the command through the interpreter's fetch and call -> {calls, words, state, fault, reads}"""
        mu = self.mu
        idx, handler = cmd
        self.at_handler(handler)
        self.sp, self.nwords, self.given = None, len(words), None
        self.log, self.reads = [], []
        w32(mu, SCRIPT, idx)
        mu.mem_write(SCRIPT + 4, b''.join(struct.pack('>I', w & 0xFFFFFFFF) for w in words) + b'\0' * 0x40)
        w32(mu, STATE + 4, SCRIPT)
        w32(mu, STATE + 8, 0xFFFFFFFF)
        w32(mu, STATE + 0xC, 0)
        mu.mem_write(EXEC, b'\0' * 0x40)
        mu.mem_write(EXEC + 8, bytes([exe]))
        gm = MODS + 0x40 * (GM_SLOT // 4) if acc == ACC else MODS2 + 0x40 * (GM_SLOT // 4)
        w32(mu, gm, GM_REAL_VT if idx == self.real_gm else VT_GEN)
        self.writes, self.undo = [], []
        fault = self.run(0x02BEE84C, 0x02BEE874, {P.UC_PPC_REG_7: idx, P.UC_PPC_REG_8: SCRIPT,
                                                   P.UC_PPC_REG_29: V.CMD_HANDLERS, P.UC_PPC_REG_24: acc,
                                                   P.UC_PPC_REG_25: r4, P.UC_PPC_REG_26: STATE,
                                                   P.UC_PPC_REG_27: EXEC, P.UC_PPC_REG_12: exe})
        out = dict(calls=list(self.log), words=[r32(mu, SCRIPT + 4 + 4 * i) for i in range(len(words))],
                   state=[r32(mu, STATE + 4 * i) for i in range(1, 4)] + [r32(mu, EXEC + 4 * i) for i in range(3)],
                   fault=fault, reads=list(self.reads), writes=list(self.writes), given=self.given)
        self.undone()
        return out

    def frame(self, acc=ACC, nwords=0):
        self.log, self.reads = [], []
        self.sp, self.nwords, self.given = None, nwords, None
        w32(self.mu, MM + 4, acc)
        w32(self.mu, STATE + 4, SCRIPT)
        self.writes, self.undo = [], []
        fault = self.run(V.FRAME_AT, self.L['afh_out'], {P.UC_PPC_REG_31: MM})
        out = dict(calls=list(self.log), reads=list(self.reads), fault=fault, state=r32(self.mu, STATE + 4),
                   writes=list(self.writes), given=self.given)
        self.undone()
        return out

    def wmreset(self, acc=ACC):
        fault = self.run(V.WM_RESET, 0x037EE518, {P.UC_PPC_REG_31: acc})
        self.undone()
        return fault

    def entries(self):
        tab = self.L['av_tab']
        return [r32(self.mu, tab + V.TENT * e) for e in range(V.N_TAB)]

    def handles(self):
        tab = self.L['av_tab']
        return sorted(r32(self.mu, tab + V.TENT * e + 0x10) for e, a in enumerate(self.entries()) if a)

    def clear(self):
        self.mu.mem_write(self.L['av_live'], b'\0' * (8 + V.N_TAB * V.TENT))


def same(a, b, keys=('given', 'calls', 'writes', 'words', 'state', 'fault')):
    return all(a[k] == b[k] for k in keys)


def diff(a, b, keys=('given', 'calls', 'writes', 'words', 'state', 'fault')):
    for k in keys:
        if a[k] != b[k]:
            if k == 'calls':
                for i, (x, y) in enumerate(zip(a[k], b[k])):
                    if x != y:
                        return 'call %d: %r\n   vs BASE %r' % (i, x, y)
                return '%d calls vs BASE %d' % (len(a[k]), len(b[k]))
            return '%s: %r vs BASE %r' % (k, a[k], b[k])
    return ''


def norm(calls):
    """the calls with the script state / exec block / parameters (BASE: the fake ones; a replay: its own, above the
    handler's stack) as 'S'"""
    def n(v):
        if isinstance(v, tuple):
            return 'S' if v and all(x == '^' for x in v) else tuple(n(x) for x in v)
        if isinstance(v, list):
            return [n(x) for x in v]
        if isinstance(v, int) and (SCRIPT <= v < SCRIPT + 0x100 or STATE <= v < STATE + 0x40 or EXEC <= v < EXEC + 0x40):
            return 'S'
        return v
    return [n(c) for c in calls]


def normw(writes):
    """the writes but to the script state / exec block (BASE: the interpreter's own; a replay: its own)"""
    return [w for w in writes if not (SCRIPT <= w[0] < MM + 0x100)]


def literal_words(syn, kinds):
    """a number for every parameter: covered floats 1.25 + k, ints 3 + k, the rest (IDs, hashes, bones, flags) 0"""
    out = []
    for k in range(len(syn)):
        kind = kinds.get(k)
        out.append(fbits(1.25 + k) if kind in (V.K_FLOAT, V.K_HORIZ) else 3 + k if kind == V.K_INT else 0)
    return out


def set_var(m, ident, v):
    m.vars[ident] = int(v) if ident >> 28 == 1 else float(v)


def test_command(m, base, c, res, stats):
    name, _crc, syn, kinds, mode, _van = c
    cmd = res[name]
    words = literal_words(syn, kinds)
    first = (base.command(cmd, words), m.command(cmd, words))   # (the first run sets the handler's statics up)
    check('%s: numbers as before (the first run)' % name, same(*first), diff(*first))
    ref = base.command(cmd, words)
    got = m.command(cmd, words)
    check('%s: numbers as before' % name, same(got, ref) and got['words'] == words, diff(got, ref))
    check('%s: numbers read no variable' % name, got['reads'] == [], got['reads'])
    stats['calls' if ref['calls'] or normw(ref['writes']) else 'nocall'].append(name)
    if ref['fault']:
        stats['fault'].append('%s (%s, after %d calls)' % (name, ref['fault'], len(ref['calls'])))
    sk_ref = base.command(cmd, words, exe=0)
    check('%s: numbers skipped as before' % name, same(m.command(cmd, words, exe=0), sk_ref))
    if mode:
        m.mu.mem_write(m.L['av_live'], struct.pack('>I', 1))
        g = m.command(cmd, words)
        check('%s: numbers as before with a FOLLOW entry live' % name, same(g, ref), diff(g, ref))
        m.clear()
    for k in sorted(kinds):
        kind = kinds[k]
        field = '%s.%s' % (name, syn[k])
        lit = bitsf(words[k]) if kind != V.K_INT else words[k]
        # the comparison sees the field: another value gives other calls / writes
        ow = list(words)
        ow[k] = fbits(lit + 3) if kind != V.K_INT else lit + 3
        stats['seen' if not same(base.command(cmd, ow), ref, KEYS) else 'unseen'].append(field)
        for label, ident in KINDS:
            vw = list(words)
            vw[k] = ident
            if ident >> 28 == 1 and kind != V.K_INT:              # an int variable in a float field
                iv = 2 + k
                set_var(m, ident, iv)
                lw = list(words)
                lw[k] = fbits(float(iv))
                want = base.command(cmd, lw)
            else:
                set_var(m, ident, lit)
                want = ref
            g = m.command(cmd, vw)
            check('%s = %s: as the number' % (field, label), same(g, want, KEYS), diff(g, want, KEYS))
            if not g['fault']:                                    # (a handler that ran out never returned)
                check('%s = %s: the words put back' % (field, label), g['words'] == vw, g['words'])
            check('%s = %s: read once' % (field, label),
                  g['reads'] == [(0x84 if ident >> 28 == 1 else 0x44, ident)], g['reads'])
            s = m.command(cmd, vw, exe=0)
            sref = base.command(cmd, vw, exe=0)
            check('%s = %s: skipped: as before, nothing read' % (field, label),
                  same(s, sref) and s['reads'] == [], diff(s, sref) or s['reads'])
        # NEG
        nv = list(words)
        nv[k] = VAR(7) | V.NEG
        set_var(m, VAR(7), -lit)
        g = m.command(cmd, nv)
        check('%s|NEG' % field, same(g, ref, KEYS) and (g['fault'] or g['words'] == nv), diff(g, ref))
        # WORLD
        ww = list(words)
        ww[k] = VAR(8) | V.WORLD
        m.facing = base.facing = -1.0
        left = base.command(cmd, words)
        set_var(m, VAR(8), -lit if kind == V.K_HORIZ else lit)
        g = m.command(cmd, ww)
        check('%s|WORLD facing left: %s' % (field, 'times -1' if kind == V.K_HORIZ else 'ignored'),
              same(g, left, KEYS), diff(g, left, KEYS))
        m.facing = base.facing = 1.0
        set_var(m, VAR(8), lit)
        g = m.command(cmd, ww)
        check('%s|WORLD facing right' % field, same(g, ref, KEYS), diff(g, ref))
        # FOLLOW on a read-once command: ignored
        if mode == V.F_NONE:
            fv = list(words)
            fv[k] = VAR(9) | V.FOLLOW
            set_var(m, VAR(9), lit)
            g = m.command(cmd, fv)
            check('%s|FOLLOW (read once): as the number, no entry' % field,
                  same(g, ref, KEYS) and not any(m.entries()), diff(g, ref))
        if kind == V.K_INT:
            for v, r in ((lit + 0.4, lit), (lit + 0.5, lit + 1), (-2.5, -3), (-2.4, -2), (-0.5, -1)):
                rw = list(words)
                rw[k] = r & 0xFFFFFFFF
                rr = base.command(cmd, rw)
                iv = list(words)
                iv[k] = VAR(9)
                set_var(m, VAR(9), v)
                g = m.command(cmd, iv)
                check('%s = %r: rounded to %d' % (field, v, r), same(g, rr, KEYS), diff(g, rr, KEYS))
    m.clear()


def handler_reads(img, cmds, res):
    """every vanilla field covered is read off the parameters by its handler as the descriptor says (lfs a float,
    lwz an int), or the handler hands the words on as they are (a copy loop's lwzx / lfsx)"""
    from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
    md = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)
    for name, _crc, syn, kinds, _mode, van in cmds:
        if not van:
            continue
        _idx, h = res[name]
        alias, lfs, lwz, copies = {'r7': 0}, set(), set(), False
        a = h
        for _ in range(800):
            w = img.w(a)
            ins = list(md.disasm(w.to_bytes(4, 'big'), a))
            if ins:
                mn, ops = ins[0].mnemonic, [x.strip() for x in ins[0].op_str.split(',')]
                if mn in ('lfs', 'lwz') and '(' in ops[-1]:
                    off, rb = ops[-1][:-1].split('(')
                    if rb in alias:
                        (lfs if mn == 'lfs' else lwz).add(alias[rb] + int(off, 0))
                if mn in ('lwzx', 'lfsx') and len(ops) == 3 and (ops[1] in alias or ops[2] in alias):
                    copies = True
                if mn == 'mr' and ops[1] in alias:
                    alias[ops[0]] = alias[ops[1]]
                elif mn == 'addi' and ops[1] in alias:
                    alias[ops[0]] = alias[ops[1]] + int(ops[2], 0)
                elif ops and ops[0] in alias and not mn.startswith(('st', 'cmp', 'b')):
                    alias.pop(ops[0])
            if w == 0x4E800020:
                break
            a += 4
        for k, kind in kinds.items():
            if kind == V.K_INT:
                check('%s.%s: the handler reads it as an int' % (name, syn[k]), copies or 4 * k in lwz,
                      'handler 0x%08X: lwz %s' % (h, sorted(lwz)))
            else:
                check('%s.%s: the handler reads it as a float' % (name, syn[k]), copies or 4 * k in lfs,
                      'handler 0x%08X: lfs %s' % (h, sorted(lfs)))


def test_uncovered(m, base, info, covered):
    plain, seen = [], set()
    for crc, c in sorted(info.items()):
        if c['name'] not in covered and c.get('syntax') and c['name'] not in seen and len(plain) < 40:
            seen.add(c['name'])
            plain.append((c['name'], int(crc, 16), c['syntax'], {}, 0, True))
    rp = {}
    for p in plain:
        try:
            rp.update(V.resolve(base.path, [p]))
        except AssertionError:
            pass
    n = 0
    for p in plain:
        if p[0] not in rp:
            continue
        ws = [VAR(1) | V.FOLLOW] * len(p[2])
        m.vars[VAR(1)] = 5.0
        ref = base.command(rp[p[0]], ws)
        got = m.command(rp[p[0]], ws)
        n += 1
        check('%s (not covered): as before, nothing read' % p[0], same(got, ref) and got['reads'] == [],
              diff(got, ref) or got['reads'])
    check('commands not covered tested: %d' % n, n >= 20, n)


def test_follow(m, base, cmds, res):
    by = {c[0]: c for c in cmds}
    m.clear()
    m.vars.clear()
    m.mkind = 0x30

    def frame_like(name, words, label, acc=ACC):
        """a frame's replay = the command run by BASE with these numbers (the calls; the script state, exec block
        and parameters the replay's own: alike as 'S')"""
        f = m.frame(acc, len(words))
        ref = base.command(res[name], words)
        check('%s: %s: the handler given the numbers' % (name, label), f['given'] == ref['given'],
              '%r vs BASE %r' % (f['given'], ref['given']))
        f['calls'], ref['calls'] = norm(f['calls']), norm(ref['calls'])
        f['writes'], ref['writes'] = normw(f['writes']), normw(ref['writes'])
        check('%s: %s' % (name, label), f['calls'] == ref['calls'] and f['writes'] == ref['writes'] and not f['fault'],
              diff(dict(f, words=0, state=0), dict(ref, words=0, state=0)))
        check('%s: the frame steps no script' % name, f['state'] == SCRIPT, hex(f['state']))
        return f

    # every mode-1 command: its first covered field |FOLLOW, the others numbers
    for c in cmds:
        if c[4] != V.F_REPLAY:
            continue
        name, _crc, syn, kinds, _mode, _v = c
        words = literal_words(syn, kinds)
        k = sorted(kinds)[0]
        kind = kinds[k]
        num = (lambda v: int(v)) if kind == V.K_INT else fbits
        fw = list(words)
        fw[k] = VAR(3) | V.FOLLOW
        set_var(m, VAR(3), 2)
        lw = list(words)
        lw[k] = num(2.0)
        g = m.command(res[name], fw)
        ref = base.command(res[name], lw)
        check('%s|FOLLOW: the first run as the number' % name, same(g, ref, KEYS), diff(g, ref, KEYS))
        check('%s|FOLLOW: an entry' % name, m.entries().count(ACC) == 1, m.entries())
        for v in (-3.5, 7.0):
            set_var(m, VAR(3), v)
            lw[k] = num(v)
            frame_like(name, lw, 'the next frame: again with %r' % v)
        check('%s: another object\'s frame leaves it' % name, m.frame(ACC2)['calls'] == [] and
              m.entries().count(ACC) == 1)
        m.mkind = 0x31
        check('%s: a new motion ends it' % name, m.frame()['calls'] == [] and not any(m.entries()))
        m.mkind = 0x30
        check('%s: ended stays ended' % name, m.frame()['calls'] == [])
        m.command(res[name], fw)
        m.command(res[name], words)
        check('%s: the command again with numbers ends it' % name, m.frame()['calls'] == [] and not any(m.entries()))
        m.command(res[name], fw)
        m.wmreset(ACC2)
        check('%s: another object\'s set-up leaves it' % name, m.entries().count(ACC) == 1)
        m.wmreset()
        check('%s: the object\'s set-up ends it' % name, m.frame()['calls'] == [] and not any(m.entries()))
        m.command(res[name], [VAR(3) if i == k else w for i, w in enumerate(words)])
        check('%s without FOLLOW: read once' % name, m.frame()['calls'] == [] and not any(m.entries()))
        # a FOLLOW field and a read-once variable field: the second as first read
        if len(kinds) > 1:
            k2 = sorted(kinds)[1]
            num2 = (lambda v: int(v)) if kinds[k2] == V.K_INT else fbits
            fw2 = list(fw)
            fw2[k2] = VAR(4)
            set_var(m, VAR(3), 1.0)
            set_var(m, VAR(4), 5.0)
            m.command(res[name], fw2)
            set_var(m, VAR(3), 2.0)
            set_var(m, VAR(4), 9.0)
            lw = list(words)
            lw[k] = num(2.0)
            lw[k2] = num2(5.0)
            frame_like(name, lw, 'the FOLLOW field read again, the other variable as first read')
            m.wmreset()
    m.clear()

    # the table: 24 entries; a 25th takes the next in turn
    reps = [c for c in cmds if c[4] == V.F_REPLAY]
    for e in range(V.N_TAB):
        w32(m.mu, m.L['av_tab'] + V.TENT * e, 0x7E000000 + e)          # 24 other objects' entries
    m.mu.mem_write(m.L['av_live'], struct.pack('>I', 1))
    c = reps[0]
    fw = literal_words(c[2], c[3])
    fw[sorted(c[3])[0]] = VAR(3) | V.FOLLOW
    for turn in range(3):
        m.command(res[c[0]], fw)
        ent = m.entries()
        check('the table full: entry %d in turn' % turn, ent[turn] == ACC and ent.count(ACC) == 1 and
              all(ent[e] == 0x7E000000 + e for e in range(V.N_TAB) if e != turn), ['%X' % x for x in ent])
        w32(m.mu, m.L['av_tab'] + V.TENT * turn, 0x7E000000 + turn)
    m.clear()
    # different commands, one object: each its own entry
    for c in reps[:V.N_TAB]:
        fw = literal_words(c[2], c[3])
        fw[sorted(c[3])[0]] = VAR(3) | V.FOLLOW
        m.command(res[c[0]], fw)
    check('%d FOLLOW commands on one object: each its own entry' % min(V.N_TAB, len(reps)),
          m.entries().count(ACC) == min(V.N_TAB, len(reps)), m.entries())
    m.wmreset()
    check('the set-up empties them', not any(m.entries()))
    f = m.frame()
    check('nothing left: av_live 0, the frame hook goes straight on', f['calls'] == [] and
          r32(m.mu, m.L['av_live']) == 0)
    m.clear()

    # mode 2: the first covered field |FOLLOW, the last a read-once variable, on H1, then on H2
    em = m.em()
    H1, H2 = 0x05000123, 0x07000456
    for mach in (m, base):
        for h in (H1, H2):
            w32(mach.mu, MGR + 0x4040 + 0x1C0 * (h >> 24), h)

    def on(mach, h):
        w32(mach.mu, mach.em() + 0x14, h)
    for name in [c[0] for c in cmds if c[4] == V.F_EFFECT]:
        c = by[name]
        syn, kinds = c[2], c[3]
        ks = sorted(kinds)
        words = literal_words(syn, kinds)
        fw = list(words)
        fw[ks[0]] = VAR(11) | V.FOLLOW
        if len(ks) > 1:
            fw[ks[-1]] = VAR(12)
        set_var(m, VAR(11), 0.25)
        set_var(m, VAR(12), 0.75)

        def lit(a, b):
            lw = list(words)
            lw[ks[0]] = fbits(a)
            if len(ks) > 1:
                lw[ks[-1]] = fbits(b)
            return lw
        on(m, H1)
        on(base, H1)
        g = m.command(res[name], fw)
        ref = base.command(res[name], lit(0.25, 0.75))
        check('%s|FOLLOW: the first run as the numbers' % name, same(g, ref, KEYS), diff(g, ref, KEYS))
        check('%s|FOLLOW: an entry on its effect' % name, m.handles() == [H1], m.handles())
        on(m, H2)                                                  # a newer effect is the last one now
        set_var(m, VAR(11), 0.5)
        set_var(m, VAR(12), 0.0)
        f = m.frame(nwords=len(words))
        ref = base.command(res[name], lit(0.5, 0.75))              # (BASE's last effect: H1)
        check('%s: the frame: the handler given the numbers' % name, f['given'] == ref['given'],
              '%r vs BASE %r' % (f['given'], ref['given']))
        f['calls'], ref['calls'] = norm(f['calls']), norm(ref['calls'])
        f['writes'], ref['writes'] = normw(f['writes']), normw(ref['writes'])
        check('%s: the frame: on the recorded effect, the FOLLOW field read again, the other as first read' % name,
              f['calls'] == ref['calls'] and f['writes'] == ref['writes'] and not f['fault'],
              diff(dict(f, words=0, state=0), dict(ref, words=0, state=0)))
        check('%s: the last-effect handle put back' % name, r32(m.mu, em + 0x14) == H2)
        set_var(m, VAR(11), 1.0)
        m.command(res[name], fw)                                   # the same command on H2: its own entry
        check('%s: on two effects, an entry each' % name, m.handles() == sorted([H1, H2]), m.handles())
        w32(m.mu, MGR + 0x4040 + 0x1C0 * (H1 >> 24), 0)            # H1 gone
        f = m.frame()
        on(base, H2)
        ref = base.command(res[name], lit(1.0, 0.0))
        f['calls'], ref['calls'] = norm(f['calls']), norm(ref['calls'])
        f['writes'], ref['writes'] = normw(f['writes']), normw(ref['writes'])
        check('%s: H1 gone: its entry ends, H2\'s goes on' % name, f['calls'] == ref['calls'] and
              f['writes'] == ref['writes'] and m.handles() == [H2],
              diff(dict(f, words=0, state=0), dict(ref, words=0, state=0)))
        w32(m.mu, MGR + 0x4040 + 0x1C0 * (H1 >> 24), H1)
        m.command(res[name], words)                                # the same command on H2 with numbers
        check('%s: the same command on its effect with numbers ends it' % name,
              m.frame()['calls'] == [] and not any(m.entries()))
        on(m, 0)
        m.command(res[name], fw)
        check('%s|FOLLOW with no effect: no entry' % name, not any(m.entries()))
        m.clear()
    w32(m.mu, em + 0x14, 0)


def word_diff(pimg, bimg, words, later=None, later_end=None):
    import numpy as np
    for at in (V.FETCH_AT, V.FRAME_AT, V.WM_RESET, V.TRAMP_B, V.TRAMP_F, V.TRAMP_W):
        want = (bimg.w(at) == V.FETCH_WORD if at == V.FETCH_AT else
                bimg.w(at) >> 26 == 18 if at in (V.FRAME_AT, V.WM_RESET) else bimg.w(at) == 0)
        check('BASE 0x%08X as the cave expects' % at, want, '0x%08X' % bimg.w(at))
    bad = [a for a, w in words.items() if pimg.w(a) != w]
    check('PATCHED holds the cave\'s %d words' % len(words), not bad, ', '.join('0x%08X' % a for a in bad[:20]))
    for base, data in bimg.mem:
        pd = pimg.blob(base, len(data))
        if base >= 0x10000000:
            check('data section 0x%08X unchanged' % base, pd == data)
            continue
        a = np.frombuffer(data[:len(data) & ~3], dtype='>u4')
        b = np.frombuffer(pd[:len(data) & ~3], dtype='>u4')
        other = [base + 4 * int(i) for i in np.nonzero(a != b)[0] if base + 4 * int(i) not in words and
                 base + 4 * int(i) not in (later or {})]
        check('no other word of BASE\'s text 0x%08X changed' % base, not other,
              ', '.join('0x%08X' % x for x in other[:20]))
    check('the text grows to the region\'s end%s' % (' (or a later step\'s: 0x%08X)' % later_end if later else ''),
          pimg.text_end() == (later_end or V.LIMIT), '0x%08X' % pimg.text_end())


def main():
    global VERBOSE
    ap = argparse.ArgumentParser()
    ap.add_argument('patched')
    ap.add_argument('base')
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--later', nargs='*', default=[])
    ap.add_argument('-v', action='store_true')
    a = ap.parse_args()
    VERBOSE = a.v
    bimg, pimg = K.Image(a.base), K.Image(a.patched)
    words, L, cmds, res = V.build(bimg, a.base)
    later, later_end = {}, None
    for fn in a.later:
        for tok in open(fn).read().split():
            if '=' in tok and ':' not in tok:
                at, v = tok.split('=')
                later[int(at, 0)] = int(v, 0)
        later_end = max([later_end or 0] + [int(t[5:], 0) for t in open(fn).read().split() if t.startswith('grow:')])
    for at, v in later.items():
        if at in words and words[at] != v:
            words[at] = v                   # (a word of acmd_vars' a later step rewrote: checked as the later one)
    word_diff(pimg, bimg, words, later, later_end if a.later else None)
    check('PATCHED resolves the same indices and handlers', V.resolve(a.patched, cmds) == res)
    handler_reads(bimg, cmds, res)
    m, base = Machine(a.patched, L), Machine(a.base, L)
    if 'Line_Test' in res:
        m.real_gm = base.real_gm = res['Line_Test'][0]
    stats = {'calls': [], 'nocall': [], 'fault': [], 'seen': [], 'unseen': []}
    n = 0
    for c in cmds:
        if a.only and c[0] not in a.only:
            continue
        m.vars.clear()
        test_command(m, base, c, res, stats)
        n += 1
    if not a.only:
        test_uncovered(m, base, V._info(), {c[0] for c in cmds})
        test_follow(m, base, cmds, res)
    print('%d commands: %d made module calls or wrote memory on the fake fighter; none: %s' % (
        n, len(stats['calls']), ', '.join(stats['nocall']) or '-'))
    print('%d fields whose value the comparison sees (another number: other calls / writes); not seen: %s' % (
        len(stats['seen']), ', '.join(stats['unseen']) or '-'))
    if stats['fault']:
        print('ran out on the fake fighter (compared up to there, both alike): ' + '; '.join(stats['fault']))
    print('%s: %d checks, %d failures' % ('FAIL' if fails else 'ok', checks, fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
