#!/usr/bin/env python3
"""Giga Mac v19 (fighters/gigamac/README.md "GigaMac v19"): his neutral air used again in a row plays faster, in his
compiled MSC run frame by frame in the air run test's simulator (tools/gigamac_airrun_msc_test.py: the game's status
flow, the MSC interpreter, the kinetics mocked), and the nair's game script (ENABLE_CANCEL).

  python3 tools/gigamac_nair_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--acmd IN_DIR OUT_DIR]
        [--pac MAIN.pac] [--lm LITTLEMAC_GAME.bin] [--game-base GAME.bin]

  --acmd: IN_DIR his v14 animcmd/body (+ motion.mtable), OUT_DIR tools/gigamac_neutral_special.py's game.bin
  --game-base: (v24) the game.bin the tool started from instead of IN_DIR's (tools/gigamac_acmd_base.py: the user's
             hand-edited one): the reference for the scripts the tool doesn't write
  --pac:  his main.pac (the nair motion's length: AttackAirN.omo; else 45)
  --lm:   the user's modded Little Mac game.bin (the nair's angles to compare by hitbox id)

The mock (beyond the air run test's): ControlModule(0x10) the aerial kind (1 N, 2 F, ...); the nair's script frames:
Set_Frame_Duration(1.25) (FT_MOTION_RATE 0.8) to ACMD frame 3, its hitboxes on ACMD 2 - 3, ENABLE_CANCEL on 3 (the
CancelModule window from then; other aerials: the mock's frame 30); ACMD frame N runs when the motion frame (after the
frame's update) reaches N - 1, as tools/gigamac_nspecial_preview.py maps it (README "GigaMac v18": ACMD frame 4 = motion
frame 3); a status change ends the hitboxes. Frames: frame 1 is the first frame of the nair's status (its main ran at
the end of the press frame).
Checked:
- R1 the rate: the first nair 1.0; each nair again in a row (cancelled into it, or after its whole animation and the
  Fall out of it, however long he falls) 1.25 x the last, at most 2.5 (from the 5th repeat); the first 3 script frames at
  most 1 motion frame a game frame (1.25 x the 0.8: the hitbox out on the nair's first frame for every repeat); the
  rest at the row's rate; the motion's own rate only (other aerials 1.0);
- R2 the hitboxes: out on a game frame of their own at every repeat (never made and removed in one frame), at the
  highest rate too; without the hold, the cap would skip them (shown);
- R3 the row ends on anything but Fall and the nair: landing (in the nair, in the Fall after it), a hit, a grab
  (Capture), a jump, another aerial, a special, an air dodge, a ledge grab, a footstool, a KO / Rebirth; the next nair 1.0;
- R4 (--acmd) attackairn: v14's with ENABLE_CANCEL() (0x606717F5) added on ACMD frame 3 (the frame after the hitboxes'
  first), the rest byte for byte; round-trip; the angles against --lm's by id.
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
NAIR, FAIR, ATTACK_AIR, FALL = 0x68, 0x69, 0x34, 0xE
STEP, CAP, SAFE, HOLD = 1.25, 2.5, 1.25, 3.0
FT = 0.8                                     # Set_Frame_Duration(1.25) until ACMD frame 3
HB_ON, HB_OFF = 2, 3                         # ACMD frames: the hitboxes made / removed (and ENABLE_CANCEL)
MSC = None


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


class NSim(ar.Sim):
    def __init__(self, path, cpath, floor=-1e9, hold=True):
        ar.Sim.__init__(self, path, cpath, floor=floor)
        self.aerial, self.hb, self.hb_log, self.nfr, self.cancel_at, self.hold = 1, False, [], 0, None, hold
        self.full = True

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0xE and op == 0x10:                               # ControlModule: the aerial kind
            return self.aerial
        if sid == 0x23 and op == 0x2713 and self.motion == NAIR:    # CancelModule: ENABLE_CANCEL's window
            return int(self.cancel_at is not None)
        if sid == 0x12 and op == 0x4 and not self.hold:             # (R2: the rate without the hold)
            a = list(a)
            a[1] = f2i(min(CAP, i2f(a[1]) * 2.0)) if i2f(a[1]) == SAFE else a[1]
        return ar.Sim.sys(self, sid, a)

    def step(self, *a, **kw):
        n0 = len(self.status_log)
        f0 = self.mframe
        nair = self.motion == NAIR and self.G('global4') == ATTACK_AIR
        ft = FT if nair and f0 < HB_OFF - 1 + 1e-9 else 1.0     # (the FT until ACMD 3 runs: motion frame 2)
        base = self.rate
        self.rate = base * ft
        rec = ar.Sim.step(self, *a, **kw)
        if len(self.status_log) == n0:
            new_rate = self.rate
            self.rate = base if abs(new_rate - base * ft) < 1e-9 else new_rate / ft
            f1 = self.mframe
            self.nfr += 1
            if nair:
                made = f0 < HB_ON - 1 <= f1
                gone = f0 < HB_OFF - 1 <= f1
                if made:
                    self.hb = True
                if self.hb:
                    self.hb_log.append((self.nfr, 'made+removed' if made and gone else 'made' if made else 'out'))
                if gone:
                    self.hb = False
                    self.cancel_at = self.nfr
        else:                                            # a status change: the hitboxes end, a new count
            self.hb, self.nfr, self.cancel_at = False, 0, None
            if self.motion == NAIR and self.G('global4') == ATTACK_AIR:
                self.hb_log = []
        rec['rate'], rec['mf'] = self.rate, self.mframe
        return rec


def fall(c, floor=-1e9, hold=True):
    s = NSim(MSC, c, floor=floor, hold=hold)
    s.shift(0x1)
    s.sit = 2
    s.y = 300.0
    s.shift(FALL)
    s.step()
    return s


def press(s, aerial=1, **kw):
    s.aerial = aerial
    st0 = s.G('global4')
    s.step(cmd=0x1, **kw)
    return s.G('global4') == ATTACK_AIR and (st0 != ATTACK_AIR or s.nfr == 0)


def nair_until_cancel(s):
    """the nair's frames until the cancel window, then the press that cancels it; [(frame, rate, hitbox state)]"""
    out = []
    while s.cancel_at is None and s.G('global4') == ATTACK_AIR and len(out) < 60:
        s.step()
        out.append((s.nfr, s.rate, s.hb_log[-1][1] if s.hb_log and s.hb_log[-1][0] == s.nfr else '-'))
    return out


