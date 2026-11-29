"""(2.2) Merging patch packs (.s4pack, pack.py) into a project, in priority order, on a vanilla master (Phase 1 of
docs/sm4shclonetool.md "Master executable and patch packs").

Priority: the project's own clones first (its ids are kept), then the packs in the order given. Each pack's ids are
shifted to the next free ones (kinds, character ids, stage cosmetic ids and kinds as blocks, in the pack's own order;
weapon kinds re-derived; its imports into vanilla fighters numbered after the ones before it), and everything that
names them is made again, the way the tool makes a project's files:
  - the executable: generated once over the union of the records (every output route);
  - the shared files (parameters, ui databases, melee.msbt, the sound tables, Kirby's files, vanilla fighters' files
    the imports went into): rebuilt from the data folder, the project's batches then each pack's batches in order (each
    pack's clones, then its imports: importer.replay from the pack's own copies), as a repair does;
  - each pack's own files (its clones' fighter / stage folders, portraits, icons, plates, banks): made again at the new
    ids; a file its creator edited is merged 3-way (the creator's version, the rebuild at the authored ids, the rebuild
    at the new ids: the creator's bytes where they differ from the authored rebuild), with its ids moved first (texture
    ids by the character / cosmetic id block, ACMD effect ids by kind, sound ids by row, a bank's BINF id);
  - hand edits to shared files: 3-way per parameter entry field, msbt label, ACMD script (or byte, same size), onto the
    merged file; one unit edited by two packs differently is a conflict (refused, or the higher pack wins).
Refused (nothing written): a name (internal / Cap / UI / stage) taken, an imported motion / article / sound name a
higher pack has for the same vanilla fighter, ids past the limits, the character select's layout or a stage page full,
a data folder with a package installed, a foreign master (Phase 3).

The whole merge runs in the session's rollback transaction: a failure leaves the project folder as it was.
Merging A then B equals building A's records then B's in one project, byte for byte (tests/merge_test.py).
"""
import copy
import json
import os
import shutil
import struct

from . import _paths  # noqa: F401
from . import exe as X
from . import fighter as F
from . import pack as PK
from . import roster as R
from . import stage as S

MERGE_DIR = '.sm4shclonetool_merge'
MERGE_OLD = '.sm4shclonetool_merge_old'
INPUTS_DIR = 'merged_inputs'


class MergeError(Exception):
    pass


# ---------------------------------------------------------------- planning: ids, names, limits
def _free_name(base, taken):
    n = 2
    while '%s%d' % (base, n) in taken:
        n += 1
    return '%s%d' % (base, n)


