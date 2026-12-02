"""(1.14) Parts moved by a stage's own code, as the game moves them: the stage's class run in an emulator.

The stage's own code (v288 cross_f.rpx: its class's constructor, set-up and per-frame update) runs in unicorn
(ppcemu.py) against a small fake of the engine: its models, its files, its links. What the code writes into each model
(its world matrix, whether it is shown) is recorded a frame at a time and kept as the stage's **preview track**, which
the timeline plays and scrubs. Tracks are made on the user's machine, from their own executable and stage files, the
first time a stage opens, and cached (keyed by the files' and the executable's hashes): nothing of the game ships.

The game's stage lifecycle (traced in v288):
- the stage manager makes the stage by its kind (0x03163B3C: the switch 0x03163BFC, each kind's class allocated with
  0x03374578 and constructed; the battle's random numbers seeded there: 0x105759C0 +0x20..+0x2C);
- then its vtable (at stage +0x111C) slots +0x14 (load: 0x031649F0, the stage descriptor (kind at +0, its folder path
  at +0x38) and its resource slot) and +0x1C (set-up: 0x03164A58, called again until it returns 0);
- each frame +0x2C (update, f1 the frame rate), +0x4C, +0x34, +0x54, +0x3C (0x03165574 - 0x031655D8).

The fake engine:
- the models: the generic set-up (StageBaseCafe 0x02D1C65C, which every class's own set-up calls first) loads every
  model folder of the stage into the models list (0x03140FC8 returns it: 0x10492EE8, +4 / +8 the list); here it makes
  one model object per folder, laid out as the game's model code reads it: the folder's name at +0x90 (0x03159238),
  "model/<folder>" at +8, the flags at +0x118, the matrix holder at +0xDC (its +8 the drawn instance, the world matrix
  3 x 4 at +0x350: 0x03159248 -> 0x032FF744), no animation player (+0xF4 0: the editor plays the part's own .omo);
  the "make a model by name" calls (0x03142B48 / 0x03141D2C on [0x102F7020]) make another copy of a folder;
- the files: the resource lookups (0x032D6F6C root, 0x032D7140 by path, 0x032D7880 copy, 0x032D8B9C data,
  0x032D9060 size, 0x032D4200 / 0x032D4600 release) give the stage's own files (its stdat, lvd ...);
- the base update 0x031415C8 (the models' animations, effects) returns 0;
- the rest of the engine runs as the game's code where it can; an object the fake doesn't make reads zeros
  (ppcemu: a page of zeros, a null call returning 0).

Fixed: the random numbers' seed (`SEED`), no fighters, no items: a stage whose code follows fighters or rolls dice
moves as it would with that seed and nobody on it (Properties says so).

(1.16) What 1.14's fake engine missed, so that transforming / travelling stages reach every form (the research:
the internals notes, "1.16"):
- the stages' random numbers: generator 0 (0x105759C0 +0x00..+0x0C, read by every stage's rand 0x02AB9A60 /
  0x02AB9AA8: the xorshift at 0x105759C0) is seeded as the battle seeds it (0x02D87E00 -> 0x0337413C(0x105759C0,
  seed)); 1.14 left it zero (every pick the first, every random time its shortest);
- the battle's GO (the stage's vtable +0x19C, called by the match sequence through [0x102F7020]) at frame 1: MarioU's
  area timer and others wait for it;
- the models' motion players stood in for (a frame per model, advanced by the frame rate, looping on its .omo's count -
  1 unless the code turned the loop off; 0x03158D78 frame, 0x03158D94 ended, 0x031593FC set, 0x03159458 / 0x03158A2C
  loop off / on; a model with a model.mta gets 0x00200000 as 0x031586F4 gives it): Kamek, Kalos's Dragon room ... wait
  on their frames;
- what the game draws: bits 0x000C0000 (0x031597DC), in the scene 0x00400000 (0x03158994 adds, 0x031589E0 removes: 925
  call sites) and the drawn instance's flag (0x032FF68C); 1.14 recorded the last only;
- the lvd record switches (hooks, nothing stood in for): 0x0314AF98(stage, n) the camera range and blast zone from
  record n, 0x0314B9D4(stage, mask) the collisions on (0x0314BC84(stage, n): 1 << n), 0x0314B054(stage, n) the area index;
- runs as long as a stage's cycle (FRAMES_OF), recorded as changes (a matrix only when it changes);
- a state forced (pokes: a word written into the stage object at a frame), so a form or event comes at once.
"""
import hashlib
import json
import os
import struct
import time

from . import ppcemu as PE

SEED = (0x12345678, 0x9ABCDEF0, 0x0F1E2D3C, 0x4B5A6978)
SEED0 = 0x12345678                   # (1.16) generator 0's seed (the battle's: 0x0337413C(0x105759C0, seed))
VERSION = 5                          # the track format / the fake engine's version (a new one remakes the cache)
FRAMES = 7200                        # frames recorded (2 min at 60 a second; the timeline loops the track)
# (1.16) the stages whose cycle is longer (the research's runs: every form / event of the seed within them)
FRAMES_OF = {'XEmblem': 11000, 'Kalos': 36000, 'MarioU': 36000, 'XStadium': 36000, 'Skyward': 36000,
             'XFzero': 16000, 'Pilotwings': 24000, 'MarioKart': 24000, 'Angeland': 12000, '64Jungle': 12000}
BUDGET = 900.0                       # seconds of emulation at most a stage (a slower one keeps what it made)
GO_FRAME = 1                         # (1.16) the frame the battle's GO (vtable +0x19C) comes
RNG_SEED = 0x0337413C                # (1.16) the generator's seeding (this, seed)
GO_SLOT = 0x19C
SCENE_LOW = (0x033534A4, 0x03353500)  # (1.16) the scene's own add / remove (0x03158994 / 0x031589E0 call them)
IN_SCENE, SHOWN_BITS, HAS_MTA = 0x00400000, 0x000C0000, 0x00200000
MOTION_GET, MOTION_ENDED, MOTION_SET, MOTION_LOOP_OFF, MOTION_LOOP_ON = (0x03158D78, 0x03158D94, 0x031593FC,
                                                                         0x03159458, 0x03158A2C)
MAT_CLOCKS = (0x032FFD70, 0x032FFA58, 0x032FFA64)     # the draw model's material clocks (not made)
GENERIC, GENERIC_SIZE, GENERIC_KIND = 0x02D1A660, 0x1140, 0x80   # (1.16) StageBaseCafe: a stage clone's class
LVD_HOOKS = {0x0314AF98: 'record', 0x0314B9D4: 'mask', 0x0314B054: 'area'}

KIND_NAMES = 0x1011D95C              # 128 x (name, variant)
KIND_SWITCH = 0x03163BFC
NEW = 0x03374578
RNG = 0x105759C0
MODELS = 0x10492EE8                  # the models list (0x03140FC8's singleton), its guard
MODELS_GUARD = 0x10492F18
BASE_SETUP = 0x02D1C65C
LOAD_MODELS = 0x03159BD0             # (models list, folder handle, slot): every model folder of the stage
REGISTRY = 0x102F70C0
BASE_UPDATE = 0x031415C8
SET_MATRIX = 0x03159248
IDENTITY = 0x10575910                # the identity 3 x 4 the game's code copies (a .bss global its start-up fills)
QUIET = (0x02D1FFAC,)                # the generic stage's light / colour setter (its per-frame steps 0x02D20B70,
                                     # 0x02D201D4 call it): about a thousand words a frame into render objects the
                                     # fake engine doesn't make
