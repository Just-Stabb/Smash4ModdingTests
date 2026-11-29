"""(2.2) Patch packs (.s4pack): a project's clones and imports as a shareable file that another project can merge
(merge.py) without overwriting its own: the records with their ids as authored, the build batches, the own files,
the hand edits to shared files, the inputs the records name, and (format room for) raw executable segments.

The file is a zip:
  pack.json            the description below
  files/<top>/<rel>    package files as the creator's package has them (top: INSTALL_TO_data, INSTALL_TO_data(<region>)):
                       the clones' own files (role "own"), the shared files edited by hand ("shared_edit"), the vanilla
                       fighters' files the imports were made in ("replay": the merge imports again from them)
  base/<top>/<rel>     for each edited own file and each shared edit: the file as a rebuild of the records makes it
                       (the base of the merge's 3-way)
  inputs/<n>/...       the files the records name by path (WAVs, fonts, a Kirby hat folder)
  raw/<name>.bin       raw executable segments (none yet: the format has room for them)

pack.json:
  format 1, kind "sm4shclonetool-pack", tool (the version that wrote it), title, creator, created
  game {title_ids, version}
  built_against {image, v288, input_sha1, input_state}    the executable the project was built on
  registry       the project's registry, ids as authored (fighters, stages, imports)
  builds         the project's build list (the batches a rebuild replays in order)
  placement      {fighter name: {"after": id or name} | {"sort_key": n}}: how each placed clone was placed (inferred from a
                 rebuild: the entry before it on the character select when its build placed it)
  ids            every id the pack claims: kinds, ui_ids, cosmetics, stage_kinds, weapon_kinds, motions, effects, sounds,
                 banks {file: {id, row}} (its own sound banks' BINF ids and soundlabeltable rows), textures
  fixed_ids      false: the creator does not ask for fixed numbers (decision 3; the merge shifts ids. Reserved ranges
                 with placeholder entries come later)
  files          {"<top>/<rel>": {role, sha1, size, edited, base_sha1?, kind?}}
  deleted        own files a rebuild makes that the package doesn't have (deleted by the creator)
  inputs         {original path: {zip, sha1, dir}}
  raw            [] (segments: {name, source, link, align, size, area, game [...], relocs [...], blob})
  notes          what the export could not carry
"""
import copy
import datetime
import hashlib
import json
import os
import shutil
import tempfile
import zipfile

from . import _paths  # noqa: F401
from . import VERSION
from . import roster as R

FORMAT = 1
KIND = 'sm4shclonetool-pack'
PACK_JSON = 'pack.json'
EXT = '.s4pack'
ZIP_DATE = (2020, 1, 1, 0, 0, 0)


class PackError(Exception):
    pass


