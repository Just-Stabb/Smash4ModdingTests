#!/usr/bin/env python3
"""Tests of delay_compare.py on synthetic probe logs. Every line is built from the build's own format strings (Smash4Probe.cpp,
Smash4Net.cpp, Smash4LobbyDelay.inl, Smash4SlowPass.inl as of 0233), with the numbers filled in.

    python3 -I tools/rollback/delay_compare_test.py
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import delay_compare  # noqa: E402

BOUNDS = (8, 12, 14, 15.67, 16.17, 17.17, 17.67, 19, 21, 25, 34, 50)


def histo(values):
    """MsHisto::Text() of these intervals (ms)."""
    n = [0] * (len(BOUNDS) + 1)
    for v in values:
        i = 0
        while i < len(BOUNDS) and v >= BOUNDS[i]:
            i += 1
        n[i] += 1
    s = 'count %d' % len(values) + ' avg %.2f max %.2f;' % (sum(values) / len(values) if values else 0.0, max(values) if values else 0.0)
    first = True
    for i, c in enumerate(n):
        if not c:
            continue
        if i == 0:
            s += '%s <%g %d' % ('' if first else ',', BOUNDS[0], c)
        elif i == len(BOUNDS):
            s += '%s %g+ %d' % ('' if first else ',', BOUNDS[i - 1], c)
        else:
            s += '%s %g-%g %d' % ('' if first else ',', BOUNDS[i - 1], BOUNDS[i], c)
        first = False
    if first:
        s += ' none'
    return s


def ds_line(fixed):
    # DsMatchStartLog: "[ds] 0227: this match's input delay on this PC: {}{}{}" with DsInUseText()
    if fixed is None:
        return ("[ds] 0227: this match's input delay on this PC: Auto (0145's rule: 2 - 6 frames from the room's round trip, decided at "
                "the match's start): the room's 2 from 'S'\n")
    return "[ds] 0227: this match's input delay on this PC: %d frames (fixed: the friend lobby's setting, smash4_net_delay.txt)\n" % fixed


def session_line(s, kind, delay):
    return ("[net] session %d: GekkoNet %s session (commit 5d7b05c) from battle frame 2 (its frame 0): window 6, input delay %d, input 32 "
            "bytes a player (its pad's read of the frame); this side's pad kpad0; corrections from frame 288, the first attribution at 120\n"
            % (s, kind, delay))


def start_line(host, delay, auto, other, rtt):
    how = ("auto: the fewest frames, 2 - 6, leaving at most 2.40 of the one-way trip's 1.52 frames to rollbacks, "
           "CEMU_SMASH4_NET_ROLLBACK_MARGIN; the average rollback depth this predicts 1.8 frames (0145's fit to runs 87 / 88)" if auto else
           "fixed, CEMU_SMASH4_NET_DELAY")
    agreed = ("planned 116 ms ahead; the other side's start +1.0 ms from this side's" if host else
              "at the host's planned time as estimated here: the earliest of its messages + the time left - half the least round trip (plan 1)")
    return ("[net] 0145: the start: held 282 ms (GekkoNet started after 150 ms, the round trip ready after 150 ms), round trip %.1f ms (the "
            "larger median: this side's %.1f, 44.7 - 50.8, of its last 12 link pings, the other side's %.1f; GekkoNet's own average none yet), "
            "input delay %d from frame 0, decided in the hold (%s; the other side's %s), the start agreed (%s); the countdown free from frame "
            "2 to 276 (275 frames: every record the filler, every port at rest, the window 6), lockstep 277 - 287 (11 frames: the window 0 "
            "through the start's file resource heap changes; longer if one comes later, the 600-frame 0145 line), rollbacks from 288\n"
            % (rtt, rtt, rtt, delay, how, other, agreed))


def net_stats(when, frame, loads, rolling, live, stalls, stall_ms, ping, jitter, desyncs):
    # RbNetLog's first line with Session::StatsText() and the GekkoNet source's StatsText()
    st = ("%d updates, %d loads re-running %d frames (3 at most), 0 declined (0 frames), %d live frames; saves: 0 held, 747 answered at their "
          "frame's save (1 waiting); %d stalls (%d ms); the window changed 2 times; pacing: 323 frames stretched (97.1 ms in all), 1 held "
          "whole, frames ahead 6.29 at most (0186: on the even clock 599 frames, its period lengthened on 323, slowing started / stopped 4 "
          "times, held whole there 1; frames ahead now 0.00); 0143 late input on: adds at the read 598 (0 left out), at the boundary 1; "
          "polls in the step 1189 (0 session events kept); frames looked at 591: caught 125, would have caught 0, as predicted 221, no side "
          "record 245; caught then confirmed 124, re-run otherwise 0, never confirmed 0; no-op loads 116 (116 frames); side datagrams 590; "
          "0145: held 282 ms (round trip 50.8 ms, input delay 2), GekkoNet's loads in the free countdown 0; GekkoNet: frames ahead 0.00; "
          "ping %d ms (%.1f avg), jitter %.1f ms; 5.44 kB/s out, 6.11 in; rollbacks 134 (1.11 frames avg, 3 max, 1 the last), stalled "
          "updates 376; link: 2373 datagrams out, 2360 in, 0 dropped by the simulated link, 0 from strangers"
          % (live + 300, loads, rolling, live, stalls, stall_ms, ping, ping - 0.5, jitter))
    return ("[net] %s frame %d: %s; batches 18, declined 0 (window 0) + 0 (refused), 0 of them with other inputs; inputs fed 0 (differing 0, "
            "missing 0), not the tape's 0; tokens refused 0; desyncs %d; checksums 639 (0.024 ms avg, 0.057 max); updates 1.581 ms avg, "
            "706.124 max\n" % (when, frame, st, desyncs))


def net_ended(when, frame, why, desyncs):
    return ("[net] %s frame %d: the session ended (%s); batches 295, declined 0 (window 0) + 0 (refused), 0 of them with other inputs; "
            "inputs fed 0 (differing 0, missing 0), not the tape's 0; tokens refused 0; desyncs %d; checksums 7407 (0.025 ms avg, 0.085 max); "
            "updates 0.739 ms avg, 666.107 max\n" % (when, frame, why, desyncs))


def depth_line(when, frame, delay, how, d):
    return ("[net] %s frame %d: 0137: input delay %d (%s); corrections by what the other inputs changed (changing the game's state): "
            "buttons 5 (1), the stick only: under 0.01 4 (0), under 0.05 3 (0), under 0.2 2 (0), more 4 (2); 0138: the same records (the "
            "frame tag only) 0; G lines taken again 15, different 3; GekkoNet's rollbacks by the frames re-run 1 / 2 / 3 / 4+: %d / %d / %d / %d\n"
            % (when, frame, delay, how, d[0], d[1], d[2], d[3]))


def late_line(when, frame, delay, catches):
    return ("[net] %s frame %d: 0143: the late input on (press-to-use %d, GekkoNet's local delay %d); the side channel open from frame 10; "
            "this side's records added at the game's read 7049, at the scene step (a tape's / no pad's) 0 (left out 0), at the boundary 1, "
            "GekkoNet left out 0; GekkoNet polled in the step 14090 (0 session events kept for the boundary); live frames looked at 7041: "
            "late catches %d (LC lines %d), would have caught 0, the side record as GekkoNet had it 3107, none there 1492; caught then "
            "confirmed by GekkoNet's load 2438, re-run otherwise 3, caught but never confirmed 0 (0, or the session ended); no-op loads 2240 "
            "(2246 frames; LN lines 2240); side datagrams sent 7041 (the link closed)\n" % (when, frame, delay, delay - 1, catches, catches))


def press_line(when, frame, avg, delay):
    return ("[net] %s frame %d: 0139: presses (this side's records with a button newly down; 0205: not only from no button) 8, taken by the "
            "game 7 (the tape's 0), not within 8 frames 0, presses the game took that no record started 0; the left stick off the centre 5 "
            "times (0205: counted, not timed: the game's counters are the buttons'); press-to-use (the frames from the read to the step that "
            "took it) %.2f avg (2 - 2; 0 / 1 / 2 / 3 / 4 / 5 / 6 / 7+: 0 / 0 / 7 / 0 / 0 / 0 / 0 / 0), the game's own 0.00 avg, input delay "
            "%d; the path to the screen (live frames, 596): this side's read -> its step's return 1.85 ms avg, -> the draw side's kick 16.98 "
            "ms, kick -> the render side's next GX2SwapScanBuffers 15.41 ms, read -> swap 32.39 ms avg (97.70 max; Cemu's own presenter "
            "after it); 0229: the main loop's order loop-top (CEMU_SMASH4_LOOPTOP=1); a live step's start (its pad read) -> its frame's "
            "shown swap since the install: none\n" % (when, frame, avg, delay))


def own_line(when, s, frame, waits, wait_ms):
    return ("[net] %s session %d frame %d: 0212: pacing own: frames stretched 0 (this PC slowed: only at the window), catch-up frames 0 "
            "(this PC's own frames behind its clock 0, GekkoNet's frames behind 0; asked for and not made 0), extra vsyncs fired 0 (asked "
            "for in the session 0, woke late 0); frames behind its own clock now 0.00 (at most 0.00); GekkoNet's frames ahead now 0.10 "
            "(least -0.50, most 0.90); waits at the window %d (%.1f ms, the longest %.1f ms; the clock lengthened on 0 frames, 0.0 %% now); "
            "paced frames 600\n" % (when, s, frame, waits, wait_ms, wait_ms))


def nc_window(s, frame, values):
    return ("[rb] every 600 frames: session %d frame %d: 0186: the emulated vsync from the even clock (16.667 ms; fired 17173, 0.000 ms "
            "late avg, 0.120 max; restarted after a stall 0; its period lengthened now no; a high-resolution timer); presents (Latte's "
            "swaps) %s (within 16.17 - 17.17 ms 83.3 %%); emulated vsyncs count 600 avg 16.67 max 16.92; 16.17-17.17 600; the display's "
            "vblanks none measured; logic steps (scene step to catch-up test, ms) count 599 avg 5.19 max 9.05; 4-6 599; live saves (ms) "
            "count 599 avg 0.65 max 0.86; 0.5-1 599\n" % (s, frame, histo(values)))


def nc_totals(s, values):
    return ("[rb] session %d 0186 totals: presents %s (within 16.17 - 17.17 ms 87.5 %%); logic steps count 7759 avg 3.46 max 936.05; "
            "1-2 7759\n" % (s, histo(values)))


def rb_totals(s, rollbacks, rerun):
    return ("[rb] session %d totals: saves 7759 (0.635 ms avg, 8.862 max, 635 pages avg); rollbacks %d re-running %d frames (restore 1.143 "
            "ms avg, 3.153 max; re-run 1.150 ms a frame avg); G mismatches 0, byte-check differences 0; skipped 0\n" % (s, rollbacks, rerun))


def slow_pass(n, s, frame, ms):
    return ("[slow] 0231: pass %d (session %d frame %d, rollback), %.1f ms with 1 re-run pass: threads 0x1 20.0; idle 1.0; the game's "
            "swap at +3.0, 1 present (the last at +4.0, the longest 0.5 ms), 1 vsync\n" % (n, s, frame, ms))


def slow_sum(s, passes, slow, longest, past=0):
    return ("[slow] 0231: session %d (passes 100 - %d): %d passes, %d of 25 ms or more (%.1f ms in all; %d logged%s), the longest %.1f ms "
            "(pass 120, frame 30)\n" % (s, 100 + passes - 1, passes, slow, slow * 30.0, slow - past, ", %d past the cap" % past if past else "",
                                         longest))


def display(when, frame, p1, p2, p3, never):
    return ("[display] %s frame %d: 0143: the host's display path (Vulkan): the guest's GX2SwapScanBuffers 600 (0 past the queue), Latte's "
            "HLE swaps 600 (0 with no guest swap queued); guest swap -> Latte's HLE swap 0.482 ms avg (58.551 max); -> "
            "VulkanRenderer::SwapBuffer 0.014 ms avg (0.188 max); SwapBuffer 0.050 ms avg (11.232 max) (the image's acquire 0.002 ms avg "
            "(0.011 max); the previous frame's command buffer 0.001 ms avg (11.030 max); the present wait (the queue depth) 0.000 ms avg "
            "(0.001 max); vkQueuePresentKHR 0.031 ms avg (0.186 max)); presents %d: shown within 1 present %d, within 2 %d, 3 or more %d, "
            "not seen shown %d (vkWaitForPresentKHR(id, 0) at each present, on the presenting thread); 0229: the main loop's order loop-top "
            "(CEMU_SMASH4_LOOPTOP=1); a live step's start (its pad read) -> its frame's shown swap since the install: none\n"
            % (when, frame, p1 + p2 + p3 + never, p1, p2, p3, never))


LINK = ("[net] 0162: the link: iroh, direct, RTT 47.9 ms (direct); the battle channel: 11 messages sent, 6 received; the match channel: 0 "
        "sent, 0 received; 29 sent in fragments (78 fragments), 20 put together, 0 lost a fragment; the largest datagram 1162 bytes (at most "
        "1162); not taken by the connection 18904\n")


def match(s, host, setting, delay, other, rtt, depth, rerun, catches, desync=False, spikes=(), slow=(), start_spike=300.0):
    """A 3-window match (frames 2 - 1802): the first window holds the start's spike, the mid-match ones the given spikes."""
    auto = setting is None
    kind = 'host' if host else 'join'
    how = 'auto, decided at frame 2' if auto else 'fixed'
    t = ds_line(setting) + LINK + session_line(s, kind, delay) + start_line(host, delay, auto, other, rtt)
    rb = sum(depth)
    for k, frame in enumerate((600, 1200, 1800)):
        part = (k + 1) / 3.0
        t += net_stats('every 600 frames:', frame, int(rb * part), int(rerun * part), frame - 2, 50 + k, 500 + 10 * k, 66, 4.0 + k, 0)
        t += depth_line('every 600 frames:', frame, delay, how, [int(d * part) for d in depth])
        t += late_line('every 600 frames:', frame, delay, int(catches * part))
        t += press_line('every 600 frames:', frame, delay + 0.1, delay)
        t += own_line('every 600 frames:', s, frame, 1 if k else 0, 5.0 if k else 0.0)
        vals = [16.67] * 590 + [18.0] * 10
        if k == 0:
            vals[0] = start_spike
        else:
            for i, v in enumerate(spikes):
                vals[1 + i + (k - 1) * 100] = v
        t += nc_window(s, frame, vals)
        t += display('every 600 frames:', frame, 590, 8, 2, 0)
        if k == 1:
            for n, (f, ms) in enumerate(slow):
                t += slow_pass(1000 + n, s, f, ms)
    if desync:
        t += ("[net] DESYNC at session frame 1850 (battle frame 1852): checksum a3984cf6 here, 7d20acdc on the other side; the V lines of "
              "the frame in the checksum log (this side's; the other side's log has its own)\n")
        t += net_ended('the session ended:', 1852, 'GekkoNet found a desync at frame 1850 (checksum a3984cf6 here, 7d20acdc on the other side)', 1)
    else:
        t += net_ended('end of', 1802, 'the match ended', 0)
    t += depth_line('end of', 1802, delay, how, depth)
    t += late_line('end of', 1802, delay, catches)
    t += rb_totals(s, rb, rerun)
    t += nc_totals(s, [16.67] * 1700 + [start_spike])
    t += slow_sum(s, 1800, len(slow) + 1, max([ms for _, ms in slow] + [start_spike]))
    return t


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = delay_compare.main(argv)
    return rc, out.getvalue()


