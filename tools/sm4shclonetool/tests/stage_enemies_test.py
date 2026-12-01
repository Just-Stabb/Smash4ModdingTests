#!/usr/bin/env python3
"""(2.11) The stage clones' enemies (stage_enemies.py) in unicorn, on the game's own code around the hooks:

  python3 tools/sm4shclonetool/tests/stage_enemies_test.py PATCHED.rpx

PATCHED: an executable the tool patched with a stage clone whose stage file has enemy spawns (run_all's build 4:
CloneField with a Stalfos spawn (at most 2, every 120 frames, first after 30) and a Plasma Wisp facing left).

Checks:
- A: the game's own test 0x02D9E2C0 - 0x02D9E2F8 (from the stage kind's load) answers 1 for the clone's kinds (both
  forms), still for the vanilla boss stages (0x1C, 8, 0x13, 3), and 0 for another stage kind;
- B: the manager's category store (0x02D99FF8) makes it the clone's (2: sm, the Fortress minions) and leaves another
  stage's as the game chose it; the code after the store runs on (0x02D99FFC);
- C: the battle's load 0x02D9A454 (the game's own function, category 2) sets up the sm accessor (mode 2) and requests
  the clone's kinds' resources (0x02DAE314(mgr + 0x28, kind)), and on another stage requests nothing; the spawns'
  timers start at their first delay;
- D: the manager's update 0x02D9B554 (the game's own function, category 2) makes the spawns' enemies through
  0x02D9BCFC with the create param the stage file gives (kind, 1.0, the place, the facing, the placement), at the first
  delay and every interval, never more than "at most" of a kind alive (the manager's live counts), then runs its own
  step 0x02D9B1A8 every frame; on another stage nothing is made;
- a boss stage (category 1: a Ridley spawn) through the game's own load: the ml accessor (mode 0) and Ridley's
  resources (0x5E); its update (0x02D9B6C4) makes Ridley.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import stage_motion_test as MT  # noqa: E402
from sm4shclonetool import stage_enemies as SE  # noqa: E402
from unicorn import UC_HOOK_CODE  # noqa: E402
from unicorn import ppc_const as P  # noqa: E402

FAILS = []
LOAD, UPDATE = 0x02D9A454, 0x02D9B554
SETTINGS = 0x0300034C                 # (the battle's settings) -> +0x1810 the stage kind (0x02D9A4B0)
STEPS = (0x02D9AEC8, 0x02D98944, 0x02D9B278)


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def f2u(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def main():
    path = sys.argv[1]
    m = MT.M(path)
    from sm4shclonetool import exe as X
    from sm4shclonetool.rpx import Rpx
    base, rec = X.find_marker(Rpx(path))
    stages = rec['registry']['stages']
    clone = next(s for s in stages if s.get('enemies'))
    kind = clone['kind']
    sp = clone['enemies']
    lay = X.layout(base, rec['registry'])
    lo, hi = lay['stage_enemies']
    check('the part is laid out after stage gimmicks (0x%08X-0x%08X) and holds the hooks\' caves' % (lo, hi),
          lo == lay['stage_gimmicks'][1] and hi - lo == SE.SIZE)
    for a, w in SE.SITES:
        word = m.w(a)
        check('hook 0x%08X branches into the part (was 0x%08X)' % (a, w), word != w and lo <= _target(a, word) < hi)

    # ---- A: the game's own test from its stage kind load
    def answer_a(k):
        obj = m.alloc(0x2000)
        m.setw(obj + 0x1810, k)
        m.mu.reg_write(MT.Rg(28), obj)
        stack = MT.STACK - 0x200
        m.mu.reg_write(MT.Rg(1), stack)
        m.setw(stack + 0x24, MT.RET)
        m.mu.reg_write(P.UC_PPC_REG_LR, MT.RET)
        m.mu.emu_start(0x02D9E2C0, MT.RET, count=200)
        return m.r(3)
    check('A: the clone\'s kinds (0x%X, 0x%X) make the enemy manager' % (kind, kind + 1),
          [answer_a(kind), answer_a(kind + 1)], [1, 1])
    check('A: the vanilla boss stages still do (0x1C, 8, 0x13, 3)', [answer_a(k) for k in (0x1C, 8, 0x13, 3)],
          [1, 1, 1, 1])
    other = max(s['kind'] for s in stages) + 2
    check('A: another stage kind doesn\'t (0x15, 0x%X)' % other, [answer_a(0x15), answer_a(other)], [0, 0])

    # ---- B: the category store
    def answer_b(k, game_cat):
        m.setw(SE.STAGE_KIND, k)
        mgr = m.alloc(0x800)
        m.mu.reg_write(MT.Rg(3), mgr)
        m.mu.reg_write(MT.Rg(31), game_cat)
        m.mu.reg_write(MT.Rg(4), 0x10120000)
        m.mu.reg_write(MT.Rg(5), 1)
        m.mu.emu_start(SE.SITE_B, SE.SITE_B + 4, count=200)
        return m.w(mgr + 0x5EC), m.r(31), m.r(4), m.r(5), m.mu.reg_read(P.UC_PPC_REG_PC)
    check('B: on the clone the category is sm (2), r31 too, r4 / r5 kept, back at 0x02D99FFC',
          answer_b(kind, 1), (2, 2, 0x10120000, 1, SE.SITE_B + 4))
    check('B: on another stage the game\'s category is kept', answer_b(0x15, 1)[:2], (1, 1))

    # ---- C: the battle's load (the game's own function)
    reqs, setups = [], []
    m.stub(SE.REQUEST, lambda: reqs.append((m.r(3), m.r(4))))
    m.stub(SE.ACCESSOR_SETUP, lambda: setups.append(m.r(4)))
    sobj = m.alloc(0x2000)
    m.stub(SETTINGS, lambda: sobj)

    def load(k, cat):
        reqs.clear()
        setups.clear()
        m.setw(SE.STAGE_KIND, k)
        m.setw(sobj + 0x1810, k)
        mgr = m.alloc(0x800)
        m.setw(mgr + 0x5EC, cat)
        m.call(LOAD, mgr)
        return mgr
    mgr = load(kind, 2)
    want = sorted({x['kind'] for x in sp})
    check('C: the clone\'s load sets up the sm accessor and requests its kinds %s' % ['0x%X' % k for k in want],
          (setups[:], [k for _a, k in reqs], all(a == mgr + 0x28 for a, _k in reqs)), ([2], want, True))
    timers = lay_timers(m, lo, stages, kind, len(sp))
    check('C: the spawns\' timers start at their first delay', timers, [x['first'] for x in sp])
    load(0x15, 2)
    check('C: another stage\'s load requests nothing', [k for _a, k in reqs], [])

    # ---- D: the manager's update (the game's own function)
    made, rest = [], []

    def spawn():
        p = m.r(4)
        raw = bytes(m.mu.mem_read(p, 0x3C))
        k, var, one, x, y, z, face = struct.unpack('>IIfffff', raw[:0x1C])
        made.append((k, var, round(one, 3), round(x, 3), round(y, 3), round(z, 3), face,
                     struct.unpack('>I', raw[0x20:0x24])[0], m.r(3)))
        return len(made)
    m.stub(SE.SPAWN, spawn)
    m.stub(SE.UPDATE_REST, lambda: rest.append(m.r(3)))
    for a in STEPS:
        m.stub(a, lambda: 0)
    mgr = load(kind, 2)
    alive = {}
    frames = {}

    def run(n, f0=1):
        for f in range(f0, f0 + n):
            for k, c in alive.items():
                m.mu.mem_write(mgr + SE.ALIVE + 2 * k, struct.pack('>H', c))
            before = len(made)
            m.call(UPDATE, mgr)
            for e in made[before:]:
                alive[e[0]] = alive.get(e[0], 0) + 1
                frames.setdefault(e[0], []).append(f)
    run(399)
    st = [x for x in sp if x['name'] == 'Stalfos'][0]
    pw = [x for x in sp if x['name'] == 'PlasmaWisp'][0]
    check('D: the manager\'s own step ran every frame with the manager', (len(rest), set(rest)), (399, {mgr}))
    check('D: Stalfos made at its first delay, then every interval until 2 live (then none)',
          frames.get(0x59), [st['first'], st['first'] + st['interval']])
    check('D: Plasma Wisp: at most 1, made at its first delay', frames.get(0x57), [pw['first']])
    e = [x for x in made if x[0] == 0x59][0]
    check('D: Stalfos\'s create param: kind, variation 0, 1.0, the place, facing right, placement 1 (to the ground), '
          'the manager', e, (0x59, 0, 1.0, round(st['x'], 3), round(st['y'], 3), 0.0, 1.0, 1, mgr))
    e = [x for x in made if x[0] == 0x57][0]
    check('D: Plasma Wisp\'s: facing left, placement 2 (where given)', (e[6], e[7]), (-1.0, 2))
    alive[0x59] = 1                       # one died: one more comes (its timer has run out), then no more
    f0 = len(made)
    run(st['interval'] * 2 + 2, 400)
    check('D: after one died, one more Stalfos (2 live again), then none', [x[0] for x in made[f0:]], [0x59])
    made.clear()
    mgr2 = load(0x15, 2)
    for f in range(200):
        m.call(UPDATE, mgr2)
    check('D: on another stage nothing is made', made, [])

    # ---- a boss stage (category 1): the part made again for a registry with one more clone, a Ridley spawn
    boss = next((s for s in stages if s.get('enemies') and s is not clone), None)
    if boss is None:
        boss = {'name': 'BossField', 'cosmetic': 0, 'kind': max(s['kind'] for s in stages) + 2,
                'enemies': [{'index': 1, 'name': 'Ridley', 'kind': 0x5E, 'x': 0.0, 'y': 80.0, 'facing': 1.0,
                             'interval': 900, 'max': 1, 'first': 60}]}
        orig = dict(SE.SITES)
        words, _info = SE.build(lambda a: orig.get(a, m.w(a)), stages + [boss], lo, hi)
        for a, w in words.items():
            m.setw(a, w)
        for a in list(words):                # the emulator's translated code of the changed words dropped
            m.mu.ctl_remove_cache(a & ~0xFFF, (a & ~0xFFF) + 0x1000)
    if boss is not None:
        bmgr = load(boss['kind'], 1)
        check('C (ml): the boss clone\'s load sets up the ml accessor (mode 0) and requests Ridley (0x5E)',
              (setups[:], [k for _a, k in reqs]), ([0], [0x5E]))
        made.clear()
        for f in range(boss['enemies'][0]['first'] + 2):
            m.call(UPDATE, bmgr)
        check('D (ml): its update (0x02D9B6C4) makes Ridley at its first delay, where given (placement 2)',
              [(x[0], x[7]) for x in made], [(0x5E, 2)])

    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


def _target(a, w):
    if (w >> 26) == 18:
        li = w & 0x03FFFFFC
        if li & 0x02000000:
            li -= 0x04000000
        return (a + li) & 0xFFFFFFFF
    if (w >> 26) == 16:
        bd = w & 0xFFFC
        if bd & 0x8000:
            bd -= 0x10000
        return (a + bd) & 0xFFFFFFFF
    return 0


def lay_timers(m, lo, stages, kind, n):
    """the stage kind's spawn timers (the part's 'timers' words at its row's first spawn)"""
    table = SE.rows(stages)
    a = SE.assemble(table, lo)
    first = 0
    for k, _c, sp in table:
        if k == kind:
            break
        first += len(sp)
    t = a.labels['timers'] + 4 * first
    return [m.w(t + 4 * i) for i in range(n)]


if __name__ == '__main__':
    main()
