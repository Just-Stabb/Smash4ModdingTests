#!/usr/bin/env python3
"""Renumber a console checksum log's frames to a Cemu log's, so tools/rollback/compare_checksums.py can compare them.

  python3 tools/wiiu_rb_probe/align_frames.py CEMU_smash4_checksums.log CONSOLE_rb_checksums.log OUT.log
         [--session CONSOLE:CEMU ...]

The Cemu probe numbers a session's frames from its first battle logic step (s_frame); the console plugin
(tools/wiiu_rb_probe) can't see that step without hooking the game's code, so it numbers each line by the battle's own
counter (the battle singleton +0x14, "battle_frames" in the V world lines both logs write). For each console session
this finds the Cemu frame whose V world line has the same battle_frames as a console line, takes the difference (it
must be the same for every such pair: else it stops and says where it isn't) and writes the console log with every
G / V line's frame moved by it and its session number set to the Cemu session's. By default console session N goes with
Cemu session N; --session 1:3 pairs console session 1 with Cemu session 3.
"""
import argparse
import re
import sys

WORLD = re.compile(r"\bbattle_frames=(\d+)")


def world_frames(path):
    """{session: {battle_frames: frame}} from a log's V world lines"""
    out = {}
    with open(path, errors="replace") as f:
        for line in f:
            p = line.split(" ", 3)
            if len(p) < 4 or p[0] != "V" or not p[3].startswith("world "):
                continue
            m = WORLD.search(p[3])
            if not m:
                continue
            out.setdefault(int(p[1]), {}).setdefault(int(m.group(1)), int(p[2]))
    return out


def offsets(cemu, console, pairs):
    """{console session: (cemu session, offset)}; raises ValueError when the pairs disagree"""
    res = {}
    for cs in sorted(console):
        es = pairs.get(cs, cs)
        if es not in cemu:
            continue
        diffs = {}
        for bf, frame in console[cs].items():
            if bf in cemu[es]:
                diffs.setdefault(cemu[es][bf] - frame, []).append(bf)
        if not diffs:
            continue
        if len(diffs) > 1:
            parts = ", ".join("%+d at battle_frames %s" % (d, sorted(b)[:3]) for d, b in sorted(diffs.items()))
            raise ValueError("console session %d / Cemu session %d: the frames don't move by one amount (%s): the two runs "
                             "don't step the battle the same way (a pause, a held frame?)" % (cs, es, parts))
        res[cs] = (es, next(iter(diffs)))
    return res


def rewrite(console_path, out_path, moves):
    kept = dropped = 0
    with open(console_path, errors="replace") as f, open(out_path, "w") as o:
        for line in f:
            p = line.rstrip("\n").split(" ", 3)
            if len(p) >= 3 and p[0] in ("G", "V") and p[1].isdigit() and p[2].lstrip("-").isdigit():
                s = int(p[1])
                if s not in moves:
                    dropped += 1
                    continue
                es, d = moves[s]
                p[1], p[2] = str(es), str(int(p[2]) + d)
                o.write(" ".join(p) + "\n")
                kept += 1
            elif p and p[0] in ("G", "V"):
                dropped += 1
            else:
                o.write(line if line.endswith("\n") else line + "\n")
    return kept, dropped


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cemu")
    ap.add_argument("console")
    ap.add_argument("out")
    ap.add_argument("--session", action="append", default=[], help="CONSOLE:CEMU session numbers to pair")
    a = ap.parse_args(argv)
    pairs = {}
    for s in a.session:
        c, e = s.split(":")
        pairs[int(c)] = int(e)
    try:
        moves = offsets(world_frames(a.cemu), world_frames(a.console), pairs)
    except ValueError as e:
        print("align_frames: %s" % e, file=sys.stderr)
        return 2
    if not moves:
        print("align_frames: no console session has a battle_frames value the Cemu log also has (V world lines: the Cemu "
              "probe writes them every CEMU_SMASH4_GAMEPLAY_VALUES frames; set it to 1)", file=sys.stderr)
        return 2
    for cs, (es, d) in sorted(moves.items()):
        print("console session %d -> Cemu session %d: frames %+d" % (cs, es, d))
    kept, dropped = rewrite(a.console, a.out, moves)
    print("%d G / V lines written to %s, %d left out (sessions with no match)" % (kept, a.out, dropped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
