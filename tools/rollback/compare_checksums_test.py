#!/usr/bin/env python3
"""Unit tests for compare_checksums.py (run: python3 tools/rollback/compare_checksums_test.py)."""
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_checksums as cc  # noqa: E402

HEADER = """# smash4 checksums v1 (Cemu patch 0003); tools/rollback/compare_checksums.py compares two of these
# every 1 frames; block 0x10000; volatile fields left out; tape replay
S 1 battle_seed 0x12345678
R 1 data 0x102f6c00 0xa03ed4
R 1 heap 0x47e00000 0x3c00000
X 1 0x1042b9a0 0x1042b9a4 frame pacer: catch-up lag count
X 1 0x47e20000 0x47e20010 stopwatch start / elapsed (vtable 0x1019E458)
X 1 threads - OS thread objects and stacks (looked up at each checksum)
"""


def frame_line(sess, frame, world, total, data, heap):
    return "F %d %d %d %s data=%s heap=%s\n" % (sess, frame, world, total, data, heap)


def make_log(frames, blocks, end=None):
    """frames: [(frame, world, total, data, heap)], blocks: [(frame, 'name:idx:hash ...')]"""
    text = HEADER
    bl = dict(blocks)
    for fr, w, t, d, h in frames:
        text += frame_line(1, fr, w, t, d, h)
        if fr in bl:
            text += "B 1 %d %s\n" % (fr, bl[fr])
    if end:
        text += "E 1 %d last_world_frame %d the battle world hasn't stepped for 3600 frames\n" % end
    return text


class Tmp:
    def __init__(self):
        self.dir = tempfile.TemporaryDirectory()

    def write(self, name, content):
        path = os.path.join(self.dir.name, name)
        mode = "wb" if isinstance(content, bytes) else "w"
        with open(path, mode) as f:
            f.write(content)
        return path


def run_logs(a, b):
    out = io.StringIO()
    rc = cc.compare_logs(a, b, out=out)
    return rc, out.getvalue()


