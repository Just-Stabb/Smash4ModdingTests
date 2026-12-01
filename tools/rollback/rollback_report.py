#!/usr/bin/env python3
"""Summarise a Smash 4 rollback harness run (Cemu patch 0007, docs/rollback-phase2.md) from its checksum log.

    rollback_report.py P2_smash4_checksums.log [--truth P1_smash4_checksums.log] [--first N]

The checksum log of a session with CEMU_SMASH4_RB set has, besides 0003-0006's lines:
  RB s region NAME 0xSTART 0xEND      the snapshot's regions
  K s F f N restore_ms rerun_ms saves_ms check_ms pages result killed [wall_ms [fx_differ]]
                                      a rollback at frame F back to f, re-running N frames; result: same, DIFFERS (sync test)
                                      or corrected (misprediction test); 0008 adds the wall time from the restore to the check;
                                      0010 the effect requests the re-run made differently from the first run (effects rewound;
                                      - when they aren't)
  Q s frame from G_rerun G_first [which] fields...
                                      sync test: re-running `frame` (from `from`) gave another gameplay checksum than its first run;
                                      0008 adds `which`, the G fields that differ (comma-separated)
  A s frame kind 0xSTART 0xEND threads name...
                                      0008's write attribution: a range another thread changed (kind o), that the logic thread
                                      changed too (s), or that only the logic thread changed outside its step (d, the draw side);
                                      0009: only parked render threads (and the logic thread) changed it (r, kept in the snapshot)
  KT s F f wall_ms logic_ms steps_ms render_ms other_ms rest_ms
                                      0021: where a rollback's real time went, from the restore to the check: the logic thread's
                                      slices (its re-run steps among them), the parked render threads', the other threads', and the
                                      rest (no guest thread running)
  KH s F                              0026: a re-run pass reached its step (frame F), flushed: where an unfinished rollback got to
  KB s F f begin / KR s F f restored pages ms
                                      0009: a rollback begun / its restore done (flushed at once: a hang shows how far it got)
  Y s F f bytes ranges first          sync test: the snapshot after re-running f .. F-1 differs from the first run's in `bytes`
  H s F clock|plus1 0xADDR before after outside|left-out
                                      0011's hunt over one pass: a word equal to the match clock after it, or up by 1
  WW s F f 0xADDR... | when: values ...
                                      0011: watched words (the match clock, ...) live, restored, after each re-run pass's
                                      draw side (dN) and step (sN), for the first rollbacks
  DR s F n 0xADDR step|outside 0xTHREAD 0xLR 0xBEFORE 0xVALUE guest|host
                                      0012: a hardware watchpoint hit (DR0 writes to the match clock, DR1-3 accesses to
                                      candidate counters): the guest LR and the word before it (usually the bl to the code)
  T s F clock 0xPC 0xLR before after [draw|step] / T s F load 0xPC o|x count 0xFIRST 0xLAST 0xVALUE [draw|step]
                                      0013: one step traced in the interpreter: the instructions that changed the match clock,
                                      and those that loaded from outside the snapshot (o) or from bytes left out of it (x)
  TC s F 0xPC | depth 0xADDR (where) = value, written at 0xPC (lr ...) from 0xADDR ... | ...
                                      0015: where a clock write's value came from, followed back through the pass's loads and stores
  LX s F 0xSTART 0xEND why         0016: bytes the logic thread changed in its step that the snapshot leaves out, and why
  # [rb] CRASH REPORT: ...            0011: Cemu died (or a C++ exception was thrown) while rollbacks ran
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
        self.attrib = {}           # kind -> (ranges, bytes) from A lines
        self.begun = []            # 0009: KB lines (frame, from)
        self.restored = []         # 0009: KR lines (frame, from, pages, ms)
        self.match_end = None
        self.hunt = []             # 0011: H lines (frame, kind, addr, before, after, where)
        self.watch = []            # 0011: WW lines (frame, from, text)
        self.dr = []               # 0012: DR lines (frame, n, addr, phase, thread, lr, before, value, where)
        self.trace_clock = []      # 0013: T clock lines (frame, pc, lr, before, after)
        self.trace_loads = []      # 0013: T load lines (frame, pc, kind, count, first, last, value)
        self.trace_chains = []     # 0015: TC lines (frame, pc, text)
        self.left_out_step = []    # 0016: LX lines (start, end, why)
        self.kt = []               # 0021: KT lines (frame, from, wall, logic, steps, render, other, rest)
        self.reached = []          # 0026: KH lines (re-run frames whose step was reached)


class Sessions(dict):
    """session index -> RbSession; .crashes: 0011's crash report lines (they carry no session)"""
    crashes = ()