def plan(session, metas):
    """(merged registry without imports, per-pack plans, errors, notes); metas: pack.read() results in priority
    order"""
    s = session
    errors, notes = [], []
    reg = copy.deepcopy(s.reg)
    own_imp = copy.deepcopy(reg.pop('imports', None) or {})
    reg['imports'] = {}
    if s.exe_info and s.exe_info.get('state') == 'modified':
        errors.append('the master executable is modified by something else: merging onto a foreign master is not '
                      'done yet (use the game\'s own v288 cross_f.rpx, or one this tool patched)')
    taken_f = {'name': set(R.KINDS), 'cap': {c.lower() for c in __import__('add_fighter').CAPS},
               'ui': {u.lower() for u in R.UI_NAMES}}
    for f in reg['fighters']:
        taken_f['name'].add(f['name'])
        taken_f['cap'].add(f['cap'].lower())
        taken_f['ui'].add(f['ui_name'].lower())
    taken_s = set(R.STAGE_NAMES or R.MELEE_KINDS) | {x['name'] for x in reg['stages']}
    clones_all = {f['name'] for f in reg['fighters']}
    imp_names = _import_names(own_imp, clones_all)
    plans = []
    for meta in metas:
        name = meta.get('title') or os.path.basename(meta.get('path', 'pack'))
        preg = meta['registry']
        p = {'meta': meta, 'name': name, 'maps': {'kind': {}, 'ui_id': {}, 'cosmetic': {}, 'stage_kind': {}}}
        fs, ss = preg['fighters'], preg['stages']
        # ids as authored: consecutive from the first free ones of a vanilla master
        if [f['kind'] for f in fs] != list(range(X.FIRST_KIND, X.FIRST_KIND + len(fs))) or \
                [f['ui_id'] for f in fs] != list(range(X.FIRST_ID, X.FIRST_ID + len(fs))):
            errors.append('%s: its fighter kinds / character ids are not 0x41... / 59... in order (a pack made on '
                          'another master: not merged yet)' % name)
            continue
        if [x['cosmetic'] for x in ss] != list(range(S.FIRST_COSMETIC, S.FIRST_COSMETIC + len(ss))):
            errors.append('%s: its stage cosmetic ids are not 0x38... in order' % name)
            continue
        for f in fs:
            for k, what in (('name', 'internal name'), ('cap', 'Cap name'), ('ui', 'UI name')):
                v = f['name'] if k == 'name' else (f['cap'] if k == 'cap' else f['ui_name'])
                if (v if k == 'name' else v.lower()) in taken_f[k]:
                    errors.append('%s: fighter %s: its %s %r is taken (by the project or a pack before it): rename it '
                                  'in that pack\'s project (e.g. %r) and export it again'
                                  % (name, f['name'], what, v, _free_name(v, taken_f[k] if k == 'name' else
                                                                         {t.capitalize() for t in taken_f[k]})))
            taken_f['name'].add(f['name'])
            taken_f['cap'].add(f['cap'].lower())
            taken_f['ui'].add(f['ui_name'].lower())
        for x in ss:
            if x['name'] in taken_s:
                errors.append('%s: stage %s: the name is taken (by the project or a pack before it): rename it in that '
                              'pack\'s project (e.g. %r) and export it again' % (name, x['name'],
                                                                                 _free_name(x['name'], taken_s)))
            taken_s.add(x['name'])
        pimp = preg.get('imports') or {}
        pclones = {f['name'] for f in fs}
        for key in _import_names(pimp, pclones):
            if key in imp_names:
                errors.append('%s: %s %s of %s: a pack before it (or the project) imports one of that name into the '
                              'same fighter: rename it in that pack\'s project and export it again'
                              % (name, key[0], key[2], key[1]))
            imp_names.add(key)
        clones_all |= pclones
        # the maps (shifts as blocks)
        k0, u0 = X.FIRST_KIND + len(reg['fighters']), X.FIRST_ID + len(reg['fighters'])
        c0, sk0 = S.FIRST_COSMETIC + len(reg['stages']), 0x80 + 2 * len(reg['stages'])
        for i, f in enumerate(fs):
            p['maps']['kind'][f['kind']] = k0 + i
            p['maps']['ui_id'][f['ui_id']] = u0 + i
        for i, x in enumerate(ss):
            p['maps']['cosmetic'][x['cosmetic']] = c0 + i
            p['maps']['stage_kind'][x['kind']] = sk0 + 2 * i
        km, um, cm = p['maps']['kind'], p['maps']['ui_id'], p['maps']['cosmetic']
        recs = []
        for f in fs:
            r = copy.deepcopy(f)
            r['kind'], r['ui_id'] = km[f['kind']], um[f['ui_id']]
            if r.get('source_kind', 0) >= X.FIRST_KIND:
                r['source_kind'] = km.get(r['source_kind'], r['source_kind'])
            r.pop('weapon_kinds', None)
            r.pop('renumber', None)
            recs.append(r)
            reg['fighters'].append(r)
        srecs = []
        for x in ss:
            r = copy.deepcopy(x)
            r['cosmetic'] = cm[x['cosmetic']]
            r['kind'] = p['maps']['stage_kind'][x['kind']]
            if x.get('source_cosmetic') in cm and x['source'] in {y['name'] for y in ss}:
                r['source_cosmetic'] = cm[x['source_cosmetic']]
            srecs.append(r)
            reg['stages'].append(r)
        p['fighters'], p['stages'] = recs, srecs
        p['imports'] = copy.deepcopy(pimp)
        plans.append(p)
        if meta.get('fixed_ids'):
            notes.append('%s asks for fixed ids: not supported yet, its ids are shifted' % name)
    # limits
    if len(reg['fighters']) > F.MAX_CLONES:
        errors.append('%d fighter clones: at most %d (character ids up to 0x%X)' % (len(reg['fighters']), F.MAX_CLONES,
                                                                                    F.MAX_ID))
    if len(reg['stages']) > S.MAX_CLONES:
        errors.append('%d stage clones: at most %d' % (len(reg['stages']), S.MAX_CLONES))
    if not errors:
        try:
            lim = s.limits(reg)
            if lim['css_entries'] > lim['css_capacity']:
                errors.append('the character select would show %d entries; its layout has places for %d (%s)'
                              % (lim['css_entries'], lim['css_capacity'], lim['css_source']))
            for pg in (1, 2):
                if lim['page%d' % pg] > S.PAGE_SLOTS:
                    errors.append('stage select page %d would have %d stages; it has %d slots'
                                  % (pg, lim['page%d' % pg], S.PAGE_SLOTS))
        except Exception as e:                     # noqa: BLE001 (no databases to count with)
            notes.append('limits not checked: %s' % e)
    dp = [os.path.join(s.data, 'param')]
    g, _ = R.load_db(dp, 'fighter/fighter_param.bin')
    if g is not None and any(e[0][1] >= 0x41 for e in g[2]):
        errors.append('the data folder already has new fighter kinds (a package is installed in it): set Data to your '
                      'data folder without packages')
    g, _ = R.load_db(dp, 'ui/ui_character_db.bin')
    if g is not None and any(59 <= e[0][1] < 200 for e in g[2]):
        errors.append('the data folder already has new character ids (a package is installed in it): set Data to your '
                      'data folder without packages')
    return reg, own_imp, plans, errors, notes


