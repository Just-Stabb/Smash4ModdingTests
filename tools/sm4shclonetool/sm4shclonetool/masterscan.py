"""(2.2) The master scan: what an executable (and the patches applied over it) already uses, read only. Phase 0 of
merging (docs/sm4shclonetool.md "Master executable and patch packs").

The master in any form:
  - a cross_f.rpx (vanilla, patched by this tool, or modified by anything else);
  - a vanilla cross_f.rpx + Cemu graphic pack(s) (a pack folder, a graphicPacks folder or INSTALL_TO_cemu/);
  - a vanilla cross_f.rpx + an Aroma .patch file (this tool's format 1);
  - a vanilla cross_f.rpx + an SD folder (INSTALL_TO_sd/, or an SD card's root: wiiu/sm4shclonetool/*.patch).
The patches are applied in memory as their loaders would (the Aroma file with its cave at its link base, so it reads
like the patched rpx; a Cemu group's cave where Cemu puts caves, 0x01800000, the next groups after it, 64 KB apart).

The report (scan(): a dict; text(): the same for people):
  - changed words against the game's v288 executable (per section; the .text ones classified: a branch into the
    game / into new code, the same instruction with another immediate, a lis pointing into new code, other);
  - grown sections, the text region, changed relocations, the code areas (nonzero words past the game's code, by
    64 KB block, with the standard area each falls in: areas.py);
  - the tool's hook sites (sitecat.py) that are already taken, and how (b / bl / a far jump, the target);
  - the known expansions decoded: fighter kinds (count, capacity, tables, character rows, save-record range), weapon
    kinds (capacity, the used entries), stage kinds / cosmetic rows, motion tables grown per vanilla fighter: what is
    used and the next free ids;
  - this tool's markers and registries found (the patched rpx's marker, a 2.2 Aroma file's meta, a 2.2 Cemu pack's
    sm4shclonetool_pack.json).
The vanilla reference: the v288 file given (--vanilla), else, for an executable this tool patched, its own vanilla view
(the marker's originals), else the master itself when it is vanilla.
"""
import os
import struct

from . import _paths  # noqa: F401
from . import areas as AR
from . import exe as X
from . import sitecat as SC
from .rpx import Rpx, sha1_file

BLOCK = 0x10000
SCAN_CAVE = 0x01800000                          # where a Cemu group's cave is put for the scan: Cemu's code cave
                                                # area (its hooks are `ba` / `bla`, absolute below 0x02000000)


class ScanError(Exception):
    pass


def _sx(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def _bt(addr, w):
    return SC._bt(addr, w)


def _is_far(read, a):
    try:
        return SC._far({a + 4 * i: read(a + 4 * i) for i in range(4)}, a)
    except (KeyError, TypeError):
        return None


class Image:
    """the master's memory: an rpx's loaded sections, with the words patches write over it (overlay)"""

    def __init__(self, x):
        self.x = x
        self.overlay = {}
        self.cave_words = {}                    # overlay words outside the rpx's sections (a patch's cave)

    def read(self, a):
        if a in self.overlay:
            return self.overlay[a]
        try:
            return self.x.r32(a)
        except KeyError:
            return self.cave_words.get(a)

    def put(self, a, w):
        if self.x.has(a):
            self.overlay[a] = w & 0xFFFFFFFF
        else:
            self.cave_words[a] = w & 0xFFFFFFFF


# ---------------------------------------------------------------- loading the patches
def _patch_files(path):
    """the .patch files of a path: the file itself, or an SD folder's wiiu/sm4shclonetool/*.patch"""
    if os.path.isfile(path):
        return [path]
    for d in (os.path.join(path, 'wiiu', 'sm4shclonetool'), path):
        if os.path.isdir(d):
            fs = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith('.patch'))
            if fs:
                return fs
    return []


def kind_of_input(path):
    """'aroma' (a .patch file), 'sd' (a folder with .patch files), 'cemu' (a folder with a rules.txt under it)"""
    from . import cemupack as CP
    if os.path.isfile(path):
        if path.lower().endswith('.patch'):
            return 'aroma'
        raise ScanError('%s: not a .patch file (give an Aroma .patch, an SD folder or a Cemu pack folder)' % path)
    if not os.path.isdir(path):
        raise ScanError('%s does not exist' % path)
    if _patch_files(path):
        return 'sd'
    if CP.find_packs(path):
        return 'cemu'
    raise ScanError('%s: no .patch file (wiiu/sm4shclonetool/) and no graphic pack (rules.txt) in it' % path)


