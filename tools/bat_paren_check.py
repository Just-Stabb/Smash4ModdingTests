#!/usr/bin/env python3
"""Flag unescaped brackets in echo lines inside a bat's ( ... ) blocks.

  python3 tools/bat_paren_check.py [FILE_OR_DIR ...]      (default: cemu/)

cmd reads an if / for / else block, ( ... ), as one command before running any of it. An unescaped ) in an echo line
inside the block ends the block there, so the bat fails to parse and its window closes at once. An unescaped ( in an echo
line can also throw the parse off. Write them as ^( and ^) (outside quotes). Run 81's N5x_join.bats closed at once this
way: an echo inside the "no portable folder" block said ... "Run 81" (set-up: "Run 70").

The check: a line whose code ends in ( (after quotes and ^ escapes) opens a block; a line starting with ) closes one
(") else (" closes and opens). Inside a block, an echo line with ( or ) outside quotes and not escaped is an ERROR.
rem / :: lines are skipped. Exits 1 on an ERROR.

Also (0207): every goto / call :label names a label the file has (a missing one ends the bat with "The system cannot find the
batch label specified"), and each X_steam.bat (Cemu started from Steam, Steam Input) runs X.bat with "steam" from its own folder,
X.bat takes that argument and has the Steam run's labels, and F6_host.bat / F6_join.bat's Steam runs (from :steam_start to the end)
are the same but for the role.
"""
import os
import sys


def code_chars(line):
    """(char, escaped, in_quotes) for each char of the line."""
    out, q, esc = [], False, False
    for ch in line:
        if esc:
            out.append((ch, True, q))
            esc = False
        elif ch == '^' and not q:
            esc = True
        else:
            if ch == '"':
                q = not q
            out.append((ch, False, q))
    return out


def check(path):
    errors = []
    depth = 0
    with open(path, 'rb') as f:
        lines = f.read().decode('latin-1').splitlines()
    for n, raw in enumerate(lines, 1):
        s = raw.strip()
        low = s.lower()
        if not s or low.startswith('rem ') or low == 'rem' or s.startswith('::'):
            continue
        if s.startswith(')'):
            depth = max(0, depth - 1)
            s = s[1:].strip()
            low = s.lower()
        if depth > 0 and (low.startswith('echo ') or low.startswith('echo.') or low.startswith('@echo ')):
            bad = [i for i, (ch, e, q) in enumerate(code_chars(s)) if ch in '()' and not e and not q]
            if bad:
                errors.append('%s:%d: ERROR unescaped bracket in an echo inside a ( ) block (write ^( / ^)): %s'
                              % (path, n, raw.strip()[:140]))
                continue
        cc = [c for c in code_chars(s) if not (c[0] in ' \t')]
        if cc and cc[-1][0] == '(' and not cc[-1][1] and not cc[-1][2] and not low.startswith('echo'):
            depth += 1
    return errors


def labels_check(path):
    """0207: every goto / call :label has its :label in the file (goto :eof is cmd's own)."""
    import re
    with open(path, 'rb') as f:
        lines = f.read().decode('latin-1').splitlines()
    have = set()
    for raw in lines:
        m = re.match(r'\s*:([A-Za-z0-9_.\-]+)', raw)
        if m and not raw.strip().startswith('::'):
            have.add(m.group(1).lower())
    errors = []
    for n, raw in enumerate(lines, 1):
        s = raw.strip()
        low = s.lower()
        if not s or low.startswith('rem ') or low == 'rem' or s.startswith('::') or low.startswith('echo'):
            continue
        for m in re.finditer(r'(?i)\b(?:goto\s+:?|call\s+:)([A-Za-z0-9_.\-]+)', s):
            name = m.group(1).lower()
            if name != 'eof' and name not in have:
                errors.append('%s:%d: ERROR goto / call to a label the file doesn\'t have (:%s): %s' % (path, n, m.group(1), s[:140]))
    return errors


def steam_check(files):
    """0207: the _steam bats and the base bats they run."""
    import re
    errors = []
    by_name = {os.path.basename(p).lower(): p for p in files}
    for p in files:
        name = os.path.basename(p)
        if not name.lower().endswith('_steam.bat'):
            continue
        base = name[:-len('_steam.bat')] + '.bat'
        bp = os.path.join(os.path.dirname(p), base)
        text = open(p, 'rb').read().decode('latin-1')
        if not os.path.exists(bp):
            errors.append('%s: ERROR runs %s, which isn\'t next to it' % (p, base))
            continue
        if not re.search(r'(?im)^call "%~dp0' + re.escape(base) + r'" steam\s*$', text):
            errors.append('%s: ERROR doesn\'t run "call "%%~dp0%s" steam"' % (p, base))
        btext = open(bp, 'rb').read().decode('latin-1')
        for need in ('if /i "%~1"=="steam" set "S4STEAM=1"', 'if defined S4STEAM goto steam_start', ':steam_start', ':steam_restore',
                     ':cemu_closed', '>"%S4INI%.part" set CEMU_SMASH4_', 'findstr /v /b /i /c:"CEMU_SMASH4_INI=" "%S4INI%.part" >> "%S4INI%"'):
            if need.lower() not in btext.lower():
                errors.append('%s: ERROR %s (what %s runs) has no %s' % (bp, base, name, need))
    host, join = by_name.get('f6_host.bat'), by_name.get('f6_join.bat')
    if host and join:
        def run(path):
            t = open(path, 'rb').read().decode('latin-1').replace('\r\n', '\n')
            i = t.find('\n:steam_start\n')
            return t[i:] if i >= 0 else ''
        h, j = run(host), run(join)
        if h and j and h.replace('host', 'ROLE') != j.replace('join', 'ROLE'):
            errors.append('%s: ERROR F6_host.bat\'s and F6_join.bat\'s Steam runs (:steam_start to the end) differ by more than the role' % host)
    return errors


def main():
    args = sys.argv[1:] or [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cemu')]
    files = []
    for a in args:
        if os.path.isdir(a):
            for root, _, names in os.walk(a):
                files += [os.path.join(root, x) for x in sorted(names) if x.lower().endswith('.bat')]
        else:
            files.append(a)
    errs = []
    for p in files:
        errs += check(p)
        errs += labels_check(p)
    errs += steam_check(files)
    for e in errs:
        print(e)
    print('%d bat file(s) checked, %d ERROR' % (len(files), len(errs)))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