def _import_names(imp, clones):
    """{(what, vanilla target, name)} of the imports that go into vanilla fighters (clones' are their own)"""
    out = set()
    for t, rs in (imp.get('motions') or {}).items():
        if t not in clones:
            out |= {('motion', t, r['name'].lower()) for r in rs}
    for t, rs in (imp.get('sounds') or {}).items():
        if t not in clones:
            out |= {('sound', t, '%s/%s' % (r.get('bank'), r['name'])) for r in rs}
    for a in imp.get('articles') or []:
        if a['owner'] not in clones:
            out.add(('article', a['owner'], a['name']))
    return out


# ---------------------------------------------------------------- the merge
def merge(session, pack_paths, log=print, prefer_higher=False):
    """merge the packs (paths, highest priority first) into session's project; returns a summary"""
    s = session
    metas = [PK.read(p) for p in pack_paths]
    reg, own_imp, plans, errors, notes = plan(s, metas)
    if errors:
        raise MergeError('\n'.join(errors))
    for n in notes:
        log('merge: ' + n)
    wk = X.weapon_kinds(reg)
    for f in reg['fighters']:
        f['weapon_kinds'] = wk.get(f['name'], {})
    return s._transaction(lambda: _work(s, reg, own_imp, plans, log, prefer_higher))


def _work(s, reg, own_imp, plans, log, prefer_higher):
    from . import importer as I
    from .kirby_copy import NAMES_FILE
    mdir = os.path.join(s.out, MERGE_DIR)
    old = os.path.join(s.out, MERGE_OLD)
    for d in (mdir, old):
        if os.path.exists(d):
            shutil.rmtree(d)
    os.makedirs(mdir)
    os.makedirs(old)
    for i, p in enumerate(plans):
        p['dir'] = PK.extract(p['meta']['path'], os.path.join(mdir, str(i)))
        _inputs(s, p, log)
    moved = [n for n in os.listdir(s.out) if n.startswith('INSTALL_TO_data') or n == NAMES_FILE]
    for n in moved:
        os.replace(os.path.join(s.out, n), os.path.join(old, n))
    os.makedirs(s.pkg_data, exist_ok=True)
    n_own = len(s.reg['fighters']), len(s.reg['stages'])
    own_f, own_s = reg['fighters'][:n_own[0]], reg['stages'][:n_own[1]]
    log('=== merge: the project\'s %d fighter / %d stage clone(s), then %s' % (
        n_own[0], n_own[1], ', '.join('%s (%d / %d)' % (p['name'], len(p['fighters']), len(p['stages']))
                                      for p in plans) or 'no pack'))
    # ---- the project's own (priority 0): as a repair
    s._build_batches(_batches(s.proj.get('builds', []), own_f, own_s), reg)
    kept = _keep_old(s, old, moved, reg)
    if any(own_imp.get(k) for k in ('motions', 'effects', 'sounds', 'articles')):
        I.replay(copy.deepcopy(own_imp), reg, os.path.join(old, 'INSTALL_TO_data'), s.pkg_data, s.data, s.out, log,
                 reset=False)
    report = {'packs': [], 'kept_own_files': kept}
    # ---- each pack in order
    art_count = {}
    for a in reg['imports'].get('articles') or []:
        art_count[a['owner']] = art_count.get(a['owner'], 0) + 1
    for p in plans:
        meta = p['meta']
        log('=== merge: %s' % p['name'])
        s._build_batches(_batches(meta['builds'], p['fighters'], p['stages']), reg, placement=meta['placement'])
        maps = _maps_after_build(s, p)
        imp = _renumber_imports(p, maps, reg, art_count)
        before = copy.deepcopy(reg.get('imports') or {})
        if any(imp.get(k) for k in ('motions', 'effects', 'sounds', 'articles')):
            ppkg = os.path.join(p['dir'], 'files', 'INSTALL_TO_data')
            I.replay(imp, reg, ppkg, s.pkg_data, s.data, s.out, log, reset=False)
        maps['imports'] = _import_map(meta['registry'].get('imports') or {}, before, reg.get('imports') or {},
                                      {f['name'] for f in p['fighters']})
        files = _own_files(s, p, maps, log)
        for rel in meta.get('deleted') or []:
            q = os.path.join(s.out, rel)
            if os.path.exists(q):
                os.unlink(q)
        report['packs'].append({'name': p['name'], 'path': meta['path'], 'tool': meta.get('tool'),
                                'maps': _jsonable(maps), 'files': files})
    # ---- hand edits to shared files, in priority order
    owner = {}
    for p in plans:
        ed = _shared_edits(s, p, report, owner, prefer_higher, log)
        next(x for x in report['packs'] if x['name'] == p['name'])['shared_edits'] = ed
    shutil.rmtree(old)
    shutil.rmtree(mdir)
    # ---- the project file: the packs' builds after the project's, and what was merged
    builds = list(s.proj.get('builds', []))
    for p in plans:
        for b in p['meta']['builds']:
            nb = copy.deepcopy(b)
            nb['pack'] = p['name']
            builds.append(nb)
    s.proj['builds'] = builds
    s.proj.setdefault('packs', [])
    for x in report['packs']:
        s.proj['packs'].append({'name': x['name'], 'tool': x['tool'], 'maps': x['maps']})
    _write_report(s, report)
    summary = {'clones': [], 'merged': report}
    return s._finish(reg, summary, {'added': [], 'merged': [p['name'] for p in plans]})


