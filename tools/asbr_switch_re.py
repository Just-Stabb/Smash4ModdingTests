#!/usr/bin/env python3
"""Read-only helpers for reading ASBR (Switch)'s decompressed exefs `main` (a flat ARM64 image) as data: strings,
ADRP+ADD / ADRP+LDR references, branch callers, disassembly. Nothing in the file is run.

  python3 -I tools/asbr_switch_re.py MAIN.bin str TEXT            # where a string sits (rodata), exact substring
  python3 -I tools/asbr_switch_re.py MAIN.bin xref ADDR           # instructions that form ADDR with ADRP+ADD/LDR/STR
  python3 -I tools/asbr_switch_re.py MAIN.bin calls ADDR          # BL / B sites that target ADDR
  python3 -I tools/asbr_switch_re.py MAIN.bin ptrs ADDR           # data words that point to ADDR (relocations)
  python3 -I tools/asbr_switch_re.py MAIN.bin plt ADDR            # the imported symbol a PLT stub calls (powf, memcmp ...)
  python3 -I tools/asbr_switch_re.py MAIN.bin dis ADDR [COUNT]    # disassemble (capstone), annotating strings
  python3 -I tools/asbr_switch_re.py MAIN.bin func ADDR           # the function holding ADDR (back to the previous RET
                                                                  #  / padding), disassembled to its end
  python3 -I tools/asbr_switch_re.py MAIN.bin slot VT OFF [OFF..] # the function a vtable slot holds ([VT + OFF])
  python3 -I tools/asbr_switch_re.py MAIN.bin vcall OFF [OFF..]   # every `ldr xN, [xM, #OFF]` (a vtable slot's calls)
  python3 -I tools/asbr_switch_re.py MAIN.bin imm IMM             # every `movz wN / xN, #IMM` (a literal's sites)
  python3 -I tools/asbr_switch_re.py MAIN.bin me                  # the ME_ command table (index, handler, name)

The image (docs/asbr-stand-code.md): text at 0x0 (size 0xAAEE20), rodata at 0xAAF000, data at 0x13B1000; addresses
are image offsets. The xref index (ADRP followed within 8 instructions by an ADD / LDR / STR on the same register) is
built with numpy over the whole text on each run (well under a second). Data pointers are zero in the
file: ptr() / `ptrs` apply the image's RELATIVE relocations (DT_RELA from the MOD0 header).
"""
import os
import struct
import sys

import numpy as np

TEXT_END = 0xAAEE20
RODATA = 0xAAF000
DATA = 0x13B1000


