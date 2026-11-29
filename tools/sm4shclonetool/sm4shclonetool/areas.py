"""(2.2) The shared executable standard: fixed reserved areas of the code space, one per tool, and the hook
dispatcher, so that patches made by different tools (and a master's own changes) can be put together without one
overwriting another.

Standard 1. Nothing here moves Sm4shCloneTool's own code space: its area starts where its code space always started
(0x04B78000), so every output it made before 2.2 already follows the standard. The other areas are reserved: no tool
writes them yet (Phase 3 of the merge design: a foreign master, the dispatcher, filling spare capacity).

Areas, patched cross_f.rpx and SD (the game's .text grown past 0x04B77E1C; absolute addresses). The whole standard
space is the 3 MB window 0x04B78000-0x04E78000 that Sm4shCloneTool's code space could grow to before 2.2
(exe.MAX_SPACE was 3 MB):

  id  owner                 start       size     end
   1  Sm4shCloneTool        0x04B78000  2 MB     0x04D78000   (its marker at +0, its parts: exe.layout)
   2  Sm4shEasyStageEditor  0x04D78000  256 KB   0x04DB8000
   3  spare                 0x04DB8000  128 KB   0x04DD8000
   4  spare                 0x04DD8000  128 KB   0x04DF8000
   0  master                0x04DF8000  512 KB   0x04E78000   (the master's own changes, carried patches)

  and inside area 1, the hub: 0x04B811E0-0x04B82000 (3616 bytes, 28 dispatchers), the hole between the tool's random
  select part and its weapons part that no part writes (past 0x04B811D0, the last of the file's import-call
  targets). The hub is where the dispatchers go because of the branch reach: a game hook is a relative b / bl, which
  reaches 32 MB; the lowest catalogued hook (sitecat.py) is at 0x02BCB5C0, so only 0x04B78000-0x04BCB5C0 is reachable
  from every hook, and the hub is in it. A slot's `b handler` reaches the whole window (3 MB), so handlers live in
  their tools' own areas.

  A tool writes only inside its own area (and the game words it hooks, through a dispatcher once Phase 3 is in).
  The text region (RPL file info) grows to the highest area written, as today.

Aroma (the plugin's cave, its .bss: patchset.AROMA_CAVE_KB + 64 KB): one format-3 file (format 2 in 2.3.x, 1 before), one link
base, one cave blob; the areas are packed in the order 1, 2, 3, 4, 0 (an empty area takes no room), each starting 64 KB-aligned
from the link base (so one delta relocates all of them and every LO16 stays valid), each sized to its need (rounded up
to 64 KB). The plugin's memory is the tightest: aroma_layout() refuses a set of areas that doesn't fit.

Cemu (a graphic pack): one patch group per area, each with its own cave (Cemu gives every group its own code cave)
and cave symbol (AREAS: group, symbol); the hub is in Sm4shCloneTool's group (`_cave + 0x91E0`), its dispatchers
referenced from the other groups by that symbol (Cemu resolves symbols across the groups of one pack: a comment in
its GraphicPack2PatchesApply.cpp, not tried).

The hook dispatcher (standard 1). At a game hook point H (a word some tool turns into `b` / `bl`), the first tool
that hooks H installs a dispatcher in the hub (a 0x80-byte block) and points H at its entry E; every tool that wants H registers in a
slot of its list instead of writing H again, and the slots run in order:

  E - 0x20  header, 8 words:
            +0x00  'S4DP' (0x53344450)
            +0x04  version 1 << 16 | flags (bit 0: H is a call hook, `bl E`; else `b E`)
            +0x08  H
            +0x0C  the word H held before (the game's; for a master made before the standard, the master's)
            +0x10  pre slots << 16 | post slots
            +0x14  offset from E of the owner table
            +0x18  0 (reserved)
            +0x1C  CRC-32 of the 7 words above (a damaged / foreign block is never written)
  E         the pre slots: one word each, `nop` (free) or `b handler`
            the displaced word, relocated to run here (a relative branch re-aimed at its target, through a veneer when
            far, the way patchset makes cave -> game branches)
            the post slots: as the pre slots
            the exit: `b H + 4` (a branch hook) / `blr` (a call hook: entered by `bl E`, LR = H + 4 all along)
  owners    one word a slot: 0 free, else area id << 24 | the tool's own tag (so it finds its slot again on a rebuild)
  veneer    4 words (lis / ori / mtctr / bctr) when the displaced word is a branch out of the hub's reach

  A handler is entered by `b` from its slot S with the registers of the hooked code (and LR as the hook left it), and
  leaves with `b S + 4`. It keeps every register its hook's contract doesn't name (as the tool's hooks already do;
  one that calls functions saves LR in its own frame). A pre handler sees the registers before the displaced word, a
  post handler after it. Kind / id dispatching handlers (every hook of Sm4shCloneTool: they act on their own kinds /
  ids and pass the others through) commute, so their order only matters for register-level dependencies.
  Chaining (the fallback for a master hook that is not a dispatcher, made before the standard): the dispatcher's
  displaced word is the master's own hook word, relocated (a `b T` / `bl T` from the slot list's place), so the
  master's code runs where the game's displaced word would have.

Patch packs (.s4pack) carry `fixed_ids` (decision 3: a creator asking for reserved ids; not used yet) and the area
of every raw segment (0 = the master's).
"""
import struct
import zlib

