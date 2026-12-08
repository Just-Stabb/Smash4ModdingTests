#!/usr/bin/env python3
"""Lucario's Aura Charges (fighters/lucario/README.md): the built lucario.mscsb and lucariom.mscsb run in
tools/rolloff_hold_test.py's MSC interpreter, frame by frame through their per-frame hook (global14's function, func_82),
the modules stubbed: one player with a PLAYER_KEEP (the executable's user variable 0x0F0003CF, a float kept per player
through KOs and the form change, 0 at a match start) and each form's own WorkModule (0x100000AC, the hitstun frames).

  python3 tools/lucario_msc_test.py [LUCARIO.mscsb LUCARIOM.mscsb]

Without arguments the two are compiled from fighters/lucario/lucario.c and fighters/lucariom/lucariom.c (msclang).

- the taunt: the ACMD's +10 (frame 65) -> level + 1, 0x100000AC = level x 10 every frame (the damage panel's number);
  at 10 the taunt's 0 (frame 1) -> 11 (LVL MAX), kept through the transform (Mega Lucario reads 11, writes 110); a
  transform cut off (still Lucario 20 frames out of the taunt) -> 10 again (19 frames: still 11).
- tumble: into DamageFly / DamageFlyRoll counts when he wasn't in hitstun 5 frames before (flinched 5 frames before:
  not counted; hitstun only 1 - 4 frames before: counted, the rule as given); every 3rd counted -1 level; not below 0;
  the count from 0 every stock; as Mega Lucario too (11 -> 10, still Mega). A status shift into another status and a
  same-frame hitstun don't count.
- a stock lost: the level halved once per KO, rounded down (11 -> 5, 5 -> 2, 1 -> 0, 0 -> 0), Dead then Rebirth;
  Mega's Dead then Lucario's Rebirth (and a stale frame of his old status between): once; the next KO halves again.
- a match start / training reset (PLAYER_KEEP cleared to 0): level 0.
- no executable (PLAYER_KEEP reads 0, writes do nothing): Lucario's own globals keep it (taunts, tumbles, halving);
  Mega Lucario leaves 0x100000AC alone.
Exits 1 on a failure.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rolloff_hold_test as R  # noqa: E402

f2i, i2f, s32 = R.f2i, R.i2f, R.s32
KEEP = 0x0F0003CF
AURA = 0x100000AC
HITSTUN = 0x1000003E
WAIT, APPEAL, DAMAGE_AIR, FLY, FLY_ROLL, FALL_DMG, DEAD, REBIRTH, ENTRY = 0, 0x14D, 0x46, 0x47, 0x48, 0x4C, 0xB1, \
    0xB2, 0x14F
FAILS = []


def check(what, ok, detail=''):
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, (': ' + str(detail)) if detail != '' and not ok else ''))
    if not ok:
        FAILS.append(what)


def names_of(text):
    fns = re.findall(r'^(?:void|int|float)\s+(\w+)\s*\(', text, re.M)
    gls = re.findall(r'^(?:int|float)\s+(\w+);', text, re.M)
    return {n: i for i, n in enumerate(fns)}, {n: i for i, n in enumerate(gls)}


class Player:
    """the executable's PLAYER_KEEP for this player (None: no executable)"""

    def __init__(self, exe=True):
        self.keep = 0.0 if exe else None


class Form:
    """one form's modules: its WorkModule ints (0x100000AC, the hitstun frames), the player's PLAYER_KEEP"""

    def __init__(self, player):
        self.p = player
        self.ints = {}

    def sys(self, sid, a):
        if sid == 0x17 and len(a) == 2 and a[0] == 0:                  # WorkModuleF(0, var)
            if a[1] == KEEP:
                return f2i(self.p.keep if self.p.keep is not None else 0.0)
            return 0
        if sid == 0x16:                                                # WorkModule
            if a[0] == 0 and len(a) == 3 and a[2] == KEEP:             # set_float
                if self.p.keep is not None:
                    self.p.keep = i2f(a[1])
                return 0
            if a[0] == 0x6 and len(a) == 2:
                return self.ints.get(a[1], 0)
            if a[0] == 0x7 and len(a) == 3:
                self.ints[a[2]] = s32(a[1])
            return 0
        return 0


