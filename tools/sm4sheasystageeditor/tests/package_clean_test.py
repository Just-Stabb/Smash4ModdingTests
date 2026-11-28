#!/usr/bin/env python3
"""Fails if the standalone Sm4shEasyStageEditor zip names anything of the research repository's own mod (the same list
Sm4shCloneTool's package test uses: its fighters, executable builds and caves, paths, the people in its git history,
the working folders), holds a font, game data (stage / model files) or tests. PNG screenshots: their text chunks.

  python3 tools/sm4sheasystageeditor/tests/package_clean_test.py Sm4shEasyStageEditor_v1_0.zip
"""
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TOOLS, 'sm4shclonetool', 'tests'))
from package_clean_test import FONT_EXT, forbidden  # noqa: E402

GAME = ('.nud', '.nut', '.vbn', '.lvd', '.omo', '.xmb', '.mta', '.bin', '.rpx', '.nus3bank', '.pac', '.msbt', '.efc',
        '.ptcl')


def main():
    words, subs = forbidden()
    rx = re.compile(r'\b(%s)\b' % '|'.join(re.escape(w) for w in sorted(words, key=len, reverse=True)), re.I)
    hits = []
    z = zipfile.ZipFile(sys.argv[1])
    n = 0
    for info in z.infolist():
        if info.is_dir():
            continue
        name = info.filename
        data = z.read(info)
        n += 1
        low = name.lower()
        if low.endswith(FONT_EXT):
            hits.append('%s: a font file' % name)
            continue
        if low.endswith(GAME) and not low.endswith('.wps'):
            hits.append('%s: a game file type' % name)
        if '/tests/' in low or low.endswith('_test.py'):
            hits.append('%s: a test' % name)
        if low.endswith('.png'):
            text = b''.join(re.findall(rb'tEXt(.{0,200})', data)).decode('latin1')
        elif low.endswith('.wps'):
            text = ''
        else:
            text = data.decode('utf-8', 'replace')
        for m in rx.finditer(text):
            hits.append('%s: %r' % (name, text[max(0, m.start() - 30):m.end() + 30]))
        for s in subs:
            if s.lower() in text.lower() or s.lower() in name.lower():
                hits.append('%s: %r' % (name, s))
    top = {i.filename.split('/')[0] for i in z.infolist()}
    if top != {'Sm4shEasyStageEditor'}:
        hits.append('top folders %s' % sorted(top))
    print('%d files checked for %d names and %d strings, no fonts, no game files, no tests' % (n, len(words), len(subs)))
    for h in hits[:40]:
        print('FAIL ' + h)
    print('package clean: %s (%d hits)' % ('ok' if not hits else 'FAILED', len(hits)))
    sys.exit(1 if hits else 0)


if __name__ == '__main__':
    main()
