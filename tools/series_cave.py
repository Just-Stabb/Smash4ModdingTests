#!/usr/bin/env python3
"""New series marks (stage / music / trophy series symbols): Minecraft for Minecraft World.
Prints rpx_patch.py arguments.

  python3 tools/rpx_patch.py build/cross_f.rpx OUT.rpx ... $(python3 tools/series_cave.py)
  python3 tools/series_cave.py [--rpx RPX] [--add ID:NAME ...]     (default 0x2A:minecraft)
  python3 tools/series_cave.py --rpx EXE --add 0x2B:dragonquest --add 0x2C:myheroacademia   (on an exe with the cave)

A series ("mark") is an id (ui_stage_db's value [2], ui_mark_db.bin's rows) with a name, which picks
its textures (ui/replace[/append]/mark/mark_NN/mark_NN_<name>.nut, 0x02916DE0) and its text
(Mmen_MarkN_<name>). The names come from the id -> name table at 0x1033CEE0 (204 {u32 id, char*
name} pairs: {-1, ""} then smashbros 0 ... bayonetta 0x29, etc 0x63, the Vault's categories 0x190+,
the items 0x1F4+), read only through 0x0293DD44 (lis / li r4, 0xCC / addi -> the linear search
0x0293E92C(table, count, id & 0xFFFF)), case 7 of 0x0293DDD0(type, id), which ui_mark_db's loader
(0x0293DF98 loop) calls for each row to fill its name records (0x0293E018: +0x38 array, 0xC each).
The table can't grow in place (the next one starts at 0x1033D540), so the cave holds a copy with the
new pairs appended (the strings after it) and the stub points at it with the new count; its two
relocations (at 0x0293DD4A / 0x0293DD52, target 0x1033CEE0) are moved to the dead word. The startup code still fills the old
copy's {-1, ""} name (0x1033CEE4); the copy's is "" (never matched: ids are compared as u16).

On an executable that has the cave already (the stub reads lis 0x4B9 / li COUNT / addi: be400445 and every
executable built on it have 0x2A minecraft, count 0xCD), the cave is built again from that copy: its pairs kept
(the names the cave holds re-placed after the longer table), the new ones appended, the stub's count raised. The
stub's relocations were moved by the first build, so no reloc: argument then. So the step can be re-applied on
any executable of the chain, and on one that already has a series from --add it refuses that id.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rpx_patch  # noqa: E402

CAVE = 0x04B8B000
LIMIT = 0x04B8C000
TABLE = 0x1033CEE0
COUNT = 0xCC
STUB = 0x0293DD44               # mr r5, r3 / lis r3, 0x1034 / li r4, 0xCC / addi r3, r3, -0x3120 / b
RELOC_DUMMY = 0x037EE73C
RPX = os.path.join(HERE, '..', 'build', 'cross_f.rpx')
DEFAULT = [(0x2A, 'minecraft')]


def ha(v):
    return ((v + 0x8000) >> 16) & 0xFFFF


def lo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def table(rpx):
    """(pairs [(id, name pointer)], d, secs, cache, in_cave): the table the stub reads now"""
    d, _so, _se, secs = rpx_patch.load(rpx)
    cache = {}
    got = [rpx_patch.read_u32(d, secs, STUB + 4 * i, cache) for i in range(4)]
    want = [0x7C651B78, 0x3C601034, 0x388000CC, 0x3863CEE0]
    if got == want:
        at, n, in_cave = TABLE, COUNT, False
    else:
        assert got[0] == 0x7C651B78 and got[1] == 0x3C600000 | ha(CAVE) and got[2] >> 16 == 0x3880 \
            and got[3] == 0x38630000 | (lo(CAVE) & 0xFFFF), \
            'series_cave: the stub 0x%08X is neither the game\'s nor this cave\'s: %s' % (STUB, ['%08X' % w for w in got])
        at, n, in_cave = CAVE, got[2] & 0xFFFF, True
        assert n >= COUNT, n
    pairs = [(rpx_patch.read_u32(d, secs, at + 8 * i, cache), rpx_patch.read_u32(d, secs, at + 8 * i + 4, cache))
             for i in range(n)]
    if in_cave:     # the cave's copy starts with the game's table, as the first build wrote it
        game = [(rpx_patch.read_u32(d, secs, TABLE + 8 * i, cache), rpx_patch.read_u32(d, secs, TABLE + 8 * i + 4, cache))
                for i in range(COUNT)]
        assert [k for k, _p in pairs[:COUNT]] == [k for k, _p in game], 'series_cave: the cave copy is not the game table'
    return pairs, d, secs, cache, in_cave


def cstr(d, secs, cache, p):
    out = b''
    while True:
        w = struct.pack('>I', rpx_patch.read_u32(d, secs, p & ~3, cache))[p & 3:]
        for c in w:
            if c == 0:
                return out.decode('ascii')
            out += bytes([c])
        p = (p & ~3) + 4


def build(rpx=RPX, add=DEFAULT):
    pairs, d, secs, cache, in_cave = table(rpx)
    ids = {i for i, _p in pairs}
    for i, _n in add:
        assert i not in ids and 0 <= i < 0x10000, 'series_cave: id 0x%X is in the table already' % i
    # the names the cave holds (added by an earlier build): re-placed after the longer table
    old = [(k, cstr(d, secs, cache, p)) for k, p in pairs[COUNT:]] if in_cave else []
    keep = pairs[:COUNT]
    new = old + list(add)
    total = COUNT + len(new)
    strings_at = CAVE + 8 * total
    blob = b''
    names = []
    for _i, n in new:
        names.append(strings_at + len(blob))
        blob += n.encode('ascii') + b'\0'
        blob += b'\0' * (-len(blob) % 4)
    words = []
    for i, (k, p) in enumerate(keep):
        words += [k, 0 if i == 0 else p]                  # the {-1, ""} name: filled at startup in the old copy
    for (k, _n), p in zip(new, names):
        words += [k, p]
    words += list(struct.unpack('>%dI' % (len(blob) // 4), blob))
    assert CAVE + 4 * len(words) <= LIMIT
    patches = {CAVE + 4 * i: w for i, w in enumerate(words)}
    patches[STUB + 4] = 0x3C600000 | ha(CAVE)                         # lis r3, cave@ha
    patches[STUB + 8] = 0x38800000 | total                            # li r4, count
    patches[STUB + 12] = 0x38630000 | (lo(CAVE) & 0xFFFF)             # addi r3, r3, cave@l
    build.in_cave = in_cave
    return patches, total


def args(patches, in_cave=False):
    out = ['grow:0x%08X' % LIMIT] + ([] if in_cave else ['reloc:0x%08X-0x%08X=0x%08X' % (STUB + 4, STUB + 16, RELOC_DUMMY)])
    out += ['0x%08X=0x%08X' % kv for kv in sorted(patches.items())]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rpx', default=RPX)
    ap.add_argument('--add', action='append', default=[])
    a = ap.parse_args()
    add = [(int(x.split(':')[0], 0), x.split(':')[1]) for x in a.add] or DEFAULT
    patches, n = build(a.rpx, add)
    print(' '.join(args(patches, build.in_cave)))
    sys.stderr.write('series marks: %s; table 0x%08X (%d entries), stub 0x%08X\n'
                     % (', '.join('0x%X %s' % x for x in add), CAVE, n, STUB))


if __name__ == '__main__':
    main()
