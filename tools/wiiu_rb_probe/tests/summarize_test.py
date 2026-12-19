"""summarize.py on small synthetic runs: v0.1's format (its "first" column bug, no waits) and v0.2's."""
import io
import os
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
        self.assertIn("838!", out)              # a wrong result is marked and never the fastest
        self.assertIn("results checked: 3, wrong: 1", out)
        self.assertIn("the fastest at 4096 KiB, any copy: dcbt+dcbz copy, 8 ahead (plugin -> plugin), 419 MB/s: 4 MiB in 10.0 ms",
                      out)
        self.assertIn("[stall] lines: 2; the longest: [stall] a main-loop pass of 424.4 ms", out)


if __name__ == "__main__":
    unittest.main()
