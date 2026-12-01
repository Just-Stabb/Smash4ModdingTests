#!/usr/bin/env python3
"""Summarise a Smash 4 rollback harness run (Cemu patch 0007, docs/rollback-phase2.md) from its checksum log.

    rollback_report.py P2_smash4_checksums.log [--truth P1_smash4_checksums.log] [--first N]

The checksum log of a session with CEMU_SMASH4_RB set has, besides 0003-0006's lines:
  RB s region NAME 0xSTART 0xEND      the snapshot's regions
  K s F f N restore_ms rerun_ms saves_ms check_ms pages result killed
                                      a rollback at frame F back to f, re-running N frames; result: same, DIFFERS (sync test)
                                      or corrected (misprediction test)
  Q s frame from G_rerun G_first fields...
                                      sync test: re-running `frame` (from `from`) gave another gameplay checksum than its first run
  Y s F f bytes ranges first          sync test: the snapshot after re-running f .. F-1 differs from the first run's in `bytes`
  RB s totals ...                     the session's totals
It reports, per session: the regions, the rollbacks (how many, their results, the restore time, the re-run time per frame, the
time the re-run frames' saves and the checks took), the re-run checksum mismatches (Q) and the byte-check differences (Y), with
the first few frames of each. With --truth, it also compares the gameplay checksums (G lines) with the ground-truth log up to
the match's end (compare_checksums.py --to-end), which for the misprediction test is the result that counts.

Exit 0: every rollback gave the first run's state (no Q, no Y, no DIFFERS) and, with --truth, the G lines match up to the
match's end; 1: a difference; 2: bad input.
"""
import argparse
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_checksums  # noqa: E402


class RbSession:
    def __init__(self, index):
        self.index = index
        self.regions = []          # (name, start, end)
        self.rollbacks = []        # dicts
        self.q = []                # (frame, from, g_rerun, g_first, fields)
        self.y = []                # (frame, from, bytes, ranges, first)
        self.totals = None         # {key: value}
        self.match_end = None


def parse(path):
    sessions = {}

    def sess(i):
        if i not in sessions:
            sessions[i] = RbSession(i)
        return sessions[i]

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            p = line.split()
            try:
                if p[0] == "RB" and len(p) >= 3 and p[2] == "region":
                    sess(int(p[1])).regions.append((p[3], int(p[4], 16), int(p[5], 16)))
                elif p[0] == "RB" and len(p) >= 3 and p[2] == "totals":
                    items = p[3:]
                    sess(int(p[1])).totals = {items[i]: items[i + 1] for i in range(0, len(items) - 1, 2)}
                elif p[0] == "K":
                    s = sess(int(p[1]))
                    s.rollbacks.append({
                        "frame": int(p[2]), "from": int(p[3]), "frames": int(p[4]), "restore_ms": float(p[5]),
                        "rerun_ms": float(p[6]), "saves_ms": float(p[7]), "check_ms": float(p[8]), "pages": int(p[9]),
                        "result": p[10], "killed": int(p[11]) if len(p) > 11 else 0})
                elif p[0] == "Q":
                    sess(int(p[1])).q.append((int(p[2]), int(p[3]), p[4], p[5], " ".join(p[6:])))
                elif p[0] == "Y":
                    sess(int(p[1])).y.append((int(p[2]), int(p[3]), int(p[4]), int(p[5]), p[6] if len(p) > 6 else ""))
                elif p[0] == "E" and len(p) > 3 and p[3] == "match_end":
                    s = sess(int(p[1]))
                    if s.match_end is None:
                        s.match_end = int(p[2])
            except (IndexError, ValueError) as e:
                raise ValueError("%s:%d: can't read %r (%s)" % (path, lineno, line[:80], e))
    return sessions


def stats(values):
    if not values:
        return 0.0, 0.0
    return sum(values) / len(values), max(values)


