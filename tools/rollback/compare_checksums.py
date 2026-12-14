#!/usr/bin/env python3
"""Compare two Smash 4 determinism runs (Cemu patches 0003 / 0004 / 0005, docs/rollback-phase1.md).

Two checksum logs (smash4_checksums.log):
    compare_checksums.py A_smash4_checksums.log B_smash4_checksums.log
  reports, per session, the first frame whose memory checksum (F lines) differs, which regions differ there, and (from
  the logs' B lines) which 64 KiB blocks differ, as address ranges with the region they're in. With 0004's gameplay
  checksum (G lines) in both logs it then compares those: the first frame whose G line differs, the fields that differ
  (f<i> a fighter, wp / it / c2 / c3 the other objects, ground the stage's collision, rng, speed; 0005: timer the match
  clock, fm the FighterManager's battle words, e<i> a FighterEntry's match record) and the decoded values (V lines) both
  logs have at or before that frame. When the two logs' G lines have different fields (builds before and after 0005),
  each frame is compared on the fields both have.
  It also lists, per log, the stretches where the battle world paused (F lines' world_stepped 0 between battle steps:
  the time-up stop, the match-end freeze) and says whether they match, the loads 0005's load hold released (L lines),
  the frame the match ended (0006's E ... match_end line: the FighterManager's game-set byte) and the fighters 0006's
  re-make hold brought back for the victory screen (H lines).
  Exit 0: the runs played the same battle (with G lines in both: every G line both logs have is equal, whatever the
  memory does; without: every F line is equal); 1: a difference; 2: bad input. --memory makes F differences count
  with G lines too. --to-end compares only the frames up to the match's end (the E ... match_end line; netplay's
  session ends there, docs/rollback-netplay.md): frames after it are left out of every comparison, and the two logs'
  match ends must be the same frame. A log without that line (a build before 0006) is compared to the other's end; with
  neither, every frame is compared (and the report says so).

Two dumps (smash4_dump_s<session>_f<frame>.bin):
    compare_checksums.py A.bin B.bin
  reports the byte ranges that differ, mapped to the region names and offsets, and whether they fall in a range the
  checksum leaves out (X lines: host-timed fields, thread objects and stacks).

Options: --ranges N (ranges listed per region, default 40), --gap G (dump diffs closer than G bytes merge, default 16),
--memory (logs: F differences count even when both logs have G lines), --to-end (logs: only up to the match's end).
"""
import argparse
import re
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
        self.g = {}                # frame -> (total, {field: hash}): 0004's gameplay checksum
        self.v = {}                # frame -> [decoded object lines] (V lines)
        self.holds = []            # 0005's L lines: (frame, panel, slot, first_poll, real_ready, released, waited_ms)
        self.match_end = None      # 0006's E ... match_end line: (frame, the rest of the line)
        self.remakes = []          # 0006's H lines: (frame, player, state4_at, anchor, release)
        self.hunt = []             # 0105's hunt H lines ("H session frame clock|plus1 ..."): (frame, what, the rest)
        self.rn = {}               # 0159's RN lines: frame -> [site:caller:instance, ..., ?N] (the last line of the frame: re-runs retake it)
        self.rp = None             # 0161's RP line: (the draws in the battle's load, [site:caller:instance, ...] (the first 1024))
        self.tf = []               # 0165's TF lines: (frame, player, field, old, new, kind_from, kind_to): a re-make's steps
        self.tw = []               # 0165's TW lines: (frame, player, machine, state, polls, ms, done): a poll waited for
        self.ht = {}               # 0211's HT lines: frame -> [the hit's words "event | slot"] (index 0 starts the frame's: re-runs retake it)
        self.hg = {}               # 0211's HG lines: frame -> [the slot geometry's words "four floats | [+0xA4], +0xC4, +0xC8, +0x24"]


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
                elif kind == "G":
                    s = sess(int(parts[1]))
                    fields = {}
                    for item in parts[4:]:
                        name, _, h = item.partition("=")
                        fields[name] = h
                    s.g[int(parts[2])] = (parts[3], fields)
                elif kind == "V":
                    s = sess(int(parts[1]))
                    s.v.setdefault(int(parts[2]), []).append(" ".join(parts[3:]))
                elif kind == "L":
                    s = sess(int(parts[1]))
                    s.holds.append((int(parts[2]), parts[3], int(parts[4]), int(parts[5]), int(parts[6]), int(parts[7]), float(parts[8])))
                elif kind == "TF":
                    s = sess(int(parts[1]))
                    s.tf.append((int(parts[2]), int(parts[3]), parts[4], int(parts[5]), int(parts[6]), int(parts[7]), int(parts[8])))
                elif kind == "TW":
                    s = sess(int(parts[1]))
                    s.tw.append((int(parts[2]), int(parts[3]), int(parts[4]), int(parts[5]), int(parts[6]), float(parts[7]), int(parts[8])))
                elif kind == "H" and len(parts) > 3 and not parts[3].lstrip("-").isdigit():
                    # 0105's clock hunt ("H 1 125 clock 0x0e006664 273098888 0 left-out"): not 0006's re-make line
                    s = sess(int(parts[1]))
                    s.hunt.append((int(parts[2]), parts[3], " ".join(parts[4:])))
                elif kind == "RN":
                    s = sess(int(parts[1]))
                    s.rn[int(parts[2])] = parts[3:]
                elif kind in ("HT", "HG"):
                    # 0211: "HT session frame i words | words"; i 0 starts the frame's list (a re-run of the frame writes it again)
                    s = sess(int(parts[1]))
                    d = s.ht if kind == "HT" else s.hg
                    f, i = int(parts[2]), int(parts[3])
                    if i == 0 or f not in d:
                        d[f] = []
                    d[f].append(" ".join(parts[4:]))
                elif kind == "RP":
                    s = sess(int(parts[1]))
                    s.rp = (int(parts[2]), parts[3:])
                elif kind == "H":
                    s = sess(int(parts[1]))
                    s.remakes.append(tuple(int(x) for x in parts[2:7]))
                    if len(s.remakes[-1]) != 5:
                        raise IndexError("an H line has 7 fields")
                elif kind == "E" and len(parts) > 3 and parts[3] == "match_end":
                    s = sess(int(parts[1]))
                    if s.match_end is None:
                        s.match_end = (int(parts[2]), " ".join(parts[4:]))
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


