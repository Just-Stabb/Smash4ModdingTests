#!/usr/bin/env python3
"""Smash 4's model shaders (shader/texas_cross.nsh: 620 GX2 vertex / pixel program pairs, a NUD material's flags are
its shader's id) read as maths: every value the vertex program exports and the pixel program writes, as an expression
of the vertex attributes, the textures and the uniforms (named from the programs' GX2 headers), common terms pulled
out. What Sm4shEasyStageEditor's game view (tools/sm4sheasystageeditor/sm4sheasystageeditor/shading.py) rests on.

  python3 tools/texas_shader_sym.py texas_cross.nsh list              the shader ids
  python3 tools/texas_shader_sym.py texas_cross.nsh A4011001 [...]    the maths of these shaders

Needs sympy and tools/latte_dis/latte-dis (tools/latte_dis/build.sh). How: latte-dis prints each program; its ALU
clauses are run symbolically (every VLIW group's slots read the old registers, PV / PS, KCACHE banks named from the
uniform blocks; MUL / MULADD / DOT4 / MAX / MIN / RECIP / RSQ / SQRT / CND* / SET* / PRED_SET*), its control flow
followed with the effect lights off (the light-count fetch from buffer 139 taken as 0: the branch of the effect lights
not run); vertex inputs from the fetch semantics (SQ_VTX_SEMANTIC), the pixel program's inputs matched to the vertex
program's exports by semantic (SPI_VS_OUT_ID / SPI_PS_INPUT_CNTL). `sat()` is the clamp to 0-1; `hdrRange` (FB3) the
frame's HDR scale, which the game divides out of the finished picture.

Records (the file isn't nsh_dump.py's layout): from 0x20, each u32 id, u32 program count, offsets, the record's size
(the last word) to the next record; the programs are GX2 files inside it (nsh_dump.programs). GX2 headers: pixel
uniform blocks / variables at +0xB0, vertex at +0xDC (count, pointer, count, pointer), sampler and attribute lists
after them.
"""
import os
import re
import struct
import subprocess
import sys

import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nsh_dump as N  # noqa: E402

LATTE_DIS = os.environ.get('LATTE_DIS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'latte_dis',
                                                         'latte-dis')
NSH = None
D = b''
RECS = []


def records(d):
    out, o = [], 0x20
    while o + 8 <= len(d):
        sid, n = struct.unpack_from('>II', d, o)
        if n == 0 or n > 8:
            break
        out.append((sid, o))
        words = struct.unpack_from('>%dI' % (2 + n * 2 + 1), d, o)
        o += words[-1]
    return out


def load(path):
    global NSH, D, RECS
    NSH, D = path, open(path, 'rb').read()
    RECS = records(D)


def cstr(a):
    e = D.index(b'\0', a)
    return D[a:e].decode('latin1')


def dis(data, size):
    r = subprocess.run([LATTE_DIS, NSH, hex(data), hex(size)], capture_output=True, text=True)
    return '\n'.join(ln for ln in (r.stdout or r.stderr).splitlines() if ln.strip())


SIZES = {11: 4, 29: 16, 20: 4, 10: 3, 9: 2, 8: 1, 4: 1, 1: 1, 13: 16, 12: 9}


def shader_parts(sid):
    i = [k for k, (s, o) in enumerate(RECS) if s == sid][0]
    o = RECS[i][1]
    end = RECS[i + 1][1] if i + 1 < len(RECS) else len(D)
    parts = {}
    for g, blocks in N.programs(D, o, end):
        for typ, data, size in blocks:
            parts.setdefault(typ, (data, size))
    return parts


def w(a):
    return struct.unpack_from('>I', D, a)[0]