def row(s):
    return s.G('gm_nr_n'), s.G('gm_nr_chain')


def rate_checks(c, nlen):
    s = fall(c)
    press(s)
    want = [min(CAP, STEP ** k) for k in range(8)]
    got, starts, hbs = [], [], []
    for k in range(8):
        got.append(s.G('gm_nr_n'))
        fr = nair_until_cancel(s)
        r_full = i2f(s.vm.call(s.fn['gm_nr_rate']))
        hb = [f for f, _r, h in fr if h in ('made', 'made+removed')]
        starts.append((k, round(r_full, 4), hb[:1], s.cancel_at, [round(r, 4) for _f, r, _h in fr]))
        hbs.append([h for _f, _r, h in fr])
        if k < 7:
            press(s)
    check('R1: a nair from Fall, then 7 more each cancelled into the next (ENABLE_CANCEL): the row count 0 - 7',
          got == list(range(8)), str(got))
    check('R1: their rates 1.25 ^ n, at most %.1f: %s' % (CAP, ', '.join('%.4g' % w for w in want)),
          all(abs(st[1] - w) < 1e-3 for st, w in zip(starts, want)), str([st[1] for st in starts]))
    check('R1: the startup / cancel (game frames of the nair): the first %s / %s; every repeat 1 / 2 (the 3 script frames '
          'held to 1 motion frame a game frame, rate %.2f x FT %.1f)' % (starts[0][2], starts[0][3], SAFE, FT),
          starts[0][2] == [2] and starts[0][3] == 3 and all(st[2] == [1] and st[3] == 2 for st in starts[1:]),
          str([(st[0], st[2], st[3]) for st in starts]))
    check('R2: the hitboxes out on a game frame of their own at every repeat (made, then removed a later frame), at the '
          'cap too', all('made+removed' not in h and 'made' in h for h in hbs), str(hbs[-1]))
    # the rest of the nair at the row's rate: let the last one (the cap) run on
    rates = []
    while s.G('global4') == ATTACK_AIR and len(rates) < 80:
        s.step()
        rates.append((round(s.mframe, 3), round(s.rate, 4)))
    after = [r for f, r in rates if f > HOLD + 1]
    frames_left = len(rates)
    check('R1: from the cancel frame on, the row\'s full rate (%.1f): the %d-frame motion over in %d more frames, then '
          'Fall' % (CAP, nlen, frames_left), after and all(abs(r - CAP) < 1e-6 for r in after) and
          s.G('global4') == FALL, str(rates[:6]))
    # the whole animation, then Fall, a while, a nair: in a row
    s = fall(c)
    press(s)
    n = 0
    while s.G('global4') == ATTACK_AIR and n < 100:
        s.step()
        n += 1
    whole = s.G('global4') == FALL and row(s) == (0, 1)
    for _ in range(25):
        s.step()
    press(s)
    check('R1: nair -> its whole animation (%d frames at rate 1) -> Fall, 25 frames -> nair: in a row (1.25)' % n,
          whole and row(s) == (1, 1) and abs(i2f(s.vm.call(s.fn['gm_nr_rate'])) - STEP) < 1e-6,
          str((whole, row(s))))
    nair_until_cancel(s)
    press(s, aerial=2)
    check('R1: another aerial (fair) in the row: its rate 1.0, the row ended', s.motion == FAIR and abs(s.rate - 1.0) < 1e-9
          and row(s) == (0, 0), str((hex(s.motion or 0), s.rate, row(s))))
    # R2 without the hold: the cap's first frame passes both script frames
    s = fall(c, hold=False)
    press(s)
    for k in range(5):
        nair_until_cancel(s)
        press(s)
    nair_until_cancel(s)
    check('R2: (without the hold, the rate %.1f from frame 0: the hitboxes made and removed in the same frame: what the hold '
          'prevents)' % CAP, any(h == 'made+removed' for _f, h in s.hb_log), str(s.hb_log))