def values_by_object(lines):
    """V lines of one frame -> {object name (first token): the rest}"""
    out = {}
    for line in lines:
        name, _, rest = line.partition(" ")
        out[name] = rest
    return out


def field_kind(name):
    """f0 -> f, e1 -> e, rng -> rng"""
    return re.sub(r"\d+$", "", name)


def g_kinds(session):
    return {field_kind(n) for _t, fields in session.g.values() for n in fields}


def g_equal(ga, gb, ignore=frozenset()):
    """Two G lines (total, {field: hash}): equal? Without `ignore` the totals decide. `ignore`: field kinds only one log
    ever has (a build before 0005 on one side): every other field must be in both lines with the same hash."""
    if not ignore:
        return ga[0] == gb[0]
    fa = {n: h for n, h in ga[1].items() if field_kind(n) not in ignore}
    fb = {n: h for n, h in gb[1].items() if field_kind(n) not in ignore}
    return fa == fb


def pauses(session):
    """[(first, last)] stretches of frames without a battle step that lie between two frames with one"""
    out, start, seen_step = [], None, False
    for f in sorted(session.frames):
        stepped = session.frames[f][0]
        if stepped:
            if start is not None and seen_step:
                out.append((start, prev))
            start, seen_step = None, True
        elif start is None:
            start = f
        prev = f
    return out


def fmt_pauses(p):
    return ", ".join("%d-%d (%d)" % (a, b, b - a + 1) for a, b in p) or "none"