def row(text, name):
    for line in text.splitlines():
        if line.startswith(name + ' ') or line == name:
            return line[len(name):].split()
    raise AssertionError('no row %r in\n%s' % (name, text))


def test_histo():
    h = delay_compare.Histo()
    assert h.add_text(histo([16.67] * 98 + [26.0, 60.0]))
    assert h.count == 100 and h.max == 60.0, (h.count, h.max)
    assert h.at_least(17.17) == 2 and h.at_least(25) == 2 and h.at_least(34) == 1, h.bins
    assert h.p99() == '25-34', h.p99()
    h2 = delay_compare.Histo()
    h2.add_text(histo([16.67] * 100))
    h.merge(h2)
    assert h.count == 200 and h.p99() == '16.17-17.17', (h.count, h.p99())
    assert not delay_compare.Histo().add_text('nothing here')


def test_three_runs(d):
    """One Cemu session per PC, three matches: Auto (2 on this link), fixed 2, fixed 1: both PCs agree, no flag."""
    host = (match(1, True, None, 2, 2, 50.8, (40, 50, 10, 0), 130, 300, spikes=(26.0, 40.0)) +
            match(2, True, 2, 2, 2, 51.0, (40, 50, 10, 0), 130, 300) +
            match(3, True, 1, 1, 1, 52.0, (90, 120, 30, 6), 300, 200, spikes=(26.0, 26.0, 26.0), slow=((900, 30.0), (1500, 40.0), (100, 99.0))))
    guest = (match(1, False, None, 2, 2, 50.8, (4, 5, 1, 0), 13, 290) +
             match(2, False, 2, 2, 2, 51.0, (4, 5, 1, 0), 13, 290) +
             match(3, False, 1, 1, 1, 52.0, (9, 12, 3, 0), 30, 210))
    hp, gp = os.path.join(d, 'h.log'), os.path.join(d, 'g.log')
    with open(hp, 'w') as f:
        f.write('Smash 4 probe installed: ...\n[net] 0164: some other line\n' + host)
    with open(gp, 'w') as f:
        f.write(guest)
    rc, t = run(['-a', hp, '-b', gp, '--sessions'])
    assert rc == 0, t
    head = t.splitlines()[1].split()
    assert head == ['Auto', 'fixed', '2', 'fixed', '1'], head
    assert 'each cell: host / guest' in t, t
    assert row(t, 'delay used') == ['2', 'auto', '/', '2', 'auto', '2', '/', '2', '1', '/', '1'], row(t, 'delay used')
    assert row(t, "the other PC's (0145)") == ['2', '/', '2', '2', '/', '2', '1', '/', '1'], t
    # rollbacks: 100 in 1800 live frames (30 s) = 3.33 / s; fixed 1's 246 = 8.20 / s
    assert row(t, 'rollbacks / s')[:3] == ['3.33', '/', '0.33'], row(t, 'rollbacks / s')
    assert row(t, 'rollbacks / s')[6] == '8.20', row(t, 'rollbacks / s')
    assert row(t, 'depth 1/2/3/4+ (%)')[0] == '40/50/10/0', t
    assert row(t, 're-run frames / live frame')[0] == '0.072', row(t, 're-run frames / live frame')   # 130 / 1800
    assert row(t, 'avg depth (frames)')[0] == '1.30', t
    assert row(t, 'late catches (/ min)')[:2] == ['300', '(600)'], row(t, 'late catches (/ min)')
    assert row(t, 'round trip at start (ms)')[0] == '50.8', t
    assert row(t, 'GekkoNet ping avg (ms)')[0] == '65.5', t
    assert row(t, 'jitter, worst window (ms)')[0] == '6.0', t
    assert row(t, 'link path')[0] == 'direct', t
    # mid-match: windows 2 - 3 (frames 600 - 1800: 20 s); the start's 300 ms spike only in the whole match's worst
    assert row(t, 'mid-match frames (min)')[:2] == ['1200', '(0.3)'], row(t, 'mid-match frames (min)')
    assert row(t, 'stalls mid-match (ms)')[:2] == ['2', '(20)'], row(t, 'stalls mid-match (ms)')
    assert row(t, 'waits at the window mid-match (ms)')[:2] == ['2', '(10)'], t
    assert row(t, 'press-to-use avg (frames)')[0] == '2.10', t
    assert row(t, 'frame times mid-match: presents')[0] == '1200', t
    assert row(t, '  worst (ms)')[0] == '40.0', row(t, '  worst (ms)')
    assert row(t, '  >=17.17 ms (/ min)')[:2] == ['24', '(72.0)'], row(t, '  >=17.17 ms (/ min)')     # 2 x 10 at 18 ms + 4 spikes
    assert row(t, '  >=25 ms (/ min)')[:2] == ['4', '(12.0)'], row(t, '  >=25 ms (/ min)')
    assert row(t, '  >=34 ms (/ min)')[:2] == ['2', '(6.0)'], row(t, '  >=34 ms (/ min)')
    assert row(t, '  p99 bin (ms)')[0] == '17.67-19', row(t, '  p99 bin (ms)')
    assert row(t, 'worst present, whole match (ms)')[0] == '300.0', t
    # fixed 1's slow passes: 30 / 40 ms mid-match (frames 900, 1500), the 99 ms one at frame 100 (the start) left out
    assert row(t, 'slow passes mid-match (>=25, >=34)')[10:13] == ['2,', '1', '/'], row(t, 'slow passes mid-match (>=25, >=34)')
    assert row(t, '  longest mid-match (ms)')[6] == '40.0', row(t, '  longest mid-match (ms)')
    assert row(t, 'shown within 1/2/3+ present (%)')[0] == '98.3/1.3/0.3', row(t, 'shown within 1/2/3+ present (%)')
    assert row(t, 'desyncs') == ['0', '/', '0', '0', '/', '0', '0', '/', '0'], t
    assert 'No flags' in t, t
    assert 'host match 3: session 3' in t and 'guest match 1: session 1' in t, t


