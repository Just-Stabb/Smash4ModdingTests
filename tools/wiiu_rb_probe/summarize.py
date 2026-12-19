#!/usr/bin/env python3
"""The key numbers of an rb_probe run (v0.1 or v0.2), from the folder the user sends (sd:/wiiu/rb_probe/).

  python3 -I tools/wiiu_rb_probe/summarize.py FOLDER [--mid FIRST LAST]

FOLDER holds rb_probe.log, rb_frames.csv and rb_checksums.log (any may be missing). The files are data: they are only read
and parsed, nothing in them is run. --mid sets the battle frames counted as "mid-match" (600 to 7000 by default: after the
match's start, which holds the load, and before its end).

Prints:
- the game's place (code / data moves) and the G lines written;
- frame pacing: every pass, and mid-match (average, the display's rate from it, p50 / p99 / p99.9 / max, passes over 25 ms),
  each session's start and end maxima;
- the main thread: its waits, its busy time (the pass less its waits), the game's own (busy less the G line), its core time
  and core (v0.2); "not measured" when the column is 0 throughout (v0.1's core time); k against Cemu's 1.4 - 1.9 ms;
- the G line's cost;
- the copy tests: each method's median MB/s at 64 KiB / 1 MiB / 4 MiB, over the cores that ran it (v0.1's "first" column,
  printed 100 times too large by a format bug, is divided by 100), and what a save of 1 / 4 MiB costs at the best one;
- memory ([mem]), the core-time calibration ([coretime]), the waits ([waits]), threads, stalls and the SD card ([log]).
"""
import csv
import math
import os
import re
import sys

CEMU_MAIN_MS = (1.4, 1.9)   # Cemu's main (logic) thread a frame, phase 0 (docs/rollback-netplay.md)


def pct(sorted_vals, p):
    """nearest rank"""
    if not sorted_vals:
        return 0
    rank = max(1, math.ceil(p * len(sorted_vals)))
    return sorted_vals[min(rank, len(sorted_vals)) - 1]


def ms(us):
    return us / 1000.0


def read_lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return None


# ---- rb_frames.csv
def read_frames(path):
    try:
        with open(path, encoding="utf-8", errors="replace", newline="") as f:
            rows = list(csv.DictReader(f))
    except OSError:
        return None, []
    out = []
    for r in rows:
        try:
            out.append({k: int(v) for k, v in r.items() if k is not None and v not in (None, "")})
        except ValueError:
            continue
    cols = list(rows[0].keys()) if rows else []
    return cols, out


def dist_line(vals):
    s = sorted(vals)
    if not s:
        return "none"
    return "avg %.3f ms, p50 %.3f, p99 %.3f, p99.9 %.3f, max %.3f (%d passes)" % (
        ms(sum(s) / len(s)), ms(pct(s, .5)), ms(pct(s, .99)), ms(pct(s, .999)), ms(s[-1]), len(s))


