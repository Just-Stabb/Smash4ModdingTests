#!/usr/bin/env python3
"""Compare a netplay's input delays from the probe logs (R234_delay_compare.bat: Auto, fixed 2, fixed 1 on the user's own link).

    python3 -I tools/rollback/delay_compare.py -a HOST_ZIP_OR_LOG... [-b GUEST_ZIP_OR_LOG...] [--sessions]

Each argument is a run's zip (R234H_DELAYS_logs.zip, R234J_D2_logs.zip, ...: its smash4_probe.1.log, then its smash4_probe.log, are
read; nothing is extracted) or a smash4_probe.log itself. -a is one PC, -b the other (optional); a PC's files are read in the order
given and their matches (GekkoNet sessions) taken in that order. With both PCs, the two PCs' matches are paired in order. Every match
goes to the run of the delay it was played at (Auto, fixed 2, fixed 1, ...), so one Cemu session with three matches (the lobby's
Delay box) and three Cemu starts (one per run) read the same way.

The lines read (all written in normal play, no setting needed; the formats are the build's, 0137 - 0233):
  [ds] 0227: this match's input delay on this PC: Auto (...) | N frames (fixed: ...)[: the room's N from 'S']
                                     the setting this PC played the match at (the lobby's box, the file, a bat or the ini)
  [net] session S: GekkoNet ... session ... from battle frame F0 (its frame 0): window W, input delay D, ...
                                     a match's start (the session's index S, its first frame)
  [net] 0145: the start: held ... round trip R ms (the larger median: ...), input delay D from frame 0, decided in the hold
        (auto: ... | fixed, CEMU_SMASH4_NET_DELAY; the other side's D2), the start agreed (planned ... | at the host's ...)
                                     the delay used, the other PC's (both PCs agreed?), the round trip it was decided on, host / guest
  [net] <when> frame N: U updates, L loads re-running M frames (X at most), ..., V live frames; ...; T stalls (Tms ms); ...
        GekkoNet: frames ahead ...; ping P ms (Pa avg), jitter J ms; ...; desyncs K; ...
                                     every 600 frames (<when> "every 600 frames:", "the session ended:", "end of"): GekkoNet's
                                     counters, its ping (the round trip during the match), the stalls
  [net] <when> frame N: 0137: ... GekkoNet's rollbacks by the frames re-run 1 / 2 / 3 / 4+: a / b / c / d
                                     the rollbacks by depth (the match so far)
  [net] <when> frame N: 0143: the late input ...: late catches C (LC lines ...), would have caught ...
  [net] <when> frame N: 0139: presses ... press-to-use (the frames from the read to the step that took it) A avg ...
  [net] <when> session S frame N: 0212: pacing ...: ... waits at the window W (Wms ms, the longest ... ms; ...
                                     (per window of 600 frames: summed)
  [rb] session S totals: saves ...; rollbacks R re-running F frames (restore a ms avg, b max; re-run c ms a frame avg); ...
  [rb] session S 0186 totals: presents count N avg A max M; <8 n, 8-12 n, ..., 50+ n (within ...)
  [rb] every 600 frames: session S frame N: 0186: ...; presents (Latte's swaps) count ... (within ...); ...
                                     the frame times: the intervals between the game's presents (the totals, else the windows summed)
  [slow] 0231: session S (passes ...): P passes, K of 25 ms or more (...; L logged[, X past the cap]), the longest Z ms (...)
  [slow] 0231: pass N (session S frame F[, rollback]), Z ms ...
                                     the main loop's passes of 25 ms or more (the first 200 of a session, then those of 100 ms)
  [display] <when> frame N: 0143: ...; presents P: shown within 1 present a, within 2 b, 3 or more c, not seen shown d (...)
                                     when each present reached the screen (Vulkan with present waits only; per window: summed)
  [net] DESYNC ... / [net] GekkoNet: DESYNC ... / [net] DESYNC (0143) ...
                                     a desync (also the counter "desyncs K")
  [net] 0162: the link: iroh, PATH; ...
                                     the link's path (direct or the relay)
The [pace] lines (0233) are normal play's outside a match (menus, matches without rollbacks); in a match the same histograms are
the [rb] 0186 lines above. Not in any log: how a match looked or felt (the players' notes), the other PC's frame times in this
PC's log (each PC's log has its own: give both).

The present histogram's bin edges are 8, 12, 14, 15.67, 16.17, 17.17, 17.67, 19, 21, 25, 34, 50 ms (Smash4Net::IntervalBins), so
"over 16.7 ms" is counted as 17.17 ms or more (a present half a millisecond late or worse), "over 25" as 25 or more and "over 33"
as 34 or more; the p99 is the bin that holds the 99th percentile.

Exit 0: read and printed, no flag; 1: a flag (a mismatched delay, a desync, a match missing on one PC, ...); 2: bad input.
"""
import argparse
import io
import os
import re
import sys
import zipfile