def _batches(builds, fighters, stages):
    """as Session._batches, for these records and that build list"""
    names = {f['name']: ('fighter', f) for f in fighters}
    names.update({x['name']: ('stage', x) for x in stages})
    order = [f['name'] for f in fighters] + [x['name'] for x in stages]
    seen, out = set(), []
    for b in builds:
        got = [n for n in b.get('added', []) if n in names and n not in seen]
        if got:
            seen |= set(got)
            out.append(sorted(got, key=order.index))
    out += [[n] for n in order if n not in seen]
    return [[names[n] for n in b] for b in out]


def _keep_old(s, old, moved, reg):
    """the project's own clones' files (not shared ones) put back as they were (a repair's keep)"""
    from .session import _same
    roots = s.data_roots()
    kept = 0
    for top in moved:
        src_top = os.path.join(old, top)
        if not os.path.isdir(src_top):
            continue
        for root, _d, fs in os.walk(src_top):
            for fn in fs:
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, src_top)
                dst = os.path.join(s.out, top, rel)
                data_root = roots.get(top)
                if data_root is not None and os.path.exists(os.path.join(data_root, rel)):
                    continue
                if os.path.exists(dst) and _same(p, dst):
                    continue
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.replace(p, dst)
                kept += 1
    return kept


def _inputs(s, p, log):
    """the files the pack's records name by path: kept where they are when the same file is there, else the pack's
    copies under OUT/merged_inputs/<pack>/"""
    meta = p['meta']
    remap = {}
    for orig, e in meta['inputs'].items():
        src = os.path.join(p['dir'], *e['zip'].split('/'))
        if not e.get('dir') and os.path.exists(orig) and PK._sha1(orig) == e.get('sha1'):
            continue
        if e.get('dir') and os.path.isdir(orig):
            continue
        dst = os.path.join(s.out, INPUTS_DIR, _safe(p['name']), *e['zip'].split('/')[1:])
        if os.path.isdir(src):
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
        remap[orig] = dst
        log('merge: %s: input %s -> %s' % (p['name'], orig, os.path.relpath(dst, s.out)))

    def go(v):
        if isinstance(v, str):
            return remap.get(v, v)
        if isinstance(v, dict):
            return {k: go(x) for k, x in v.items()}
        if isinstance(v, list):
            return [go(x) for x in v]
        return v
    if remap:
        for r in p['fighters']:
            for k in list(r):
                r[k] = go(r[k])


def _safe(name):
    import re
    return re.sub(r'[^A-Za-z0-9_.-]', '_', name)[:60] or 'pack'


