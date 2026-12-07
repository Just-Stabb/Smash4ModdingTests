#!/usr/bin/env python3
"""GigaMac v23's executable step 10 (tools/gigamac_exe_build.py): the Giga Mac Platinum article (weapon kind 0x1A9,
tools/weapon_expand_append.py with a static param getter) and SLOT_FACE (tools/gigamac_dspec_cave.py), checked in
unicorn and in the words.

  python3 tools/gigamac_dspec_cave_test.py PATCHED.rpx BEFORE.rpx

BEFORE: the executable before step 10 (step9's: v18 - v23's 12128c25, v24's 0813472b); PATCHED: after it (v24: or the
final cross_f.rpx, with step 10c's five words, tools/gigamac_guard_hold_cave.py, allowed too). Checked:
- SLOT_FACE: hvv_zero (hv_var's last test) now branches to gf_var, whose fall-through `b` is the handler hvv_zero went
  to in BEFORE (the rest of the chain unchanged); gf_var run at its place: a write of +n / -n (n = 1 - 8) to 0x3CE
  calls the MSC PostureModule wrapper (stubbed, recording) twice on slot n's accessor: {op 0, lr bits +1.0 / -1.0}
  (2 words), then {op 2} (1 word), the context {0, accessor}; then out through ue_out with r1, r27 - r31 as they came
  in (r27 / r28 are free there, so only r1 / r29 - r31); a write of 0, 9, -9, a slot past the table's count, a slot not
  live (byte +0x1E 3), an empty accessor: no call, out through ue_out; a read: ue_zero, no call; another index (0x3CD,
  0x3CF, 0x3D0 Line_Test's): the next handler, no call, registers untouched;
- the Platinum weapon kind (0x1A9): its descriptor is Mario's fireball's (weapon kind 0) but +8 (its motion info),
  +0x18 (the static getter), +0x1C (its kind), +0x24 (0: no second getter; both its callers, 0x02BCC50C / 0x02BCC534,
  test it for 0 first); the static getter called with customs 0 - 5, 8, 9, 29, 33 gives {entries + (c < 4 ? c : c & 3)
  x 0x2C, 0x2C, 1} and its entries are Mario's vl fireball rows (tools/extra_kinds.json "params", read by no vl slot:
  Mario needn't be in the match); its tables' owner / name / folder: gigamac / platinum / platinum; Giga Mac's (0x49)
  article list: Little Mac's four (0x7E - 0x81) then {0x1A9, max 1, Mario's fireball row's spawn callback}, his
  descriptor +8 pointing at it; the static getter reads nothing (no load in its words);
- every word the step changed is in the regions 'weapon_data' (0x04BFD000 - 0x04BFE800) or 'gigamac_dspec', or one of
  the appended kind's table entries / Giga Mac's descriptor word / hvv_zero.
Exit 1 on a failure.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_dspec_cave as C  # noqa: E402
import kind_expand as K  # noqa: E402
import line_test_cave as LT  # noqa: E402
import weapon_expand as W  # noqa: E402
from kind_expand_test import Emu, REGS, RET, STACK  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_MSR  # noqa: E402

FAILS = []
KIND, GIGAMAC = 0x1A9, 0x49
FIREBALL = 0


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    return ok


class Run(Emu):
    def __init__(self, path, s):
        super().__init__(path)
        self.calls = []
        self.out = None
        self.s = s
        self.gf_var = C.build(s)[1]['gf_var']
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)     # FP on
        self.stub(C.POSTURE_W, self.posture)
        for name in ('ue_out', 'ue_zero', 'hvv_next'):
            self.stub(s[name], (lambda n: lambda e: e.leave(n))(name))

    def posture(self, e):
        ctx, args = self.r(3), self.r(4)
        arr, n = self.w(args), self.w(args + 4)
        self.calls.append((self.w(ctx), self.w(ctx + 4), n) + tuple(self.w(arr + 4 * i) for i in range(n)))
        return 0

    def leave(self, name):
        self.out = name

    def table(self, n, live=(), accs=None):
        """[[FIGHTERS]]: n entries, accessors 0xACC00000 + slot (accs overrides), live where slot in live"""
        tab = self.alloc(0x20, b'\0')
        ents = self.alloc(C.FIGHTER_ENTRY * max(n, 1), b'\0')
        self.setw(tab, ents)
        self.setw(tab + 8, n)
        for i in range(n):
            e = ents + C.FIGHTER_ENTRY * i
            self.setw(e + 0xC, (accs or {}).get(i, 0xACC00000 + i))
            self.mu.mem_write(e + 0x1E, bytes([4 if i in live else 3]))
        holder = self.alloc(4)
        self.setw(holder, tab)
        self.setw(C.FIGHTERS, holder)

    def var(self, index, write, value=0.0):
        """gf_var with a fake user_entry frame; (out, calls, r1 / r29 - r31 kept)"""
        self.calls = []
        self.out = None
        sp = STACK + 0xF0000
        frame = sp - 0x100
        self.mu.mem_write(frame, b'\0' * 0x40)
        self.mu.mem_write(frame + 0x18, struct.pack('>f', value))
        regs = {29: 1 if write else 0, 30: index, 31: 0x5EED0031}
        for k, v in regs.items():
            self.mu.reg_write(REGS[k], v)
        self.mu.reg_write(UC_PPC_REG_1, frame)
        self.mu.reg_write(UC_PPC_REG_LR, RET)
        self.mu.emu_start(self.gf_var, RET, count=20000)
        kept = self.mu.reg_read(UC_PPC_REG_1) == frame and all(self.r(k) == v for k, v in regs.items())
        return self.out, self.calls, kept


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def test_face(path, before):
    b = K.Image(before)
    p = K.Image(path)
    s = LT.find(b.w)
    ps = LT.find(p.w)
    words, labels = C.build(s)
    check('hvv_zero (0x%08X) branches to gf_var (0x%08X)' % (s['hvv_zero'], labels['gf_var']), ps['hvv_next'],
          labels['gf_var'])
    nxt = labels['gf_next']
    x = p.w(nxt)
    check('gf_var\'s fall-through goes where hvv_zero went (0x%08X)' % s['hvv_next'],
          (nxt + (x & 0x3FFFFFC) - (0x4000000 if x & 0x2000000 else 0)) & 0xFFFFFFFF, s['hvv_next'])
    check('the cave\'s words are the builder\'s', [p.w(C.CODE_AT + 4 * i) for i in range(len(words))], words)
    e = Run(path, s)
    e.table(4, live=(0, 1, 3), accs={3: 0})
    for n in (1, -1, 2, -2):
        acc = 0xACC00000 + abs(n) - 1
        lr = fbits(1.0 if n > 0 else -1.0)
        out, calls, kept = e.var(C.VAR, True, float(n))
        check('SLOT_FACE = %+d: PostureModule(0, %+.0f) then (2) on slot %d\'s accessor; out through ue_out; r1 / r29 - '
              'r31 kept' % (n, 1 if n > 0 else -1, abs(n)), (out, calls, kept),
              ('ue_out', [(0, acc, 2, 0, lr), (0, acc, 1, 2)], True))
    for n, why in ((0, '0'), (9, 'past slot 8'), (-9, 'past slot 8'), (5, 'past the table\'s 4'), (3, 'not live'),
                   (-4, 'no accessor')):
        out, calls, kept = e.var(C.VAR, True, float(n))
        check('SLOT_FACE = %+d (%s): no call, out through ue_out' % (n, why), (out, calls, kept), ('ue_out', [], True))
    out, calls, kept = e.var(C.VAR, False)
    check('SLOT_FACE read: ue_zero (0), no call', (out, calls, kept), ('ue_zero', [], True))
    for idx in (0x3CD, 0x3CF, 0x3D0, 0x3E9):
        out, calls, kept = e.var(idx, True, 2.0)
        check('index 0x%X: the next handler, no call, registers kept' % idx, (out, calls, kept), ('hvv_next', [], True))


APPEND_AT, APPEND_LIMIT = 0x04BFE260, 0x04BFE800      # gigamac_exe_build.py step 10's space (weapon_data's rest)


def append_build(before):
    """weapon_expand_append.build on BEFORE, as step 10 runs it: (B, info) (its words and the tables it found)"""
    import tempfile
    import weapon_expand_append as A
    spec = json.load(open(K.SPEC))
    old = dict(spec, kinds=[dict(r) for r in spec['kinds']])
    for r in old['kinds']:
        if r['name'] == 'gigamac':
            r.pop('weapons', None)
    fd, old_path = tempfile.mkstemp(suffix='.json')
    os.close(fd)
    json.dump(old, open(old_path, 'w'))
    try:
        B, info, _new = A.build(before, old_path, K.SPEC, (APPEND_AT, APPEND_LIMIT))
    finally:
        os.remove(old_path)
    return B, info


def case_target(img, c):
    """a descriptor case (lis r3, hi / addi r3, r3, lo / blr): its descriptor"""
    return (((img.w(c) & 0xFFFF) << 16) + K.sx16(img.w(c + 4))) & 0xFFFFFFFF


def test_weapon(path, before, B, info):
    import weapon_expand_append as A
    b = K.Image(before)
    p = K.Image(path)
    spec = json.load(open(K.SPEC))
    rec = [r for r in spec['kinds'] if r['name'] == 'gigamac'][0]
    art = rec['weapons']['platinum']
    check('extra_kinds.json: platinum is 0x%X, Mario\'s fireball, max 1' % KIND,
          (K.num(art['kind']), art['base'], art['max']), (KIND, 'mario/fireball', 1))
    params = [K.num(x) for x in art['params']]
    check('its params: 4 entries of 11 words (Mario\'s vl group 14)', len(params), 44)
    W.parse_switch = A.parse_patched_switch     # the descriptor getter as weapon_expand.py patched it
    d0 = W.descriptor_of(b, FIREBALL)
    d1 = case_target(p, p.w(info['dt'] + 4 * (KIND - W.OLD_N)))
    size = 0x68
    diff = [o for o in range(0, size, 4) if b.w(d0 + o) != p.w(d1 + o)]
    check('descriptor 0x%08X = the fireball\'s (0x%08X) but +8, +0x18, +0x1C, +0x24' % (d1, d0), diff,
          [8, 0x18, 0x1C, 0x24])
    check('descriptor +0x1C = its kind, +0x24 = 0', (p.w(d1 + 0x1C), p.w(d1 + 0x24)), (KIND, 0))
    check('base kind table: 0x%X -> 0 (the fireball\'s cases)' % KIND, p.w(info['bt'] + 4 * (KIND - W.OLD_N)),
          FIREBALL)
    g = p.w(d1 + 0x18)
    lo, hi = 0x04BFD000, 0x04BFE800
    check('the static getter (0x%08X) is in the weapon data region' % g, lo <= g < hi, True)
    gw = []
    a = g
    while True:
        x = p.w(a)
        gw.append(x)
        if x == 0x4E800020 or len(gw) > 32:
            break
        a += 4
    check('the static getter loads nothing (no lwz / lbz / lhz / lfs ...)',
          [hex(x) for x in gw if 32 <= x >> 26 <= 35 or 40 <= x >> 26 <= 43 or 48 <= x >> 26 <= 51], [])
    e = Run(path, LT.find(b.w))
    got = []
    for c in (0, 1, 2, 3, 4, 5, 8, 9, 29, 33):
        out = e.alloc(0x20, b'\0')
        e.call(g, out, c)
        got.append((e.w(out), e.w(out + 4), e.mu.mem_read(out + 8, 1)[0]))
    data = got[0][0]
    check('getter: {entries + (c < 4 ? c : c & 3) x 0x2C, 0x2C, 1} for customs 0-5, 8, 9, 29, 33', got,
          [(data + (c if c < 4 else c & 3) * 0x2C, 0x2C, 1) for c in (0, 1, 2, 3, 4, 5, 8, 9, 29, 33)])
    check('the entries (0x%08X) are in the weapon data region' % data, lo <= data and data + 0xB0 <= hi, True)
    if lo <= data < hi:
        check('its entries are the spec\'s params (Mario\'s fireball rows)', [p.w(data + 4 * i) for i in range(44)],
              params)
    out = [p.cstr(p.w(info['tables'][t] + 4 * KIND)) for t in ('owner', 'name', 'folder')]
    check('tables: owner / name / folder of 0x%X' % KIND, out, ['gigamac', 'platinum', 'platinum'])
    fd = new_fighter_desc(p, GIGAMAC)
    alist = p.w(fd + 8)
    ents, cnt = p.w(alist), p.w(alist + 4)
    rows = [[p.w(ents + 16 * i + 4 * j) for j in range(4)] for i in range(cnt)]
    bl = b.w(new_fighter_desc(b, GIGAMAC) + 8)
    brows = [[b.w(b.w(bl) + 16 * i + 4 * j) for j in range(4)] for i in range(b.w(bl + 4))]
    mario_list = b.w(W.fighter_descriptor(b, {'desc_from': 'mario'}) + 8)
    mrows = [[b.w(b.w(mario_list) + 16 * i + 4 * j) for j in range(4)] for i in range(b.w(mario_list + 4))]
    fb = [r for r in mrows if r[0] & 0x3FFFFFFF == FIREBALL][0]
    check('Giga Mac\'s article list: Little Mac\'s %s, then {0x1A9, 1, the fireball row\'s callback 0x%08X}' %
          ([hex(r[0]) for r in brows], fb[2]), rows, brows + [[(fb[0] & 0xC0000000) | KIND, 1] + fb[2:]])
    check('his descriptor +8 points at it (0x%08X), in the weapon data region' % alist, lo <= alist < hi, True)
    check('article index 4 is the stand (gigamac.c ArticleModule(0x2710, 4))', [r[0] & 0x3FFFFFFF for r in rows][4:],
          [KIND])


def new_fighter_desc(img, kind):
    for a in range(K.CAVE, W.CAVE, 8):
        if img.w(a) == kind and K.CAVE <= img.w(a + 4) < W.CAVE:
            return a
    raise AssertionError('no descriptor of 0x%X' % kind)


def test_words(path, before, B):
    """every word step 10 changed: weapon_expand_append's and the cave's, nothing else"""
    b = K.Image(before)
    p = K.Image(path)
    raw = getattr(K.Image, '_raw_w', K.Image.w)    # (append_build's kind_expand_incremental view: the file's words)
    b.w = lambda a: raw(b, a)
    want = dict(B.words)
    want.update({a: n for a, (_o, n) in C.words(b.w).items()})
    import gigamac_guard_hold_cave as GH
    if GH.patched(p.w):     # v24: PATCHED is the final cross_f.rpx, with step 10c's words too
        want.update({a: n for a, (_o, n) in GH.patches().items()})
    changed = {}
    for a in range(0x02000000, C.LIMIT, 4):
        try:
            x = p.w(a)
        except KeyError:
            continue
        try:
            o = b.w(a)
        except KeyError:
            o = 0
        if x != o:
            changed[a] = x
    extra = sorted(a for a in changed if want.get(a) != changed[a])
    missing = sorted(a for a, x in want.items() if changed.get(a, b.w(a) if a < C.CAVE else 0) != x)
    check('%d words changed in the text: exactly weapon_expand_append\'s (%d) and the cave\'s' % (len(changed),
          len(B.words)), (['0x%08X' % a for a in extra[:8]], ['0x%08X' % a for a in missing[:8]]), ([], []))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    path, before = sys.argv[1:]
    test_face(path, before)
    B, info = append_build(before)
    test_weapon(path, before, B, info)
    test_words(path, before, B)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
