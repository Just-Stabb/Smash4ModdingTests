"""Sm4shCloneTool projects: where the editor reads stages from and saves them to.

A project is Sm4shCloneTool's output folder (sm4shclonetool_project.json, INSTALL_TO_data/, the executable outputs).
Its stage clones' folders are in the package (INSTALL_TO_data/stage/melee|end/<Name>/: the clone's own files, kept by
every later build and by Repair); the vanilla stages are in the game's data folder (data/stage/melee|end/<Name>/).

- Save writes the edited stage folder into the package, inside Sm4shCloneTool's transaction (a snapshot of the project
  folder: if anything fails, the folder is put back as it was).
- Save as a new stage clone (a vanilla stage, or a clone, as the base): Sm4shCloneTool builds the clone (its
  stage-select entry, names, icons, the executable's new stage kind) and the editor writes its folder, in one
  transaction.
- Build: Sm4shCloneTool's build of the project (its executable outputs: patched rpx, Aroma, Cemu), with the edited
  stage saved in the same transaction.

The editor's own notes (parts removed from a saved clone, kept as hidden models; (1.3) the scene tree: parents,
groups, names, hidden / locked; (1.5) the parts' keys, `keys`, and where parts came from) are in
<project>/sm4sheasystageeditor.json, per stage. A stage saved before 1.3 has no tree there: it opens flat (scene.py), its
rigged collisions under their parts; one saved before 1.5 has no keys (its parts' .omo files play as they are).
"""
import json
import os

from . import _paths  # noqa: F401
from . import formats as FM
from . import keyframes as KF
from . import stage as ST
from sm4shclonetool import roster as R  # noqa: E402
from sm4shclonetool import rollback as RB  # noqa: E402

SIDE = 'sm4sheasystageeditor.json'


class ProjectError(Exception):
    pass


