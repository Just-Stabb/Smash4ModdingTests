#!/usr/bin/env python3
"""Unit tests for rollback_report.py (run: python3 tools/rollback/rollback_report_test.py)."""
import contextlib
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rollback_report as rr  # noqa: E402

HEADER = """# smash4 checksums v1 (Cemu patch 0003); tools/rollback/compare_checksums.py compares two of these
S 1 battle_seed 0x12345678
R 1 rng 0x105759c0 0x40
RB 1 region data 0x102f6c00 0x10cfaad4
RB 1 region root 0x11039068 0x19a00000
"""


def g_lines(n, differ_from=None, end=None):
    text = ""
    for fr in range(n):
        total = "%016x" % (0x1000 + fr if differ_from is None or fr < differ_from else 0x9000 + fr)
        text += "G 1 %d %s rng=%016x f0=%016x\n" % (fr, total, fr, fr * 3)
        if end is not None and fr == end:
            text += "E 1 %d match_end game_set timer=3600 fighters=2 last_world_frame=%d\n" % (fr, fr)
    return text


def k_line(frame, back, result="same", restore=0.2, rerun=5.0, saves=0.4, check=0.1, pages=1800, killed=0):
    return "K 1 %d %d %d %.3f %.3f %.3f %.3f %d %s %d\n" % (frame, frame - back, back, restore, rerun, saves, check, pages, result, killed)