class Fighter:
    def __init__(self, path, src, player):
        self.vm = R.VM(path)
        self.fns, self.gls = names_of(src)
        self.form = Form(player)
        self.vm.game = self.form
        self.hook = self.vm.hook()
        self.status = WAIT

    def G(self, n):
        return s32(self.vm.g.get(self.gls[n], 0))

    def frame(self, status=None, hitstun=0, shift=None):
        """one frame: the status (a shift when it changes, or SHIFT), the hitstun frames left"""
        if status is None:
            status = self.status
        changed = status != self.status if shift is None else shift
        self.status = status
        self.vm.g[4] = status
        self.vm.g[8] = 1 if changed else 0
        self.form.ints[HITSTUN] = hitstun
        self.vm.call(self.hook)
        self.vm.g[8] = 0

    @property
    def v(self):
        return self.form.ints.get(AURA, 0)


def level(p, f):
    """the kept level (PLAYER_KEEP), or the fighter's global without the executable"""
    if p.keep is None or p.keep < 1:
        return f.G('aura_level')
    return (int(p.keep) - 1) & 0xF


def tumbles(p, f):
    if p.keep is None or p.keep < 1:
        return f.G('aura_tumbles')
    return ((int(p.keep) - 1) >> 4) & 3


def neutral(f, n=8):
    for _ in range(n):
        f.frame(WAIT)


def taunt(f, frames=70):
    """a taunt: the ACMD's +10 at frame 65 (at 100: 0 at frame 1, the transform at 36: not run here)"""
    start = f.v
    for k in range(1, frames + 1):
        if k == 1 and start == 100:
            f.form.ints[AURA] = 0
        if k == 65 and start != 100:
            f.form.ints[AURA] = f.v + 10
        f.frame(APPEAL)
    f.frame(WAIT)


def tumble(f, hit_back=None):
    """a hit into DamageFly: HIT_BACK frames before it a flinch (hitstun those frames), else none"""
    if hit_back is not None:
        for k in range(hit_back, 0, -1):
            f.frame(DAMAGE_AIR, hitstun=20, shift=(k == hit_back))
    else:
        neutral(f, 8)
    f.frame(FLY, hitstun=30, shift=True)
    for _ in range(30):
        f.frame(FLY, hitstun=20)
    f.frame(FALL_DMG)
    neutral(f, 8)


def ko(f, stale=False):
    """Dead, then Rebirth, then 12 frames alive"""
    for _ in range(5):
        f.frame(DEAD, shift=False)
    f.form.ints[AURA] = 0                                   # the KO's WorkModule reset
    if stale:
        f.frame(APPEAL, shift=False)
    for _ in range(5):
        f.frame(REBIRTH)
    neutral(f, 12)


def set_level(p, f, n):
    p.keep = float(1 + n) if p.keep is not None else None
    f.vm.g[f.gls['aura_level']] = n
    f.frame(WAIT)


