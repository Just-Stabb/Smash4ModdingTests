#!/usr/bin/env python3
"""Giga Mac's body ACMD base (fighters/gigamac/README.md "GigaMac v24", "The body game.bin base").

The tools that rewrite some of his body scripts (tools/gigamac_neutral_special.py, tools/gigamac_down_special.py) load
the rest of each file from a base folder and write it back unchanged. Since v24 the user edits his hitbox stats by hand
(their own game.bin: lower damage / KBG on the smashes, tilts, jab 3, dash attack): a rebuild from v14's / v19's
game.bin would undo those edits. `--game-base GAME.bin` makes that file the game.bin base (the other three files still
come from the folder), and each tool then checks that its game.bin differs from the base only in the scripts it writes.
The user's file is mod data: keep it out of git (pass its path).

  python3 tools/gigamac_acmd_base.py BASE_GAME.bin OUT_GAME.bin MOTION.mtable
      lists the scripts (motion slot, name hash) whose bytes differ between the two
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import acmd  # noqa: E402

KINDS = ('game', 'effect', 'sound', 'expression')


def path(acmd_dir, kind, game_base=None):
    """the base file for one ACMD kind: game_base for game when given, else ACMD_DIR/kind.bin"""
    if kind == 'game' and game_base:
        return game_base
    return os.path.join(acmd_dir, kind + '.bin')


def pop_option(args, name):
    """removes `name VALUE` from an argv list, returns VALUE (or None)"""
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return None


def script_bytes(f, h):
    sc = f.scripts.get(h)
    return None if sc is None else b''.join(c.encode() for c in sc)


def changed(base_file, out_file):
    """the name hashes of the scripts whose bytes differ (or that only one of the two has)"""
    a, b = acmd.ACMDFile.load(base_file), acmd.ACMDFile.load(out_file)
    return sorted(h for h in set(a.scripts) | set(b.scripts) if script_bytes(a, h) != script_bytes(b, h))


def check_only(base_file, out_file, mine, label):
    """raises when out_file differs from base_file outside the hashes in `mine`; returns the changed hashes"""
    diff = changed(base_file, out_file)
    extra = [h for h in diff if h not in mine]
    if extra:
        raise SystemExit('%s: %s differs from its base %s outside the scripts this tool writes: %s'
                         % (label, out_file, base_file, ', '.join('0x%08X' % h for h in extra)))
    return diff


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    d = open(sys.argv[3], 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    slot = {h: i for i, h in enumerate(mt)}
    for h in changed(sys.argv[1], sys.argv[2]):
        print('slot 0x%X  0x%08X' % (slot[h], h) if h in slot else 'no slot  0x%08X' % h)


if __name__ == '__main__':
    main()
