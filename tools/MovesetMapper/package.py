#!/usr/bin/env python3
"""Zips a built Moveset Mapper (build.sh's bin/Release) into its own package, apart from Sm4shCommand's.

  python3 tools/MovesetMapper/package.py BIN_DIR OUT.zip

Only what the app needs: MovesetMapper.exe (+ .config), the Sm4shCommand code it uses (SM4SHCommand.exe, SALT.dll,
FastColoredTextBox.dll, which SM4SHCommand.exe references), the slot names (AnimNames.txt, ModAnimNames.txt), the
licences (Sm4shCommand's LICENSE.txt, COPYING.txt for FastColoredTextBox's LGPL), Sm4shCommand's command definitions
(Events.cfg: the base fighter's scripts are read with them, as Sm4shCommand reads them), its Tooltips folder (v0.4.0: the
effects' names, as the Hitbox Viewer names them, and the hitbox details' parameter notes), the auto-map's rules files
(v0.5.0: rules/*.json, taken from tools/MovesetMapper/rules so a stale copy in the bin can't ship) and README.md, under
MovesetMapper/. Sm4shCommand's other editor files (Aliases, the Viewer folder) and the .pdb files stay out. The zip is
deterministic (sorted entries, fixed dates), so the same build gives the same file.
"""
import hashlib
import os
import sys
import zipfile

FILES = ['MovesetMapper.exe', 'MovesetMapper.exe.config', 'SM4SHCommand.exe', 'SALT.dll', 'FastColoredTextBox.dll',
         'AnimNames.txt', 'ModAnimNames.txt', 'LICENSE.txt', 'COPYING.txt', 'Events.cfg']
HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    bin_dir, out = argv
    items = [(os.path.join(bin_dir, f), f) for f in FILES] + [(os.path.join(HERE, 'README.md'), 'README.md')]
    tips = os.path.join(bin_dir, 'Tooltips')
    if not os.path.isdir(tips):
        sys.exit('missing: ' + tips)
    for root, _dirs, files in os.walk(tips):
        for f in files:
            src = os.path.join(root, f)
            items.append((src, os.path.relpath(src, bin_dir).replace(os.sep, '/')))
    rules = os.path.join(HERE, 'rules')
    rule_files = sorted(f for f in os.listdir(rules) if f.endswith('.json')) if os.path.isdir(rules) else []
    if not rule_files:
        sys.exit('missing: ' + os.path.join(rules, '*.json'))
    items += [(os.path.join(rules, f), 'rules/' + f) for f in rule_files]
    missing = [src for src, _ in items if not os.path.isfile(src)]
    if missing:
        sys.exit('missing: ' + ', '.join(missing))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for src, name in sorted(items, key=lambda x: x[1].lower()):
            zi = zipfile.ZipInfo('MovesetMapper/' + name, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            with open(src, 'rb') as f:
                z.writestr(zi, f.read())
    with open(out, 'rb') as f:
        sha = hashlib.sha1(f.read()).hexdigest()
    print('%s: %d files, %d bytes, sha1 %s' % (out, len(items), os.path.getsize(out), sha))


if __name__ == '__main__':
    main(sys.argv[1:])