def header(data, ps):
    P = lambda p: data + (p & 0xFFFFF)
    base = 0xB0 if ps else 0xDC
    nub, pub, nuv, puv = w(data + base), w(data + base + 4), w(data + base + 8), w(data + base + 12)
    ubs = []
    for i in range(nub):
        np_, loc, sz = struct.unpack_from('>3I', D, P(pub) + 12 * i)
        ubs.append((cstr(P(np_)), loc, sz))
    uvs = []
    for i in range(nuv):
        np_, ty, cnt, off, blk = struct.unpack_from('>5I', D, P(puv) + 20 * i)
        if '[' in cstr(P(np_)):
            continue
        uvs.append((cstr(P(np_)), ty, cnt, off, blk))
    # samplers / attribs
    if ps:
        nsam, psam = w(data + 0xB0 + 0x20), w(data + 0xB0 + 0x24)
        attrs = []
    else:
        nsam, psam = w(data + 0xDC + 0x20), w(data + 0xDC + 0x24)
        nat, pat = w(data + 0xDC + 0x28), w(data + 0xDC + 0x2C)
        attrs = []
        for i in range(nat):
            np_, ty, cnt, loc = struct.unpack_from('>4I', D, P(pat) + 16 * i)
            attrs.append((cstr(P(np_)), ty, cnt, loc))
    sams = []
    for i in range(nsam):
        np_, ty, loc = struct.unpack_from('>3I', D, P(psam) + 12 * i)
        sams.append((cstr(P(np_)), ty, loc))
    regs = [w(data + 4 * k) for k in range(52 if not ps else 41)]
    return ubs, uvs, sams, attrs, regs


