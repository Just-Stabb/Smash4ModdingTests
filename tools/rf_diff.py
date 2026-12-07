#!/usr/bin/env python3
"""Read-only: what changed between two Smash 4 resource tables, and whether the loose patch files on disk
still match a table (docs/hot-reload-research.md).

  python3 tools/rf_diff.py OLD_RESOURCE NEW_RESOURCE        # entries added / removed / moved / resized
  python3 tools/rf_diff.py RESOURCE --files PATCH_DIR        # loose files and packed files against the table
  python3 tools/rf_diff.py --selftest

The game reads its table once, at boot (cross_f.rpx 0x032DFE9C), and afterwards reads exactly the table's
compressed size of a file from the table's offset. So, for a running game:
- a loose file (flag 0x4000: its own file under PATCH_DIR) that is now SHORTER than its entry: the read comes
  back short, the reader falls back to its retry loop (0x032D53D8) and the loading thread never finishes;
- one that is LONGER: only the old size is read (cut off; a zlib file then fails to inflate);
- the same size: the next load reads the new bytes (once the old copy is no longer in memory);
- a package (flag 0x400 on a folder: PATCH_DIR/<folder>/packed) rebuilt: every entry after the first changed
  file moves, so every file of it is read at the wrong place.
Diff mode prints each change with that consequence; --files checks the files on disk against one table.

Paths are the table's own (data/..., data(us_en)/...), so PATCH_DIR is the folder holding the table
(content/patch, or a graphic pack's content/patch).
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_check  # noqa: E402

FOLDER, PACKAGE, OVERRIDE = 0x200, 0x400, 0x4000


def load(path):
    """(header timestamp, {path: entry}) with each entry's flags, offset and sizes (rf_check.load)"""
    d = open(path, 'rb').read()
    ts = struct.unpack_from('<I', d, 0x14)[0]
    return ts, {e['path']: e for e in rf_check.load(path)}


def package_of(by, path):
    bits = path.rstrip('/').split('/')
    for k in range(len(bits) - 1, 0, -1):
        q = '/'.join(bits[:k]) + '/'
        if q in by and by[q]['fl'] & PACKAGE:
            return q
    return None


def kind(by, e):
    if e['path'].endswith('/'):
        return 'package' if e['fl'] & PACKAGE else 'folder'
    if package_of(by, e['path']):
        return 'in-package'
    return 'loose' if e['fl'] & (OVERRIDE | PACKAGE) else 'base'


def diff(old, new):
    """[(path, what, note)] for every entry the game's own merge (0x032DB358) would treat as changed:
    offset, compressed size or uncompressed size differ, or the entry is new / gone"""
    out = []
    for p, e in new.items():
        o = old.get(p)
        k = kind(new, e)
        if o is None:
            out.append((p, 'added', '%s, %d bytes: the running game has no node for it' % (k, e['cmp'])))
            continue
        if (o['off'], o['cmp'], o['dec']) == (e['off'], e['cmp'], e['dec']):
            if o['fl'] != e['fl']:
                out.append((p, 'flags', '%x -> %x' % (o['fl'], e['fl'])))
            continue
        what = 'off %x -> %x, cmp %d -> %d, dec %d -> %d' % (o['off'], e['off'], o['cmp'], e['cmp'], o['dec'], e['dec'])
        if k == 'loose' and e['cmp'] < o['cmp']:
            note = 'loose file shorter than the running table says: the load would retry forever (hang)'
        elif k == 'loose' and e['cmp'] > o['cmp']:
            note = 'loose file longer: the running game reads only the old %d bytes' % o['cmp']
        elif k == 'in-package':
            note = 'moved / resized inside %s: read at the old place by the running game' % package_of(new, p)
        else:
            note = k
        out.append((p, 'changed', what + ': ' + note))
    for p in old:
        if p not in new:
            out.append((p, 'removed', kind(old, old[p])))
    return sorted(out)


def check_files(by, patch_dir):
    """[(path, problem)] for loose files and packed files whose size on disk isn't the table's"""
    out = []
    for p, e in by.items():
        k = kind(by, e)
        if k == 'loose':
            f = os.path.join(patch_dir, p)
        elif k == 'package':
            f = os.path.join(patch_dir, p, 'packed')
        else:
            continue
        if not os.path.isfile(f):
            if k == 'loose':
                out.append((p, 'missing on disk'))
            continue
        n = os.path.getsize(f)
        if k == 'loose' and n != e['cmp']:
            out.append((p, 'on disk %d bytes, the table %d: %s' % (n, e['cmp'], 'hang (short read)' if n < e['cmp'] else 'cut off')))
        if k == 'package':
            end = max([c['off'] + c['cmp'] for q, c in by.items()
                       if q.startswith(p) and q != p and not q.endswith('/') and package_of(by, q) == p] or [0])
            if n < end:
                out.append((p, 'packed file %d bytes, its entries reach %d' % (n, end)))
    return sorted(out)