def compare_pauses(sa, sb, out):
    """The battle world's pauses in both logs; True when they differ."""
    pa, pb = pauses(sa), pauses(sb)
    if pa == pb:
        print("  battle world paused (same in both): %s" % fmt_pauses(pa), file=out)
        return False
    print("  battle world paused: DIFFERENT\n    A %s\n    B %s" % (fmt_pauses(pa), fmt_pauses(pb)), file=out)
    return True


def report_holds(sa, sb, out):
    for name, s in (("A", sa), ("B", sb)):
        if s.holds:
            print("  loads held by 0005 (%s): %s" % (name, "; ".join(
                "panel %s slot %d: polled from %d, really loaded at %s, released at %d%s" % (
                    p, slot, first, real if real >= 0 else "-", rel, " after waiting %.1f ms" % ms if ms else "")
                for _f, p, slot, first, real, rel, ms in s.holds)), file=out)


def report_remakes(sa, sb, out):
    for name, s in (("A", sa), ("B", sb)):
        if s.remakes:
            print("  fighters re-made by 0006's hold (%s): %s" % (name, "; ".join(
                "player %d at %d (state 4 from %d, anchor %d, release %d%s)" % (
                    player, f, ready, anchor, release, ", LATE" if ready > release else "")
                for f, player, ready, anchor, release in s.remakes)), file=out)
    ra = [(f, p) for f, p, _r, _a, _rel in sa.remakes]
    rb = [(f, p) for f, p, _r, _a, _rel in sb.remakes]
    if ra and rb:
        print("  re-make frames: %s" % ("same in both" if ra == rb else "DIFFERENT"), file=out)


def report_transforms(sa, sb, out):
    """0165: a fighter's re-make (a transformation: Mega Lucario, Giga Bowser, Wario-Man, Giga Mac; or the rebirth back) step by
    step, and the polls 0165 waited for; the steps' frames should be the same in both logs."""
    if not sa.tf and not sb.tf:
        return
    for name, s in (("A", sa), ("B", sb)):
        starts = [(f, p, k0, k1) for f, p, field, old, new, k0, k1 in s.tf if field == "state" and new == 3]
        ends = [(f, p) for f, p, field, old, new, _k0, _k1 in s.tf if field == "state" and old == 3]
        rebirths = [(f, p, new) for f, p, field, _old, new, _k0, _k1 in s.tf if field == "rebirth"]
        waited = [w for w in s.tw if w[4] > 1]
        late = [w for w in s.tw if not w[6]]
        print("  fighters re-made (0165, %s): %s%s; polls waited for %d (%.1f ms in all)%s" % (
            name, "; ".join("player %d from %d (kind %d -> %d)" % (p, f, k0, k1) for f, p, k0, k1 in starts) or "none",
            "".join("; player %d done at %d" % (p, f) for f, p in ends) + "".join("; player %d rebirth state %d at %d" % (p, st, f) for f, p, st in rebirths),
            len(waited), sum(w[5] for w in waited),
            "; LATE (the wait ran out): %s" % ", ".join("player %d %s state %d at %d" % (w[1], "rebirth" if w[2] else "re-make", w[3], w[0]) for w in late) if late else ""),
            file=out)
    ta = [(f, p, field, old, new) for f, p, field, old, new, _k0, _k1 in sa.tf]
    tb = [(f, p, field, old, new) for f, p, field, old, new, _k0, _k1 in sb.tf]
    if ta and tb:
        if ta == tb:
            print("  re-make steps (0165): same frames in both (%d steps)" % len(ta), file=out)
        else:
            first = next((i for i, (x, y) in enumerate(zip(ta, tb)) if x != y), min(len(ta), len(tb)))
            show = lambda t: ("player %d %s %d -> %d at frame %d" % (t[1], t[2], t[3], t[4], t[0])) if t else "(none)"
            print("  re-make steps (0165): DIFFERENT from step %d: A %s, B %s" % (
                first + 1, show(ta[first] if first < len(ta) else None), show(tb[first] if first < len(tb) else None)), file=out)


