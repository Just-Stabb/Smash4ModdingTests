#!/usr/bin/env python3
"""Mewtwo (fighters/mewtwo/README.md): his up air's turning shadow balls and the Time Stacks HUD.

  python3 tools/mewtwo_build.py msc  SHADOWBALL.mscsb OUT.mscsb
  python3 tools/mewtwo_build.py acmd GAME.bin OUT.bin
  python3 tools/mewtwo_build.py all  MEWTWO_DIR OUT_DATA_DIR

msc: the user's shadowball.mscsb decompiled (tools/mscdec), its status 2 (the shot: func_57) given
  fighters/mewtwo/shadowball_turn.c's sb_start() / sb_loop() (asserted edits: the source must be the user's), compiled
  (tools/msclang). Each ball takes the angle the up air left in Mewtwo's VAR_24 and flies at it.
acmd: the user's body game.bin with attackairhi's ball volley rebuilt (UPAIR_BALLS): inside its `jumps used == 3`
  branch, at frames 9, 11, ..., 29 one ball each, every one preceded by SET_FLOAT(angle, VAR_24) (the user's angles,
  his message's SET_INT values 0x14 - 0xD2, written where the ball reads them); VAR_24 cleared at frame 31; the rest of
  the script (hitboxes, the other branch, the flags) as the user's.
all: both, from MEWTWO_DIR (his fighter/mewtwo: script/msc/shadowball/shadowball.mscsb, script/animcmd/body/game.bin)
  into OUT_DATA_DIR/fighter/mewtwo/...

The executable (shadowball max 8 -> 12, the HUD) is tools/mewtwo_cave.py; the HUD's dmg.flx tools/mewtwo_hud_flx.py.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import acmd  # noqa: E402

MEWTWO = os.path.join(ROOT, 'fighters', 'mewtwo')
TURN_C = os.path.join(MEWTWO, 'shadowball_turn.c')
# the user's up air (his message): ball k at frame 9 + 2k, angle (degrees along the facing, 90 up)
UPAIR_BALLS = [(9 + 2 * k, a) for k, a in enumerate((20, 30, 50, 70, 90, 110, 130, 150, 170, 190, 210))]
UPAIR_CLEAR = 31                       # VAR_24 back to 0 (a ball that couldn't be made leaves no angle waiting)
VAR_24 = 0x0F000318                    # docs/acmd-extra-commands.md "Variables": Mewtwo's own VAR_24 (SLOTn_SHARED_0)
# the shot's status 2 (func_57): the two edits (old -> new), each must be found exactly once
MSC_EDITS = [('    if (!StopModule(0x1))\n    {\n        func_56();\n    }\n    global16 = func_56;\n    callFunc3(func_58);\n',
              '    sb_start();\n    if (!StopModule(0x1))\n    {\n        func_56();\n    }\n    global16 = func_56;\n'
              '    callFunc3(sb_loop);\n')]


def run(*argv):
    r = subprocess.run([sys.executable] + list(argv), capture_output=True, text=True)
    if r.returncode:
        sys.exit('%s failed:\n%s%s' % (os.path.basename(argv[0]), r.stdout, r.stderr))
    return r.stdout


def decompile(path):
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'd.c')
        run(os.path.join(HERE, 'mscdec', 'mscdec.py'), '-x', os.path.join(HERE, 'mscinfo.xml'), path, '-o', out)
        return open(out).read()


def shadowball_source(src_mscsb):
    c = decompile(src_mscsb)
    for old, new in MSC_EDITS:
        assert c.count(old) == 1, 'shadowball.mscsb: status 2 (func_57) not as expected (%d matches)' % c.count(old)
        c = c.replace(old, new)
    return c + '\n' + open(TURN_C).read()


def build_msc(src_mscsb, out_path):
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with tempfile.NamedTemporaryFile('w', suffix='.c', delete=False) as f:
        f.write(shadowball_source(src_mscsb))
    try:
        run(os.path.join(HERE, 'msclang', 'msclang.py'), '-x', os.path.join(HERE, 'mscinfo.xml'), f.name, '-o', out_path)
    finally:
        os.unlink(f.name)
    assert os.path.getsize(out_path) > 0
    return out_path


# ---- the up air
def C(name, *params):
    return acmd.Command(acmd.BY_NAME[name.lower()], list(params))


def words(cmds):
    return sum(len(c.encode()) // 4 for c in cmds)


def timeline(cmds):
    """[(frame, command)] of a straight run of commands (FRAME(n) moves the frame; frame 0 before the first)"""
    out, at = [], 0.0
    for c in cmds:
        if c.name == 'FRAME':
            at = float(c.params[0])
        else:
            out.append((at, c))
    return out


def emit(events):
    """events (frame, command), stable-sorted by frame, with FRAME(n) wherever the frame moves"""
    out, at = [], 0.0
    for f, c in sorted(events, key=lambda e: e[0]):
        if f != at:
            out.append(C('FRAME', float(f)))
            at = f
        out.append(c)
    return out


def is_ball(c):
    return (c.name == 'GENERATE_ARTICLE' and c.params == [0]) or \
        (c.name == 'Set_ExAnchored_Article_Action' and c.params == [0, 2])


def upair(cmds):
    """attackairhi with its `jumps used == 3` branch's volley rebuilt (UPAIR_BALLS, UPAIR_CLEAR)"""
    names = [c.name for c in cmds]
    assert names[:2] == ['Int_Var_Compare', 'True'] and cmds[0].params == [0x10000001, 0, 3], \
        "attackairhi: not the user's (no `jumps used == 3` branch first)"
    ti, fi = 1, names.index('False')
    assert names[-1] == 'Script_End' and names.count('False') == 1 and names.count('True') == 1
    body = [(f, c) for f, c in timeline(cmds[ti + 1:fi]) if not is_ball(c)]
    assert len(body) == len(timeline(cmds[ti + 1:fi])) - 2 * 11, "the user's volley is 11 balls"
    assert not any(c.name == 'SET_FLOAT' and c.params[1] == VAR_24 for _f, c in body), 'VAR_24 already used'
    balls = []
    for f, angle in UPAIR_BALLS:
        balls += [(float(f), C('SET_FLOAT', float(angle), VAR_24)), (float(f), C('GENERATE_ARTICLE', 0)),
                  (float(f), C('Set_ExAnchored_Article_Action', 0, 2))]
    balls.append((float(UPAIR_CLEAR), C('SET_FLOAT', 0.0, VAR_24)))
    new_body = emit(balls + body)               # the balls first in a frame (frame 15: as the user's, before the removal)
    rest = cmds[fi + 1:-1]
    true = C('True', 2 + words(new_body))
    false = C('False', 2 + words(rest))
    return cmds[:1] + [true] + new_body + [false] + rest + cmds[-1:]


def rebuild(data_path, out_path):
    f = acmd.ACMDFile.load(data_path)
    key = acmd.crc('attackairhi')
    f.scripts[key] = upair(f.scripts[key])
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    f.save(out_path)
    return out_path


def build_acmd(src, out_path):
    return rebuild(src, out_path)


def main():
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == 'msc':
        build_msc(a[1], a[2])
    elif len(a) == 3 and a[0] == 'acmd':
        build_acmd(a[1], a[2])
    elif len(a) == 3 and a[0] == 'all':
        src, out = a[1], a[2]
        build_msc(os.path.join(src, 'script', 'msc', 'shadowball', 'shadowball.mscsb'),
                  os.path.join(out, 'fighter', 'mewtwo', 'script', 'msc', 'shadowball', 'shadowball.mscsb'))
        build_acmd(os.path.join(src, 'script', 'animcmd', 'body', 'game.bin'),
                   os.path.join(out, 'fighter', 'mewtwo', 'script', 'animcmd', 'body', 'game.bin'))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