class LogTests(unittest.TestCase):
    def setUp(self):
        self.t = Tmp()
        self.frames = [(0, 1, "aa", "d0", "h0"), (1, 1, "ab", "d1", "h0"), (2, 1, "ac", "d2", "h1"), (3, 0, "ad", "d3", "h1")]
        self.blocks = [(0, "data:0:0000 data:1:1111 heap:0:2222 heap:5:3333"), (1, "data:1:1112"), (2, "heap:5:3334")]

    def tearDown(self):
        self.t.dir.cleanup()

    def test_identical(self):
        a = self.t.write("a.log", make_log(self.frames, self.blocks))
        b = self.t.write("b.log", make_log(self.frames, self.blocks))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 0, out)
        self.assertIn("IDENTICAL", out)
        self.assertIn("frames compared: 4 (0-3), 3 with a battle step", out)

    def test_first_difference_regions_and_blocks(self):
        fb = list(self.frames)
        fb[2] = (2, 1, "XX", "d2", "HX")         # heap differs at frame 2
        fb[3] = (3, 0, "YY", "d3", "HY")
        bb = list(self.blocks)
        bb[2] = (2, "heap:5:9999 heap:6:aaaa")    # blocks 5 and 6 of the heap differ (6 only in B)
        a = self.t.write("a.log", make_log(self.frames, self.blocks))
        b = self.t.write("b.log", make_log(fb, bb))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("FIRST DIFFERENCE at frame 2", out)
        self.assertIn("regions that differ there: heap", out)
        # blocks 5 and 6 of the heap: one coalesced range 0x47E50000-0x47E70000
        self.assertIn("0x47E50000-0x47E70000 (heap+0x50000, 128 KiB)", out)
        self.assertIn("frames that differ: 2 of 2 from frame 2 on", out)

    def test_blocks_reconstructed_up_to_the_frame(self):
        # data block 1 differs only at frame 1, then both logs agree again (a healed difference)
        fb = list(self.frames)
        fb[1] = (1, 1, "QQ", "DQ", "h0")
        bb = [(0, "data:0:0000 data:1:1111 heap:0:2222 heap:5:3333"), (1, "data:1:7777"), (2, "data:1:1112 heap:5:3334")]
        a = self.t.write("a.log", make_log(self.frames, [(0, self.blocks[0][1]), (1, "data:1:1112"), (2, "heap:5:3334")]))
        b = self.t.write("b.log", make_log(fb, bb))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1)
        self.assertIn("FIRST DIFFERENCE at frame 1", out)
        self.assertIn("0x102F6C00", out)            # the data region's start
        self.assertIn("(data+0x10000, 64 KiB)", out)
        self.assertIn("equal again at 2 frames after it (first 2)", out)

    def test_excluded_ranges_noted(self):
        fb = list(self.frames)
        fb[0] = (0, 1, "zz", "d0", "hz")
        bb = [(0, "data:0:0000 data:1:1111 heap:0:dead heap:5:3333")] + self.blocks[1:]
        a = self.t.write("a.log", make_log(self.frames, self.blocks))
        b = self.t.write("b.log", make_log(fb, bb))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1)
        self.assertIn("0x47E00000-0x47E10000", out)
        self.assertNotIn("partly left out", out.split("0x47E00000-0x47E10000")[1].split("\n")[0])
        # a block holding a left-out stopwatch is flagged
        bb2 = [(0, "data:0:0000 data:1:1111 heap:0:2222 heap:2:beef heap:5:3333")] + self.blocks[1:]
        ba2 = [(0, "data:0:0000 data:1:1111 heap:0:2222 heap:2:feed heap:5:3333")] + self.blocks[1:]
        a2 = self.t.write("a2.log", make_log(self.frames, ba2))
        b2 = self.t.write("b2.log", make_log(fb, bb2))
        rc, out = run_logs(a2, b2)
        self.assertIn("partly left out: 0x47E20000-0x47E20010 stopwatch", out)

    def test_difference_after_the_match(self):
        fb = list(self.frames)
        fb[3] = (3, 0, "zz", "dz", "h1")
        a = self.t.write("a.log", make_log(self.frames, self.blocks, end=(4, 2)))
        b = self.t.write("b.log", make_log(fb, self.blocks, end=(4, 2)))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1)
        self.assertIn("FIRST DIFFERENCE at frame 3 (after the battle world's last step: the match had ended)", out)
        self.assertIn("A ended at frame 4 (battle world last stepped at 2)", out)

    def test_frames_only_in_one_log_and_seeds(self):
        a = self.t.write("a.log", make_log(self.frames, self.blocks))
        b = self.t.write("b.log", make_log(self.frames[:2], self.blocks[:2]).replace("0x12345678", "0x87654321"))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 0, out)                  # the frames both have are equal
        self.assertIn("battle seeds differ", out)
        self.assertIn("A has 4, B 2", out)

    def test_no_blocks(self):
        fb = list(self.frames)
        fb[1] = (1, 1, "zz", "dz", "h0")
        a = self.t.write("a.log", make_log(self.frames, []))
        b = self.t.write("b.log", make_log(fb, []))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1)
        self.assertIn("no B lines", out)

    def test_bad_line(self):
        a = self.t.write("a.log", HEADER + "F 1 notanumber\n")
        b = self.t.write("b.log", make_log(self.frames, self.blocks))
        self.assertEqual(cc.main([a, b]), 2)

    def test_main_dispatch(self):
        a = self.t.write("a.log", make_log(self.frames, self.blocks))
        self.assertEqual(cc.main([a, a]), 0)


def make_dump(regions, excluded, frame=100, why="first mismatch with the reference"):
    head = "S4DUMP01\nsession 1 frame %d why %s\n" % (frame, why)
    for name, start, data in regions:
        head += "R %s 0x%08x 0x%x\n" % (name, start, len(data))
    for a, b, w in excluded:
        head += "X 0x%08x 0x%08x %s\n" % (a, b, w)
    head += "END\n"
    return head.encode() + b"".join(d for _, _, d in regions)