def build(entries, ts=0):
    """a minimal RF table (rf_check's layout) for the self-test: entries [(name, depth, off, cmp, dec, flags)]"""
    names, offs = b'\0\0\0\0', []
    for name, *_ in entries:
        offs.append(len(names) - 4)
        names += name.encode() + b'\0'
    ent = b''.join(struct.pack('<6I', off, no, cmp, dec, 0, fl | depth)
                   for (name, depth, off, cmp, dec, fl), no in zip(entries, offs))
    body = b'\0' * 0x18 + ent
    names_off = len(body) + 0x80
    final = body + names
    comp = zlib.compress(final)
    hdr = bytearray(0x80)
    hdr[0:4] = b'RF\x06\x00'
    struct.pack_into('<IIIIII', hdr, 0x10, len(ent) + 0x18, ts, len(comp), len(final), names_off, len(names))
    return bytes(hdr) + comp


def selftest():
    import tempfile
    t = tempfile.mkdtemp()
    old = [('data/', 1, 0, 0, 0, FOLDER), ('fighter/', 2, 0, 0, 0, FOLDER), ('mario/', 3, 0, 0, 0, FOLDER | PACKAGE),
           ('game', 4, 0x80, 100, 300, 0), ('effect', 4, 0x100, 50, 120, 0),
           ('kirby/', 3, 0, 0, 0, FOLDER), ('a', 4, 0, 40, 40, OVERRIDE), ('b', 4, 0, 60, 60, OVERRIDE)]
    new = [('data/', 1, 0, 0, 0, FOLDER), ('fighter/', 2, 0, 0, 0, FOLDER), ('mario/', 3, 0, 0, 0, FOLDER | PACKAGE),
           ('game', 4, 0x80, 120, 320, 0), ('effect', 4, 0x180, 50, 120, 0),
           ('kirby/', 3, 0, 0, 0, FOLDER), ('a', 4, 0, 30, 30, OVERRIDE), ('b', 4, 0, 80, 80, OVERRIDE),
           ('c', 4, 0, 10, 10, OVERRIDE)]
    for n, e in (('old', old), ('new', new)):
        open(os.path.join(t, n), 'wb').write(build(e, ts=1 if n == 'new' else 0))
    ts0, a = load(os.path.join(t, 'old'))
    ts1, b = load(os.path.join(t, 'new'))
    d = {p: (w, note) for p, w, note in diff(a, b)}
    ok = [ts0 == 0 and ts1 == 1,
          d['data/fighter/kirby/a'][1].endswith('(hang)'),
          'old 60 bytes' in d['data/fighter/kirby/b'][1],
          'inside data/fighter/mario/' in d['data/fighter/mario/effect'][1],
          d['data/fighter/kirby/c'][0] == 'added',
          len(d) == 5]
    os.makedirs(os.path.join(t, 'data/fighter/kirby'))
    os.makedirs(os.path.join(t, 'data/fighter/mario'))
    open(os.path.join(t, 'data/fighter/kirby/a'), 'wb').write(b'x' * 30)      # the table says 40: hang
    open(os.path.join(t, 'data/fighter/kirby/b'), 'wb').write(b'x' * 60)      # matches
    open(os.path.join(t, 'data/fighter/mario/packed'), 'wb').write(b'x' * 0x100)  # entries reach 0x132
    f = dict(check_files(a, t))
    ok += ['hang' in f.get('data/fighter/kirby/a', ''), 'data/fighter/kirby/b' not in f,
           'reach 306' in f.get('data/fighter/mario/', '')]
    print('selftest: %d / %d' % (sum(ok), len(ok)))
    return all(ok)


def main():
    a = sys.argv[1:]
    if a[:1] == ['--selftest']:
        sys.exit(0 if selftest() else 1)
    if len(a) == 3 and a[1] == '--files':
        _, by = load(a[0])
        bad = check_files(by, a[2])
        for p, why in bad:
            print('%-70s %s' % (p, why))
        print('%d entries, %d files that differ from the table' % (len(by), len(bad)))
        sys.exit(1 if bad else 0)
    if len(a) != 2:
        sys.exit(__doc__)
    ts0, old = load(a[0])
    ts1, new = load(a[1])
    ch = diff(old, new)
    for p, what, note in ch:
        print('%-8s %-62s %s' % (what, p, note))
    print('header timestamp %d -> %d (the game\'s own refresh, 0x032DBD38, only runs when it differs); '
          '%d changes' % (ts0, ts1, len(ch)))


if __name__ == '__main__':
    main()