def _apply_patch_file(img, path, src):
    """an Aroma / SD .patch over the image, its cave at its link base (as the patched rpx would have it)"""
    from . import patchset as PS
    ps = PS.read_plugin(open(path, 'rb').read())
    link = getattr(ps, 'link', PS.LINK)
    bad = [s for s in ps.sites if img.read(s['addr']) not in (s['orig'], None)]
    src['link'] = link
    src['titles'] = ['%016X' % t for t in ps.titles]
    src['sites'] = len(ps.sites)
    src['cave'] = len(ps.blob)
    src['meta'] = {k: v for k, v in ps.meta.items() if k != 'registry'}
    src['registry'] = ps.meta.get('registry')
    src['originals_differ'] = len(bad)
    blob = ps.blob
    for i in range(0, len(blob), 4):
        img.put(link + i, struct.unpack_from('>I', blob, i)[0])
    for s in ps.sites:
        img.put(s['addr'], PS.site_word(s['new'], s['kind'], 0, s['addr']))
    return ps


def _apply_cemu(img, folder, src, at):
    from . import cemupack as CP
    p = CP.read_pack(folder)
    src['name'] = p['rules'].get('name') or os.path.basename(folder)
    src['notes'] = list(p['notes'])
    src['groups'] = []
    src['registry'] = (p['registry'] or {}).get('registry')
    secs = [(s[3], s[3] + len(img.x.data(i))) for i, s in enumerate(img.x.secs) if i in img.x.loadable()]
    for g in p['groups']:
        words, notes = g.evaluate(at, secs)
        src['notes'] += notes
        n = 0
        for a, by in words.items():
            old = img.read(a)
            base = old if old is not None else 0
            w = 0
            for k, b in enumerate(by):
                b = (base >> (24 - 8 * k)) & 0xFF if b is None else b
                w = (w << 8) | b
            img.put(a, w)
            n += 1
        src['groups'].append({'group': g.name, 'moduleMatches': ['0x%08X' % m for m in g.matches], 'cave': at,
                              'cave_size': g.cave_size, 'words': n})
        at = (at + max(g.cave_size, 4) + BLOCK - 1) & ~(BLOCK - 1)
    return at