class Image:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.data = f.read()
        self.w = np.frombuffer(self.data[:TEXT_END], dtype='<u4')
        self._xref = None
        self._calls = None

    # ---- raw reads
    def u32(self, a):
        return struct.unpack_from('<I', self.data, a)[0]

    def u64(self, a):
        return struct.unpack_from('<Q', self.data, a)[0]

    def cstr(self, a, n=200):
        b = self.data[a:a + n]
        return b.split(b'\0')[0].decode('ascii', 'replace')

    def find_all(self, s):
        if isinstance(s, str):
            s = s.encode()
        out, i = [], self.data.find(s)
        while i >= 0:
            out.append(i)
            i = self.data.find(s, i + 1)
        return out

    def string_start(self, a):
        while a > 0 and self.data[a - 1] != 0:
            a -= 1
        return a

    # ---- relocations (the image's RELATIVE relocations: data pointers are zero in the file until applied)
    def relocs(self):
        """{offset: addend} of the R_AARCH64_RELATIVE entries (DT_RELA from the MOD0 header's dynamic section)"""
        if getattr(self, '_rel', None) is not None:
            return self._rel
        d = self.data
        mod = self.u32(4)
        dyn = mod + struct.unpack_from('<i', d, mod + 4)[0]
        tags, a = {}, dyn
        while True:
            t, v = struct.unpack_from('<qQ', d, a)
            a += 16
            if t == 0:
                break
            tags[t] = v
        rela, size = tags[7], tags[8]
        arr = np.frombuffer(d[rela:rela + size], dtype='<u8').reshape(-1, 3)
        rel = arr[arr[:, 1] == 0x403]
        self._rel = dict(zip(rel[:, 0].tolist(), rel[:, 2].tolist()))
        return self._rel

    def ptr(self, a):
        """the u64 at a with its relocation applied"""
        return self.relocs().get(a, self.u64(a))

    def pointers_to(self, t):
        """data offsets whose relocated pointer is t"""
        if getattr(self, '_rrev', None) is None:
            self._rrev = {}
            for o, v in self.relocs().items():
                self._rrev.setdefault(v, []).append(o)
        return sorted(self._rrev.get(t, []))

    def plt_symbol(self, stub):
        """the imported symbol an SDK / libc PLT stub (adrp x16; ldr x17, [x16, #off]; ...; br x17) jumps to"""
        d = self.data
        mod = self.u32(4)
        dyn = mod + struct.unpack_from('<i', d, mod + 4)[0]
        tags, a = {}, dyn
        while True:
            t, v = struct.unpack_from('<qQ', d, a)
            a += 16
            if t == 0:
                break
            tags[t] = v
        x0, x1 = self.u32(stub), self.u32(stub + 4)
        if (x0 & 0x9F00001F) != 0x90000010 or (x1 & 0xFFC003FF) != 0xF9400211:
            return None
        imm = ((x0 >> 29) & 3) | (((x0 >> 5) & 0x7FFFF) << 2)
        if imm & (1 << 20):
            imm -= 1 << 21
        slot = (stub & ~0xFFF) + (imm << 12) + ((x1 >> 10) & 0xFFF) * 8
        for k in range(0, tags[2], 24):
            o, info, _ = struct.unpack_from('<QQq', d, tags[23] + k)
            if o == slot:
                nm = struct.unpack_from('<I', d, tags[6] + 24 * (info >> 32))[0]
                return d[tags[5] + nm:tags[5] + nm + 200].split(b'\0')[0].decode()
        return None

    # ---- references
    def xref_index(self):
        """{target: [pc of the ADD/LDR/STR]} for ADRP+ADD / ADRP+LDR / ADRP+STR pairs"""
        if self._xref is not None:
            return self._xref
        w = self.w.astype(np.int64)
        n = len(w)
        idx = np.nonzero((w & 0x9F000000) == 0x90000000)[0]
        rd = w[idx] & 31
        immlo = (w[idx] >> 29) & 3
        immhi = (w[idx] >> 5) & 0x7FFFF
        imm = (immhi << 2) | immlo
        imm = np.where(imm & (1 << 20), imm - (1 << 21), imm)
        page = ((idx * 4) & ~0xFFF) + (imm << 12)
        out = {}
        for k in range(1, 9):
            j = idx + k
            ok = j < n
            jj, ii, pg, r = j[ok], idx[ok], page[ok], rd[ok]
            x = w[jj]
            rn = (x >> 5) & 31
            same = rn == r
            # ADD (immediate) 64 / 32 bit
            add = ((x & 0x7F800000) == 0x11000000) & same
            sh = (x >> 22) & 1
            imm12 = (x >> 10) & 0xFFF
            tgt = pg + np.where(sh == 1, imm12 << 12, imm12)
            # load / store unsigned offset (integer and SIMD)
            ls = ((x & 0x3B000000) == 0x39000000) & same
            size = (x >> 30) & 3
            v = (x >> 26) & 1
            opc = (x >> 22) & 3
            scale = np.where((v == 1) & (size == 0) & ((opc & 2) == 2), 4, size)
            tgt2 = pg + (imm12 << scale)
            for mask, t in ((add, tgt), (ls, tgt2)):
                for pc, tt in zip(jj[mask] * 4, t[mask]):
                    out.setdefault(int(tt), []).append(int(pc))
        self._xref = out
        return out

    def xrefs(self, a):
        return sorted(self.xref_index().get(a, []))

    def call_index(self):
        if self._calls is not None:
            return self._calls
        w = self.w.astype(np.int64)
        idx = np.nonzero(((w & 0xFC000000) == 0x94000000) | ((w & 0xFC000000) == 0x14000000))[0]
        imm = w[idx] & 0x3FFFFFF
        imm = np.where(imm & (1 << 25), imm - (1 << 26), imm)
        tgt = idx * 4 + imm * 4
        out = {}
        for pc, t in zip(idx * 4, tgt):
            out.setdefault(int(t), []).append(int(pc))
        self._calls = out
        return out

    def callers(self, a):
        return sorted(self.call_index().get(a, []))

    # ---- disassembly
    def md(self):
        import capstone
        m = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
        m.detail = False
        return m

    def dis(self, a, count=64):
        m = self.md()
        lines = []
        for i in m.disasm(self.data[a:a + count * 4], a):
            lines.append('%08X  %s %s' % (i.address, i.mnemonic, i.op_str))
        return lines

    def func_start(self, a):
        """back from a to just after the previous RET / B (unconditional) followed by a likely prologue"""
        p = a & ~3
        while p > 0:
            x = self.u32(p - 4)
            if x == 0xD65F03C0 or (x & 0xFC000000) == 0x14000000 or x == 0:  # ret / b / padding
                return p
            p -= 4
        return 0

    def func_end(self, a, limit=0x4000):
        p = a
        while p < a + limit:
            x = self.u32(p)
            if x == 0xD65F03C0:
                # keep going if a later branch in the function jumps beyond (simple: stop at RET followed by
                # something that looks like a new prologue: stp x29,x30 / sub sp)
                nx = self.u32(p + 4)
                if (nx & 0xFFC07FFF) in (0xA9807BFD,) or (nx & 0xFF0003FF) == 0xD10003FF or \
                        (nx & 0xFFE07C00) == 0xA9800000 or (nx & 0xFFC003E0) == 0xA98003E0 or nx == 0:
                    return p + 4
            p += 4
        return p


