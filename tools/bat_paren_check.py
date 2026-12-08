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
    for e in errs:
        print(e)
    print('%d bat file(s) checked, %d ERROR' % (len(files), len(errs)))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
