"""A stage folder (stage/melee/<Name>/ or stage/end/<Name>/) as the editor holds it.

Every file is kept as its bytes: a file the editor doesn't change is written back byte for byte. The model folders
(model/<part>/: model.nud, model.nut, model.vbn, model.xmb, model.mta) are Parts, with their animation folders
(animation/<part>/*.omo). The collision file (param/<Name>00.lvd or *_00.lvd) is read with vendor/lvd.py (which keeps
the sections it doesn't read as bytes, and rewrites an unchanged file byte for byte).

The undo history keeps snapshots: the lvd (deep copy) and each part's files (bytes are shared, never changed in place).
"""
import copy
import os
import re

from . import _paths  # noqa: F401
from . import formats as FM
from . import gimmicks as GM
import lvd as L  # noqa: E402
import xmb as XMB  # noqa: E402

MODEL_FILES = ('model.nud', 'model.nut', 'model.vbn', 'model.xmb', 'model.mta')
FIRST_NEW_TEXTURE = 0x2000F000          # new texture ids (the game's stage textures are 0x2000xxxx below it)

# model.xmb draw ranges as the game's stages use them (Battlefield: the ring 0, the mid objects 1, the backdrops and
# the sky dome 2 (to ~85000 units), the clouds / grass 4 (within ~27000 units), the moon 5)
DRAW_RANGES = {0: 'stage', 1: 'near background', 2: 'far background', 3: 'far background (3)',
               4: 'background (4)', 5: 'sky object (5)'}
LAYERS = [  # (label, lightset, draw_range, drawing_order) presets for new parts
    ('Stage (where the fighters are)', None, 0, 15),
    ('Near background', None, 1, 12),
    ('Far background', 13, 2, 2),
    ('Sky / farthest layer', 14, 2, 0),
]


class StageError(Exception):
    pass


class Part:
    """a model folder: its files {name: bytes}, its animation folder's files {name: bytes}"""

    def __init__(self, name, files, anims=None, origin='stage', note=''):
        self.name = name
        self.files = dict(files)
        self.anims = dict(anims or {})
        self.origin = origin            # 'stage' (the stage's own), 'imported', 'copied from X'
        self.note = note
        self.keys = None                # (1.5) its keyframe animation (keyframes.py, plain JSON), or None
        self.stage_pose = None          # (1.10) where its stage's code puts it (placement.apply): matrix, .omo
        self.clipset = None             # (1.13) its clips (an animated import, a folder's several .omo): animimport.py
        self.layer_set = False          # (1.13) its layer set in the editor (Properties > Drawing): drawn as set
        self.root = ''                  # (1.13) a set's part (other/StageEdit): its folder, 's01/', 'common/'

    def state(self):
        import copy as _copy
        return (self.name, dict(self.files), dict(self.anims), self.origin, self.note, _copy.deepcopy(self.keys),
                _clip_copy(self.clipset), self.layer_set, self.root)

    @classmethod
    def from_state(cls, st):
        import copy as _copy
        p = cls(st[0], st[1], st[2], st[3], st[4])
        p.keys = _copy.deepcopy(st[5]) if len(st) > 5 else None
        p.clipset = _clip_copy(st[6]) if len(st) > 6 else None
        p.layer_set = bool(st[7]) if len(st) > 7 else False
        p.root = st[8] if len(st) > 8 else ''
        return p

    @property
    def keyed(self):
        """(1.5) animated with the editor's keys"""
        return self.keys is not None

    # ---- the folder's settings
    def xmb(self):
        d = self.files.get('model.xmb')
        if not d:
            return {}
        try:
            return {n: p for n, p in XMB.parse(d)}
        except Exception:
            return {}

    def xmb_value(self, entry, key='number', default=None):
        v = self.xmb().get(entry, {}).get(key)
        try:
            return int(v)
        except (TypeError, ValueError):
            return default

    @property
    def draw_range(self):
        return self.xmb_value('draw_range', default=0)

    @property
    def lightset(self):
        return self.xmb_value('lightset', default=0)

    @property
    def drawing_order(self):
        return self.xmb_value('drawing_order', default=0)

    @property
    def shadow_caster(self):
        return self.xmb_value('shadow', 'caster', 0)

    def set_xmb(self, changes):
        """changes {entry: {key: value}}"""
        d = self.files.get('model.xmb')
        if not d:
            raise StageError('%s has no model.xmb' % self.name)
        self.files['model.xmb'] = XMB.edit(d, {e: {k: str(v) for k, v in kv.items()} for e, kv in changes.items()})

    @property
    def layer(self):
        return DRAW_RANGES.get(self.draw_range, 'draw range %d' % self.draw_range)

    @property
    def is_background(self):
        return self.draw_range >= 2

    @property
    def dynamic(self):
        return self.name.startswith('dyr_')

    def bones(self):
        d = self.files.get('model.vbn')
        return FM.vbn_read(d) if d else []

    def animation(self):
        """the folder's .omo (an Omo), or None ((1.10) none of its own: the shared one its stage's code plays on it)"""
        import omo
        if not any(n.lower().endswith('.omo') for n in self.anims) and (self.stage_pose or {}).get('omo'):
            try:
                return omo.Omo(self.stage_pose['omo'])
            except Exception:
                return None
        # (1.13) the one the game's generic stage plays: motion 0 of the folder's set, the smallest key (its name's
        # CRC-32: animimport.game_choice). 1.12 preferred the one named after the folder
        from .animimport import game_choice
        n = game_choice([n for n in self.anims if n.lower().endswith('.omo')])
        if n is None:
            return None
        try:
            return omo.Omo(self.anims[n])
        except Exception:
            return None

    def texture_ids(self):
        d = self.files.get('model.nut')
        return FM.nut_ids(d) if d else []