# ---------------------------------------------------------------- the id maps a pack needs after its rebuild
def _maps_after_build(s, p):
    """the kind / ui id / cosmetic maps, and its own banks' BINF id and soundlabeltable row maps (from the rebuild)"""
    from . import sound as SND
    maps = copy.deepcopy(p['maps'])
    maps['bank'], maps['row'] = {}, {}
    banks = (p['meta'].get('ids') or {}).get('banks') or {}
    tp = R.first([s.pkg_data, s.data], 'sound/config/soundlabeltable.bin')
    table = SND.Table(open(tp, 'rb').read()) if tp else None
    for key, e in banks.items():
        q = os.path.join(s.out, *key.split('/'))
        if not os.path.exists(q):
            continue
        try:
            _n, nid = SND.binf(open(q, 'rb').read())
        except Exception:                           # noqa: BLE001
            continue
        if e.get('id') is not None:
            maps['bank'][e['id']] = nid
        if e.get('row') is not None and table is not None and table.row_of(nid) is not None:
            maps['row'][e['row']] = table.row_of(nid)
    return maps


def _renumber_imports(p, maps, reg, art_count):
    """the pack's import records with its ids moved: its clones' effect ids (kind) and sound ids (row), article ids
    after the owner's articles before it"""
    imp = copy.deepcopy(p['imports'])
    clones = {f['name'] for f in p['fighters']}
    km, rm = maps['kind'], maps['row']
    for t, rs in (imp.get('effects') or {}).items():
        if t in clones:
            for r in rs:
                k = (r['id'] >> 16) & 0xFF
                r['id'] = (r['id'] & 0xFF00FFFF) | (km.get(k, k) << 16)
    for t, rs in (imp.get('sounds') or {}).items():
        if t in clones:
            for r in rs:
                row = r['id'] >> 16
                r['id'] = (rm.get(row, row) << 16) | (r['id'] & 0xFFFF)
    for a in imp.get('articles') or []:            # after the owner's articles of the packs before it
        if a['owner'] not in clones and a.get('article_id', -1) >= 0:
            a['article_id'] += art_count.get(a['owner'], 0)
    for a in imp.get('articles') or []:
        if a['owner'] not in clones:
            art_count[a['owner']] = art_count.get(a['owner'], 0) + 1
    return imp


def _import_map(authored, before, after, clones):
    """{what: {target: {authored id: new id}}} of the pack's imports into vanilla fighters (by name)"""
    out = {}
    for k, idk in (('motions', 'index'), ('effects', 'id'), ('sounds', 'id')):
        for t, rs in (authored.get(k) or {}).items():
            if t in clones:
                continue
            new = [r for r in (after.get(k) or {}).get(t, [])][len((before.get(k) or {}).get(t, [])):]
            m = {}
            for r in rs:
                hit = next((x for x in new if x['name'] == r['name']), None)
                if hit is not None and hit[idk] != r[idk]:
                    m[r[idk]] = hit[idk]
            if m:
                out.setdefault(k, {})[t] = m
    return out


def _jsonable(maps):
    def go(v):
        if isinstance(v, dict):
            return {str(k): go(x) for k, x in v.items()}
        return v
    return go(maps)


# ---------------------------------------------------------------- own files: ids moved, 3-way
def _own_files(s, p, maps, log):
    meta = p['meta']
    clones = {f['name']: f for f in p['fighters']}
    old_kind = {r['name']: r['kind'] for r in meta['registry']['fighters']}
    old_ui = {r['name']: r['ui_id'] for r in meta['registry']['fighters']}
    stages = {x['name']: x for x in p['stages']}
    old_cos = {x['name']: x['cosmetic'] for x in meta['registry']['stages']}
    stats = {'regenerated': 0, 'merged3': 0, 'authored': 0, 'unchanged': 0}
    tex = {}                                        # texture id block shifts: (lo, hi, delta)
    import add_fighter as AF
    import add_stage as AS
    for n, r in clones.items():
        if r['ui_id'] != old_ui[n]:
            lo = AF.NEW_TEXTURE_IDS + 0x100 * (old_ui[n] - 59)
            tex[(lo, lo + 0x100)] = 0x100 * (r['ui_id'] - old_ui[n])
    for n, x in stages.items():
        if x['cosmetic'] != old_cos[n]:
            lo = AS.NEW_TEXTURE_IDS + 0x10 * (old_cos[n] - S.FIRST_COSMETIC)
            tex[(lo, lo + 0x10)] = 0x10 * (x['cosmetic'] - old_cos[n])
    kind_map = {k: v for k, v in maps['kind'].items() if k != v}
    for key, e in sorted(meta['files'].items()):
        if e['role'] != 'own':
            continue
        dst = os.path.join(s.out, *key.split('/'))
        if not e.get('edited'):
            if os.path.exists(dst):
                stats['regenerated'] += 1
                continue
            # (the rebuild did not make it here: the creator's own, ids moved)
        a = open(os.path.join(p['dir'], 'files', *key.split('/')), 'rb').read()
        bp = os.path.join(p['dir'], 'base', *key.split('/'))
        b = open(bp, 'rb').read() if os.path.exists(bp) else None
        a = _move_ids(key, a, tex, kind_map, maps)
        if b is not None:
            b = _move_ids(key, b, tex, kind_map, maps)
        g = open(dst, 'rb').read() if os.path.exists(dst) else None
        if b is not None and g is not None and len(a) == len(b) == len(g):
            out = _merge3(a, b, g)
            stats['merged3'] += 1
        else:
            out = a
            stats['authored'] += 1
        if g == out:
            stats['unchanged'] += 1
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'wb') as f:
            f.write(out)
    log('merge: %s: own files: %d made again at the new ids, %d edited by its creator merged 3-way, %d taken as the '
        'creator made them (ids moved)' % (p['name'], stats['regenerated'], stats['merged3'], stats['authored']))
    return stats