def frames_report(cols, rows, mid):
    out = []
    if not rows:
        return ["rb_frames.csv: no rows"]
    lo, hi = mid
    allp = [r["pass_us"] for r in rows]
    out.append("Frame pacing (the main loop's pass, wall time):")
    out.append("  every pass in the CSV: %d, avg %.3f ms" % (len(allp), ms(sum(allp) / len(allp))))
    m = [r for r in rows if lo <= r.get("battle_frames", -1) <= hi]
    mp = sorted(r["pass_us"] for r in m)
    if mp:
        avg = sum(mp) / len(mp)
        out.append("  mid-match (battle frames %d - %d): %s" % (lo, hi, dist_line(mp)))
        out.append("    -> the display: %.3f Hz; passes over 25 ms: %d, over 17.5 ms: %d" % (
            1e6 / avg, sum(1 for x in mp if x > 25000), sum(1 for x in mp if x > 17500)))
    for s in sorted({r["session"] for r in rows}):
        rs = [r for r in rows if r["session"] == s]
        # in the CSV's order: the start (before the first mid-match frame: the match's load), the end (after the last
        # mid-match frame, until the fighters first go: the match's last frames) and after it (the results, until the
        # plugin's session closes 2 s after the fighters went)
        inmid = [i for i, r in enumerate(rs) if lo <= r.get("battle_frames", -1) <= hi]
        a0 = inmid[0] if inmid else len(rs)
        a1 = inmid[-1] + 1 if inmid else len(rs)
        gone = next((i for i in range(a1, len(rs)) if rs[i].get("fighters", 1) == 0), len(rs))
        parts = []
        for name, seg in (("at the start", rs[:a0]), ("at the match's end", rs[a1:gone]), ("after it (the results)", rs[gone:])):
            if seg:
                x = max(seg, key=lambda r: r["pass_us"])
                parts.append("%s %.1f ms (frame %d)" % (name, ms(x["pass_us"]), x.get("battle_frames", -1)))
        out.append("  session %d: %d passes; the longest pass %s" % (s, len(rs), ", ".join(parts) or "-"))
    # the main thread
    out.append("The main thread (mid-match):")
    fight = [r for r in m if r.get("fighters", 0) > 0]
    g = [r["gline_us"] for r in fight if "gline_us" in r]
    if "wait_us" in cols:
        busy = [r["busy_us"] for r in fight]
        game = [max(0, r["busy_us"] - r["gline_us"]) for r in fight]
        out.append("  its waits:                        %s" % dist_line([r["wait_us"] for r in fight]))
        out.append("    of them the render's done event: avg %.3f ms" % ms(
            sum(r["render_wait_us"] for r in fight) / max(1, len(fight))))
        out.append("  busy (the pass less its waits):   %s" % dist_line(busy))
        out.append("  the game's own (busy less G):     %s" % dist_line(game))
        if game:
            gm = sum(game) / len(game) / 1000.0
            gs = sorted(game)
            out.append("    k against Cemu's main thread (%.1f - %.1f ms a frame): %.2f - %.2f on the average, "
                       "%.2f - %.2f at p99" % (CEMU_MAIN_MS[0], CEMU_MAIN_MS[1], gm / CEMU_MAIN_MS[1], gm / CEMU_MAIN_MS[0],
                                               ms(pct(gs, .99)) / CEMU_MAIN_MS[1], ms(pct(gs, .99)) / CEMU_MAIN_MS[0]))
        core = [r["core_us"] for r in fight]
        if any(core):
            out.append("  core time:                        %s" % dist_line(core))
        else:
            out.append("  core time: not measured (0 in every pass: no counter found, see [coretime])")
        cores = {}
        for r in fight:
            cores[r.get("core", -1)] = cores.get(r.get("core", -1), 0) + 1
        out.append("  on cores: %s" % ", ".join("core %d: %d passes" % (c, n) for c, n in sorted(cores.items())))
    else:
        core = [r.get("main_thread_core_us", 0) for r in fight]
        out.append("  core time: %s" % (dist_line(core) if any(core) else
                                         "not measured (v0.1: 0 in every pass, coreTimeConsumedNs never moved)"))
        out.append("  waits / busy time: not in this version (v0.2 adds them)")
    if g:
        out.append("This plugin's G line on the main thread: avg %.3f ms, max %.3f ms (mid-match, %d passes); by session: %s" % (
            ms(sum(g) / len(g)), ms(max(g)), len(g), ", ".join(
                "%d: %.3f" % (s, ms(sum(r["gline_us"] for r in fight if r["session"] == s) /
                                    max(1, sum(1 for r in fight if r["session"] == s))))
                for s in sorted({r["session"] for r in fight}))))
    return out


# ---- rb_probe.log
V1_BENCH = re.compile(r"^\[bench\] core (\d) (.{20}) (.{34}) +(\d+) KiB: median +(\d+) us \( *(\d+) MB/s\), min +(\d+), "
                      r"first +(\d+)(.*)$")
V2_BENCH = re.compile(r"^\[bench\] core (\d) \| (.+?) \| (.+?) \| (\d+) KiB: median (\d+) us \((\d+) MB/s\), min (\d+), "
                      r"first (\d+)(.*)$")


def parse_bench(lines, v1):
    out = []
    for ln in lines:
        m2 = V2_BENCH.match(ln)
        m1 = None if m2 else V1_BENCH.match(ln)
        m = m2 or m1
        if not m:
            continue
        core, meth, what, kib, med, mbps, mn, first, rest = m.groups()
        first = int(first)
        dma = meth.strip() == "DMA engine"
        if m1 and v1 and not dma:
            # v0.1's format printed "first %llu%s%llu%s%llu": for a CPU method the two strings were empty and the two
            # numbers 0, so "first 574" came out as "first 57400"
            first //= 100
        check = ""
        cm = re.search(r"check (ok|WRONG[^;]*)", rest)
        if cm:
            check = cm.group(1)
        out.append(dict(core=int(core), method=meth.strip(), what=what.strip(), kib=int(kib), median=int(med),
                        mbps=int(mbps), min=int(mn), first=first, check=check, rest=rest.strip()))
    return out