LIB_MATRIX = 0x032FF744              # (holder, matrix): the drawn instance's world matrix at +0x350
LIB_SET_VISIBLE, LIB_VISIBLE = 0x032FF68C, 0x032FF668
LVD_HOLDER, LVD_LOAD, LVD_RECORD = 0x03161670, 0x03161614, 0x03151184
RES = dict(lock=0x032D9A30, unlock=0x032D8E08, root=0x032D6F6C, lookup=0x032D7140, path=0x032D7220, copy=0x032D7880, data=0x032D8B9C, size=0x032D9060,
           release=(0x032D4200, 0x032D4600), ident=0x032D6F24)
FIRST_FRAME = 0x031420F0
FRAME_SLOTS = (0x2C, 0x4C, 0x34, 0x54, 0x3C)
VT = 0x111C
G_CTOR, G_SIZING, G_PASS, G_JOB, G_MGR = 0x02D47328, 0x02D48068, 0x02D4A758, 0x033264FC, 0x102F7DB4
G_MAKER_RETURNS = (0x02D4A068,)      # the ground maker 0x02D49F2C's blr: r3 its handle
M_NAME, M_PATH, M_FLAGS, M_HOLDER, M_PLAYER = 0x90, 8, 0x118, 0xDC, 0xF4
I_MATRIX = 0x350
# (1.15) the Stage Builder (StageEdit: stage kind 0x64)
SE_KIND = 0x64
SE_HOLDER = 0x102F7A74               # -> the holder of the built stage (0x0264FA78 fills it)
SE_LOAD, SE_BUILD, SE_LEDGES, SE_GROUNDS_DONE = 0x0260F20C, 0x0260EB78, 0x0260EE38, 0x02D4AB9C
SE_MODULE = (0x025F0000, 0x02652000)  # the builder's code (its static constructors run: SE_MODULE's)
CTORS = (0x102F37E4, 0x102F66F4)      # the executable's static constructor table
IDENT = (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)


def _sx(v, bits):
    return v - (1 << bits) if v & (1 << (bits - 1)) else v