BIN_EDGES = (8, 12, 14, 15.67, 16.17, 17.17, 17.67, 19, 21, 25, 34, 50)

RE_DS_MATCH = re.compile(r"^\[ds\] 0227: this match's input delay on this PC: (Auto|(\d+) frames \(fixed: (.*?)\))(?:.*?: the room's (\d+) from 'S')?")
RE_DS_NOT_PLACED = re.compile(r"^\[ds\] 0227: the friend lobby's delay box (NOT placed|off)")
RE_DS_LOCKED = re.compile(r"^\[ds\] 0227: install: .*the setting \S+ \(NOT used: (.*?) wins\)")
RE_DS_WAITS = re.compile(r"^\[ds\] 0227: the input delay (\S+) waits: a match is under way")
RE_SESSION = re.compile(r"^\[net\] session (\d+): GekkoNet (\S+) session \(commit \w+\) from battle frame (\d+) \(its frame 0\): window (\d+), input delay (\d+)")
RE_START = re.compile(r"^\[net\] 0145: the start: held (\d+) ms (\(.*?\)), round trip ([\d.]+) ms \(the larger median: this side's ([\d.]+), "
                      r"([\d.]+) - ([\d.]+), of its last (\d+) link pings, the other side's ([\d.]+)")
RE_START_DELAY = re.compile(r"input delay (\d+) from frame 0, decided in the hold \((auto|fixed)")
RE_START_OTHER = re.compile(r"; the other side's (\d+|not known)\), the start agreed \((planned|at the host's)")
RE_WHEN = re.compile(r"^\[net\] (every 600 frames:|the session ended:|end of) frame (\d+): (.*)$")
RE_STATS = re.compile(r"^(\d+) updates, (\d+) loads re-running (\d+) frames \((\d+) at most\), (\d+) declined \((\d+) frames\), (\d+) live frames")
RE_STALLS = re.compile(r"; (\d+) stalls \((\d+) ms\)")
RE_PING = re.compile(r"GekkoNet: frames ahead [-\d.]+; ping (\d+) ms \(([\d.]+) avg\), jitter ([\d.]+) ms")
RE_DESYNCS = re.compile(r"; desyncs (\d+);")
RE_DEPTH = re.compile(r"^0137: input delay (\d+) \((.*?)\);.*GekkoNet's rollbacks by the frames re-run 1 / 2 / 3 / 4\+: (\d+) / (\d+) / (\d+) / (\d+)")
RE_LATE = re.compile(r"^0143: the late input .*?late catches (\d+) \(LC lines \d+\), would have caught (\d+)")
RE_PU = re.compile(r"^0139: presses .*?press-to-use \(the frames from the read to the step that took it\) ([\d.]+) avg")
RE_OWN = re.compile(r"^\[net\] .*? session (\d+) frame (\d+): 0212: pacing .*?waits at the window (\d+) \(([\d.]+) ms, the longest ([\d.]+) ms")
RE_RB_TOTALS = re.compile(r"^\[rb\] session (\d+) totals: saves .*?; rollbacks (\d+) re-running (\d+) frames \(restore ([\d.]+) ms avg, ([\d.]+) max; "
                          r"re-run ([\d.]+) ms a frame avg\)")
