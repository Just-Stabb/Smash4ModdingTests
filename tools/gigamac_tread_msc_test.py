#!/usr/bin/env python3
"""Giga Mac v12: no footstool on him while he walks (fighters/gigamac/README.md "GigaMac v12"), in his compiled MSC:

  python3 tools/gigamac_tread_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--v11 V11.mscsb V11.c]
                                          [--param FIGHTER_PARAM.bin]

The game's mechanism (read in the executable): MSC StatusModule(0x2713, a, b, ...) (handler 0x02E882AC) packs b, the
treaded kind, into bits 0x6000 of the status data word (StatusModule +0xA0: rlwimi at 0x02E88378), once per status, from
its pre. The fighter's can-be-treaded check (fighter vtable 0x10126ED4 -> 0x02E1D3D4) is 0 when the situation is above 2,
when that kind is 2 (rlwinm at 0x02E1D40C) or when HitModule says so (0x02C43254, not modelled); the treaded event
(0x02E33420) gives no reaction for kind 1. Modelled here: the data word's kind is the last StatusModule(0x2713) call's b
(each status's pre makes one), and can_tread = situation <= 2 and kind != 2.

Checked:
- every status's pre (sv_set_mem(1, 0, status)) run on its own in the air-run test's simulator
  (tools/gigamac_airrun_msc_test.py): the kind it writes; Walk (0x1) and WalkBrake (0x2) 2; with --v11, every other
  status writes what v11 wrote (and Walk / WalkBrake wrote 0 there);
- in the bomb test's simulator (tools/gigamac_bomb_msc_test.py: Walk's init / exec and the per-frame hook func_82, the
  walk animation advanced by the rate the exec leaves; the walk stats from FIGHTER_PARAM.bin when given): Wait ->
  Walk, 3 whole walk cycles (2 strides and 2 pauses each) at full and half tilt: un-treadable on every frame, no
  StatusModule(0x2713) call after Walk's pre; the stick let go -> WalkBrake (un-treadable, 20 frames of its exec) ->
  Wait (treadable again);
- 30 frames into a walk, Walk's end / exit scripts, then into Dash, Turn, JumpSquat, Attack11, Damage (0x45), DamageFly
  (0x47), Dead (0xB1, a KO), Rebirth (0xB2), Fall (the floor going), WalkBrake, Wait: each status's own kind (with
  --v11, the same sequence run on v11 gives the same kind; WalkBrake 2), treadable wherever it was in v11.
Exit 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402
import gigamac_bomb_msc_test as B  # noqa: E402
import gigamac_walk as GW  # noqa: E402
import gigamac_walk_msc_test as WT  # noqa: E402

FAILS = []
NO_TREAD = 2


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


class Sim(ar.Sim):
    def __init__(self, path, cpath):
        ar.Sim.__init__(self, path, cpath)
        self.tread = 0          # the status data word's treaded kind (bits 0x6000)
        self.n2713 = 0

    def sys(self, sid, a):
        if sid == 0x18 and a and a[0] == 0x2713:
            self.tread = a[2] & 3                    # 0x02E88374 / 0x02E88378: (a != 0) << 2 | b into 0xE000
            self.n2713 += 1
        return ar.Sim.sys(self, sid, a)

    def can_tread(self):
        return self.sit <= 2 and self.tread != NO_TREAD    # 0x02E1D3D4 (HitModule's part not modelled)


def pre_kinds(path, cpath):
    """{status: (kind written or None, calls)} running every registered pre on its own (from Wait, on the ground)"""
    out = {}
    for (cat, st), fn in sorted(Sim(path, cpath).reg.items()):
        if cat != 0 or fn is None:
            continue
        s = Sim(path, cpath)
        s.shift(0x0)
        s.tread, s.n2713 = None, 0
        s.gset('global4', st)
        try:
            s.vm.call(fn)
            out[st] = (s.tread, s.n2713)
        except Exception as e:                       # noqa: BLE001 (an interpreter gap: reported, not hidden)
            out[st] = ('error %s' % e.__class__.__name__, 0)
    return out


class TGame(B.Game):
    """the bomb test's module mocks + the status redirect (StatusModule(0x2711, new): the pre hands over to new's)"""
    def __init__(self, params):
        B.Game.__init__(self, params)
        self.redirect = None

    def sys(self, sid, a):
        if sid == 0x18 and len(a) == 2 and a[0] == 0x2711:
            self.redirect = a[1]
            return a[1]
        return B.Game.sys(self, sid, a)


class Walker:
    """his compiled MSC in the bomb test's simulator (tools/gigamac_bomb_msc_test.py: Walk's init / exec and the
    per-frame hook, the walk animation advanced by the rate the exec leaves), the statuses' scripts from the
    registration table; the treaded kind is the last StatusModule(0x2713) call's b"""
    def __init__(self, path, cpath, params, reg):
        self.s = s = B.Sim(path, cpath, params)
        s.g = s.vm.game = TGame(params)
        self.reg = reg            # {(table, status): function name}
        self.status = None

    def kind(self):
        t = self.s.g.status2713
        return (t[-1][2] & 3) if t else None

    def can_tread(self):
        return self.s.g.sit <= 2 and self.kind() != NO_TREAD    # 0x02E1D3D4 (HitModule's part not modelled)

    def n2713(self):
        return len(self.s.g.status2713)

    def run(self, table, st, args=()):
        n = self.reg.get((table, st))
        if n is not None:
            self.s.gset('global4', st)
            return self.s.call(n, args)
        return None

    def enter(self, st, sit=None):
        """leave the current status (its end and exit scripts), then st's pre (following a redirect)"""
        g = self.s.g
        if self.status is not None:
            self.s.gset('global6', st)
            self.run(2, self.status)
            self.run(6, self.status)
        if sit is not None:
            g.sit = sit
        self.s.gset('global5', self.status or 0)
        g.redirect = None
        r = self.run(0, st)
        if r and g.redirect is not None:
            st = g.redirect
            self.run(0, st)
        self.status = st
        return st

    def frame(self, exec_name):
        self.s.update(self.status, self.s.g.sit)
        self.s.call(exec_name)
        self.s.call('func_82')


