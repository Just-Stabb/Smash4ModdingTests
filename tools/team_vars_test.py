#!/usr/bin/env python3
"""tools/team_vars_cave.py's tests, in unicorn on the executable's own code (the files are only read):

  python3 tools/team_vars_test.py OUT.rpx IN.rpx      (IN: the chain step before team_vars; OUT: team_vars over it)

1. The words: OUT holds the build; the get / set exits go to tv_get / tv_set, which go on to what IN had there; a second
   build is refused.
2. get_float through the real chain (a WorkModule class's first word -> position_vars' get_hook -> its ACC read of the
   target -> tv_get) on a fake fighter table (entries of 0x76B0: +0x1E live, +0xC the module accessor; accessor +0x18
   PostureModule, +0x28 WorkModule, +0x50 AttackModule, +0x6C TeamModule, +8 its team id), read from a fighter's
   WorkModule and from an article's (a WorkModule no fighter has: Highway Star's):
   - free-for-all (every player its own team id, the player colours 0 - 3): SELFn / OPP / SLOTn read each one's own;
   - teams (red 0 / blue 1): the slots read their team, OPP the nearest whatever its team;
   - no fighter: empty slots (the table's count), an entry that isn't live, an article's SELF / OPP / ATKHIT, a
     TeamModule of 0: -1;
   - KO'd: a fighter whose entry is live (its dead / rebirth status, still in the table) reads its team; once its
     entry isn't live (out of the match) -1;
   - LASTHIT / ATKHIT (2 / 12) from self's hit records (AttackModule +0x4C on, a hitbox's record list naming slot 2);
   - every read gives the same twice and changes no byte of the fake state (a pure read: rollback-safe); r3 / r4 kept;
   - IDs that aren't ours (0x0F00050F, 0x0F00051B, 0x0F00051D, 0x0F000600 through the game's own read of the
     category-F table; 0x0F000020 / 24 slot positions, 0x0F0002BF slot 1's ACC, 0x0F000500 COSTUME) read in OUT what
     they read in IN, none of them a fault.
3. set_float: a write to TEAM_OF + t is dropped (nothing written, no fault); 0x0F00051B / 0x0F00051D still reach the
   game's own set_float body as in IN (it stores into the category-F table).
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import line_test_cave as LT  # noqa: E402
import team_vars_cave as T  # noqa: E402
import acmd_ext_test  # noqa: E402
from acmd_ext_test import check, w32, run, RET  # noqa: E402
from stage_slot_test import machine  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_FPR1  # noqa: E402

FIGHTERS = 0x1035184C
ENTRY = 0x76B0
FAKE, FAKE_N = 0x30000000, 0x80000       # the fake objects: in 0x10000000 - 0x4FFFFFFF, where the cave's pointer checks
HOLDER, MGR, ENTRIES = FAKE, FAKE + 0x100, FAKE + 0x1000      # want them
ACCS = FAKE + 0x50000                    # accessor s at ACCS + 0x1000 s: +0x400 posture, +0x600 WorkModule, +0x800 team,
ARTICLE_WM = FAKE + 0x5C000              # +0xA00 AttackModule, +0xC00 its hitbox
CATS, CAT_F = FAKE + 0x5D000, FAKE + 0x5E000   # a category table for the set path's game body (category F at +0x3C)
GET_HEADS = (0x0200F628, 0x02F1DBE4, 0x03060880)   # get_float: the base class, the fighters', another class
SET_HEAD = 0x0200F648


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def acc(s):
    return ACCS + 0x1000 * s


def wm(s):
    return acc(s) + 0x600


def setup(mu, players, count=8):
    """players: {slot: (team, x, y, live)}; team None = a TeamModule of 0"""
    mu.mem_write(FAKE, b'\0' * FAKE_N)
    w32(mu, FIGHTERS, HOLDER)
    w32(mu, HOLDER, MGR)
    w32(mu, MGR, ENTRIES)
    w32(mu, MGR + 8, count)
    for s, (team, x, y, live) in players.items():
        e = ENTRIES + ENTRY * s
        w32(mu, e + 4, 0x4A if s == 0 else 0x03)
        mu.mem_write(e + 0x1E, bytes([4 if live else 2]))
        a = acc(s)
        w32(mu, e + 0xC, a)
        w32(mu, a + 0x18, a + 0x400)
        w32(mu, a + 0x28, a + 0x600)
        w32(mu, a + 0x600 + 8, CATS)               # its WorkModule's category table (the game's own get / set)
        w32(mu, a + 0x6C, 0 if team is None else a + 0x800)
        w32(mu, a + 0x400 + 0x10, fbits(x))
        w32(mu, a + 0x400 + 0x14, fbits(y))
        w32(mu, a + 0x400 + 0x60, fbits(1.0))
        if team is not None:
            w32(mu, a + 0x800 + 8, team)
            w32(mu, a + 0x800 + 0x18, team)
            w32(mu, a + 0x800 + 0x28, team)
    w32(mu, CATS + 4 * 0xF, CAT_F)
    w32(mu, CAT_F + 4, CAT_F + 0x10)
    w32(mu, ARTICLE_WM + 8, CATS)


def hit_record(mu, s, victim):
    """self (slot s)'s attack has a hit record naming slot `victim` (AttackModule +0x4C on, one hitbox)"""
    a = acc(s)
    am, hb = a + 0xA00, a + 0xC00
    w32(mu, a + 0x50, am)
    w32(mu, am + 0x4C, 1)
    w32(mu, am + 0x18, 1)
    w32(mu, am + 0x14, hb)
    node = hb + 0x180
    w32(mu, hb + 0x128, node)
    w32(mu, node, hb + 0x124)
    w32(mu, node + 0x18, victim << 16)


