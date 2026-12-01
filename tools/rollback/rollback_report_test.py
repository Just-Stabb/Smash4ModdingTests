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
        self.assertEqual(s.q, [(239, 238, "00000000000000aa", "00000000000000bb", "rng=1 f0=2")])
        self.assertEqual(s.y, [(240, 238, 12, 3, "0x11a00010")])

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