def _merge3(a, b, g):
    """the creator's bytes (a) where they differ from the authored rebuild (b), else the new rebuild's (g)"""
    try:
        import numpy as np
        aa, bb, gg = (np.frombuffer(x, dtype=np.uint8) for x in (a, b, g))
        return np.where(aa != bb, aa, gg).astype(np.uint8).tobytes()
    except ImportError:
        return bytes(x if x != y else z for x, y, z in zip(a, b, g))


def _move_ids(key, data, tex, kind_map, maps):
    """an own file's ids moved to the pack's new ids, by its type"""
    k = key.lower()
    if k.endswith('.nut') and tex:
        from . import textures as T
        out = bytearray(data)
        for off, t in T.texture_ids(data):
            for (lo, hi), d in tex.items():
                if lo <= t < hi:
                    struct.pack_into('>I', out, off, (t + d) & 0xFFFFFFFF)
                    break
        return bytes(out)
    if '/script/animcmd/' in k and k.endswith('.bin') and (kind_map or maps.get('row') or maps.get('imports')):
        imp = maps.get('imports') or {}
        fx = {a: b for m in (imp.get('effects') or {}).values() for a, b in m.items()}
        snd = {a: b for m in (imp.get('sounds') or {}).values() for a, b in m.items()}
        return _acmd_ids(data, kind_map, {r: n for r, n in maps.get('row', {}).items() if r != n}, fx, snd)
    if k.endswith('.nus3bank') and maps.get('bank'):
        from . import sound as SND
        try:
            name, bid = SND.binf(data)
        except Exception:                           # noqa: BLE001
            return data
        if bid in maps['bank'] and maps['bank'][bid] != bid:
            return SND.set_binf(data, name, maps['bank'][bid])
    return data


def _acmd_ids(data, kind_map, row_map, fx_exact=None, snd_exact=None):
    """ACMD ids moved: the pack's own effect ids (kind byte) and sound ids (row), the ids of what it imported into
    vanilla fighters (exactly: an effect entry / sound label numbered after a pack before it)"""
    fx_exact, snd_exact = fx_exact or {}, snd_exact or {}
    import re
    import tempfile
    import acmd
    if data[:4] != b'ACMD' or data[4] != 0:
        return data
    fd, tmp = tempfile.mkstemp(suffix='.bin')
    os.close(fd)
    try:
        open(tmp, 'wb').write(data)
        try:
            f = acmd.ACMDFile.load(tmp)
        except SystemExit:
            return data
    finally:
        os.unlink(tmp)
    if f.encode() != data:
        return data
    for cmds in f.scripts.values():
        for c in cmds:
            fx = re.search('graphic|effect', c.name, re.I)
            words = c.name.lower().split('_')
            snd = 'se' in words or any('sound' in w for w in words)
            for i, v in enumerate(c.params):
                if c.kind(i) == 1 or not isinstance(v, int):
                    continue
                if fx and v in fx_exact:
                    c.params[i] = fx_exact[v]
                elif snd and v in snd_exact:
                    c.params[i] = snd_exact[v]
                elif fx and v >> 24 in (3, 4) and (v >> 16) & 0xFF in kind_map:
                    c.params[i] = (v & 0xFF00FFFF) | (kind_map[(v >> 16) & 0xFF] << 16)
                elif snd and v >> 16 in row_map:
                    c.params[i] = (row_map[v >> 16] << 16) | (v & 0xFFFF)
    return f.encode()