def cb_names(ubs, uvs):
    """{(cb, vec4 index): name}"""
    out = {}
    for name, ty, cnt, off, blk in uvs:
        if blk >= len(ubs):
            continue
        loc = ubs[blk][1]
        n = SIZES.get(ty, 4) * cnt
        for k in range(0, max(4, n), 4):
            v = (off + k) // 4
            nm = name if n <= 4 else '%s_%d' % (name, k // 4)
            out[(loc, v)] = nm
    return out


class Ex:
    def __init__(self, names, gpr):
        self.names = names
        self.gpr = gpr          # {(reg, comp): expr}
        self.kc = {}
        self.syms = {}

    def sym(self, n):
        if n not in self.syms:
            self.syms[n] = sp.Symbol(n)
        return self.syms[n]

    def kcv(self, bank, idx, comp):
        cb, start = self.kc[bank]
        v = start + idx
        nm = self.names.get((cb, v), 'CB%d_%d' % (cb, v))
        return self.sym('%s_%s' % (nm, comp))

    def g(self, r, c):
        if (r, c) not in self.gpr:
            self.gpr[(r, c)] = self.sym('R%d_%s' % (r, c))
        return self.gpr[(r, c)]

    def operand(self, s, pv, ps_):
        s = s.strip()
        neg = False
        if s.startswith('-'):
            neg, s = True, s[1:]
        ab = False
        if s.startswith('|') and s.endswith('|'):
            ab, s = True, s[1:-1]
        m = re.match(r'\((0x[0-9A-Fa-f]+), [^)]*\)', s)
        if m:
            bits = int(m.group(1), 16)
            v = struct.unpack('<f', struct.pack('<I', bits))[0]
            e = sp.nsimplify(v, rational=False) if abs(v - round(v, 6)) < 1e-9 else sp.Float(v, 8)
            e = sp.Integer(bits) if bits < 0x100 and bits > 0 else e
        elif re.match(r'^-?[0-9.]+f$', s):
            e = sp.Float(float(s[:-1]))
            if float(s[:-1]) == int(float(s[:-1])):
                e = sp.Integer(int(float(s[:-1])))
        elif s.startswith('KC'):
            m = re.match(r'KC(\d)\[(\d+)\]\.([xyzw])', s)
            e = self.kcv(int(m.group(1)), int(m.group(2)), m.group(3))
        elif s.startswith('PV'):
            m = re.match(r'PV\d+\.([xyzw])', s)
            e = pv['xyzw'.index(m.group(1))]
        elif s.startswith('PS'):
            e = ps_
        elif s.startswith('R'):
            m = re.match(r'R(\d+)\.([xyzw])', s)
            e = self.g(int(m.group(1)), m.group(2))
        elif s == '1':
            e = sp.Integer(1)
        else:
            raise ValueError(s)
        if ab:
            e = sp.Abs(e)
        return -e if neg else e

    def run_alu(self, lines):
        pv, ps_ = [sp.Integer(0)] * 4, sp.Integer(0)
        groups, cur = [], None
        for l in lines:
            m = re.match(r'^\s+(?:(\d+)\s+)?([xyzwt]): (\S+)\s+(.*)$', l)
            if not m:
                continue
            if m.group(1) is not None:
                cur = []
                groups.append(cur)
            cur.append((m.group(2), m.group(3), m.group(4)))
        for grp in groups:
            npv, nps, writes = list(pv), ps_, []
            dots = [it for it in grp if it[1].startswith('DOT4')]
            dotval = None
            if dots:
                acc = 0
                for slot, op, args in dots:
                    a = self.args(args, pv, ps_)
                    acc = acc + a[1] * a[2]
                dotval = acc
            for slot, op, args in grp:
                clamp = 'CLAMP' in args
                a = self.args(args, pv, ps_)
                dest = a[0]
                base = op.split('*')[0]
                mul = 2 if '*2' in op else 4 if '*4' in op else sp.Rational(1, 2) if '/2' in op else 1
                src = a[1:]
                if base.startswith('DOT4'):
                    v = dotval
                elif base in ('MUL', 'MUL_IEEE'):
                    v = src[0] * src[1]
                elif base == 'MULADD' or base == 'MULADD_IEEE':
                    v = src[0] * src[1] + src[2]
                elif base == 'ADD':
                    v = src[0] + src[1]
                elif base == 'MOV':
                    v = src[0]
                elif base == 'MAX' or base == 'MAX_DX10':
                    v = sp.Max(src[0], src[1])
                elif base == 'MIN' or base == 'MIN_DX10':
                    v = sp.Min(src[0], src[1])
                elif base in ('RECIP_IEEE', 'RECIP_FF'):
                    v = 1 / src[0]
                elif base in ('RECIPSQRT_IEEE', 'RECIPSQRT_FF'):
                    v = 1 / sp.sqrt(src[0])
                elif base == 'SQRT_IEEE':
                    v = sp.sqrt(src[0])
                elif base == 'EXP_IEEE':
                    v = 2 ** src[0]
                elif base == 'LOG_CLAMPED' or base == 'LOG_IEEE':
                    v = sp.log(src[0], 2)
                elif base == 'FRACT':
                    v = sp.Function('fract')(src[0])
                elif base == 'FLOOR':
                    v = sp.floor(src[0])
                elif base == 'CNDGE':
                    v = sp.Piecewise((src[1], sp.Ge(src[0], 0)), (src[2], True))
                elif base == 'CNDGT':
                    v = sp.Piecewise((src[1], sp.Gt(src[0], 0)), (src[2], True))
                elif base == 'CNDE':
                    v = sp.Piecewise((src[1], sp.Eq(src[0], 0)), (src[2], True))
                elif base == 'CNDE_INT':
                    v = sp.Piecewise((src[1], sp.Eq(src[0], 0)), (src[2], True))
                elif base == 'SETGT':
                    v = sp.Piecewise((1, sp.Gt(src[0], src[1])), (0, True))
                elif base == 'SETGE':
                    v = sp.Piecewise((1, sp.Ge(src[0], src[1])), (0, True))
                elif base in ('SIN', 'COS'):
                    v = getattr(sp, base.lower())(2 * sp.pi * src[0])
                elif base == 'NOP':
                    continue
                elif base.startswith('PRED_SET'):
                    kind = base[len('PRED_SET'):]
                    try:
                        a0, a1 = complex(src[0]), complex(src[1])
                        cond = {'E_INT': a0 == a1, 'NE_INT': a0 != a1, 'E': a0 == a1, 'NE': a0 != a1,
                                'GT': a0.real > a1.real, 'GE': a0.real >= a1.real}[kind]
                    except TypeError:
                        print('WARNING: symbolic predicate', base, src)
                        cond = False
                    self.pred = cond
                    v = sp.Integer(1 if cond else 0)
                elif base == 'SETGE_DX10' or base == 'SETGE_INT':
                    v = sp.Piecewise((sp.Integer(-1), sp.Ge(src[0], src[1])), (0, True))
                elif base == 'SETE_DX10' or base == 'SETE_INT':
                    v = sp.Piecewise((sp.Integer(-1), sp.Eq(src[0], src[1])), (0, True))
                elif base == 'SETNE_DX10' or base == 'SETNE_INT':
                    v = sp.Piecewise((sp.Integer(-1), sp.Ne(src[0], src[1])), (0, True))
                elif base == 'SETGT_DX10':
                    v = sp.Piecewise((sp.Integer(-1), sp.Gt(src[0], src[1])), (0, True))
                else:
                    v = sp.Function(base)(*src)
                v = v * mul
                if clamp:
                    v = sp.Function('sat')(v)
                if slot == 't':
                    nps = v
                else:
                    npv['xyzw'.index(slot)] = v
                if dest is not None:
                    writes.append((dest, v))
            for (r, c), v in writes:
                self.gpr[(r, c)] = v
            pv, ps_ = npv, nps

    def args(self, args, pv, ps_):
        args = re.sub(r'\s+(VEC_\d+|SCL_\d+|CLAMP|UPDATE_EXEC_MASK|UPDATE_PRED)', '', args)
        toks = []
        depth, curt = 0, ''
        for ch in args:
            if ch == '(':
                depth += 1
            if ch == ')':
                depth -= 1
            if ch == ',' and depth == 0:
                toks.append(curt)
                curt = ''
            else:
                curt += ch
        toks.append(curt)
        dest = toks[0].strip()
        md = re.match(r'R(\d+)\.([xyzw])', dest)
        d = (int(md.group(1)), md.group(2)) if md else None
        return [d] + [self.operand(t, pv, ps_) for t in toks[1:]]


def clauses(text):
    """[(number, header line, [lines])]"""
    out = []
    for l in text.splitlines():
        m = re.match(r'^(\d\d) (\S+)', l)
        if m:
            out.append((int(m.group(1)), l, []))
        elif out:
            out[-1][2].append(l)
    return out


def walk(ex, text, exports_kind):
    cls = clauses(text)
    by_num = {n: k for k, (n, h, l) in enumerate(cls)}
    stack, active = [], True
    ex.pred = True
    exports = {}
    k = 0
    while k < len(cls):
        num, head, lines = cls[k]
        m = re.search(r'KCACHE0\(CB(\d+):(\d+)-\d+\)', head)
        ex.kc = {}
        if m:
            ex.kc[0] = (int(m.group(1)), int(m.group(2)))
        m = re.search(r'KCACHE1\(CB(\d+):(\d+)-\d+\)', head)
        if m:
            ex.kc[1] = (int(m.group(1)), int(m.group(2)))
        op = head.split()[1].rstrip(':')
        if op == 'ALU_PUSH_BEFORE':
            stack.append(active)
        if op.startswith('ALU'):
            if active:
                ex.pred = True
                ex.run_alu(lines)
                if op == 'ALU_PUSH_BEFORE' or any('UPDATE_EXEC_MASK' in l for l in lines):
                    active = active and ex.pred
            if op == 'ALU_POP_AFTER':
                active = stack.pop()
            elif op == 'ALU_POP2_AFTER':
                stack.pop()
                active = stack.pop()
        elif op == 'JUMP':
            pc = int(re.search(r'POP_CNT\((\d+)\)', head).group(1)) if 'POP_CNT' in head else 0
            tgt = int(re.search(r'ADDR\((\d+)\)', head).group(1))
            if not active:
                for _ in range(pc):
                    active = stack.pop()
                k = by_num[tgt]
                continue
        elif op == 'ELSE':
            raise NotImplementedError(head)
        elif op == 'TEX' and active:
            for l in lines:
                mm = re.search(r'FETCH\s+R(\d+)\.(\S+), (R\d+\.\S+), (b\d+)', l)
                if mm:
                    r = int(mm.group(1))
                    for c in 'xyzw':
                        ex.gpr[(r, c)] = sp.Integer(0) if mm.group(4) == 'b139' else sp.Symbol(
                            'FETCH_%s_%s' % (mm.group(4), c))
                mm = re.search(r'SAMPLE(\S*)\s+R(\d+)\.(\S+), R(\d+)\.(\S+), (t\d+)', l)
                if mm:
                    r = int(mm.group(2))
                    coords = [ex.g(int(mm.group(4)), c) if c in 'xyzw' else 0 for c in mm.group(5)]
                    ex.samples = getattr(ex, 'samples', [])
                    tag = '%s%s' % (mm.group(6), len([1 for q in ex.samples if q[0] == mm.group(6)]) or '')
                    ex.samples.append((mm.group(6), tag, mm.group(1), coords))
                    for kk, c in enumerate('xyzw'):
                        sel = mm.group(3)[kk]
                        if sel in 'xyzw':
                            ex.gpr[(r, c)] = sp.Symbol('%s_%s' % (tag, sel))
        if active:
            mm = re.search(r'EXP(?:_DONE)?: (POS|PARAM|PIX)(\d+), R(\d+)\.([xyzw_01]{4})', head)
            if mm:
                r = int(mm.group(3))
                vals = [ex.g(r, c) if c in 'xyzw' else sp.Integer(int(c) if c in '01' else 0) for c in mm.group(4)]
                exports[(mm.group(1), int(mm.group(2))) if exports_kind == 'vertex' else int(mm.group(2))] = vals
        k += 1
    return exports


def run(sid, skip_v=(), skip_p=(), simp=True):
    parts = shader_parts(sid)
    vd, vs = parts[3]
    pd, psz = parts[6]
    vubs, vuvs, vsams, vattrs, vregs = header(vd, False)
    pubs, puvs, psams, _a, pregs = header(pd, True)
    vnames = cb_names(vubs, vuvs)
    pnames = cb_names(pubs, puvs)
    # vertex inputs: sq_vtx_semantic[i] (regs 17..48) is the semantic of GPR i + 1
    nsem = vregs[16]
    sem_attr = {loc: n for n, ty, cnt, loc in vattrs}
    gpr = {}
    for i in range(nsem):
        sem = vregs[17 + i] & 0xFF
        nm = sem_attr.get(sem, 'sem%d' % sem)
        for c in 'xyzw':
            gpr[(i + 1, c)] = sp.Symbol('%s_%s' % (nm, c))
    vt = dis(*parts[5])
    ex = Ex(vnames, gpr)
    exports = walk(ex, vt, exports_kind='vertex')
    # vs out semantics: spi_vs_out_id regs[4..13], byte k of word j: param 4j+k
    sem_of_param = {}
    for p in range(40):
        word = vregs[4 + p // 4]
        sem_of_param[p] = (word >> (8 * (p % 4))) & 0xFF
    # pixel: input GPR i gets semantic spi_ps_input_cntl[i] (regs 5..36) & 0xFF
    npin = pregs[4]
    pg = {}
    vsrc = {}
    for i in range(npin):
        sem = pregs[5 + i] & 0xFF
        pidx = [p for p, s in sem_of_param.items() if s == sem]
        for c in 'xyzw':
            pg[(i, c)] = sp.Symbol('v%d_%s' % (pidx[0] if pidx else 99, c))
        vsrc[i] = pidx[0] if pidx else None
    pt = dis(*parts[7])
    px = Ex(pnames, pg)
    pexp = walk(px, pt, exports_kind='pixel')
    return dict(vattrs=vattrs, vsams=vsams, psams=psams, exports=exports, sem_of_param=sem_of_param, vsrc=vsrc,
                pixel=pexp, vt=vt, pt=pt, vubs=vubs, pubs=pubs, samples=getattr(px, 'samples', []),
                vsamples=getattr(ex, 'samples', []))


def show(sid, skip_v=(), skip_p=()):
    r = run(sid, skip_v, skip_p)
    print('attrs', r['vattrs'], 'vs samplers', r['vsams'], 'ps samplers', r['psams'])
    print('pixel inputs <- vertex params', r['vsrc'])
    for k, v in sorted(r['exports'].items()):
        if k[0] == 'POS':
            continue
        print('== vertex %s%d' % k)
        for c, e in zip('xyzw', v):
            print('  .%s = %s' % (c, e))
    for k, v in r['pixel'].items():
        print('== PIX%d' % k)
        for c, e in zip('xyzw', v):
            print('  .%s = %s' % (c, e))
    return r


def show_cse(sid, skip_v=(), skip_p=()):
    r = run(sid, skip_v, skip_p)
    print('attrs', r['vattrs'], 'vs samplers', r['vsams'], 'ps samplers', r['psams'])
    print('pixel inputs <- vertex params', r['vsrc'])
    names, exprs = [], []
    for k, v in sorted(r['exports'].items()):
        if k[0] == 'POS':
            continue
        for c, e in zip('xyzw', v):
            names.append('%s%d.%s' % (k[0], k[1], c))
            exprs.append(e)
    for k, v in r['pixel'].items():
        for c, e in zip('xyzw', v):
            names.append('PIX%d.%s' % (k, c))
            exprs.append(e)
    for sm in r['samples']:
        print('sample %s (%s) %s at %s' % (sm[1], sm[0], sm[2], sm[3]))
    reps, red = sp.cse(exprs)
    for s, e in reps:
        print('  %s = %s' % (s, e))
    for n, e in zip(names, red):
        print('%s = %s' % (n, e))
    return r


def main():
    load(sys.argv[1])
    if sys.argv[2] == 'list':
        print(' '.join('%08X' % s for s, _o in RECS))
        return 0
    for a in sys.argv[2:]:
        print('==== shader 0x%s' % a.upper())
        show_cse(int(a, 16))
    return 0


if __name__ == '__main__':
    sys.exit(main())