def test_mismatch_and_desync(d):
    """The guest kept Auto (2) when the host went to fixed 1: flagged from each log alone and across the two; a desync flagged."""
    host = match(1, True, 1, 1, 2, 50.0, (10, 10, 0, 0), 30, 100, desync=True)
    guest = match(1, False, None, 2, 1, 50.0, (1, 1, 0, 0), 3, 100)
    hp, gp = os.path.join(d, 'mh.log'), os.path.join(d, 'mg.log')
    with open(hp, 'w') as f:
        f.write(host)
    with open(gp, 'w') as f:
        f.write(guest)
    rc, t = run(['-a', hp, '-b', gp])
    assert rc == 1, t
    assert 'MISMATCH fixed 1/Auto' in t, t
    assert 'host, match 1 (session 1, mh.log): this PC played at 1, the other PC at 2: NOT the same delay' in t, t
    assert 'guest, match 1 (session 1, mg.log): this PC played at 2, the other PC at 1: NOT the same delay' in t, t
    assert 'match 1: host played fixed at 1, guest auto at 2: NOT the same delay' in t, t
    assert 'host, session 1 (fixed 1): 1 desync' in t, t
    assert "don't pair up" not in t, t
    # the desync's session ended at frame 1852: live frames 1850
    rc1, t1 = run([hp, '--sessions'])
    assert rc1 == 1 and '1850 live frames' in t1, t1
    assert row(t1, 'desyncs') == ['1'], t1