# ---------------------------------------------------------------- hand edits to shared files
def _shared_edits(s, p, report, owner, prefer_higher, log):
    meta = p['meta']
    done, conflicts, skipped = [], [], []
    for key, e in sorted(meta['files'].items()):
        if e['role'] != 'shared_edit':
            continue
        a_path = os.path.join(p['dir'], 'files', *key.split('/'))
        b_path = os.path.join(p['dir'], 'base', *key.split('/'))
        top, rel = key.split('/', 1)
        dst = os.path.join(s.out, *key.split('/'))
        cur_path = dst if os.path.exists(dst) else os.path.join(s.data_roots().get(top, s.data), *rel.split('/'))
        a, b, c = (open(x, 'rb').read() for x in (a_path, b_path, cur_path))
        kind = e.get('kind') or PK.shared_kind(rel)
        try:
            if kind == 'param':
                out, units, bad = _param3(a, b, c, rel, p['maps'])
            elif kind == 'msbt':
                out, units, bad = _msbt3(a, b, c)
            elif kind == 'acmd':
                out, units, bad = _acmd3(a, b, c)
            else:
                out, units, bad = _bytes3(a, b, c)
        except Exception as ex:                    # noqa: BLE001 (a file the readers refuse)
            out, units, bad = None, [], ['not read (%s)' % ex]
        if out is None:
            skipped.append('%s: %s' % (key, '; '.join(bad)))
            continue
        clash = []
        for u in units:
            prev = owner.get((key, u))
            if prev and prev != p['name']:
                clash.append(u)
        real = [u for u in bad if not u.startswith('not ')]
        if real or clash:
            msg = '%s: %s: edited by %s too (%s)' % (p['name'], key, ', '.join(sorted({owner.get((key, u)) for u in clash}
                                                                                       if clash else {'the merge'})),
                                                    ', '.join(map(str, (real + clash)[:5])))
            if not prefer_higher:
                raise MergeError('a conflicting hand edit: %s. Merge with "the higher pack wins" to keep the first '
                                 'one\'s' % msg)
            conflicts.append(msg)
            continue
        for u in units:
            owner[(key, u)] = p['name']
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'wb') as f:
            f.write(out)
        done.append('%s (%d unit(s))' % (key, len(units)))
    for x in done:
        log('merge: %s: hand edit carried: %s' % (p['name'], x))
    for x in skipped:
        log('merge: %s: WARNING: hand edit not carried: %s' % (p['name'], x))
    for x in conflicts:
        log('merge: %s: conflict, the higher pack\'s kept: %s' % (p['name'], x))
    return {'carried': done, 'not_carried': skipped, 'conflicts': conflicts}


def _bytes3(a, b, c):
    if not len(a) == len(b) == len(c):
        return None, [], ['not the same size as the merged file (only same-size binary files are merged)']
    units = [i for i in range(len(a)) if a[i] != b[i]]
    bad = ['byte 0x%X' % i for i in units if c[i] != b[i] and c[i] != a[i]]
    return _merge3(a, b, c), units, bad


def _msbt3(a, b, c):
    import msbt
    ma, mb, mc = msbt.Msbt(a), msbt.Msbt(b), msbt.Msbt(c)
    tb = {lab: mb.text(lab) for lab in mb.labels}
    tc = {lab: mc.text(lab) for lab in mc.labels}
    units, bad = [], []
    for lab in ma.labels:
        t = ma.text(lab)
        if tb.get(lab) == t:
            continue
        units.append(lab)
        if lab in tc and tc[lab] != tb.get(lab) and tc[lab] != t:
            bad.append(lab)
            continue
        mc.set(lab, t)
    return mc.build(), units, bad


def _acmd3(a, b, c):
    import tempfile
    import acmd

    def load(d):
        fd, tmp = tempfile.mkstemp(suffix='.bin')
        os.close(fd)
        try:
            open(tmp, 'wb').write(d)
            return acmd.ACMDFile.load(tmp)
        finally:
            os.unlink(tmp)
    fa, fb, fc = load(a), load(b), load(c)

    def enc(cmds):
        return b''.join(x.encode() for x in cmds) if cmds is not None else None
    units, bad = [], []
    for h, cmds in fa.scripts.items():
        ea, eb = enc(cmds), enc(fb.scripts.get(h))
        if ea == eb:
            continue
        units.append('script 0x%08X' % h)
        ec = enc(fc.scripts.get(h))
        if ec is not None and ec != eb and ec != ea:
            bad.append('script 0x%08X' % h)
            continue
        fc.scripts[h] = cmds
    return fc.encode(), units, bad


