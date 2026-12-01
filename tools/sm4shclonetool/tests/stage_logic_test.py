#!/usr/bin/env python3
"""(2.10) The stage logic interpreter (stage_logic_asm.py, at +0x2800 of stage_gimmicks' part) in unicorn, on the game's
own code: programs written as Sm4shEasyStageEditor 1.11 writes them (general points `_tag_LGCnnnn`), validated at the
setup and run each frame by the stage update's hook, with example rule sets: a platform that falls every 10 seconds, a
lava floor (a hurting damage shape and its part) that switches on when someone enters an area, a switch (stand in an
area 2 seconds: an animation plays for 3 seconds), random numbers from the battle's own generator, the match's sudden
death, hazards' values set, collision switched off and on, the rules' modes, and programs the setup refuses.

  python3 tools/sm4shclonetool/tests/stage_logic_test.py PATCHED.rpx

PATCHED: an executable the tool patched with at least one stage clone (run_all's build 3). The machine is
stage_anim_test's (stage_hazards_test's battle object world and recorders, the models' paired-single primitives stood
in for) with the battle settings' getter 0x02FFFF4C stood in for (its +0x14 word the test's: the sudden death bit).
The battle's random numbers are the game's own (0x02AB9AA8 on RNG instance 0, 0x105759C0, seeded by the test); the
stage update, the grounds, the falling platform, GconArea's contact readers, the model calls, StageBase's attack fill
and as_set_attack_data's caller run as the game's code; the gimmicks' on / off (0x03133DFC / 0x03133DAC) and the attack
set (0x031343CC) are recorded, as in stage_hazards_test.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import stage_motion_test as MT  # noqa: E402
import stage_hazards_test as HT  # noqa: E402
import stage_anim_test as AT  # noqa: E402
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import stage_gimmicks as G  # noqa: E402
from sm4shclonetool import stage_logic_asm as LG  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402

FAILS = []
RNG = 0x105759C0
SEED = (0x12345678, 0x9ABCDEF0, 0x0F1E2D3C, 0x4B5A6978)
AREA_VT = 0x10167AEC


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class _L(object):
    def __init__(self, path):
        self._base_init(path)
        self.settings = self.alloc(0x40)
        self.stub(LG.SETTINGS, lambda: self.settings)

    def seed(self, s=SEED):
        for i, v in enumerate(s):
            self.setw(self.ga(RNG) + 4 * i, v)

    def rng(self):
        return [self.w(self.ga(RNG) + 4 * i) for i in range(4)]

    def program(self, instrs, name='Logic'):
        return [self.elem(t, 4, (x, y, z)) for t, x, y, z in LG.encode(instrs, name)]


def machine(base):
    A = AT.machine(base)

    class B(A):
        pass
    for k, v in list(_L.__dict__.items()):
        if not k.startswith('__') or k == '__init__':
            setattr(B, k, v)
    B._base_init = A.__init__
    return B


def xorshift(s, n):
    """0x02AB9AA8(n): the battle RNG's step (instance 0) and the result % n"""
    x, y, z, w = s
    t = (x ^ (x << 11)) & 0xFFFFFFFF
    w2 = (w ^ (w >> 19) ^ t ^ (t >> 8)) & 0xFFFFFFFF
    return [y, z, w, w2], w2 % n


def status(m, e):
    v = m.w(e + G.ST)
    return v & 0xFF if (v >> 8) == G.MAGIC >> 8 else None