def test_zip_and_runs_per_start(d):
    """One Cemu start per run (three zips a PC, R233's way); a zip's .1.log read before its .log; a match missing on one PC."""
    paths = []
    for name, setting, delay in (('R234H_AUTO', None, 2), ('R234H_D2', 2, 2), ('R234H_D1', 1, 1)):
        z = os.path.join(d, name + '_logs.zip')
        text = match(1, True, setting, delay, delay, 60.0, (5, 5, 0, 0), 15, 50)
        cut = text.index('[net] every 600 frames: frame 1200:')
        with zipfile.ZipFile(z, 'w') as zf:
            zf.writestr(name + '_smash4_probe.log', text[cut:])
            zf.writestr(name + '_smash4_probe.1.log', text[:cut])   # (written second: the order in the zip doesn't matter)
            zf.writestr(name + '_log.txt', 'Cemu log\n')
        paths.append(z)
    gz = os.path.join(d, 'R234J_AUTO_logs.zip')
    with zipfile.ZipFile(gz, 'w') as zf:
        zf.writestr('R234J_AUTO_smash4_probe.log', match(1, False, None, 2, 2, 60.0, (1, 0, 0, 0), 1, 50))
    rc, t = run(['-a'] + paths + ['-b', gz])
    assert rc == 1, t
    assert t.splitlines()[1].split() == ['Auto', 'fixed', '2', 'fixed', '1'], t
    assert row(t, 'rollbacks / s')[:3] == ['0.33', '/', '0.03'], row(t, 'rollbacks / s')
    assert row(t, 'rollbacks / s')[3:6] == ['0.33', '/', '-'], row(t, 'rollbacks / s')
    assert 'host has 3 matches, guest 1: paired in order up to the shorter' in t, t
    # one PC alone, its three zips: no flag
    rc, t = run(paths)
    assert rc == 0 and 'each cell: host)' in t, t
    bad = os.path.join(d, 'empty.zip')
    with zipfile.ZipFile(bad, 'w') as zf:
        zf.writestr('readme.txt', 'x')
    with contextlib.redirect_stderr(io.StringIO()):
        rc, t = run([bad])
    assert rc == 2, rc


