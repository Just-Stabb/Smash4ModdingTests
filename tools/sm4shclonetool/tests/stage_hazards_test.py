#!/usr/bin/env python3
"""(2.7) Stage hazards (stage_gimmicks.py's 2.7 half) in unicorn, on the game's own code: conveyors and wind pushing a
battle object through the game's own area reader, Kongo Jungle 64's barrel cannon made by its own class with the
editor's launch, damage shapes that hurt with the file's attack, damage shapes and platforms that take hits and break,
falling platforms, each frame through the generic stage's update.

  python3 tools/sm4shclonetool/tests/stage_hazards_test.py PATCHED.rpx

PATCHED: an executable the tool patched with at least one stage clone (run_all's build 3). The machine is
stage_gimmicks_test's (stage_motion_test's heap, imports and ground manager, and its stand-in battle object world:
0x02BF1E6C, 0x0312E850 and the manager's registrations) with: the battle object lookups of the game's area reader
(0x02BF3D8C, 0x02BF2108: a contact's id -> the gimmick that made the area; the reader 0x020014A4, its getter 0x03137008
and the push 0x02BFC1C8 are the game's); the gimmick module's virtuals (as stage_gimmicks_test, they return 0) and, in
their place, a recorder for what the hazards ask of them: a hurt shape added (0x03133FF0), a link's shapes taken
(0x03134014, 0x03134328), the damage taken this frame (0x0313408C: the test's value), the attack set (0x031343CC: its
0x68 bytes), a gimmick removed / back (0x03133DFC, 0x03133DAC); a model's draw-side primitives (its place 0x031592A4,
the render scene 0x03158994 / 0x031589E0, visibility 0x032FF668 / 0x032FF68C: recorded; the flags +0x118 are the
model's own); Kongo Jungle 64's barrel's model and sound calls when it takes a fighter (0x0315871C, 0x031593FC,
0x031592B4, 0x03159628, 0x0312539C) and the message it sends (0x03134F60: recorded). Everything else is the game's:
the stage update 0x02D1CF9C with its hook, the link manager's lookup, the grounds (the manager's maker, place, on / off
0x0315EDD8, handle pass), GconArea and its third area kind, GimmickControllerBase, StageBase's attacking gimmick
0x03129A90 and attack fill 0x0314C218, Kongo Jungle 64's barrel class (constructor, data, message handler, launch).

Checks: the hook; conveyors (kind 4, speed / direction from the file, the push the game's reader gives) and wind
(kind 2, any angle); the barrel (its class, data, models, event area 0xA, the launch it sends: angle / power /
damage); damage shapes that hurt (the attack as set); damage shapes that take hits (life, break: the part gone, back
after its frames; a trigger instead); breaking platforms (hurt spheres, hits); falling platforms (the landing
callback, the delay, the fall carrying its grounds, gone at y -200, back); vanilla kinds untouched.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import stage_motion_test as MT  # noqa: E402
import stage_gimmicks_test as GT  # noqa: E402
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import stage_gimmicks as G  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402
from unicorn import Uc, UC_HOOK_CODE  # noqa: E402,F401

FAILS = []
STAGE_PTR, FIGHTER_MGR = 0x102F7020, 0x102F7024
AREA_VT, BARREL_VT = 0x10167AEC, 0x100586DC
BO_EXISTS, BO_HANDLE = 0x02BF3D8C, 0x02BF2108
PUSH, READER = 0x02BFC1C8, 0x020014A4
BARREL_MSG, BARREL_FIRE = 0x023EE720, 0x023EDB68
GROUND_CONTACTS = 0x02D5953C            # a ground handle's contact pass: its callback (+0x48) per contact
REC = {'shape': G.GIM_SHAPE, 'shapes': G.GIM_SHAPES, 'attack_shapes': G.ATTACK_SHAPES, 'set_attack': G.SET_ATTACK,
       'gim_off': G.GIM_OFF, 'activate': G.ACTIVATE, 'model_pos': G.MODEL_POS, 'scene_add': G.SCENE_ADD,
       'scene_remove': G.SCENE_REMOVE, 'set_visible': G.SET_VISIBLE, 'send': 0x03134F60}
QUIET = (0x0315871C, 0x031593FC, 0x031592B4, 0x03159628, 0x0312539C,
         0x032FF744)                    # the draw model's world matrix (its paired-single maths: not run)


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def near(a, b, tol=2e-3):
    return len(a) == len(b) and all(abs(p - q) <= tol for p, q in zip(a, b))


class M(GT.M):
    def __init__(self, path):
        super().__init__(path)
        self.rec = {k: [] for k in REC}
        for k, a in REC.items():
            self.stub(a, (lambda k=k: self.record(k)))
        for a in QUIET:
            self.stub(a, lambda: 0)
        self.damage = 0.0
        self.stub(G.GIM_DAMAGE, self.give_damage)
        self.stub(G.IS_VISIBLE, lambda: 0)
        self.objs = {}
        self.stub(BO_EXISTS, lambda: 1)
        self.stub(BO_HANDLE, self.handle)
        self.setw(FIGHTER_MGR, self.alloc(0x100))

    def give_damage(self):
        raw = getattr(self.mu, '_uc', self.mu)
        from unicorn import ppc_const as P
        raw.reg_write(P.UC_PPC_REG_FPR1, MT.f2d(self.damage))
        return None

    def record(self, k):
        regs = [self.r(i) for i in range(3, 8)]
        fl = []
        raw = getattr(self.mu, '_uc', self.mu)
        from unicorn import ppc_const as P
        for i in (1, 2, 3):
            fl.append(round(MT.d2f(raw.reg_read(getattr(P, 'UC_PPC_REG_FPR%d' % i))), 4))
        extra = None
        if k == 'shape':
            extra = [round(self.fl(regs[2] + o), 4) for o in (0, 4, 0x18)]
        elif k == 'set_attack':
            extra = bytes(self.mu.mem_read(regs[2], 0x68))
        elif k == 'send':
            extra = bytes(self.mu.mem_read(regs[1], 0xA0))
        self.rec[k].append((regs, fl, extra))
        return 0

    def handle(self):
        """0x02BF2108(manager, &handle, id): the battle object of that id"""
        obj = self.objs.get(self.r(5))
        h = self.alloc(0x40)
        self.mu.mem_write(h + 0x1E, b'\x04')
        acc = self.alloc(0x100)
        self.setw(h + 0xC, acc)
        if obj is not None:
            self.setw(acc + 0x98, self.w(self.w(obj + 0x28) + 0xE4))
        self.setw(self.r(4), h)
        return self.r(4)

    def link(self, name, handles, joint=-1):
        """stage_motion_test's link, with the name where the link manager's lookup 0x0315CFE0 compares it (+0x48 its
        hash as 0x020FF398 makes it, +0x50 its characters)"""
        ln = super().link(name, handles, joint)
        h = 0x811C9DC5
        for c in name.encode():
            h = ((h * 0x89) & 0xFFFFFFFF) ^ c
        self.setw(ln + 0x48, h)
        self.mu.mem_write(ln + 0x50, name.encode() + b'\0')
        return ln

    def lvd_stage(self, kind, shapes=(), points=(), links=(), models=()):
        st = self.stage(kind, [self.doc(shapes=shapes, points=points)])
        self.setw(st + MT.SM.LINKS, self.vector(list(links)))
        snd = self.alloc(0x20)
        self.setw(snd, self.alloc(0x400))
        self.setw(st + G.STAGE_SOUND, snd)
        self.models(list(models))
        ptr = self.alloc(8)
        self.setw(ptr, st)
        self.setw(STAGE_PTR, ptr)
        return st

    def elems(self, st, off):
        recs = self.w(st + 0x1D4)
        doc = self.w(self.w(recs) + 8)
        n, arr = self.w(doc + off), self.w(doc + off + 4)
        return {bytes(self.mu.mem_read(arr + G.E_SIZE * i + G.E_TAG, 0x40)).split(b'\0')[0].decode(): arr + G.E_SIZE * i
                for i in range(n)}

    def push(self, gimmick, kind=0x19):
        """the game's area reader as a battle object meets the gimmick's area: (energy, vector) of its push"""
        bo = self.w(gimmick + 0xC)
        oid = self.w(bo)                # its battle object's id (category 3 in the top nibble, as 0x020014A4 reads it)
        self.objs[oid] = bo
        this, vt, nop = self.alloc(0x20), self.alloc(0x40), self.code('blr')
        for o in range(0, 0x40, 4):
            self.setw(vt + o, nop)
        self.setw(this, vt)
        acc, kin, kvt = self.alloc(0x100), self.alloc(0x40), self.alloc(0x200)
        self.setw(acc + 0x34, kin)
        self.setw(kin, kvt)
        got = []
        rec = self.code('blr')
        for o in range(0, 0x200, 4):
            self.setw(kvt + o, nop)
        self.setw(kvt + 0x104, rec)

        def cb(uc, a, s, u):
            got.append((self.r(4), [round(self.fl(self.r(5) + 4 * i), 3) for i in range(3)]))
        hk = self.mu.hook_add(UC_HOOK_CODE, cb, begin=rec, end=rec)
        contacts = self.alloc(0x40)
        arr = self.alloc(0x18)
        self.setw(arr + 8, oid)
        self.mu.mem_write(arr + 0xC, bytes((3, kind)))
        self.setw(contacts + 4, 1)
        self.setw(contacts + 8, arr)
        self.call(PUSH, this, acc, contacts)
        self.mu.hook_del(hk)
        return got

    def third(self, gimmick):
        mod = None
        for b in self.bos:
            if b['bo'] == self.w(gimmick + 0xC):
                mod = b['mod']
        out = self.alloc(0x40)
        r = self.call(G.THIRD_GET, mod, out)
        return (r, self.w(out) >> 16, round(self.fl(out + 4), 4), round(self.fl(out + 8), 4),
                (self.w(mod + 0x2C) >> 16) & 0xFF, [round(self.fl(mod + 0x3C + 4 * i), 4) for i in range(4)])

    def made(self, vt):
        return self.objects(vt)

    def update(self, st, frames=1):
        for _ in range(frames):
            self.call(MT.STAGE_UPDATE, st, f=(1.0,))
            self.call(MT.PASS, self.mgr)


def main():
    patched = sys.argv[1]
    base, rec = X.find_marker(Rpx(patched))
    reg = rec['registry']
    n = len(reg['stages'])
    first = G.FIRST_KIND
    m = M(patched)
    w = m.w(G.UPDATE_HOOK)
    check('the hook 0x%08X (StageBaseCafe\'s update, its epilogue: was mr r3, r31) is a branch into the patch'
          % G.UPDATE_HOOK, (w >> 26, w != G.one(G.UPDATE_HOOK, 'mr r3, r31')), (18, True))
    lay = X.layout(base, reg)
    lo, hi = lay['stage_gimmicks']
    check('the stage gimmicks part: 0x%X bytes (2.6: 0x800), the kinds part right after it' % (hi - lo),
          (hi - lo, lay['kinds'][0] == hi), (G.SIZE, True))
    m.manager()

    # ---- conveyors and wind
    shapes = [m.elem('_tag_CNV0001_Belt', 3, (-50.0, 50.0, 0.0, 10.0)),
              m.elem('_tag_CNV0002', 3, (60.0, 100.0, -5.0, 5.0)),
              m.elem('_tag_WND0001_Gust', 3, (-100.0, 100.0, 20.0, 120.0))]
    points = [m.elem('_tag_CNV0001', 4, (-1.5, 0.0, 0.0)), m.elem('_tag_WND0001', 4, (2.0, 30.0, 0.0))]
    st = m.lvd_stage(first, shapes, points)
    nb = len(m.bos)
    res, kept = m.setup(st)
    areas = m.made(AREA_VT)
    check('setup: three GconAreas (two conveyors, one wind), each a battle object started; the setup\'s result and '
          'r26-r31 kept', (len(areas), len(m.bos) - nb, res, kept), (3, 3, 0x1234ABCD, True))
    c1, c2, wd = areas
    check('conveyor 1: the third area kind as the game reads it (0x03137008): kind 4 (Mario Maker\'s / Peach\'s '
          'Castle 64\'s), speed 1.5, angle 180 (x -1.5: to the left); group 0x1A at the rectangle\'s centre (0, 5), '
          '100 x 10', m.third(c1), (1, 4, 1.5, 180.0, 0x1A, [0.0, 5.0, 100.0, 10.0]))
    check('conveyor 2 (no settings point): speed 0.5 (Peach\'s Castle 64\'s), angle 0 (right)', m.third(c2)[1:4],
          (4, 0.5, 0.0))
    check('wind: kind 2, strength 2, angle 30 (written over the setter\'s 0 / 180), 200 x 100 around (0, 70)',
          m.third(wd), (1, 2, 2.0, 30.0, 0x1A, [0.0, 70.0, 200.0, 100.0]))
    got = m.push(c1)
    check('conveyor 1 through the game\'s area reader (0x02BFC1C8 -> 0x020014A4 -> 0x03137008), a fighter\'s area '
          '(kind 0x19) on it: its KineticModule (+0x34) vtable +0x104 told energy 2, (-1.5, 0)',
          [(e, [round(v, 2) for v in vec[:2]]) for e, vec in got], [(2, [-1.5, 0.0])])
    got = m.push(wd)
    check('wind through the same reader: energy 2, (2 cos 30, 2 sin 30)', [(e, vec[:2]) for e, vec in got],
          [(2, [round(2 * math.cos(math.radians(30)), 3), round(2 * math.sin(math.radians(30)), 3)])])

    # ---- Kongo Jungle 64's barrel cannon
    sk = m.skeleton(1)
    names = ('dyr_Barrel2_in_set', 'dyr_Barrel2_set', 'dyr_Barrel2_move_set')
    mods = [m.model(nm, sk) for nm in names]
    shapes = [m.elem('_tag_BRL0001_dyr_Barrel2', 3, (-10.0, 10.0, -8.0, 8.0)),
              m.elem('_tag_BRL0002_dyr_Missing', 3, (-10.0, 10.0, -8.0, 8.0))]
    points = [m.elem('_tag_BRL0001', 4, (45.0, 120.0, 0.0))]
    st = m.lvd_stage(first, shapes, points, models=mods)
    m.setup(st)
    brl = m.made(BARREL_VT)
    check('barrel: one of Kongo Jungle 64\'s class (vtable 0x100586DC) for the rectangle whose three models are '
          'there, none for the one whose models are missing', len(brl), 1)
    b = brl[0]
    check('barrel: its models (+0x1FC NAME_in_set, +0x68 NAME_set, +0x1F8 NAME_move_set)',
          [m.w(b + 0x1FC), m.w(b + 0x68), m.w(b + 0x1F8)], mods)
    data = (m.w(b + 0xB0), m.w(b + 0xB4) >> 16, round(m.fl(b + 0xB8), 3), round(m.fl(b + 0xBC), 3),
            round(m.fl(b + 0xCC), 1), [round(m.fl(b + o), 4) for o in (0xA0, 0xA4, 0xA8, 0xAC)],
            [round(m.fl(b + o), 3) for o in (0xDC, 0xE0, 0xE4, 0xE8, 0xEC, 0xF0, 0xF4, 0xF8)])
    check('barrel: its data (0x023EE9C4, +0xA0..): Kongo Jungle 64\'s (5, 0.075, 0.025, 0.25; event 0xA; damage 4, '
          'growth 100, set 0, 0, 1.5, 1) with the rectangle\'s 20 x 16 capture area, the angle 45, power (base '
          'knockback) 120, no auto-fire (z 0: 36000 frames)',
          data, (0, 0xA, 20.0, 16.0, 36000.0, [5.0, 0.075, 0.025, 0.25],
                 [4.0, 45.0, 100.0, 0.0, 120.0, 0.0, 1.5, 1.0]))
    mod = [x['mod'] for x in m.bos if x['bo'] == m.w(b + 0xC)][0]
    out = m.alloc(0x40)
    r = m.call(GT.EVENT_GET, mod, out)
    check('barrel: its capture area as the fighter\'s event code reads it (0x0313709C): event 0xA',
          (r, m.w(out + 4) >> 16), (1, 0xA))
    msg = m.alloc(0xA0)
    m.setw(msg + 8, m.w(m.w(b + 0xC)))
    m.setw(msg + 0xC, 2)
    m.setw(msg + 0x10, 0x1234)
    m.call(BARREL_MSG, b, msg)
    check('barrel: a fighter enters (its message 2, 0x023EE720): held (state +0x100 1, the fighter +0x110)',
          (m.w(b + 0x100), m.w(b + 0x110)), (1, 0x1234))
    m.rec['send'][:] = []
    m.call(BARREL_FIRE, b)
    sent = m.rec['send']
    ok = len(sent) == 1
    if ok:
        mb = sent[0][2]
        msgv = struct.unpack_from('>I', mb, 0xC)[0], struct.unpack_from('>I', mb, 8)[0]
        atk_at = struct.unpack_from('>I', mb, 0x24)[0]
        atk = bytes(m.mu.mem_read(atk_at, 0x68))
        fields = (round(struct.unpack_from('>f', atk, 0x18)[0], 3),) + struct.unpack_from('>4i', atk, 0x20)
    check('barrel: its launch (0x023EDB68): message 4 to the fighter with the attack: damage 4, angle 45, growth 100, '
          'set 0, base 120', (msgv, fields) if ok else len(sent), ((4, 0x1234), (4.0, 45, 100, 0, 120)))

    # ---- damage shapes that hurt
    dl = m.alloc(0x40)
    ln = m.link('spikes', [])
    m.setw(ln + G.L_DMGER, dl)
    points = [m.elem('_tag_HRT0001_spikes', 4, (12.0, 50.0, 70.0)), m.elem('_tag_HRK0001', 4, (40.0, 0.0, 2.0)),
              m.elem('_tag_HRT0002_nolink', 4, (12.0, 50.0, 70.0))]
    st = m.lvd_stage(first, (), points, links=[ln])
    m.rec['set_attack'][:] = []
    m.rec['attack_shapes'][:] = []
    nb = len(m.bos)
    m.setup(st)
    sa = m.rec['set_attack']
    van = m.alloc(0x80)
    m.call(G.BASE_FILL, st, 0, van)
    vb = bytes(m.mu.mem_read(van + 4, 0x68))
    if sa:
        a = sa[0][2]
        diff = sorted({i & ~3 for i in range(0x68) if a[i] != vb[i]})
        vals = (round(struct.unpack_from('>f', a, 0x18)[0], 3),) + struct.unpack_from('>4i', a, 0x20) + (a[0x43],)
    check('hurt: one attacking gimmick (StageBase\'s 0x03129A90, kind 0xD: a battle object), the attack set once '
          '(0x031343CC, index 0): damage 12, angle 50, growth 70, set 0, base 40, effect 2; every other byte '
          'StageBase\'s own fill (0x0314C218); none for the point naming no link',
          (len(m.bos) - nb, len(sa), sa[0][0][1] if sa else None, vals if sa else None, diff if sa else None),
          (1, 1, 0, (12.0, 50, 70, 0, 40, 2), [0x18, 0x20, 0x24, 0x2C, 0x40]))
    ash = m.rec['attack_shapes']
    check('hurt: the link\'s attacking shapes given to it (0x03134328(w, [link +0x17C], 0, 0)) by StageBase\'s maker and '
          'again as StageBase\'s +0x37C does', [x[0][1:4] for x in ash], [[dl, 0, 0], [dl, 0, 0]])

    # ---- damage shapes that take hits, breaking platforms, falling platforms (each frame)
    def plat(name, y):
        h = m.ground(MT.REL, (0.0, y))
        ln = m.link(name, [h])
        return h, ln
    hp, lp = plat('pillar', 0.0)
    m.setw(lp + G.L_DMGEE, m.alloc(0x40))
    hb, lb = plat('plat', 30.0)
    hf, lf = plat('fplat', 60.0)
    sk2 = m.skeleton(1)
    mp, mb_, mf = m.model('pillar', sk2), m.model('plat', sk2), m.model('fplat', sk2)
    for md in (mp, mb_, mf):
        m.setw(md + 0x118, 0x000C0000)
        m.setf(md + 0xD0, 1.0)
        m.setf(md + 0xD4, 2.0)
        m.setf(md + 0xD8, 3.0)
    shapes = [m.elem('_tag_BRK0001_plat', 3, (-20.0, 20.0, 28.0, 32.0)),
              m.elem('_tag_FAL0001_fplat', 3, (-12.0, 12.0, 58.0, 62.0))]
    points = [m.elem('_tag_BRK0001', 4, (0.0, 3.0, 0.0)), m.elem('_tag_FAL0001', 4, (10.0, 60.0, 3.0)),
              m.elem('_tag_HIT0001_pillar', 4, (30.0, 120.0, 0.0)), m.elem('_tag_HIT0002_pillar', 4, (5.0, 0.0, 20001.0))]
    st = m.lvd_stage(first, shapes, points, links=[lp, lb, lf], models=[mp, mb_, mf])
    m.rec['shape'][:] = []
    m.rec['shapes'][:] = []
    m.setup(st)
    sh = m.rec['shape']
    check('breaking platform: a gimmick taking hits (0x03133A8C(0, 0, 2, 1)) with hurt spheres along its rectangle: '
          '8 (40 wide, radius 2), centres (-17.5 .. 17.5, 30)', [x[2] for x in sh],
          [[-17.5 + 5.0 * i, 30.0, 2.0] for i in range(8)])
    check('damage shapes taking hits: the link\'s damage shapes given to their gimmicks (0x03134014(w, 0, [link '
          '+0x178])), both points', [x[0][1:3] for x in m.rec['shapes']], [[0, m.w(lp + G.L_DMGEE)]] * 2)
    S = m.elems(st, G.SHAPES)
    P_ = m.elems(st, G.POINTS)
    e_brk, e_fal = S['_tag_BRK0001_plat'], S['_tag_FAL0001_fplat']
    e_hit, e_hit2 = P_['_tag_HIT0001_pillar'], P_['_tag_HIT0002_pillar']
    check('their state (each element\'s +0x28..+0x3F): the magic, state 0; lives 3 hits, 30 and 5 damage',
          [(m.w(e + G.ST) >> 8, m.w(e + G.ST) & 0xFF, round(m.fl(e + G.ST_V), 2)) for e in (e_brk, e_hit, e_hit2)],
          [(G.MAGIC >> 8, 0, 3.0), (G.MAGIC >> 8, 0, 30.0), (G.MAGIC >> 8, 0, 5.0)])
    g_hp, g_hb, g_hf = m.w(hp), m.w(hb), m.w(hf)

    def on(g):
        """a ground's on flag (+0x72: 0x0315EDD8 runs 0x02D5D870 / 0x02D5D6E0 on each handle's ground)"""
        return m.mu.mem_read(g + 0x72, 1)[0]
    m.damage = 0.0
    m.update(st)
    check('a frame without damage: nothing broken, every ground on', [on(g) for g in (g_hp, g_hb, g_hf)], [1, 1, 1])
    m.damage = 12.0
    m.update(st, 2)
    check('damage shape 1 (life 30) after 2 frames of 12: 6 left, still there; damage shape 2 (life 5) broke at the '
          'first: its trigger (z 20001: breaking platform 1) set, its own part kept',
          (round(m.fl(e_hit + G.ST_V), 2), m.w(e_hit + G.ST) & 0xFF, m.w(e_hit2 + G.ST) & 0xFF), (6.0, 0, 2))
    check('breaking platform 1 (3 hits): broken by the trigger at the second frame (before its own third hit): its '
          'gimmick off (0x03133DFC), its grounds off (0x0315EDD8: line +0x72 0), its model hidden (+0x118 bit 0x80000 '
          'clear), gone for good (z 0: state 2)',
          (m.w(e_brk + G.ST) & 0xFF, on(g_hb), (m.w(mb_ + 0x118) >> 19) & 1), (2, 0, 0))
    m.update(st)
    check('damage shape 1 broken at the third 12: its pillar gone (grounds off, model hidden), back in 120 frames '
          '(state 1)', (m.w(e_hit + G.ST) & 0xFF, on(g_hp), (m.w(mp + 0x118) >> 19) & 1, round(m.fl(e_hit + G.ST_T))),
          (1, 0, 0, 120))
    m.damage = 0.0
    nact = len(m.rec['activate'])
    m.update(st, 120)
    check('after 120 frames: the pillar back (grounds on, model shown), its gimmick back (0x03133DAC, then '
          '0x03133E4C, which activates it again itself: 2 calls), its life 30 again', (m.w(e_hit + G.ST) & 0xFF, on(g_hp), (m.w(mp + 0x118) >> 19) & 1,
                                len(m.rec['activate']) - nact, round(m.fl(e_hit + G.ST_V), 2)), (0, 1, 1, 2, 30.0))
    # the falling platform
    hnd = hf
    cb, user, en = m.w(hnd + 0x48), m.w(hnd + 0x4C), m.mu.mem_read(hnd + 0x44, 1)[0]
    check('falling platform: its ground\'s landing callback (+0x48: code of the part, +0x4C its element, +0x44 1), as '
          'Mario Maker\'s donut block\'s (0x0248ADB4)', (cb != 0, user == e_fal, en), (True, True, 1))
    def landed(cat):
        """the game's ground contact pass (0x02D5953C) with one object touching the ground: its event (+0xD0: the
        object's byte +0x14C) to the ground's callback"""
        arr, obj, obj2 = m.alloc(0x14), m.alloc(0x300), m.alloc(0x100)
        m.setw(arr, obj)
        m.setw(arr + 8, obj2)
        m.mu.mem_write(obj + 0x2B0, b'\x01\x01')
        m.mu.mem_write(obj + 0x14C, bytes((cat,)))
        m.mu.mem_write(obj2 + 0x7C, b'\x01')
        m.mu.mem_write(hnd + 0x163, b'\x01')
        m.mu.mem_write(hnd + 0x167, b'\x01')
        m.setw(hnd + 0x104, arr)
        m.setw(hnd + 0x108, arr + 0x14)
        m.call(GROUND_CONTACTS, hnd)
        m.setw(hnd + 0x108, arr)
        return m.mu.mem_read(e_fal + G.ST_FLAG, 1)[0]
    check('the game\'s contact pass (0x02D5953C) with an object whose byte +0x14C is 1: its callback told event 1: '
          'nothing (Mario Maker\'s 0x0248AC34 tests 0)', landed(1), 0)
    check('the contact pass with an object whose byte +0x14C is 0 (landed): the platform\'s flag', landed(0), 1)
    def stood():
        """(2.8) a frame stood on: the ground's callback as its contact pass calls it (+0x48(event 0, +0x4C)), the
        contact pass itself having been run above"""
        ev = m.alloc(0x20)
        m.call(m.w(hnd + 0x48), ev, m.w(hnd + 0x4C))
    y0 = m.fl(hnd + 8)
    m.rec['model_pos'][:] = []
    m.update(st)                        # (2.8) the donut block's own steps (0x0248B000, stage_gimmicks.DONUT)
    t1 = (round(m.fl(e_fal + G.ST_T), 3), m.w(e_fal + G.ST) & 0xFF)
    m.update(st, 5)
    t2 = (round(m.fl(e_fal + G.ST_T), 3), m.w(e_fal + G.ST) & 0xFF)
    xs = [x[1][0] for x in m.rec['model_pos']]
    check('(2.8) stood on: its delay counted while it is stood on only (1 frame, then 5 frames without: still 1), '
          'shaking from the landing as the donut does (x 1 + sin(2 pi t / 4) x 0.25: 1.25, 1, 0.75, 1 ...)',
          (t1, t2, [round(x, 3) for x in xs[:4]]), ((1.0, 0), (1.0, 0), [1.25, 1.0, 0.75, 1.0]))
    for _ in range(9):
        stood()
        m.update(st)
    s1 = (m.w(e_fal + G.ST) & 0xFF, round(m.fl(e_fal + G.ST_T), 3), round(m.fl(e_fal + G.ST_V), 3))
    m.update(st, 10)
    check('(2.8) its delay (x 10) stood out: a pause of the shake x 0.5 (10 frames, shaking again: 19 left), then it '
          'falls (state 2), its ground still at rest', (s1, m.w(e_fal + G.ST) & 0xFF, round(m.fl(hnd + 8), 3)),
          ((1, 10.0, 19.0), 2, round(y0, 3)))
    ys = []
    for _ in range(70):
        m.update(st)
        ys.append(m.fl(hnd + 8))
    a, top = G.DONUT['accel'], 3.0
    T = top / a

    def fell(t):
        return a * t * t / 2 if t <= T else a * T * T / 2 + (t - T) * top
    worst = max(abs((y0 - ys[t - 1]) - fell(t)) for t in range(1, 71))
    check('(2.8) falling as the donut (0x0248B1D4): a t^2 / 2 (a %g, its own) up to its top speed (z 3: t = 60), then 3 '
          'a frame; its ground carried down (the handle\'s y), its line still on; the model with it'
          % a, (worst < 2e-3, round(y0 - ys[9], 3), on(g_hf), round(m.rec['model_pos'][-1][1][1], 2)),
          (True, round(fell(10), 3), 1, round(2.0 - fell(70), 2)))
    k = 0
    while m.w(e_fal + G.ST) & 0xFF == 2 and k < 300:
        m.update(st)
        k += 1
    check('gone below y -200 (Mario Maker\'s 0x1006451C): grounds off, model hidden and back at its place, back in 60 '
          'frames (state 3)', (m.w(e_fal + G.ST) & 0xFF, on(g_hf), (m.w(mf + 0x118) >> 19) & 1,
                               m.rec['model_pos'][-1][1], m.fl(hnd + 8) <= -200.0), (3, 0, 0, [1.0, 2.0, 3.0], True))
    m.update(st, 60)
    check('after 60 frames: back at rest (y as before), grounds on, model shown, waiting again',
          (round(m.fl(hnd + 8), 3), on(g_hf), (m.w(mf + 0x118) >> 19) & 1, m.w(e_fal + G.ST) & 0xFF,
           m.mu.mem_read(e_fal + G.ST_FLAG, 1)[0]), (round(y0, 3), 1, 1, 0, 0))
    vparam = sys.argv[2] if len(sys.argv) > 2 else os.environ.get('S4CT_VPARAM', '')
    stdat = os.path.join(vparam, 'stage', 'MarioMaker_f_stdat.bin') if vparam else ''
    if stdat and os.path.exists(stdat):
        got = G.donut_from_stdat(open(stdat, 'rb').read())
        check('(2.8) the donut\'s values are Mario Maker\'s own: param/stage/MarioMaker_f_stdat.bin\'s values %s (the '
              'stage\'s param block +4 x index, read by the game\'s deserializer 0x02477314)'
              % ', '.join('%d' % i for i in sorted(G.DONUT_INDEX.values())), got, G.DONUT)
    else:
        print('skip (2.8) the donut\'s values against MarioMaker_f_stdat.bin: no param folder given (argument 2)')

    # ---- vanilla kinds and kinds past the tool's: nothing made, nothing ticked
    for kind in (0x15, 0x7F, first + 2 * n):
        shapes = [m.elem('_tag_CNV0001', 3, (-50.0, 50.0, 0.0, 10.0)), m.elem('_tag_BRK0001_plat', 3,
                                                                              (-20.0, 20.0, 28.0, 32.0))]
        points = [m.elem('_tag_HIT0001_pillar', 4, (30.0, 120.0, 0.0))]
        st = m.lvd_stage(kind, shapes, points, links=[lp])
        nb = len(m.bos)
        res = m.setup(st, r3=0x0BADF00D)
        S = m.elems(st, G.SHAPES)
        m.damage = 50.0
        r = m.call(MT.STAGE_UPDATE, st, f=(1.0,))
        check('kind 0x%X: the setup makes nothing (result and r26-r31 kept), no state written, the update as the '
              'game\'s (its result)' % kind, (len(m.bos) - nb, res, m.w(S['_tag_BRK0001_plat'] + G.ST), r),
              (0, (0x0BADF00D, True), 0, m.base_result))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
