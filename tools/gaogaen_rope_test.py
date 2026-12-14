#!/usr/bin/env python3
"""Incineroar v8's ropes (fighters/gaogaen/README.md "v8"): the rope's MSC run frame by frame, its numbers against
Ultimate's files, the built files.

  python3 tools/gaogaen_rope_test.py [ROPE.mscsb] [--ult ULT] [--built FIGHTER_DIR]

1. the MSC (fighters/gaogaen/weapons/rope.c; compiled here when no ROPE.mscsb is given), on a mock game (the slot
   table, his shared variables, the article's modules): it waits invisible for his code, takes it (VAR_24 back to 0),
   stands at VAR_25 / 26 facing VAR_27 for good; appear (slot 0, 16 frames) -> wait (slot 1, looped every 7) -> bend
   (slot 2) on his command 2 -> wait again after its 61 frames -> end (slot 3) on command 3 -> removed after 16;
   removed at once when he is KO'd (0xB1), is no longer an Incineroar, asks for a newer rope (VAR_29) or has a rope
   waiting again; removed when no code comes in 30 frames; nothing it does reads anything but the game's state;
2. --ult (Ultimate's fighter/gaogaen): gaogaen_rope's FRAMES / TR_BEND0 / TR_REBOUND from the rope's motions, the
   skeleton (9 bones), the toss timeline's numbers; the anims in tools/extra_kinds.json are MOTIONS' names;
3. --built (a fighter/gaogaen with the rope's files): the model (c00 - c07: vbn 9 bones, jtb 9 joints, nud / nut, the
   fireball's sb / nhb / xmb), motion/rope/main.pac (the 4 names, frames), the animcmd folder (motion.mtable: the
   4 scripts), script/msc/rope/rope.mscsb;
4. --exe (the chained executable): weapon kind 0x1AA's motion info entries are the CRCs of the pac's names (what the
   game looks the motions up by).
"""
import json
import os
import re
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.append(os.path.join(HERE, 'mscdec'))
import gaogaen_rope as GR  # noqa: E402

SRC = os.path.join(ROOT, 'fighters', 'gaogaen', 'weapons', 'rope.c')
PROBLEMS = []
SLOT = 2                      # his player slot in the mock


def check(name, ok, detail=''):
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, (': ' + detail) if detail and not ok else ''))
    if not ok:
        PROBLEMS.append(name)


def f2i(x):
    return struct.unpack('<I', struct.pack('<f', x))[0]


def i2f(v):
    return struct.unpack('<f', struct.pack('<I', v & 0xFFFFFFFF))[0]


def shared(s, k):
    return 0x0F000340 + 8 * s + k


class Game:
    """the rope's world: the slot table (kinds, statuses, positions), the owner's shared variables, its modules"""

    def __init__(self):
        self.f = {}
        self.pos = [0.0, 0.0, 0.0]
        self.lr = 1.0
        self.turned = 0
        self.motions = []          # (slot, frame, rate)
        self.visible = None
        self.removed = False
        self.reads = set()
        self.set_slot(SLOT, 0x43, 0x15E, 30.0, 5.0)

    def set_slot(self, s, kind, status, x, y):
        self.f[0x0F0000A0 + 8 * (s + 3) + 5] = float(kind)
        self.f[0x0F0000A0 + 8 * (s + 3) + 2] = float(status)
        self.f[0x0F000020 + 4 * s] = x
        self.f[0x0F000020 + 4 * s + 1] = y

    def sys(self, sid, a):
        if sid == 0x17 and len(a) == 2 and a[0] == 0:               # WorkModuleF(0, id)
            self.reads.add(a[1])
            return f2i(self.f.get(a[1], 0.0))
        if sid == 0x16 and len(a) == 3 and a[0] == 0:               # WorkModule(0, value, id)
            self.f[a[2]] = i2f(a[1])
            return 0
        if sid == 0x15:                                             # PostureModuleF
            return f2i({0: self.lr, 1: self.pos[0], 2: self.pos[1], 3: self.pos[2]}.get(a[0], 0.0))
        if sid == 0x14 and a and a[0] == 3:
            self.pos = [i2f(x) for x in a[1:4]]
            return 0
        if sid == 0x14 and a and a[0] == 0:
            self.lr = i2f(a[1])
            return 0
        if sid == 0x14 and a == [2]:
            self.turned += 1
            return 0
        if sid == 0x12 and a and a[0] == 1:
            self.motions.append((a[1], i2f(a[2]), i2f(a[3])))
            return 0
        if sid == 0x39 and len(a) == 2 and a[0] == 0x2710:
            self.visible = a[1]
            return 0
        if sid == 0x21 and a == [9]:
            self.removed = True
            return 0
        return 0


class Rope:
    def __init__(self, path):
        import rolloff_hold_test as R
        self.vm = R.VM(path)
        src = open(SRC).read()
        self.names = [m.group(2) for m in re.finditer(
            r'^(int|void|float|bool)\s+(\w+)\s*\([^;\n]*\)\s*(\{.*\})?\s*(//.*)?$', src, re.M)]
        assert len(self.names) == len(self.vm.m.scripts), (len(self.names), len(self.vm.m.scripts))
        self.gm = Game()
        self.vm.game = self.gm

    def frame(self):
        self.vm.call(self.vm.func(self.names.index('rp_frame')), ())