class Project:
    def __init__(self, out, data=None, exe=None, ui=None, log=print):
        self.out = os.path.abspath(out)
        self.log = log
        RB.recover(self.out, log)
        self.proj = R.load_project(self.out)
        st = self.proj.get('settings') or {}
        self.data = os.path.abspath(data) if data else st.get('data')
        self.exe = os.path.abspath(exe) if exe else st.get('exe')
        self.ui = os.path.abspath(ui) if ui else st.get('ui')
        if self.exe and not os.path.exists(self.exe):
            self.exe = None

    @property
    def pkg_data(self):
        return os.path.join(self.out, 'INSTALL_TO_data')

    def exists(self):
        return os.path.exists(os.path.join(self.out, R.PROJECT))

    def registry(self):
        return self.proj.get('registry') or R.empty_registry()

    def clones(self):
        """[stage record] of the project's stage clones"""
        return list(self.registry().get('stages', []))

    def clone_folder(self, name, form='melee'):
        return os.path.join(self.pkg_data, 'stage', form, name)

    def vanilla_stages(self, form='melee'):
        """the stage folders of the data folder (names), the project's clones left out"""
        if not self.data:
            return []
        d = os.path.join(self.data, 'stage', form)
        if not os.path.isdir(d):
            return []
        mine = {s['name'] for s in self.clones()}
        return sorted(n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n)) and n not in mine)

    # ------------------------------------------------------------ open
    def open_clone(self, name, form='melee'):
        f = self.clone_folder(name, form)
        if not os.path.isdir(f):
            raise ProjectError('the project has no stage/%s/%s/ in its package (build the clone first)' % (form, name))
        doc = ST.StageDoc.load(f, name, form)
        self._apply_side(doc)
        doc.clone = name
        return doc

    def open_vanilla(self, name, form='melee'):
        if not self.data:
            raise ProjectError('the project has no data folder')
        f = os.path.join(self.data, 'stage', form, name)
        doc = ST.StageDoc.load(f, name, form)
        doc.clone = None
        return doc

    # ------------------------------------------------------------ the editor's notes
    def side(self):
        p = os.path.join(self.out, SIDE)
        if os.path.exists(p):
            try:
                return json.load(open(p))
            except ValueError:
                pass
        return {'tool': 'Sm4shEasyStageEditor', 'stages': {}}

    def _apply_side(self, doc):
        rec = self.side()['stages'].get('%s/%s' % (doc.form, doc.name), {})
        for n in rec.get('removed', []):
            if n in doc.parts:
                p = doc.parts.pop(n)
                doc.hidden_parts.append((n, p.files))
        if isinstance(rec.get('tree'), dict):           # (1.3) the scene tree; none: flat (derived on load)
            doc.scene.load(rec['tree'])
        for n, origin in (rec.get('parts') or {}).items():   # (1.5) where the parts came from (imported, copied)
            if n in doc.parts and isinstance(origin, str):
                doc.parts[n].origin = origin
        for n, anim in (rec.get('keys') or {}).items():      # (1.5) the parts' keys; a project before 1.5 has none
            if n in doc.parts:
                doc.parts[n].keys = KF.clean(anim)
        from . import animimport as AN
        for n, cs in (rec.get('clips') or {}).items():       # (1.13) the parts' clips
            if n in doc.parts:
                doc.parts[n].clipset = AN.from_json(cs)
        for n in rec.get('layered') or []:                   # (1.13) parts whose layer was set in the editor
            if n in doc.parts:
                doc.parts[n].layer_set = True
        doc.scene.sync(doc)

    def _write_side(self, doc, name, removed):
        s = self.side()
        key = '%s/%s' % (doc.form, name)
        rec = s['stages'].setdefault(key, {})
        rec['removed'] = sorted(set(removed))
        rec['parts'] = {n: p.origin for n, p in doc.parts.items() if p.origin != 'stage'}
        rec['tree'] = doc.scene.to_json()
        rec['keys'] = {n: KF.as_json(p.keys) for n, p in doc.parts.items() if p.keyed}
        from . import animimport as AN
        rec['clips'] = {n: AN.to_json(p.clipset) for n, p in doc.parts.items() if AN.is_rig(p)}   # (1.13)
        rec['layered'] = sorted(n for n, p in doc.parts.items() if p.layer_set)
        with open(os.path.join(self.out, SIDE), 'w') as f:
            json.dump(s, f, indent=1, sort_keys=True)

    # ------------------------------------------------------------ save
    def _write_stage(self, doc, name, fresh=False):
        """the stage folder into the package as `name` (inside a transaction). Parts the package's folder has that the
        stage no longer has are kept as hidden models: an install over an earlier one can't remove files, so a
        removed folder would still be drawn"""
        folder = self.clone_folder(name, doc.form)
        old_parts = set()
        mdir = os.path.join(folder, 'model')
        if fresh:                             # a new clone: nothing of it was installed before
            doc.hidden_parts = []
        elif os.path.isdir(mdir):
            old_parts = {n for n in os.listdir(mdir) if os.path.isdir(os.path.join(mdir, n))}
        hidden = dict(doc.hidden_parts)
        for n in sorted(old_parts - set(doc.parts) - set(hidden)):
            files = {}
            for f in os.listdir(os.path.join(mdir, n)):
                files[f] = open(os.path.join(mdir, n, f), 'rb').read()
            if files.get('model.nud'):
                files['model.nud'] = FM.nud_hidden(files['model.nud'])
            hidden[n] = files
        for n in list(hidden):
            if n in doc.parts:
                del hidden[n]
            elif hidden[n].get('model.nud') and not FM.nud_is_hidden(hidden[n]['model.nud']):
                hidden[n] = dict(hidden[n], **{'model.nud': FM.nud_hidden(hidden[n]['model.nud'])})
        doc.hidden_parts = sorted(hidden.items())
        rename = (doc.name, name) if doc.name != name else None
        files = doc.save(folder, rename=rename)
        self._write_side(doc, name, list(hidden))
        # read back what was written
        back = ST.StageDoc.load(folder, name, doc.form)
        for rel, b in files.items():
            p = os.path.join(folder, *rel.split('/'))
            if open(p, 'rb').read() != b:
                raise ProjectError('%s did not read back as written' % rel)
        if back.lvd.write() != back.lvd_raw:
            raise ProjectError('the collision file does not read back')
        self.log('saved stage/%s/%s/ (%d files, %d parts%s)' % (doc.form, name, len(files), len(doc.parts),
                                                                ', %d removed part(s) kept hidden' % len(hidden)
                                                                if hidden else ''))
        return files

    def save(self, doc):
        """the edited clone's folder into the package (all or nothing)"""
        name = getattr(doc, 'clone', None)
        if not name:
            raise ProjectError('this stage is a vanilla stage: save it as a new stage clone')
        with RB.Transaction(self.out, self.log):
            self._write_stage(doc, name)
        self._after_save(doc, name)

    def _after_save(self, doc, name):
        doc.folder = self.clone_folder(name, doc.form)
        doc.name = name
        doc.clone = name

    def session(self, log=None):
        from sm4shclonetool.session import Session
        if not self.data:
            raise ProjectError('the project has no data folder')
        present = Session(self.data, self.out, None, self.ui, log=log or self.log).present_outputs()
        return Session(self.data, self.out, self.exe, self.ui, log=log or self.log, exe_output=present or None)

    def save_as_clone(self, doc, name, title=None, page=1, series=None, build_exe=True):
        """a new stage clone of doc's stage (its base: the vanilla stage or the clone doc was opened from), with doc as
        its folder: Sm4shCloneTool's build and the editor's write in one transaction"""
        s = self.session()
        if not build_exe:
            s.exe = None
        base = getattr(doc, 'clone', None) or doc.name
        spec = s.stage_spec(base, name, title=title or name, page=page, series=series)
        s.build([], [spec], then=lambda _summary: self._write_stage(doc, name, fresh=True))
        self.proj = R.load_project(self.out)
        self._after_save(doc, name)
        self.log('stage clone %s made from %s (cosmetic 0x%X)' % (name, base, spec['cosmetic']))
        return spec

    def build(self, doc=None):
        """Sm4shCloneTool's build of the project (no new clone): its executable outputs made again, the package
        checked; doc (a clone) saved in the same transaction"""
        s = self.session()
        name = getattr(doc, 'clone', None) if doc is not None else None
        if not s.reg['fighters'] and not s.reg['stages']:
            raise ProjectError('the project has no clones yet')
        summary = s.build([], [], then=(lambda _sm: self._write_stage(doc, name)) if name else None)
        if name:
            self._after_save(doc, name)
        return summary


def new_project(out, data, exe=None, ui=None):
    """a project folder for a first stage clone (Sm4shCloneTool's project file with the folders)"""
    os.makedirs(out, exist_ok=True)
    proj = R.load_project(out)
    proj['settings'] = {'data': os.path.abspath(data), 'ui': os.path.abspath(ui) if ui else
                        os.path.join(os.path.abspath(data), 'ui'), 'exe': os.path.abspath(exe) if exe else None,
                        'out': os.path.abspath(out)}
    R.save_project(out, proj)
    return Project(out)