def run(luc, lucm):
    sl, sm = (open(os.path.join(ROOT, 'fighters', n, n + '.c')).read() for n in ('lucario', 'lucariom'))

    def new(exe=True):
        p = Player(exe)
        return p, Fighter(luc, sl, p), Fighter(lucm, sm, p)

    # --- the taunts, the transform
    p, f, m = new()
    f.frame(ENTRY, shift=True)
    check('match start: PLAYER_KEEP written 1 (level 0), the executable found, 0x100000AC = 0',
          (p.keep, f.G('aura_exe'), f.v) == (1.0, 1, 0), (p.keep, f.G('aura_exe'), f.v))
    got = []
    for _ in range(10):
        taunt(f)
        got.append((level(p, f), f.v))
    check('taunts: level 1 - 10, 0x100000AC 10 - 100 (the panel\'s number)', got == [(n, 10 * n) for n in range(1, 11)],
          got)
    f.frame(APPEAL, shift=True)
    f.form.ints[AURA] = 0                                   # the taunt at 100: 0 at frame 1
    f.frame(APPEAL)
    check('the taunt at 10 (its 0): level 11 (LVL MAX) kept, 0x100000AC 110', (level(p, f), f.v) == (11, 110),
          (level(p, f), f.v))
    for _ in range(34):
        f.frame(APPEAL)
    m.frame(ENTRY, shift=True)                              # Terminate_Instance: Mega Lucario
    check('transform: Mega Lucario keeps 11, his 0x100000AC 110', (level(p, m), m.v) == (11, 110), (level(p, m), m.v))
    neutral(m, 30)
    check('Mega Lucario: still 11 after 30 frames', (level(p, m), m.v) == (11, 110))

    # --- a transform cut off
    p, f, m = new()
    neutral(f, 2)
    set_level(p, f, 10)
    f.frame(APPEAL, shift=True)
    f.form.ints[AURA] = 0
    f.frame(APPEAL)
    f.frame(DAMAGE_AIR, hitstun=20, shift=True)
    for _ in range(18):
        f.frame(DAMAGE_AIR, hitstun=10)
    check('transform cut off: still 11 19 frames out of the taunt', level(p, f) == 11, level(p, f))
    f.frame(DAMAGE_AIR, hitstun=10)
    check('transform cut off: 10 again at 20 frames (0x100000AC 100: the next taunt transforms)',
          (level(p, f), f.v) == (10, 100), (level(p, f), f.v))

    # --- tumbles
    p, f, m = new()
    neutral(f)
    set_level(p, f, 5)
    tumble(f)
    check('tumble from neutral: counted (1)', (tumbles(p, f), level(p, f)) == (1, 5), (tumbles(p, f), level(p, f)))
    tumble(f, hit_back=5)
    check('tumble 5 frames after a flinch (in hitstun 5 frames before): not counted', tumbles(p, f) == 1, tumbles(p, f))
    tumble(f, hit_back=12)
    check('tumble 12 frames into a flinch: not counted', tumbles(p, f) == 1, tumbles(p, f))
    tumble(f, hit_back=4)
    check('tumble 4 frames after a flinch began (not in hitstun 5 frames before): counted (2)', tumbles(p, f) == 2,
          tumbles(p, f))
    f.frame(FLY, hitstun=30, shift=False)
    check('DamageFly without a status shift: not counted', tumbles(p, f) == 2)
    f.frame(DAMAGE_AIR, hitstun=20, shift=True)
    check('a shift into Damage (no tumble): not counted', tumbles(p, f) == 2)
    neutral(f)
    tumble(f)
    check('the 3rd counted tumble: level 5 -> 4, count 0, 0x100000AC 40', (level(p, f), tumbles(p, f), f.v) == (4, 0, 40),
          (level(p, f), tumbles(p, f), f.v))
    f.frame(FLY_ROLL, hitstun=40, shift=True)
    for _ in range(10):
        f.frame(FLY_ROLL, hitstun=30)
    neutral(f)
    check('DamageFlyRoll counts too', tumbles(p, f) == 1, tumbles(p, f))
    # combos: each later hit re-enters DamageFly in hitstun
    p, f, m = new()
    neutral(f)
    set_level(p, f, 3)
    f.frame(FLY, hitstun=30, shift=True)
    for _ in range(3):
        for _ in range(8):
            f.frame(FLY, hitstun=20)
        f.frame(FLY, hitstun=30, shift=True)
    neutral(f)
    check('a 4-hit combo of launchers: the first counted only', (tumbles(p, f), level(p, f)) == (1, 3),
          (tumbles(p, f), level(p, f)))
    # the floor
    p, f, m = new()
    neutral(f)
    for _ in range(6):
        tumble(f)
    check('level 0: 6 counted tumbles, still 0 (not below 0)', (level(p, f), f.v) == (0, 0), (level(p, f), f.v))
    # every stock
    p, f, m = new()
    neutral(f)
    set_level(p, f, 4)
    tumble(f)
    tumble(f)
    ko(f)
    check('a KO: the count from 0 (2 -> 0), level 4 -> 2', (tumbles(p, f), level(p, f)) == (0, 2),
          (tumbles(p, f), level(p, f)))
    tumble(f)
    check('after the KO: 1 tumble counted, no level lost', (tumbles(p, f), level(p, f)) == (1, 2))
    # as Mega
    p, f, m = new()
    neutral(f)
    set_level(p, f, 11)
    m.frame(ENTRY, shift=True)
    neutral(m)
    for _ in range(3):
        tumble(m)
    check('Mega Lucario: 3 counted tumbles, 11 -> 10 (still Mega: his MSC runs on), 0x100000AC 100',
          (level(p, m), m.v) == (10, 100), (level(p, m), m.v))
    tumble(m, hit_back=5)
    check('Mega Lucario: a combo\'s tumble not counted', tumbles(p, m) == 0, tumbles(p, m))

    # --- halving
    got = []
    for n in (11, 10, 5, 4, 3, 1, 0):
        p, f, m = new()
        neutral(f)
        set_level(p, f, n)
        ko(f)
        got.append((n, level(p, f), f.v))
    check('a stock lost halves, rounded down (11->5, 10->5, 5->2, 4->2, 3->1, 1->0, 0->0), 0x100000AC rewritten',
          got == [(n, n // 2, 10 * (n // 2)) for n in (11, 10, 5, 4, 3, 1, 0)], got)
    p, f, m = new()
    neutral(f)
    set_level(p, f, 9)
    ko(f)
    ko(f)
    check('two KOs: 9 -> 4 -> 2', level(p, f) == 2, level(p, f))
    p, f, m = new()
    neutral(f)
    set_level(p, f, 11)
    m.frame(ENTRY, shift=True)
    neutral(m, 12)
    for _ in range(5):
        m.frame(DEAD, shift=False)
    f.frame(REBIRTH, shift=True)                            # back to Lucario at the KO
    for _ in range(5):
        f.frame(REBIRTH)
    neutral(f, 12)
    check('Mega KO\'d (his Dead), Lucario\'s Rebirth: 11 -> 5 once, Lucario\'s 0x100000AC 50',
          (level(p, f), f.v) == (5, 50), (level(p, f), f.v))
    p, f, m = new()
    neutral(f)
    set_level(p, f, 11)
    m.frame(ENTRY, shift=True)
    neutral(m, 12)
    for _ in range(5):
        m.frame(DEAD, shift=False)
    f.frame(APPEAL, shift=False)                            # a stale frame of his old status
    f.frame(REBIRTH, shift=True)
    for _ in range(5):
        f.frame(REBIRTH)
    neutral(f, 12)
    check('...with a stale frame of Lucario\'s old status between: still once (5)', level(p, f) == 5, level(p, f))
    ko(f)
    check('...the next KO halves again (5 -> 2)', level(p, f) == 2, level(p, f))

    # --- a match start / training reset
    p, f, m = new()
    neutral(f)
    set_level(p, f, 7)
    tumble(f)
    p.keep = 0.0
    f.frame(WAIT)
    check('PLAYER_KEEP cleared (match start / training reset): level 0, count 0, 0x100000AC 0',
          (level(p, f), tumbles(p, f), f.v) == (0, 0, 0), (level(p, f), tumbles(p, f), f.v))

    # --- no executable
    p, f, m = new(exe=False)
    f.frame(ENTRY, shift=True)
    check('no executable: found (aura_exe 2)', f.G('aura_exe') == 2, f.G('aura_exe'))
    for _ in range(6):
        taunt(f)
    tumble(f)
    tumble(f)
    tumble(f)
    check('no executable: 6 taunts, 3 tumbles -> 5 (his globals)', (f.G('aura_level'), f.v) == (5, 50),
          (f.G('aura_level'), f.v))
    ko(f)
    check('no executable: a KO halves (5 -> 2)', (f.G('aura_level'), f.v) == (2, 20), (f.G('aura_level'), f.v))
    m.form.ints[AURA] = 7
    m.frame(ENTRY, shift=True)
    neutral(m)
    check('no executable: Mega Lucario leaves 0x100000AC alone', m.v == 7, m.v)


def main():
    if len(sys.argv) not in (1, 3):
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as td:
        if len(sys.argv) == 3:
            luc, lucm = sys.argv[1:]
        else:
            luc, lucm = (os.path.join(td, n + '.mscsb') for n in ('lucario', 'lucariom'))
            for n, out in (('lucario', luc), ('lucariom', lucm)):
                subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x',
                                os.path.join(HERE, 'mscinfo.xml'), os.path.join(ROOT, 'fighters', n, n + '.c'), '-o',
                                out], check=True, capture_output=True)
        run(luc, lucm)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