RE_NC_TOTALS = re.compile(r"^\[rb\] session (\d+) 0186 totals: presents (count .*?) \(within")
RE_NC_WINDOW = re.compile(r"^\[rb\] .*? session (\d+) frame (\d+): 0186: .*?; presents \(Latte's swaps\) (count .*?) \(within")
RE_HISTO = re.compile(r"^count (\d+) avg ([\d.]+) max ([\d.]+);(.*)$")
RE_BIN = re.compile(r"(<[\d.]+|[\d.]+-[\d.]+|[\d.]+\+) (\d+)")
RE_SLOW_SUM = re.compile(r"^\[slow\] 0231: session (\d+) \(passes [^)]*\): (\d+) passes, (\d+) of (\d+) ms or more \(([\d.]+) ms in all; (\d+) logged"
                         r"(?:, (\d+) past the cap)?\), the longest ([\d.]+) ms")
RE_SLOW_PASS = re.compile(r"^\[slow\] 0231: pass (\d+) \(session (\d+) frame (\d+)(, rollback)?\), ([\d.]+) ms")
RE_DISPLAY = re.compile(r"^\[display\] .*?; presents (\d+): shown within 1 present (\d+), within 2 (\d+), 3 or more (\d+), not seen shown (\d+)")
RE_DESYNC_LINE = re.compile(r"^\[net\] (GekkoNet: )?DESYNC")
RE_LINK = re.compile(r"^\[net\] 0162: the link(?: at the session's end)?: iroh, (.*?); the battle channel")


class Histo:
    def __init__(self):
        self.count = 0
        self.max = 0.0
        self.sum = 0.0
        self.bins = {}          # lower edge (0 for "<8") -> count

    def add_text(self, text):
        m = RE_HISTO.match(text.strip())
        if not m:
            return False
        n, avg, mx = int(m.group(1)), float(m.group(2)), float(m.group(3))
        self.count += n
        self.sum += avg * n
        self.max = max(self.max, mx)
        for label, c in RE_BIN.findall(m.group(4)):
            if label.startswith('<'):
                lo = 0.0
            elif label.endswith('+'):
                lo = float(label[:-1])
            else:
                lo = float(label.split('-')[0])
            self.bins[lo] = self.bins.get(lo, 0) + int(c)
        return True

    def merge(self, o):
        self.count += o.count
        self.sum += o.sum
        self.max = max(self.max, o.max)
        for k, v in o.bins.items():
            self.bins[k] = self.bins.get(k, 0) + v

    def at_least(self, ms):
        return sum(v for lo, v in self.bins.items() if lo >= ms - 1e-9)

    def p99(self):
        if not self.count:
            return None
        want, cum = 0.99 * self.count, 0
        for lo in sorted(self.bins):
            cum += self.bins[lo]
            if cum >= want:
                return bin_label(lo)
        return None


def bin_label(lo):
    if lo == 0:
        return '<%g' % BIN_EDGES[0]
    i = BIN_EDGES.index(lo) if lo in BIN_EDGES else -1
    if i < 0 or i == len(BIN_EDGES) - 1:
        return '%g+' % lo
    return '%g-%g' % (lo, BIN_EDGES[i + 1])