STANDARD = 1

MASTER, CLONETOOL, STAGEEDITOR, SPARE_A, SPARE_B = 0, 1, 2, 3, 4

# id: (name, rpx start, rpx size, Cemu group, Cemu cave symbol)
AREAS = {
    CLONETOOL: ('Sm4shCloneTool', 0x04B78000, 0x200000, 'Sm4shCloneTool_v288', '_cave'),
    STAGEEDITOR: ('Sm4shEasyStageEditor', 0x04D78000, 0x40000, 'Sm4shEasyStageEditor_v288', '_cave_sse'),
    SPARE_A: ('spare 3', 0x04DB8000, 0x20000, 'S4Spare3_v288', '_cave_spare3'),
    SPARE_B: ('spare 4', 0x04DD8000, 0x20000, 'S4Spare4_v288', '_cave_spare4'),
    MASTER: ('master', 0x04DF8000, 0x80000, 'S4Master_v288', '_cave_master'),
}
SPACE = (0x04B78000, 0x04E78000)          # the whole standard space (Sm4shCloneTool's 3 MB before 2.2)
HUB = (0x04B811E0, 0xE20)                 # the dispatchers: in area 1, a hole no part writes
LOWEST_HOOK = 0x02BCB5C0                  # the lowest catalogued b / bl hook (sitecat.py; the tests check it)
AROMA_ORDER = (CLONETOOL, STAGEEDITOR, SPARE_A, SPARE_B, MASTER)
AROMA_ALIGN = 0x10000

# the dispatcher
DISPATCH_MAGIC = 0x53344450               # 'S4DP'
DISPATCH_VERSION = 1
DISPATCH_HEADER = 0x20                    # bytes before the entry
DISPATCH_PRE = DISPATCH_POST = 4          # slots a dispatcher is made with
DISPATCH_STRIDE = 0x80                    # bytes a dispatcher takes in the hub (header, 8 slots, displaced word, exit,
                                          # 8 owners, a 4-word veneer for a far displaced branch)
NOP = 0x60000000
BLR = 0x4E800020


def area_of(addr):
    """the id of the area addr falls in (rpx layout), or None"""
    for i, (_n, lo, size, _g, _s) in AREAS.items():
        if lo <= addr < lo + size:
            return i
    return None


def name(i):
    return AREAS[i][0] if i in AREAS else 'area %d' % i


def check_layout():
    """the areas tile SPACE without overlap, the hub is inside area 1 and in every catalogued hook's reach (a
    self-check, run by the tests)"""
    spans = sorted((lo, lo + size) for _n, lo, size, _g, _s in AREAS.values())
    ok = spans[0][0] == SPACE[0] and spans[-1][1] == SPACE[1] and all(a[1] == b[0] for a, b in zip(spans, spans[1:]))
    lo, size = HUB
    c = AREAS[CLONETOOL]
    return ok and c[1] <= lo and lo + size <= c[1] + c[2] and lo + size - LOWEST_HOOK < 0x2000000 and \
        size // DISPATCH_STRIDE >= 28


def aroma_layout(needs, room):
    """{area id: offset from the link base} for areas needing needs[id] bytes, packed in AROMA_ORDER at 64 KB steps;
    raises ValueError when they don't fit room bytes (the plugin's CAVE_KB)"""
    out, at = {}, 0
    for i in AROMA_ORDER:
        n = needs.get(i, 0)
        if not n:
            continue
        out[i] = at
        at += (n + AROMA_ALIGN - 1) & ~(AROMA_ALIGN - 1)
    if at > room:
        raise ValueError('the areas need %d KB of the plugin\'s cave, it has %d KB' % (at >> 10, room >> 10))
    return out


def dispatch_header(hook, orig, call, pre=DISPATCH_PRE, post=DISPATCH_POST):
    """the 8 header words of a dispatcher for hook address `hook` (its displaced word orig)"""
    owners = 4 * (pre + 1 + post + 1)
    w = [DISPATCH_MAGIC, DISPATCH_VERSION << 16 | int(bool(call)), hook, orig, pre << 16 | post, owners, 0]
    crc = zlib.crc32(struct.pack('>7I', *w)) & 0xFFFFFFFF
    return w + [crc]


def read_dispatch(read, entry):
    """the dispatcher whose entry is `entry` (read(addr) -> word), or None: {hook, orig, call, pre, post, slots,
    owners}"""
    try:
        w = [read(entry - DISPATCH_HEADER + 4 * i) for i in range(8)]
    except (KeyError, IndexError):
        return None
    if w[0] != DISPATCH_MAGIC or w[1] >> 16 != DISPATCH_VERSION:
        return None
    if zlib.crc32(struct.pack('>7I', *w[:7])) & 0xFFFFFFFF != w[7]:
        return None
    pre, post = w[4] >> 16, w[4] & 0xFFFF
    slots = [read(entry + 4 * i) for i in range(pre)] + [read(entry + 4 * (pre + 1 + i)) for i in range(post)]
    owners = [read(entry + w[5] + 4 * i) for i in range(pre + post)]
    return {'hook': w[2], 'orig': w[3], 'call': bool(w[1] & 1), 'pre': pre, 'post': post, 'slots': slots,
            'owners': owners}