def parse(path):
    sessions = Sessions()

    def sess(i):
        if i not in sessions:
            sessions[i] = RbSession(i)
        return sessions[i]

    crashes = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if line.startswith("# [rb] CRASH REPORT:"):
                crashes.append(line[len("# [rb] "):])
                continue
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
                        "result": p[10], "killed": int(p[11]) if len(p) > 11 else 0,
                        "wall_ms": float(p[12]) if len(p) > 12 else None,
                        "fx_differ": int(p[13]) if len(p) > 13 and p[13] != "-" else None})
                elif p[0] == "Q":
                    which = ""
                    rest = p[6:]
                    if rest and "=" not in rest[0]:
                        which, rest = rest[0], rest[1:]
                    sess(int(p[1])).q.append((int(p[2]), int(p[3]), p[4], p[5], " ".join(rest), "" if which == "-" else which))
                elif p[0] == "H":
                    sess(int(p[1])).hunt.append((int(p[2]), p[3], int(p[4], 16), int(p[5]), int(p[6]), p[7]))
                elif p[0] == "DR":
                    sess(int(p[1])).dr.append((int(p[2]), int(p[3]), int(p[4], 16), p[5], int(p[6], 16), int(p[7], 16), int(p[8], 16),
                                               int(p[9], 16), p[10]))
                elif p[0] == "T" and p[3] == "clock":
                    sess(int(p[1])).trace_clock.append((int(p[2]), int(p[4], 16), int(p[5], 16), int(p[6]), int(p[7]), p[8] if len(p) > 8 else ""))
                elif p[0] == "T" and p[3] == "load":
                    sess(int(p[1])).trace_loads.append((int(p[2]), int(p[4], 16), p[5], int(p[6]), int(p[7], 16), int(p[8], 16), int(p[9], 16),
                                                        p[10] if len(p) > 10 else ""))
                elif p[0] == "LX":
                    sess(int(p[1])).left_out_step.append((int(p[3], 16), int(p[4], 16), " ".join(p[5:])))
                elif p[0] == "TC":
                    sess(int(p[1])).trace_chains.append((int(p[2]), int(p[3], 16), line.split(" ", 4)[4] if len(p) > 4 else ""))
                elif p[0] == "WW":
                    sess(int(p[1])).watch.append((int(p[2]), int(p[3]), line.split(" ", 4)[4] if len(p) > 4 else ""))
                elif p[0] == "KH":
                    sess(int(p[1])).reached.append(int(p[2]))
                elif p[0] == "KT":
                    sess(int(p[1])).kt.append((int(p[2]), int(p[3])) + tuple(float(x) for x in p[4:10]))
                elif p[0] == "KB":
                    sess(int(p[1])).begun.append((int(p[2]), int(p[3])))
                elif p[0] == "KR":
                    sess(int(p[1])).restored.append((int(p[2]), int(p[3]), int(p[5]), float(p[6])))
                elif p[0] == "A":
                    s = sess(int(p[1]))
                    n, b = s.attrib.get(p[3], (0, 0))
                    s.attrib[p[3]] = (n + 1, b + int(p[5], 16) - int(p[4], 16))
                elif p[0] == "Y":
                    sess(int(p[1])).y.append((int(p[2]), int(p[3]), int(p[4]), int(p[5]), p[6] if len(p) > 6 else ""))
                elif p[0] == "E" and len(p) > 3 and p[3] == "match_end":
                    s = sess(int(p[1]))
                    if s.match_end is None:
                        s.match_end = int(p[2])
            except (IndexError, ValueError) as e:
                raise ValueError("%s:%d: can't read %r (%s)" % (path, lineno, line[:80], e))
    sessions.crashes = crashes
    return sessions


