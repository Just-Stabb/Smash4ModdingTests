#!/usr/bin/env python3
"""(2.8) Stage animations' events (stage_anim_asm.py, in stage_gimmicks' part) in unicorn, on the game's own code: a
part's animation that plays once (stopped at its end by the game's own model update), or waits for its event (after a
time, a fighter touching an area, a fighter landing on a platform, a 1.8 hazard set off, another animation's end) and
then starts the way Kongo Jungle 64's barrel starts its one-shot model.

  python3 tools/sm4shclonetool/tests/stage_anim_test.py PATCHED.rpx

PATCHED: an executable the tool patched with at least one stage clone (run_all's build 3). The machine is
stage_hazards_test's (stage_gimmicks_test's battle object world, its recorders, the ground manager) with the models'
draw-side and paired-single primitives stood in for: the motion player's frame setter 0x0330A5F8 (paired-single
prologue: it records the frame and sets it where the game's getter 0x0330A84C reads it), its pose 0x033091B0 /
0x03309C64 (counted), its advance 0x03308ED0 (frame += f1 x rate, back to 0 at frame count - 1 when its loop byte is
on: the game's own rule, docs/sm4sheasystageeditor.md "Keyframes (1.5)"), the draw model's material animation
(0x032FFD58 its frame, 0x032FFD70 its speed, 0x032FF670 its advance, 0x032FFD50 / 0x032FFD68 its end / current frame,
the rest recorded), and the fighter manager's lookup of a contact's fighter 0x02E4F668. The models' own code runs:
the one-shot calls 0x031593D8, 0x0315949C, 0x03159364, 0x03159458, the stop 0x03159060, the start 0x0315871C,
0x031593FC, 0x031592B4, the model updates 0x031591DC (0x03158E24: the bones' advance and its stop at the end,
0x03158D94; 0x03159094: the materials' and theirs, 0x03158FB0), GconArea's contact readers 0x03128B08 / 0x03128C0C,
the ground contact pass 0x02D5953C, the stage update 0x02D1CF9C with its hook.

Checks: the part's room; once (the game's own stop at the end, the state ended); a wait for 2 seconds (held stopped at
frame 0, started at frame 120); another animation's end; an area (Port Town Aero Dive's water-off area: no fighter, an
item, a fighter); a platform (a fighter landing through the ground's contact pass); a 1.8 hazard (a falling platform
landed on; a damage shape's trigger 4 x 10000 + number); a model without bones (its materials once); vanilla kinds.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import stage_motion_test as MT  # noqa: E402
import stage_hazards_test as HT  # noqa: E402
import stage_gimmicks_test as GT  # noqa: E402
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import stage_gimmicks as G  # noqa: E402
from sm4shclonetool import stage_anim_asm as AN  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402

FAILS = []
MODEL_UPDATE = 0x031591DC               # a stage model's update (bones 0x03158E24, materials 0x03159094)
PLAYER_SET, PLAYER_POSE, PLAYER_POSE2, PLAYER_ADVANCE = 0x0330A5F8, 0x033091B0, 0x03309C64, 0x03308ED0
MAT = {'frame': 0x032FFD58, 'speed': 0x032FFD70, 'advance': 0x032FF670, 'end': 0x032FFD50, 'now': 0x032FFD68,
       'ready': 0x032FFD48}
MAT_REC = (0x032FFD90, 0x032FFD80, 0x032FFD60, 0x032FFDD4, 0x032FFA58)
FIGHTER_OF = 0x02E4F668                 # (fighter manager, battle object id) -> the fighter's, or 0x50000000
FIGHTER_ID, ITEM_ID = 0x00000123, 0x40000456
STOP, MSTOP, BONE_END, MAT_END, HAS_MAT = 0x80000000, 0x40000000, 0x04000000, 0x08000000, 0x00200000


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def machine(base):
    """the test's machine on base (stage_hazards_test's M: patchset_test hands in its relocated images' own)"""
    class A(base):
        pass
    for k, v in list(_A.__dict__.items()):
        if not k.startswith('__') or k == '__init__':
            setattr(A, k, v)
    return A


