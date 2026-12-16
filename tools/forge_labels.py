#!/usr/bin/env python3
"""Smash Forge's PARAM editor labels, re-implemented to test label files without running Forge.

Forge (jam1garner/Smash-Forge, GUI/Editors/PARAMEditor.cs, class IniLabels) labels a param file from the .ini files in
its param_labels folder: an ini whose file name (no extension) is the param file's, or one whose name= lines before
its first section match the param file's name as a regex. Sections [Group] / [Entry] / [Value] with keys group
(1-based), entry and value (0-based), entries, name and desc (the tooltip); ';' starts a comment. A lookup takes the
FIRST label that matches, in the order the files were listed (Directory.GetFiles) and then file order. The param file
is read as SALT's ParamFile does: every 0x20 marker starts a group holding every value up to the next marker (struct
members after a vector join that group), shown in entries of Values / EntryCount values (the rest is not shown); an
empty group is left out.

  python3 -I tools/forge_labels.py view  PARAM LABEL_DIR [LABEL_DIR ...] [--group N] [--entry E]
  python3 -I tools/forge_labels.py check PARAM LABEL_DIR [LABEL_DIR ...] [--own FILE.ini]

LABEL_DIRs are listed as one folder (files sorted by name, as NTFS lists them). check: every group / entry / value
named by the --own file exists in PARAM, which values are left with Forge's default name, and which of the --own
file's labels another file shadows.
"""
import argparse
import os
import re
import struct
import sys

SALT_TYPES = {1: ('int8', 1, '>b'), 2: ('uint8', 1, '>B'), 3: ('int16', 2, '>h'), 4: ('uint16', 2, '>H'),
              5: ('int32', 4, '>i'), 6: ('uint32', 4, '>I'), 7: ('float', 4, '>f')}


class Label:
    def __init__(self, typ, src):
        self.type, self.src = typ, src
        self.name, self.group, self.entry, self.value, self.entries, self.desc = None, -1, -1, -1, -1, None


def parse_ini_labels(path):
    """ParseIniLabels"""
    lines = open(path, encoding='utf-8-sig', errors='replace').read().splitlines()
    labels, cur, i = [], None, 0
    while i < len(lines):
        s = lines[i]
        if not s or s[0] == ';':
            i += 1
            continue
        if s[0] == '[':
            close = s.find(']')
            if close <= 1:
                i += 1
                continue
            cur = None
            t = s[1:close]
            if t in ('Group', 'Entry', 'Value'):
                cur = Label(t, os.path.basename(path))
                labels.append(cur)
            else:
                i += 1
                while i < len(lines) and lines[i][:1] != '[':
                    if not lines[i]:
                        raise SystemExit('%s:%d: a blank line inside an unknown section makes Forge throw' %
                                         (path, i + 1))
                    i += 1
                continue
            i += 1
            continue
        k = s.find('=')
        if k > 0 and cur is not None:
            key, val = s[:k].lower(), s[k + 1:]
            if key == 'name':
                cur.name = val
            elif key == 'group':
                cur.group = int(val) - 1
            elif key == 'entry':
                cur.entry = int(val)
            elif key == 'value':
                cur.value = int(val)
            elif key == 'entries':
                cur.entries = int(val)
            elif key == 'desc':
                cur.desc = val
        i += 1
    return labels


def parse_ini_file_names(path):
    """ParseIniFileNames: name= keys before the first section"""
    out = []
    for s in open(path, encoding='utf-8-sig', errors='replace').read().splitlines():
        if not s or s[0] == ';':
            continue
        if s[0] == '[':
            break
        k = s.find('=')
        if k > 0 and s[:k].lower() == 'name':
            out.append(s[k + 1:])
    return out


def get_labels(param_name, dirs):
    """GetLabels: -> (labels, [ini files used])"""
    files = sorted((os.path.basename(p), p) for d in dirs for p in (os.path.join(d, f) for f in os.listdir(d)))
    labels, used = [], []
    for base, p in files:
        stem, ext = os.path.splitext(base)
        if ext.lower() != '.ini' or stem == 'material_params':
            continue
        if param_name == stem:
            labels += parse_ini_labels(p)
            used.append(base)
        else:
            for rx in parse_ini_file_names(p):
                if re.search(rx, param_name):
                    labels += parse_ini_labels(p)
                    used.append(base)
                    break
    return labels, used


def parse_param(path):
    """SALT ParamFile: [{'count': n or None, 'values': [(type, value)]}]"""
    d = open(path, 'rb').read()
    p, groups, col = 8, [], {'count': None, 'values': []}
    while p < len(d):
        t = d[p]
        p += 1
        if t == 0x20:
            if col['values']:
                groups.append(col)
            col = {'count': struct.unpack('>i', d[p:p + 4])[0], 'values': []}
            p += 4
        elif t == 8:
            n = struct.unpack('>i', d[p:p + 4])[0]
            col['values'].append(('string', d[p + 4:p + 4 + n].decode('latin1')))
            p += 4 + n
        elif t in SALT_TYPES:
            nm, sz, fmt = SALT_TYPES[t]
            col['values'].append((nm, struct.unpack(fmt, d[p:p + sz])[0]))
            p += sz
        else:
            raise SystemExit('unknown type 0x%X at 0x%X' % (t, p - 1))
    if col['values']:
        groups.append(col)
    return groups


