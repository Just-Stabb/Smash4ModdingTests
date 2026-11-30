#!/usr/bin/env python3
"""Compare two Smash 4 determinism runs (Cemu patch 0003, docs/rollback-phase1.md).

Two checksum logs (smash4_checksums.log):
    compare_checksums.py A_smash4_checksums.log B_smash4_checksums.log
  reports, per session, the first frame whose checksum differs, which regions differ there, and (from the logs'
  B lines) which 64 KiB blocks differ, as address ranges with the region they're in. Exit 0: every frame both logs
  have is equal; 1: a difference; 2: bad input.

Two dumps (smash4_dump_s<session>_f<frame>.bin):
    compare_checksums.py A.bin B.bin
  reports the byte ranges that differ, mapped to the region names and offsets, and whether they fall in a range the
  checksum leaves out (X lines: host-timed fields, thread objects and stacks).

Options: --ranges N (ranges listed per region, default 40), --gap G (dump diffs closer than G bytes merge, default 16).
"""
import argparse
import sys

BLOCK = 0x10000
DUMP_MAGIC = b"S4DUMP01\n"


# ---------------------------------------------------------------------------------------------------------------
# checksum logs

class Session:
    def __init__(self, index):
        self.index = index
        self.battle_seed = None
        self.regions = []          # (name, start, size)
        self.excluded = []         # (start, end, why); start None for "threads"
        self.frames = {}           # frame -> (world, total, {region: hash})
        self.order = []            # frames in file order
        self.blocks = []           # (frame, [(region, block, hash)]) in file order
        self.end = None            # (frame, last_world_frame, why)


def parse_log(path):
    sessions = {}

    def sess(i):
        if i not in sessions:
            sessions[i] = Session(i)
        return sessions[i]

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            kind = parts[0]
            try:
                if kind == "S":
                    s = sess(int(parts[1]))
                    if len(parts) >= 4 and parts[2] == "battle_seed":
                        s.battle_seed = int(parts[3], 16)
                elif kind == "R":
                    sess(int(parts[1])).regions.append((parts[2], int(parts[3], 16), int(parts[4], 16)))
                elif kind == "X":
                    s = sess(int(parts[1]))
                    if parts[2] == "threads":
                        s.excluded.append((None, None, " ".join(parts[4:]) or "threads"))
                    else:
                        s.excluded.append((int(parts[2], 16), int(parts[3], 16), " ".join(parts[4:])))
                elif kind == "F":
                    s = sess(int(parts[1]))
                    frame = int(parts[2])
                    fields = {}
                    for item in parts[5:]:
                        name, _, h = item.partition("=")
                        fields[name] = h
                    if frame not in s.frames:
                        s.order.append(frame)
                    s.frames[frame] = (int(parts[3]), parts[4], fields)
                elif kind == "B":
                    s = sess(int(parts[1]))
                    frame = int(parts[2])
                    items = []
                    for item in parts[3:]:
                        name, idx, h = item.rsplit(":", 2)
                        items.append((name, int(idx), h))
                    s.blocks.append((frame, items))
                elif kind == "E":
                    s = sess(int(parts[1]))
                    last = int(parts[4]) if len(parts) > 4 and parts[3] == "last_world_frame" else None
                    s.end = (int(parts[2]), last, " ".join(parts[5:]))
            except (IndexError, ValueError) as e:
                raise ValueError("%s:%d: can't read %r (%s)" % (path, lineno, line[:80], e))
    return sessions


def blocks_at(session, frame):
    """The block hashes as of `frame`: every B line up to it applied in order."""
    state = {}
    for f, items in session.blocks:
        if f > frame:
            break
        for name, idx, h in items:
            state[(name, idx)] = h
    return state


def coalesce(blocks):
    """[(start, end)] from sorted block start addresses."""
    out = []
    for a in sorted(blocks):
        if out and out[-1][1] == a:
            out[-1][1] = a + BLOCK
        else:
            out.append([a, a + BLOCK])
    return [tuple(r) for r in out]


def overlaps(start, end, excluded):
    whys = []
    for a, b, why in excluded:
        if a is None:
            continue
        if a < end and b > start:
            whys.append("0x%08X-0x%08X %s" % (a, b, why))
    return whys