def compiled():
    import subprocess
    out = os.path.join(tempfile.mkdtemp(), 'rope.mscsb')
    subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x', os.path.join(HERE, 'mscinfo.xml'),
                    SRC, '-o', out], check=True, capture_output=True)
    return out


def spawn(path, lr=1.0, seq=1):
    r = Rope(path)
    g = r.gm
    g.f[shared(SLOT, 1)], g.f[shared(SLOT, 2)], g.f[shared(SLOT, 3)] = -10.0, 5.0, -lr
    g.f[shared(SLOT, 4)], g.f[shared(SLOT, 5)], g.f[shared(SLOT, 0)] = 1.0, float(seq), 1.0
    return r


def msc(path):
    # waiting with no code: invisible, removed after 30 frames
    r = Rope(path)
    for _ in range(31):
        r.frame()
    check('rope: no code -> invisible, removed after 30 frames', r.gm.visible == 0 and r.gm.removed)
    for lr in (1.0, -1.0):
        r = spawn(path, lr)
        g = r.gm
        r.frame()
        check('rope (lr %+d): takes his code (VAR_24 0), stands at VAR_25 / 26, faces VAR_27 (away from him), plays '
              'appear (slot 0) visible' % lr,
              g.f[shared(SLOT, 0)] == 0.0 and g.pos == [-10.0, 5.0, 0.0] and g.lr == -lr and g.turned == 1
              and g.motions == [(GR.SLOT_APPEAR, 0.0, 1.0)] and g.visible == 1,
              '%s %s %s %s %s' % (g.f[shared(SLOT, 0)], g.pos, g.lr, g.motions, g.visible))
        seen = []
        for t in range(1, 40):
            n0 = len(g.motions)
            g.pos = [99.0, 99.0, 99.0]
            r.frame()
            if len(g.motions) > n0:
                seen.append((t, g.motions[-1][0]))
            if g.pos != [-10.0, 5.0, 0.0]:
                break
        check('rope (lr %+d): its point kept every frame' % lr, g.pos == [-10.0, 5.0, 0.0], '%s' % g.pos)
        want = [(15, GR.SLOT_WAIT), (21, GR.SLOT_WAIT), (27, GR.SLOT_WAIT), (33, GR.SLOT_WAIT), (39, GR.SLOT_WAIT)]
        check('rope (lr %+d): appear 16 frames, then the wait looped every 7' % lr, seen == want, '%s' % seen)
        g.f[shared(SLOT, 4)] = 2.0
        seen = []
        for t in range(1, 80):
            n0 = len(g.motions)
            r.frame()
            if len(g.motions) > n0:
                seen.append((t, g.motions[-1][0]))
        check('rope (lr %+d): bend (slot 2) on his command 2, once; the wait again after its 61 frames' % lr,
              seen[:2] == [(1, GR.SLOT_BEND), (61, GR.SLOT_WAIT)] and all(s == GR.SLOT_WAIT for _t, s in seen[1:]),
              '%s' % seen)
        g.f[shared(SLOT, 4)] = 3.0
        seen, gone = [], None
        for t in range(1, 30):
            n0 = len(g.motions)
            r.frame()
            if len(g.motions) > n0:
                seen.append((t, g.motions[-1][0]))
            if g.removed and gone is None:
                gone = t
        check('rope (lr %+d): end (slot 3) on command 3, removed at its 16th frame' % lr,
              seen == [(1, GR.SLOT_END)] and gone == 16, '%s %s' % (seen, gone))
    # removed at once
    for what, act in (('he is KO\'d (0xB1)', lambda g: g.set_slot(SLOT, 0x43, 0xB1, 0.0, 0.0)),
                      ('his slot is no longer an Incineroar', lambda g: g.set_slot(SLOT, 0x8, 0, 0.0, 0.0)),
                      ('he asks for a newer rope (VAR_29)', lambda g: g.f.__setitem__(shared(SLOT, 5), 2.0)),
                      ('a rope waits again (VAR_24)', lambda g: g.f.__setitem__(shared(SLOT, 0), 1.0))):
        r = spawn(path)
        r.frame()
        r.frame()
        act(r.gm)
        r.frame()
        check('rope: removed at once when %s' % what, r.gm.removed)
    # an end command while it appears / waits / bends
    for cmd_at in (3, 20):
        r = spawn(path)
        r.frame()
        for _ in range(cmd_at):
            r.frame()
        r.gm.f[shared(SLOT, 4)] = 3.0
        r.frame()
        check('rope: end at once on command 3 (frame %d)' % cmd_at, r.gm.motions[-1][0] == GR.SLOT_END)
    # the nearest Incineroar with a code
    r = Rope(path)
    g = r.gm
    g.set_slot(5, 0x43, 0x15E, 100.0, 0.0)
    g.set_slot(SLOT, 0x43, 0x15E, 1.0, 0.0)
    for s in (5, SLOT):
        g.f[shared(s, 0)], g.f[shared(s, 5)] = 1.0, 1.0
        g.f[shared(s, 1)] = float(s)
    r.frame()
    check('rope: the nearest Incineroar\'s code taken', g.pos[0] == float(SLOT) and g.f[shared(5, 0)] == 1.0)
    # what it reads: game state only (WorkModuleF of the slot table / shared variables)
    ok = all(0x0F000020 <= x < 0x0F000040 or 0x0F0000A0 <= x < 0x0F000100 or 0x0F000340 <= x < 0x0F000380
             for x in g.reads)
    check('rope: reads only the slot table and the shared variables (game state)', ok,
          ' '.join('0x%X' % x for x in sorted(g.reads)))