def stats(values):
    if not values:
        return 0.0, 0.0
    return sum(values) / len(values), max(values)


def report(path, truth=None, first=5, out=sys.stdout):
    sessions = parse(path)
    if not sessions and not sessions.crashes:
        print("%s: no rollback lines (RB / K / KB / Q / Y): a session without CEMU_SMASH4_RB?" % path, file=out)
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
            walls = [r["wall_ms"] for r in s.rollbacks if r["wall_ms"] is not None]
            ca, _ = stats([r["check_ms"] for r in s.rollbacks])
            ga, gm = stats([r["pages"] for r in s.rollbacks])
            print("  rollbacks: %d, re-running %d frames (frames %d-%d); results: %s" % (
                n, frames, s.rollbacks[0]["frame"], s.rollbacks[-1]["frame"],
                ", ".join("%s %d" % (k, results[k]) for k in sorted(results))), file=out)
            print("  restore: %.3f ms avg, %.3f max (%.0f pages avg, %d max)" % (ra, rm, ga, gm), file=out)
            print("  re-run: %.3f ms a frame avg, %.3f max; the re-run frames' saves %.3f ms a frame; checks %.3f ms a rollback" % (
                pa, pm, sa, ca), file=out)
            if walls:
                wa, wm = stats(walls)
                print("  a rollback from its restore to its check (the re-run passes, in real time): %.1f ms avg, %.1f max" % (wa, wm), file=out)
            if s.kt:
                n = float(len(s.kt))
                avg = [sum(k[i] for k in s.kt) / n for i in range(2, 8)]
                print("  where it went (KT, avg ms): wall %.2f = the logic thread %.2f (its re-run steps %.2f, the rest its draw side and "
                      "loop) + the render threads %.2f + other threads %.2f + no guest thread %.2f" % (
                          avg[0], avg[1], avg[2], avg[3], avg[4], avg[5]), file=out)
            killed = sum(r["killed"] for r in s.rollbacks)
            if killed:
                print("  effects killed after re-runs (a misprediction's): %d" % killed, file=out)
            fx = [r for r in s.rollbacks if r.get("fx_differ") is not None]
            if fx:
                fxd = [r for r in fx if r["fx_differ"] and r["result"] != "corrected"]
                print("  effects rewound: re-run effect requests not the first run's (sync rollbacks): %d, in %d rollbacks%s" % (
                    sum(r["fx_differ"] for r in fxd), len(fxd),
                    (", the first at frame %d" % fxd[0]["frame"]) if fxd else ""), file=out)
                if fxd:
                    bad += 1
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
                print("    frame %d from %d: re-run %s, first run %s%s" % (q[0], q[1], q[2], q[3], (", fields " + q[5]) if q[5] else ""), file=out)
            fields = {}
            for q in s.q:
                for f in q[5].split(","):
                    if f:
                        fields[f] = fields.get(f, 0) + 1
            if fields:
                print("  fields that differ, by how many mismatches: %s" % ", ".join("%s %d" % kv for kv in sorted(fields.items(), key=lambda kv: -kv[1])), file=out)
        if s.y:
            bad += 1
            print("  byte-check differences (Y): %d, the first at frame %d (re-run from %d): %d bytes in %d ranges, from %s" % (
                len(s.y), s.y[0][0], s.y[0][1], s.y[0][2], s.y[0][3], s.y[0][4]), file=out)
            for y in s.y[1:first]:
                print("    frame %d from %d: %d bytes in %d ranges, from %s" % y, file=out)
        if len(s.begun) > len(s.rollbacks):
            bad += 1
            last = s.begun[-1]
            print("  UNFINISHED: %d rollbacks begun, %d finished; the last began at frame %d (back to %d), %s" % (
                len(s.begun), len(s.rollbacks), last[0], last[1],
                "its restore done" if s.restored and s.restored[-1][:2] == last else "its restore not done"), file=out)
            after = [f for f in s.reached if last[1] <= f < last[0]]
            if s.restored and s.restored[-1][:2] == last:
                print("    re-run steps reached after it (KH): %s" % (" ".join(str(f) for f in after[-4:]) if after else
                      "none (it died in the draw side of the first re-run pass, or before)"), file=out)
        if s.attrib:
            names = {"o": "only other threads", "s": "the logic thread and another", "d": "only the logic thread outside its step (the draw side)",
                     "r": "only parked render threads (kept in the snapshot)"}
            for k in sorted(s.attrib):
                print("  attribution (A lines), %s: %d ranges, %d bytes" % (names.get(k, k), s.attrib[k][0], s.attrib[k][1]), file=out)
        if s.totals:
            print("  totals: %s" % " ".join("%s=%s" % kv for kv in s.totals.items()), file=out)
        if s.match_end is not None:
            print("  match end (E): frame %d" % s.match_end, file=out)
        if s.left_out_step:
            print("  the logic thread changed, in its step, %d left-out ranges (LX):" % len(s.left_out_step), file=out)
            for a, z, why in s.left_out_step[:first * 2]:
                print("    0x%08X-0x%08X: %s" % (a, z, why), file=out)
        if s.hunt:
            clock = [h for h in s.hunt if h[1] == "clock"]
            plus = [h for h in s.hunt if h[1] == "plus1"]
            print("  the clock hunt (H) over frame %d: %d words equal to the clock, %d up by 1" % (s.hunt[0][0], len(clock), len(plus)), file=out)
            for h in (clock + plus)[:first * 4]:
                print("    %s 0x%08X: %d -> %d (%s)" % ("= clock" if h[1] == "clock" else "+1", h[2], h[3], h[4], h[5]), file=out)
        if s.dr:
            print("  watchpoint hits (DR): %d" % len(s.dr), file=out)
            for h in s.dr[:first * 4]:
                b = h[6]
                call = ""
                if (b & 0xFC000003) == 0x48000001:
                    off = b & 0x03FFFFFC
                    if off & 0x02000000:
                        off -= 0x04000000
                    call = ", after bl 0x%08X" % ((h[5] - 4 + off) & 0xFFFFFFFF)
                print("    DR%d 0x%08X frame %d %s, thread 0x%08X, lr 0x%08X%s, value 0x%08X (%s)" % (h[1], h[2], h[0], h[3], h[4], h[5], call, h[7], h[8]), file=out)
        if s.trace_clock or s.trace_loads:
            print("  traced step (T): the match clock changed %d times; %d instructions loaded from outside the snapshot, %d from bytes left out" % (
                len(s.trace_clock), sum(1 for t in s.trace_loads if t[2] == "o"), sum(1 for t in s.trace_loads if t[2] == "x")), file=out)
            for t in s.trace_clock[:first]:
                print("    frame %d: the clock %d -> %d at 0x%08X (lr 0x%08X)%s" % (t[0], t[3], t[4], t[1], t[2], (", " + t[5]) if t[5] else ""), file=out)
            for c in s.trace_chains[:first]:
                print("    frame %d: the clock write at 0x%08X took its value from: %s" % (c[0], c[1], c[2].strip(" |")), file=out)
            for t in [t for t in s.trace_loads if t[2] == "o"][:first * 4]:
                print("    frame %d: 0x%08X loads 0x%08X x%d (first value 0x%08X)%s" % (t[0], t[1], t[4], t[3], t[6], (", " + t[7]) if t[7] else ""), file=out)
        for w in s.watch[:first]:
            print("  watched words (WW), the rollback at frame %d back to %d: %s" % (w[0], w[1], w[2]), file=out)
    for c in sessions.crashes:
        bad += 1
        print(c, file=out)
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