class Sim:
    """one stage's class in the emulator"""

    def __init__(self, machine, doc, kind=None, log=None, block=None, fixes=False, seed=SEED0):
        self.m = m = machine
        self.doc = doc
        self.fixes = fixes               # (1.16) the generator seeded, GO, the motion stand-in, what is drawn, lvd hooks
        self.seed = seed
        self.motion = {}                 # (1.16) model -> {frame, count, loop}
        self.lvd_state = {'record': 0, 'mask': 1, 'area': 0}
        self.block = block               # (1.15) the Stage Builder's block (builder.to_block) on StageEdit
        self.log = log or (lambda s: None)
        self.models = []                 # (folder, model address, instance address)
        self.writes = {}                 # model address -> number of matrix writes
        self.resources = {}
        self.visible = {}                # drawn instance -> shown (0x032FF68C / 0x032FF668)
        self.vis_writes = {}
        self.missing = set()
        self.kind = kind if kind is not None else kind_of(m, doc.name, getattr(doc, 'form', 'melee'))
        if self.kind is None:
            raise PE.EmuError('no stage kind is named %s' % doc.name)
        self.ctor = GENERIC if self.kind == GENERIC_KIND else ctor_of(m, self.kind)
        self._engine()
        self.block_size = self.block_set = 0
        if self.kind == SE_KIND:          # (1.15) the Stage Builder's module's tables
            self.static_inits(*SE_MODULE)

    # ------------------------------------------------------------------ the fake engine
    def _engine(self):
        m = self.m
        for i, v in enumerate(SEED):
            m.setw(RNG + 0x20 + 4 * i, v)
        m.write(IDENTITY, struct.pack('>12f', *IDENT))    # the game's identity matrix (.bss, made at its start)
        m.setw(MODELS_GUARD, 1)
        cap = 512
        arr = m.alloc(4 * cap)
        m.setw(MODELS + 4, arr)
        m.setw(MODELS + 8, arr)
        m.setw(MODELS + 0xC, arr + 4 * cap)
        for n in sorted(self.doc.parts):
            self.model(n)
        m.stub(LOAD_MODELS, lambda: 0)
        if self.fixes:
            self._fixes()
        reg = m.alloc(0x400)                 # the resource registry: [slot] -> its stage resource (+0x114 its folder)
        res = m.alloc(0x200)
        for i in range(16):
            m.setw(reg + 0xC + 4 * i, res)
        m.setw(REGISTRY, reg)
        m.stub(BASE_UPDATE, lambda: 0)
        for a in QUIET:
            m.stub(a, lambda: 0)
        m.stub(SET_MATRIX, self._set_matrix_hook(SET_MATRIX))
        m.stub(LIB_MATRIX, self._lib_matrix)
        m.stub(LIB_SET_VISIBLE, self._lib_set_visible)
        m.stub(LIB_VISIBLE, lambda: self.visible.get(m.w(m.r(3) + 8), 1))
        self._grounds()
        root = m.alloc(0x40)
        m.setw(res + 0x114, root)
        m.stub(RES['root'], lambda: (m.setw(m.r(3), root), m.r(3))[1])
        m.stub(RES['lookup'], lambda: self._lookup(m.r(4), m.r(5)))
        m.stub(RES['path'], lambda: self._lookup(m.r(3), m.r(4)))
        m.stub(RES['copy'], lambda: (m.setw(m.r(3), m.w(m.r(4))), m.r(3))[1])
        m.stub(RES['ident'], lambda: (m.setw(m.r(3), m.w(m.r(4))), m.r(3))[1])
        m.stub(RES['data'], lambda: m.w(m.w(m.r(3)) + 0) if m.w(m.r(3)) else 0)
        m.stub(RES['lock'], lambda: 0)
        m.stub(RES['unlock'], lambda: 0)
        m.stub(RES['size'], lambda: m.w(m.w(m.r(3)) + 4) if m.w(m.r(3)) else 0)
        for a in RES['release']:
            m.stub(a, lambda: 0)

    def _fixes(self):
        """(1.16) the generator seeded, the scene's internals, the motion stand-in, the lvd hooks"""
        m = self.m
        m.call(RNG_SEED, RNG, self.seed)
        for a in SCENE_LOW:
            m.stub(a, lambda: None)
        counts = {}
        for n, part in self.doc.parts.items():
            c = 0
            try:
                a = part.animation()
                c = int(getattr(a, 'frames', 0) or 0) if a is not None else 0
            except Exception:       # noqa: BLE001
                c = 0
            counts[n] = c
        self._counts = counts
        for folder, md, _inst in self.models:
            part = self.doc.parts.get(folder)
            if part is not None and part.files.get('model.mta'):
                m.setw(md + M_FLAGS, m.w(md + M_FLAGS) | HAS_MTA)
        for a in MAT_CLOCKS:
            m.stub(a, lambda: None)

        def get_frame():
            m.setfpr(1, self._mrec(m.r(3))['frame'])

        def ended():
            e = self._mrec(m.r(3))
            return 1 if (not e['loop'] and e['count'] and e['frame'] >= e['count'] - 1) else 0

        def set_frame():
            self._mrec(m.r(3))['frame'] = m.fpr(1)

        def loop(v):
            def fn():
                self._mrec(m.r(3))['loop'] = v
            return fn
        m.stub(MOTION_GET, get_frame)
        m.stub(MOTION_ENDED, ended)
        m.stub(MOTION_SET, set_frame)
        m.stub(MOTION_LOOP_OFF, loop(False))
        m.stub(MOTION_LOOP_ON, loop(True))

        def lvd(uc, a, _s, _u):
            self.lvd_state[LVD_HOOKS[a]] = uc.reg_read(PE.P.UC_PPC_REG_4) & 0xFFFFFFFF
        for a in LVD_HOOKS:
            m.mu.hook_add(PE.UC_HOOK_CODE, lvd, None, a, a)

    def _mrec(self, md):
        e = self.motion.get(md)
        if e is None:
            e = self.motion[md] = {'frame': 0.0, 'count': self._counts.get(self.m.cstr(md + M_NAME, 64), 0),
                                   'loop': True}
        return e

    def _advance_motion(self):
        """(1.16) every model's frame advanced by the frame rate (the base update 0x031415C8 does it in game), looping
        on count - 1 (0x03308ED0), held at count - 1 with the loop off"""
        for _f, md, _i in self.instances():
            e = self._mrec(md)
            e['frame'] += 1.0
            c = e['count']
            if c > 1:
                if e['loop'] and e['frame'] >= c - 1:
                    e['frame'] = 0.0
                elif not e['loop'] and e['frame'] > c - 1:
                    e['frame'] = float(c - 1)

    def go(self):
        """(1.16) the battle's GO (vtable +0x19C)"""
        return self.slot(GO_SLOT)

    def _grounds(self):
        """the game's ground manager (as the battle load makes it: 0x02D47328, its sizes, 0x02D48068), its job object
        stood in for (its own paired-single maths); every ground made (0x02D49F2C's return) recorded"""
        m = self.m
        nop = m.code([0x38600000, 0x4E800020])
        vt = m.alloc(0x200)
        for o in range(0, 0x200, 4):
            m.setw(vt + o, nop)
        job = m.alloc(0x100)
        m.setw(job, vt)
        m.stub(G_JOB, lambda: job)
        mgr = m.alloc(0x208)
        m.call(G_CTOR, mgr)
        m.setw(G_MGR, mgr)
        for off, v in ((0, 1), (0xC, 10), (0x28, 40), (0x40, 50), (0x94, 4), (0x78, 10), (0x30, 0), (0x34, 0),
                       (0x38, 0)):
            m.setw(mgr + off, v)
        m.call(G_SIZING, mgr)
        self.mgr = mgr
        self.grounds = []                # handles, in the order made

        def made():
            h = m.r(3)
            if h and h not in self.grounds:
                self.grounds.append(h)
        for a in G_MAKER_RETURNS:
            m.mu.hook_add(PE.UC_HOOK_CODE, lambda uc, a_, s_, u_: made(), None, a, a)

    def ground_lines(self):
        """[[(x, y)...]] of every ground made, as placed now (empty: switched off or gone)"""
        m = self.m
        out = []
        for h in self.grounds:
            pts = []
            try:
                g = m.w(h)
                if g:
                    v, n = m.w(g + 0x3C), m.w(g + 0x34)
                    for _ in range(min(n, 4096)):
                        if not v:
                            break
                        pts.append((m.fl(v + 8), m.fl(v + 0xC)))
                        v = m.w(v + 4)
            except Exception:       # noqa: BLE001
                pts = []
            out.append(pts)
        return out

    def model(self, folder):
        """a model object for the folder (another copy when it has one), added to the models list"""
        m = self.m
        md = m.alloc(0x400)
        inst = m.alloc(0x600)
        m.write(md + M_PATH, ('model/%s' % folder).encode()[:0x7F] + b'\0')
        m.write(md + M_NAME, folder.encode()[:0x3F] + b'\0')
        m.setw(md + M_FLAGS, 0x000C0000 | (IN_SCENE if self.fixes else 0))   # shown (bits 12 / 13: 0x031597DC)
        m.setw(md + M_HOLDER + 8, inst)
        m.write(inst + I_MATRIX, struct.pack('>12f', *IDENT))
        for k in range(3):
            m.setf(md + 0xD0 + 4 * k, 1.0)
        end = m.w(MODELS + 8)
        if end + 4 <= m.w(MODELS + 0xC):
            m.setw(end, md)
            m.setw(MODELS + 8, end + 4)
        self.models.append((folder, md, inst))
        return md

    def _set_matrix_hook(self, addr):
        def fn():
            m = self.m
            md = m.r(3)
            inst = m.w(md + M_HOLDER + 8)
            if inst:
                self.writes[inst] = self.writes.get(inst, 0) + 1
                m.write(inst + I_MATRIX, m.read(m.r(4), 0x30))
            fl = m.w(md + M_FLAGS)
            if m.w(md + M_PLAYER):
                m.setw(md + M_FLAGS, fl | 0x10000)
            return None
        return fn

    def _lib_matrix(self):
        """0x032FF744(holder, matrix): the drawn instance's world matrix (3 x 4) at its +0x350"""
        m = self.m
        inst = m.w(m.r(3) + 8)
        if inst:
            m.write(inst + I_MATRIX, m.read(m.r(4), 0x30))
            self.writes[inst] = self.writes.get(inst, 0) + 1
        return None

    def _lib_set_visible(self):
        m = self.m
        inst = m.w(m.r(3) + 8)
        v = 1 if m.r(4) & 0xFF else 0
        if inst:
            if self.visible.get(inst, 1) != v:
                self.vis_writes[inst] = self.vis_writes.get(inst, 0) + 1
            self.visible[inst] = v
        return None

    def _lookup(self, out, path):
        """a resource by its path: [out] = its handle (0 when the stage has no such file)"""
        m = self.m
        path = m.cstr(path, 512)
        rel = self._rel(path)
        if rel is None:
            self.missing.add(path)
            m.setw(out, 0)
            return out
        if rel not in self.resources:
            data = self._file(rel)
            buf = m.alloc(len(data) + 0x40)
            m.write(buf, data)
            r = m.alloc(0x40)
            m.setw(r, buf)
            m.setw(r + 4, len(data))
            self.resources[rel] = r
        m.setw(out, self.resources[rel])
        return out

    def _rel(self, path):
        p = path.replace('\\', '/')
        key = '/%s/' % self.doc.name
        if key in p:
            p = p.split(key, 1)[1]
        p = p.lstrip('/')
        if self._file(p) is not None:
            return p
        for rel in self._files():
            if p and rel.endswith('/' + p.split('/')[-1]) and p.split('/')[-1]:
                return rel
        return None

    def _files(self):
        out = list(self.doc.files)
        for n, part in self.doc.parts.items():
            out += ['model/%s/%s' % (n, f) for f in part.files]
        return out

    def _file(self, rel):
        if rel in self.doc.files:
            return self.doc.files[rel]
        bits = rel.split('/')
        if len(bits) == 3 and bits[0] == 'model' and bits[1] in self.doc.parts:
            return self.doc.parts[bits[1]].files.get(bits[2])
        return None

    # ------------------------------------------------------------------ the lifecycle
    def lvd_records(self, st):
        """the stage's lvd documents as the generic set-up keeps them (0x03147410: stage +0x1D0 a vector of 0x9C-byte
        records, 0x03151184 a record's constructor, its +0 the holder (0x134 bytes, 0x03161670) whose +8 is the parsed
        document, loaded by 0x03161614(holder, &resource)); the files `*NN.lvd` in their order (one: `*.lvd`)"""
        m = self.m
        lvds = sorted(r for r in self.doc.files if r.startswith('param/') and r.lower().endswith('.lvd'))
        if not lvds:                     # (1.15) a stage made of sets (StageEdit): its common/param/StageEdit0N.lvd
            lvds = sorted(r for r in self.doc.files if r.count('/') == 2 and r.split('/')[1] == 'param' and
                          r.lower().endswith('.lvd'))
        num = [r for r in lvds if r[-6:-4].isdigit()]
        lvds = num or lvds
        recs = []
        for rel in lvds:
            out = m.alloc(8)
            self._lookup(out, m.string(rel))
            if not m.w(out):
                continue
            holder = m.alloc(0x134)
            m.call(LVD_HOLDER, holder)
            if not m.call(LVD_LOAD, holder, out):
                continue
            rec = m.alloc(0x9C)
            m.call(LVD_RECORD, rec)
            m.setw(rec, holder)
            recs.append(rec)
        if not recs:
            return 0
        vec = m.alloc(0x9C * len(recs))
        for i, r in enumerate(recs):
            m.write(vec + 0x9C * i, m.read(r, 0x9C))
        m.setw(st + 0x1D4, vec)
        m.setw(st + 0x1D8, vec + 0x9C * len(recs))
        m.setw(st + 0x1DC, vec + 0x9C * len(recs))
        return len(recs)

    def start(self):
        m = self.m
        if self.ctor == GENERIC:        # (1.16) the generic stage a clone runs (the factory 0x031648A0: 0x1140 bytes)
            st = m.alloc(GENERIC_SIZE)
            self.stage = st = m.call(GENERIC, st, 0)
        else:
            self.stage = st = m.call(self.ctor, 0, 0)
        if not st:
            raise PE.EmuError('the stage\'s constructor made nothing')
        try:
            self.lvds = self.lvd_records(st)
        except PE.EmuError:
            self.lvds = 0
        desc = m.alloc(0x100)
        m.setw(desc, self.kind)
        m.write(desc + 0x38, ('stage/%s/%s' % (getattr(self.doc, 'form', 'melee'), self.doc.name)).encode() + b'\0')
        self.desc = desc
        self.slot(0x14, desc, 0)
        for _ in range(8):
            if self.slot(0x1C, desc, 0) == 0:
                break
        if self.kind == SE_KIND and self.block is not None:
            self.builder_load()
        # the first frame (0x03165510): 0x031420F0, +0x74, +0x7C, the frame's slots, +0x94
        m.call(FIRST_FRAME, st)
        self.slot(0x74)
        self.slot(0x7C)
        if self.kind == SE_KIND and self.block is not None:
            self.builder_start()
        self.frame()
        self.slot(0x94)
        return st

    # ------------------------------------------------------------------ (1.15) the Stage Builder (StageEdit)
    def builder_load(self):
        """the block in the builder's holder ([0x102F7A74]: state 1, 'SEDB', size / set, the block at +0x440, loaded
        +0x2C40), then as the stage manager does after the set-up (0x03164908): the builder (stage vtable +0x154), its
        load (0x0260F20C) and the first build (0x0260EB78(b, 1): the grounds' and the lava's collision). Its readiness
        check (0x0260EB14 -> 0x02636FF8: start spots inside the camera range, which the stand-in engine leaves empty) is
        passed as the game sets it (+0x47B)"""
        m = self.m
        blk = bytes(self.block)
        hold = m.alloc(0x2C80 + 0x200)
        m.setw(hold, 1)
        m.write(hold + 0x40, b'SEDB')
        m.write(hold + 0x26A, bytes([self.block_size & 0xFF, self.block_set & 0xFF]))
        m.setw(hold + 0x80 + 0x1F0, len(blk))
        m.write(hold + 0x440, blk)
        m.write(hold + 0x2C40, b'\1')
        p = m.alloc(8)
        m.setw(p, hold)
        m.setw(SE_HOLDER, p)
        self.holder = hold
        self.builder = b = self.slot(0x154)
        self.block_loaded = m.call(SE_LOAD, b, hold + 0x440) if b else 0
        if b:
            m.write(b + 0x47B, b'\1')
            self.built = m.call(SE_BUILD, b, 1)
            m.call(SE_GROUNDS_DONE, self.mgr)

    def builder_start(self):
        """the match's start (0x0264AF60): the gimmicks (0x0260EB78(b, 2)) and the ledges (0x0260EE38)"""
        b = getattr(self, 'builder', 0)
        if b:
            self.m.call(SE_BUILD, b, 2)
            self.m.call(SE_LEDGES, b)

    def static_inits(self, lo, hi):
        """the executable's static constructors (its table at 0x102F37E4 .. 0x102F66F4) of the code between lo and hi
        (tables the game fills at start-up: StageEdit's moving floors' offsets 0x104FABD0 ...)"""
        m = self.m
        for a in range(CTORS[0], CTORS[1] + 4, 4):
            f = m.w(a)
            if lo <= f < hi:
                m.call(f)

    def slot(self, off, *args, f=()):
        m = self.m
        vt = m.w(self.stage + VT)
        fn = m.w(vt + off)
        if not fn or fn == 0x04AD7E30:
            return 0
        return m.call(fn, self.stage, *args, f=f)

    def frame(self):
        for off in FRAME_SLOTS:
            self.slot(off, f=(1.0,))
        self.m.call(G_PASS, self.mgr)      # the ground manager's handle pass (its update runs after the stage's)
        if self.fixes:
            self._advance_motion()

    def instances(self):
        """[(folder, model, drawn instance)] of the models list (the stage's own models, then the copies its code made:
        0x03142B48 -> 0x0315A380 makes another model of a folder, with its own drawn instance)"""
        m = self.m
        out = []
        a, end = m.w(MODELS + 4), m.w(MODELS + 8)
        if not (a and end and 0 <= end - a <= 4 * 4096):
            return out
        for p in range(a, end, 4):
            md = m.w(p)
            if not md:
                continue
            out.append((m.cstr(md + M_NAME, 64), md, m.w(md + M_HOLDER + 8)))
        return out

    def snapshot(self):
        """[(folder, 12 floats, shown)] of every model of the models list, as drawn now"""
        m = self.m
        out = []
        for folder, md, inst in self.instances():
            mat = struct.unpack('>12f', m.read(inst + I_MATRIX, 0x30)) if inst else IDENT
            out.append((folder, mat, self.shown(md, inst)))
        return out

    def shown(self, md, inst):
        """(1.16) whether the game draws the model: its instance's flag and (fixes) bits 0x000C0000 and in the scene"""
        v = self.visible.get(inst, 1) if inst else 1
        if v and self.fixes:
            fl = self.m.w(md + M_FLAGS)
            v = 1 if ((fl & SHOWN_BITS) == SHOWN_BITS and fl & IN_SCENE) else 0
        return 1 if v else 0