class _A(HT.M):
    def __init__(self, path):
        quiet = HT.QUIET
        HT.QUIET = tuple(a for a in quiet if a not in (AN.MAT_FRAME, AN.BONE_FRAME, AN.MAT_PLAY))   # run: the start
        try:
            HT.M.__init__(self, path)
        finally:
            HT.QUIET = quiet
        self.sets = []                      # (player, frame) the frame setter was given
        self.mats = {}                      # draw model -> {'frame', 'speed', 'end'}
        self.mrec = []
        self.stub(PLAYER_SET, self.player_set)
        self.stub(PLAYER_POSE, lambda: 0, count='pose')
        self.stub(PLAYER_POSE2, lambda: 0, count='pose2')
        self.stub(PLAYER_ADVANCE, self.advance)
        for k, a in MAT.items():
            self.stub(a, lambda k=k: self.mat(k))
        for a in MAT_REC:
            self.stub(a, lambda a=a: self.mrec.append((a, self.r(3))) and None)
        self.stub(FIGHTER_OF, lambda: 0x20000777 if self.r(4) == FIGHTER_ID else 0x50000000)

    def fpr(self, i, v=None):
        raw = getattr(self.mu, '_uc', self.mu)
        from unicorn import ppc_const as P
        reg = getattr(P, 'UC_PPC_REG_FPR%d' % i)
        if v is None:
            return MT.d2f(raw.reg_read(reg))
        raw.reg_write(reg, MT.f2d(v))

    def handle(self):
        h = HT.M.handle(self)
        self.setw(self.w(self.r(4)) + 8, 2)     # the battle object's entry (0x02BEF610)
        return h

    def player_set(self):
        """0x0330A5F8(player, f1): the frame set (its paired-single prologue isn't run)"""
        p, f = self.r(3), self.fpr(1)
        self.sets.append((p, round(f, 3)))
        self.setf(self.w(p + 0xC) + 0x24, f)
        return None

    def advance(self):
        """0x03308ED0(player, f1): frame += f1 x rate; with the loop byte (+0x36) and an animation (+0x30), back to 0
        at the frame count - 1 (the game's rule, read in its code)"""
        p = self.r(3)
        sub = self.w(p + 0xC)
        f = self.fl(sub + 0x24) + self.fpr(1) * self.fl(sub + 0x88)
        count = self.w(sub + 0x10)
        if self.mu.mem_read(p + 0x36, 1)[0] and self.w(p + 0x30) and f >= count - 1:
            f = 0.0
        self.setf(sub + 0x24, f)
        return None

    def mat(self, k):
        dm = self.r(3)
        st = self.mats.setdefault(dm, {'frame': 0.0, 'speed': 1.0, 'end': 0.0})
        if k == 'frame':
            st['frame'] = self.fpr(1)
        elif k == 'speed':
            st['speed'] = self.fpr(1)
        elif k == 'advance':
            st['frame'] += st['speed']
        elif k == 'end':
            self.fpr(1, st['end'])
        elif k == 'now':
            self.fpr(1, st['frame'])
        elif k == 'ready':
            return 1
        return None

    def anim_model(self, folder, frames, bones=True, mat_frames=0):
        """a stage model as the model pass leaves it (0x0315A678 / 0x03158A70 / 0x03158A2C): its motion player (+0xF4:
        +0xC its controller: +4 the animation (its count, vtable +0x7C), +0x24 the frame, +0x88 the rate; +0x30 the
        animation, +0x36 the loop byte on), the model's loop byte +0xFC on, its rate +0xF8 1.0, its draw model's
        material animation (+0x118 0x00200000, its rate +0x100 1.0, its loop +0xFD on)"""
        md = self.alloc(0x200)
        self.mu.mem_write(md + 8, ('model/%s' % folder).encode() + b'\0')
        if bones:
            sk = self.skeleton(1)
            sub = self.alloc(0x100)
            vt = self.alloc(0x100)
            self.setw(vt + 0x94, self.code('li r3, 1\nblr'))
            self.setw(sub, vt)
            an, avt = self.alloc(0x20), self.alloc(0x100)
            self.setw(an, avt)
            self.setw(avt + 0x7C, self.code('li r3, %d\nblr' % frames))
            self.setw(sub + 4, an)
            self.setw(sub + 0x10, frames)       # (the stand-in advance's count)
            self.setf(sub + 0x88, 1.0)
            self.setw(sk + 0xC, sub)
            self.setw(sk + 0x30, an)
            self.mu.mem_write(sk + 0x36, b'\x01')
            self.setw(md + 0xF4, sk)
        self.mu.mem_write(md + 0xFC, b'\x01\x01')
        self.setf(md + 0xF8, 1.0)
        self.setf(md + 0x100, 1.0)
        self.setw(md + 0x118, 0x000C0000 | HAS_MAT)
        self.mats[md + 0xDC] = {'frame': 0.0, 'speed': 1.0, 'end': float(max(mat_frames - 1, 0))}
        return md

    def frame_of(self, md):
        sk = self.w(md + 0xF4)
        return round(self.fl(self.w(sk + 0xC) + 0x24), 3) if sk else None

    def tick(self, st, models, frames=1):
        """a frame: the models' updates (the base update's), then the stage's update with its hook"""
        for _ in range(frames):
            for md in models:
                self.call(MODEL_UPDATE, md, f=(1.0,))
            self.call(MT.STAGE_UPDATE, st, f=(1.0,))
            self.call(MT.PASS, self.mgr)