def get(mu, wmod, ident, head=GET_HEADS[0]):
    try:
        run(mu, head, RET, {UC_PPC_REG_3: wmod, UC_PPC_REG_4: ident})
    except Exception as e:     # noqa: BLE001
        return ('fault', str(e))
    v = struct.unpack('>d', struct.pack('>Q', mu.reg_read(UC_PPC_REG_FPR1)))[0]
    return round(v, 4), mu.reg_read(UC_PPC_REG_3), mu.reg_read(UC_PPC_REG_4)


def team(mu, wmod, t, head=GET_HEADS[0]):
    r = get(mu, wmod, T.VAR + t, head)
    return r[0] if r[0] != 'fault' else r


def main():
    out, inp = sys.argv[1], sys.argv[2]
    io, oo = K.Image(inp), K.Image(out)
    words, lab, (head, get_prev, set_prev) = T.build(io.w)
    check('OUT holds every word of the build', [hex(a) for a, w in words.items() if oo.w(a) != w], [])
    check('get exit 0x%08X -> tv_get' % T.GET_OTHER, LT.bdecode(T.GET_OTHER, oo.w(T.GET_OTHER)), lab['tv_get'])
    check('set exit 0x%08X -> tv_set' % T.SET_OTHER, LT.bdecode(T.SET_OTHER, oo.w(T.SET_OTHER)), lab['tv_set'])
    check('tv_get goes on to IN\'s get exit (0x%08X)' % get_prev,
          LT.bdecode(lab['tv_get_prev'], oo.w(lab['tv_get_prev'])), LT.bdecode(T.GET_OTHER, io.w(T.GET_OTHER)))
    check('tv_head is the chain\'s common get_float head (0x%08X)' % head,
          LT.bdecode(lab['tv_head'], oo.w(lab['tv_head'])), LT.bdecode(T.GET_BASE, io.w(T.GET_BASE)))
    check('the words changed outside the region are the two exits only',
          sorted(hex(a) for a in words if not T.CAVE <= a < T.LIMIT), sorted([hex(T.GET_OTHER), hex(T.SET_OTHER)]))
    try:
        T.build(oo.w)
        ref = False
    except AssertionError:
        ref = True
    check('a second build over OUT is refused', ref, True)

    mu, mi = machine(out), machine(inp)
    for m in (mu, mi):
        m.mem_map(FAKE, FAKE_N)
    # free-for-all: 4 players, each its own team id (the player colours), slot 0 at x 0
    ffa = {0: (0, 0.0, 0.0, True), 1: (1, 30.0, 0.0, True), 2: (2, -10.0, 0.0, True), 3: (3, 50.0, 5.0, True)}
    setup(mu, ffa, count=4)
    check('FFA, read by slot 0: SLOT1-8_TEAM', [team(mu, wm(0), 3 + s) for s in range(8)],
          [0.0, 1.0, 2.0, 3.0, -1.0, -1.0, -1.0, -1.0])
    check('FFA: SELF_TEAM of each fighter (its own WorkModule)', [team(mu, wm(s), 0) for s in range(4)],
          [0.0, 1.0, 2.0, 3.0])
    check('FFA: OPP_TEAM of slot 0 (nearest: slot 3 at x -10), of slot 1 (nearest: slot 4 at x 50, y 5)',
          (team(mu, wm(0), 1), team(mu, wm(1), 1)), (2.0, 3.0))
    check('FFA: every fighter WorkModule class head gives the same (base / fighters\' / another)',
          [[team(mu, wm(0), t, h) for t in (0, 1, 3, 4, 5, 6)] for h in GET_HEADS],
          [[0.0, 2.0, 0.0, 1.0, 2.0, 3.0]] * 3)
    check('FFA, read by an article (Highway Star\'s WorkModule): SLOT1-4_TEAM, SELF / OPP / LASTHIT / ATKHIT -1',
          ([team(mu, ARTICLE_WM, 3 + s) for s in range(4)], [team(mu, ARTICLE_WM, t) for t in (0, 1, 2, 12)]),
          ([0.0, 1.0, 2.0, 3.0], [-1.0] * 4))
    r = get(mu, wm(2), T.VAR + 4)
    check('r3 / r4 kept for the caller', r[1:], (wm(2), T.VAR + 4))
    before = bytes(mu.mem_read(FAKE, FAKE_N))
    reads = [team(mu, w_, t) for w_ in (wm(0), wm(3), ARTICLE_WM) for t in T.TARGETS]
    again = [team(mu, w_, t) for w_ in (wm(0), wm(3), ARTICLE_WM) for t in T.TARGETS]
    check('every read twice gives the same (deterministic)', again, reads)
    check('no read changes a byte of the fighters\' state', bytes(mu.mem_read(FAKE, FAKE_N)) == before, True)

    # teams: red 0 (slots 0, 2), blue 1 (slots 1, 3); the nearest to slot 0 is its teammate (slot 2)
    tb = {0: (0, 0.0, 0.0, True), 1: (1, 30.0, 0.0, True), 2: (0, -10.0, 0.0, True), 3: (1, 50.0, 5.0, True)}
    setup(mu, tb, count=8)
    check('teams: SLOT1-8_TEAM (red 0 / blue 1, slots 5-8 empty entries)', [team(mu, wm(0), 3 + s) for s in range(8)],
          [0.0, 1.0, 0.0, 1.0, -1.0, -1.0, -1.0, -1.0])
    check('teams: SELF_TEAM, OPP_TEAM of slot 0 (its teammate, the nearest), of slot 1',
          (team(mu, wm(0), 0), team(mu, wm(0), 1), team(mu, wm(1), 0)), (0.0, 0.0, 1.0))
    check('teams, read by an article: SLOT1-4_TEAM', [team(mu, ARTICLE_WM, 3 + s) for s in range(4)],
          [0.0, 1.0, 0.0, 1.0])

    # no fighter / KO'd
    ko = dict(tb)
    ko[3] = (1, 50.0, 5.0, False)                  # out of the match: its entry isn't live
    ko[2] = (None, -10.0, 0.0, True)               # a TeamModule of 0
    setup(mu, ko, count=8)
    check('an entry that isn\'t live (out of the match) reads -1; a TeamModule of 0 reads -1',
          (team(mu, wm(0), 6), team(mu, wm(0), 5)), (-1.0, -1.0))
    check('...the others as before', (team(mu, wm(0), 3), team(mu, wm(0), 4)), (0.0, 1.0))
    check('a not-live fighter\'s own WorkModule: SELF_TEAM -1 (no fighter)', team(mu, wm(3), 0), -1.0)
    setup(mu, tb, count=8)                          # KO'd (its dead / rebirth status), still in the table
    check('KO\'d but in the table (entry live): its team', team(mu, wm(0), 4), 1.0)
    setup(mu, {0: (0, 0.0, 0.0, True)}, count=1)
    check('alone: OPP_TEAM -1, SLOT2_TEAM -1, SELF_TEAM 0',
          (team(mu, wm(0), 1), team(mu, wm(0), 4), team(mu, wm(0), 0)), (-1.0, -1.0, 0.0))

    # last fighter hit / this attack's hit (2 / 12): slot 0's hit record names slot 2
    setup(mu, ffa, count=4)
    hit_record(mu, 0, 2)
    check('LASTHIT_TEAM / ATKHIT_TEAM from the hit record (slot 3: team 2)', (team(mu, wm(0), 2), team(mu, wm(0), 12)),
          (2.0, 2.0))
    w32(mu, acc(0) + 0xA00 + 0x4C, 0)                # records off: target 12 is nobody
    check('ATKHIT_TEAM with the records off: -1', team(mu, wm(0), 12), -1.0)

    # IDs that aren't ours: the same in OUT as in IN
    others = (0x0F00050F, 0x0F00051B, 0x0F00051D, 0x0F000600, 0x0F000020, 0x0F000024, 0x0F0002BF, 0x0F000500)
    for m in (mu, mi):
        setup(m, ffa, count=4)
    for m in (mu, mi):
        for i in others:
            w32(m, CAT_F + 0x10 + 4 * (i & 0xFFFF), fbits(0.25 * (i & 0xFF)))
    got = [get(mu, wm(1), i) for i in others]
    want = [get(mi, wm(1), i) for i in others]
    check('IDs that aren\'t ours read in OUT what they read in IN (%s)' % ', '.join('%08X' % i for i in others), got,
          want)
    check('...none of them a fault', [hex(i) for i, g in zip(others, got) if g[0] == 'fault'], [])
    check('IN has no TEAM_OF: 0x0F000514 there isn\'t SLOT2\'s team', get(mi, wm(1), T.VAR + 4)[0] == 1.0, False)

    # set_float
    for m in (mu, mi):
        setup(m, ffa, count=4)
    before = bytes(mu.mem_read(FAKE, FAKE_N))
    bad = []
    for t in T.TARGETS:
        try:
            run(mu, SET_HEAD, RET, {UC_PPC_REG_3: ARTICLE_WM, UC_PPC_REG_4: T.VAR + t, UC_PPC_REG_FPR1: f2d(7.0)})
        except Exception as e:     # noqa: BLE001
            bad.append((t, str(e)))
    check('a write to TEAM_OF + t is dropped (no fault)', bad, [])
    check('...and writes nothing', bytes(mu.mem_read(FAKE, FAKE_N)) == before, True)
    res = []
    for m in (mu, mi):
        for i in (0x0F00051B, 0x0F00051D):
            run(m, SET_HEAD, RET, {UC_PPC_REG_3: ARTICLE_WM, UC_PPC_REG_4: i, UC_PPC_REG_FPR1: f2d(7.0)})
        res.append([struct.unpack('>I', m.mem_read(CAT_F + 0x10 + 4 * (i & 0xFFFF), 4))[0]
                    for i in (0x0F00051B, 0x0F00051D)])
    check('0x0F00051B / 0x0F00051D reach the game\'s set_float body as in IN (stored in the category-F table)', res,
          [[fbits(7.0)] * 2] * 2)
    print('%d failures' % acmd_ext_test.fails)
    sys.exit(1 if acmd_ext_test.fails else 0)


if __name__ == '__main__':
    main()
