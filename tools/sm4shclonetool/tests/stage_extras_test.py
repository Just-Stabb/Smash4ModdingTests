#!/usr/bin/env python3
"""(2.9) Stage extras (stage_extras_asm.py, at +0x2000 of stage_gimmicks' part) in unicorn, on the game's own code:
Hyrule Castle 64's tornado made on a stage clone with its own classes (the manager 0x023E9170, its update 0x023EA54C,
its destructor 0x023E7FD8, the twister 0x023E8C94 with its event area 0x1F and its message handler 0x023EB05C), the
fighter's tornado status reading the stage clones as Hyrule Castle 64, animation events that restart, the item area
event.

  python3 tools/sm4shclonetool/tests/stage_extras_test.py PATCHED.rpx

PATCHED: an executable the tool patched with at least one stage clone (run_all's build 3). The machine is
stage_anim_test's (stage_hazards_test's battle object world and recorders, the models' paired-single primitives stood
in for) with, in addition: operator delete's heap free 0x03374548 (recorded), the camera-range object of the manager
(0x02AB8xxx: its paired-single maths and the camera manager it registers with; recorded), the sound calls 0x031252EC /
0x03125470 / 0x0312539C, the twister's message-delegate registration 0x02A88654 and the game's random 0x02AB9A60 /
0x02AB9AA8 (the test's values), the OS mutex's thunks 0x02008984 / 0x020089A4 / 0x020089C4. Hyrule Castle 64's manager, segments, models holder, twister, its event area, its
message handler and the fighter-side stage-kind reads run as the game's code.

Checks: the part's room (0x3000; 2.9's code at +0x2000, 2.8's words where they were); the setup (the params block
from the points as Hyrule's stdat makes it, the manager and its twister, the event area 0x1F); the manager's states
over frames (waiting its random time, a segment picked, the models appearing, the tornado active and moving along the
segment, leaving, waiting again); the twister answering a held fighter (0x35: its place on the circle, rising) and the
launch (0x37: the launch values); the destructor hook (0x023E7FD8 and the params freed); the fighter's three reads;
restarting animations (an area touched again, every y seconds); the item area event; vanilla kinds.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import stage_motion_test as MT  # noqa: E402
import stage_hazards_test as HT  # noqa: E402
import stage_gimmicks_test as GT  # noqa: E402
import stage_anim_test as AT  # noqa: E402
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import stage_gimmicks as G  # noqa: E402
from sm4shclonetool import stage_extras_asm as EX  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402

FAILS = []
TWISTER_VT = 0x10058598                 # the twister's class vtable (+0x30)
TW_MSG = 0x023EB05C                     # its message handler (0x34 / 0x35 / 0x37 / 0x38)
FREE = 0x03374548
FREE2 = 0x03376198                      # the other allocator's free (0x03376098's: the manager's lists)
CLEAR = 0x03400780                      # (dest, n) zeroed (its import: not run)
BZERO = 0x04ADFE84                      # (dest, n) zeroed: memset's thunk (its import not run; the manager's buffers)
RANDOM_F, RANDOM_I = 0x02AB9A60, 0x02AB9AA8
QUIET29 = (0x031252EC, 0x03125470, 0x0312539C, 0x02A88654,       # sounds, the message delegate's registration
           0x02AB867C, 0x02AB8BDC, 0x02AB8918, 0x02AB8B3C, 0x02AB89E0, 0x02AB8970,   # the camera-range object
           0x03159248,                  # a model's world matrix (paired-single maths)
           0x02008984, 0x020089A4, 0x020089C4)   # the OS mutex's thunks (init / lock / unlock: absolute jumps into
                                                 # the imports, which a console's loader binds)
NAMES = ('dyr_twister_set', 'stc_twister_p_set', 'stc_twister_stone_set')
# test values in Hyrule's stdat order (stage_gimmicks.TORNADO): waits 100-200, active 300-400, speed 2, ... hold 30,
# offset 5, spin 0.25, period 20, radius 12, height 40, launch 3 1 4 1 5
VALUES = [100.0, 200.0, 300.0, 400.0, 2.0, 60.0, 30.0, 5.0, 0.25, 20.0, 12.0, 40.0, 3.0, 1.0, 4.0, 1.0, 5.0,
          0.0, 0.0, 0.0, 0.0, 0.0]
AREA = [-10.0, 0.0, 10.0, 0.0, 0.0, 30.0]


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class _B(object):
    def __init__(self, path):
        quiet = HT.QUIET
        HT.QUIET = tuple(quiet) + tuple(a for a in QUIET29 if a not in quiet)
        try:
            self._base_init(path)
        finally:
            HT.QUIET = quiet
        self.freed = []
        self.stub(FREE, lambda: self.freed.append(self.r(3)) and None)
        self.stub(FREE2, lambda: self.freed.append(self.r(4)) and None)
        self.rnd = 0x80000000           # 0x02AB9A60: a random word (the callers make it a fraction: x 2^-32)
        self.rndi = 0
        self.stub(RANDOM_F, lambda: self.rnd)
        self.stub(RANDOM_I, lambda: self.rndi)
        def bzero():
            self.mu.mem_write(self.r(3), bytes(self.r(4)))
            return self.r(3)
        self.stub(BZERO, bzero)

        def clear():
            self.mu.mem_write(self.r(3), bytes(self.r(4)))
        self.stub(CLEAR, clear)
        self.deleted = []
        self.mu.hook_add(MT.UC_HOOK_CODE, lambda uc, a, s, u: self.deleted.append(self.r(3)),
                         begin=EX.TW_DELETE, end=EX.TW_DELETE)

    def tw_points(self, values=VALUES, area=AREA, segs=((-50.0, 0.0, 50.0, 0.0, 0.0, 0.0),)):
        vals = list(values) + list(area) + [0.0, 0.0]
        pts = [self.elem('_tag_TWV%04d' % (k + 1), 4, tuple(vals[3 * k:3 * k + 3])) for k in range(10)]
        for k, s in enumerate(segs):
            pts.append(self.elem('_tag_TWA%04d' % (k + 1), 4, (s[0], s[1], s[4])))
            pts.append(self.elem('_tag_TWB%04d' % (k + 1), 4, (s[2], s[3], s[5])))
        return pts


def hyrule_stdat(data):
    """(segments [(x0, y0, x1, y1, a, b)], area [6], values [22]) of a Hyrule64_f_stdat.bin: its typed values (7 a
    float, 0x20 a list and its count) as its deserializer 0x023E7DA4 reads them (formats 0x10057FE0 / E3 / E8: 6, 2,
    22 words)"""
    o, tk = 8, []
    while o < len(data):
        t = data[o]
        if t in (5, 6, 7, 0x20):
            tk.append((t, struct.unpack('>f' if t == 7 else '>I', data[o + 1:o + 5])[0]))
            o += 5
        else:
            raise ValueError('type 0x%X at 0x%X' % (t, o))
    i, out = 0, []
    for w in (6, 2):
        n = tk[i][1]
        i += 1
        out.append([tuple(float(tk[i + k * w + j][1]) for j in range(w)) for k in range(n)])
        i += n * w
    return out[0], [c for p in out[1] for c in p], [float(v) for _t, v in tk[i:i + 22]]


def machine(base):
    A = AT.machine(base)

    class B(A):
        pass
    for k, v in list(_B.__dict__.items()):
        if not k.startswith('__') or k == '__init__':
            setattr(B, k, v)
    B._base_init = A.__init__
    return B


def state(m, e):
    return AT.state(m, e)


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
    link = X.layout(0x04B78000, reg)['stage_gimmicks'][0]         # (its link place: a relocated image's base is out
    asm = Asm(link)                                               # of its game branches' reach)
    asm.asm(G.source(2 * n))
    L = {k: v - link + lo for k, v in asm.labels.items()}
    check('the stage gimmicks part: 0x3000 bytes (2.8: 0x2000), 2.8\'s code where it was (to 0x1FB0), 2.9\'s at '
          '+0x2000 (0x%X used), the kinds part right after' % (4 * len(asm.words()) - G.EXTRAS_AT),
          (hi - lo, L['pad_from'] - lo, L['extras'] - lo, 4 * len(asm.words()) <= hi - lo, lay['kinds'][0] == hi),
          (G.SIZE, 0x1FB0, G.EXTRAS_AT, True, True))
    for h, t, lab in EX.FK + ((G.TD_HOOK, 'mr r3, r31', 'teardown'),):
        w = m.w(h)
        check('hook 0x%08X (was %s) is a branch into the patch (%s)' % (h, t, lab), (w >> 26, w != G.one(h, t)),
              (18, True))
    m.manager()
    m.setw(m.w(HT.FIGHTER_MGR) + 0x78, 0xFFFFFFFF)     # no Final Smash playing (0x023E9A64: 0x02E50338)

    # ---- the fighter's tornado status reads the stage's kind three times: the stage clones read as Hyrule's 0x74
    def fk(h, reg_in, reg_out, kind):
        p = m.alloc(0x10)
        m.setw(p, kind)
        m.mu.reg_write(MT.Rg(reg_in), p)
        m.mu.emu_start(h, h + 4, count=100)
        return m.r(reg_out)
    got = [[fk(h, ri, ro, k) for k in (0x74, 0x15, first, first + 2 * n - 1, first + 2 * n)]
           for h, ri, ro in ((0x02E5A044, 8, 0), (0x02E5A6E0, 9, 8), (0x02E5A86C, 6, 6))]
    check('the fighter\'s tornado status (0x02E59F40: 0x02E5A054, 0x02E5A6EC, 0x02E5A878 compare the stage\'s kind '
          'with Hyrule Castle 64\'s 0x74): the stage clones\' kinds read as 0x74, other kinds as they are',
          got, [[0x74, 0x15, 0x74, 0x74, first + 2 * n]] * 3)

    # ---- the tornado: setup
    sk = m.skeleton(1)
    mods = [m.model(nm, sk) for nm in NAMES]
    for md in mods:
        m.setw(md + 0x118, 0x000C0000)
    pts = m.tw_points(segs=((-50.0, 0.0, 50.0, 0.0, 0.0, 0.0), (60.0, 10.0, -40.0, 10.0, 90.0, 1.0)))
    st = m.lvd_stage(first, (), pts, models=mods)
    nb = len(m.bos)
    res, kept = m.setup(st)
    P = m.elems(st, G.POINTS)
    ev = P['_tag_TWV0001']
    mgr, prm = m.w(ev + G.ST_OBJ), m.w(ev + G.ST_T)
    check('setup: a tornado manager (Hyrule Castle 64\'s 0x023E9170) in the values point\'s state (+0x2C), its '
          'params block (+0x30); the setup\'s result and r26-r31 kept', (state(m, ev), mgr != 0, prm != 0, res, kept),
          (0, True, True, 0x1234ABCD, True))
    blk = (m.w(prm + 8), [round(m.fl(prm + 0x28 + 4 * i), 3) for i in range(22)],
           m.w(prm + 0x1C), [round(m.fl(m.w(prm + 0x20) + 4 * i), 3) for i in range(6)],
           [[round(m.fl(m.w(prm + 0xC) + 0x18 * s + 4 * i), 3) for i in range(6)] for s in range(2)])
    check('the params block as Hyrule\'s stdat makes it (0x023E7DFC): 2 segments (+0x08 / +0x0C: x0 y0 x1 y1 and '
          'their two values), the 22 words at +0x28, the catch area\'s 3 points (+0x1C / +0x20)', blk,
          (2, VALUES, 3, AREA, [[-50.0, 0.0, 50.0, 0.0, 0.0, 0.0], [60.0, 10.0, -40.0, 10.0, 90.0, 1.0]]))
    tw = m.made(TWISTER_VT)
    ok = len(tw) == 1
    t = tw[0] if ok else 0
    check('the manager: its params (+0x10), sound object (+0x14), 2 segments (+0x2C / +0x30), its models holder (+0x38: '
          'the three parts by Hyrule\'s names), its twister (+0x3C: one of Hyrule\'s class, vtable 0x10058598, '
          'params +0x34), waiting (state 0) its first time: wait_min + 0.5 x (wait_max - wait_min) = 150',
          (m.w(mgr + 0x10) == prm, m.w(mgr + 0x14) == m.w(st + G.STAGE_SOUND), m.w(mgr + 0x30), len(tw),
           m.w(mgr + 0x3C) == t, m.w(t + 0x34) == prm if ok else None,
           [m.w(m.w(mgr + 0x38) + o) for o in (8, 0xC, 0x10)], m.w(mgr), round(m.fl(mgr + 8), 2)),
          (True, True, 2, 1, True, True, mods, 0, 150.0))
    if ok:
        bo = [b for b in m.bos[nb:] if b['bo'] == m.w(t + 0xC)]
        out = m.alloc(0x40)
        r = m.call(GT.EVENT_GET, bo[0]['mod'], out) if bo else None
        check('its twister\'s area: an event area of kind 0x1F (0x03136E3C), as the fighter\'s event code reads it '
              '(0x0313709C); the twister switched off until the tornado comes (0x023E90A4: 0x03133DFC)',
              (r, m.w(out + 4) >> 16 if bo else None, len(bo)), (1, 0x1F, 1))

    # ---- the tornado's states over frames
    m.rndi = 1                          # the second segment
    seen, xs = [], {}
    for f in range(1, 1300):
        m.call(MT.STAGE_UPDATE, st, f=(1.0,))
        if ok:
            xs[f] = (round(m.fl(t + 0x6C), 3), round(m.fl(t + 0x70), 3))
        s = m.w(mgr)
        if not seen or seen[-1][1] != s:
            seen.append((f, s))
        if len(seen) >= 6 and f > 600:
            break
    check('its states (0x023EA54C): waiting 150 frames, then a segment picked (the game\'s random: the second) and '
          'its models appearing (1), active (2) once they have, leaving (3) after its active time, waiting again (0)',
          [s for f, s in seen][:5], [0, 1, 2, 3, 0])
    print('     (frames: %s)' % seen)
    if ok and len(seen) >= 3:
        f2 = seen[2][0]
        d = [abs(round(xs[f2 + k][0] - xs[f2 + k + 1][0], 3)) for k in (5, 59, 60, 61)]
        inside = all(-40.0 <= xs[f][0] <= 60.0 and xs[f][1] == 10.0 for f in range(f2, seen[3][0]))
        check('active: the segment\'s own clock (0x023E9614, the segments run from the setup: (60, 10) -> (-40, 10) '
              'at speed 2, 50 frames, then still 60 at its end, back...) is held still for its first 60 frames ("still": '
              'the manager sets segment +0x24) and then moves 2 a frame, the twister\'s place (+0x6C / +0x70, '
              '0x023EA210) with it, back and forth between its ends (60, 10) and (-40, 10)', (xs[f2][1], d, inside),
              (10.0, [0.0, 0.0, 2.0, 2.0], True))
        print('     (x at %d: %s, at %d: %s)' % (f2, xs[f2], f2 + 70, xs[f2 + 70]))
    # a held fighter's place: message 0x35 / launch 0x37
    if ok:
        mb = m.alloc(0x40)
        m.setw(mb + 8, m.w(m.w(t + 0xC)))
        m.setw(mb + 0xC, 0x35)
        m.setw(mb + 0x10, 0x777)
        m.call(TW_MSG, t, mb)
        pos = [round(m.fl(mb + o), 3) for o in (0x14, 0x18)]
        m.setw(mb + 0xC, 0x37)
        m.call(TW_MSG, t, mb)
        launch = [round(m.fl(mb + 0x14 + 4 * i), 3) for i in range(7)]
        check('a fighter held (message 0x35, the fighter\'s 0x02E59F40 each frame): added to the twister\'s list '
              '(0x023EAED8), its place on the tornado\'s circle (x within the radius 12 of the tornado, y its offset 5); '
              'its launch (0x37): 0.0, 1.0 then the five launch words (+0x58..+0x68)',
              (abs(pos[0] - m.fl(t + 0x74)) <= 12.0 + 1e-3, round(pos[1] - m.fl(t + 0x78), 3) >= 0.0, launch),
              (True, True, [0.0, 1.0, 3.0, 1.0, 4.0, 1.0, 5.0]))

    # ---- the stage's destructor: the manager deleted as Hyrule's, the params freed
    m.mu.reg_write(MT.Rg(31), st)
    m.mu.reg_write(MT.Rg(1), MT.STACK)
    m.mu.emu_start(G.TD_HOOK, G.TD_HOOK + 4, count=2000000)
    check('the destructor hook (0x02D1A72C, before StageBase\'s 0x03141020): 0x023E7FD8(manager, 3) as Hyrule\'s '
          'stage destructor, the params block freed, the state cleared, r3 the stage (the displaced word)',
          (m.deleted[-1:] == [mgr], prm in m.freed, m.w(ev + G.ST), m.r(3) == st), (True, True, 0, True))

    # ---- no path: no tornado; vanilla kinds: nothing
    st2 = m.lvd_stage(first, (), m.tw_points(segs=()), models=mods)
    m.setup(st2)
    check('no path (no _tag_TWA / _TWB pair): no tornado (no twister; the first one was deleted by the destructor)',
          (m.w(m.elems(st2, G.POINTS)['_tag_TWV0001'] + G.ST), len(m.made(TWISTER_VT))), (0, 0))
    for kind in (0x15, 0x74, first + 2 * n):
        stv = m.lvd_stage(kind, (), m.tw_points(), models=mods)
        r = m.setup(stv, r3=0x0BADF00D)
        nd = len(m.deleted)
        m.mu.reg_write(MT.Rg(31), stv)
        m.mu.emu_start(G.TD_HOOK, G.TD_HOOK + 4, count=200000)
        check('kind 0x%X: no tornado at the setup, nothing at the destructor' % kind,
              (r, len(m.made(TWISTER_VT)), len(m.deleted) - nd), ((0x0BADF00D, True), 0, 0))

    # ---- animations that restart; the item area event
    ma, mt, mi = m.anim_model('dyr_again', 21), m.anim_model('dyr_every', 41), m.anim_model('dyr_item', 21)
    shapes = [m.elem('_tag_ARE0001_Area', 3, (-30.0, 30.0, 0.0, 20.0))]
    points = [m.elem('_tag_ANM0001_dyr_again', 4, (2.0, 1.0, 3.0)), m.elem('_tag_ANM0002_dyr_every', 4, (1.0, 0.5, 2.0)),
              m.elem('_tag_ANM0003_dyr_item', 4, (6.0, 1.0, 0.0))]
    st = m.lvd_stage(first, shapes, points, models=[ma, mt, mi])
    nb = len(m.bos)
    m.setup(st)
    S, P = m.elems(st, G.SHAPES), m.elems(st, G.POINTS)
    ea, e1, e2, e3 = S['_tag_ARE0001_Area'], P['_tag_ANM0001_dyr_again'], P['_tag_ANM0002_dyr_every'], \
        P['_tag_ANM0003_dyr_item']
    gim = m.w(ea + G.ST_OBJ)
    bo = [b for b in m.bos[nb:] if b['bo'] == m.w(gim + 0xC)]
    mod = bo[0]['mod'] if bo else 0

    def touch(ids):
        arr = mod + 0x208
        for i, oid in enumerate(ids):
            m.mu.mem_write(arr + 0x18 * i, bytes(0x18))
            m.setw(arr + 0x18 * i + 4, oid)
        m.setw(mod + 0x200, arr)
        m.setw(mod + 0x1FC, len(ids))
    touch([])
    m.tick(st, [ma, mt, mi], 2)
    a0 = (state(m, e1), state(m, e3))
    touch([AT.ITEM_ID])
    m.tick(st, [ma, mt, mi])
    a1 = (state(m, e1), state(m, e3), m.frame_of(mi))
    check('item area event (x 6): waiting with nothing in the area, started when an item touches it (the contact\'s '
          'id 0x4..., category 4: 0x03128B84), area event (x 2) still waiting (an item isn\'t a fighter)',
          (a0, a1), ((1, 1), (1, 2, 0.0)))
    touch([AT.FIGHTER_ID])
    m.tick(st, [ma, mt, mi])
    s1 = (state(m, e1), m.frame_of(ma))
    m.tick(st, [ma, mt, mi], 5)
    s2 = m.frame_of(ma)
    m.tick(st, [ma, mt, mi], 25)          # still touching: plays on to its end (once), not restarted
    s3 = (state(m, e1), m.frame_of(ma))
    touch([])
    m.tick(st, [ma, mt, mi], 2)
    touch([AT.FIGHTER_ID])
    m.tick(st, [ma, mt, mi])
    s4 = (state(m, e1), m.frame_of(ma))
    m.tick(st, [ma, mt, mi], 3)
    check('restarting (z 3: once, restarts): started when a fighter touches the area, playing on while the fighter '
          'stays (not restarted), ended at its last frame (20), started again from frame 0 when a fighter touches it '
          'again after leaving', (s1, s2, s3, s4, m.frame_of(ma)), ((2, 0.0), 5.0, (3, 20.0), (2, 0.0), 3.0))
    fr = []
    for _ in range(70):
        m.tick(st, [mt])
        fr.append(m.frame_of(mt))
    zeros = [i for i in range(1, 70) if fr[i] == 0.0 and fr[i - 1] != 0.0]
    check('restarting every 0.5 s (x 1, y 0.5, z 2: loops, restarts; a 40-frame animation): back to frame 0 every 30 '
          'frames, never past frame 29', (state(m, e2), [b - a for a, b in zip(zeros, zeros[1:])], max(fr)),
          (2, [30], 29.0))

    # ---- (2.10) Hyrule Castle 64's own values (its stdat, the user's file: $S4CT_HYRULE64 its folder), when given
    hy = os.environ.get('S4CT_HYRULE64', '')
    path = os.path.join(hy, 'param', 'Hyrule64_f_stdat.bin') if hy else ''
    if path and os.path.exists(path):
        segs, area, vals = hyrule_stdat(open(path, 'rb').read())
        m = machine(HT.M)(patched)      # (a machine of its own: the twister's message pool is the game's, one a run)
        m.manager()
        m.setw(m.w(HT.FIGHTER_MGR) + 0x78, 0xFFFFFFFF)
        sk = m.skeleton(1)
        mods = [m.model(nm, sk) for nm in NAMES]
        for md in mods:
            m.setw(md + 0x118, 0x000C0000)
        st = m.lvd_stage(first, (), m.tw_points(vals, area, segs), models=mods)
        m.setup(st)
        ev = m.elems(st, G.POINTS)['_tag_TWV0001']
        prm, mgr = m.w(ev + G.ST_T), m.w(ev + G.ST_OBJ)
        blk = ([round(m.fl(prm + 0x28 + 4 * i), 3) for i in range(22)],
               [[round(m.fl(m.w(prm + 0xC) + 0x18 * k + 4 * i), 3) for i in range(6)] for k in range(m.w(prm + 8))],
               [round(m.fl(m.w(prm + 0x20) + 4 * i), 3) for i in range(6)])
        check('Hyrule Castle 64\'s own stdat (%s): its 22 values, its 4 segments and its catch area in the params block '
              'as its stage makes it, the manager waiting its first time between wait_min and wait_max (%g - %g)'
              % ('param/Hyrule64_f_stdat.bin', vals[0], vals[1]), (blk, mgr != 0, vals[0] <= round(m.fl(mgr + 8), 2) <= vals[1]),
              (([round(v, 3) for v in vals], [[round(v, 3) for v in sg] for sg in segs], [round(v, 3) for v in area]),
               True, True))
    else:
        print('skip Hyrule Castle 64\'s own stdat: $S4CT_HYRULE64 not set (the user\'s game folder)')
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
