#!/usr/bin/env python3
"""Mewtwo's executable cave (tools/mewtwo_cave.py, tools/mewtwo_cave.c) run in unicorn over the patched executable.

  python3 tools/mewtwo_cave_test.py MASTER.rpx [PATCHED.rpx]

MASTER: the executable it is built over (exe_v46z_gkb21_cem16, or one a builder already laid this cave over:
tools/cementoss_cave.py's or tools/gekkouga_clone_cave.py's output, seen without it); PATCHED: tools/rpx_patch.py's
output with mewtwo_cave.py's args, or a builder's output that carries the cave (made in a temporary directory when not
given). tools/mewtwo_chain_test.py tests the builders' chain (orders, re-runs, byte for byte).
- the words: the panel update word is mw_panel_hook, the header holds the update it replaced (the master's), the shadow
  ball's max count is 12 (its entry's kind 0x166 before it); a rebuild over the patched one gives the same args;
  --undo gives the master's two words back.
- the hook on a fake damage panel (the game's flx calls and the chained update stubbed): the chained update runs first,
  with the hook's arguments, its result returned; then a Mewtwo slot's `mwclock_mc` shown, its `mwnum_mc` sent to frame
  1 + stacks (stopped: +0x9C = 1), 9+ past 9 (frame 11), 0 at -1; the stacks read through his WorkModule's get_int
  (vtable +0x84) with 0x210000DB; alpha 100 x the panel's fade, 55 % of it at 0 stacks; every frame again. Never
  touched: another fighter's slot, a slot whose kind byte says Mewtwo but whose fighter isn't one, a slot in state 2,
  a Mewtwo panel without the clip. Exits 1 on a failure.
"""
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import kind_expand_test as KT  # noqa: E402
import exe_layout as R  # noqa: E402
import mewtwo_cave as M  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_MSR  # noqa: E402

FAILS = []


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAILS.append(what)


def patched(master, out):
    words, _info = M.build(K.Image(master))
    a = M.args(words)
    subprocess.run([sys.executable, os.path.join(HERE, 'rpx_patch.py'), master, out] + a, check=True,
                   capture_output=True)
    return a


