#!/usr/bin/env python3
"""Highway Star's magenta glow (fighters/yuya/README.md "Highway Star's magenta glow"): Luma's native twinkle state
machine run in unicorn, driven by Highway Star's effect scripts.

  python3 -I tools/yuya_twinkle_test.py RPX OLD_TICO_EFFECT.bin NEW_TICO_EFFECT.bin TICO_MTABLE [VANILLA_RPX ...]

RPX: the executable (the release's 0x031E5C80 / 0x031E5EA0 must be vanilla's: compared with each VANILLA_RPX).
OLD: an effect.bin with Luma's ON_FLAG(0x20000011) pairs (the installed one before tools/yuya_hs_twinkle.py);
NEW: after it.

Checks:
  T1  the code: the per-frame function (Luma's vtable +0x7C 0x031E5EA0) tests the flag's bit (0x20000, flag 0x11) and
      calls the machine 0x031E5C80 (mode 0, the status); the machine ends with off_flag(0x20000011); the effect table
      0x1018334C (1 TwinkleFree 0x3270016, 2 TwinkleAttack 0x3270003, 3 Warp 0x3270015) and the status table
      0x101830B8; the same words in every RPX given
  T2  the machine in unicorn: from state 1 a flag gives the status's state (2 for a status whose byte is 2 or 4: kills
      the old effect, asks 0x3270003 on joint 0x7D2), the next flag gives 1 (kills it, asks 0x3270016): a toggle
  T3  OLD: every move's script run whole leaves TwinkleAttack as it found it; cut between its two flags (a landing, a
      chain, a hit ending the script, the Stand off) the TwinkleAttack stays alive after the move, and the next cut
      move turns it off: the reported "magenta until hitting again"; a 0x5A-style single flag flips it for good
  T4  NEW: no script sets the flag, the machine never runs, nothing is asked whatever is cut
  T5  port_check W19 article-native-twinkle (OLD with tico.c's kills taken out: ERROR; with them: WARN; NEW: none) and
      W20 article-cut-hitboxes (tico.c with its yy_cut calls taken out: ERROR naming yy_follow / yy_fp_follow; as is:
      none)
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
from kind_expand_test import Emu  # noqa: E402
import kind_expand_test as KT  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_MSR  # noqa: E402

MACHINE, PER_FRAME = 0x031E5C80, 0x031E5EA0
EFFECTS, STATUS_TAB = 0x1018334C, 0x101830B8
FLAG, ON = 0x20000011, acmd.BY_NAME['on_flag']
FREE, ATTACK, WARP = 0x3270016, 0x3270003, 0x3270015
IS_EXIST = 0x032FF8DC


def check(what, cond, info=''):
    """kind_expand_test.check on a condition, with what was seen when it fails"""
    if not KT.check(what, bool(cond), True) and info:
        print('      ' + info)


class Luma:
    """one Luma (the weapon object) with the modules the machine reaches mocked"""

    def __init__(self, rpx):
        e = self.e = Emu(rpx)
        self.flags = set()
        self.live = {}                         # handle -> effect id
        self.asked = []                        # (id, joint)
        self.next_h = 0x100
        z = b'\0'
        self.w = e.alloc(0x1C00, z)
        self.t = e.alloc(0x100, z)
        wm, em, q, x = (e.alloc(0x10, z) for _ in range(4))
        for obj, slots in ((wm, {0x84: self.get_ptr, 0xE4: self.is_flag, 0xFC: self.off_flag}),
                           (em, {0xBC: self.kill, 0x64: self.req, 0x164: lambda e_: 0}),
                           (q, {0xDC: lambda e_: 1})):
            vt = e.alloc(0x200, z)
            e.setw(obj, vt)
            for off, fn in slots.items():
                stub = e.alloc(8, z)
                e.setw(vt + off, stub)
                e.stub(stub, fn)
        e.stub(IS_EXIST, lambda e_: 0)
        e.setw(self.w + 0x1A90, wm)
        e.setw(self.w + 0xA0, em)
        e.setw(self.w + 0xA8, q)
        e.setw(self.w + 0x1AA4, x)
        e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)   # MSR[FP]: the request's lfs
        self.state = 1

    @property
    def state(self):
        return bytes(self.e.mu.mem_read(self.t + 0x9C, 1))[0]

    @state.setter
    def state(self, v):
        self.e.mu.mem_write(self.t + 0x9C, bytes([v]))

    def get_ptr(self, e):
        return self.t

    def is_flag(self, e):
        return int(e.r(4) in self.flags)

    def off_flag(self, e):
        self.flags.discard(e.r(4))

    def kill(self, e):
        self.live.pop(e.r(4), None)

    def req(self, e):
        self.next_h += 1
        self.live[self.next_h] = e.r(4)
        self.asked.append((e.r(4), e.r(5)))
        return self.next_h

    def frame(self, status, sets_flag=False):
        """one frame: the script's ON_FLAG, then the per-frame function's gate (flag 0x11 on) and the machine"""
        if sets_flag:
            self.flags.add(FLAG)
        if FLAG in self.flags:
            self.e.call(MACHINE, 0, self.w, 0, status)

    def attack_on(self):
        return ATTACK in self.live.values()


def flag_frames(path, mtable):
    """{motion index: [frames of ON_FLAG(0x20000011)]} of an effect.bin"""
    f = acmd.ACMDFile.load(path)
    mt = open(mtable, 'rb').read()
    order = [struct.unpack_from('>I', mt, 4 * i)[0] for i in range(len(mt) // 4)]
    idx = {h: i for i, h in enumerate(order)}
    out = {}
    for h, cmds in f.scripts.items():
        fr, got = 0, []
        for c in cmds:
            if c.name == 'FRAME':
                fr = int(c.params[0])
            elif c.name == 'WAIT':
                fr += int(c.params[0])
            elif c.ident == ON and c.params and c.params[0] == FLAG:
                got.append(fr)
        if got:
            out[idx.get(h, h)] = got
    return out


def play(L, status, flags, cut=None, length=None, after=30):
    """a move: its frames up to `cut` (or its end), then `after` frames of a motion with no flag"""
    end = cut if cut is not None else (length or (max(flags) + 5))
    for fr in range(end + 1):
        L.frame(status, fr in flags)
    for _ in range(after):
        L.frame(status)


def main():
    a = sys.argv[1:]
    if len(a) < 4:
        sys.exit(__doc__)
    rpx, old, new, mtable = a[:4]
    others = a[4:]
    # T1: the code and its tables
    L = Luma(rpx)
    w = L.e.w
    check('T1 the per-frame function tests flag 0x11\'s bit (rlwinm. r9, r0, 0, 14, 14 at 0x031E6254) and calls the '
          'machine (bl 0x031E5C80 at 0x031E6270, mode 0 in r5)',
          (w(0x031E6254), KT.decode(w(0x031E6270), 0x031E6270), w(0x031E626C)) ==
          (0x5409039D, 'bl 0x31e5c80', 0x38A00000), '%08X %s %08X' % (w(0x031E6254), KT.decode(w(0x031E6270),
                                                                                         0x031E6270), w(0x031E626C)))
    check('T1 the machine clears the flag at its end (off_flag vt +0xFC, 0x20000011)',
          [KT.decode(w(a), a) for a in (0x031E5E74, 0x031E5E78, 0x031E5E80)] ==
          ['lwz r8, 0xfc(r7)', 'lis r4, 0x2000', 'addi r4, r4, 0x11'])
    eff = [w(EFFECTS + 4 * i) for i in range(4)]
    check('T1 the twinkle effects by state: none, TwinkleFree, TwinkleAttack, Warp (Rosalina\'s bank 0x327)',
          eff == [0, FREE, ATTACK, WARP], str([hex(x) for x in eff]))
    tab = [bytes(L.e.mu.mem_read(STATUS_TAB + 12 * s, 1))[0] for s in range(0x32)]
    check('T1 the status table: 0x32 statuses, only 1 / 2 / 4 none; most 4 (attack, or warp with flag 0x20000004)',
          [s for s in range(0x32) if tab[s] == 0] == [1, 2, 4] and tab.count(4) >= 20, str(tab))
    for o in others:
        Lo = Luma(o)
        span = [Lo.e.w(x) for x in range(MACHINE, 0x031E6294, 4)]
        mine = [w(x) for x in range(MACHINE, 0x031E6294, 4)]
        words = list(range(EFFECTS, EFFECTS + 16, 4)) + list(range(STATUS_TAB, STATUS_TAB + 0x258, 4))
        tabs, tabm = [Lo.e.w(x) for x in words], [w(x) for x in words]
        check('T1 %s: the machine, the per-frame function\'s twinkle part and the tables as in %s'
              % (os.path.basename(o), os.path.basename(rpx)), span == mine and tabs == tabm)
    # T2: the toggle
    st = next(s for s in range(0x32) if tab[s] == 4)
    L = Luma(rpx)
    L.frame(st, True)
    s1 = (L.state, list(L.live.values()), L.asked[-1:])
    L.frame(st, True)
    s2 = (L.state, list(L.live.values()), L.asked[-1:])
    L.frame(st)
    check('T2 from TwinkleFree (state 1) a flag gives TwinkleAttack on joint 0x7D2 (state 2)',
          s1 == (2, [ATTACK], [(ATTACK, 0x7D2)]), str(s1))
    check('T2 the next flag gives TwinkleFree back (the attack one killed): a toggle; no flag, no call',
          s2 == (1, [FREE], [(FREE, 0x7D2)]) and len(L.asked) == 2, str(s2))
    # T3: OLD scripts, whole and cut
    ff = flag_frames(old, mtable)
    pairs = {m: f for m, f in ff.items() if len(f) == 2}
    whole, cut, back = [], [], []
    for m, f in sorted(pairs.items()):
        L = Luma(rpx)
        play(L, st, f)
        whole.append((m, L.attack_on(), L.state))
        L = Luma(rpx)
        play(L, st, f, cut=(f[0] + f[1]) // 2)
        cut.append((m, L.attack_on()))
        play(L, st, f, cut=(f[0] + f[1]) // 2)       # the next move cut too: off again
        back.append((m, L.attack_on()))
    check('T3 OLD: %d paired moves (motions %s) run whole: no TwinkleAttack after, state 1 again'
          % (len(whole), ', '.join('0x%X' % m for m, _, _ in whole)),
          all(not on and s == 1 for _, on, s in whole) and len(whole) >= 8, str(whole))
    check('T3 OLD: each cut between its flags: TwinkleAttack (the magenta flare) still alive 30 frames after the move '
          '(this is the bug)', all(on for _, on in cut), str(cut))
    check('T3 OLD: the next move cut the same way: off again ("until hitting them again")',
          all(not on for _, on in back), str(back))
    odd = sorted(m for m, f in ff.items() if len(f) % 2)
    flips = []
    for m in odd:
        L = Luma(rpx)
        play(L, st, ff[m])
        flips.append((m, L.state, L.attack_on()))
    check('T3 OLD: scripts with an odd count of flags (%s) each flip it for good when played whole'
          % ', '.join('0x%X' % m for m in odd), all(s_ == 2 and on for _, s_, on in flips), str(flips))
    # T4: NEW
    fn = flag_frames(new, mtable)
    L = Luma(rpx)
    for m, f in sorted(pairs.items()):
        play(L, st, fn.get(m, []), cut=(f[0] + f[1]) // 2)
        play(L, st, fn.get(m, []), length=f[1] + 5)
    check('T4 NEW: no script sets the flag (%d left)' % sum(len(v) for v in fn.values()), not fn)
    check('T4 NEW: every move whole and cut: the machine never asks an effect, no TwinkleAttack',
          not L.asked and not L.attack_on(), str(L.asked[:4]))
    # T5: port_check W19 / W20 on these files and tico.c (as is, and with the fixes taken out)
    import port_check as PC
    tico_c = open(os.path.join(os.path.dirname(HERE), 'fighters', 'yuya', 'weapons', 'tico.c')).read()

    class Inst:
        def __init__(self, eff):
            self.eff = eff

        def get(self, rel):
            return open(self.eff, 'rb').read() if rel.endswith('weapon/tico/effect.bin') else None

    def run(fn, eff, text, *extra):
        rep = PC.Report()
        fn(Inst(eff), 'yuya', *extra, rep, {'tico': text})
        return [(sev, code, msg) for sev, code, msg in rep.items]
    no_kill = tico_c.replace('    yy_twinkle_off();\n', '').replace('void yy_twinkle_off()', 'void yy_twinkle_x()')
    no_kill = '\n'.join(x for x in no_kill.split('\n') if 'EffectModule(0x2723, 0x327' not in x)
    w19 = [[r[0] for r in run(PC.check_article_native_twinkle, e, t, {})]
           for e, t in ((old, no_kill), (old, tico_c), (new, tico_c), (new, no_kill))]
    check('T5 port_check W19: OLD without the kills ERROR, with them WARN; NEW none either way',
          w19 == [['ERROR'], ['WARN'], [], []], str(w19))
    check('T5 port_check W19: none for a port whose base effects aren\'t loaded ("effects_base": false)',
          not run(PC.check_article_native_twinkle, old, no_kill, {'effects_base': False}))
    no_cut = tico_c.replace('AttackModule(0x2719);\n}\n\nvoid yy_frame', '}\n\nvoid yy_frame')
    no_cut = '\n'.join(x for x in no_cut.split('\n') if not x.strip().startswith('yy_cut('))
    w20 = [run(PC.check_article_cut_hitboxes, new, t) for t in (no_cut, tico_c)]
    check('T5 port_check W20: tico.c without yy_cut ERROR (yy_follow, yy_fp_follow); as is none',
          [[r[0] for r in w] for w in w20] == [['ERROR'], []] and 'yy_follow, yy_fp_follow' in w20[0][0][2],
          str([[r[:2] + (r[2][:120],) for r in w] for w in w20]))
    no_restart = '\n'.join(x for x in tico_c.split('\n') if 'restart' not in x)
    w21 = [run(PC.check_article_same_motion_restart, new, t) for t in (no_restart, tico_c)]
    check('T5 port_check W21 (1219p): tico.c without its restart (an IASA into the same move) WARN (yy_follow, '
          'yy_fp_follow); as is none', [[r[0] for r in w] for w in w21] == [['WARN'], []] and
          'yy_follow, yy_fp_follow' in w21[0][0][2], str([[r[:2] + (r[2][:120],) for r in w] for w in w21]))
    print('%d failed' % KT.fails)
    sys.exit(1 if KT.fails else 0)


if __name__ == '__main__':
    main()