# ---------------------------------------------------------------------- the executable's tables
def kind_of(m, name, form='melee'):
    """the stage kind whose name is the stage's (the normal form: variant 0)"""
    want = 1 if form == 'end' else 0
    best = None
    for k in range(128):
        n = m.cstr(m.w(KIND_NAMES + 8 * k))
        v = m.w(KIND_NAMES + 8 * k + 4)
        if n == name:
            if v == want:
                return k
            if best is None:
                best = k
    return best


def ctor_of(m, kind):
    """the kind's class constructor: the switch case's allocation (0x03374578), then the call after it"""
    a = KIND_SWITCH + 4 * kind
    w = m.w(a)
    tgt = (a + _sx(w & 0x03FFFFFC, 26)) & 0xFFFFFFFF
    seen = False
    for pc in range(tgt, tgt + 4 * 40, 4):
        w = m.w(pc)
        if (w >> 26) == 18:
            t = (pc + _sx(w & 0x03FFFFFC, 26)) & 0xFFFFFFFF
            if w & 1:
                if t == NEW:
                    seen = True
                elif seen:
                    return t
            elif not seen:
                return ctor_of_at(m, t)
    return None


def ctor_of_at(m, tgt):
    seen = False
    for pc in range(tgt, tgt + 4 * 40, 4):
        w = m.w(pc)
        if (w >> 26) == 18 and w & 1:
            t = (pc + _sx(w & 0x03FFFFFC, 26)) & 0xFFFFFFFF
            if t == NEW:
                seen = True
            elif seen:
                return t
    return None


