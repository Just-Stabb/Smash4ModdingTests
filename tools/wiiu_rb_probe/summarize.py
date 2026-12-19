#!/usr/bin/env python3
"""The key numbers of an rb_probe run (v0.1 to v0.4), from the folder the user sends (sd:/wiiu/rb_probe/).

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
  printed 100 times too large by a format bug, is divided by 100), and what a save of 1 / 4 MiB costs at the best one. A
  wrong result has no speed: its cell says WRONG, and it is never "the fastest". A copy from the game's data whose
  destination differs from it in more than 1 % of the words (v0.2 only counted them) is wrong: the game's own writes
  meanwhile change a few hundred words of 4 MiB, not all of them (run 2's DMA engine copies);
- the DMA engine: v0.3's [dmae] lines (fills, copies, a restore; 64 KiB requests or one), merged into the table above, and a
  verdict per buffer kind (does the engine write it, read it, how fast when right, the per-request cost); v0.2's DMA lines'
  verdict (all wrong in run 2); v0.4's: the app's own range (a system heap block) against the rest, the wrong results read
  again (later, on another core: the cache?), and the engine's time on DMAs that wrote nothing readable;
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
        dm = re.search(r"(\d+) of (\d+) words differ from the source after the copy", rest)
        if dm and not check:
            d, n = int(dm.group(1)), int(dm.group(2))
            # the game writes a few hundred words of 4 MiB meanwhile (run 2's CPU copies: at most 288); more than 1 % is a
            # copy that didn't happen
            check = ("WRONG (%d of %d words differ: more than the game's writes)" % (d, n)) if d * 100 > n else "ok (game)"
        out.append(dict(core=int(core), method=meth.strip(), what=what.strip(), kib=int(kib), median=int(med),
                        mbps=int(mbps), min=int(mn), first=first, check=check, rest=rest.strip()))
    return out


DMAE = re.compile(r"^\[dmae\] core (\d) \| (.+?) \| (.+?) \| (\d+) KiB in (.+?) \| (OK.*?|WRONG.*?)(?:, (\d+) MB/s|: no speed) \| "
                  r"median (\d+) us \(submit (\d+), wait (\d+)\), min (\d+), first (\d+); DMAEWaitDone TRUE (\d+) of (\d+)"
                  r"(?:; a run's cache work apart: flush (\d+) us, invalidate (\d+) us)?")


REREAD = re.compile(r"; re-read 2 ms later after a second invalidate: (.+?); on core (\d) after its own invalidate: (.+)$")


def parse_dmae(lines):
    """v0.3's DMA engine results: one dict a [dmae] result line (fills have src None); v0.4's re-reads of a wrong result
    (reread_later / reread_other: "OK" or the verdict; None when not re-read) from the detail line after it"""
    out = []
    for i, ln in enumerate(lines):
        m = DMAE.match(ln)
        if not m:
            continue
        rr = None
        if i + 1 < len(lines) and lines[i + 1].startswith("[dmae]   the first run:"):
            rr = REREAD.search(lines[i + 1])
        (core, op, what, kib, reqs, verdict, mbps, med, sub, wait, mn, first, done, reps, flush, inval) = m.groups()
        src, dst = (what.split(" -> ", 1) if " -> " in what else (None, what))
        rm = re.match(r"(\d+) x (\d+) KiB", reqs)
        out.append(dict(core=int(core), op=op, src=src, dst=dst, kib=int(kib), reqs=reqs,
                        nreq=int(rm.group(1)) if rm else 1, req_kib=int(rm.group(2)) if rm else int(kib),
                        ok=verdict.startswith("OK"), verdict=verdict, mbps=int(mbps) if mbps else 0, median=int(med),
                        submit=int(sub), wait=int(wait), min=int(mn), first=int(first), done=int(done), reps=int(reps),
                        flush=int(flush or 0), inval=int(inval or 0),
                        reread_later=rr.group(1) if rr else None, reread_other=rr.group(3) if rr else None))
    return out


def dmae_as_bench(rows):
    """[dmae] rows as [bench] rows, for the speed table and the fastest lines (a wrong one keeps no speed)"""
    out = []
    for r in rows:
        mode = "one request" if r["nreq"] == 1 else "%d KiB requests" % r["req_kib"]
        what = ("%s -> %s" % (r["src"], r["dst"])) if r["src"] else r["dst"]
        out.append(dict(core=r["core"], method="DMA engine %s, %s" % (r["op"], mode), what=what, kib=r["kib"],
                        median=r["median"], mbps=r["mbps"], min=r["min"], first=r["first"],
                        check="ok" if r["ok"] else r["verdict"], rest=""))
    return out


def dma_report(lines, bench_rows, dm):
    out = []
    # v0.2: the DMA engine's [bench] lines
    v2 = [r for r in bench_rows if r["method"] == "DMA engine"]
    if v2:
        phys = {}
        for ln in lines:
            m = re.match(r"^\[bench\] (plugin buffer [ab]|GPU-visible buffer [ab]) 0x[0-9a-f]+ \+ \d+ KiB: physical (0x[0-9a-f]+)",
                         ln)
            if m:
                phys[m.group(1)] = int(m.group(2), 16)
        kind = "GPU-visible" if "GPU-visible buffer a" in phys else "plugin heap"
        pas = [v for k, v in sorted(phys.items()) if k.startswith(kind.split()[0])]
        out.append("The DMA engine (v0.2's lines, 64 KiB requests; DMA-able = the %s%s):" % (
            kind, (", physical " + " / ".join("0x%08x" % x for x in pas)) if pas else ""))
        for what in sorted({r["what"] for r in v2}):
            rs = [r for r in v2 if r["what"] == what]
            bad = [r for r in rs if r["check"].startswith("WRONG")]
            if len(bad) == len(rs):
                out.append("  %s: WRONG in all %d results: no speed (a wrong copy's time is no speed)" % (what, len(rs)))
            else:
                out.append("  %s: %d of %d results right, %d - %d MB/s" % (
                    what, len(rs) - len(bad), len(rs), min(r["mbps"] for r in rs if r not in bad),
                    max(r["mbps"] for r in rs if r not in bad)))
        if pas and all(0x28000000 <= x < 0x32000000 for x in pas):
            out.append("  the DMA-able buffers were in physical 0x28000000 - 0x32000000, where Aroma's MemoryMappingModule says "
                       "the GPU (whose engine this is) has no access")
    if not dm:
        return out
    # v0.3
    phys = {}
    for ln in lines:
        m = re.match(r"^\[dmae\] buffer (.+?)(?: \((?:source|destination)\))? 0x[0-9a-f]+ \+ \d+ KiB: physical (0x[0-9a-f]+)", ln)
        if m:
            phys.setdefault(m.group(1), []).append(int(m.group(2), 16))
    kinds = []
    for r in dm:
        for k in (r["src"], r["dst"]):
            if k and k not in kinds:
                kinds.append(k)
    out.append("The DMA engine (v0.3 / v0.4's [dmae] lines; a buffer kind the engine writes correctly is where a DMA save can go):")
    anyok = any(r["ok"] for r in dm)
    for k in kinds:
        into = [r for r in dm if r["dst"] == k]
        outof = [r for r in dm if r["src"] == k]

        def say(rs, what):
            if any(r["ok"] for r in rs):
                n = sum(1 for r in rs if r["ok"])
                return "YES (%d of %d %s right)" % (n, len(rs), what)
            if rs:
                vs = {}
                for r in rs:
                    v = re.sub(r"\(.*", "", r["verdict"]).strip()
                    vs[v] = vs.get(v, 0) + 1
                return "NO (all %d %s wrong: %s)" % (len(rs), what, ", ".join("%s x%d" % kv for kv in sorted(vs.items())))
            return "not tried"
        ph = sorted(set(phys.get(k, [])))
        out.append("  %s%s:" % (k, (" (physical " + " / ".join("0x%08x" % x for x in ph) + ")") if ph else ""))
        if k != "game .data":
            out.append("    the engine writes it: %s" % say(into, "DMAs into it"))
        if anyok or not outof:
            out.append("    the engine reads it:  %s" % say([r for r in outof], "copies out of it"))
        else:
            out.append("    the engine reads it:  can't tell (%d copies out of it, all wrong, and no DMA into any buffer was right)"
                       % len(outof))
        good = [r for r in into if r["ok"] and r["kib"] >= 1024 and r["op"] in ("copy", "restore")]
        if good:
            g = max(good, key=lambda r: (r["kib"], r["mbps"]))
            out.append("    the fastest right copy into it (the biggest size): %d MB/s, %s %s -> %s, %d KiB in %s (core %d): "
                       "%.2f ms, of it submit %.2f, wait %.2f" % (g["mbps"], g["op"], g["src"], g["dst"], g["kib"], g["reqs"],
                                                                 g["core"], g["median"] / 1000.0, g["submit"] / 1000.0,
                                                                 g["wait"] / 1000.0))
        fills = [r for r in into if r["ok"] and r["src"] is None and r["kib"] >= 1024]
        if fills:
            f = max(fills, key=lambda r: (r["kib"], r["mbps"]))
            out.append("    a fill: %d MB/s (%d KiB, core %d)" % (f["mbps"], f["kib"], f["core"]))
    # the per-request cost: the same right copy in 64 KiB requests and in one
    costs = []
    for r in dm:
        if not r["ok"] or r["nreq"] < 2:
            continue
        one = [x for x in dm if x["ok"] and x["nreq"] == 1 and x["core"] == r["core"] and
               (x["op"], x["src"], x["dst"], x["kib"]) == (r["op"], r["src"], r["dst"], r["kib"])]
        if one:
            costs.append((r["median"] - one[0]["median"]) / (r["nreq"] - 1.0))
    if costs:
        costs.sort()
        out.append("  a request's own cost (the same right copy in 64 KiB requests less in one, a request): median %.1f us "
                   "(%.1f - %.1f, %d pairs)" % (costs[len(costs) // 2], costs[0], costs[-1], len(costs)))
    saves = [r for r in dm if r["ok"] and r["src"] == "game .data" and r["kib"] >= 1024]
    if saves:
        g = max(saves, key=lambda r: (r["kib"], r["mbps"]))
        out.append("  a save (the game's .data -> %s, right): %d KiB in %.2f ms (%d MB/s, %s, core %d); the cache work apart: "
                   "flush %.2f ms, invalidate %.2f ms" % (g["dst"], g["kib"], g["median"] / 1000.0, g["mbps"], g["reqs"],
                                                         g["core"], g["flush"] / 1000.0, g["inval"] / 1000.0))
    else:
        out.append("  a save (the game's .data by DMA): no right copy of 1 MiB or more")
    rest = [r for r in dm if r["op"] == "restore" and r["ok"]]
    if rest:
        g = max(rest, key=lambda r: (r["kib"], r["mbps"]))
        out.append("  a restore (the save -> a buffer standing in for the game's memory): %d KiB in %.2f ms (%d MB/s, %s -> %s, "
                   "%s, core %d)" % (g["kib"], g["median"] / 1000.0, g["mbps"], g["src"], g["dst"], g["reqs"], g["core"]))
    elif not any(r["op"] == "restore" for r in dm):
        out.append("  a restore: not measured (no buffer pair the engine copies correctly)")
    # v0.4: the wrong results read again (is it the CPU's cache?)
    rr = [r for r in dm if not r["ok"] and r["reread_later"] is not None]
    if rr:
        changed = [r for r in rr if r["reread_later"] != r["verdict"] or r["reread_other"] != r["verdict"]]
        out.append("  the wrong results read again (2 ms later after a second invalidate, and on another core): %d of %d the "
                   "same%s" % (len(rr) - len(changed), len(rr), "" if changed else " (not the CPU's cache)"))
        for r in changed[:6]:
            out.append("    changed: core %d %s %s%s, %d KiB: first %s; later %s; another core %s" % (
                r["core"], r["op"], (r["src"] + " -> ") if r["src"] else "", r["dst"], r["kib"], r["verdict"],
                r["reread_later"], r["reread_other"]))
    # the engine's time on DMAs that wrote nothing readable (one request of 1 MiB or more): does it move data anyway?
    wr = [r for r in dm if not r["ok"] and r["nreq"] == 1 and r["kib"] >= 1024]
    if wr:
        per = sorted(r["wait"] * 1024.0 / r["kib"] for r in wr)
        med = per[len(per) // 2]
        out.append("  the engine's wait on wrong DMAs of one request, 1 MiB or more: median %.0f us a MiB (%d MB/s as if it "
                   "moved the data; %d results, %.0f - %.0f us a MiB)" % (med, int(1048576 / med) if med else 0, len(per),
                                                                         per[0], per[-1]))
    for ln in lines:
        if (ln.startswith("[dmae] the app's memory") or ln.startswith("[dmae] the answer") or
                re.match(r"^\[dmae\] core \d: the system heap", ln)):
            out.append("  " + ln[:330])
    nf = sum(r["reps"] - r["done"] for r in dm)
    out.append("  DMAEWaitDone returned FALSE %d times in %d runs" % (nf, sum(r["reps"] for r in dm)))
    for ln in lines:
        if ln.startswith("[dmae] verdict core 2:"):
            out.append("  " + ln[:300])
    return out


def bench_report(b):
    if not b:
        return ["The copy tests: no [bench] results"]
    out = ["The copy tests (median MB/s over 7 runs; over the cores that ran each; first = the cold run, us; WRONG: the result "
           "was wrong, so no speed):"]
    keys = []
    for r in b:
        k = (r["method"], r["what"])
        if k not in keys:
            keys.append(k)
    sizes = sorted({r["kib"] for r in b})
    out.append("  %-40s %-38s %s" % ("method", "source -> destination", "  ".join("%14s" % ("%d KiB" % s) for s in sizes)))
    best = {}
    for k in keys:
        cells = []
        for s in sizes:
            rs = [r for r in b if (r["method"], r["what"]) == k and r["kib"] == s]
            if not rs:
                cells.append("%14s" % "-")
                continue
            oks = [r for r in rs if not r["check"].startswith("WRONG")]
            bad = len(oks) < len(rs)
            if not oks:
                cells.append("%14s" % "WRONG")   # a wrong result's time is no speed
                continue
            lo, hi = min(r["mbps"] for r in oks), max(r["mbps"] for r in oks)
            cells.append("%14s" % (("%d" % lo if lo == hi else "%d-%d" % (lo, hi)) + ("!" if bad else "")))
            # a copy (it has a destination) whose result wasn't wrong: the candidates for a save
            if not bad and "->" in k[1] and "LC" != k[1].split("->")[-1].strip():
                fastest = max(rs, key=lambda r: r["mbps"])
                best.setdefault(s, []).append((hi, k, fastest["median"]))
        out.append("  %-40s %-38s %s" % (k[0][:40], k[1][:38], "  ".join(cells)))
    checks = [r for r in b if r["check"]]
    wrong = [r for r in checks if r["check"].startswith("WRONG")]
    out.append("  results checked: %d, wrong: %d%s" % (len(checks), len(wrong), (
        " (no speed: WRONG; a cell with right and wrong results: the right ones' speed, marked !)" if wrong else "")))
    firsts = [(r["first"], r["median"]) for r in b if r["kib"] >= 1024 and r["median"] and not r["check"].startswith("WRONG")]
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
    ver = re.search(r"^\[rb_probe\] (v0\.\d+)", lines[0]) if lines else None
    out = ["== rb_probe run: %s (%s)" % (d, "v0.1" if v1 else ver.group(1) if ver else "v0.2 or later")] + lr
    sums = read_lines(os.path.join(d, "rb_checksums.log"))
    if sums is not None:
        out.append("rb_checksums.log: %d G lines, %d V lines, sessions %s" % (
            sum(1 for x in sums if x.startswith("G ")), sum(1 for x in sums if x.startswith("V ")),
            " ".join(sorted({x.split()[1] for x in sums if x.startswith("S ") and len(x.split()) > 1}))))
    cols, rows = read_frames(os.path.join(d, "rb_frames.csv"))
    if cols is not None:
        out.extend(frames_report(cols, rows, mid))
    br = parse_bench(lines, v1)
    dm = parse_dmae(lines)
    out.extend(bench_report(br + dmae_as_bench(dm)))
    out.extend(dma_report(lines, br, dm))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