# ---------------------------------------------------------------- the scan
def scan(master, patches=(), vanilla=None, log=None):
    """the report (a dict) of master (an rpx path) with patches (paths: .patch / SD folder / Cemu pack folder)
    applied over it; vanilla: the game's v288 cross_f.rpx (the reference)"""
    say = log or (lambda _s: None)
    info = X.inspect(master)
    rep = {'master': {'path': os.path.abspath(master), 'sha1': info['sha1'], 'state': info['state'],
                      'v288': bool(info.get('v288'))},
           'patches': [], 'notes': [], 'markers': []}
    mx = Rpx(master)
    # the reference
    if vanilla:
        vx = Rpx(vanilla)
        vinfo = X.inspect(vanilla)
        if vinfo['state'] != 'vanilla':
            raise ScanError('the vanilla reference %s is not vanilla (%s)' % (vanilla, vinfo['state']))
        rep['vanilla'] = {'path': os.path.abspath(vanilla), 'sha1': vinfo['sha1'], 'v288': bool(vinfo.get('v288')),
                          'how': 'the file given'}
    elif info['state'] == 'patched':
        vx = X.vanilla_view(master)[0]
        rep['vanilla'] = {'how': 'the master\'s own vanilla view (its marker\'s originals)'}
    elif info['state'] == 'vanilla':
        vx = Rpx(master)
        rep['vanilla'] = {'how': 'the master itself (vanilla)', 'v288': bool(info.get('v288'))}
    else:
        raise ScanError('the master is modified by something else: give the game\'s v288 cross_f.rpx as the vanilla '
                        'reference (--vanilla)')
    if not rep['vanilla'].get('v288', True) and rep['vanilla'].get('how') == 'the file given':
        rep['notes'].append('the vanilla reference is not the v288 executable Nintendo ships (its words decide)')
    img = Image(mx)
    # the marker of this tool in the rpx
    m = X.find_marker(mx)
    if m:
        base, rec = m
        reg = rec['registry']
        rep['markers'].append({'where': 'rpx marker at 0x%08X' % base, 'tool': rec.get('tool'), 'registry': reg,
                               'code_space': [base, rec['end']]})
    # the patches
    cave_at = SCAN_CAVE
    for p in patches:
        k = kind_of_input(p)
        src = {'path': os.path.abspath(p), 'kind': k}
        if k in ('aroma', 'sd'):
            files = _patch_files(p)
            blobs = {open(f, 'rb').read() for f in files}
            src['files'] = [os.path.basename(f) for f in files]
            if len(blobs) > 1:
                rep['notes'].append('%s: its %d .patch files differ (one per title): the first is scanned'
                                    % (p, len(files)))
            _apply_patch_file(img, files[0], src)
        else:
            from . import cemupack as CP
            src['packs'] = []
            for f in CP.find_packs(p):
                one = {'path': f}
                cave_at = _apply_cemu(img, f, one, cave_at)
                src['packs'].append(one)
                if one.get('registry'):
                    rep['markers'].append({'where': 'Cemu pack %s (%s)' % (one['name'], 'sm4shclonetool_pack.json'),
                                           'tool': None, 'registry': one['registry']})
            src['registry'] = None
        if src.get('registry'):
            rep['markers'].append({'where': '%s meta (%s)' % (k, os.path.basename(p)),
                                   'tool': (src.get('meta') or {}).get('tool'), 'registry': src['registry']})
        elif k in ('aroma', 'sd'):
            rep['notes'].append('%s: made before 2.2 (no registry in its meta): its clones are known by name only (%s)'
                                % (os.path.basename(p), ', '.join((src.get('meta') or {}).get('fighters') or []) or
                                   'none'))
        rep['patches'].append(src)
        say('scan: %s applied (%s)' % (p, k))
    # ---- the diff against the reference
    rep.update(_diff(vx, mx, img))
    # ---- the hook sites
    cat = SC.build(vx, say)
    rep['sites'] = _sites(cat, img, vx)
    rep['expansions'] = _expansions(img, vx)
    rep['empty'] = not rep['changed']['total'] and not rep['code_areas'] and not rep['markers']
    return rep


def _rela(x):
    """{offset: (type, target)} of the ADDR16_LO / HA relocations (types 4, 6) of an Rpx, as it is in memory"""
    out = {}
    for i in x.reloc_sections():
        s = x.secs[i]
        sym = bytes(x.data(s[6]))
        dat = bytes(x.data(i))
        for o in range(0, len(dat), 12):
            off, inf, add = struct.unpack('>IIi', dat[o:o + 12])
            typ = inf & 255
            if typ in (4, 6):
                val = struct.unpack('>I', sym[16 * (inf >> 8) + 4:16 * (inf >> 8) + 8])[0]
                out[off & ~3] = (typ, (val + add) & 0xFFFFFFFF)
    return out