def compare_logs(path_a, path_b, max_ranges=40, out=sys.stdout):
    a, b = parse_log(path_a), parse_log(path_b)
    differ = False
    if not a or not b:
        print("no sessions in %s" % (path_a if not a else path_b), file=out)
        return 2
    only = sorted(set(a) ^ set(b))
    if only:
        print("sessions in only one log: %s" % ", ".join(str(i) for i in only), file=out)
    for i in sorted(set(a) & set(b)):
        sa, sb = a[i], b[i]
        print("session %d:" % i, file=out)
        if sa.battle_seed != sb.battle_seed:
            print("  battle seeds differ: 0x%08X vs 0x%08X (not the same match)" % (sa.battle_seed or 0, sb.battle_seed or 0), file=out)
        if sa.regions != sb.regions:
            print("  regions differ:\n    A %s\n    B %s" % (sa.regions, sb.regions), file=out)
        common = sorted(set(sa.frames) & set(sb.frames))
        if not common:
            print("  no frame in both logs", file=out)
            differ = True
            continue
        diff_frames = [f for f in common if sa.frames[f][1] != sb.frames[f][1]]
        world = [f for f in common if sa.frames[f][0] and sb.frames[f][0]]
        ends = []
        for name, s in (("A", sa), ("B", sb)):
            if s.end:
                ends.append("%s ended at frame %d (battle world last stepped at %s)" % (name, s.end[0], s.end[1]))
        print("  frames compared: %d (%d-%d), %d with a battle step; A has %d, B %d%s" % (
            len(common), common[0], common[-1], len(world), len(sa.frames), len(sb.frames),
            ("; " + "; ".join(ends)) if ends else ""), file=out)
        if not diff_frames:
            print("  IDENTICAL: every frame both logs have matches", file=out)
            continue
        differ = True
        first = diff_frames[0]
        wa, ta, fa = sa.frames[first]
        wb, tb, fb = sb.frames[first]
        last_world = None
        for s in (sa, sb):
            if s.end and s.end[1] is not None:
                last_world = s.end[1] if last_world is None else min(last_world, s.end[1])
        note = ""
        if last_world is not None and first > last_world:
            note = " (after the battle world's last step: the match had ended)"
        print("  FIRST DIFFERENCE at frame %d%s: total %s vs %s; battle step in that frame A %d B %d" % (
            first, note, ta, tb, wa, wb), file=out)
        healed = [f for f in common if f > first and f not in diff_frames]
        print("  frames that differ: %d of %d from frame %d on%s" % (
            len(diff_frames), len([f for f in common if f >= first]), first,
            "; equal again at %d frames after it (first %d)" % (len(healed), healed[0]) if healed else ""), file=out)
        names = [n for n in fa if fa.get(n) != fb.get(n)]
        print("  regions that differ there: %s" % (", ".join(names) or "none (the totals differ but no region field: different region lists?)"), file=out)
        if sa.blocks and sb.blocks:
            ba, bb = blocks_at(sa, first), blocks_at(sb, first)
            keys = set(ba) | set(bb)
            starts = {r[0]: r for r in sa.regions}
            by_region = {}
            for key in keys:
                if ba.get(key) != bb.get(key):
                    by_region.setdefault(key[0], []).append(key[1])
            for name in sorted(by_region):
                reg = starts.get(name)
                if not reg:
                    print("    %s: blocks %s" % (name, sorted(by_region[name])[:max_ranges]), file=out)
                    continue
                addrs = [reg[1] + idx * BLOCK for idx in by_region[name]]
                ranges = coalesce(addrs)
                print("    %s (0x%08X+0x%X): %d blocks of 64 KiB differ, %d ranges:" % (name, reg[1], reg[2], len(addrs), len(ranges)), file=out)
                for start, end in ranges[:max_ranges]:
                    end = min(end, reg[1] + reg[2])
                    ex = overlaps(start, end, sa.excluded)
                    print("      0x%08X-0x%08X (%s+0x%X, %d KiB)%s" % (
                        start, end, name, start - reg[1], (end - start) // 1024,
                        ("  partly left out: " + "; ".join(ex[:3])) if ex else ""), file=out)
                if len(ranges) > max_ranges:
                    print("      ... %d more" % (len(ranges) - max_ranges), file=out)
        else:
            print("  (no B lines in %s: block positions unknown; CEMU_SMASH4_CHECKSUM_BLOCKS=0?)" % ("A" if not sa.blocks else "B"), file=out)
        if sa.excluded:
            print("  left out of the hashes (A's X lines): %d ranges, plus thread objects and stacks" % len([e for e in sa.excluded if e[0] is not None]), file=out)
    return 1 if differ else 0


# ---------------------------------------------------------------------------------------------------------------
# dumps