def reset_checks(c):
    def chain(floor=-1e9):
        s = fall(c, floor=floor)
        press(s)
        nair_until_cancel(s)
        press(s)
        nair_until_cancel(s)
        press(s)
        return s
    s = chain()
    ok0 = row(s) == (2, 1)
    check('R3: the row built for the cases below (nair, nair, nair: count 2)', ok0, str(row(s)))

    def after(label, act, back=True):
        s = chain()
        act(s)
        mid = row(s)
        if back and s.G('global4') != FALL:
            s.sit = 2
            s.requests = []                    # (what that status's main asked for: not wanted here)
            s.shift(FALL)
            s.step()
        press(s)
        r = s.rate
        check('R3: %s: the row ended (%s), the next nair 1.0' % (label, mid), mid == (0, 0) and row(s) == (0, 1) and
              abs(r - 1.0) < 1e-9, str((mid, row(s), r)))

    for st, name in ((0x45, 'a hit (Damage)'), (0x47, 'a hit in the air (DamageAir)'), (0x48, 'DamageFly'),
                     (0x3A, 'grabbed (CapturePulled)'), (0x3B, 'grabbed (CaptureWait)'), (0xC, 'a double jump (JumpAerial)'),
                     (0x22, 'an air dodge (EscapeAir)'), (0x72, 'a ledge grab (CliffCatchMove)'),
                     (0x73, 'a ledge grab (CliffCatch)'), (0x152, 'a special (SpecialN)'), (0x162, 'a special (SpecialHi)'),
                     (0xB1, 'a KO (Dead)'), (0xB2, 'Rebirth'), (0x5F, 'a footstool (TreadJump)'),
                     (0x10, 'FallSpecial'), (0xF, 'FallAerial')):
        after(name, lambda s, st=st: s.shift(st))
    after('a jump pressed in the nair\'s cancel window', lambda s: (nair_until_cancel(s), s.step(cmd=0x200000, held=('jump',)),
                                                                     s.step(held=('jump',))))
    after('an air dodge pressed in the Fall after it', lambda s: ([s.step() for _ in range(60)],
                                                                   s.step(cmd=0x400000), s.step()))
    s = chain()
    s.aerial = 2
    nair_until_cancel(s)
    press(s, aerial=2)
    check('R3: another aerial (fair) out of the cancel: the row ended, its rate 1.0', row(s) == (0, 0) and
          s.motion == FAIR and abs(s.rate - 1.0) < 1e-9, str((row(s), s.rate)))
    # landing: in the nair, and in the Fall after it
    s = fall(c, floor=290.0)
    press(s)
    nair_until_cancel(s)
    press(s)
    n = 0
    while s.sit == 2 and n < 200:
        s.step()
        n += 1
    for _ in range(3):
        s.step()
    lst = [hex(v) for v in s.status_log[-4:]]
    check('R3: landing in the nair (its landing status %s): the row ended' % lst[-1], row(s) == (0, 0) and s.sit == 0 and
          s.status_log[-1] not in (FALL, ATTACK_AIR), str((row(s), lst)))
    s = fall(c)
    s.floor = s.y - 200.0
    press(s)
    while s.G('global4') == ATTACK_AIR:
        s.step()
    kept = row(s)
    n = 0
    while s.sit == 2 and n < 300:
        s.step()
        n += 1
    s.step()
    check('R3: landing in the Fall after a nair (the row kept in the Fall %s, ended on the landing)' % (kept,),
          kept == (0, 1) and row(s) == (0, 0), str((kept, row(s), [hex(v) for v in s.status_log[-3:]])))
    s = chain()
    s.shift(FALL)
    s.shift(FALL)
    check('R3: Fall to Fall: the row kept (no action)', row(s) == (2, 1), str(row(s)))