def match_end_frame(sa, sb, out):
    """The frame --to-end compares up to, and whether the two logs' match ends differ."""
    ea = sa.match_end[0] if sa.match_end else None
    eb = sb.match_end[0] if sb.match_end else None
    if ea is None and eb is None:
        print("  match end: no E ... match_end line in either log (builds before 0006): every frame compared", file=out)
        return None, False
    if ea is not None and eb is not None and ea != eb:
        print("  match end: DIFFERENT, A at frame %d, B at %d; compared up to %d" % (ea, eb, min(ea, eb)), file=out)
        return min(ea, eb), True
    end = ea if ea is not None else eb
    print("  match end: frame %d%s; frames after it left out (--to-end)" % (
        end, "" if ea is not None and eb is not None else " (only %s has the line)" % ("A" if ea is not None else "B")), file=out)
    return end, False


def cut_at(s, end):
    """Leave out everything after frame `end` (in place)."""
    s.frames = {f: v for f, v in s.frames.items() if f <= end}
    s.order = [f for f in s.order if f <= end]
    s.blocks = [(f, items) for f, items in s.blocks if f <= end]
    s.g = {f: v for f, v in s.g.items() if f <= end}
    s.v = {f: v for f, v in s.v.items() if f <= end}


def compare_gameplay(sa, sb, out):
    """0004's G lines of one session in both logs; True when they differ."""
    common = sorted(set(sa.g) & set(sb.g))
    if not common:
        print("  gameplay (G lines): no frame in both logs", file=out)
        return True
    ka, kb = g_kinds(sa), g_kinds(sb)
    ignore = frozenset(ka ^ kb)
    if ignore:
        print("  gameplay (G lines): fields only in A: %s; only in B: %s (another build); compared on the others" % (
            ", ".join(sorted(ka - kb)) or "none", ", ".join(sorted(kb - ka)) or "none"), file=out)
    diff = [f for f in common if not g_equal(sa.g[f], sb.g[f], ignore)]
    if not diff:
        print("  gameplay (G lines): IDENTICAL on all %d frames both logs have (%d-%d)" % (len(common), common[0], common[-1]), file=out)
        return False
    first = diff[0]
    last_world = None
    for s in (sa, sb):
        if s.end and s.end[1] is not None:
            last_world = s.end[1] if last_world is None else min(last_world, s.end[1])
    note = " (after the battle world's last step: the match had ended)" if last_world is not None and first > last_world else ""
    fa, fb = sa.g[first][1], sb.g[first][1]
    names = [n for n in list(fa) + [n for n in fb if n not in fa] if fa.get(n) != fb.get(n) and field_kind(n) not in ignore]
    healed = [f for f in common if f > first and f not in diff]
    print("  gameplay (G lines): FIRST DIFFERENCE at frame %d%s; %d of %d frames from there differ%s" % (
        first, note, len(diff), len([f for f in common if f >= first]),
        "; equal again at %d frames after it (first %d)" % (len(healed), healed[0]) if healed else ""), file=out)
    print("    fields that differ there: %s" % (", ".join(names) or "none (the totals differ: different field lists?)"), file=out)
    vf = [f for f in sorted(set(sa.v) & set(sb.v)) if f <= first]
    if vf:
        f = vf[-1]
        va, vb = values_by_object(sa.v[f]), values_by_object(sb.v[f])
        rows = [n for n in list(va) + [n for n in vb if n not in va] if va.get(n) != vb.get(n)]
        print("    decoded values (V lines) at frame %d%s: %s" % (f, "" if f == first else " (the last frame both have before it)",
              "%d objects differ" % len(rows) if rows else "all equal"), file=out)
        for n in rows[:16]:
            print("      %s A: %s" % (n, va.get(n, "(none)")), file=out)
            print("      %s B: %s" % (" " * len(n), vb.get(n, "(none)")), file=out)
    else:
        print("    (no V lines in both logs at or before frame %d)" % first, file=out)
    report_rng_draws(sa, sb, first, names, out)
    report_hits(sa, sb, first, out)
    return True