def parse_dump(path):
    with open(path, "rb") as f:
        data = f.read()
    if not data.startswith(DUMP_MAGIC):
        raise ValueError("%s isn't a dump (no S4DUMP01 header)" % path)
    end = data.find(b"\nEND\n")
    if end < 0:
        raise ValueError("%s: no END line" % path)
    header = data[len(DUMP_MAGIC):end].decode("utf-8", "replace").split("\n")
    body = memoryview(data)[end + len(b"\nEND\n"):]
    info = {"session": None, "frame": None, "why": "", "regions": [], "excluded": []}
    for line in header:
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "session":
            info["session"] = int(parts[1])
            info["frame"] = int(parts[3])
            info["why"] = " ".join(parts[5:])
        elif parts[0] == "R":
            info["regions"].append((parts[1], int(parts[2], 16), int(parts[3], 16)))
        elif parts[0] == "X":
            info["excluded"].append((int(parts[1], 16), int(parts[2], 16), " ".join(parts[3:])))
    off = 0
    info["data"] = {}
    for name, start, size in info["regions"]:
        if off + size > len(body):
            raise ValueError("%s: region %s cut short" % (path, name))
        info["data"][name] = body[off:off + size]
        off += size
    return info


def diff_bytes(x, y, gap):
    """Differing byte ranges [(start, end)] of two equal-length buffers, merged when closer than `gap`."""
    n = min(len(x), len(y))
    ranges = []
    CH = 4096
    for c in range(0, n, CH):
        e = min(c + CH, n)
        if x[c:e] == y[c:e]:
            continue
        for s in range(c, e, 64):
            t = min(s + 64, e)
            if x[s:t] == y[s:t]:
                continue
            xs, ys = bytes(x[s:t]), bytes(y[s:t])
            for i in range(t - s):
                if xs[i] != ys[i]:
                    p = s + i
                    if ranges and p - ranges[-1][1] < gap:
                        ranges[-1][1] = p + 1
                    else:
                        ranges.append([p, p + 1])
    if len(x) != len(y):
        ranges.append([n, max(len(x), len(y))])
    return [tuple(r) for r in ranges]


def compare_dumps(path_a, path_b, max_ranges=40, gap=16, out=sys.stdout):
    a, b = parse_dump(path_a), parse_dump(path_b)
    print("A: session %s frame %s (%s); B: session %s frame %s (%s)" % (
        a["session"], a["frame"], a["why"], b["session"], b["frame"], b["why"]), file=out)
    if (a["session"], a["frame"]) != (b["session"], b["frame"]):
        print("WARNING: the dumps are of different frames", file=out)
    excluded = a["excluded"] + [e for e in b["excluded"] if e not in a["excluded"]]
    regs_b = {r[0]: r for r in b["regions"]}
    total = 0
    for name, start, size in a["regions"]:
        if name not in regs_b:
            print("%s: only in A" % name, file=out)
            continue
        _, start_b, size_b = regs_b[name]
        if (start_b, size_b) != (start, size):
            print("%s: placed differently (A 0x%08X+0x%X, B 0x%08X+0x%X); compared by offset" % (name, start, size, start_b, size_b), file=out)
        ranges = diff_bytes(a["data"][name], b["data"][name], gap)
        nbytes = sum(e - s for s, e in ranges)
        if not ranges:
            print("%s (0x%08X+0x%X): identical" % (name, start, size), file=out)
            continue
        live = [r for r in ranges if not overlaps(start + r[0], start + r[1], excluded)]
        total += sum(e - s for s, e in live)
        print("%s (0x%08X+0x%X): %d bytes differ in %d ranges (%d ranges outside the left-out fields)" % (
            name, start, size, nbytes, len(ranges), len(live)), file=out)
        for s, e in ranges[:max_ranges]:
            ex = overlaps(start + s, start + e, excluded)
            xa = bytes(a["data"][name][s:min(e, s + 16)]).hex()
            xb = bytes(b["data"][name][s:min(e, s + 16)]).hex() if s < len(b["data"][name]) else ""
            print("  0x%08X-0x%08X (%s+0x%X, %d bytes): A %s B %s%s" % (
                start + s, start + e, name, s, e - s, xa, xb, ("  [left out: %s]" % "; ".join(ex[:2])) if ex else ""), file=out)
        if len(ranges) > max_ranges:
            print("  ... %d more ranges" % (len(ranges) - max_ranges), file=out)
    for name in regs_b:
        if name not in {r[0] for r in a["regions"]}:
            print("%s: only in B" % name, file=out)
    print("differing bytes outside the left-out fields: %d" % total, file=out)
    return 1 if total else 0


def is_dump(path):
    with open(path, "rb") as f:
        return f.read(len(DUMP_MAGIC)) == DUMP_MAGIC


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--ranges", type=int, default=40, help="ranges listed per region (default 40)")
    ap.add_argument("--gap", type=int, default=16, help="dumps: differences closer than this many bytes merge (default 16)")
    args = ap.parse_args(argv)
    try:
        da, db = is_dump(args.a), is_dump(args.b)
        if da != db:
            print("one file is a dump and the other a checksum log", file=sys.stderr)
            return 2
        if da:
            return compare_dumps(args.a, args.b, args.ranges, args.gap)
        return compare_logs(args.a, args.b, args.ranges)
    except (OSError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