class Match:
    """One GekkoNet session (a match, or its Sudden Death) on one PC."""

    def __init__(self, pc, source, index, kind, f0, delay0):
        self.pc, self.source, self.index, self.kind, self.f0 = pc, source, index, kind, f0
        self.ds = None              # (setting text, fixed delay or None, the room's from 'S' or None)
        self.delay = delay0         # the session line's (before the hold)
        self.setting = None         # 'auto' / 'fixed' (0145), else from the [ds] / 0137 line
        self.other = None           # the other PC's delay (0145), None: not known
        self.role = 'host' if kind == 'host' else 'guest' if kind == 'join' else None
        self.rtt = None
        self.rtt_unstable = False
        self.end_frame = None       # "the session ended:" / "end of" frame
        self.last_frame = None      # the last [net] line's frame
        self.stats = None           # (updates, loads, rolling, max, declined, declined_frames, live)
        self.stalls = None
        self.stalls_first = None    # the first 600-frame line's (the start's: the hold, the countdown)
        self.ping = None            # (last, avg, jitter)
        self.jitter_max = None
        self.desync_count = 0
        self.desync_lines = 0
        self.depth = None           # (1, 2, 3, 4+)
        self.ndelay = None          # 0137's delay
        self.late = None            # (catches, would have caught)
        self.press = None           # 0139's press-to-use avg
        self.waits = []             # [(waits, ms, longest)] per 0212 line (a window each)
        self.rb_totals = None       # (rollbacks, rerun frames, restore avg, restore max, rerun ms a frame)
        self.presents = None        # Histo (the session's totals)
        self.windows = []           # [(frame, Histo)]: the 600-frame windows' presents
        self.slow = None            # (passes, slow, threshold, logged, past cap, longest)
        self.slow_passes = []       # logged passes' ms
        self.shown = []             # [[presents, within 1, 2, 3+, never]] per [display] line
        self.link = None
        self.notes = []

    def live_frames(self):
        end = self.end_frame if self.end_frame is not None else self.last_frame
        if end is not None and end > self.f0:
            return end - self.f0
        if self.stats:
            return self.stats[6]
        return 0

    def rollbacks(self):
        if self.depth:
            return sum(self.depth)
        if self.rb_totals:
            return self.rb_totals[0]
        return self.stats[1] if self.stats else None

    def rerun_frames(self):
        if self.rb_totals:
            return self.rb_totals[1]
        return self.stats[2] if self.stats else None

    def frame_times(self):
        """The whole match's presents (the totals, else the windows summed)."""
        if self.presents is not None:
            return self.presents
        if not self.windows:
            return None
        h = Histo()
        for _, w in self.windows:
            h.merge(w)
        return h

    def mid_range(self):
        """(after, upto): the frames of the 600-frame windows after the first (the battle's load and the countdown are in the first;
        the end's partial window and the results' load in none), or None."""
        if len(self.windows) < 2:
            return None
        return self.windows[0][0], self.windows[-1][0]

    def mid_frame_times(self):
        if len(self.windows) < 2:
            return None
        h = Histo()
        for _, w in self.windows[1:]:
            h.merge(w)
        return h

    def mid_slow(self):
        r = self.mid_range()
        if r is None:
            return None
        return [ms for f, ms in self.slow_passes if r[0] < f <= r[1]]

    def mid_stalls(self):
        if self.stalls is None or self.stalls_first is None or self.stalls is self.stalls_first:
            return None
        return self.stalls[0] - self.stalls_first[0], self.stalls[1] - self.stalls_first[1]

    def mid_shown(self):
        return [sum(s[i] for s in self.shown[1:]) for i in range(5)]

    def key(self):
        if self.setting == 'auto':
            return 'Auto'
        if self.setting == 'fixed' and self.delay is not None:
            return 'fixed %d' % self.delay
        return 'unknown'


def read_sources(paths):
    """[(name, text)] for each file: a zip's probe logs (.1 first), or the file."""
    out = []
    for p in paths:
        if zipfile.is_zipfile(p):
            with zipfile.ZipFile(p) as z:
                names = [n for n in z.namelist() if not n.endswith('/')]
                older = sorted(n for n in names if os.path.basename(n).endswith('smash4_probe.1.log'))
                main = sorted(n for n in names if os.path.basename(n).endswith('smash4_probe.log'))
                if not older and not main:
                    raise ValueError('%s: no smash4_probe.log in the zip' % p)
                text = ''.join(z.read(n).decode('utf-8', 'replace') for n in older + main)
            out.append((os.path.basename(p), text))
        else:
            with open(p, 'rb') as f:
                out.append((os.path.basename(p), f.read().decode('utf-8', 'replace')))
    return out