# ---------------------------------------------------------------------- the preview track
# (1.16) per stage: the stage object's words that hold its form / room / area / event (read each frame, kept as changes)
STATE_FIELDS = {
    'XEmblem': (('form', 0x11D8, 'w'),),
    'Kalos': (('room', 0x196C, 'w'), ('legendary', 0x1AD5, 'b'), ('room_state', 0x1978, 'w')),
    'MarioU': (('area', 0x1148, 'w'), ('event', 0x114C, 'w')),
    'XStadium': (('state', 0x1CD0, 'w'),),
}


class _Series:
    """values that change now and then: frames (sorted, int32) and the value from each on"""

    def __init__(self, frames=(), values=()):
        import numpy as np
        self.f = np.asarray(frames, np.int64)
        self.v = list(values)

    def at(self, frame):
        import numpy as np
        if not len(self.f):
            return None
        i = int(np.searchsorted(self.f, frame, side='right')) - 1
        return self.v[i] if i >= 0 else None

    def spans(self, test, end):
        """[(f0, f1)] where test(value) holds (f1 exclusive)"""
        out = []
        for i, f in enumerate(self.f):
            if test(self.v[i]):
                f1 = int(self.f[i + 1]) if i + 1 < len(self.f) else int(end)
                if out and out[-1][1] == int(f):
                    out[-1] = (out[-1][0], f1)
                else:
                    out.append((int(f), f1))
        return out


class _Dense:
    """(1.14's) tr.mats[f, i, c] / tr.shown[f, i] read from the changes (only the frames asked made)"""

    def __init__(self, tr, what):
        self.tr, self.what = tr, what

    def __len__(self):
        return self.tr.frames

    def __getitem__(self, ix):
        import numpy as np
        if not isinstance(ix, tuple):
            ix = (ix,)
        fr = ix[0]
        rest = ix[1:]
        frames = np.arange(self.tr.frames)[fr]
        scalar_f = np.ndim(frames) == 0
        frames = np.atleast_1d(frames)
        keys = np.arange(len(self.tr.keys))
        kx = rest[0] if rest else slice(None)
        ks = np.atleast_1d(keys[kx])
        if self.what == 'mats':
            out = np.zeros((len(frames), len(ks), 12), np.float32)
            for j, k in enumerate(ks):
                out[:, j] = self.tr._mat_series(int(k), frames)
        else:
            out = np.zeros((len(frames), len(ks)), np.uint8)
            for j, k in enumerate(ks):
                out[:, j] = self.tr._shown_series(int(k), frames)
        if np.ndim(keys[kx]) == 0:
            out = out[:, 0]
        if scalar_f:
            out = out[0]
        if self.what == 'mats' and len(rest) > 1:
            out = out[..., rest[1]]
        return out