def panel_checks(e, syms, master_prev):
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
    e.stub(0x032CDF80, lambda e_: calls.append(('colour', e_.r(3), tuple(e_.mu.mem_read(e_.r(4), 12)))))
    e.setw(0x102FCAA4, e.alloc(0x40, b'\0'))

    def prev(e_):
        calls.append(('prev', e_.r(3), e_.r(4), e_.r(5), e_.r(6)))
        return 0x1234
    e.stub(master_prev, prev)
    stacks = {}
    reads = []
    get_int = e.alloc(0x10, b'\0')

    def gi(e_):
        reads.append((e_.r(3), e_.r(4)))
        return stacks.get(e_.r(3), 0)
    e.stub(get_int, gi)
    clip = lambda: e.alloc(0x100, b'\0')                  # noqa: E731
    panel = e.alloc(0xC0 + 0x30C0 * 8, b'\0')
    fm = e.alloc(0x100, b'\0')
    e.setw(0x102F7024, fm)
    e.setw(fm + 0x18, 6)
    named = {}
    # slot 0 Mewtwo, 1 Mario, 2 the kind byte Mewtwo's but the fighter Kirby, 3 Mewtwo in state 2, 4 Mewtwo with no
    # clip in his panel
    for i, (kind, obj_kind, state, has_clip) in enumerate(((0x33, 0x33, 0, True), (0x01, 0x01, 0, True),
                                                           (0x33, 0x05, 0, True), (0x33, 0x33, 2, True),
                                                           (0x33, 0x33, 0, False))):
        slot = panel + 0xC0 + 0x30C0 * i
        e.mu.mem_write(slot, struct.pack('>h', i))
        e.mu.mem_write(slot + 8, struct.pack('>h', state))
        e.mu.mem_write(slot + 0xA, bytes([kind]))
        e.mu.mem_write(slot + 0x250, struct.pack('>f', 1.0))
        root = clip()
        e.setw(slot + 0x5C, root)
        fe = e.alloc(0x2000, b'\0')
        e.setw(fm + 0x24 + 4 * i, fe)
        e.setw(fe + 0xDB4, 1)
        obj = e.alloc(0x40, b'\0')
        e.setw(fe + 0xDC0, obj)
        e.setw(obj + 4, obj_kind)
        acc = e.alloc(0x40, b'\0')
        e.setw(obj + 0xC, acc)
        wm = e.alloc(0x40, b'\0')
        vt = e.alloc(0x200, b'\0')
        e.setw(wm, vt)
        e.setw(vt + 0x84, get_int)
        e.setw(acc + 0x28, wm)
        named[(i, 'wm')] = wm
        named[(i, 'slot')] = slot
        if has_clip:
            ck, num = clip(), clip()
            children[(root, 'mwclock_mc')] = ck
            children[(ck, 'mwnum_mc')] = num
            named[(i, 'clock')], named[(i, 'num')] = ck, num
    wm0, slot0, ck0, num0 = named[(0, 'wm')], named[(0, 'slot')], named[(0, 'clock')], named[(0, 'num')]
    hook = e.w(M.PANEL_VT)
    mine = {ck0, num0}

    def frame(n, fade=1.0):
        stacks[wm0] = n & 0xFFFFFFFF
        e.mu.mem_write(slot0 + 0x250, struct.pack('>f', fade))
        e.setw(num0 + 0x9C, 0)
        del calls[:]
        del reads[:]
        r = e.call(hook, panel, 0x22, 0x33, 0x44, count=2000000)
        gotos = [c[2] for c in calls if c[0] == 'goto' and c[1] == num0]
        alpha = [c[2][0] for c in calls if c[0] == 'colour' and c[1] == ck0]
        return r, gotos, alpha

    r, gotos, alpha = frame(3)
    check('hook: the chained update first, with the hook\'s arguments', calls[0], ('prev', panel, 0x22, 0x33, 0x44))
    check('hook: the chained update\'s result returned', r, 0x1234)
    check('hook: mwclock_mc shown on the Mewtwo slot', ('visible', ck0, 1) in calls, True)
    check('hook: the stacks read from his WorkModule (get_int, 0x210000DB), his slot only', reads,
          [(wm0, 0x210000DB)])
    check('hook: 3 stacks -> mwnum_mc frame 4, stopped', (gotos, e.mu.mem_read(num0 + 0x9C, 2) == b'\0\1'), ([4], True))
    check('hook: alpha 100 (fade 1, stacks)', alpha, [100])
    check('hook: the colour transform otherwise neutral', [c[2][1:] for c in calls if c[0] == 'colour'],
          [(100, 100, 100) + (0,) * 8])
    others = [c for c in calls if c[0] != 'prev' and c[1] not in mine]
    check('hook: the other slots untouched (another fighter, a non-Mewtwo object, state 2, no clip)', others, [])
    for n, want in ((0, 1), (1, 2), (6, 7), (9, 10), (10, 11), (25, 11), (-1, 1)):
        check('hook: %d stacks -> frame %d' % (n, want), frame(n)[1], [want])
    check('hook: 0 stacks dimmed (55)', frame(0)[2], [55])
    check('hook: the panel faded to 0.2 -> alpha 20', frame(4, 0.2)[2], [20])
    check('hook: faded 0.2 at 0 stacks -> 11', frame(0, 0.2)[2], [11])
    check('hook: a fade that is no number -> shown', frame(2, float('nan'))[2], [100])
    check('hook: the next frame sends it again', (frame(5)[1], frame(5)[1]), ([6], [6]))
    check('cave helpers: mw_digit_frame(7)', e.call(syms['mw_digit_frame'], 7), 8)


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    master = sys.argv[1]
    mimg = K.Image(master)
    master_prev = M.without(mimg).w(M.PANEL_VT)      # the update under this cave's hook
    with tempfile.TemporaryDirectory() as td:
        out = sys.argv[2] if len(sys.argv) == 3 else os.path.join(td, 'cross_f.rpx')
        a = patched(master, os.path.join(td, 'check.rpx'))
        if len(sys.argv) == 2:
            os.rename(os.path.join(td, 'check.rpx'), out)
        img = K.Image(out)
        words, info = M.build(img)
        syms = info['syms']
        check('words: the panel update is mw_panel_hook', img.w(M.PANEL_VT), syms['mw_panel_hook'])
        check('words: the header holds the master\'s update (cem16: cem_panel_hook)', (img.w(M.CAVE), img.w(M.HEAD_PREV)),
              (M.MAGIC, master_prev))
        chain = [n for n, _a in R.panel_chain(img)]
        check('words: the panel chain has this hook once, outermost', (chain.count('mewtwo'), chain[0], chain[-1]),
              (1, 'mewtwo', 'game'))
        check('words: the shadow ball entry {0x166, 12}', (img.w(M.SB_COUNT - 4), img.w(M.SB_COUNT)), (0x166, 12))
        check('words: rebuilt over itself, the same args', M.args(words), a)
        check('words: --undo puts the master\'s back', M.undo_args(img),
              ['0x%08X=0x%08X' % (M.PANEL_VT, master_prev), '0x%08X=0x%08X' % (M.SB_COUNT, 8)])
        e = KT.Emu(out)
        e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)     # the FPU on
        panel_checks(e, syms, master_prev)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