def annotate(img, lines):
    """adds the string / pointer an ADRP+ADD forms, where it forms one"""
    out = []
    pages = {}
    for ln in lines:
        s = ln
        parts = ln.split(None, 2)
        if len(parts) >= 3:
            mn, ops = parts[1], parts[2]
            if mn == 'adrp':
                r, v = [x.strip() for x in ops.split(',')]
                pages[r] = int(v.lstrip('#'), 16)
            elif mn in ('add', 'ldr', 'str', 'ldrb', 'ldrh', 'ldrsw') and '#' in ops:
                regs = [x.strip(' []!') for x in ops.split(',')]
                base = regs[1] if mn == 'add' else regs[1]
                if base in pages:
                    try:
                        off = int(regs[2].lstrip('#'), 16) if regs[2].startswith('#0x') else int(regs[2].lstrip('#'))
                    except (ValueError, IndexError):
                        off = None
                    if off is not None:
                        t = pages[base] + off
                        if mn == 'add':
                            txt = img.cstr(t, 80) if RODATA <= t < DATA else ''
                            if txt and all(32 <= ord(c) < 127 for c in txt) and len(txt) >= 3:
                                s += '    ; 0x%X "%s"' % (t, txt)
                            else:
                                s += '    ; 0x%X' % t
                        else:
                            s += '    ; [0x%X]' % t
        out.append(s)
    return out


def main():
    path, cmd = sys.argv[1], sys.argv[2]
    args = sys.argv[3:]
    img = Image(path)
    if cmd == 'str':
        for a in img.find_all(args[0]):
            st = img.string_start(a)
            print('0x%X  (string at 0x%X) %r' % (a, st, img.cstr(st)))
    elif cmd == 'xref':
        for a in args:
            t = int(a, 16)
            for pc in img.xrefs(t):
                print('0x%X -> 0x%X  func ~0x%X' % (pc, t, img.func_start(pc)))
    elif cmd == 'calls':
        for a in args:
            for pc in img.callers(int(a, 16)):
                print('0x%X  func ~0x%X' % (pc, img.func_start(pc)))
    elif cmd == 'plt':
        for a in args:
            print('0x%X %s' % (int(a, 16), img.plt_symbol(int(a, 16))))
    elif cmd == 'ptrs':
        for a in args:
            for o in img.pointers_to(int(a, 16)):
                print('0x%X' % o)
    elif cmd == 'dis':
        a = int(args[0], 16)
        n = int(args[1]) if len(args) > 1 else 64
        print('\n'.join(annotate(img, img.dis(a, n))))
    elif cmd == 'func':
        a = int(args[0], 16)
        s = img.func_start(a)
        e = img.func_end(a)
        print('; function 0x%X - 0x%X' % (s, e))
        print('\n'.join(annotate(img, img.dis(s, (e - s) // 4))))
    elif cmd == 'slot':
        vt = int(args[0], 16)
        for a in args[1:]:
            o = int(a, 16)
            print('vt 0x%X +0x%X -> 0x%X' % (vt, o, img.ptr(vt + o) or 0))
    elif cmd == 'vcall':
        for a in args:
            o = int(a, 16)
            m = ((img.w & 0xFFC00000) == 0xF9400000) & (((img.w >> 10) & 0xFFF) == o // 8)
            for i in np.nonzero(m)[0]:
                print('0x%X  ldr +0x%X  func ~0x%X' % (i * 4, o, img.func_start(i * 4)))
    elif cmd == 'imm':
        v = int(args[0], 16)
        m = ((img.w & 0xFFFFFFE0) == (0x52800000 | (v << 5))) | ((img.w & 0xFFFFFFE0) == (0xD2800000 | (v << 5)))
        for i in np.nonzero(m)[0]:
            print('0x%X  func ~0x%X' % (i * 4, img.func_start(i * 4)))
    elif cmd == 'me':
        # ME_ table (docs/stand-rush-pause.md): 0x18-byte rows {handler, this adjust, name}, index = the PRM opcode
        base = 0x13B6498
        for i in range(0x200):
            a = base + i * 0x18
            nm = img.ptr(a + 0x10)
            name = img.cstr(nm) if nm else ''
            if not name.startswith('ME_') and i > 5:
                break
            print('0x%X  0x%X  %s' % (i, img.ptr(a) or 0, name))
    else:
        raise SystemExit('unknown command ' + cmd)


if __name__ == '__main__':
    main()