class Tmp:
    def __init__(self):
        self.dir = tempfile.TemporaryDirectory()

    def write(self, name, content):
        path = os.path.join(self.dir.name, name)
        with open(path, "w") as f:
            f.write(content)
        return path


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Tmp()
        self.addCleanup(self.tmp.dir.cleanup)

    def test_regions_rollbacks_and_totals(self):
        text = HEADER + g_lines(10) + k_line(240, 2) + k_line(241, 2, rerun=7.0, restore=0.5)
        text += "RB 1 totals saves 3820 save_ms 0.210 rollbacks 2 rerun_frames 4 restore_ms 0.350 rerun_ms_per_frame 3.000 g_mismatches 0 byte_diffs 0 skipped 0\n"
        s = rr.parse(self.tmp.write("a.log", text))[1]
        self.assertEqual(s.regions, [("data", 0x102F6C00, 0x10CFAAD4), ("root", 0x11039068, 0x19A00000)])
        self.assertEqual(len(s.rollbacks), 2)
        self.assertEqual(s.rollbacks[1]["frame"], 241)
        self.assertEqual(s.rollbacks[1]["from"], 239)
        self.assertEqual(s.rollbacks[1]["frames"], 2)
        self.assertAlmostEqual(s.rollbacks[1]["rerun_ms"], 7.0)
        self.assertEqual(s.rollbacks[0]["result"], "same")
        self.assertEqual(s.totals["rollbacks"], "2")
        self.assertEqual(s.totals["rerun_ms_per_frame"], "3.000")

    def test_q_and_y_lines(self):
        text = HEADER + "Q 1 239 238 00000000000000aa 00000000000000bb rng=1 f0=2\nY 1 240 238 12 3 0x11a00010\n"
        s = rr.parse(self.tmp.write("a.log", text))[1]
        self.assertEqual(s.q, [(239, 238, "00000000000000aa", "00000000000000bb", "rng=1 f0=2", "")])
        self.assertEqual(s.y, [(240, 238, 12, 3, "0x11a00010")])

    def test_0008_lines(self):
        text = HEADER + "Q 1 239 238 aa bb ground,f0 rng=1 f0=2 ground=3\nQ 1 240 238 cc dd - rng=1\n"
        text += "K 1 240 238 2 0.200 5.000 0.400 0.100 1800 same 0 51.250\n"
        text += "A 1 233 o 0x111c6e00 0x111c6f00 0x115c6e20 root+0x18dd98\nA 1 233 o 0x10446620 0x1044662c 0x104913c0 data+0x14fa20\n"
        text += "A 1 233 d 0x12cde0f0 0x12cde100 - root+0x1ca5088\nW 1 239 f0 id=0x0 kind=4\n"
        s = rr.parse(self.tmp.write("a.log", text))[1]
        self.assertEqual(s.q[0], (239, 238, "aa", "bb", "rng=1 f0=2 ground=3", "ground,f0"))
        self.assertEqual(s.q[1][5], "")
        self.assertAlmostEqual(s.rollbacks[0]["wall_ms"], 51.25)
        self.assertEqual(s.attrib, {"o": (2, 0x100 + 0xC), "d": (1, 0x10)})

    def test_0010_effect_field(self):
        text = HEADER + "K 1 240 238 2 0.200 5.000 0.400 0.100 1800 same 0 51.250 0\nK 1 241 239 2 0.200 5.000 0.400 0.100 1800 same 0 51.250 -\n"
        s = rr.parse(self.tmp.write("a.log", text))[1]
        self.assertEqual(s.rollbacks[0]["fx_differ"], 0)
        self.assertIsNone(s.rollbacks[1]["fx_differ"])

    def test_0011_lines(self):
        text = HEADER + "H 1 235 clock 0x3a040010 18 19 outside\nH 1 235 plus1 0x1042ba94 900 901 left-out\n"
        text += "WW 1 240 238 0x104881f0 0x10470d14 | live: 19 243 restored: 17 241 d238: 17 241 s238: 20 242\n"
        text += "# [rb] CRASH REPORT: abort() on the GPU thread; session 1 frame 239\n"
        ss = rr.parse(self.tmp.write("a.log", text))
        s = ss[1]
        self.assertEqual(s.hunt[0], (235, "clock", 0x3A040010, 18, 19, "outside"))
        self.assertEqual(s.watch[0][:2], (240, 238))
        self.assertIn("s238: 20 242", s.watch[0][2])
        self.assertEqual(ss.crashes, ["CRASH REPORT: abort() on the GPU thread; session 1 frame 239"])

    def test_0021_kt_lines(self):
        text = HEADER + k_line(240, 238) + "KT 1 240 238 15.000 7.000 2.300 5.000 1.000 2.000\n"
        s = rr.parse(self.tmp.write("a.log", text))[1]
        self.assertEqual(s.kt[0], (240, 238, 15.0, 7.0, 2.3, 5.0, 1.0, 2.0))
        out = io.StringIO()
        rr.report(self.tmp.write("b.log", text), out=out)
        self.assertIn("where it went (KT, avg ms): wall 15.00 = the logic thread 7.00 (its re-run steps 2.30", out.getvalue())

    def test_0026_kh_lines(self):
        text = HEADER + "KB 1 2164 2162 begin\nKR 1 2164 2162 restored 587 1.973\n"
        out = io.StringIO()
        rr.report(self.tmp.write("a.log", text), out=out)
        self.assertIn("none (it died in the draw side of the first re-run pass, or before)", out.getvalue())
        out = io.StringIO()
        rr.report(self.tmp.write("b.log", text + "KH 1 2162\n"), out=out)
        self.assertIn("re-run steps reached after it (KH): 2162", out.getvalue())

    def test_match_end_first_only(self):
        text = HEADER + "E 1 3820 match_end game_set timer=3600\nE 1 3900 match_end game_set timer=3600\nE 1 8000 last_world_frame 4491 idle\n"
        self.assertEqual(rr.parse(self.tmp.write("a.log", text))[1].match_end, 3820)

    def test_bad_k_line(self):
        with self.assertRaises(ValueError):
            rr.parse(self.tmp.write("a.log", HEADER + "K 1 240 238 two 0.1 0.2 0.3 0.4 5 same 0\n"))


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Tmp()
        self.addCleanup(self.tmp.dir.cleanup)

    def run_report(self, text, truth=None):
        out = io.StringIO()
        path = self.tmp.write("run.log", text)
        tpath = self.tmp.write("truth.log", truth) if truth is not None else None
        rc = rr.report(path, tpath, out=out)
        return rc, out.getvalue()

    def test_clean_sync_run(self):
        rc, text = self.run_report(HEADER + g_lines(10) + k_line(240, 2, rerun=6.0) + k_line(241, 2, rerun=4.0))
        self.assertEqual(rc, 0, text)
        self.assertIn("rollbacks: 2, re-running 4 frames (frames 240-241); results: same 2", text)
        self.assertIn("re-run: 2.500 ms a frame avg, 3.000 max", text)
        self.assertIn("region root 0x11039068-0x19A00000", text)

    def test_differs_q_and_y_fail(self):
        rc, text = self.run_report(HEADER + k_line(240, 2, result="DIFFERS"))
        self.assertEqual(rc, 1)
        self.assertIn("DIFFERS at frames: 240", text)
        rc, text = self.run_report(HEADER + k_line(240, 2) + "Q 1 239 238 aa bb rng=1\n")
        self.assertEqual(rc, 1)
        self.assertIn("re-run gameplay checksum mismatches (Q): 1, the first at frame 239 (re-run from 238)", text)
        rc, text = self.run_report(HEADER + k_line(240, 2) + "Y 1 240 238 12 3 0x11a00010\nY 1 241 239 4 1 0x11a00020\n")
        self.assertEqual(rc, 1)
        self.assertIn("byte-check differences (Y): 2, the first at frame 240 (re-run from 238): 12 bytes in 3 ranges, from 0x11a00010", text)
        self.assertIn("frame 241 from 239: 4 bytes in 1 ranges, from 0x11a00020", text)

    def test_report_0010_effects(self):
        k = "K 1 %d 238 2 0.200 5.000 0.400 0.100 1800 %s 0 51.250 %d\n"
        rc, text = self.run_report(HEADER + k % (240, "same", 0) + k % (241, "same", 0))
        self.assertEqual(rc, 0, text)
        self.assertIn("re-run effect requests not the first run's (sync rollbacks): 0, in 0 rollbacks", text)
        rc, text = self.run_report(HEADER + k % (240, "same", 0) + k % (241, "same", 3) + k % (250, "corrected", 5))
        self.assertEqual(rc, 1)
        self.assertIn("re-run effect requests not the first run's (sync rollbacks): 3, in 1 rollbacks, the first at frame 241", text)

    def test_report_0011(self):
        text = HEADER + k_line(240, 2) + "H 1 235 clock 0x3a040010 18 19 outside\nWW 1 240 238 0x104881f0 | live: 19 restored: 17\n"
        rc, out = self.run_report(text)
        self.assertEqual(rc, 0, out)
        self.assertIn("the clock hunt (H) over frame 235: 1 words equal to the clock, 0 up by 1", out)
        self.assertIn("= clock 0x3A040010: 18 -> 19 (outside)", out)
        self.assertIn("the rollback at frame 240 back to 238: 0x104881f0 | live: 19 restored: 17", out)
        rc, out = self.run_report(text + "# [rb] CRASH REPORT: abort() on host thread 7\n")
        self.assertEqual(rc, 1)
        self.assertIn("CRASH REPORT: abort() on host thread 7", out)

    def test_report_0012_dr(self):
        text = HEADER + k_line(240, 2) + "DR 1 236 0 0x104881f0 step 0x0e006600 0x02ff7a48 0x4bfff5b9 0x00000010 guest\n"
        rc, out = self.run_report(text)
        self.assertEqual(rc, 0, out)
        self.assertIn("watchpoint hits (DR): 1", out)
        self.assertIn("DR0 0x104881F0 frame 236 step, thread 0x0E006600, lr 0x02FF7A48, after bl 0x02FF6FFC, value 0x00000010 (guest)", out)

    def test_report_0013_trace(self):
        text = HEADER + k_line(240, 2) + "T 1 236 clock 0x02100008 0x02ff7a48 17 18 step\nT 1 236 load 0x02100000 o 3 0x21000040 0x21000048 0x00001234\n"
        text += "T 1 236 load 0x02100010 x 1 0x1042ba94 0x1042ba94 0x00000700\n"
        text += "TC 1 236 0x02100008 | 1 0x12c00314 (in the snapshot: root+0x1) = 0x00000014, not written in this pass\n"
        rc, out = self.run_report(text)
        self.assertEqual(rc, 0, out)
        self.assertIn("traced step (T): the match clock changed 1 times; 1 instructions loaded from outside the snapshot, 1 from bytes left out", out)
        self.assertIn("frame 236: the clock 17 -> 18 at 0x02100008 (lr 0x02FF7A48), step", out)
        self.assertIn("frame 236: 0x02100000 loads 0x21000040 x3 (first value 0x00001234)", out)
        self.assertIn("frame 236: the clock write at 0x02100008 took its value from: 1 0x12c00314 (in the snapshot: root+0x1) = 0x00000014, not written", out)

    def test_report_0016_lx(self):
        text = HEADER + k_line(240, 2) + "LX 1 233 0x12b60a94 0x12b60a98 GPU command memory (GX2's command pool, display lists)\n"
        rc, out = self.run_report(text)
        self.assertEqual(rc, 0, out)
        self.assertIn("the logic thread changed, in its step, 1 left-out ranges (LX):", out)
        self.assertIn("0x12B60A94-0x12B60A98: GPU command memory (GX2's command pool, display lists)", out)

    def test_mispredict_corrected_and_killed(self):
        rc, text = self.run_report(HEADER + k_line(250, 4, result="corrected", killed=3) + k_line(270, 4, result="corrected"))
        self.assertEqual(rc, 0, text)
        self.assertIn("results: corrected 2", text)
        self.assertIn("effects killed after re-runs (a misprediction's): 3", text)

    def test_against_the_truth(self):
        run = HEADER + g_lines(10, end=6) + k_line(5, 2)
        rc, text = self.run_report(run, truth=HEADER + g_lines(10, end=6))
        self.assertEqual(rc, 0, text)
        self.assertIn("(G lines up to the match's end): the same", text)
        # a difference after the match's end doesn't count
        rc, text = self.run_report(HEADER + g_lines(10, differ_from=8, end=6) + k_line(5, 2), truth=HEADER + g_lines(10, end=6))
        self.assertEqual(rc, 0, text)
        # one before it does
        rc, text = self.run_report(HEADER + g_lines(10, differ_from=3, end=6) + k_line(5, 2), truth=HEADER + g_lines(10, end=6))
        self.assertEqual(rc, 1, text)
        self.assertIn("DIFFERENT", text)

    def test_report_0008(self):
        text = HEADER + k_line(240, 2).rstrip("\n") + " 50.000\n" + k_line(241, 2).rstrip("\n") + " 70.000\n"
        text += "Q 1 239 238 aa bb ground,f0 rng=1\nQ 1 240 239 cc dd ground rng=1\nA 1 233 d 0x12cde0f0 0x12cde100 - x\n"
        rc, out = self.run_report(text)
        self.assertEqual(rc, 1)
        self.assertIn("a rollback from its restore to its check (the re-run passes, in real time): 60.0 ms avg, 70.0 max", out)
        self.assertIn("fields that differ, by how many mismatches: ground 2, f0 1", out)
        self.assertIn("frame 239 from 238: re-run aa, first run bb, fields ground,f0", out)
        self.assertIn("only the logic thread outside its step (the draw side): 1 ranges, 16 bytes", out)

    def test_unfinished_rollback(self):
        text = HEADER + "KB 1 240 238 begin\nKR 1 240 238 restored 1200 0.250\n" + k_line(240, 2) + "KB 1 241 239 begin\nKR 1 241 239 restored 900 0.200\n"
        s = rr.parse(self.tmp.write("a.log", text))[1]
        self.assertEqual(s.begun, [(240, 238), (241, 239)])
        self.assertEqual(s.restored[1], (241, 239, 900, 0.2))
        rc, out = self.run_report(text)
        self.assertEqual(rc, 1)
        self.assertIn("UNFINISHED: 2 rollbacks begun, 1 finished; the last began at frame 241 (back to 239), its restore done", out)
        rc, out = self.run_report(HEADER + "KB 1 240 238 begin\n")
        self.assertIn("its restore not done", out)

    def test_no_rollback_lines(self):
        rc, text = self.run_report(g_lines(3))
        self.assertEqual(rc, 2)
        self.assertIn("no rollback lines", text)

    def test_main(self):
        path = self.tmp.write("run.log", HEADER + k_line(240, 2))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rr.main([path]), 0)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(rr.main([os.path.join(self.tmp.dir.name, "missing.log")]), 2)


if __name__ == "__main__":
    unittest.main()