def _diff(vx, mx, img):
    out = {'sections': [], 'changed': {}, 'relocs_changed': 0}
    vsecs = {vx.secs[i][3]: i for i in vx.loadable()}
    total = 0
    text_changes = []
    data_changes = 0
    vend = X.VANILLA_TEXT_END
    for i in mx.loadable():
        addr = mx.secs[i][3]
        md = bytes(mx.data(i))
        vi = vsecs.get(addr)
        vd = bytes(vx.data(vi)) if vi is not None else b''
        n = min(len(md), len(vd))
        changed = []
        step = 0x1000
        for o in range(0, n, step):
            if md[o:o + step] != vd[o:o + step]:
                for q in range(o, min(o + step, n), 4):
                    if md[q:q + 4] != vd[q:q + 4]:
                        changed.append(addr + q)
        # the patches' words over this section
        for a, w in img.overlay.items():
            if addr <= a < addr + len(md) and a not in changed:
                try:
                    if w != vx.r32(a):
                        changed.append(a)
                except KeyError:
                    pass
        changed = sorted({a for a in changed if a < addr + n})
        grown = len(md) - len(vd)
        if changed or grown:
            name = _sec_name(mx, i)
            out['sections'].append({'name': name, 'addr': addr, 'size': len(md), 'vanilla_size': len(vd),
                                    'changed_words': len(changed), 'grown': max(grown, 0)})
        total += len(changed)
        if mx.secs[i][2] & 4:
            text_changes += changed
        else:
            data_changes += len(changed)
    out['text_end'], out['vanilla_text_end'] = mx.text_end(), vx.text_end()
    out['text_region'], out['vanilla_text_region'] = mx.text_region(), vx.text_region()
    # changed relocations (by entry)
    n = 0
    for i in vx.reloc_sections():
        try:
            a, b = bytes(vx.data(i)), bytes(mx.data(i))
        except (IndexError, KeyError):
            continue
        n += sum(1 for o in range(0, min(len(a), len(b)), 12) if a[o:o + 12] != b[o:o + 12])
    out['relocs_changed'] = n
    # the .text changes classified
    cls = {'branch_game': 0, 'branch_new': 0, 'branch_other': 0, 'immediate': 0, 'pair_new': 0, 'other': 0}
    for a in text_changes:
        if a >= vend:
            continue
        w, v = img.read(a), vx.r32(a)
        if w >> 26 == 18:
            t = _bt(a, w)
            cls['branch_game' if 0x02000000 <= t < vend else 'branch_new' if t >= vend or t < 0x02000000 and w & 2
                else 'branch_other'] += 1
        elif w >> 26 == v >> 26 and (w ^ v) >> 16 == 0:
            cls['immediate'] += 1
        elif w >> 26 == 15 and ((w & 0xFFFF) << 16) >= (vend & 0xFFFF0000):
            cls['pair_new'] += 1
        else:
            cls['other'] += 1
    out['changed'] = dict(total=sum(1 for a in text_changes if a < vend) + data_changes,
                          text=sum(1 for a in text_changes if a < vend), data=data_changes, **cls)
    # code past the game's code: the grown .text and the patches' caves
    words = {}
    ti = mx.text_index()
    tbase = mx.secs[ti][3]
    td = bytes(mx.data(ti))
    for o in range((vend - tbase + 3) & ~3, len(td), 4):
        if td[o:o + 4] != b'\0\0\0\0':
            words[tbase + o] = True
    for a, w in list(img.overlay.items()) + list(img.cave_words.items()):
        if (a >= vend or a < 0x02000000) and w:
            words[a] = True
    blocks = {}
    for a in words:
        blocks.setdefault(a & ~(BLOCK - 1), []).append(a)
    out['code_areas'] = []
    for b in sorted(blocks):
        ws = sorted(blocks[b])
        out['code_areas'].append({'block': b, 'first': ws[0], 'last': ws[-1] + 4, 'words': len(ws),
                                  'area': AR.area_of(ws[0]), 'memory': 'emulator / plugin' if b < 0x02000000 else 'code'})
    return out


def _sec_name(x, i):
    try:
        shstr = struct.unpack('>H', bytes(x.d[0x32:0x34]))[0]
        names = bytes(x.data(shstr))
        o = x.secs[i][0]
        return names[o:names.index(b'\0', o)].decode()
    except Exception:                           # noqa: BLE001
        return 'section %d' % i