def report(path, truth=None, first=5, out=sys.stdout):
    sessions = parse(path)
    if not sessions:
        print("%s: no rollback lines (RB / K / Q / Y): a session without CEMU_SMASH4_RB?" % path, file=out)
        return 2
    bad = 0
    for idx in sorted(sessions):
        s = sessions[idx]
        print("session %d" % idx, file=out)
        for name, start, end in s.regions:
            print("  region %s 0x%08X-0x%08X (%.1f MiB)" % (name, start, end, (end - start) / 1048576.0), file=out)
        n = len(s.rollbacks)
        if n:
            frames = sum(r["frames"] for r in s.rollbacks)
            results = {}
            for r in s.rollbacks:
                results[r["result"]] = results.get(r["result"], 0) + 1
            ra, rm = stats([r["restore_ms"] for r in s.rollbacks])
            per = [r["rerun_ms"] / r["frames"] for r in s.rollbacks if r["frames"]]
            pa, pm = stats(per)
            sa, _ = stats([r["saves_ms"] / r["frames"] for r in s.rollbacks if r["frames"]])
            ca, _ = stats([r["check_ms"] for r in s.rollbacks])
            ga, gm = stats([r["pages"] for r in s.rollbacks])
            print("  rollbacks: %d, re-running %d frames (frames %d-%d); results: %s" % (
                n, frames, s.rollbacks[0]["frame"], s.rollbacks[-1]["frame"],
                ", ".join("%s %d" % (k, results[k]) for k in sorted(results))), file=out)
            print("  restore: %.3f ms avg, %.3f max (%.0f pages avg, %d max)" % (ra, rm, ga, gm), file=out)
            print("  re-run: %.3f ms a frame avg, %.3f max; the re-run frames' saves %.3f ms a frame; checks %.3f ms a rollback" % (
                pa, pm, sa, ca), file=out)
            killed = sum(r["killed"] for r in s.rollbacks)
            if killed:
                print("  effects killed after re-runs (a misprediction's): %d" % killed, file=out)
            differs = [r for r in s.rollbacks if r["result"] == "DIFFERS"]
            if differs:
                bad += 1
                print("  DIFFERS at frames: %s" % " ".join(str(r["frame"]) for r in differs[:first]), file=out)
        else:
            print("  no rollback", file=out)
        if s.q:
            bad += 1
            print("  re-run gameplay checksum mismatches (Q): %d, the first at frame %d (re-run from %d)" % (len(s.q), s.q[0][0], s.q[0][1]), file=out)
            for q in s.q[:first]:
                print("    frame %d from %d: re-run %s, first run %s" % (q[0], q[1], q[2], q[3]), file=out)
        if s.y:
            bad += 1
            print("  byte-check differences (Y): %d, the first at frame %d (re-run from %d): %d bytes in %d ranges, from %s" % (
                len(s.y), s.y[0][0], s.y[0][1], s.y[0][2], s.y[0][3], s.y[0][4]), file=out)
            for y in s.y[1:first]:
                print("    frame %d from %d: %d bytes in %d ranges, from %s" % y, file=out)
        if s.totals:
            print("  totals: %s" % " ".join("%s=%s" % kv for kv in s.totals.items()), file=out)
        if s.match_end is not None:
            print("  match end (E): frame %d" % s.match_end, file=out)
    if truth:
        buf = io.StringIO()
        rc = compare_checksums.compare_logs(truth, path, out=buf, to_end=True)
        print("against the ground truth %s (G lines up to the match's end): %s" % (
            truth, "the same" if rc == 0 else "DIFFERENT" if rc == 1 else "can't compare"), file=out)
        for line in buf.getvalue().splitlines():
            print("  " + line, file=out)
        if rc != 0:
            bad += 1
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--truth", help="the ground truth's checksum log (compared up to the match's end)")
    ap.add_argument("--first", type=int, default=5, help="mismatches listed (default 5)")
    args = ap.parse_args(argv)
    try:
        return report(args.log, args.truth, args.first)
    except (OSError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
