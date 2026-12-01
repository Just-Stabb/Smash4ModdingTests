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
"""
import hashlib
import json
import os
import struct
import time

from . import ppcemu as PE

SEED = (0x12345678, 0x9ABCDEF0, 0x0F1E2D3C, 0x4B5A6978)
VERSION = 4                          # the track format / the fake engine's version (a new one remakes the cache)
FRAMES = 3600                        # frames recorded (60 s at 60 a second; the timeline loops the track)
BUDGET = 240.0                       # seconds of emulation at most a stage (a slower one keeps what it made)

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

    def __init__(self, machine, doc, kind=None, log=None, block=None):
        self.m = m = machine
        self.doc = doc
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
        self.ctor = ctor_of(m, self.kind)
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
        m.setw(md + M_FLAGS, 0x000C0000)             # shown (bits 12 / 13: 0x031597DC)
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
            out.append((folder, mat, self.visible.get(inst, 1)))
        return out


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
class Track:
    """what a stage's code did to its models and grounds, a frame at a time

    keys: [(folder, copy)] the models it moved, hid or made (copy 0: the folder's own model, 1..: the copies its code
    made, in the models list's order); mats: float32 [frames, keys, 12] (3 x 4, row major: the world matrix the game
    draws the model with); shown: uint8 [frames, keys]; grounds: [float32 [frames, points, 2]] the collision its code
    made (nan: off); status 'ok' or the reason it stopped (frames: the ones made before)"""

    def __init__(self, keys=(), mats=None, shown=None, grounds=(), status='ok', frames=0, seconds=0.0, stage='',
                 errors=()):
        import numpy as np
        self.keys = [tuple(k) for k in keys]
        self.mats = mats if mats is not None else np.zeros((0, len(self.keys), 12), np.float32)
        self.shown = shown if shown is not None else np.zeros((0, len(self.keys)), np.uint8)
        self.grounds = list(grounds)
        self.status = status
        self.frames = int(frames)
        self.seconds = float(seconds)
        self.stage = stage
        self.errors = list(errors)
        self._degenerate()

    def _degenerate(self):
        """a frame whose matrix is degenerate (its 3 x 3 part flat: a scale of 0, or nothing written where the code
        copies a joint's matrix the stand-in engine doesn't make) is drawn hidden; `lost`: the keys that are so on every
        frame (placed from something the stand-in doesn't make: left to 1.13's rule, hidden as code-placed)"""
        import numpy as np
        n = min(self.frames, len(self.mats))
        self.lost = set()
        if not n or not self.keys:
            return
        m = np.asarray(self.mats[:n], dtype=np.float64).reshape(n, len(self.keys), 3, 4)[:, :, :, :3]
        det = np.abs(np.linalg.det(m))
        bad = ~(det > 1e-9) | ~np.isfinite(det)
        if bad.any():
            sh = np.array(self.shown[:n], copy=True)
            sh[bad] = 0
            self.shown = np.concatenate([sh, self.shown[n:]]) if len(self.shown) > n else sh
        self.lost = {self.keys[i] for i in range(len(self.keys)) if bad[:, i].all()}

    def parts(self):
        """{folder: [copy indices]} (a folder whose every model the track lost is left out)"""
        out = {}
        for f, c in self.keys:
            out.setdefault(f, []).append(c)
        lost = getattr(self, 'lost', set())
        return {f: cs for f, cs in out.items() if not all((f, c) in lost for c in cs)}

    def at(self, folder, frame):
        """[4 x 4 matrix or None (hidden)] of the folder's models at the frame (looped over the track)"""
        import numpy as np
        if not self.frames:
            return None
        f = int(frame) % self.frames
        out = []
        for i, (fo, _c) in enumerate(self.keys):
            if fo != folder:
                continue
            if not self.shown[f, i]:
                out.append(None)
                continue
            m = np.eye(4)
            m[:3, :4] = np.asarray(self.mats[f, i], dtype=np.float64).reshape(3, 4)
            out.append(m)
        return out

    def ground_at(self, frame):
        """[[(x, y)...]] of the code's grounds at the frame ([] when off)"""
        import numpy as np
        if not self.frames:
            return []
        f = int(frame) % self.frames
        out = []
        for g in self.grounds:
            p = g[f]
            out.append([] if not np.isfinite(p).all() else [(float(x), float(y)) for x, y in p])
        return out

    def moved(self, folder):
        """whether a model of the folder leaves its rest place or is hidden at some frame"""
        import numpy as np
        for i, (fo, _c) in enumerate(self.keys):
            if fo == folder and self.frames:
                if not self.shown[:self.frames, i].all():
                    return True
                d = self.mats[:self.frames, i] - np.asarray(IDENT, np.float32)
                if np.abs(d).max() > 1e-4:
                    return True
        return False

    # ------------------------------------------------------------------ the cache file
    def save(self, path):
        import numpy as np
        meta = dict(keys=self.keys, status=self.status, frames=self.frames, seconds=self.seconds, stage=self.stage,
                    errors=self.errors, version=VERSION, seed=list(SEED), grounds=len(self.grounds))
        arrs = {'mats': self.mats, 'shown': self.shown, 'meta': np.frombuffer(json.dumps(meta).encode(), np.uint8)}
        for i, g in enumerate(self.grounds):
            arrs['g%d' % i] = g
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
        return cls(meta['keys'], z['mats'], z['shown'], [z['g%d' % i] for i in range(meta.get('grounds', 0))],
                   meta['status'], meta['frames'], meta['seconds'], meta.get('stage', ''), meta.get('errors', []))