def _sites(cat, img, vx):
    vend = X.VANILLA_TEXT_END
    taken, parts = [], {}
    for c in cat:
        a = c['addr']
        w = img.read(a)
        p = parts.setdefault(c['part'], [0, 0])
        p[1] += 1
        if w is None or w == c['vanilla']:
            continue
        p[0] += 1
        e = {'addr': a, 'part': c['part'], 'shape': c['shape'], 'name': c['name'], 'word': w, 'vanilla': c['vanilla']}
        far = _is_far(img.read, a) if c['shape'] == 'D' else None
        if far is not None:
            e['how'], e['target'] = 'far jump', far
        elif w >> 26 == 18:
            t = _bt(a, w)
            e['how'] = ('ba' if w & 2 else 'b') + ('l' if w & 1 else '')
            e['target'] = t
            if c['vanilla'] >> 26 == 18 and _bt(a, c['vanilla']) == t:
                e['how'] += ' (the game\'s target)'
        elif w >> 26 == c['vanilla'] >> 26 and (w ^ c['vanilla']) >> 16 == 0:
            e['how'], e['value'] = 'immediate', _sx(w)
        else:
            e['how'] = 'changed'
        if 'target' in e:
            t = e['target']
            e['into'] = 'game' if 0x02000000 <= t < vend else AR.name(AR.area_of(t)) if AR.area_of(t) is not None \
                else 'plugin / emulator memory' if t < 0x02000000 else 'other'
            e['tool_shape'] = (c['shape'] in ('A', 'B') and e['how'] in ('b', 'bl', 'ba', 'bla') and
                               bool(w & 1) == (c['shape'] == 'B')) or (c['shape'] == 'D' and far is not None) or \
                (c['shape'] == 'C' and e['how'].startswith('bl'))
        taken.append(e)
    hooks = [e for e in taken if e['shape'] in SC.HOOK_SHAPES]
    return {'catalogue': len(cat), 'taken': taken, 'hooks_taken': len(hooks),
            'hooks_total': sum(1 for c in cat if c['shape'] in SC.HOOK_SHAPES),
            'parts': {k: {'taken': v[0], 'total': v[1]} for k, v in sorted(parts.items())}}


def _expansions(img, vx):
    import kind_expand as K
    import stage_slot_cave as SS
    import weapon_expand as W
    r = img.read
    out = {}
    # fighter kinds
    count = _sx(r(K.IMMEDIATES[0][0]))
    cap = next(_sx(r(a)) for a, _o, _n, which in K.IMMEDIATES if which == 'cap')
    rows = _sx(r(K.CHR_COUNT_SITE))
    lis, add = K.TABLES['lower'][2]
    tbl = ((r(lis[0]) & 0xFFFF) << 16) + _sx(r(add[0])) & 0xFFFFFFFF
    k = {'count': count, 'capacity': cap, 'added': count - K.OLD_N, 'next_kind': count,
         'character_rows': rows, 'added_ids': rows - K.CHR_COUNT, 'next_ui_id': K.FIRST_UI + rows - K.CHR_COUNT,
         'name_table': tbl, 'name_table_moved': tbl != K.TABLES['lower'][0], 'spare': cap - count}
    far = _is_far(r, K.SAVE_RECORD_HOOK)
    if far is not None:
        cmps = []
        for i in range(16):
            w = r(far + 4 * i)
            if w is not None and w >> 26 == 10 and (w >> 16) & 31 == 4:
                cmps.append(w & 0xFFFF)
        if len(cmps) >= 2:
            k['save_records'] = {'first': cmps[0], 'end': cmps[1]}
    if count != K.OLD_N:
        k['names'] = []
        for kk in range(K.OLD_N, min(count, K.OLD_N + 0x100)):
            try:
                p = r(tbl + 4 * kk)
                k['names'].append(_cstr(r, p))
            except Exception:                   # noqa: BLE001
                k['names'].append(None)
    out['kinds'] = k
    # weapon kinds
    wcap = -_sx(r(W.BOUND))
    wk = {'capacity': wcap, 'vanilla': W.OLD_N, 'next_kind': W.OLD_N, 'used': 0}
    if wcap != W.OLD_N:
        try:
            rel = _rela(vx)
            owner = dict(W.NAME_TABLES)['owner']
            sites = sorted(a for a, (typ, t) in rel.items() if t == owner)
            his = [a for a in sites if rel[a][0] == 6]
            los = [a for a in sites if rel[a][0] == 4]
            if his and los:
                t = ((r(his[0]) & 0xFFFF) << 16) + _sx(r(los[0])) & 0xFFFFFFFF
                fill = r(t)
                used = [kk for kk in range(W.OLD_N, wcap) if r(t + 4 * kk) != fill]
                wk.update(owner_table=t, used=len(used), next_kind=(max(used) + 1) if used else W.OLD_N,
                          owners=sorted({_cstr(r, r(t + 4 * kk)) for kk in used}))
        except Exception as e:                  # noqa: BLE001 (a table the scan can't follow)
            wk['note'] = 'the owner table was not followed: %s' % e
    out['weapons'] = wk
    # stage kinds and cosmetic rows
    n = _sx(r(SS.GROUPS['kinds'][0]))
    cos = _sx(r(SS.GROUPS['names'][1]))
    out['stages'] = {'kinds': n, 'vanilla_kinds': SS.KIND_COUNT, 'added': (n - SS.KIND_COUNT) // 2, 'next_kind': n,
                     'cosmetic_rows': cos, 'next_cosmetic': 0x38 + cos - SS.COSMETIC_COUNT,
                     'table': ((r(47316384) & 0xFFFF) << 16) + _sx(r(47316392)) & 0xFFFFFFFF}
    # motion tables of vanilla fighters
    from . import motion_exe as ME
    from . import roster as R
    mo = {}
    for kk in range(3, 0x3A):
        try:
            desc = ME.vanilla_descriptor(vx.r32, kk)
            minfo = vx.r32(desc + 4)
        except Exception:                       # noqa: BLE001
            continue
        if r(minfo + 4) != vx.r32(minfo + 4) or r(minfo) != vx.r32(minfo):
            mo[R.KINDS[kk]] = {'count': r(minfo + 4), 'vanilla': vx.r32(minfo + 4), 'table': r(minfo)}
    out['motions'] = mo
    return out