def walk_checks(path, cpath, params, reg):
    for tilt in (1.0, 0.5):
        w = Walker(path, cpath, params, reg)
        g = w.s.g
        st = w.enter(0x0, 0)
        check('tilt %.1f: Wait (0x0 -> 0x%x): treadable (kind %s)' % (tilt, st, w.kind()), w.can_tread())
        w.enter(0x1)
        k1, n0 = w.kind(), w.n2713()
        w.s.enter_walk(tilt)
        frames = int(3 * GW.n_frames() / tilt) + 5
        bad, mf, rates = [], [], set()
        for k in range(frames):
            nr = len(g.rates)
            w.s.walk_frame()
            w.s.call('func_82')
            mf.append(g.frame)
            if len(g.rates) > nr:
                rates.add(round(g.rates[-1], 3))
            if w.can_tread():
                bad.append(k)
        cycles = sum(1 for a, b in zip(mf, mf[1:]) if b < a) + 1
        check('tilt %.1f: Walk\'s pre writes kind %s; walked %d frames (%d walk cycles of 2 strides and 2 pauses, motion '
              'frames %.1f - %.1f, rates %s): un-treadable on every one, no StatusModule(0x2713) call after the pre' % (
                  tilt, k1, frames, cycles, min(mf), max(mf), sorted(rates)[:4]),
              k1 == NO_TREAD and not bad and w.n2713() == n0 and cycles >= 3 and max(mf) > GW.n_frames() - 2,
              'bad frames %s, %d calls' % (bad[:5], w.n2713() - n0))
        # the stick let go: WalkBrake, then Wait
        g.stick = 0.0
        w.enter(0x2)
        kb, n0 = w.kind(), w.n2713()
        w.run(3, 0x2)
        badb = []
        for _ in range(20):
            w.frame(reg[(4, 0x2)])
            if w.can_tread():
                badb.append(1)
        st = w.enter(0x0)
        check('tilt %.1f: let go: WalkBrake (kind %s) un-treadable for 20 frames, no other StatusModule(0x2713) call; '
              'then Wait (-> 0x%x, kind %s) treadable again' % (tilt, kb, st, w.kind()),
              kb == NO_TREAD and not badb and w.n2713() == n0 + 1 and w.can_tread())