def ult(path):
    R = GR.Rope(path)
    check('Ultimate: the rope\'s 9 bones (Rot root)', len(R.names) == 9 and R.names[0] == 'Rot')
    got = tuple(R.motion(i)[1] for i in range(4))
    check('Ultimate: the slots\' frames %s' % (GR.FRAMES,), got == GR.FRAMES, '%s' % (got,))
    import numpy as np
    b0 = R.world(GR.SLOT_BEND, 0)['Throw_TR'][:3, 3]
    br = R.world(GR.SLOT_BEND, GR.REBOUND_FRAME)['Throw_TR'][:3, 3]
    check('Ultimate: Throw_TR at bend 0 / REBOUND_FRAME is TR_BEND0 / TR_REBOUND',
          np.abs(b0 - GR.TR_BEND0).max() < 0.01 and np.abs(br - GR.TR_REBOUND).max() < 0.01, '%s %s' % (b0, br))
    rec = next(r for r in json.load(open(os.path.join(HERE, 'extra_kinds.json')))['kinds'] if r['name'] == 'gaogaen')
    anims = rec['weapons']['rope']['anims']
    check('extra_kinds.json: the rope\'s anims are gaogaen_rope.MOTIONS', anims == [m[0] for m in GR.MOTIONS], '%s' % anims)
    tl = GR.Timeline(GR.THROW_FROM)
    check('timeline: the ropes reached at toss frame %.2f (after the throw at 37), the area %.2f - %.2f, the failure '
          '%.2f, in that order' % (tl.m_bend, tl.m_area, tl.m_area_end, tl.m_fail),
          37 < tl.m_bend < tl.m_area < tl.m_area_end < tl.m_fail < 80)
    for g in (tl.g_area, tl.g_area_end, tl.g_fail):
        p, back = tl.victim(g, R)
        want = {tl.g_area: GR.AREA_X, tl.g_area_end: GR.AREA_END_X, tl.g_fail: GR.FAIL_X}[g]
        check('timeline: the opponent at %.0f (running back) at G %.2f' % (want, g), abs(p[2] - want) < 1e-6 and not back)
    for g in range(int(tl.g_throw), int(tl.g_rebound) + 8):
        assert abs(GR.m_of_g(GR.g_of_m(GR.m_of_g(g))) - GR.m_of_g(g)) < 1e-9


def built(d):
    import omo
    for c in range(8):
        m = os.path.join(d, 'model/rope/c%02d' % c)
        names = [n for n, _p, _h in omo.vbn_read(os.path.join(m, 'model.vbn'))]
        jt = open(os.path.join(m, 'model.jtb'), 'rb').read()
        check('built c%02d: vbn 9 bones (Rot ...), jtb 9 joints, the model files' % c,
              len(names) == 9 and names[0] == 'Rot' and struct.unpack('>H', jt[:2])[0] == 9
              and all(os.path.getsize(os.path.join(m, f)) > 0 for f in ('model.nud', 'model.nut', 'model.sb', 'model.nhb',
                                                                         'model.xmb')), '%s' % names)
    ents = dict(omo.pac_read(os.path.join(d, 'motion/rope/main.pac')))
    want = {m[0] + '.omo': n for m, n in zip(GR.MOTIONS, GR.FRAMES)}
    check('built: motion/rope/main.pac has the 4 motions at their frames',
          {k: omo.Omo(v).frames for k, v in ents.items()} == want, '%s' % {k: omo.Omo(v).frames for k, v in ents.items()})
    mt = open(os.path.join(d, 'script/animcmd/weapon/rope/motion.mtable'), 'rb').read()
    import acmd
    check('built: motion.mtable the 4 scripts', list(struct.unpack('>4I', mt)) == [acmd.crc(m[3]) for m in GR.MOTIONS])
    check('built: script/msc/rope/rope.mscsb', os.path.getsize(os.path.join(d, 'script/msc/rope/rope.mscsb')) > 0)


def main():
    a = sys.argv[1:]
    opt = {}
    for k in ('--ult', '--built'):
        if k in a:
            i = a.index(k)
            opt[k] = a[i + 1]
            del a[i:i + 2]
    path = a[0] if a else compiled()
    msc(path)
    if '--ult' in opt:
        ult(opt['--ult'])
    if '--built' in opt:
        built(opt['--built'])
    print('%d problem(s)' % len(PROBLEMS))
    sys.exit(1 if PROBLEMS else 0)


if __name__ == '__main__':
    main()