def entry_size(g):
    return len(g['values']) // g['count'] if g['count'] else 1


def value_name(labels, i, j, k, want_label=False):
    for lb in labels:
        if lb.type == 'Value' and lb.group in (-1, i) and lb.entry in (-1, j) and lb.value == k:
            return lb if want_label else lb.name
    return None if want_label else str(k)


def group_name(labels, i):
    for lb in labels:
        if lb.type == 'Group' and lb.group == i:
            return lb.name
    return 'Group [%d]' % (i + 1)


def entry_name(labels, i, j, want_label=False):
    for lb in labels:
        if lb.type == 'Entry' and lb.group in (-1, i) and lb.entry == j:
            return lb if want_label else lb.name
    return None if want_label else 'Entry [%d]' % j


def cmd_view(a):
    groups = parse_param(a.param)
    labels, used = get_labels(os.path.splitext(os.path.basename(a.param))[0], a.dirs)
    print('label files: %s' % ', '.join(used))
    for i, g in enumerate(groups):
        if a.group and i + 1 != a.group:
            continue
        es = entry_size(g)
        print('%s  (%d entries x %d values%s)' % (group_name(labels, i), g['count'] or 0, es,
                                                   ', %d not shown' % (len(g['values']) - es * g['count'])
                                                   if g['count'] and len(g['values']) > es * g['count'] else ''))
        for j in range(g['count'] or 0):
            if a.entry is not None and j != a.entry:
                continue
            print('  %s' % entry_name(labels, i, j))
            if a.group:
                for k in range(es):
                    t, v = g['values'][es * j + k]
                    lb = value_name(labels, i, j, k, True)
                    print('    %-48s %-7s %-12s %s' % (lb.name if lb else k, t, v, (lb.desc or '')[:90] if lb else ''))


def cmd_check(a):
    groups = parse_param(a.param)
    labels, used = get_labels(os.path.splitext(os.path.basename(a.param))[0], a.dirs)
    own = os.path.basename(a.own) if a.own else None
    print('label files used: %s' % ', '.join(used))
    bad = 0
    if own:
        if own not in used:
            print('ERROR: %s is not used for %s' % (own, a.param))
            return 1
        for lb in (x for x in labels if x.src == own):
            i = lb.group
            if lb.type != 'Group' and lb.group == -1:
                continue
            if i < 0 or i >= len(groups):
                print('ERROR: %s %s: group %d is not in the file' % (lb.type, lb.name, i + 1))
                bad += 1
                continue
            g = groups[i]
            if lb.type in ('Entry', 'Value') and lb.entry >= (g['count'] or 0):
                print('ERROR: %s %s: group %d has no entry %d' % (lb.type, lb.name, i + 1, lb.entry))
                bad += 1
            if lb.type == 'Value' and lb.value >= entry_size(g):
                print('ERROR: value %s: group %d entries have %d values, not %d' % (lb.name, i + 1, entry_size(g),
                                                                                    lb.value + 1))
                bad += 1
            if not lb.name:
                print('ERROR: %s with no name (group %d)' % (lb.type, i + 1))
                bad += 1
    shown = default = mine = 0
    shadow = {}
    for i, g in enumerate(groups):
        es = entry_size(g)
        for j in range(g['count'] or 0):
            for k in range(es):
                shown += 1
                lb = value_name(labels, i, j, k, True)
                if lb is None:
                    default += 1
                elif lb.src == own:
                    mine += 1
                elif own:
                    mine_lb = next((x for x in labels if x.src == own and x.type == 'Value' and x.group in (-1, i)
                                    and x.entry in (-1, j) and x.value == k), None)
                    if mine_lb:
                        shadow.setdefault(lb.src, set()).add((i + 1, k))
    print('values shown: %d; named by %s: %d; by other files: %d; default (index) names: %d' %
          (shown, own or '-', mine, shown - mine - default, default))
    for src, s in sorted(shadow.items()):
        gs = sorted({x[0] for x in s})
        print('shadowed by %s (listed first): %d value labels, groups %s' % (src, len(s), gs))
    for i in range(len(groups)):
        print('group %2d: %s' % (i + 1, group_name(labels, i)))
    print('%d error(s)' % bad)
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    for name in ('view', 'check'):
        p = sp.add_parser(name)
        p.add_argument('param')
        p.add_argument('dirs', nargs='+')
        if name == 'view':
            p.add_argument('--group', type=int)
            p.add_argument('--entry', type=int)
        else:
            p.add_argument('--own')
    a = ap.parse_args()
    sys.exit(cmd_view(a) if a.cmd == 'view' else cmd_check(a))


if __name__ == '__main__':
    main()