def main():
    patched = sys.argv[1]
    base, rec = X.find_marker(Rpx(patched))
    reg = rec['registry']
    n = len(reg['stages'])
    first = G.FIRST_KIND
    m = machine(HT.M)(patched)
    lay = X.layout(base, reg)
    lo, hi = lay['stage_gimmicks']
    from ppcasm import Asm
    link = X.layout(0x04B78000, reg)['stage_gimmicks'][0]
    asm = Asm(link)
    asm.asm(G.source(2 * n))
    L = {k: v - link + lo for k, v in asm.labels.items()}
    used = 4 * len(asm.words())
    check('the stage gimmicks part: 0x%X bytes (2.9: 0x3000), 2.9\'s code where it was (to 0x26D4), the logic at '
          '+0x2800 (to 0x%X), the kinds part right after' % (G.SIZE, used),
          (hi - lo, L['pad_from'] - lo, L['extras'] - lo, L['pad2_from'] - lo, L['logic'] - lo, used <= hi - lo,
           lay['kinds'][0] == hi), (0x4000, 0x1FB0, 0x2000, 0x26D4, LG.LOGIC_AT, True, True))

    def target(a):
        w = m.w(a)
        if w >> 26 == 18:
            off = w & 0x03FFFFFC
            return a + (off - 0x04000000 if off & 0x02000000 else off)
        if w >> 26 == 16:
            off = w & 0xFFFC
            return a + (off - 0x10000 if off & 0x8000 else off)
        return None
    words = [('xr_point\'s bnelr after the tornado tag', L['xr_point'] + 0x10, 'lg_point'),
             ('the tick\'s bne tk_l after the tornado tag', L['t_stp'] - 4 * 3, 'lg_tk'),
             ('the spring\'s start', L['sp_out'] - 4, 'lg_rs30'), ('the water\'s start', L['w_out'] - 4, 'lg_rs30'),
             ('the conveyor / wind\'s start', L['th_out'] - 4, 'lg_rs27'),
             ('the hurting shapes\' start', L['hu_out'] - 4, 'lg_rs27')]
    check('the six words of 2.6 - 2.9 that reach the logic: %s' % ', '.join(w[0] for w in words),
          [target(a) for _t, a, _l in words], [L[lab] for _t, _a, lab in words])
    m.manager()

    # ---- example 1: a platform that falls every 10 seconds (a 1.8 falling platform set off by a rule)
    hf = m.ground(MT.REL, (0.0, 60.0))
    lf = m.link('fplat', [hf])
    sk = m.skeleton(1)
    mf = m.model('fplat', sk)
    m.setw(mf + 0x118, 0x000C0000)
    shapes = [m.elem('_tag_FAL0001_fplat', 3, (-12.0, 12.0, 58.0, 62.0))]
    points = [m.elem('_tag_FAL0001', 4, (60.0, 120.0, 3.0))] + m.program([
        (1, 0, 0, 0, 'Falls every 10 s'), (10, 1, 10.0), (36, 0, 10001.0)])
    st = m.lvd_stage(first, shapes, points, links=[lf], models=[mf])
    res, kept = m.setup(st)
    P = m.elems(st, G.POINTS)
    head = P['_tag_LGC0001_Logic']
    check('example 1 set up: the program\'s header valid (status 1, N 4), each point validated (status 1); the '
          'setup\'s result and r26-r31 kept', (status(m, head), m.w(head + G.ST_SET),
                                               [status(m, P[t]) for t in sorted(P) if t.startswith('_tag_LGC')],
                                               res, kept), (1, 4, [1, 1, 1, 1], 0x1234ABCD, True))
    e_fal = m.elems(st, G.SHAPES)['_tag_FAL0001_fplat']
    starts, last = [], 0
    for f in range(1, 1300):
        m.update(st)
        s = m.w(e_fal + G.ST) & 0xFF
        if s == 1 and last == 0:
            starts.append(f)
        last = s
    check('example 1: the falling platform set off every 600 frames (the rule at the 600th / 1200th update, the '
          'platform the frame after: it is ticked before the program), back at rest between (its return 120)',
          starts, [601, 1201])
    check('example 1: the match time the program counts (frames at the stage update\'s rate)',
          round(m.fl(head + G.ST_T), 1), 1299.0)

    # ---- example 2: a lava floor that switches on when someone enters an area
    dl = m.alloc(0x40)
    ll = m.link('lava', [])
    m.setw(ll + G.L_DMGER, dl)
    ml = m.model('lava', sk)
    m.setw(ml + 0x118, 0x000C0000)
    shapes = [m.elem('_tag_ARE0001_Area', 3, (-30.0, 30.0, 0.0, 20.0))]
    points = [m.elem('_tag_HRT0001_lava', 4, (20.0, 60.0, 80.0))] + m.program([
        (1, 2, 0, 0, 'Lava off at the start'), (10, 0, 0.0), (32, 0, 70001.0), (31, 0, 0, 0, 'lava'),
        (1, 0, 0, 0, 'Lava on when someone enters'), (12, 0, 1.0), (32, 1, 70001.0), (31, 1, 0, 0, 'lava')])
    st = m.lvd_stage(first, shapes, points, links=[ll], models=[ml])
    nb = len(m.bos)
    m.setup(st)
    P, S = m.elems(st, G.POINTS), m.elems(st, G.SHAPES)
    e_hrt, e_are = P['_tag_HRT0001_lava'], S['_tag_ARE0001_Area']
    gim = m.w(e_hrt + G.ST_OBJ)
    check('example 2: the hurting shapes\' gimmick kept in their point by 2.7\'s start (lg_rs27: +0x2C, the magic)',
          (gim != 0, status(m, e_hrt)), (True, 0))
    area = m.w(e_are + G.ST_OBJ)
    mod = [b['mod'] for b in m.bos[nb:] if b['bo'] == m.w(area + 0xC)][0]

    def touch(ids):
        arr = mod + 0x208
        for i, oid in enumerate(ids):
            m.mu.mem_write(arr + 0x18 * i, bytes(0x18))
            m.setw(arr + 0x18 * i + 4, oid)
        m.setw(mod + 0x200, arr)
        m.setw(mod + 0x1FC, len(ids))
    touch([])
    m.rec['gim_off'][:] = []
    m.rec['activate'][:] = []
    m.update(st)
    off1 = ([x[0][0] for x in m.rec['gim_off']], (m.w(ml + 0x118) >> 19) & 1)
    m.update(st, 30)
    check('example 2: the first frame (once a match): the lava\'s gimmick off (0x03133DFC: Delfino Plaza\'s water\'s '
          'call) and its part hidden; nothing more for 30 frames', (off1, len(m.rec['gim_off'])), (([gim], 0), 1))
    touch([AT.ITEM_ID])
    m.update(st)
    a0 = len(m.rec['activate'])
    touch([AT.FIGHTER_ID])
    m.update(st)
    a1 = ([x[0][0] for x in m.rec['activate']], (m.w(ml + 0x118) >> 19) & 1)
    m.update(st, 10)
    check('example 2: an item in the area: nothing; a fighter: the lava on (0x03133DAC, its gimmick) and its part '
          'shown, once (each time it becomes true: not again while the fighter stays)', (a0, a1,
                                                                                          len(m.rec['activate'])),
          (0, ([gim], 1), 1))

    # ---- example 3: a switch: stand in the area 2 s and an animation plays for 3 s (variables, timers, animations)
    ma = m.anim_model('dyr_door', 400)
    shapes = [m.elem('_tag_ARE0001_Area', 3, (-30.0, 30.0, 0.0, 20.0))]
    points = [m.elem('_tag_ANM0001_dyr_door', 4, (7.0, 0.0, 0.0))] + m.program([
        (2, 0, 1.0, 0.0), (3, 0, 1.0, 0.0),
        (1, 1, 0, 0, 'Count while someone stands'), (12, 0, 1.0), (34, 1, 1.0, 1.0),
        (1, 0, 0, 0, 'Open'), (16, 5, 1.0, 120.0), (35, 0, 1.0, 3.0), (30, 2, 1.0), (34, 0, 1.0, 0.0),
        (1, 0, 0, 0, 'Close'), (11, 0, 1.0), (30, 1, 1.0)])
    st = m.lvd_stage(first, shapes, points, models=[ma])
    nb = len(m.bos)
    m.setup(st)
    P, S = m.elems(st, G.POINTS), m.elems(st, G.SHAPES)
    e_anm = P['_tag_ANM0001_dyr_door']
    var, tmr = P['_tag_LGC0002'], P['_tag_LGC0003']
    area = m.w(S['_tag_ARE0001_Area'] + G.ST_OBJ)
    mod = [b['mod'] for b in m.bos[nb:] if b['bo'] == m.w(area + 0xC)][0]
    touch([AT.FIGHTER_ID])
    m.tick(st, [ma], 119)
    s1 = (round(m.fl(var + G.ST_T)), status(m, e_anm), m.frame_of(ma))
    m.tick(st, [ma])
    s2 = (round(m.fl(var + G.ST_T)), status(m, e_anm), m.frame_of(ma), round(m.fl(tmr + G.ST_T)),
          m.mu.mem_read(tmr + G.ST_FLAG, 1)[0])
    touch([])
    m.tick(st, [ma], 100)
    s3 = (status(m, e_anm), m.frame_of(ma))
    m.tick(st, [ma], 80)
    s4 = (status(m, e_anm), m.frame_of(ma), m.w(ma + 0x118) >> 31, m.mu.mem_read(tmr + G.ST_FLAG, 1)[0])
    m.tick(st, [ma], 20)
    check('example 3: a fighter in the area 119 frames: the variable 119, the animation (event 7: started by the logic) '
          'waiting at frame 0; the 120th: the variable back to 0, the timer started (180 frames), the animation '
          'restarted (state 2, frame 0); 100 frames later playing (frame 100); the timer out at 180: the animation '
          'stopped where it was (frame 180: the models are updated before the stage, so it played that frame; held: +0x118 '
          'bit 31, state 1), 20 frames later still there',
          (s1, s2, s3, s4, m.frame_of(ma)), ((119, 1, 0.0), (0, 2, 0.0, 180, 1), (2, 100.0), (1, 180.0, 1, 0), 180.0))

    # ---- random numbers: the battle's own, deterministic
    def coin(seed):
        prog = m.program([(2, 0, 2.0, 0.0), (2, 0, 3.0, 0.0),
                          (1, 1, 0, 0, 'Heads'), (10, 0, 0.0), (17, 0, 50.0), (34, 1, 2.0, 1.0),
                          (1, 2, 0, 0, 'A number'), (10, 0, 0.0), (34, 2, 3.0, 10.0)])
        st = m.lvd_stage(first, (), prog)
        m.setup(st)
        m.seed(seed)
        m.update(st, 200)
        P = m.elems(st, G.POINTS)
        return round(m.fl(P['_tag_LGC0002'] + G.ST_T)), round(m.fl(P['_tag_LGC0003'] + G.ST_T)), m.rng()
    got1, got2 = coin(SEED), coin(SEED)
    s, heads = list(SEED), 0
    for f in range(200):
        s, r = xorshift(s, 100)
        heads += r < 50
        if f == 0:
            s, num = xorshift(s, 10)
    check('random: 200 frames of a 50 %% chance from the battle\'s generator (0x02AB9AA8 on 0x105759C0, seeded): %d '
          'heads and a number %d, as the generator\'s own steps give them, the generator stepped once a draw (201 '
          'draws); the same again from the same seed' % (heads, num), (got1, got2 == got1), ((heads, num, s), True))

    # ---- the match's state, NOT, collision off / on, hazards' values
    h2 = m.ground(MT.REL, (0.0, 0.0))
    l2 = m.link('bridge', [h2])
    msd = m.model('sd', sk)
    m.setw(msd + 0x118, 0x000C0000)
    shapes = [m.elem('_tag_CNV0001_Belt', 3, (-50.0, 50.0, 0.0, 10.0)),
              m.elem('_tag_WND0001_Gust', 3, (-100.0, 100.0, 20.0, 120.0)),
              m.elem('_tag_SPR0001_Spring', 3, (-12.0, 12.0, 0.0, 8.0)),
              m.elem('_tag_WND0002_Back', 3, (-100.0, 100.0, 20.0, 120.0))]
    points = [m.elem('_tag_CNV0001', 4, (1.0, 0.0, 0.0)), m.elem('_tag_WND0001', 4, (2.0, 30.0, 0.0)),
              m.elem('_tag_WND0002', 4, (-2.0, 30.0, 0.0)),
              m.elem('_tag_HRT0001_lava', 4, (20.0, 60.0, 80.0))] + m.program([
        (1, 1, 0, 0, 'Sudden death'), (18, 0), (31, 1, 0, 0, 'sd'), (31, 2, 0, 0, 'bridge'),
        (1, 1, 0, 0, 'Not sudden death'), (18, 500), (31, 0, 0, 0, 'sd'), (31, 3, 0, 0, 'bridge'),
        (1, 2, 0, 0, 'Values'), (10, 0, 0.0), (33, 0, 50001.0, -2.0), (33, 1, 60001.0, 45.0), (33, 0, 60001.0, 3.0),
        (33, 3, 80001.0, 5.0), (33, 2, 70001.0, 30.0)])
    st = m.lvd_stage(first, shapes, points, links=[l2, ll], models=[msd])
    m.setup(st)
    S, P = m.elems(st, G.SHAPES), m.elems(st, G.POINTS)
    g_h2 = m.w(h2)
    m.rec['set_attack'][:] = []
    m.update(st)
    v0 = ((m.w(msd + 0x118) >> 19) & 1, m.mu.mem_read(g_h2 + 0x72, 1)[0])
    m.setw(m.settings + 0x14, LG.SUDDEN_BIT)
    m.update(st)
    v1 = ((m.w(msd + 0x118) >> 19) & 1, m.mu.mem_read(g_h2 + 0x72, 1)[0])
    m.setw(m.settings + 0x14, 0)
    m.update(st)
    v2 = ((m.w(msd + 0x118) >> 19) & 1, m.mu.mem_read(g_h2 + 0x72, 1)[0])
    check('the match\'s state: not sudden death: the part hidden, the bridge\'s collision on; sudden death (the battle '
          'settings\' +0x14 bit 0x00100000, as Mario Maker\'s course reads it): shown, collision off (0x0315EDD8); '
          'back', (v0, v1, v2), ((0, 1), (1, 0), (0, 1)))
    cnv = m.w(S['_tag_CNV0001_Belt'] + G.ST_OBJ)
    wnd = m.w(S['_tag_WND0001_Gust'] + G.ST_OBJ)
    spr = m.w(S['_tag_SPR0001_Spring'] + G.ST_OBJ)
    sa = m.rec['set_attack']
    atk = None
    if sa:
        a = sa[-1][2]
        atk = (round(struct.unpack_from('>f', a, 0x18)[0], 3),) + struct.unpack_from('>2i', a, 0x20)
    check('2.7\'s wind with a negative strength still turned the other way (its angle + 180: 2.7\'s constant, which '
          '2.10\'s code must not change)', m.third(m.w(S['_tag_WND0002_Back'] + G.ST_OBJ))[1:4], (2, 2.0, 210.0))
    check('hazards\' values (once, the first frame): the conveyor speed 2 to the left (its third area: speed +0x184 2, '
          'angle 180), the wind at 45 degrees with strength 3, the spring\'s power 5 (+0xAC), the hurting shapes\' '
          'damage 30 (their attack set again: angle 60, growth 80 from their point)',
          (m.third(cnv)[1:4], m.third(wnd)[1:4], round(m.fl(spr + G.SPRING_POWER), 3), atk),
          ((4, 2.0, 180.0), (2, 3.0, 45.0), 5.0, (30.0, 60, 80)))

    # ---- the modes: each time it becomes true / every frame while true / once a match; NOT
    shapes = [m.elem('_tag_ARE0001_Area', 3, (-30.0, 30.0, 0.0, 20.0))]
    prog = m.program([(2, 0, 1.0), (2, 0, 2.0), (2, 0, 3.0), (2, 0, 4.0),
                      (1, 0, 0, 0, 'Edge'), (12, 0, 1.0), (34, 1, 1.0, 1.0),
                      (1, 1, 0, 0, 'While'), (12, 0, 1.0), (34, 1, 2.0, 1.0),
                      (1, 2, 0, 0, 'Once'), (12, 0, 1.0), (34, 1, 3.0, 1.0),
                      (1, 1, 0, 0, 'While not'), (12, 500, 1.0), (34, 1, 4.0, 1.0)])
    st = m.lvd_stage(first, shapes, prog)
    nb = len(m.bos)
    m.setup(st)
    S, P = m.elems(st, G.SHAPES), m.elems(st, G.POINTS)
    area = m.w(S['_tag_ARE0001_Area'] + G.ST_OBJ)
    mod = [b['mod'] for b in m.bos[nb:] if b['bo'] == m.w(area + 0xC)][0]
    for ids, k in (([], 5), ([AT.FIGHTER_ID], 10), ([], 5), ([AT.FIGHTER_ID], 10)):
        touch(ids)
        m.update(st, k)
    vals = [round(m.fl(P['_tag_LGC%04d' % i] + G.ST_T)) for i in (2, 3, 4, 5)]
    check('the modes over 5 frames out, 10 in, 5 out, 10 in: each time it becomes true 2, every frame while true 20, '
          'once a match 1, every frame while NOT 10', vals, [2, 20, 1, 10])

    # ---- the setup refuses: programs that don't run, references that are missing
    def run_prog(instrs, shapes=(), header=None, drop=None):
        pts = LG.encode(instrs)
        if header is not None:
            pts[0] = (pts[0][0], pts[0][1], float(header), 0.0)
        if drop is not None:
            pts.pop(drop)
        st = m.lvd_stage(first, shapes, [m.elem(t, 4, (x, y, z)) for t, x, y, z in pts])
        m.setup(st)
        m.update(st, 3)
        P = m.elems(st, G.POINTS)
        return st, P, status(m, P['_tag_LGC0001_Logic'])
    ok_prog = [(2, 0, 1.0), (1, 1), (10, 0, 0.0), (34, 1, 1.0, 1.0)]
    bad = {'the header\'s count one more than its points': dict(instrs=ok_prog, header=6),
           'a point missing (the numbers not in order)': dict(instrs=ok_prog, drop=2),
           'a condition after an action': dict(instrs=[(1, 1), (34, 1, 1.0, 1.0), (10, 0, 0.0)]),
           'a variable declared after a rule': dict(instrs=[(1, 1), (10, 0, 0.0), (2, 0, 1.0)]),
           'an action before any rule': dict(instrs=[(34, 1, 1.0, 1.0)]),
           'an unknown instruction (99)': dict(instrs=[(1, 1), (99, 0)]),
           'a variant past the instruction\'s (part 6)': dict(instrs=[(1, 1), (31, 6, 0, 0, 'x')]),
           '128 instructions after the header (129: past MAX_INSTR)': dict(
               instrs=[(2, 0, 1.0), (1, 1)] + [(34, 1, 1.0, 1.0)] * 126)}
    got = {}
    for k, kw in bad.items():
        _st, P, s = run_prog(**kw)
        got[k] = (s, round(m.fl(P['_tag_LGC0002'] + G.ST_T)) if '_tag_LGC0002' in P else None)
    check('the setup refuses a program that isn\'t one the interpreter takes (the header\'s status 0xFF: nothing runs; '
          'no variable counted): %s' % '; '.join(bad), list(got.values()),
          [(0xFF, 0 if k != 'a point missing (the numbers not in order)' else 0) for k in bad])
    _st, P, s = run_prog([(2, 0, 1.0), (1, 1)] + [(34, 1, 1.0, 1.0)] * 125)
    check('128 points (MAX_INSTR, the header included): runs (125 adds a frame, 3 frames)',
          (s, round(m.fl(P['_tag_LGC0002'] + G.ST_T))), (1, 375))
    # its cost each frame: the instructions run in the part (the interpreter and what it calls there)
    cnt = [0]
    hk = m.mu.hook_add(MT.UC_HOOK_CODE, lambda uc, a, sz, u: cnt.__setitem__(0, cnt[0] + 1), begin=lo, end=hi)
    m.update(_st)
    m.mu.hook_del(hk)
    print('     (a frame of the 128-point program: %d instructions in the part)' % cnt[0])
    check('bounded: a frame of the largest program (128 points) runs under 25000 instructions in the part, the '
          'tick\'s walk over the stage\'s elements included (no loops but the one pass and the tick\'s)', cnt[0] < 25000)
    _st, P, s = run_prog([(2, 0, 1.0), (1, 1, 0, 0), (12, 0, 9.0), (34, 1, 1.0, 1.0),
                          (1, 1), (10, 0, 0.0), (34, 1, 1.0, 10.0),
                          (1, 1), (31, 0, 0, 0, 'nosuchpart'), (34, 1, 1.0, 100.0),
                          (1, 1), (36, 0, 10009.0), (34, 1, 1.0, 1000.0)])
    check('missing references: area 9, a part named nothing on the stage, falling platform 9: those instructions off '
          '(0xFF) with their rules (2), the program and the other rule run (10 a frame, 3 frames)',
          (s, [status(m, next(e for t, e in P.items() if t.startswith('_tag_LGC%04d' % i)))
               for i in (3, 4, 6, 9, 10, 12, 13)],
           round(m.fl(P['_tag_LGC0002'] + G.ST_T))), (1, [2, 0xFF, 1, 2, 0xFF, 2, 0xFF], 30))

    # ---- vanilla kinds and kinds past the tool's: nothing
    for kind in (0x15, 0x7F, first + 2 * n):
        st = m.lvd_stage(kind, (), m.program(ok_prog))
        r = m.setup(st, r3=0x0BADF00D)
        m.update(st, 2)
        P = m.elems(st, G.POINTS)
        check('kind 0x%X: no setup (no state written), nothing run' % kind,
              (r, m.w(P['_tag_LGC0001_Logic'] + G.ST), m.w(P['_tag_LGC0002'] + G.ST_T)), ((0x0BADF00D, True), 0, 0))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