class Track:
    """what a stage's code did to its models and grounds, a frame at a time

    keys: [(folder, copy)] the models it moved, hid or made (copy 0: the folder's own model, 1..: the copies its code
    made, in the models list's order); per key its matrices (3 x 4, row major: the world matrix the game draws it with)
    and whether it is shown, as changes (mf / mv, sf / sv: the frame of each change and the value from then on);
    `mats` / `shown` read them as 1.14's arrays [frames, keys(, 12)]; grounds: per ground made by the code, its points
    as changes (None: off); (1.16) lvd: the live lvd record ('record': camera range and blast zone, 'mask': the
    collisions on, 'area': the area index) and fields (STATE_FIELDS) as changes; status 'ok' or the reason it stopped
    (frames: the ones made before)"""

    def __init__(self, keys=(), changes=None, grounds=(), status='ok', frames=0, seconds=0.0, stage='', errors=(),
                 lvd=None, fields=None, seed=SEED0, pokes=()):
        import numpy as np
        self.keys = [tuple(k) for k in keys]
        ch = changes or {}
        n = len(self.keys)
        self.mf = ch.get('mf') or [np.zeros(1, np.int64) for _ in range(n)]
        self.mv = ch.get('mv') or [np.asarray([IDENT], np.float32) for _ in range(n)]
        self.sf = ch.get('sf') or [np.zeros(1, np.int64) for _ in range(n)]
        self.sv = ch.get('sv') or [np.ones(1, np.uint8) for _ in range(n)]
        self.grounds = list(grounds)          # [(frames, [points array or None])]
        self.status = status
        self.frames = int(frames)
        self.seconds = float(seconds)
        self.stage = stage
        self.errors = list(errors)
        self.lvd = {k: _Series(*v) if not isinstance(v, _Series) else v for k, v in (lvd or {}).items()}
        self.fields = {k: _Series(*v) if not isinstance(v, _Series) else v for k, v in (fields or {}).items()}
        self.seed = seed
        self.pokes = [tuple(p) for p in pokes]
        self.skip = []                        # (1.16) spans the playback leaves out (forms switched off in the view)
        self._degenerate()

    # ------------------------------------------------------------------ 1.14's arrays
    @property
    def mats(self):
        return _Dense(self, 'mats')

    @property
    def shown(self):
        return _Dense(self, 'shown')

    def _idx(self, arr, frames):
        import numpy as np
        return np.clip(np.searchsorted(arr, frames, side='right') - 1, 0, len(arr) - 1)

    def _mat_series(self, k, frames):
        return self.mv[k][self._idx(self.mf[k], frames)]

    def _shown_series(self, k, frames):
        import numpy as np
        i = self._idx(self.sf[k], frames)
        v = np.array(self.sv[k][i], copy=True)
        bad = self.bad[k][self._idx(self.mf[k], frames)]
        v[bad] = 0
        first = np.asarray(frames) < self.sf[k][0]
        v[first] = 0
        return v

    def _degenerate(self):
        """a matrix whose 3 x 3 part is flat (a scale of 0, or nothing written where the code copies a joint's matrix
        the stand-in engine doesn't make) is drawn hidden; `lost`: the keys that are so on every frame"""
        import numpy as np
        self.bad = []
        self.lost = set()
        for k, mv in enumerate(self.mv):
            m = np.asarray(mv, np.float64).reshape(-1, 3, 4)[:, :, :3]
            # (1.16) flat on two axes or more (a scale of 0, nothing written): hidden; flat on one only is a model the
            # code flattens on purpose (Wii Fit Studio's trainers on their screen, z 0: drawn)
            nrm = np.linalg.norm(m, axis=1) if len(m) else np.zeros((0, 3))
            bad = ((nrm < 1e-6).sum(axis=1) >= 2) | ~np.isfinite(m).all(axis=(1, 2))
            self.bad.append(bad)
            if len(bad) and bad.all() and self.frames:
                self.lost.add(self.keys[k])

    # ------------------------------------------------------------------ (1.16) the playback's frame
    @property
    def length(self):
        """the frames the playback plays (the recorded ones less the spans left out)"""
        return max(1, self.frames - sum(b - a for a, b in self.skip)) if self.frames else 0

    def real(self, frame):
        """the recorded frame a played frame shows (looped; the spans left out skipped)"""
        if not self.frames:
            return 0
        f = int(frame) % max(1, self.length)
        for a, b in self.skip:
            if f >= a:
                f += b - a
            else:
                break
        return min(f, self.frames - 1)

    def played(self, real):
        """the played frame of a recorded frame (inside a span left out: the span's end)"""
        f = int(real)
        out = f
        for a, b in self.skip:
            if f >= b:
                out -= b - a
            elif f >= a:
                out -= f - a
        return max(0, out)

    def set_skip(self, spans):
        """the spans left out of the playback, merged and sorted"""
        out = []
        for a, b in sorted((max(0, int(a)), min(self.frames, int(b))) for a, b in spans):
            if b <= a:
                continue
            if out and a <= out[-1][1]:
                out[-1] = (out[-1][0], max(out[-1][1], b))
            else:
                out.append((a, b))
        if out and sum(b - a for a, b in out) >= self.frames:
            out = []                      # (never everything)
        self.skip = out

    # ------------------------------------------------------------------ what the editor reads
    def parts(self):
        """{folder: [copy indices]} (a folder whose every model the track lost is left out)"""
        out = {}
        for f, c in self.keys:
            out.setdefault(f, []).append(c)
        return {f: cs for f, cs in out.items() if not all((f, c) in self.lost for c in cs)}

    def key_shown(self, k, real):
        return int(self._shown_series(k, [real])[0])

    def at(self, folder, frame, played=True):
        """[4 x 4 matrix or None (hidden)] of the folder's models at the (played) frame"""
        import numpy as np
        if not self.frames:
            return None
        f = self.real(frame) if played else int(frame) % self.frames
        out = []
        for i, (fo, _c) in enumerate(self.keys):
            if fo != folder:
                continue
            if not self.key_shown(i, f):
                out.append(None)
                continue
            m = np.eye(4)
            m[:3, :4] = np.asarray(self._mat_series(i, [f])[0], dtype=np.float64).reshape(3, 4)
            out.append(m)
        return out

    def ground_at(self, frame, played=True):
        """[[(x, y)...]] of the code's grounds at the frame ([] when off)"""
        import numpy as np
        if not self.frames:
            return []
        f = self.real(frame) if played else int(frame) % self.frames
        out = []
        for gf, gv in self.grounds:
            i = int(np.searchsorted(gf, f, side='right')) - 1
            p = gv[i] if i >= 0 else None
            out.append([] if p is None else [(float(x), float(y)) for x, y in p])
        return out

    def lvd_at(self, frame, played=True):
        """(1.16) {'record', 'mask', 'area'} live at the frame (None: not switched by the code)"""
        f = self.real(frame) if played else int(frame)
        return {k: s.at(f) for k, s in self.lvd.items()}

    def field_at(self, name, frame, played=True):
        s = self.fields.get(name)
        return None if s is None else s.at(self.real(frame) if played else int(frame))

    def shown_spans(self, folder):
        """(1.16) [(f0, f1)] (recorded frames) where a model of the folder is shown"""
        import numpy as np
        out = []
        for i, (fo, _c) in enumerate(self.keys):
            if fo != folder or not self.frames:
                continue
            fr = np.unique(np.concatenate([self.sf[i], self.mf[i], [0]]))
            fr = fr[fr < self.frames]
            vals = self._shown_series(i, fr)
            for j, f in enumerate(fr):
                if vals[j]:
                    f1 = int(fr[j + 1]) if j + 1 < len(fr) else self.frames
                    out.append((int(f), f1))
        return merge_spans(out)

    def moved(self, folder):
        """whether a model of the folder leaves its rest place or is hidden at some frame"""
        import numpy as np
        for i, (fo, _c) in enumerate(self.keys):
            if fo == folder and self.frames:
                if not self._shown_series(i, np.arange(self.frames)).all():
                    return True
                d = self.mv[i] - np.asarray(IDENT, np.float32)
                if np.abs(d).max() > 1e-4:
                    return True
        return False

    # ------------------------------------------------------------------ the cache file
    def save(self, path):
        import numpy as np
        meta = dict(keys=self.keys, status=self.status, frames=self.frames, seconds=self.seconds, stage=self.stage,
                    errors=self.errors, version=VERSION, seed=self.seed, grounds=len(self.grounds),
                    pokes=self.pokes, lvd=sorted(self.lvd), fields=sorted(self.fields))
        arrs = {'meta': np.frombuffer(json.dumps(meta).encode(), np.uint8)}

        def cat(name, lst, dt):
            arrs[name + '_n'] = np.asarray([len(x) for x in lst], np.int64)
            arrs[name] = np.concatenate([np.asarray(x, dt) for x in lst]) if lst else np.zeros(0, dt)
        cat('mf', self.mf, np.int64)
        cat('sf', self.sf, np.int64)
        cat('sv', self.sv, np.uint8)
        arrs['mv_n'] = np.asarray([len(x) for x in self.mv], np.int64)
        arrs['mv'] = np.concatenate([np.asarray(x, np.float32).reshape(-1, 12) for x in self.mv]) if self.mv else \
            np.zeros((0, 12), np.float32)
        for i, (gf, gv) in enumerate(self.grounds):
            arrs['g%d_f' % i] = np.asarray(gf, np.int64)
            arrs['g%d_n' % i] = np.asarray([-1 if p is None else len(p) for p in gv], np.int64)
            pts = [np.asarray(p, np.float32).reshape(-1, 2) for p in gv if p is not None]
            arrs['g%d_p' % i] = np.concatenate(pts) if pts else np.zeros((0, 2), np.float32)
        for k, s in self.lvd.items():
            arrs['lvd_%s_f' % k], arrs['lvd_%s_v' % k] = s.f, np.asarray(s.v, np.int64)
        for k, s in self.fields.items():
            arrs['fld_%s_f' % k], arrs['fld_%s_v' % k] = s.f, np.asarray(s.v, np.float64)
        tmp = '%s.%d.tmp' % (path, os.getpid())
        with open(tmp, 'wb') as fh:
            np.savez_compressed(fh, **arrs)
        os.replace(tmp, path)

    @classmethod
    def load(cls, path):
        import numpy as np
        z = np.load(path)
        meta = json.loads(bytes(z['meta']).decode())
        if meta.get('version') != VERSION:
            raise ValueError('an older track')

        def split(name, shape=None):
            n = z[name + '_n']
            a = z[name]
            out, o = [], 0
            for k in n:
                out.append(a[o:o + int(k)])
                o += int(k)
            return out
        ch = {'mf': split('mf'), 'sf': split('sf'), 'sv': split('sv'), 'mv': split('mv')}
        grounds = []
        for i in range(meta.get('grounds', 0)):
            gf, gn, gp = z['g%d_f' % i], z['g%d_n' % i], z['g%d_p' % i]
            gv, o = [], 0
            for k in gn:
                if k < 0:
                    gv.append(None)
                else:
                    gv.append(gp[o:o + int(k)])
                    o += int(k)
            grounds.append((gf, gv))
        lvd = {k: (z['lvd_%s_f' % k], [int(v) for v in z['lvd_%s_v' % k]]) for k in meta.get('lvd', [])}
        fields = {k: (z['fld_%s_f' % k], [v.item() for v in z['fld_%s_v' % k]]) for k in meta.get('fields', [])}
        return cls(meta['keys'], ch, grounds, meta['status'], meta['frames'], meta['seconds'], meta.get('stage', ''),
                   meta.get('errors', []), lvd, fields, meta.get('seed', SEED0), meta.get('pokes', []))