def exits_checks(path, cpath, params, reg, v11, v11reg):
    # out of Walk (30 frames in) into other statuses: each one's own kind, the same as v11 (or as its pre run on its
    # own without --v11), treadable as before; Walk's 2 never carried over
    for st, sit, what in ((0x3, 0, 'Dash'), (0x6, 0, 'Turn'), (0xA, 0, 'JumpSquat'), (0x24, 0, 'Attack11'),
                          (0x45, 0, 'Damage'), (0x47, 2, 'DamageFly (a launch)'), (0xB1, 2, 'Dead (a KO)'),
                          (0xB2, 2, 'Rebirth'), (0xE, 2, 'Fall (the floor gone)'), (0x2, 0, 'WalkBrake'),
                          (0x0, 0, 'Wait')):
        res = []
        for p, c, r in ((path, cpath, reg),) + (((v11[0], v11[1], v11reg),) if v11 else ()):
            w = Walker(p, c, params, r)
            w.enter(0x0, 0)
            w.enter(0x1)
            w.s.enter_walk(1.0)
            for _ in range(30):
                w.s.walk_frame()
                w.s.call('func_82')
            before = w.kind()
            got = w.enter(st, sit)
            res.append((before, got, w.kind(), w.n2713(), w.can_tread()))
        (before, got, kind, n, ct) = res[0]
        want = NO_TREAD if st == 0x2 else (res[1][2] if v11 else None)     # WalkBrake: v12's 2 (v11 0)
        check('Walk (kind %s) -> %s (0x%x%s): its own kind %s%s, %s' % (
            before, what, st, (' -> 0x%x' % got) if got != st else '', kind,
            (' (want %s)' % want) if want is not None else '', 'treadable' if ct else 'not treadable'),
            before == NO_TREAD and kind is not None and (want is None or kind == want)
            and ct == (sit <= 2 and kind != NO_TREAD)
            and (st == 0x2 or kind != NO_TREAD or (v11 and want == NO_TREAD)))


def reg_names(path, cpath):
    """{(table, status): function name} from the MSC's registration calls (sv_set_mem(1, table, status, func))"""
    a = ar.Sim(path, cpath)
    name = {id(v): k for k, v in a.fn.items()}
    return {k: name[id(v)] for k, v in a.reg.items() if v is not None}


def main():
    argv = sys.argv[1:]
    v11 = None
    if '--v11' in argv:
        k = argv.index('--v11')
        v11 = argv[k + 1:k + 3]
        argv = argv[:k] + argv[k + 3:]
    fpath = None
    if '--param' in argv:
        k = argv.index('--param')
        fpath = argv[k + 1]
        argv = argv[:k] + argv[k + 2:]
    if len(argv) not in (1, 2):
        sys.exit(__doc__)
    path = argv[0]
    cpath = argv[1] if len(argv) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    ar.MSC = path

    kinds = pre_kinds(path, cpath)
    errs = {k: v for k, v in kinds.items() if isinstance(v[0], str)}
    none = sorted(k for k, v in kinds.items() if v[0] is None)
    hist = {}
    for k, v in kinds.items():
        hist.setdefault(v[0], []).append(k)
    print('     treaded kind each status\'s pre writes: %s' % ', '.join(
        '%s: %d statuses' % (kk, len(vv)) for kk, vv in sorted(hist.items(), key=lambda t: str(t[0]))))
    check('Walk (0x1) and WalkBrake (0x2) pres write treaded kind 2 (no footstool)',
          kinds.get(0x1, (None,))[0] == NO_TREAD and kinds.get(0x2, (None,))[0] == NO_TREAD,
          '%s / %s' % (kinds.get(0x1), kinds.get(0x2)))
    check('every other status\'s pre writes its own kind (StatusModule(0x2713) once; none left with Walk\'s): %d pres, '
          '%d without a call run on their own (redirects / conditions: %s), %d interpreter gaps' % (
              len(kinds), len(none), ', '.join(hex(v) for v in none[:12]), len(errs)),
          all(v[1] >= 1 for k, v in kinds.items() if k in (0x1, 0x2)))
    ref = None
    if v11:
        ref = pre_kinds(v11[0], v11[1])
        diff = sorted(k for k in set(kinds) | set(ref) if kinds.get(k) != ref.get(k))
        check('against v11: only Walk / WalkBrake changed (0 -> 2): %s' % ', '.join(
            '0x%x %s -> %s' % (k, ref.get(k, (None,))[0], kinds.get(k, (None,))[0]) for k in diff),
            diff == [0x1, 0x2] and ref[0x1][0] == 0 and ref[0x2][0] == 0)
        others = [k for k, v in kinds.items() if v[0] == NO_TREAD and k not in (0x1, 0x2)]
        print('     other statuses that were already un-treadable in v11 (vanilla): %s' % ', '.join(
            hex(k) for k in sorted(others)))
    params = WT.params(fpath)
    reg = reg_names(path, cpath)
    walk_checks(path, cpath, params, reg)
    exits_checks(path, cpath, params, reg, v11, reg_names(v11[0], v11[1]) if v11 else None)
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