def parse(pc, source, text):
    """The matches of one log, in order."""
    matches = []
    cur = None
    pending_ds = None
    box_notes = []
    for line in io.StringIO(text):
        line = line.rstrip('\r\n')
        if not line or line[0] != '[':
            continue
        m = RE_DS_MATCH.match(line)
        if m:
            pending_ds = (m.group(1).split(' ')[0] if m.group(2) is None else 'fixed %s' % m.group(2),
                          int(m.group(2)) if m.group(2) else None, int(m.group(4)) if m.group(4) else None)
            continue
        m = RE_DS_NOT_PLACED.match(line)
        if m:
            box_notes.append("the lobby's Delay box %s (%s)" % (m.group(1).lower(), source))
            continue
        m = RE_DS_LOCKED.match(line)
        if m:
            box_notes.append("the lobby's Delay box was fixed by %s (%s)" % (m.group(1), source))
            continue
        m = RE_DS_WAITS.match(line)
        if m and cur is not None:
            cur.notes.append('the box was changed to %s during the match (it applied from the next one)' % m.group(1))
            continue
        m = RE_SESSION.match(line)
        if m:
            cur = Match(pc, source, int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(5)))
            if pending_ds:
                cur.ds = pending_ds
                pending_ds = None
            matches.append(cur)
            continue
        if cur is None:
            continue
        m = RE_START.match(line)
        if m:
            cur.rtt = float(m.group(3))
            cur.rtt_unstable = 'NOT stable' in m.group(2)
            d = RE_START_DELAY.search(line)
            if d:
                cur.delay = int(d.group(1))
                cur.setting = d.group(2)
            o = RE_START_OTHER.search(line)
            if o:
                cur.other = None if o.group(1) == 'not known' else int(o.group(1))
                cur.role = 'host' if o.group(2) == 'planned' else 'guest'
            continue
        m = RE_WHEN.match(line)
        if m:
            when, frame, rest = m.group(1), int(m.group(2)), m.group(3)
            cur.last_frame = frame
            if when != 'every 600 frames:' and cur.end_frame is None:
                cur.end_frame = frame
            s = RE_STATS.match(rest)
            if s:
                cur.stats = tuple(int(x) for x in s.groups())
                t = RE_STALLS.search(rest)
                if t:
                    cur.stalls = (int(t.group(1)), int(t.group(2)))
                    if cur.stalls_first is None:
                        cur.stalls_first = cur.stalls
                p = RE_PING.search(rest)
                if p:
                    cur.ping = (int(p.group(1)), float(p.group(2)), float(p.group(3)))
                    cur.jitter_max = max(cur.jitter_max or 0.0, float(p.group(3)))
            k = RE_DESYNCS.search(rest)
            if k:
                cur.desync_count = max(cur.desync_count, int(k.group(1)))
            d = RE_DEPTH.match(rest)
            if d:
                cur.ndelay = int(d.group(1))
                cur.depth = tuple(int(x) for x in d.groups()[2:])
                if cur.setting is None:
                    cur.setting = 'fixed' if d.group(2) == 'fixed' else 'auto'
                    cur.delay = cur.ndelay
                continue
            lt = RE_LATE.match(rest)
            if lt:
                cur.late = (int(lt.group(1)), int(lt.group(2)))
                continue
            pu = RE_PU.match(rest)
            if pu:
                cur.press = float(pu.group(1))
            continue
        m = RE_OWN.match(line)
        if m:
            cur.waits.append((int(m.group(3)), float(m.group(4)), float(m.group(5))))
            continue
        m = RE_RB_TOTALS.match(line)
        if m and int(m.group(1)) == cur.index:
            cur.rb_totals = (int(m.group(2)), int(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(6)))
            continue
        m = RE_NC_TOTALS.match(line)
        if m and int(m.group(1)) == cur.index:
            h = Histo()
            if h.add_text(m.group(2)):
                cur.presents = h
            continue
        m = RE_NC_WINDOW.match(line)
        if m and int(m.group(1)) == cur.index:
            h = Histo()
            if h.add_text(m.group(3)):
                cur.windows.append((int(m.group(2)), h))
            continue
        m = RE_SLOW_SUM.match(line)
        if m and int(m.group(1)) == cur.index:
            cur.slow = (int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(6)), int(m.group(7) or 0), float(m.group(8)))
            continue
        m = RE_SLOW_PASS.match(line)
        if m and int(m.group(2)) == cur.index:
            cur.slow_passes.append((int(m.group(3)), float(m.group(5))))
            continue
        m = RE_DISPLAY.match(line)
        if m:
            cur.shown.append([int(m.group(i + 1)) for i in range(5)])
            continue
        if RE_DESYNC_LINE.match(line):
            cur.desync_lines += 1
            continue
        m = RE_LINK.match(line)
        if m:
            cur.link = m.group(1)
            continue
    if cur is None and pending_ds is None and not matches:
        box_notes.append('%s: no netplay match in this log' % source)
    for mt in matches:
        if mt.setting is None and mt.ds:
            mt.setting = 'fixed' if mt.ds[1] else 'auto'
    return matches, box_notes


def parse_pc(pc, paths):
    matches, notes = [], []
    for name, text in read_sources(paths):
        m, n = parse(pc, name, text)
        matches.extend(m)
        notes.extend(n)
    return matches, notes


def fmt_num(v, f='%.2f'):
    return '-' if v is None else f % v