def state(m, e):
    return m.w(e + G.ST) & 0xFF if (m.w(e + G.ST) >> 8) == G.MAGIC >> 8 else None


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
    asm = Asm(X.layout(0x04B78000, reg)['stage_gimmicks'][0])     # (its link place: a relocated image's base is
    asm.asm(G.source(2 * n))                                      # out of its game branches' reach)
    used = 4 * len(asm.words())
    check('the stage gimmicks part keeps its 0x2000 bytes (2.7\'s) with 2.8\'s code after 2.7\'s (0x%X used; 2.7\'s '
          'falling platform, at its end, grown by 0xF0 for the donut block\'s own steps), the kinds part where 2.7 put '
          'it' % used, (hi - lo, used <= hi - lo, lay['kinds'][0] == hi, asm.labels['an_rect'] - asm.labels['t_fal']),
          (G.SIZE, True, True, 0x430))
    m.manager()

    # ---- once, a wait, another animation's end
    m1 = m.anim_model('dyr_once', 31)
    m2 = m.anim_model('dyr_wait', 61)
    m3 = m.anim_model('dyr_after', 11)
    points = [m.elem('_tag_ANM0001_dyr_once', 4, (0.0, 0.0, 1.0)),
              m.elem('_tag_ANM0002_dyr_wait', 4, (1.0, 2.0, 0.0)),
              m.elem('_tag_ANM0003_dyr_after', 4, (5.0, 1.0, 1.0)),
              m.elem('_tag_ANM0009_dyr_missing', 4, (1.0, 1.0, 0.0))]
    st = m.lvd_stage(first, (), points, models=[m1, m2, m3])
    res, kept = m.setup(st)
    P = m.elems(st, G.POINTS)
    e1, e2, e3, e9 = (P[k] for k in ('_tag_ANM0001_dyr_once', '_tag_ANM0002_dyr_wait', '_tag_ANM0003_dyr_after',
                                     '_tag_ANM0009_dyr_missing'))

    def flags(md):
        return m.w(md + 0x118)
    sk1 = m.w(m1 + 0xF4)
    check('setup: once (z 1, the match\'s start): the barrel\'s one-shot calls: its bones stop at their end (+0x118 '
          '0x04000000, 0x0315949C) with the loop off (player +0x36 0, model +0xFC 0: 0x03159458), its materials too '
          '(0x08000000 and index 0 at +0x110: 0x031593D8; loop +0xFD 0: 0x03159364); playing (state 2); the setup\'s '
          'result and r26-r31 kept',
          (bool(flags(m1) & BONE_END), bool(flags(m1) & MAT_END), m.w(m1 + 0x110), m.mu.mem_read(sk1 + 0x36, 1)[0],
           bytes(m.mu.mem_read(m1 + 0xFC, 2)), bool(flags(m1) & STOP), state(m, e1), res, kept),
          (True, True, 0, 0, b'\0\0', False, 2, 0x1234ABCD, True))
    check('setup: a wait (x 1: after 2 seconds; loops): stopped as the barrel waits (+0x118 0x80000000; its materials '
          '0x40000000: 0x03159060), its loop kept on, waiting (state 1); the animation whose part isn\'t there: '
          'nothing (no state)',
          (bool(flags(m2) & STOP), bool(flags(m2) & MSTOP), m.mu.mem_read(m.w(m2 + 0xF4) + 0x36, 1)[0], state(m, e2),
           state(m, e9)), (True, True, 1, 1, None))
    seen = []
    for k in range(1, 131):
        m.tick(st, [m1, m2, m3])
        seen.append((k, m.frame_of(m1), state(m, e1), m.frame_of(m2), state(m, e2), m.frame_of(m3), state(m, e3)))
    by = {s[0]: s for s in seen}
    check('once: frame 1 .. 30 (31 frames: its last 30), then stopped there by the game\'s own update (0x03158E24 sets '
          '+0x118 0x80000000 when 0x03158D94 says it ended): the frame stays 30, the state ended (3) that frame',
          (by[29][1:3], by[30][1:3], by[45][1:3], bool(flags(m1) & STOP)), ((29.0, 2), (30.0, 3), (30.0, 3), True))
    check('another animation\'s end (x 5, y 1): waiting while 1 plays, started the frame 1 ended (frame set to 0 with '
          'its pose, 0x031593FC; materials 0x0315871C / 0x031592B4), then once to its end (10)',
          (by[29][5:7], by[30][5:7], by[31][5:7], by[40][5:7], by[41][5:7]),
          ((0.0, 1), (0.0, 2), (1.0, 2), (10.0, 3), (10.0, 3)))
    check('a wait of 2 seconds: held at frame 0 (the update skips it) for 119 frames, started at the 120th, then '
          'playing and looping (60-frame loop)', (by[119][3:5], by[120][3:5], by[121][3:5], by[130][3:5]),
          ((0.0, 1), (0.0, 2), (1.0, 2), (10.0, 2)))
    check('started as the barrel fires: the frame setter given 0.0 (0x031593FC -> 0x0330A5F8) for 3 and 2, its '
          'materials played again (+0x118 0x40000000 cleared) and their frame 0',
          ([f for p, f in m.sets if p in (m.w(m3 + 0xF4), m.w(m2 + 0xF4))], bool(flags(m2) & MSTOP),
           m.mats[m2 + 0xDC]['frame'] <= 11.0), ([0.0, 0.0], False, True))

    # ---- an area (a fighter touches it), a platform (a fighter lands on it)
    m4, m5 = m.anim_model('dyr_area', 21), m.anim_model('dyr_step', 21)
    h = m.ground(MT.REL, (0.0, 10.0))
    ln = m.link('steps', [h])
    shapes = [m.elem('_tag_ARE0001_Area', 3, (-30.0, 30.0, 0.0, 20.0))]
    points = [m.elem('_tag_ANM0004_dyr_area', 4, (2.0, 1.0, 0.0)), m.elem('_tag_ANM0005_dyr_step', 4, (3.0, 1.0, 0.0)),
              m.elem('_tag_STP0001_steps', 4, (0.0, 0.0, 0.0))]
    nb = len(m.bos)
    st = m.lvd_stage(first, shapes, points, links=[ln], models=[m4, m5])
    m.setup(st)
    S, P = m.elems(st, G.SHAPES), m.elems(st, G.POINTS)
    ea, e4, e5, es = S['_tag_ARE0001_Area'], P['_tag_ANM0004_dyr_area'], P['_tag_ANM0005_dyr_step'], \
        P['_tag_STP0001_steps']
    areas = m.made(HT.AREA_VT)
    gim = m.w(ea + G.ST_OBJ)
    bo = [b for b in m.bos[nb:] if b['bo'] == m.w(gim + 0xC)] if gim else []
    ok = len(bo) == 1
    hdr = m.area(bo[0]) if ok else None
    check('area: a GconArea (one battle object), in the rectangle\'s state (+0x2C); a water area (group 0x1B) whose '
          'data is off as Port Town Aero Dive\'s machines\' (the fighter\'s swim code reads "on" 0: 0x03137064), centre '
          '(0, 10), 60 x 20',
          (len(m.bos) - nb, gim in areas, hdr[0] if ok else None, hdr[3][1][0] if ok else None,
           hdr[1] if ok else None), (1, True, 0x1B, 0, [0.0, 10.0, 60.0, 20.0]))
    mod = bo[0]['mod'] if ok else 0

    def touch(ids):
        """the gimmick module's contact list (+0x1FC count, +0x200 its entries, 0x18 bytes each: the other object's id
        at +4) as its contact pass 0x031369A0 leaves it"""
        arr = mod + 0x208
        for i, oid in enumerate(ids):
            m.mu.mem_write(arr + 0x18 * i, bytes(0x18))
            m.setw(arr + 0x18 * i + 4, oid)
        m.setw(mod + 0x200, arr)
        m.setw(mod + 0x1FC, len(ids))
    touch([])
    m.tick(st, [m4, m5], 3)
    s0 = state(m, e4)
    touch([ITEM_ID])
    m.tick(st, [m4, m5])
    s1 = state(m, e4)
    touch([ITEM_ID, FIGHTER_ID])
    m.tick(st, [m4, m5])
    check('area (x 2, y 1): waiting with nothing in it and with an item (0x03128C0C: no fighter, -1), started when a '
          'fighter touches it (0x03128B08 2 objects, the second a fighter)', (s0, s1, state(m, e4), m.frame_of(m4)),
          (1, 1, 2, 0.0))
    cb, user = m.w(h + 0x48), m.w(h + 0x4C)
    check('platform: the link\'s ground told to call back on a landing (+0x48 the part\'s callback, +0x4C the point, '
          '+0x44 1), the point\'s state', (cb != 0, user == es, m.mu.mem_read(h + 0x44, 1)[0], state(m, es)),
          (True, True, 1, 0))

    def land(cat):
        arr, obj, obj2 = m.alloc(0x14), m.alloc(0x300), m.alloc(0x100)
        m.setw(arr, obj)
        m.setw(arr + 8, obj2)
        m.mu.mem_write(obj + 0x2B0, b'\x01\x01')
        m.mu.mem_write(obj + 0x14C, bytes((cat,)))
        m.mu.mem_write(obj2 + 0x7C, b'\x01')
        m.mu.mem_write(h + 0x163, b'\x01')
        m.mu.mem_write(h + 0x167, b'\x01')
        m.setw(h + 0x104, arr)
        m.setw(h + 0x108, arr + 0x14)
        m.call(HT.GROUND_CONTACTS, h)
        m.setw(h + 0x108, arr)
    land(1)
    w1 = m.mu.mem_read(es + G.ST_FLAG, 1)[0]
    land(0)
    w2 = (m.mu.mem_read(es + G.ST_FLAG, 1)[0], state(m, e5))
    m.tick(st, [m4, m5])
    check('platform (x 3, y 1): the contact pass telling another event sets nothing; a fighter landing (0x02D5953C, '
          'event 0) sets the point\'s flag; the animation started at the next frame',
          (w1, w2, state(m, e5), m.frame_of(m5)), (0, (1, 1), 2, 0.0))

    # ---- 1.8 hazards: a falling platform landed on (10001), a damage shape's trigger (40007)
    m6, m7 = m.anim_model('dyr_fall', 21), m.anim_model('dyr_trig', 21)
    hf = m.ground(MT.REL, (0.0, 60.0))
    lf = m.link('fplat', [hf])
    hp = m.ground(MT.REL, (0.0, 0.0))
    lp = m.link('pillar', [hp])
    m.setw(lp + G.L_DMGEE, m.alloc(0x40))
    mf, mp = m.model('fplat', m.skeleton(1)), m.model('pillar', m.skeleton(1))
    for md in (mf, mp):
        m.setw(md + 0x118, 0x000C0000)
    shapes = [m.elem('_tag_FAL0001_fplat', 3, (-12.0, 12.0, 58.0, 62.0))]
    points = [m.elem('_tag_FAL0001', 4, (10.0, 60.0, 3.0)), m.elem('_tag_HIT0001_pillar', 4, (5.0, 0.0, 40007.0)),
              m.elem('_tag_ANM0006_dyr_fall', 4, (4.0, 10001.0, 0.0)),
              m.elem('_tag_ANM0007_dyr_trig', 4, (1.0, 999.0, 1.0))]
    st = m.lvd_stage(first, shapes, points, links=[lf, lp], models=[mf, mp, m6, m7])
    m.setup(st)
    S, P = m.elems(st, G.SHAPES), m.elems(st, G.POINTS)
    e6, e7, ef = P['_tag_ANM0006_dyr_fall'], P['_tag_ANM0007_dyr_trig'], S['_tag_FAL0001_fplat']
    m.damage = 0.0
    m.tick(st, [m6, m7], 2)
    s6, s7 = state(m, e6), state(m, e7)
    h = hf
    land(0)
    m.tick(st, [m6, m7])
    w6 = state(m, e6)
    for _ in range(9):                  # its delay x 10: the frame landed, then 9 more
        m.call(m.w(hf + 0x48), m.alloc(0x20), m.w(hf + 0x4C))       # stood on each frame (its ground's callback)
        m.tick(st, [m6, m7])
    check('a 1.8 hazard (x 4, y 10001: falling platform 1): waiting while it is at rest and stood on for its delay, '
          'started the frame it is set off (stood out its delay: state 1)', (s6, w6, state(m, ef), state(m, e6)),
          (1, 1, 1, 2))
    m.damage = 6.0
    m.tick(st, [m6, m7])
    check('a damage shape\'s trigger z 40007 (kind 4: animation 7, g_trig): animation 7 (waiting 999 seconds) started '
          'the frame the shape broke', (s7, state(m, e7), m.frame_of(m7)), (1, 2, 0.0))
    m.damage = 0.0

    # ---- a model without bones: its materials once
    m8 = m.anim_model('stc_glow', 0, bones=False, mat_frames=16)
    points = [m.elem('_tag_ANM0008_stc_glow', 4, (0.0, 0.0, 1.0))]
    st = m.lvd_stage(first, (), points, models=[m8])
    m.setup(st)
    e8 = m.elems(st, G.POINTS)['_tag_ANM0008_stc_glow']
    m.tick(st, [m8], 14)
    a = (state(m, e8), bool(m.w(m8 + 0x118) & MSTOP))
    m.tick(st, [m8], 3)
    check('a part without bones, materials once (16 frames): playing, then stopped by the game\'s material update at '
          'its end (0x03159094 -> 0x03158FB0 -> 0x03159060: +0x118 0x40000000), the state ended',
          (a, state(m, e8), bool(m.w(m8 + 0x118) & MSTOP), m.mats[m8 + 0xDC]['frame']), ((2, False), 3, True, 15.0))

    # ---- vanilla kinds and kinds past the tool's: nothing
    for kind in (0x15, 0x7F, first + 2 * n):
        mv = m.anim_model('dyr_van', 21)
        f0 = m.w(mv + 0x118)
        points = [m.elem('_tag_ANM0001_dyr_van', 4, (1.0, 1.0, 1.0))]
        st = m.lvd_stage(kind, (), points, models=[mv])
        r = m.setup(st, r3=0x0BADF00D)
        ev = m.elems(st, G.POINTS)['_tag_ANM0001_dyr_van']
        same = (m.w(mv + 0x118) == f0, m.mu.mem_read(m.w(mv + 0xF4) + 0x36, 1)[0])
        m.tick(st, [mv], 70)
        check('kind 0x%X: the setup touches no model (its flags as they were, its loop on), no state, it plays and '
              'loops as the game plays it' % kind, (r, same, m.w(ev + G.ST), m.frame_of(mv)),
              ((0x0BADF00D, True), (True, 1), 0, 10.0))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