class DumpTests(unittest.TestCase):
    def setUp(self):
        self.t = Tmp()
        self.data = bytes((i * 7) & 0xFF for i in range(0x12000))
        self.heap = bytes(0x20000)

    def tearDown(self):
        self.t.dir.cleanup()

    def run_dumps(self, a, b, gap=16):
        out = io.StringIO()
        rc = cc.compare_dumps(a, b, gap=gap, out=out)
        return rc, out.getvalue()

    def test_identical(self):
        d = make_dump([("data", 0x102F6C00, self.data), ("heap", 0x47E00000, self.heap)], [])
        a, b = self.t.write("a.bin", d), self.t.write("b.bin", d)
        rc, out = self.run_dumps(a, b)
        self.assertEqual(rc, 0, out)
        self.assertIn("data (0x102F6C00+0x12000): identical", out)
        self.assertEqual(cc.main([a, b]), 0)

    def test_ranges_mapped_and_merged(self):
        heap_b = bytearray(self.heap)
        heap_b[0x100] = 1
        heap_b[0x108] = 2                         # within 16 bytes: one range 0x100-0x109
        heap_b[0x11000:0x11004] = b"\x01\x02\x03\x04"
        data_b = bytearray(self.data)
        data_b[0x10] ^= 0xFF                      # in the left-out range below
        ex = [(0x102F6C10, 0x102F6C14, "frame pacer")]
        a = self.t.write("a.bin", make_dump([("data", 0x102F6C00, self.data), ("heap", 0x47E00000, self.heap)], ex))
        b = self.t.write("b.bin", make_dump([("data", 0x102F6C00, bytes(data_b)), ("heap", 0x47E00000, bytes(heap_b))], ex))
        rc, out = self.run_dumps(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("0x47E00100-0x47E00109 (heap+0x100, 9 bytes)", out)
        self.assertIn("0x47E11000-0x47E11004 (heap+0x11000, 4 bytes): A 00000000 B 01020304", out)
        self.assertIn("[left out: 0x102F6C10-0x102F6C14 frame pacer]", out)
        self.assertIn("data (0x102F6C00+0x12000): 1 bytes differ in 1 ranges (0 ranges outside the left-out fields)", out)
        self.assertIn("differing bytes outside the left-out fields: 13", out)

    def test_only_left_out_differences(self):
        data_b = bytearray(self.data)
        data_b[0x10] ^= 0xFF
        ex = [(0x102F6C10, 0x102F6C14, "frame pacer")]
        a = self.t.write("a.bin", make_dump([("data", 0x102F6C00, self.data)], ex))
        b = self.t.write("b.bin", make_dump([("data", 0x102F6C00, bytes(data_b))], ex))
        rc, out = self.run_dumps(a, b)
        self.assertEqual(rc, 0, out)

    def test_different_frames_warn(self):
        a = self.t.write("a.bin", make_dump([("data", 0x102F6C00, self.data)], [], frame=5))
        b = self.t.write("b.bin", make_dump([("data", 0x102F6C00, self.data)], [], frame=6))
        rc, out = self.run_dumps(a, b)
        self.assertIn("WARNING: the dumps are of different frames", out)

    def test_diff_bytes_gap(self):
        x = bytes(100)
        y = bytearray(x)
        y[10] = 1
        y[40] = 1
        self.assertEqual(cc.diff_bytes(x, bytes(y), 16), [(10, 11), (40, 41)])
        self.assertEqual(cc.diff_bytes(x, bytes(y), 64), [(10, 41)])

    def test_mixed_inputs(self):
        a = self.t.write("a.bin", make_dump([("data", 0x102F6C00, self.data)], []))
        b = self.t.write("b.log", HEADER)
        self.assertEqual(cc.main([a, b]), 2)

    def test_truncated_dump(self):
        d = make_dump([("data", 0x102F6C00, self.data)], [])
        a = self.t.write("a.bin", d[:-100])
        self.assertEqual(cc.main([a, a]), 2)


if __name__ == "__main__":
    unittest.main()