def _clip_copy(cs):
    """(1.13) a copy of a part's clips (their .omo bytes shared: never changed in place)"""
    if cs is None:
        return None
    out = {k: (dict(v) if isinstance(v, dict) else v) for k, v in cs.items() if k != 'clips'}
    out['clips'] = {n: dict(c) for n, c in cs['clips'].items()}
    return out


class StageDoc:
    def __init__(self):
        self.folder = None               # where it was read from
        self.name = ''                   # the stage's name in its file names (BattleField_f, a clone's name)
        self.form = 'melee'
        self.files = {}                  # every other file: relative path -> bytes
        self.parts = {}                  # name -> Part (in folder order)
        self.lvd = None
        self.lvd_rel = None
        self.lvd_raw = None
        self.hidden_parts = []           # parts removed from a saved clone: written as hidden models (see save)
        self.sets = []                   # (1.13) a stage made of sets (other/StageEdit): their folders
        self.set_shown = None
        from .scene import Scene
        self.scene = Scene()             # (1.3) the scene tree: parents, groups, hidden / locked (scene.py)

    # ------------------------------------------------------------ read
    @classmethod
    def load(cls, folder, name=None, form=None):
        doc = cls()
        doc.folder = os.path.abspath(folder)
        doc.name = name or os.path.basename(doc.folder.rstrip(os.sep))
        doc.form = form or os.path.basename(os.path.dirname(doc.folder.rstrip(os.sep)))
        if not os.path.isdir(doc.folder):
            raise StageError('no stage folder %s' % folder)
        raw = {}
        for root, ds, fs in os.walk(doc.folder):
            ds.sort()
            for f in sorted(fs):
                p = os.path.join(root, f)
                raw[os.path.relpath(p, doc.folder).replace(os.sep, '/')] = open(p, 'rb').read()
        parts, anims = {}, {}
        for rel in sorted(raw):
            bits = rel.split('/')
            if len(bits) == 3 and bits[0] == 'model':
                parts.setdefault(bits[1], {})[bits[2]] = raw.pop(rel)
            elif len(bits) == 3 and bits[0] == 'animation':
                anims.setdefault(bits[1], {})[bits[2]] = raw.pop(rel)
        for n in parts:
            doc.parts[n] = Part(n, parts[n], anims.pop(n, {}))
        for n, fs in anims.items():                  # animation folders without a model folder: kept as files
            for f, b in fs.items():
                raw['animation/%s/%s' % (n, f)] = b
        doc.files = raw
        doc.sets = []
        if not doc.parts:                            # (1.13) a stage made of sets (other/StageEdit: s01 - s05, common)
            doc.sets = sorted({rel.split('/')[0] for rel in raw if rel.count('/') == 3 and rel.split('/')[1] == 'model'}
                              - {'common'})
            numbered = [x for x in doc.sets if re.match(r'^s\d+$', x)]
            doc.sets = numbered or doc.sets
            if doc.sets:
                doc.load_set(doc.sets[0])
        lvds = sorted(r for r in raw if r.lower().endswith('.lvd'))
        if lvds:
            from . import layouts as LY              # (1.11) the one the stage's name gives (View > Layout: another)
            pick = LY.default_lvd(lvds, doc.name)
            doc.lvd_rel = pick
            doc.lvd_raw = raw[pick]
            doc.lvd = GM.LVD()             # (1.6) the enemy generators read too
            doc.lvd.read(doc.lvd_raw)
            if doc.lvd.write() != doc.lvd_raw:
                raise StageError('%s: the collision file does not read back byte for byte' % pick)
        else:
            doc.lvd = GM.LVD()
            doc.lvd_rel = 'param/%s00.lvd' % doc.name
        doc.scene.derive(doc)
        from . import placement as PL                # (1.9) parts the stage's own code places: hidden by default
        PL.apply(doc)                                # (1.10) Smashville's guests where its code puts them
        hid = PL.default_hidden(doc)
        if hid:
            doc.scene.data['hidden'] = sorted(set(doc.scene.data['hidden']) | set(hid))
        return doc

    # ------------------------------------------------------------ (1.13) a stage made of sets (other/StageEdit)
    def load_set(self, name):
        """the set's models (<set>/model/<part>/, with its animation folders) and the shared ones (common/model/) as
        the parts, the set shown before going back to files"""
        for n, p in list(self.parts.items()):
            root = getattr(p, 'root', '')
            if not root:
                continue
            for f, b in p.files.items():
                self.files['%smodel/%s/%s' % (root, n, f)] = b
            for f, b in p.anims.items():
                self.files['%sanimation/%s/%s' % (root, n, f)] = b
            del self.parts[n]
        for root in ('common/', name + '/'):
            parts, anims = {}, {}
            for rel in sorted(self.files):
                bits = rel.split('/')
                if len(bits) == 4 and bits[0] + '/' == root and bits[1] in ('model', 'animation'):
                    (parts if bits[1] == 'model' else anims).setdefault(bits[2], {})[bits[3]] = self.files[rel]
            for n, fs in parts.items():
                for f in fs:
                    self.files.pop('%smodel/%s/%s' % (root, n, f), None)
                an = anims.get(n, {})
                for f in an:
                    self.files.pop('%sanimation/%s/%s' % (root, n, f), None)
                p = Part(n, fs, an)
                p.root = root
                self.parts[n] = p
        self.set_shown = name

    # ------------------------------------------------------------ write
    def to_files(self, rename=None):
        """{relative path: bytes} of the whole folder. rename (old, new): the stage's name in file names replaced (as
        Sm4shCloneTool's stage clones name their files)"""
        out = dict(self.files)
        lv = self.lvd.write()
        out[self.lvd_rel] = lv
        for p in self.parts.values():
            root = getattr(p, 'root', '')              # (1.13) a set's part: in its set's folder
            for f, b in p.files.items():
                out['%smodel/%s/%s' % (root, p.name, f)] = b
            for f, b in p.anims.items():
                out['%sanimation/%s/%s' % (root, p.name, f)] = b
        for name, files in self.hidden_parts:
            for f, b in files.items():
                out['model/%s/%s' % (name, f)] = b
        if rename and rename[0] != rename[1]:
            out = {_renamed(k, rename[0], rename[1]): v for k, v in out.items()}
        return out

    def save(self, folder, rename=None, clean=True):
        """writes the folder; clean: files in it the stage no longer has are deleted (the folder is the stage's own)"""
        files = self.to_files(rename)
        folder = os.path.abspath(folder)
        if clean and os.path.isdir(folder):
            for root, _ds, fs in os.walk(folder):
                for f in fs:
                    p = os.path.join(root, f)
                    if os.path.relpath(p, folder).replace(os.sep, '/') not in files:
                        os.unlink(p)
        for rel, b in files.items():
            p = os.path.join(folder, *rel.split('/'))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            if os.path.exists(p) and os.path.getsize(p) == len(b) and open(p, 'rb').read() == b:
                continue
            with open(p, 'wb') as f:
                f.write(b)
        if clean:
            for root, ds, fs in sorted(os.walk(folder), reverse=True):
                if root != folder and not os.listdir(root):
                    os.rmdir(root)
        return files

    # ------------------------------------------------------------ undo snapshots
    def snapshot(self):
        return (copy.deepcopy(self.lvd), [p.state() for p in self.parts.values()], dict(self.files),
                list(self.hidden_parts), self.scene.state())

    def restore(self, snap):
        lv, parts, files, hidden, scene = snap
        self.scene.load(scene)
        self.lvd = copy.deepcopy(lv)
        self.parts = {}
        for st in parts:
            self.parts[st[0]] = Part.from_state(st)
        self.files = dict(files)
        self.hidden_parts = list(hidden)
        from . import placement as PL                # (1.10) the stage-code poses (not in the snapshot)
        PL.apply(self)

    # ------------------------------------------------------------ names and ids
    def unique_part_name(self, name):
        name = re.sub(r'[^A-Za-z0-9_]', '_', name) or 'part'
        if name not in self.parts:
            return name
        m = re.match(r'^(.*?)(_set)?$', name)
        stem, tail = m.group(1), m.group(2) or ''
        k = 2
        while '%s_%d%s' % (stem, k, tail) in self.parts:
            k += 1
        return '%s_%d%s' % (stem, k, tail)

    def used_texture_ids(self):
        ids = set()
        for p in self.parts.values():
            ids.update(p.texture_ids())
        for name, files in self.hidden_parts:
            if files.get('model.nut'):
                ids.update(FM.nut_ids(files['model.nut']))
        for rel, b in self.files.items():
            if rel.lower().endswith('.nut'):
                try:
                    ids.update(FM.nut_ids(b))
                except Exception:
                    pass
        return ids

    def texture_hashes(self, skip=None):
        """{texture id: {picture hash: [part names]}} over the stage's parts"""
        out = {}
        for p in self.parts.values():
            if p.name == skip or not p.files.get('model.nut'):
                continue
            try:
                hs = FM.nut_texture_hashes(p.files['model.nut'])
            except Exception:
                continue
            for t, h in hs.items():
                out.setdefault(t, {}).setdefault(h, []).append(p.name)
        return out

    def new_texture_ids(self, n, avoid=()):
        used = self.used_texture_ids() | set(avoid)
        out, t = [], FIRST_NEW_TEXTURE
        while len(out) < n:
            if t not in used:
                out.append(t)
            t += 1
        return out

    def unique_collision_name(self, name):
        have = {c.name for c in self.lvd.collisions}
        if name not in have:
            return name
        k = 2
        while '%s_%d' % (name, k) in have:
            k += 1
        return '%s_%d' % (name, k)

    def part_collisions(self, part):
        """the collisions that belong to a part: rigged to its link (subname = the folder name, with or without
        dyr_ / a __TAG__ tail), or bound to one of its bones"""
        p = self.parts.get(part) if isinstance(part, str) else part
        if p is None:
            return []
        return collisions_of(self.lvd, p)

    def stats(self):
        return {'parts': len(self.parts), 'collisions': len(self.lvd.collisions),
                'lines': sum(len(c.normals) for c in self.lvd.collisions), 'spawns': len(self.lvd.spawns),
                'respawns': len(self.lvd.respawns)}


def link_name(subname):
    """the link a rigged collision's subname names (NAME__TAG__ -> NAME, as the game shortens them)"""
    s = subname or ''
    m = re.match(r'^(.*?)__.*__$', s)
    if m:
        return m.group(1)
    return re.sub(r'__(TAG|Bone\d+)__?$', '', s, flags=re.I)


def collisions_of(lv, part):
    names = {part.name, part.name[4:] if part.name.startswith('dyr_') else part.name}
    bones = {b.name for b in part.bones()}
    out = []
    for c in lv.collisions:
        ln = link_name(c.subname)
        if (c.flags[L.FLAG_RIG] and (ln in names or ('dyr_' + ln) in names)) or (c.bone and c.bone in bones):
            out.append(c)
    return out


def _renamed(rel, old, new):
    bits = rel.split('/')
    bits[-1] = bits[-1].replace(old, new)
    return '/'.join(bits)


def stage_name_of_files(files):
    """the stage's name as its param files have it (BattleField_f00.lvd -> BattleField_f)"""
    for rel in files:
        m = re.match(r'^param/(.+?)_?00\.lvd$', rel)
        if m:
            return m.group(1)
    return None