def merge_spans(spans):
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def frames_for(doc):
    """(1.16) the frames recorded for the stage (its cycle: FRAMES_OF, else FRAMES)"""
    return FRAMES_OF.get(getattr(doc, 'name', ''), FRAMES)


class _Recorder:
    """(1.16) the changes of every model, ground, lvd record and state field, frame by frame"""

    def __init__(self, sim):
        import numpy as np
        self.sim, self.m = sim, sim.m
        self.np = np
        self.keys, self.index = [], {}
        self.mf, self.mv, self.sf, self.sv = [], [], [], []
        self.last_m, self.last_s = [], []
        self.gr = {}                      # ground handle -> [frames, values, last signature]
        self.lvd = {}
        self.fields = {}
        self.field_defs = STATE_FIELDS.get(sim.doc.name, ()) if sim.fixes else ()

    def frame(self, f):
        m = self.m
        seen = {}
        for folder, md, inst in self.sim.instances():
            k = (folder, seen.get(folder, 0))
            seen[folder] = k[1] + 1
            i = self.index.get(k)
            raw = m.read(inst + I_MATRIX, 0x30) if inst else None
            sh = self.sim.shown(md, inst)
            if i is None:
                i = self.index[k] = len(self.keys)
                self.keys.append(k)
                self.mf.append([f])
                self.mv.append([struct.unpack('>12f', raw) if raw else IDENT])
                self.sf.append([f])
                self.sv.append([sh])
                self.last_m.append(raw)
                self.last_s.append(sh)
                continue
            if raw != self.last_m[i]:
                self.mf[i].append(f)
                self.mv[i].append(struct.unpack('>12f', raw) if raw else IDENT)
                self.last_m[i] = raw
            if sh != self.last_s[i]:
                self.sf[i].append(f)
                self.sv[i].append(sh)
                self.last_s[i] = sh
        self._grounds(f)
        if self.sim.fixes:
            for k, v in self.sim.lvd_state.items():
                s = self.lvd.setdefault(k, [[], []])
                if not s[1] or s[1][-1] != v:
                    s[0].append(f)
                    s[1].append(v)
            st = self.sim.stage
            for name, off, kind in self.field_defs:
                v = m.b(st + off) if kind == 'b' else m.w(st + off) if kind == 'w' else m.fl(st + off)
                s = self.fields.setdefault(name, [[], []])
                if not s[1] or s[1][-1] != v:
                    s[0].append(f)
                    s[1].append(v)

    def _grounds(self, f):
        """each ground's points, read again when its signature (its first point, its count) changed, and every 30
        frames"""
        m = self.m
        for h in self.sim.grounds:
            e = self.gr.get(h)
            try:
                g = m.w(h)
                sig = (m.w(g + 0x34), m.w(g + 0x3C)) if g else (0, 0)
                if sig[1]:
                    sig = sig + (m.w(sig[1] + 8), m.w(sig[1] + 0xC))
            except Exception:       # noqa: BLE001
                g, sig = 0, (0, 0)
            if e is not None and e[2] == sig and f % 30:
                continue
            pts = None
            if g:
                pts = []
                v, n = m.w(g + 0x3C), m.w(g + 0x34)
                for _ in range(min(n, 4096)):
                    if not v:
                        break
                    pts.append((m.fl(v + 8), m.fl(v + 0xC)))
                    v = m.w(v + 4)
                pts = pts or None
            if e is None:
                self.gr[h] = [[f], [pts], sig]
                continue
            e[2] = sig
            last = e[1][-1]
            if (last is None) != (pts is None) or (pts is not None and pts != last):
                e[0].append(f)
                e[1].append(pts)

    def track(self, n, status, seconds, doc, pokes):
        np = self.np
        ident = np.asarray(IDENT, np.float32)
        keep = []
        for i, k in enumerate(self.keys):
            mv = np.asarray(self.mv[i], np.float32)
            moved = np.abs(mv - ident).max() > 1e-4 if len(mv) else False
            hid = (not all(self.sv[i])) or self.sf[i][0] > 0
            if (moved or hid or k[1] > 0) and np.isfinite(mv).all():
                keep.append(i)
        ch = {'mf': [np.asarray(self.mf[i], np.int64) for i in keep],
              'mv': [np.asarray(self.mv[i], np.float32).reshape(-1, 12) for i in keep],
              'sf': [np.asarray(self.sf[i], np.int64) for i in keep],
              'sv': [np.asarray(self.sv[i], np.uint8) for i in keep]}
        grounds = []
        for h in self.sim.grounds:
            e = self.gr.get(h)
            if e is None or all(p is None for p in e[1]):
                continue
            gf = [0] + list(e[0]) if e[0][0] > 0 else list(e[0])
            gv = [None] + list(e[1]) if e[0][0] > 0 else list(e[1])
            grounds.append((np.asarray(gf, np.int64), [None if p is None else np.asarray(p, np.float32) for p in gv]))
        lvd = {k: (np.asarray(v[0], np.int64), v[1]) for k, v in self.lvd.items()}
        fields = {k: (np.asarray(v[0], np.int64), v[1]) for k, v in self.fields.items()}
        return Track([self.keys[i] for i in keep], ch, grounds, status, n, seconds, doc.name, (), lvd, fields,
                     self.sim.seed, pokes)