class Agg:
    """A run's matches on one PC."""

    def __init__(self, matches):
        self.m = matches

    def total(self, fn):
        vals = [fn(x) for x in self.m]
        vals = [v for v in vals if v is not None]
        return sum(vals) if vals else None

    def live(self):
        return self.total(lambda x: x.live_frames())

    def rows(self):
        m = self.m
        live = self.live() or 0
        secs = live / 60.0 if live else None
        r = {}
        r['matches'] = str(len(m))
        r['live frames (min)'] = '%d (%.1f)' % (live, live / 3600.0) if live else '-'
        delays = sorted(set('%s%s' % (x.delay if x.delay is not None else '?', '' if x.setting != 'auto' else ' auto') for x in m))
        r['delay used'] = ', '.join(delays) or '-'
        others = sorted(set(str(x.other) if x.other is not None else '?' for x in m))
        r["the other PC's (0145)"] = ', '.join(others)
        rtts = sorted(x.rtt for x in m if x.rtt is not None)
        r['round trip at start (ms)'] = ('%.1f' % rtts[len(rtts) // 2] + ('' if len(rtts) == 1 else ' (%.0f-%.0f)' % (rtts[0], rtts[-1]))) if rtts else '-'
        pings = [x.ping for x in m if x.ping]
        r['GekkoNet ping avg (ms)'] = '%.1f' % (sum(p[1] for p in pings) / len(pings)) if pings else '-'
        jit = [x.jitter_max for x in m if x.jitter_max is not None]
        r['jitter, worst window (ms)'] = '%.1f' % max(jit) if jit else '-'
        links = sorted(set(x.link.split(',')[0].strip() for x in m if x.link))
        r['link path'] = ', '.join(links) if links else '-'
        rb = self.total(lambda x: x.rollbacks())
        r['rollbacks / s'] = fmt_num(rb / secs if rb is not None and secs else None)
        depth = [0, 0, 0, 0]
        for x in m:
            if x.depth:
                for i in range(4):
                    depth[i] += x.depth[i]
        dn = sum(depth)
        r['depth 1/2/3/4+ (%)'] = '/'.join('%.0f' % (100.0 * d / dn) for d in depth) if dn else '-'
        rr = self.total(lambda x: x.rerun_frames())
        r['re-run frames / live frame'] = fmt_num(rr / live if rr is not None and live else None, '%.3f')
        r['avg depth (frames)'] = fmt_num(rr / rb if rr is not None and rb else None)
        rt = [x.rb_totals for x in m if x.rb_totals]
        r['re-run cost (ms / frame)'] = fmt_num(sum(t[4] * t[1] for t in rt) / sum(t[1] for t in rt) if rt and sum(t[1] for t in rt) else None, '%.3f')
        lc = self.total(lambda x: x.late[0] if x.late else None)
        r['late catches (/ min)'] = '%d (%.0f)' % (lc, lc / (live / 3600.0)) if lc is not None and live else '-'
        # mid-match: the 600-frame windows after the first (the battle's load, the hold and the countdown are in the first; the end's
        # partial window and the results' load in none), so the start and the end, the same at any delay, don't hide the difference
        mids = [x.mid_range() for x in m]
        mid_frames = sum(b - a for a, b in (r_ for r_ in mids if r_))
        mid_min = mid_frames / 3600.0 if mid_frames else None
        r['mid-match frames (min)'] = '%d (%.1f)' % (mid_frames, mid_min) if mid_frames else '-'
        st = [x.mid_stalls() for x in m]
        st = [s for s in st if s is not None]
        r['stalls mid-match (ms)'] = '%d (%d)' % (sum(s[0] for s in st), sum(s[1] for s in st)) if st else '-'
        wt = [w for x in m for w in x.waits[1:]]
        r['waits at the window mid-match (ms)'] = '%d (%.0f)' % (sum(w[0] for w in wt), sum(w[1] for w in wt)) if wt else '-'
        pu = [(x.press, x.live_frames()) for x in m if x.press is not None]
        r['press-to-use avg (frames)'] = fmt_num(sum(p * w for p, w in pu) / sum(w for p, w in pu) if pu and sum(w for p, w in pu) else None)
        h = Histo()
        for x in m:
            ft = x.mid_frame_times()
            if ft is not None:
                h.merge(ft)
        if h.count:
            r['frame times mid-match: presents'] = str(h.count)
            r['  worst (ms)'] = '%.1f' % h.max
            r['  p99 bin (ms)'] = h.p99() or '-'
            for lo, name in ((17.17, '  >=17.17 ms (/ min)'), (25, '  >=25 ms (/ min)'), (34, '  >=34 ms (/ min)')):
                c = h.at_least(lo)
                r[name] = '%d (%.1f)' % (c, c / mid_min) if mid_min else str(c)
        else:
            r['frame times mid-match: presents'] = '-'
        whole = [x.frame_times() for x in m]
        whole = [w for w in whole if w is not None and w.count]
        r['worst present, whole match (ms)'] = '%.1f' % max(w.max for w in whole) if whole else '-'
        slow = [x.mid_slow() for x in m]
        slow = [p for s in slow if s is not None for p in s]
        if any(x.slow for x in m):
            r['slow passes mid-match (>=25, >=34)'] = '%d, %d' % (sum(1 for p in slow if p >= 25), sum(1 for p in slow if p >= 34)) + \
                (' (cap)' if any(x.slow and x.slow[4] for x in m) else '')
            r['  longest mid-match (ms)'] = '%.1f' % max(slow) if slow else '-'
            r['  whole match >=25 (longest ms)'] = '%d (%.1f)' % (sum(x.slow[1] for x in m if x.slow), max(x.slow[5] for x in m if x.slow))
        else:
            r['slow passes mid-match (>=25, >=34)'] = '-'
        sh = [0] * 5
        for x in m:
            for i, v in enumerate(x.mid_shown()):
                sh[i] += v
        shown_n = sh[1] + sh[2] + sh[3] + sh[4]
        r['shown within 1/2/3+ present (%)'] = '/'.join('%.1f' % (100.0 * v / shown_n) for v in sh[1:4]) if shown_n else '-'
        r['desyncs'] = str(sum(max(x.desync_count, x.desync_lines) for x in m))
        return r


ORDER = ('Auto', 'fixed 2', 'fixed 1')


def run_order(keys):
    first = [k for k in ORDER if k in keys]
    rest = sorted(k for k in keys if k not in ORDER)
    return first + rest


def summarize(a, b=None, show_sessions=False, out=None):
    """a, b: (label, matches, notes). Returns the flags."""
    out = out or sys.stdout
    flags = []
    for label, matches, notes in (a, b) if b else (a,):
        flags.extend(notes)
        for x in matches:
            if x.other is not None and x.delay is not None and x.other != x.delay:
                flags.append('%s, match %d (session %d, %s): this PC played at %d, the other PC at %d: NOT the same delay' %
                             (label, matches.index(x) + 1, x.index, x.source, x.delay, x.other))
            if x.rtt_unstable:
                flags.append('%s, session %d: the round trip was not stable at the start (the hold timed out)' % (label, x.index))
            for n in x.notes:
                flags.append('%s, session %d: %s' % (label, x.index, n))
            d = max(x.desync_count, x.desync_lines)
            if d:
                flags.append('%s, session %d (%s): %d desync%s' % (label, x.index, x.key(), d, '' if d == 1 else 's'))
    runs = {}                 # key -> ([a matches], [b matches])
    if b:
        am, bm = a[1], b[1]
        if len(am) != len(bm):
            flags.append('%s has %d matches, %s %d: paired in order up to the shorter' % (a[0], len(am), b[0], len(bm)))
        for i in range(max(len(am), len(bm))):
            x = am[i] if i < len(am) else None
            y = bm[i] if i < len(bm) else None
            if x and y:
                if x.delay != y.delay or x.setting != y.setting:
                    flags.append('match %d: %s played %s at %s, %s %s at %s: NOT the same delay' %
                                 (i + 1, a[0], x.setting, x.delay, b[0], y.setting, y.delay))
                    key = 'MISMATCH %s/%s' % (x.key(), y.key())
                else:
                    key = x.key()
                if x.other is not None and x.other != y.delay or y.other is not None and y.other != x.delay:
                    flags.append('match %d: the two logs\' delays don\'t pair up (%s %s, other %s; %s %s, other %s): the matches may be '
                                 'paired wrongly' % (i + 1, a[0], x.delay, x.other, b[0], y.delay, y.other))
            else:
                key = (x or y).key()
            runs.setdefault(key, ([], []))
            if x:
                runs[key][0].append(x)
            if y:
                runs[key][1].append(y)
    else:
        for x in a[1]:
            runs.setdefault(x.key(), ([], []))[0].append(x)
    keys = run_order(runs.keys())
    if not keys:
        print('No netplay match in the logs.', file=out)
        for f in flags:
            print('  - ' + f, file=out)
        flags.append('no netplay match')
        return flags
    cells = {}
    rows = []
    for k in keys:
        ra = Agg(runs[k][0]).rows() if runs[k][0] else {}
        rb = Agg(runs[k][1]).rows() if b and runs[k][1] else {}
        for name in list(ra) + [n for n in rb if n not in ra]:
            if name not in rows:
                rows.append(name)
        cells[k] = (ra, rb)
    names = '%s' % a[0] + (' / %s' % b[0] if b else '')
    print('Input delay comparison (each cell: %s)' % names, file=out)
    w0 = max(len(r) for r in rows) + 2
    colw = []
    table = []
    for k in keys:
        ra, rb = cells[k]
        col = []
        for name in rows:
            va = ra.get(name, '-') if ra else '-'
            if b:
                vb = rb.get(name, '-') if rb else '-'
                v = va if va == vb and name in ('matches',) else '%s / %s' % (va, vb)
            else:
                v = va
            col.append(v)
        colw.append(max(len(k), max(len(v) for v in col)) + 2)
        table.append(col)
    print(''.ljust(w0) + ''.join(k.ljust(w) for k, w in zip(keys, colw)), file=out)
    for i, name in enumerate(rows):
        print(name.ljust(w0) + ''.join(table[j][i].ljust(colw[j]) for j in range(len(keys))), file=out)
    if show_sessions:
        print('', file=out)
        print('Per match:', file=out)
        for label, matches, _ in (a, b) if b else (a,):
            for n, x in enumerate(matches):
                live = x.live_frames()
                rb = x.rollbacks()
                ft = x.mid_frame_times()
                print('  %s match %d: session %d (%s, %s), %s at %s (other %s), round trip %s ms, %d live frames, rollbacks / s %s, '
                      'mid-match: worst present %s ms, >=25 ms %s; desyncs %d' %
                      (label, n + 1, x.index, x.source, x.role or '?', x.setting or '?', x.delay, x.other, fmt_num(x.rtt, '%.1f'), live,
                       fmt_num(rb / (live / 60.0) if rb is not None and live else None), fmt_num(ft.max if ft else None, '%.1f'),
                       ft.at_least(25) if ft else '-', max(x.desync_count, x.desync_lines)), file=out)
    print('', file=out)
    if flags:
        print('FLAGS:', file=out)
        for f in flags:
            print('  - ' + f, file=out)
    else:
        print('No flags: every match had the same delay on both sides, no desync.', file=out)
    return flags


def label_of(matches, fallback):
    roles = set(x.role for x in matches if x.role)
    return roles.pop() if len(roles) == 1 else fallback


def main(argv=None):
    ap = argparse.ArgumentParser(description='Compare the input delay runs (R234) from the probe logs.')
    ap.add_argument('files', nargs='*', help="one PC's zips / probe logs (as -a)")
    ap.add_argument('-a', nargs='+', default=[], help="one PC's zips / probe logs, in order")
    ap.add_argument('-b', nargs='+', default=[], help="the other PC's zips / probe logs, in order")
    ap.add_argument('--sessions', action='store_true', help='also list every match')
    args = ap.parse_args(argv)
    pa = args.a + args.files
    if not pa:
        ap.print_usage(sys.stderr)
        return 2
    try:
        am, an = parse_pc('A', pa)
        bm, bn = parse_pc('B', args.b) if args.b else ([], [])
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        print('error: %s' % e, file=sys.stderr)
        return 2
    la = label_of(am, 'PC A')
    lb = label_of(bm, 'PC B') if args.b else None
    if args.b and la == lb:
        la, lb = la + ' (A)', lb + ' (B)'
    flags = summarize((la, am, an), (lb, bm, bn) if args.b else None, args.sessions)
    return 1 if flags else 0


if __name__ == '__main__':
    sys.exit(main())