def _sha1(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def _same(a, b):
    return os.path.getsize(a) == os.path.getsize(b) and _sha1(a) == _sha1(b)


def shared_kind(rel):
    """how a shared file's hand edits are merged: param (per entry field), msbt (per label), acmd (per script), bytes"""
    r = rel.replace('\\', '/').lower()
    if r.endswith('.msbt'):
        return 'msbt'
    if r.startswith('param/') and r.endswith('.bin'):
        return 'param'
    if '/script/animcmd/' in r and r.endswith('.bin'):
        return 'acmd'
    return 'bytes'


# ---------------------------------------------------------------- the rebuild (what the records alone make)
def rebuild(session, into, log=None):
    """the project's records built again into the folder `into` from the data folder (as a repair does, keeping
    nothing of the package but the imports' sources): (registry as rebuilt, placement)"""
    from . import importer as I
    from .session import Session
    quiet = log or (lambda _s: None)
    t = Session(session.data, into, session.exe, session.ui, log=quiet)
    t.proj = copy.deepcopy(session.proj)
    reg = copy.deepcopy(session.reg)
    from . import exe as X
    wk = X.weapon_kinds(reg)
    for f in reg['fighters']:
        f['weapon_kinds'] = wk.get(f['name'], f.get('weapon_kinds', {}))
    placement = {}
    by_id = {f['ui_id']: f['name'] for f in reg['fighters']}

    def placed(rec, g):
        if not rec.get('sort') or g is None:
            return
        want = rec['sort'][0] - 1
        e = next((e for e in g[2] if e[0][1] < 200 and e[0][1] != rec['ui_id'] and e[13][1] == want), None)
        if e is None:
            placement[rec['name']] = {'sort_key': rec['sort'][0]}
        else:
            placement[rec['name']] = {'after': by_id.get(e[0][1], e[0][1])}
    os.makedirs(t.pkg_data, exist_ok=True)
    t._build_batches(t._batches(reg), reg, log_placed=placed)
    old_imp = copy.deepcopy(reg.get('imports') or {})
    if any(old_imp.get(k) for k in ('motions', 'effects', 'sounds', 'articles')):
        I.replay(old_imp, reg, session.pkg_data, t.pkg_data, session.data, t.out, quiet, clones=True)
    t._prune()
    return reg, placement


# ---------------------------------------------------------------- export
def export(session, path, title=None, creator=None, log=print, work=None):
    """writes the project of session as a patch pack at path; returns its pack.json"""
    s = session
    reg = s.reg
    if not reg['fighters'] and not reg['stages'] and not any((reg.get('imports') or {}).values()):
        raise PackError('the project has nothing to export (no clone, no import): build first')
    if not os.path.isdir(s.pkg_data):
        raise PackError('the project has no package (INSTALL_TO_data): build it first')
    if s.exe_info and s.exe_info.get('state') == 'modified':
        raise PackError('the project is built on a modified executable (not vanilla, not this tool\'s): a pack of it '
                        'would need that executable too (raw segments: not yet)')
    from . import exe as X
    from . import patchset as PS
    from . import importer as I
    tmp = tempfile.mkdtemp(prefix='s4ct_pack_', dir=work)
    notes = []
    try:
        log('pack: rebuilding the records alone (to tell your edits from what the tool made)')
        rreg, placement = rebuild(s, os.path.join(tmp, 'rebuild'))
        rb = os.path.join(tmp, 'rebuild')
        roots = s.data_roots()
        vanilla_targets = set()
        imp = reg.get('imports') or {}
        clones = {f['name'] for f in reg['fighters']}
        for k in ('motions', 'effects', 'sounds'):
            vanilla_targets |= {t for t in (imp.get(k) or {}) if t not in clones}
        vanilla_targets |= {a['owner'] for a in imp.get('articles') or [] if a['owner'] not in clones}
        files, deleted = {}, []
        entries = []                               # (zip name, source path)
        for top in sorted(os.listdir(s.out)):
            src_top = os.path.join(s.out, top)
            if not top.startswith('INSTALL_TO_data') or not os.path.isdir(src_top):
                continue
            data_root = roots.get(top)
            for root, ds, fs in os.walk(src_top):
                ds.sort()
                for fn in sorted(fs):
                    p = os.path.join(root, fn)
                    rel = os.path.relpath(p, src_top).replace(os.sep, '/')
                    key = '%s/%s' % (top, rel)
                    q = os.path.join(rb, top, rel)
                    dq = os.path.join(data_root, rel) if data_root else None
                    shared = dq is not None and os.path.exists(dq)
                    e = {'sha1': _sha1(p), 'size': os.path.getsize(p)}
                    if not shared:
                        e['role'] = 'own'
                        e['edited'] = not (os.path.exists(q) and _same(p, q))
                        if e['edited'] and os.path.exists(q):
                            e['base_sha1'] = _sha1(q)
                            entries.append(('base/' + key, q))
                        entries.append(('files/' + key, p))
                    else:
                        base = q if os.path.exists(q) else dq
                        same = _same(p, base)
                        parts = rel.split('/')
                        if not same:
                            e.update(role='shared_edit', kind=shared_kind(rel), base_sha1=_sha1(base))
                            entries.append(('files/' + key, p))
                            entries.append(('base/' + key, base))
                        elif parts[0] == 'fighter' and len(parts) > 1 and parts[1] in vanilla_targets:
                            e['role'] = 'replay'
                            entries.append(('files/' + key, p))
                        else:
                            continue
                    files[key] = e
            rtop = os.path.join(rb, top)
            if os.path.isdir(rtop):
                for root, ds, fs in os.walk(rtop):
                    for fn in fs:
                        rel = os.path.relpath(os.path.join(root, fn), rtop).replace(os.sep, '/')
                        if not os.path.exists(os.path.join(src_top, rel)) and not (
                                data_root and os.path.exists(os.path.join(data_root, rel))):
                            deleted.append('%s/%s' % (top, rel))
        # the inputs the records name by path
        from .session import _paths_in
        inputs = {}
        for f in reg['fighters']:
            for p in _paths_in(f):
                if p in inputs or not os.path.exists(p):
                    if not os.path.exists(p):
                        notes.append('%s: %s (a file it was built with) is missing: not in the pack' % (f['name'], p))
                    continue
                n = 'inputs/%d/%s' % (len(inputs), os.path.basename(p.rstrip('/\\')))
                if os.path.isdir(p):
                    inputs[p] = {'zip': n, 'dir': True}
                    for root, ds, fs in os.walk(p):
                        ds.sort()
                        for fn in sorted(fs):
                            q = os.path.join(root, fn)
                            entries.append((n + '/' + os.path.relpath(q, p).replace(os.sep, '/'), q))
                else:
                    inputs[p] = {'zip': n, 'dir': False, 'sha1': _sha1(p)}
                    entries.append((n, p))
        meta = {'format': FORMAT, 'kind': KIND, 'tool': VERSION, 'title': title or os.path.basename(s.out),
                'creator': creator or '', 'created': datetime.datetime.now().isoformat(timespec='seconds'),
                'game': {'title_ids': ['%016X' % t for t in PS.TITLE_IDS], 'version': PS.GAME_VERSION},
                'built_against': _built_against(s),
                'registry': copy.deepcopy(reg), 'builds': copy.deepcopy(s.proj.get('builds', [])),
                'placement': placement, 'ids': ids_of(s, reg), 'fixed_ids': False, 'files': files,
                'deleted': sorted(deleted), 'inputs': inputs, 'raw': [], 'notes': notes,
                'settings': {'exe_outputs': list(s.present_outputs())}}
        _ = (X, I, rreg)
        tmpzip = path + '.tmp'
        with zipfile.ZipFile(tmpzip, 'w', zipfile.ZIP_DEFLATED) as z:
            zi = zipfile.ZipInfo(PACK_JSON, ZIP_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, json.dumps(meta, indent=1, sort_keys=True))
            for n, p in entries:
                zi = zipfile.ZipInfo(n, ZIP_DATE)
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(p, 'rb') as f:
                    z.writestr(zi, f.read())
        os.replace(tmpzip, path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    n_own = sum(1 for e in files.values() if e['role'] == 'own')
    log('pack: %s: %d fighter / %d stage clone(s), %d own file(s) (%d edited by you), %d shared file(s) edited by '
        'hand, %d import source file(s), %d input(s)' % (
            path, len(reg['fighters']), len(reg['stages']), n_own,
            sum(1 for e in files.values() if e['role'] == 'own' and e['edited']),
            sum(1 for e in files.values() if e['role'] == 'shared_edit'),
            sum(1 for e in files.values() if e['role'] == 'replay'), len(inputs)))
    for n in notes:
        log('pack: NOTE: ' + n)
    return meta


def _built_against(s):
    from . import patchset as PS
    if not s.exe or not os.path.exists(s.exe):
        return {'provenance': 'none'}
    out = PS.master_info(s.exe)
    out['provenance'] = {'vanilla': 'vanilla', 'patched': 'tool', 'modified': 'foreign'}.get(out['input_state'])
    return out


def ids_of(s, reg):
    """every id the project claims (for the merge's renumbering and the report)"""
    from . import exe as X
    from . import sound as SND
    from . import textures as T
    imp = reg.get('imports') or {}
    out = {'kinds': [f['kind'] for f in reg['fighters']], 'ui_ids': [f['ui_id'] for f in reg['fighters']],
           'cosmetics': [x['cosmetic'] for x in reg['stages']], 'stage_kinds': [x['kind'] for x in reg['stages']],
           'weapon_kinds': {k: {a: n for a, n in v.items()} for k, v in X.weapon_kinds(reg, imported=True).items()},
           'motions': {t: [r['index'] for r in rs] for t, rs in (imp.get('motions') or {}).items()},
           'effects': {t: [r['id'] for r in rs] for t, rs in (imp.get('effects') or {}).items()},
           'sounds': {t: [r['id'] for r in rs] for t, rs in (imp.get('sounds') or {}).items()},
           'articles': [[a['owner'], a['name'], a.get('article_id')] for a in imp.get('articles') or []],
           'banks': {}, 'textures': {}}
    tp = R.first([s.pkg_data, s.data], 'sound/config/soundlabeltable.bin')
    table = SND.Table(open(tp, 'rb').read()) if tp else None
    for f in reg['fighters']:
        d = os.path.join(s.pkg_data, 'fighter', f['name'], 'sound')
        if os.path.isdir(d):
            for fn in sorted(os.listdir(d)):
                if fn.endswith('.nus3bank'):
                    try:
                        _n, bid = SND.binf(open(os.path.join(d, fn), 'rb').read())
                    except Exception:               # noqa: BLE001
                        continue
                    out['banks']['INSTALL_TO_data/fighter/%s/sound/%s' % (f['name'], fn)] = {
                        'id': bid, 'row': table.row_of(bid) if table else None}
    ui = os.path.join(s.pkg_data, 'ui')
    if os.path.isdir(ui):
        for root, _d, fs in os.walk(ui):
            for fn in sorted(fs):
                if fn.endswith('.nut'):
                    p = os.path.join(root, fn)
                    out['textures']['INSTALL_TO_data/' + os.path.relpath(p, s.pkg_data).replace(os.sep, '/')] = \
                        [t for _o, t in T.texture_ids(T.read_nut(p))]
    return out


# ---------------------------------------------------------------- reading
def read(path):
    """the pack.json of a pack (checked: kind, format)"""
    try:
        with zipfile.ZipFile(path) as z:
            meta = json.loads(z.read(PACK_JSON).decode('utf-8'))
            names = set(z.namelist())
    except (zipfile.BadZipFile, KeyError, ValueError, OSError) as e:
        raise PackError('%s is not a Sm4shCloneTool patch pack (%s)' % (path, e))
    if meta.get('kind') != KIND:
        raise PackError('%s is not a Sm4shCloneTool patch pack' % path)
    if not isinstance(meta.get('format'), int) or meta['format'] > FORMAT:
        raise PackError('%s is a pack of a newer format (%s, this tool reads %d): update Sm4shCloneTool'
                        % (path, meta.get('format'), FORMAT))
    # (older / partial packs: every optional part defaults)
    meta.setdefault('placement', {})
    meta.setdefault('builds', [])
    meta.setdefault('files', {})
    meta.setdefault('deleted', [])
    meta.setdefault('inputs', {})
    meta.setdefault('raw', [])
    meta.setdefault('fixed_ids', False)
    meta.setdefault('ids', {})
    meta.setdefault('notes', [])
    reg = meta.setdefault('registry', R.empty_registry())
    reg.setdefault('fighters', [])
    reg.setdefault('stages', [])
    missing = [k for k, e in meta['files'].items() if 'files/' + k not in names]
    if missing:
        raise PackError('%s is damaged: %d listed file(s) are not in it (e.g. %s)' % (path, len(missing), missing[0]))
    if meta['raw']:
        raise PackError('%s carries raw executable segments: this version merges semantic packs only (Phase 2)' % path)
    meta['path'] = os.path.abspath(path)
    return meta


def extract(path, dest):
    """the pack's files under dest (files/, base/, inputs/)"""
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n == PACK_JSON:
                continue
            if n.startswith('/') or '..' in n.split('/'):
                raise PackError('%s: an unsafe path in the pack (%s)' % (path, n))
            z.extract(n, dest)
    return dest


def text(meta):
    reg = meta['registry']
    imp = reg.get('imports') or {}
    L = ['%s (Sm4shCloneTool %s pack, format %d%s)' % (meta.get('title') or '?', meta.get('tool'), meta['format'],
                                                       ', by %s' % meta['creator'] if meta.get('creator') else '')]
    for f in reg['fighters']:
        L.append('  fighter %-14s kind 0x%X, character id %d (as authored), from %s%s' % (
            f['name'], f['kind'], f['ui_id'], f['source'],
            ', placed after %s' % meta['placement'][f['name']].get('after', '?') if f['name'] in meta['placement']
            else ''))
    for x in reg['stages']:
        L.append('  stage   %-14s cosmetic 0x%X, kinds 0x%X / 0x%X, from %s' % (x['name'], x['cosmetic'], x['kind'],
                                                                           x['kind'] + 1, x['source']))
    for k in ('motions', 'effects', 'sounds'):
        for t, rs in sorted((imp.get(k) or {}).items()):
            L.append('  %d %s imported into %s' % (len(rs), k, t))
    for a in imp.get('articles') or []:
        L.append('  article %s of %s' % (a['name'], a['owner']))
    fs = meta['files']
    L.append('  files: %d own (%d edited by its creator), %d shared files edited by hand, %d import sources; %d '
             'input(s); %d raw segment(s)' % (
                 sum(1 for e in fs.values() if e['role'] == 'own'),
                 sum(1 for e in fs.values() if e['role'] == 'own' and e.get('edited')),
                 sum(1 for e in fs.values() if e['role'] == 'shared_edit'),
                 sum(1 for e in fs.values() if e['role'] == 'replay'), len(meta['inputs']), len(meta['raw'])))
    ba = meta.get('built_against') or {}
    L.append('  built against: %s%s' % (ba.get('provenance', '?'), ' (the game\'s v288)' if ba.get('v288') else ''))
    L += ['  note: ' + n for n in meta.get('notes') or []]
    return '\n'.join(L) + '\n'
