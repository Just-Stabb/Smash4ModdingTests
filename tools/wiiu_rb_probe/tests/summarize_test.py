"""summarize.py on small synthetic runs: v0.1's format (its "first" column bug, no waits), v0.2's, v0.3's and v0.4's (the DMA
engine's [dmae] lines, written here with the format strings of src/bench.c and src/main.c themselves)."""
import io
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import summarize as sm  # noqa: E402


def write(d, name, text):
    with open(os.path.join(d, name), "w") as f:
        f.write(text)


def run(d, *extra):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = sm.main([d] + list(extra))
    return rc, buf.getvalue()


class V1Test(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        log = [
            "[rb_probe] v0.1, title 0005000010144F00; g_every 1",
            "[locate] the game's code at +0x0a000000 from its link addresses, its data at +0x00503000",
            "[bench] core 2 %-20s %-34s %5u KiB: median %6u us (%4u MB/s), min %6u, first %6u%s%u%s%u" % (
                "memcpy", "plugin -> plugin", 4096, 57089, 73, 55906, 57260, "", 0, "", 0),
            "[bench] core 2 %-20s %-34s %5u KiB: median %6u us (%4u MB/s), min %6u, first %6u%s%u%s%u" % (
                "dcbz copy", "game MEM2 -> plugin (a save)", 1024, 6567, 159, 6307, 6376, "", 0, "", 0),
        ]
        write(self.d, "rb_probe.log", "\n".join(log) + "\n")
        rows = ["session,battle_frames,pass_us,main_thread_core_us,gline_us,fighters", "1,0,424410,0,318,2"]
        for f in range(1, 1201):
            rows.append("1,%d,%d,0,180,2" % (f, 16683 if f % 2 else 16684))
        rows.append("1,1300,33804,0,200,2")
        rows.append("1,1301,16000,0,100,0")
        rows.append("1,0,967268,0,100,2")
        write(self.d, "rb_frames.csv", "\n".join(rows) + "\n")
        write(self.d, "rb_checksums.log", "# x\nS 1 console\nG 1 0 aa rng=1\nV 1 0 world\nG 1 1 bb rng=1\n")

    def test_numbers(self):
        rc, out = run(self.d, "--mid", "600", "1200")
        self.assertEqual(rc, 0)
        self.assertIn("(v0.1)", out)
        self.assertIn("2 G lines", out)
        self.assertIn("avg 16.684 ms, p50 16.684, p99 16.684", out)
        self.assertIn("the display: 59.9", out)
        self.assertIn("at the start 424.4 ms", out)
        self.assertIn("at the match's end 33.8 ms (frame 1300)", out)
        self.assertIn("after it (the results) 967.3 ms", out)
        self.assertIn("not measured (v0.1", out)
        self.assertIn("G line on the main thread: avg 0.180 ms", out)

    def test_first_column_fixed(self):
        with open(os.path.join(self.d, "rb_probe.log")) as f:
            b = sm.parse_bench(f.read().splitlines(), True)
        self.assertEqual([r["first"] for r in b], [57260, 6376])
        self.assertEqual(b[0]["method"], "memcpy")
        self.assertEqual(b[1]["what"], "game MEM2 -> plugin (a save)")
        rc, out = run(self.d)
        self.assertIn("4 MiB in 57.1 ms", out)
        self.assertIn("from the game's MEM2 (a save): dcbz copy", out)


class V2Test(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        log = [
            "[rb_probe] v0.2, title 0005000010144F00",
            "[coretime] the main thread's core time: the context's coretime[] + (now - starttime) (timebase ticks)",
            "[bench] core 2 | dcbt+dcbz copy, 8 ahead | plugin -> plugin | 4096 KiB: median 10000 us (419 MB/s), min 9900, "
            "first 10500; check ok",
            "[bench] core 0 | dcbt+dcbz copy, 8 ahead | plugin -> plugin | 4096 KiB: median 11000 us (381 MB/s), min 10900, "
            "first 11500; check ok",
            "[bench] core 2 | LC DMA copy | DMA-able -> LC -> DMA-able | 4096 KiB: median 5000 us (838 MB/s), min 4900, "
            "first 5100; a run's cache work apart: flush 900 us, invalidate 300 us; check WRONG: 5 of 1048576 words differ",
            "[stall] a main-loop pass of 424.4 ms (0.0 ms of it waiting) ending at 61.20 s, in a battle session",
            "[stall] a main-loop pass of 80.0 ms (0.0 ms of it waiting) ending at 20.00 s, outside a battle",
        ]
        write(self.d, "rb_probe.log", "\n".join(log) + "\n")
        rows = ["session,battle_frames,pass_us,wait_us,busy_us,render_wait_us,core_us,gline_us,fighters,core"]
        for f in range(600, 1001):
            rows.append("1,%d,16683,13683,3000,13600,2900,180,2,1" % f)
        write(self.d, "rb_frames.csv", "\n".join(rows) + "\n")

    def test_numbers(self):
        rc, out = run(self.d, "--mid", "600", "1000")
        self.assertEqual(rc, 0)
        self.assertIn("busy (the pass less its waits):   avg 3.000 ms", out)
        self.assertIn("the game's own (busy less G):     avg 2.820 ms", out)
        self.assertIn("of them the render's done event: avg 13.600 ms", out)
        self.assertIn("core time:                        avg 2.900 ms", out)
        self.assertIn("core 1: 401 passes", out)
        self.assertIn("k against Cemu's main thread (1.4 - 1.9 ms a frame): 1.48 - 2.01", out)
        self.assertIn("381-419", out)
        self.assertNotIn("838", out)            # a wrong result has no speed and is never the fastest
        self.assertRegex(out, r"LC DMA copy +DMA-able -> LC -> DMA-able +WRONG\n")
        self.assertIn("results checked: 3, wrong: 1", out)
        self.assertIn("the fastest at 4096 KiB, any copy: dcbt+dcbz copy, 8 ahead (plugin -> plugin), 419 MB/s: 4 MiB in 10.0 ms",
                      out)
        self.assertIn("[stall] lines: 2; the longest: [stall] a main-loop pass of 424.4 ms", out)


    def test_game_copy_differing(self):
        # v0.2 only counted a game-source copy's differing words: all of them (run 2's DMA engine) is wrong, a few is not
        with open(os.path.join(self.d, "rb_probe.log"), "a") as f:
            f.write("[bench] core 2 | DMA engine | game MEM2 -> DMA-able (a save) | 4096 KiB: median 1402 us (2991 MB/s), "
                    "min 1250, first 1715; a run's cache work apart: flush 1800 us, invalidate 669 us; 1048575 of 1048576 words "
                    "differ from the source after the copy (the game writes its data meanwhile)\n")
            f.write("[bench] core 2 | dcbz copy | game MEM2 -> plugin (a save) | 4096 KiB: median 30000 us (139 MB/s), min 29000, "
                    "first 31000; 283 of 1048576 words differ from the source after the copy (the game writes its data "
                    "meanwhile)\n")
            f.write("[bench] plugin buffer a 0x81094000 + 4096 KiB: physical 0x2f954000 (the system's), 0x2f954000 (Aroma's); "
                    "every 4 KiB page contiguous: DMA allowed\n")
        rc, out = run(self.d, "--mid", "600", "1000")
        self.assertNotIn("2991", out)
        self.assertIn("from the game's MEM2 (a save): dcbz copy (game MEM2 -> plugin (a save)), 139 MB/s", out)
        self.assertIn("game MEM2 -> DMA-able (a save): WRONG in all 1 results: no speed", out)
        self.assertIn("physical 0x2f954000", out)
        self.assertIn("the GPU (whose engine this is) has no access", out)


# ---- v0.3: the [dmae] lines, made with bench.c's own format strings (so a change there that summarize.py doesn't follow
# fails here)
BENCH_C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "bench.c")
MAIN_C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main.c")


def c_format(start):
    """the C string literal (adjacent literals joined) of the rbp_log call whose format starts with `start`, as a Python
    format"""
    src = ""
    for path in (BENCH_C, MAIN_C):
        with open(path) as f:
            src += f.read() + "\n"
    i = src.index('"' + start)
    lits = []
    while i < len(src) and src[i] == '"':
        j = i + 1
        while src[j] != '"':
            j += 2 if src[j] == "\\" else 1
        lits.append(src[i + 1:j])
        i = j + 1
        while src[i] in " \t\n":
            i += 1
    fmt = "".join(lits).replace("%llu", "%d").replace("%llx", "%x").replace("%u", "%d")
    return fmt.replace("%p", "0x%x")


def dline(core, op, what, kib, reqs, verdict, mbps, med, sub, wait, done=7):
    fmt = c_format("[dmae] core %d | %s | %s |")
    speed = (", %d MB/s" % mbps) if verdict.startswith("OK") else ": no speed"
    return fmt % (core, op, what, kib, reqs, verdict, speed, med, sub, wait, med - 5, med + 20, done, 7, 300, 150)


class V3Test(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        buf = c_format("[dmae] buffer %s%s %p")
        log = [
            "[rb_probe] v0.3, title 0005000010144F00; g_every 1, v_every 60, bench dma (after 20 s, DMA engine 1, locked cache 1)",
            buf % ("GPU-visible", " (source)", 0x88000000, 4096, 0x1a020000, 0x1a020000,
                   "Aroma's GPU-visible heap", "every 4 KiB page contiguous: DMA tests run"),
            buf % ("plugin heap", " (source)", 0x81094000, 4096, 0x2f954000, 0x2f954000, "Aroma's heaps",
                   "every 4 KiB page contiguous: DMA tests run"),
            dline(2, "fill", "GPU-visible", 64, "1 request", "OK", 2048, 32, 2, 30),
            dline(2, "fill", "plugin heap", 64, "1 request", "WRONG: not written (the poison in every word)", 0, 32, 2, 30),
            dline(2, "copy", "GPU-visible -> GPU-visible", 64, "1 request", "OK", 2048, 32, 2, 30),
            dline(2, "copy", "plugin heap -> GPU-visible", 64, "1 request", "WRONG: zeros in every word", 0, 32, 2, 30),
            dline(2, "copy", "plugin heap -> plugin heap", 4096, "64 x 64 KiB", "WRONG: not written (the poison in every word)",
                  0, 1354, 300, 1054),
            dline(2, "copy", "GPU-visible -> GPU-visible", 4096, "64 x 64 KiB", "OK", 3000, 1398, 330, 1068),
            dline(2, "copy", "GPU-visible -> GPU-visible", 4096, "1 request", "OK", 3200, 1310, 5, 1305),
            dline(2, "copy", "game .data -> GPU-visible", 4096, "1 request",
                  "OK (12 of 1048576 words differ: the game's writes meanwhile)", 3100, 1353, 5, 1348),
            dline(2, "copy", "game .data -> plugin heap", 4096, "1 request", "WRONG: not written (the poison in every word)",
                  0, 1250, 5, 1245, done=6),
            dline(2, "restore", "GPU-visible -> GPU-visible", 4096, "1 request", "OK", 3150, 1331, 5, 1326),
            "[dmae] verdict core 2: plugin heap (physical 0x2f954000): the engine writes it: NO (every DMA into it wrong); ...",
            "[bench] core 2 | dcbz copy | game MEM2 -> plugin (a save) | 4096 KiB: median 30000 us (139 MB/s), min 29000, "
            "first 31000; 283 of 1048576 words differ from the source after the copy (the game writes its data meanwhile)",
        ]
        write(self.d, "rb_probe.log", "\n".join(log) + "\n")

    def test_parse(self):
        with open(os.path.join(self.d, "rb_probe.log")) as f:
            dm = sm.parse_dmae(f.read().splitlines())
        self.assertEqual(len(dm), 10)
        self.assertEqual((dm[0]["op"], dm[0]["src"], dm[0]["dst"], dm[0]["ok"], dm[0]["mbps"]), ("fill", None, "GPU-visible", True,
                                                                                                 2048))
        r = dm[4]
        self.assertEqual((r["src"], r["dst"], r["kib"], r["nreq"], r["req_kib"], r["ok"], r["median"], r["submit"], r["wait"]),
                         ("plugin heap", "plugin heap", 4096, 64, 64, False, 1354, 300, 1054))
        self.assertTrue(dm[7]["ok"])
        self.assertEqual(dm[8]["done"], 6)

    def test_report(self):
        rc, out = run(self.d)
        self.assertEqual(rc, 0)
        self.assertIn("(v0.3)", out)
        # the table: a wrong result has no speed
        self.assertRegex(out, r"DMA engine copy, 64 KiB requests +plugin heap -> plugin heap +- +WRONG\n")
        self.assertRegex(out, r"DMA engine copy, one request +GPU-visible -> GPU-visible +2048 +3200\n")
        self.assertRegex(out, r"DMA engine fill, one request +plugin heap +WRONG +-\n")
        self.assertNotIn("1354", out.split("The DMA engine (v0.3")[0])
        # the fastest: right ones only
        self.assertIn("the fastest at 4096 KiB, any copy: DMA engine copy, one request (GPU-visible -> GPU-visible), 3200 MB/s", out)
        self.assertIn("the fastest at 4096 KiB, from the game's MEM2 (a save): DMA engine copy, one request (game .data -> "
                      "GPU-visible), 3100 MB/s: 4 MiB in 1.4 ms", out)
        # the verdict by buffer
        self.assertIn("GPU-visible (physical 0x1a020000):", out)
        self.assertIn("plugin heap (physical 0x2f954000):", out)
        v = out.split("The DMA engine (v0.3")[1]
        self.assertIn("the engine writes it: YES (6 of 7 DMAs into it right)", v)
        self.assertIn("the engine writes it: NO (all 3 DMAs into it wrong: WRONG: not written x3)", v)
        self.assertIn("the engine reads it:  NO (all 2 copies out of it wrong: WRONG: not written x1, WRONG: zeros in every word x1)",
                      v)
        self.assertIn("the fastest right copy into it (the biggest size): 3200 MB/s, copy GPU-visible -> GPU-visible, 4096 KiB in "
                      "1 request (core 2): 1.31 ms, of it submit 0.01, wait 1.30", v)
        self.assertIn("a request's own cost (the same right copy in 64 KiB requests less in one, a request): median 1.4 us", v)
        self.assertIn("a save (the game's .data -> GPU-visible, right): 4096 KiB in 1.35 ms (3100 MB/s, 1 request, core 2)", v)
        self.assertIn("a restore (the save -> a buffer standing in for the game's memory): 4096 KiB in 1.33 ms (3150 MB/s", v)
        self.assertIn("DMAEWaitDone returned FALSE 1 times in 70 runs", v)
        self.assertIn("[dmae] verdict core 2: plugin heap", v)


def detail(reread=None):
    """the [dmae] detail line after a result (bench.c's format), with v0.4's re-read (later, on another core) when given"""
    fmt = c_format("[dmae]   the first run:")
    rr = ""
    if reread:
        rr = c_format("; re-read 2 ms later") % reread
    return fmt % (0x105, 0x105, 0x105, 0x104, 0x105, "dst+0x0 c3c3c3c3 c3c3c3c3 c3c3c3c3 c3c3c3c3", 2048, 0, 2048, 0, 0, 0, 0, "",
                  rr)


class V4Test(unittest.TestCase):
    """v0.4: the system heap's block (the app's own range), the wrong results read again, the engine's time on wrong DMAs"""
    NW = "WRONG: not written (the poison in every word)"

    def setUp(self):
        self.d = tempfile.mkdtemp()
        log = [
            "[rb_probe] v0.4, title 0005000010144F00; g_every 1, v_every 60, bench dma (after 20 s, DMA engine 1, locked cache 1)",
            c_format("[rb_probe] %s/rb_probe.ini: %d setting") % ("fs:/vol/external01/wiiu/rb_probe", 1, "",
                                                                  "; not taken (an unknown key or a value out of range): ",
                                                                  "bnech"),
            c_format("[dmae] the app's memory, physically") % (0x50000000, 982656, 0xf4000000, 0, "", 0xe0000000, 65536,
                                                                0x2a000000, 0xe0000000, 40960, 0x2a000000, 0x107f9c00,
                                                                0x507f9c00),
            dline(2, "fill", "system heap", 8, "1 request", "OK", 900, 9, 2, 7),
            detail(),
            dline(2, "copy", "GPU-visible -> system heap", 8, "1 request", "OK", 800, 10, 2, 8),
            detail(),
            dline(2, "fill", "GPU-visible", 64, "1 request", self.NW, 0, 32, 2, 30),
            detail((self.NW, 0, self.NW)),
            dline(2, "fill", "plugin heap", 64, "1 request", self.NW, 0, 32, 2, 30),
            detail(("OK", 0, "OK")),
            dline(2, "copy", "GPU-visible -> GPU-visible", 4096, "1 request", self.NW, 0, 1340, 16, 1320),
            detail((self.NW, 0, self.NW)),
            dline(2, "copy", "plugin heap -> plugin heap", 1024, "1 request", self.NW, 0, 346, 12, 335),
            detail((self.NW, 0, self.NW)),
            c_format("[dmae] core %d: the system heap's %u KiB") % (2, 16, 64, 2100),
            c_format("[dmae] the answer, core %d") % (2, 0x5100a000, "YES", "NO"),
        ]
        write(self.d, "rb_probe.log", "\n".join(log) + "\n")

    def test_parse(self):
        with open(os.path.join(self.d, "rb_probe.log")) as f:
            dm = sm.parse_dmae(f.read().splitlines())
        self.assertEqual(len(dm), 6)
        self.assertEqual((dm[0]["dst"], dm[0]["kib"], dm[0]["ok"], dm[0]["reread_later"]), ("system heap", 8, True, None))
        self.assertEqual((dm[2]["reread_later"], dm[2]["reread_other"]), (self.NW, self.NW))
        self.assertEqual((dm[3]["reread_later"], dm[3]["reread_other"]), ("OK", "OK"))

    def test_report(self):
        rc, out = run(self.d)
        self.assertEqual(rc, 0)
        self.assertIn("(v0.4)", out)
        self.assertIn("rb_probe.ini: 1 setting taken; not taken (an unknown key or a value out of range): bnech", out)
        v = out.split("The DMA engine (v0.3 / v0.4")[1]
        self.assertIn("system heap:\n    the engine writes it: YES (2 of 2 DMAs into it right)", v)
        self.assertIn("GPU-visible:\n    the engine writes it: NO (all 2 DMAs into it wrong: WRONG: not written x2)", v)
        self.assertIn("the wrong results read again (2 ms later after a second invalidate, and on another core): 3 of 4 the "
                      "same\n", v)
        self.assertIn("changed: core 2 fill plugin heap, 64 KiB: first %s; later OK; another core OK" % self.NW, v)
        self.assertIn("the engine's wait on wrong DMAs of one request, 1 MiB or more: median 335 us a MiB (3130 MB/s as if it "
                      "moved the data; 2 results, 330 - 335 us a MiB)", v)
        self.assertIn("[dmae] the answer, core 2: the engine writes the app's own range (the system heap, physical 0x5100a000): "
                      "YES; outside it (GPU-visible, plugin heap, .bss): NO", v)
        self.assertIn("[dmae] core 2: the system heap's 16 KiB (its biggest free block 64 KiB or more) held 2100 us", v)
        self.assertIn("[dmae] the app's memory, physically (read only): the data range 0x50000000 + 982656 KiB", v)

    def test_no_right_dma(self):
        # no DMA right anywhere (run 3): reading a buffer can't be told
        with open(os.path.join(self.d, "rb_probe.log")) as f:
            lines = [ln for ln in f.read().splitlines() if "system heap |" not in ln]
        write(self.d, "rb_probe.log", "\n".join(lines) + "\n")
        rc, out = run(self.d)
        self.assertIn("the engine reads it:  can't tell (1 copies out of it, all wrong, and no DMA into any buffer was right)",
                      out)


if __name__ == "__main__":
    unittest.main()