def record(doc, rpx_path=None, frames=None, budget=BUDGET, progress=None, machine=None, pokes=(), seed=SEED0,
           go=GO_FRAME, words=None):
    """the stage's code run for `frames` frames (None: frames_for): its Track (status says where it stopped).
    progress(done, total) is called every 60 frames; returning False stops (the track keeps what was made). (1.16)
    pokes [(frame, offset, word)]: a word written into the stage object before that frame's update (a state forced);
    words {address: word}: the executable's words changed before the stage is made (a patch tried)"""
    t0 = time.time()
    frames = int(frames or frames_for(doc))
    m = machine or PE.Machine(rpx_path)
    for a, v in (words or {}).items():
        m.setw(a, v)
    try:
        sim = Sim(m, doc, fixes=True, seed=seed)
    except PE.EmuError as e:
        return Track(status=str(e), stage=doc.name)
    if sim.ctor is None:
        return Track(status='the stage\'s kind has no class of its own (the game\'s generic stage draws it as its files '
                            'say)', stage=doc.name)
    status = 'ok'
    rec = _Recorder(sim)
    by = {}
    for f, off, v in pokes:
        by.setdefault(int(f), []).append((int(off), int(v) & 0xFFFFFFFF))
    n = 0
    try:
        sim.start()
        rec.frame(0)
        n = 1
        for f in range(1, frames):
            for off, v in by.get(f, ()):
                m.setw(sim.stage + off, v)
            if f == go:
                sim.go()
            sim.frame()
            rec.frame(f)
            n = f + 1
            if f % 60 == 0:
                if progress is not None and progress(f, frames) is False:
                    status = 'stopped at frame %d' % f
                    break
                if time.time() - t0 > budget:
                    status = 'stopped at frame %d (the time allowed)' % f
                    break
    except Exception as e:          # noqa: BLE001
        status = 'the emulation stopped at frame %d: %s' % (n, e)
    tr = rec.track(n, status, time.time() - t0, doc, [tuple(p) for p in pokes])
    tr.errors = sorted(sim.missing)[:20]
    return tr


# ---------------------------------------------------------------------- the cache
def files_key(doc, rpx_path, frames=None, pokes=(), seed=SEED0, words=None):
    """the cache key: the fake engine's version, the frames, the seed, the forced state, the executable's and the stage
    files' hashes"""
    h = hashlib.sha1()
    h.update(('v%d seed %r frames %d' % (VERSION, SEED, int(frames or frames_for(doc)))).encode())
    if seed != SEED0 or pokes or words:
        h.update(('seed0 %d pokes %r words %r' % (seed, sorted(tuple(p) for p in pokes),
                                                  sorted((words or {}).items()))).encode())
    if doc.name == 'StageEdit':              # (1.15) its lvd under common/param, its module's tables
        h.update(b'stage builder 1')
    with open(rpx_path, 'rb') as fh:
        h.update(hashlib.sha1(fh.read()).digest())
    for rel in sorted(doc.files):
        h.update(rel.encode() + b'\0' + hashlib.sha1(doc.files[rel]).digest())
    for n in sorted(doc.parts):
        for f, b in sorted(doc.parts[n].files.items()):
            h.update(('model/%s/%s' % (n, f)).encode() + b'\0' + hashlib.sha1(b).digest())
        for f, b in sorted(doc.parts[n].anims.items()):          # (1.16) the motion stand-in reads the counts
            h.update(('animation/%s/%s' % (n, f)).encode() + b'\0' + hashlib.sha1(b).digest())
    return h.hexdigest()[:20]


def cache_dir():
    from . import settings as SE
    base = os.path.dirname(SE.path())
    d = os.path.join(base, '.sm4sheasystageeditor_tracks')
    os.makedirs(d, exist_ok=True)
    return d


def cache_path(doc, rpx_path, folder=None, frames=None, pokes=(), seed=SEED0, words=None):
    return os.path.join(folder or cache_dir(), '%s_%s_%s.npz' % (getattr(doc, 'form', 'melee'), doc.name,
                                                                files_key(doc, rpx_path, frames, pokes, seed, words)))


def cached(doc, rpx_path, folder=None, frames=None, pokes=(), seed=SEED0, words=None):
    """the stage's track from the cache, or None"""
    try:
        p = cache_path(doc, rpx_path, folder, frames, pokes, seed, words)
        if os.path.exists(p):
            return Track.load(p)
    except Exception:               # noqa: BLE001
        return None
    return None


def make(doc, rpx_path, folder=None, progress=None, frames=None, pokes=(), seed=SEED0, words=None):
    """the stage's track: from the cache, or recorded and cached"""
    tr = cached(doc, rpx_path, folder, frames, pokes, seed, words)
    if tr is not None:
        return tr
    tr = record(doc, rpx_path, frames=frames, progress=progress, pokes=pokes, seed=seed, words=words)
    if tr.status.startswith('stopped at frame') and 'time allowed' not in tr.status:
        return tr                    # cancelled: not kept
    try:
        tr.save(cache_path(doc, rpx_path, folder, frames, pokes, seed, words))
    except Exception:               # noqa: BLE001
        pass
    return tr


def available():
    return PE.HAVE


# ---------------------------------------------------------------------- (1.15) the Stage Builder's own code
def builder_run(doc, rpx_path=None, block=b'', frames=1, size=0, sset=0, machine=None):
    """StageEdit (doc: the user's other/StageEdit folder) run with a built stage's block (builder.to_block): its set-up,
    the block loaded and built, the match's start, `frames` frames. The Sim (sim.builder_grounds(), sim.snapshot())"""
    m = machine or PE.Machine(rpx_path)
    sim = Sim(m, doc, kind=SE_KIND, block=block)
    sim.block_size, sim.block_set = size, sset
    sim.start()
    for _ in range(max(0, frames - 1)):
        sim.frame()
    return sim


def _builder_grounds(self):
    """[(points, line attributes)] of every ground the ground manager has now (the builder's static ones too)"""
    m = self.m
    mgr = self.mgr
    out = []
    base, n = m.w(mgr + 0x14), m.w(mgr + 0xC)
    for i in range(n):
        g = base + 0x88 * i
        nv, nl = m.w(g + 0x34), m.w(g + 0x38)
        if not nv or nv > 4096:
            continue
        v, pts = m.w(g + 0x3C), []
        for _ in range(nv):
            if not v:
                break
            pts.append((round(m.fl(v + 8), 3), round(m.fl(v + 0xC), 3)))
            v = m.w(v + 4)
        ln, attrs = m.w(g + 0x40), []
        for _ in range(nl):
            if not ln:
                break
            attrs.append(m.w(ln + 0x5C))
            ln = m.w(ln + 4)
        out.append((pts, attrs))
    return out


def _builder_ledges(self):
    """the builder's ledge places (its document +0x510: 0x18 bytes, ground id, x, y, side, line, made)"""
    m = self.m
    b = getattr(self, 'builder', 0)
    if not b:
        return []
    d = m.w(b + 0x63C)
    a, e = m.w(d + 0x510), m.w(d + 0x514)
    out = []
    if a and a < e and e - a < 0x18 * 4096:
        for q in range(a, e, 0x18):
            out.append((m.w(q), round(m.fl(q + 4), 3), round(m.fl(q + 8), 3), round(m.fl(q + 0xC), 3), m.w(q + 0x10),
                        m.w(q + 0x14)))
    return out


Sim.builder_grounds = _builder_grounds
Sim.builder_ledges = _builder_ledges