def acmd_checks(din, dout, lm, game_base=None):
    import acmd
    import gigamac_acmd_base as AB
    import gigamac_neutral_special as NSP
    d = open(os.path.join(din, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    h = mt[NAIR]
    check('R4: motion slot 0x68 is attackairn', h == acmd.crc('attackairn'))
    raw = open(os.path.join(dout, 'game.bin'), 'rb').read()
    g = acmd.ACMDFile.load(os.path.join(dout, 'game.bin'))
    check('R4: game.bin round-trips (load -> encode = its bytes)', g.encode() == raw)
    # the base's attackairn without the cancel: v14's has none; a base the tool wrote before (v24: the user's game.bin,
    # --game-base) has it already, and the check is that the tool writes it the same way again
    old = [c.encode() for c in acmd.ACMDFile.load(AB.path(din, 'game', game_base)).scripts[h] if c.ident != 0x606717F5]
    new = g.scripts[h]
    names = [c.name for c in new]
    k = names.index('ENABLE_CANCEL') if 'ENABLE_CANCEL' in names else None
    rest = [c.encode() for i, c in enumerate(new) if i != k]
    frame, fr = 0, {}
    for i, c in enumerate(new):
        if c.name.upper().startswith('FRAME'):
            frame = int(c.params[0])
        elif c.name == 'WAIT':
            frame += int(c.params[0])
        fr[i] = frame
    hb_f = [fr[i] for i, c in enumerate(new) if c.name == 'Hitbox']
    off_f = [fr[i] for i, c in enumerate(new) if c.name == 'Remove_All_Hitboxes']
    check('R4: attackairn = the base\'s (v14\'s) + ENABLE_CANCEL() (0x%08X) only, on ACMD frame %s: the frame after the hitboxes\' first '
          '(%s), with their removal (%s)' % (new[k].ident if k is not None else 0, fr.get(k), sorted(set(hb_f)), off_f),
          k is not None and new[k].ident == 0x606717F5 and rest == old and fr[k] == min(hb_f) + 1 == HB_OFF and
          off_f == [HB_OFF] and min(hb_f) == HB_ON)
    check('R4: the script as tools/gigamac_neutral_special.py writes it',
          b''.join(c.encode() for c in new[:-1]) == b''.join(__import__('gigamac_side_special').cmd(t).encode()
                                                             for t in NSP.nair()))
    if lm:
        lmf = acmd.ACMDFile.load(lm)
        bones = {c.params[0]: c.params[2] for c in new if c.name == 'Hitbox'}
        ang = {c.params[0]: c.params[4] for c in new if c.name == 'Hitbox'}
        lma = {c.params[0]: c.params[4] for c in lmf.scripts[acmd.crc('attackairn')] if c.name == 'Hitbox'}
        lmb = {c.params[0]: c.params[2] for c in lmf.scripts[acmd.crc('attackairn')] if c.name == 'Hitbox'}
        same = all(ang[i] == lma[i] for i in lma if i in ang)
        check('R4: the angles by id = the user\'s modded Little Mac\'s (his %s on bones %s; Giga Mac %s on bones %s: '
              'his id 3 has no Little Mac id)' % (
                  {i: int(v) for i, v in sorted(lma.items())}, {i: hex(int(v)) for i, v in sorted(lmb.items())},
                  {i: int(v) for i, v in sorted(ang.items())}, {i: hex(int(v)) for i, v in sorted(bones.items())}),
              same and set(lma) <= set(ang))


def main():
    global MSC
    args = sys.argv[1:]
    opts = {}
    for k in ('--acmd', '--pac', '--lm', '--game-base'):
        if k in args:
            i = args.index(k)
            n = 2 if k == '--acmd' else 1
            opts[k] = args[i + 1:i + 1 + n]
            del args[i:i + 1 + n]
    if not args:
        sys.exit(__doc__)
    MSC = ar.MSC = args[0]
    c = args[1] if len(args) > 1 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    nlen = 45
    if '--pac' in opts:
        import omo
        for name, data in omo.pac_read(opts['--pac'][0]):
            if name.endswith('AttackAirN.omo'):
                nlen = omo.Omo(data).frames
    ar.LEN[NAIR] = nlen
    rate_checks(c, nlen)
    reset_checks(c)
    if '--acmd' in opts:
        acmd_checks(opts['--acmd'][0], opts['--acmd'][1], opts.get('--lm', [None])[0], opts.get('--game-base', [None])[0])
    print('\n%d failures' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