# parameter files keyed by: kind (fighter tables), character id (ui databases), cosmetic id (stage databases)
PARAM_KEYS = {'kind': ('fighter/fighter_param', 'ai/fighter_ai', 'simple/simple_character_db', 'sound/audience_ouen'),
              'ui_id': ('ui/ui_character_db', 'ui/ui_layout_db', 'ui/ui_skill_db', 'ui/ui_sound_call_voice_db'),
              'cosmetic': ('ui/ui_stage_db', 'ui/ui_sound_db')}


def _param3(a, b, c, rel, maps):
    import s4param
    ia, ib, ic = s4param.parse(a), s4param.parse(b), s4param.parse(c)
    r = rel.replace('\\', '/')[len('param/'):]
    space = next((k for k, pre in PARAM_KEYS.items() if r.startswith(pre)), None)
    km = maps.get(space, {}) if space else {}
    if len(ia) != len(ib) or len(ic) != len(ib):
        return None, [], ['not the same layout as the merged file']
    units, bad = [], []
    for n, (xa, xb, xc) in enumerate(zip(ia, ib, ic)):
        if isinstance(xa, list) and xa[0] == 'group':
            if not (isinstance(xb, list) and isinstance(xc, list)) or len(xa[2]) != len(xb[2]):
                return None, [], ['not the same layout as the merged file (group %d)' % n]
            keys_c = {}
            for j, e in enumerate(xc[2]):
                keys_c.setdefault(e[0][1], j)
            for j, (ea, eb) in enumerate(zip(xa[2], xb[2])):
                if ea == eb:
                    continue
                key = eb[0][1]
                if key in km:
                    jc = keys_c.get(km[key])
                elif j < len(xc[2]) and xc[2][j][0][1] == key:
                    jc = j
                else:
                    jc = keys_c.get(key)
                if jc is None:
                    bad.append('not found: entry %r of group %d' % (key, n))
                    continue
                ec = xc[2][jc]
                for fi, (va, vb) in enumerate(zip(ea, eb)):
                    if va == vb or fi >= len(ec):
                        continue
                    if fi == 0 and key in km:
                        continue                    # the key itself (an id the merge moved)
                    u = (n, key, fi)
                    units.append(u)
                    if ec[fi] != vb and ec[fi] != va:
                        bad.append('group %d entry %r field %d' % u)
                        continue
                    ec[fi] = va
        elif xa != xb:
            units.append((n,))
            if xc != xb and xc != xa:
                bad.append('value %d' % n)
                continue
            ic[n] = xa
    return s4param.build(ic, c[:8]), units, bad


# ---------------------------------------------------------------- the report
def _write_report(s, report):
    lines = ['Sm4shCloneTool merge report', '=' * 40, '']
    for x in report['packs']:
        m = x['maps']
        lines.append('%s (made with Sm4shCloneTool %s): %s' % (x['name'], x['tool'], x['path']))
        for what in ('kind', 'ui_id', 'cosmetic', 'stage_kind'):
            ch = {k: v for k, v in m.get(what, {}).items() if str(k) != str(v)}
            if ch:
                lines.append('  %-10s %s' % (what, ', '.join('%s -> %s' % (
                    _fmt(what, k), _fmt(what, v)) for k, v in sorted(ch.items(), key=lambda kv: int(kv[0])))))
        for what in ('bank', 'row'):
            ch = {k: v for k, v in m.get(what, {}).items() if str(k) != str(v)}
            if ch:
                lines.append('  sound %-4s %s' % (what, ', '.join('%s -> %s' % kv for kv in sorted(ch.items()))))
        for k, ts in (m.get('imports') or {}).items():
            for t, mm in ts.items():
                lines.append('  %s of %s: %s' % (k, t, ', '.join('0x%X -> 0x%X' % (int(a), b) for a, b in mm.items())))
        f = x['files']
        lines.append('  own files: %d made again at the new ids, %d merged 3-way, %d taken as made (ids moved)'
                     % (f['regenerated'], f['merged3'], f['authored']))
        ed = x.get('shared_edits') or {}
        for what in ('carried', 'not_carried', 'conflicts'):
            for y in ed.get(what) or []:
                lines.append('  hand edit %s: %s' % (what.replace('_', ' '), y))
        lines.append('  check: MSC scripts and CPU AI files keep the numbers they were written with (a moved kind, '
                     'motion, article or sound id there is not rewritten)')
        lines.append('')
    open(os.path.join(s.out, 'merge_report.txt'), 'w').write('\n'.join(lines) + '\n')
    json.dump(report, open(os.path.join(s.out, 'merge_report.json'), 'w'), indent=1, sort_keys=True, default=str)


def _fmt(what, v):
    v = int(v)
    return '0x%X' % v if what != 'ui_id' else str(v)