def record(doc, rpx_path=None, frames=FRAMES, budget=BUDGET, progress=None, machine=None):
    """the stage's code run for `frames` frames: its Track (status says where it stopped). progress(done, total) is
    called every 60 frames; returning False stops (the track keeps what was made)"""
    import numpy as np
    t0 = time.time()
    m = machine or PE.Machine(rpx_path)
    try:
        sim = Sim(m, doc)
    except PE.EmuError as e:
        return Track(status=str(e), stage=doc.name)
    if sim.ctor is None:
        return Track(status='the stage\'s kind has no class of its own (the game\'s generic stage draws it as its files '
                            'say)', stage=doc.name)
    status = 'ok'
    snaps, grounds = [], []
    try:
        sim.start()
        snaps.append(sim.snapshot())
        grounds.append(sim.ground_lines())
        for f in range(1, frames):
            sim.frame()
            snaps.append(sim.snapshot())
            grounds.append(sim.ground_lines())
            if f % 60 == 0:
                if progress is not None and progress(f, frames) is False:
                    status = 'stopped at frame %d' % f
                    break
                if time.time() - t0 > budget:
                    status = 'stopped at frame %d (the time allowed)' % f
                    break
    except Exception as e:          # noqa: BLE001
        status = 'the emulation stopped at frame %d: %s' % (len(snaps), e)
    n = len(snaps)
    # the models by (folder, copy): the copy is its place among the folder's models in the models list
    keys = []
    for snap in snaps:
        seen = {}
        for folder, _mat, _v in snap:
            k = (folder, seen.get(folder, 0))
            seen[folder] = k[1] + 1
            if k not in keys:
                keys.append(k)
    index = {k: i for i, k in enumerate(keys)}
    mats = np.tile(np.asarray(IDENT, np.float32), (n, len(keys), 1))
    shown = np.zeros((n, len(keys)), np.uint8)
    for f, snap in enumerate(snaps):
        seen = {}
        for folder, mat, v in snap:
            k = (folder, seen.get(folder, 0))
            seen[folder] = k[1] + 1
            i = index[k]
            mats[f, i] = mat
            shown[f, i] = 1 if v else 0
    keep = []
    ident = np.asarray(IDENT, np.float32)
    for i, k in enumerate(keys):
        moved = (np.abs(mats[:, i] - ident).max() > 1e-4) if n else False
        hid = (not shown[:, i].all()) if n else False
        if moved or hid or k[1] > 0:
            if np.isfinite(mats[:, i]).all():
                keep.append(i)
    gl = []
    if grounds:
        k = max(len(g) for g in grounds)
        for gi in range(k):
            npt = max((len(g[gi]) for g in grounds if gi < len(g)), default=0)
            if not npt:
                continue
            arr = np.full((n, npt, 2), np.nan, np.float32)
            for f, g in enumerate(grounds):
                if gi < len(g) and len(g[gi]) == npt:
                    arr[f] = g[gi]
            gl.append(arr)
    tr = Track([keys[i] for i in keep], mats[:, keep], shown[:, keep], gl, status, n, time.time() - t0, doc.name)
    tr.errors = sorted(sim.missing)[:20]
    return tr


# ---------------------------------------------------------------------- the cache
def files_key(doc, rpx_path, frames=FRAMES):
    """the cache key: the fake engine's version, the frames, the executable's and the stage files' hashes"""
    h = hashlib.sha1()
    h.update(('v%d seed %r frames %d' % (VERSION, SEED, frames)).encode())
    if doc.name == 'StageEdit':              # (1.15) its lvd under common/param, its module's tables
        h.update(b'stage builder 1')
    with open(rpx_path, 'rb') as fh:
        h.update(hashlib.sha1(fh.read()).digest())
    for rel in sorted(doc.files):
        h.update(rel.encode() + b'\0' + hashlib.sha1(doc.files[rel]).digest())
    for n in sorted(doc.parts):
        for f, b in sorted(doc.parts[n].files.items()):
            h.update(('model/%s/%s' % (n, f)).encode() + b'\0' + hashlib.sha1(b).digest())
    return h.hexdigest()[:20]


def cache_dir():
    from . import settings as SE
    base = os.path.dirname(SE.path())
    d = os.path.join(base, '.sm4sheasystageeditor_tracks')
    os.makedirs(d, exist_ok=True)
    return d


def cache_path(doc, rpx_path, folder=None, frames=FRAMES):
    return os.path.join(folder or cache_dir(), '%s_%s_%s.npz' % (getattr(doc, 'form', 'melee'), doc.name,
                                                                files_key(doc, rpx_path, frames)))


def cached(doc, rpx_path, folder=None, frames=FRAMES):
    """the stage's track from the cache, or None"""
    try:
        p = cache_path(doc, rpx_path, folder, frames)
        if os.path.exists(p):
            return Track.load(p)
    except Exception:               # noqa: BLE001
        return None
    return None


def make(doc, rpx_path, folder=None, progress=None, frames=FRAMES):
    """the stage's track: from the cache, or recorded and cached"""
    tr = cached(doc, rpx_path, folder, frames)
    if tr is not None:
        return tr
    tr = record(doc, rpx_path, frames=frames, progress=progress)
    if tr.status.startswith('stopped at frame') and 'time allowed' not in tr.status:
        return tr                    # cancelled: not kept
    try:
        tr.save(cache_path(doc, rpx_path, folder, frames))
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