def _cstr(read, a):
    out = b''
    while len(out) < 64:
        w = read((a + len(out)) & ~3)
        if w is None:
            break
        b = w.to_bytes(4, 'big')[(a + len(out)) & 3:]
        for c in b:
            if c == 0:
                return out.decode('latin1')
            out += bytes([c])
    return out.decode('latin1')


# ---------------------------------------------------------------- the report as text
def text(rep):
    L = []
    m = rep['master']
    L.append('Master: %s (%s%s, SHA-1 %s)' % (m['path'], m['state'], ', v288' if m.get('v288') else '', m['sha1']))
    for p in rep['patches']:
        if p['kind'] in ('aroma', 'sd'):
            L.append('  + %s %s: %d game words, a %d byte cave at 0x%08X (%s; titles %s)%s' % (
                p['kind'], p['path'], p['sites'], p['cave'], p['link'], (p.get('meta') or {}).get('tool') or '?',
                ', '.join(p['titles']), '; %d original word(s) differ from the master' % p['originals_differ']
                if p['originals_differ'] else ''))
        else:
            for one in p['packs']:
                L.append('  + Cemu pack %s (%s): %s' % (one['name'], one['path'], '; '.join(
                    '[%s] %d words, cave 0x%X bytes at 0x%08X, moduleMatches %s' % (
                        g['group'], g['words'], g['cave_size'], g['cave'], ', '.join(g['moduleMatches']))
                    for g in one['groups']) or 'no patch group'))
                L += ['      note: ' + n for n in one['notes'][:10]]
    L.append('Vanilla reference: %s' % rep['vanilla'].get('path', rep['vanilla']['how']))
    if rep.get('empty'):
        L.append('')
        L.append('Nothing: every word is the game\'s (no change, no code past the game\'s, no marker).')
    c = rep['changed']
    L += ['', 'Changed words: %d (.text %d: %d branches into the game, %d into new code, %d other branches, %d '
          'immediates, %d lis into new code, %d other; data %d)' % (
              c['total'], c['text'], c['branch_game'], c['branch_new'], c['branch_other'], c['immediate'],
              c['pair_new'], c['other'], c['data'])]
    for s in rep['sections']:
        L.append('  %-14s 0x%08X: %d changed words%s' % (s['name'], s['addr'], s['changed_words'],
                                                       ', grown by 0x%X bytes' % s['grown'] if s['grown'] else ''))
    L.append('Code section ends 0x%08X (the game\'s 0x%08X); text region 0x%X (0x%X); %d relocation(s) changed' % (
        rep['text_end'], rep['vanilla_text_end'], rep['text_region'], rep['vanilla_text_region'],
        rep['relocs_changed']))
    if rep['code_areas']:
        L.append('Code past the game\'s (by 64 KB block):')
        for a in rep['code_areas']:
            L.append('  0x%08X: %d words, 0x%08X-0x%08X (%s)' % (a['block'], a['words'], a['first'], a['last'],
                                                               'area %s' % AR.name(a['area']) if a['area'] is not None
                                                               else 'the emulator\'s / plugin\'s memory (a cave)'
                                                               if a['block'] < 0x02000000 else
                                                               'outside the standard areas'))
    s = rep['sites']
    L += ['', 'This tool\'s sites: %d of %d hooks taken, %d words of %d changed' % (
        s['hooks_taken'], s['hooks_total'], len(s['taken']), s['catalogue'])]
    for k, v in s['parts'].items():
        L.append('  %-18s %d of %d' % (k, v['taken'], v['total']))
    for e in s['taken']:
        if e['shape'] not in SC.HOOK_SHAPES:
            continue
        L.append('  0x%08X %-2s %-36s %s%s%s' % (
            e['addr'], e['shape'], e['name'] or e['part'], e['how'],
            ' -> 0x%08X (%s)' % (e['target'], e['into']) if 'target' in e else '',
            '' if e.get('tool_shape', True) else ' [not this tool\'s shape]'))
    x = rep['expansions']
    k = x['kinds']
    L += ['', 'Fighter kinds: %d (0x%X; the game\'s 0x41), capacity 0x%X (%d spare), %d added; next kind 0x%X; '
          'character rows %d (%d new ids): next character id %d%s%s' % (
              k['count'], k['count'], k['capacity'], k['spare'], k['added'], k['next_kind'], k['character_rows'],
              k['added_ids'], k['next_ui_id'], '; name table 0x%08X' % k['name_table'] if k['name_table_moved'] else '',
              '; save records for ids %d-%d' % (k['save_records']['first'], k['save_records']['end'] - 1)
              if k.get('save_records') else '')]
    if k.get('names'):
        L.append('  added kinds: %s' % ', '.join('0x%X %s' % (0x41 + i, n) for i, n in enumerate(k['names'])))
    w = x['weapons']
    L.append('Weapon kinds: capacity 0x%X (the game\'s 0x%X)%s%s' % (
        w['capacity'], w['vanilla'], ', %d used, next 0x%X' % (w['used'], w['next_kind']) if 'owner_table' in w else '',
        ' (%s)' % w['note'] if w.get('note') else ''))
    st = x['stages']
    L.append('Stage kinds: 0x%X (the game\'s 0x%X: %d stage(s) added), next kind 0x%X; cosmetic rows %d: next cosmetic '
             'id 0x%X' % (st['kinds'], st['vanilla_kinds'], st['added'], st['next_kind'], st['cosmetic_rows'],
                          st['next_cosmetic']))
    for f, v in sorted(x['motions'].items()):
        L.append('Motion table of %s: %d motions (the game\'s %d)' % (f, v['count'], v['vanilla']))
    L.append('')
    if rep['markers']:
        L.append('Registries found:')
        for mk in rep['markers']:
            reg = mk['registry'] or {}
            L.append('  %s%s: fighters %s; stages %s' % (
                mk['where'], ' (Sm4shCloneTool %s)' % mk['tool'] if mk.get('tool') else '',
                ', '.join('%s 0x%X / %d' % (f['name'], f['kind'], f['ui_id']) for f in reg.get('fighters', [])) or '-',
                ', '.join('%s 0x%X' % (x_['name'], x_['cosmetic']) for x_ in reg.get('stages', [])) or '-'))
    else:
        L.append('Registries found: none')
    L += ['note: ' + n for n in rep['notes']]
    return '\n'.join(L) + '\n'


def summary(rep):
    """one line"""
    if rep.get('empty'):
        return 'vanilla: nothing used'
    k, s = rep['expansions']['kinds'], rep['sites']
    return '%d changed words, %d code block(s) past the game\'s, %d of %d hooks taken, kinds 0x%X (cap 0x%X), %d ' \
           'registry(ies)' % (rep['changed']['total'], len(rep['code_areas']), s['hooks_taken'], s['hooks_total'],
                              k['count'], k['capacity'], len(rep['markers']))


__all__ = ['scan', 'text', 'summary', 'ScanError', 'sha1_file']