def test_box_notes(d):
    """The lobby box fixed by the ini, a change during a match, a log with no match."""
    text = ("[ds] 0227: install: D1 placed (13 words as read, the same in the three exes): the friend lobby's delay box (x 0.0867 - 0.2336, "
            "y 0.0417 - 0.0972 of the picture, between the back arrow and the rules bar) on the room's character select; ZR one step forward, "
            "ZL one back (Auto, 1 - 8); the setting Auto (NOT used: CEMU_SMASH4_NET_DELAY=3 in smash4_rollback.ini wins); this PC's delay 3 "
            "frames (fixed: CEMU_SMASH4_NET_DELAY=3 in smash4_rollback.ini)\n")
    m = match(1, True, 3, 3, 3, 50.0, (1, 1, 0, 0), 3, 10)
    cut = m.index('[net] every 600 frames: frame 1200:')
    m = m[:cut] + "[ds] 0227: the input delay 2 waits: a match is under way (it applies from the next match; this one keeps 3)\n" + m[cut:]
    p = os.path.join(d, 'box.log')
    with open(p, 'w') as f:
        f.write(text + m)
    rc, t = run([p])
    assert rc == 1, t
    assert 'fixed by CEMU_SMASH4_NET_DELAY=3 in smash4_rollback.ini' in t, t
    assert 'the box was changed to 2 during the match' in t, t
    assert t.splitlines()[1].split() == ['fixed', '3'], t
    q = os.path.join(d, 'none.log')
    with open(q, 'w') as f:
        f.write('[pace] 0233: in force at the probe\'s install: ...\n')
    rc, t = run([q])
    assert rc == 1 and 'No netplay match in the logs.' in t and 'no netplay match in this log' in t, t


def main():
    d = tempfile.mkdtemp()
    try:
        test_histo()
        test_three_runs(d)
        test_mismatch_and_desync(d)
        test_zip_and_runs_per_start(d)
        test_box_notes(d)
    finally:
        shutil.rmtree(d)
    print('delay_compare_test: all passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
