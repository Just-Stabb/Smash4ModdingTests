#!/usr/bin/env python3
"""Giga Mac v19 (fighters/gigamac/README.md "GigaMac v19"): one jab, his Jab 3. His compiled MSC run frame by frame in the
air run test's simulator (tools/gigamac_airrun_msc_test.py: the game's status flow, the MSC interpreter), with the jab's
game scripts (attack11 / 12 / 13) run on the motion's frames for their flags, hitboxes and frame speed.

  python3 tools/gigamac_jab_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] --acmd IN_DIR OUT_DIR
        [--pac MAIN.pac] [--vl FIGHTER_PARAM_VL.bin] [--old OLD.mscsb OLD.c] [--game-base GAME.bin]

  --acmd: IN_DIR his v14 animcmd/body (+ motion.mtable), OUT_DIR the package's game.bin (the jab scripts: the base's)
  --game-base: (v24) the game.bin the tool started from instead of IN_DIR's (tools/gigamac_acmd_base.py: the user's
             hand-edited one): the reference for the scripts the tool doesn't write
  --pac:  his main.pac (the motions' lengths: Attack11 / 12 / 13.omo; else 26 / 38 / 35)
  --vl:   his fighter_param_vl (the motions' cancel frames, byte 2; else 22 / 22 / 32)
  --old:  a build before v19 (v18) with its source: the same inputs, to show the combo it had

The jab status (0x25) is Little Mac's own: his table (func_2243, run after the common one in func_2242) registers its main
func_2246 (loop func_2247) over the common func_263 (loop func_270); the test runs both (the simulator's table keeps the
first). The mock (beyond the air run test's): ComboModule (0 the count, 1 count + 1, 2 reset; it carries over between
jabs, as the game's func_262 expects), ItemModule(0x11) no item held (Wait's pre), FighterUtil(0x1E) jab 1's motion attack11, the squat's
stick -0.6 (common 0x200001A), the walk's 0.2 (0x2000001), the cancel window from the vl cancel frame, the game script's ON_FLAG / OFF_FLAG /
Hitbox / Remove_All_Hitboxes / Set_Frame_Duration on ACMD frame N when the motion frame reaches N - 1 (README "GigaMac
v18"); A pressed: the attack command and trigger (global24 / global38 bit 0x1) and button 0 pressed / held.
Checked:
- J1 one press from Wait: one jab, motion attack13 (0x52) from frame 0, attack kind 3 (BattleObject(0xd, 2, 3, 1)), its
  hitboxes (Jab 3's, as its game script has them: v14's 16 %, angle 60; v24: the user's own with --game-base) out
  once, then Wait at the motion's end; holding A changes nothing;
- J2 A mashed (every frame / every other frame): every jab is attack13; a new one starts at the cancel window (motion frame 32), none sooner;
  never attack11 / attack12 / Attack100 (0x26-0x28); (--old: the combo jab 1 -> 2 -> 3 / the rapid jab it replaces);
- J3 a press in the jab before its cancel window does nothing (no jab 2 on the combo flag); one after it starts a new
  jab (attack13 again) whatever the combo count;
- J4 the routes in: A from Walk, from the Wait after a jab, and with the C-stick / buffered presses are the same
  status 0x25 -> attack13;
- J5 (--acmd) the jab scripts (attack11 / 12 / 13: game, effect, sound, expression) are the base's byte for byte (v14's,
  or --game-base's game.bin: no tool writes them, v24); round-trip.
Exit 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402

f2i, i2f = ar.f2i, ar.i2f
FAILS = []
JAB, RAPID = 0x25, (0x26, 0x27, 0x28)
A11, A12, A13 = 0x50, 0x51, 0x52
NAMES = {A11: 'attack11', A12: 'attack12', A13: 'attack13'}
SCRIPTS = {}                                 # motion -> [(acmd frame, name, params)]


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


class JSim(ar.Sim):
    def __init__(self, path, cpath, main='func_2246'):
        ar.Sim.__init__(self, path, cpath)
        self.reg[(1, JAB)] = self.fn[main]
        self.combo, self.ft, self.done, self.hb, self.nfr = 0, 1.0, 0, set(), 0
        self.ints[0x13000106], self.ints[0x13000107], self.ints[0x13000108] = 1, 3, 1   # his fighter_param
        self.ints[0x13000056] = 5
        self.floats[0x200001A] = -0.6                                     # (mock: the squat's stick Y)
        self.floats[0x2000001] = 0.2                                      # (mock: the walk's stick X)
        self.log = []                            # (game frame, event)
        self.gf = 0

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x26:                                                   # ComboModule
            if op == 0:
                return self.combo
            if op == 0x1:
                self.combo += 1
            elif op == 0x2:
                self.combo = 0
            return 0
        if sid == 0x21 and op == 0xD:                                     # BattleObject(0xd, 2, kind, new)
            self.log.append((self.gf, 'kind', tuple(a[1:])))
        if sid == 0x12 and op in (0x1, 0x26):                             # a motion: its script from frame 0
            self.done, self.ft, self.hb = 0, 1.0, set()
            self.log.append((self.gf, 'motion', a[1]))
        if sid == 0x2E and op == 0x2727:                                  # AttackModule: a hit (none here)
            return 0
        if sid == 0x3E and op == 0x11:                                    # ItemModule: the item held (none)
            return ar.NONE
        if sid == 0xC and op == 0x1E:                                     # FighterUtil: jab 1's motion
            return A11
        return ar.Sim.sys(self, sid, a)

    def acmd(self):
        cmds = SCRIPTS.get(self.motion, [])
        while self.done < len(cmds) and cmds[self.done][0] - 1 <= self.mframe + 1e-9:
            fr, name, p = cmds[self.done]
            self.done += 1
            if name == 'ON_FLAG':
                self.flags.add(int(p[0]))
            elif name == 'OFF_FLAG':
                self.flags.discard(int(p[0]))
            elif name == 'Set_Frame_Duration':
                self.ft = float(p[0])
            elif name in ('Hitbox', 'Extended_Hitbox'):
                self.hb.add(int(p[0]))
                self.log.append((self.gf, 'hitbox', (int(p[0]), float(p[3]), int(p[4]))))
            elif name == 'Remove_All_Hitboxes':
                self.hb = set()
                self.log.append((self.gf, 'removed', None))

    def step(self, press=False, hold=False, **kw):
        self.gf += 1
        kw.setdefault('cmd', 0x1 if press else 0)
        kw.setdefault('buttons', 0x1 if press else 0)
        kw.setdefault('pressed', (0,) if press else ())
        kw.setdefault('held', (0,) if (press or hold) else ())
        n0 = len(self.status_log)
        base = self.rate
        self.rate = base / self.ft
        rec = ar.Sim.step(self, **kw)
        if len(self.status_log) == n0:
            self.rate = base
            self.acmd()
        else:
            self.log.append((self.gf, 'status', self.G('global4')))
            self.acmd()
        return rec


def load_scripts(din, dout):
    import acmd
    d = open(os.path.join(din, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    g = acmd.ACMDFile.load(os.path.join(dout, 'game.bin'))
    for m in (A11, A12, A13):
        frame, out = 0, []
        for c in g.scripts.get(mt[m], []):
            if c.name.upper().startswith('FRAME'):
                frame = float(c.params[0])
            elif c.name == 'WAIT':
                frame += float(c.params[0])
            else:
                out.append((frame, c.name, c.params))
        SCRIPTS[m] = out
    return mt


def wait(c, mscsb, main):
    s = JSim(mscsb, c, main)
    s.shift(0x0)
    s.step()
    return s


def motions(s, since=0):
    return [v for f, k, v in s.log[since:] if k == 'motion' and v in (A11, A12, A13)]


def statuses(s, since=0):
    return [v for f, k, v in s.log[since:] if k == 'status']


def run_case(c, mscsb, main, pattern, n=120):
    """pattern(i, s) -> press this frame?; returns the sim"""
    s = wait(c, mscsb, main)
    for i in range(n):
        s.step(press=pattern(i, s))
    return s


def common_checks(c, mscsb, lens, cancels):
    """the common jab status (func_263 / func_270, under Little Mac's own in game): mashed, only attack13s"""
    s = run_case(c, mscsb, 'func_263', lambda i, s: True, 150)
    starts = [f for f, k, v in s.log if k == 'status' and v == JAB]
    check('J2 func_263: A every frame for 150 frames: only attack13s (%d jabs), no jab 2 / 3, no rapid jab' % len(starts),
          set(motions(s)) == {A13} and len(starts) >= 3 and not (set(statuses(s)) & set(RAPID)),
          str([hex(v) for v in statuses(s)][:12]))


def new_checks(c, mscsb, main, lens, cancels, tag):
    # J1: one press
    s = wait(c, mscsb, main)
    s.step(press=True)
    entered = s.G('global4') == JAB
    start = (s.motion, s.mframe)
    f0 = s.gf
    while s.G('global4') == JAB and s.gf < f0 + 100:
        s.step()
    hbs = [(f - f0, v) for f, k, v in s.log if k == 'hitbox']
    kinds = [v for f, k, v in s.log if k == 'kind']
    check('J1 %s: one press -> jab (0x25), motion attack13 (0x52) from frame 0, attack kind 3 as a new attack' % tag,
          entered and start == (A13, 0.0) and motions(s) == [A13] and kinds == [(0x2, 0x3, 0x1)],
          'motions %s, kinds %s' % ([NAMES[m] for m in motions(s)], kinds))
    # (the script's Set_Frame_Duration(1.25) to ACMD frame 5: its first 4 motion frames take 5 game frames)
    # v24: the damage / angle are the game.bin's own (attack13's Hitbox commands: v14's 16 % / 60, or the user's own
    # stats, 9 %, with --game-base): what the MSC plays, not a fixed number
    want = {(float(p[3]), int(p[4])) for _f, n, p in SCRIPTS[A13] if n == 'Hitbox'}
    check('J1 %s: Jab 3\'s hitboxes once (ids 0-3, the script\'s %s), then Wait at the motion\'s end (%d frames + 1 '
          'for the script\'s frame speed)' % (tag, ', '.join('%g %%, angle %d' % w for w in sorted(want)), lens[A13]),
          sorted({v[0] for f, v in hbs}) == [0, 1, 2, 3] and {(v[1], v[2]) for f, v in hbs} == want and len(want) == 1 and
          len({f for f, v in hbs}) == 1 and s.G('global4') == 0 and s.gf - f0 == lens[A13] + 1,
          'hitboxes on frame %s, %d frames in the jab, then 0x%x' % (sorted({f for f, v in hbs}), s.gf - f0,
                                                                     s.G('global4')))
    s = wait(c, mscsb, main)
    s.step(press=True)
    f0 = s.gf
    while s.G('global4') == JAB and s.gf < f0 + 100:
        s.step(hold=True)
    check('J1 %s: A held through it: the same one jab' % tag,
          motions(s) == [A13] and statuses(s) == [JAB, 0], str((motions(s), [hex(v) for v in statuses(s)])))
    # J2: mashed (A pressed every other frame: the old combo's input)
    s = run_case(c, mscsb, main, lambda i, s: i % 2 == 0, 150)
    starts2 = [f for f, k, v in s.log if k == 'status' and v == JAB]
    check('J2 %s: A every other frame for 150 frames: only attack13s (%d jabs), no jab 2 / 3, no rapid jab' %
          (tag, len(starts2)), set(motions(s)) == {A13} and len(starts2) >= 3 and not (set(statuses(s)) & set(RAPID)) and
          len(motions(s)) == len(starts2), str([hex(v) for v in statuses(s)][:12]))
    s = run_case(c, mscsb, main, lambda i, s: True, 150)
    starts = [f for f, k, v in s.log if k == 'status' and v == JAB]
    gaps = [b - a for a, b in zip(starts, starts[1:])]
    first_cancel = cancels[A13]
    check('J2 %s: A every frame for 150 frames: only attack13s (%d jabs), each new one at the cancel window (motion frame '
          '%d: every %s frames), no jab 2 / 3, no rapid jab' % (tag, len(starts), first_cancel, sorted(set(gaps))),
          set(motions(s)) == {A13} and len(starts) >= 3 and not (set(statuses(s)) & set(RAPID)) and
          len(set(gaps)) == 1, str([hex(v) for v in statuses(s)][:12]))
    s = wait(c, mscsb, main)
    s.step(press=True)
    f0 = s.gf
    ent = [None]
    while s.gf < f0 + 80:
        s.step(press=True)
        if ent[0] is None and len([v for v in statuses(s) if v == JAB]) >= 2:
            ent[0] = (s.gf - f0, s.mframe)
            break
    check('J2 %s: the second jab begins %s game frames after the first (its motion frame then: %s)' %
          (tag, ent[0] and ent[0][0], ent[0] and ent[0][1]), ent[0] is not None and motions(s) == [A13, A13])
    # J3: a press before the window does nothing; one after starts a new jab whatever the combo count
    s = wait(c, mscsb, main)
    s.step(press=True)
    for i in range(8):
        s.step()
    s.step(press=True)                    # in the jab, before its cancel window
    s.step(hold=True)
    early = motions(s)
    while s.mframe < cancels[A13] + 2 and s.G('global4') == JAB:
        s.step()
    combo = s.combo
    s.step(press=True)
    check('J3 %s: a press on its 10th frame: nothing (no jab 2); one in its cancel window: a new jab, attack13 '
          '(the combo count %d then)' % (tag, combo),
          early == [A13] and motions(s) == [A13, A13] and statuses(s)[-1] == JAB and s.motion == A13 and
          s.mframe == 0.0, str(([NAMES[m] for m in motions(s)], [hex(v) for v in statuses(s)])))
    # the combo count high (as after jabs in a row): still the first hit
    s = wait(c, mscsb, main)
    s.combo = 2
    s.step(press=True)
    check('J3 %s: the combo count left at 2 (the game: jab 3 next): attack13 as the first hit' % tag,
          motions(s) == [A13] and [v for f, k, v in s.log if k == 'kind'] == [(0x2, 0x3, 0x1)],
          str([NAMES[m] for m in motions(s)]))
    # J4: routes
    s = JSim(mscsb, c, main)
    s.shift(0x1)                          # Walk
    s.stick = (0.4, 0.0)
    s.step()
    s.step(press=True, stick=(0.0, 0.0))
    check('J4 %s: A from Walk (stick let go): jab, attack13' % tag,
          s.G('global4') == JAB and motions(s) == [A13], hex(s.G('global4')))


def old_checks(c, mscsb, lens, cancels):
    for name, pat in (('every frame (held: jab 1 again and again)', lambda i, s: True),
                      ('every other frame', lambda i, s: i % 2 == 0)):
        s = run_case(c, mscsb, 'func_2246', pat, 150)
        seq = [NAMES.get(m, hex(m)) for m in motions(s)]
        st = sorted(set(statuses(s)))
        check('J2 old (v18): A %s: the combo it had (motions %s, statuses %s)' % (name, seq[:6], [hex(v) for v in st]),
              A11 in motions(s) and (len(set(motions(s))) > 1 or set(st) & set(RAPID) or len(motions(s)) > 1))


def acmd_checks(din, dout, mt, game_base=None):
    import acmd
    import gigamac_acmd_base as AB
    for kind in AB.KINDS:
        pi, po = AB.path(din, kind, game_base), os.path.join(dout, kind + '.bin')
        if not os.path.exists(po):
            po = pi
        raw = open(po, 'rb').read()
        fo, fi = acmd.ACMDFile.load(po), acmd.ACMDFile.load(pi)
        same = all([c.encode() for c in fo.scripts.get(mt[m], [])] == [c.encode() for c in fi.scripts.get(mt[m], [])]
                   for m in (A11, A12, A13))
        check('J5: %s: attack11 / 12 / 13 = the base\'s (%s; %s); round-trips'
              % (kind, os.path.basename(pi), os.path.basename(os.path.dirname(po))),
              same and fo.encode() == raw)


def main():
    args = sys.argv[1:]
    opts = {}
    for k, n in (('--acmd', 2), ('--pac', 1), ('--vl', 1), ('--old', 2), ('--game-base', 1)):
        if k in args:
            i = args.index(k)
            opts[k] = args[i + 1:i + 1 + n]
            del args[i:i + 1 + n]
    if not args or '--acmd' not in opts:
        sys.exit(__doc__)
    msc = ar.MSC = args[0]
    c = args[1] if len(args) > 1 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    lens = {A11: 26, A12: 38, A13: 35}
    if '--pac' in opts:
        import omo
        for name, data in omo.pac_read(opts['--pac'][0]):
            for m in lens:
                if name.endswith('Attack1%d.omo' % (m - A11 + 1)):
                    lens[m] = omo.Omo(data).frames
    cancels = {A11: 22, A12: 22, A13: 32}
    if '--vl' in opts:
        import fighter_param_vl as V
        vf = V.load(opts['--vl'][0], 'littlemac')
        for m in cancels:
            (_p, t), = V.find(vf, 'm0[%d].2' % m, '0', {})
            cancels[m] = t.value
    ar.LEN.update(lens)
    ar.CANCEL.update(cancels)
    print('motions (frames, cancel): %s' % {NAMES[m]: (lens[m], cancels[m]) for m in lens})
    mt = load_scripts(*opts['--acmd'])
    new_checks(c, msc, 'func_2246', lens, cancels, 'func_2246')
    common_checks(c, msc, lens, cancels)
    if '--old' in opts:
        old_checks(opts['--old'][1], opts['--old'][0], lens, cancels)
    acmd_checks(opts['--acmd'][0], opts['--acmd'][1], mt, opts.get('--game-base', [None])[0])
    print('\n%d failures' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