HG_TAIL = ("[+0xA4]", "+0xC4", "+0xC8", "+0x24")


def hit_word_diffs(a, b, kind):
    """The words of one HT / HG line that differ between the logs: [(where, a, b)]"""
    pa, pb = [p.strip().split(",") for p in a.split("|")], [p.strip().split(",") for p in b.split("|")]
    out = []
    for part in range(max(len(pa), len(pb))):
        wa = pa[part] if part < len(pa) else []
        wb = pb[part] if part < len(pb) else []
        for k in range(max(len(wa), len(wb))):
            x = wa[k] if k < len(wa) else "-"
            y = wb[k] if k < len(wb) else "-"
            if x == y:
                continue
            if kind == "HT":
                where = "%s+0x%02X" % ("event" if part == 0 else "slot", 4 * k)
            else:
                where = "in[%d]" % k if part == 0 else "slot%s" % (HG_TAIL[k] if k < len(HG_TAIL) else "[%d]" % k)
            out.append((where, x, y))
    return out


def report_hits(sa, sb, first, out):
    """0211's HT / HG lines in the frames up to the first G difference (the hits' damage events and collision slots, the slots'
    geometry): per frame equal, or each line's words that differ"""
    if not (sa.ht or sb.ht or sa.hg or sb.hg):
        return
    frames = sorted(f for f in set(sa.ht) | set(sb.ht) | set(sa.hg) | set(sb.hg) if first - 8 <= f <= first)
    print("    the hits (0211's HT lines: the damage event | the collision slot; HG: the slot geometry's four floats | its [+0xA4], +0xC4, "
          "+0xC8, +0x24) up to frame %d:" % first, file=out)
    if not frames:
        print("      no hit in frames %d-%d on either side" % (first - 8, first), file=out)
    for f in frames:
        for kind, da, db in (("HT", sa.ht.get(f, []), sb.ht.get(f, [])), ("HG", sa.hg.get(f, []), sb.hg.get(f, []))):
            if not da and not db:
                continue
            if da == db:
                print("      %d %s both: %d line(s), equal" % (f, kind, len(da)), file=out)
                continue
            print("      %d %s: A %d line(s), B %d%s" % (f, kind, len(da), len(db), " (a hit only one side had)" if len(da) != len(db) and
                  kind == "HT" else ""), file=out)
            for i in range(max(len(da), len(db))):
                if i >= len(da) or i >= len(db):
                    print("        %d only %s: %s" % (i, "B" if i >= len(da) else "A", (db if i >= len(da) else da)[i][:160]), file=out)
                    continue
                d = hit_word_diffs(da[i], db[i], kind)
                if not d:
                    print("        %d equal" % i, file=out)
                    continue
                print("        %d *%d word(s) differ: %s" % (i, len(d), "; ".join("%s A %s B %s" % w for w in d[:24])) +
                      (" ..." if len(d) > 24 else ""), file=out)


def report_rng_draws(sa, sb, first, names, out):
    """0159's RN lines around the first G difference when "rng" is among the fields that differ: each side's draws (site:caller:instance)
    in the frames up to it, those only one side has marked"""
    if "rng" not in names:
        return
    report_load_draws(sa, sb, out)
    if not sa.rn and not sb.rn:
        print("    rng differs: no RN lines in either log (before 0159, or CEMU_SMASH4_RNG_LOG=off): the draws aren't named", file=out)
        return
    frames = sorted(f for f in set(sa.rn) | set(sb.rn) if first - 8 <= f <= first)
    print("    rng differs: the RNG draws (0159's RN lines: site:caller:instance; ?N an instance changed with no known draw) up to frame %d:"
          % first, file=out)
    if not frames:
        print("      none noted in frames %d-%d on either side" % (first - 8, first), file=out)
    for f in frames:
        da, db = sa.rn.get(f, []), sb.rn.get(f, [])
        if da == db:
            print("      %d both: %s" % (f, " ".join(da)), file=out)
            continue
        print("      %d A: %s" % (f, " ".join("*" + d if d not in db else d for d in da) or "(none)"), file=out)
        print("      %s B: %s" % (" " * len(str(f)), " ".join("*" + d if d not in da else d for d in db) or "(none)"), file=out)
    if any(sa.rn.get(f, []) != sb.rn.get(f, []) for f in frames):
        print("      (* a draw only that side made: its site names the code; tools/rollback/check_gameplay_sites.py lists the 0159 sites)",
              file=out)