def bench_report(b):
    if not b:
        return ["The copy tests: no [bench] results"]
    out = ["The copy tests (median MB/s over 7 runs; over the cores that ran each; first = the cold run, us):"]
    keys = []
    for r in b:
        k = (r["method"], r["what"])
        if k not in keys:
            keys.append(k)
    sizes = sorted({r["kib"] for r in b})
    out.append("  %-36s %-38s %s" % ("method", "source -> destination", "  ".join("%14s" % ("%d KiB" % s) for s in sizes)))
    best = {}
    for k in keys:
        cells = []
        for s in sizes:
            rs = [r for r in b if (r["method"], r["what"]) == k and r["kib"] == s]
            if not rs:
                cells.append("%14s" % "-")
                continue
            lo, hi = min(r["mbps"] for r in rs), max(r["mbps"] for r in rs)
            bad = any(r["check"].startswith("WRONG") for r in rs)
            cells.append("%14s" % (("%d" % lo if lo == hi else "%d-%d" % (lo, hi)) + ("!" if bad else "")))
            # a copy (it has a destination) whose result wasn't wrong: the candidates for a save
            if not bad and "->" in k[1] and "LC" != k[1].split("->")[-1].strip():
                fastest = max(rs, key=lambda r: r["mbps"])
                best.setdefault(s, []).append((hi, k, fastest["median"]))
        out.append("  %-36s %-38s %s" % (k[0][:36], k[1][:38], "  ".join(cells)))
    checks = [r for r in b if r["check"]]
    wrong = [r for r in checks if r["check"].startswith("WRONG")]
    out.append("  results checked: %d, wrong: %d%s" % (len(checks), len(wrong), (" (marked !)" if wrong else "")))
    firsts = [(r["first"], r["median"]) for r in b if r["kib"] >= 1024 and r["median"]]
    if firsts:
        out.append("  the first (cold) run against the median, 1 MiB and up: %.2f - %.2f times" % (
            min(f / m for f, m in firsts), max(f / m for f, m in firsts)))
    for s in (1024, 4096):
        for label, pick in (("any copy", lambda k: True), ("from the game's MEM2 (a save)", lambda k: k[1].startswith("game"))):
            c = [x for x in best.get(s, []) if pick(x[1])]
            if c:
                mb, k, med = max(c)
                out.append("  the fastest at %d KiB, %s: %s (%s), %d MB/s: %d MiB in %.1f ms" % (
                    s, label, k[0], k[1], mb, s // 1024, med / 1000.0))
    return out


def log_report(lines):
    out = []
    v1 = any(ln.startswith("[rb_probe] v0.1") for ln in lines)
    for ln in lines:
        if ln.startswith("[rb_probe] "):
            out.append(ln[:160])
        if ln.startswith("[locate] the game's code at"):
            out.append(ln[:200])
    mems = [ln for ln in lines if ln.startswith("[mem]")]
    seen = set()
    for ln in mems:
        key = re.sub(r"^\[mem\] [^:]*:", "", ln)
        if key in seen:
            continue
        seen.add(key)
        out.append(ln[:260])
    for tag in ("[coretime]", "[waits]"):
        tl = [ln for ln in lines if ln.startswith(tag)]
        out.extend(x[:300] for x in tl[-8:])
    th = [ln for ln in lines if ln.startswith("[threads]")]
    out.append("[threads] lines: %d%s" % (len(th), " (v0.1 wrote none: its core-time counter never moved)" if not th else ""))
    out.extend(x[:200] for x in th if "by the core" in x)
    st = [ln for ln in lines if ln.startswith("[stall]")]
    if st:
        def stall_ms(x):
            m = re.search(r"of ([\d.]+) ms", x)
            return float(m.group(1)) if m else 0.0
        out.append("[stall] lines: %d; the longest: %s" % (len(st), max(st, key=stall_ms)[:160]))
    for ln in lines:
        if ln.startswith("[log]") or ln.startswith("[bench] starts") or ln.startswith("[bench] done"):
            out.append(ln[:240])
    return out, v1


def main(argv):
    args = list(argv)
    mid = (600, 7000)
    if "--mid" in args:
        i = args.index("--mid")
        mid = (int(args[i + 1]), int(args[i + 2]))
        del args[i:i + 3]
    if len(args) != 1:
        print(__doc__)
        return 2
    d = args[0]
    lines = read_lines(os.path.join(d, "rb_probe.log")) or []
    lr, v1 = log_report(lines)
    out = ["== rb_probe run: %s (%s)" % (d, "v0.1" if v1 else "v0.2 or later")] + lr
    sums = read_lines(os.path.join(d, "rb_checksums.log"))
    if sums is not None:
        out.append("rb_checksums.log: %d G lines, %d V lines, sessions %s" % (
            sum(1 for x in sums if x.startswith("G ")), sum(1 for x in sums if x.startswith("V ")),
            " ".join(sorted({x.split()[1] for x in sums if x.startswith("S ") and len(x.split()) > 1}))))
    cols, rows = read_frames(os.path.join(d, "rb_frames.csv"))
    if cols is not None:
        out.extend(frames_report(cols, rows, mid))
    out.extend(bench_report(parse_bench(lines, v1)))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