def report_load_draws(sa, sb, out):
    """0161's RP lines: the RNG draws of the battle's load (armed to the session's first frame, every thread), the first that differs"""
    if sa.rp is None and sb.rp is None:
        return
    if sa.rp is None or sb.rp is None:
        print("    the battle's load: an RP line in only one log (%s): its draws %d" % ("A" if sa.rp else "B", (sa.rp or sb.rp)[0]), file=out)
        return
    (na, da), (nb, db) = sa.rp, sb.rp
    if na == nb and da == db:
        print("    the battle's load (0161's RP lines): the same %d draws on both sides" % na, file=out)
        return
    k = next((i for i in range(min(len(da), len(db))) if da[i] != db[i]), min(len(da), len(db)))
    print("    the battle's load (0161's RP lines: site:caller:instance): A %d draws, B %d; the first that differs is #%d: A %s, B %s"
          % (na, nb, k + 1, da[k] if k < len(da) else "(none)", db[k] if k < len(db) else "(none)"), file=out)
    ca = {}
    for d in da:
        ca[d] = ca.get(d, 0) + 1
    cb = {}
    for d in db:
        cb[d] = cb.get(d, 0) + 1
    diff = ["%s A x%d B x%d" % (d, ca.get(d, 0), cb.get(d, 0)) for d in sorted(set(ca) | set(cb)) if ca.get(d, 0) != cb.get(d, 0)]
    print("      the draws whose counts differ: %s" % ("; ".join(diff[:16]) or "none (the same draws in another order)"), file=out)


def compare_logs(path_a, path_b, max_ranges=40, out=sys.stdout, memory=False, to_end=False):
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
        if to_end:
            end, ends_differ = match_end_frame(sa, sb, out)
            differ = differ or ends_differ
            if end is not None:
                cut_at(sa, end)
                cut_at(sb, end)
        else:
            for name, s in (("A", sa), ("B", sb)):
                if s.match_end:
                    print("  match end (%s): frame %d (%s)" % (name, s.match_end[0], s.match_end[1]), file=out)
        gameplay = bool(sa.g) and bool(sb.g)
        compare_pauses(sa, sb, out)
        report_holds(sa, sb, out)
        report_remakes(sa, sb, out)
        report_transforms(sa, sb, out)
        if gameplay:
            differ = compare_gameplay(sa, sb, out) or differ
        elif sa.g or sb.g:
            print("  gameplay (G lines): only in %s; the memory checksum decides" % ("A" if sa.g else "B"), file=out)
        mem_counts = memory or not gameplay
        common = sorted(set(sa.frames) & set(sb.frames))
        if not common:
            print("  no frame in both logs", file=out)
            differ = differ or mem_counts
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
        differ = differ or mem_counts
        if not mem_counts:
            print("  memory (F lines) differs, as expected with G lines (presentation and pre-battle memory, docs/rollback-netplay.md run 2); "
                  "--memory counts it", file=out)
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
    ap.add_argument("--memory", action="store_true", help="logs: F differences count even when both logs have G lines")
    ap.add_argument("--to-end", action="store_true", help="logs: compare only up to the match's end (0006's E ... match_end line)")
    args = ap.parse_args(argv)
    try:
        da, db = is_dump(args.a), is_dump(args.b)
        if da != db:
            print("one file is a dump and the other a checksum log", file=sys.stderr)
            return 2
        if da:
            return compare_dumps(args.a, args.b, args.ranges, args.gap)
        return compare_logs(args.a, args.b, args.ranges, memory=args.memory, to_end=args.to_end)
    except (OSError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
