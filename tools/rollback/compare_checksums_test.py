#!/usr/bin/env python3
"""Unit tests for compare_checksums.py (run: python3 tools/rollback/compare_checksums_test.py)."""
import contextlib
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


def with_gameplay(text, g, v=()):
    """Append 0004's lines: g = [(frame, total, 'f0=.. rng=..')], v = [(frame, 'f0 st=..')]."""
    for fr, total, fields in g:
        text += "G 1 %d %s %s\n" % (fr, total, fields)
    for fr, line in v:
        text += "V 1 %d %s\n" % (fr, line)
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

    def test_gameplay_regions_placed_differently(self):
        """0004's dumps: the g_ regions (objects, pools) sit where each run allocated them; compared by offset."""
        f0 = bytearray(0x100)
        f1 = bytearray(f0)
        f1[0x14:0x18] = b"\x42\x00\x00\x00"                   # a fighter's x
        a = self.t.write("a.bin", make_dump([("g_f", 0x12000000, bytes(f0)), ("g_vertices", 0x13000000, bytes(16))], []))
        b = self.t.write("b.bin", make_dump([("g_f", 0x12010000, bytes(f1)), ("g_vertices", 0x13000000, bytes(16))], []))
        out = io.StringIO()
        rc = cc.compare_dumps(a, b, out=out)
        text = out.getvalue()
        self.assertEqual(rc, 1, text)
        self.assertIn("g_f: placed differently (A 0x12000000+0x100, B 0x12010000+0x100); compared by offset", text)
        self.assertIn("0x12000014-0x12000015 (g_f+0x14, 1 bytes)", text)
        self.assertIn("g_vertices (0x13000000+0x10): identical", text)

    def test_mixed_inputs(self):
        a = self.t.write("a.bin", make_dump([("data", 0x102F6C00, self.data)], []))
        b = self.t.write("b.log", HEADER)
        self.assertEqual(cc.main([a, b]), 2)

    def test_truncated_dump(self):
        d = make_dump([("data", 0x102F6C00, self.data)], [])
        a = self.t.write("a.bin", d[:-100])
        self.assertEqual(cc.main([a, a]), 2)


class GameplayTests(unittest.TestCase):
    """0004's G / V lines."""

    def setUp(self):
        self.t = Tmp()
        self.frames = [(0, 1, "aa", "d0", "h0"), (1, 1, "ab", "d1", "h0"), (2, 1, "ac", "d2", "h1"), (3, 1, "ad", "d3", "h1")]
        self.blocks = [(0, "data:0:0000 heap:0:2222")]
        self.g = [(0, "g0", "rng=r0 f0=a0 f1=b0 ground=c0"), (1, "g1", "rng=r1 f0=a1 f1=b1 ground=c0"),
                  (2, "g2", "rng=r2 f0=a2 f1=b2 ground=c0"), (3, "g3", "rng=r3 f0=a3 f1=b3 ground=c0")]
        self.v = [(0, "world speed=1.0000 battle_frames=4"), (0, "f0 id=0x00000000 st=0 pos=1,2,3"), (0, "f1 id=0x00010000 st=0 pos=4,5,6")]

    def tearDown(self):
        self.t.dir.cleanup()

    def logs(self, frames_b=None, g_b=None, v_b=None, g_a=None):
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks), g_a if g_a is not None else self.g, self.v))
        b = self.t.write("b.log", with_gameplay(make_log(frames_b or self.frames, self.blocks), g_b if g_b is not None else self.g,
                                                v_b if v_b is not None else self.v))
        return a, b

    def test_memory_differs_gameplay_identical(self):
        fb = [(f, w, t + "x", d + "x", h) for f, w, t, d, h in self.frames]   # every F line differs (run 2's case)
        a, b = self.logs(frames_b=fb)
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 0, out)
        self.assertIn("gameplay (G lines): IDENTICAL on all 4 frames both logs have (0-3)", out)
        self.assertIn("memory (F lines) differs, as expected with G lines", out)
        self.assertIn("FIRST DIFFERENCE at frame 0", out)        # the F report is still there

    def test_memory_option_counts_f(self):
        fb = [(f, w, t + "x", d, h) for f, w, t, d, h in self.frames]
        a, b = self.logs(frames_b=fb)
        out = io.StringIO()
        self.assertEqual(cc.compare_logs(a, b, out=out, memory=True), 1, out.getvalue())
        self.assertEqual(cc.main([a, b]), 0)
        self.assertEqual(cc.main([a, b, "--memory"]), 1)

    def test_gameplay_difference_fields_and_values(self):
        gb = list(self.g)
        gb[2] = (2, "gX", "rng=r2 f0=aX f1=b2 ground=c0")
        gb[3] = (3, "gY", "rng=r3 f0=aY f1=b3 ground=cY")
        vb = list(self.v) + [(2, "world speed=1.0000 battle_frames=6"), (2, "f0 id=0x00000000 st=0 pos=1,2.5,3"),
                             (2, "f1 id=0x00010000 st=0 pos=4,5,6")]
        va = list(self.v) + [(2, "world speed=1.0000 battle_frames=6"), (2, "f0 id=0x00000000 st=0 pos=1,2,3"),
                             (2, "f1 id=0x00010000 st=0 pos=4,5,6")]
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks), self.g, va))
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, self.blocks), gb, vb))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("gameplay (G lines): FIRST DIFFERENCE at frame 2; 2 of 2 frames from there differ", out)
        self.assertIn("fields that differ there: f0", out)
        self.assertIn("decoded values (V lines) at frame 2: 1 objects differ", out)
        self.assertIn("f0 A: id=0x00000000 st=0 pos=1,2,3", out)
        self.assertIn("B: id=0x00000000 st=0 pos=1,2.5,3", out)
        self.assertNotIn("f1 A:", out)
        self.assertIn("IDENTICAL: every frame both logs have matches", out)   # the memory side agrees here

    def test_hits_compared(self):
        # 0211: the HT / HG lines at the first G difference (kit 0205's session 23: f0's knockback, the hit's words); a re-run's lines
        # retake the frame's (index 0 starts it again)
        gb = list(self.g)
        gb[2] = (2, "gX", "rng=r2 f0=aX f1=b2 ground=c0")
        gb[3] = (3, "gY", "rng=r3 f0=aY f1=b3 ground=c0")
        ht = ("HT 1 2 0 00000000,bf6bae93,3f8496b3 | 51000000,42000000\nHG 1 2 0 3f800000,0,0,0 | 40a00000,0,0,0\n"
              "HG 1 2 1 3f800000,1,0,0 | 40a00000,0,0,0\n")
        ht_b = ("HT 1 2 0 00000000,11111111,22222222 | 51000000,42000000\nHG 1 2 0 3f800000,0,0,0 | 40a00000,0,0,0\n"
                "HG 1 2 1 3f800000,1,0,0 | 40a00000,0,0,0\n")
        rerun = "HT 1 2 0 deadbeef | 0\nHT 1 2 1 deadbeef | 1\nHG 1 2 0 0 | 0\n"
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks), self.g, self.v) + "HT 1 1 0 7 | 7\n" + rerun + ht)
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, self.blocks), gb, self.v) + "HT 1 1 0 7 | 7\n" + ht_b +
                         "HT 1 2 1 00000000 | 51000001\n")
        sa, sb = cc.parse_log(a)[1], cc.parse_log(b)[1]
        self.assertEqual(sa.ht[2], ["00000000,bf6bae93,3f8496b3 | 51000000,42000000"])     # the re-run's lines replaced
        self.assertEqual(len(sa.hg[2]), 2)
        self.assertEqual(len(sb.ht[2]), 2)
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("the hits (0211's HT lines: the damage event | the collision slot; HG: the slot geometry's four floats", out)
        self.assertIn("1 HT both: 1 line(s), equal", out)
        self.assertIn("2 HT: A 1 line(s), B 2 (a hit only one side had)", out)
        self.assertIn("0 *2 word(s) differ: event+0x04 A bf6bae93 B 11111111; event+0x08 A 3f8496b3 B 22222222", out)
        self.assertIn("1 only B: 00000000 | 51000001", out)
        self.assertIn("2 HG both: 2 line(s), equal", out)
        self.assertEqual(cc.hit_word_diffs("1,2 | 5,6,7,8", "1,2 | 5,9,7,8", "HG"), [("slot+0xC4", "6", "9")])
        self.assertEqual(cc.hit_word_diffs("1,2 | 5", "1,3 | 5,4", "HT"), [("event+0x04", "2", "3"), ("slot+0x04", "-", "4")])
        # no HT / HG lines (before 0211, or CEMU_SMASH4_HIT_LOG=off): nothing said
        b2 = self.t.write("b2.log", with_gameplay(make_log(self.frames, self.blocks), gb, self.v))
        a2 = self.t.write("a2.log", with_gameplay(make_log(self.frames, self.blocks), self.g, self.v))
        rc, out = run_logs(a2, b2)
        self.assertNotIn("the hits (0211", out)

    def test_rng_draws_named(self):
        # 0159: the RN lines at the first rng difference (run 98: an item roll on one side only); 0105's hunt H lines read, not 0006's
        gb = list(self.g)
        gb[2] = (2, "gX", "rng=rX f0=a2 f1=b2 ground=c0")
        gb[3] = (3, "gY", "rng=rY f0=a3 f1=b3 ground=c0")
        rn_a = "RN 1 1 02ab9aa0:02cc4870:0\nRN 1 2 02ab9aa0:02a00000:1\n"
        rn_b = ("H 1 1 clock 0x0e006664 273098888 0 left-out\nH 1 1 plus1 0x0e006664 273098889 1 outside\n"
                "RN 1 1 02ab9aa0:02cc4870:0\nRN 1 2 02ab9aa0:02a00000:1 02ab9aa0:02cc4870:0 ?2\n")
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks), self.g, self.v) + rn_a)
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, self.blocks), gb, self.v) + rn_b)
        sb = cc.parse_log(b)[1]
        self.assertEqual(sb.hunt, [(1, "clock", "0x0e006664 273098888 0 left-out"), (1, "plus1", "0x0e006664 273098889 1 outside")])
        self.assertEqual(sb.remakes, [])
        self.assertEqual(sb.rn[2], ["02ab9aa0:02a00000:1", "02ab9aa0:02cc4870:0", "?2"])
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("fields that differ there: rng", out)
        self.assertIn("rng differs: the RNG draws (0159's RN lines: site:caller:instance; ?N an instance changed with no known draw) up to "
                      "frame 2:", out)
        self.assertIn("1 both: 02ab9aa0:02cc4870:0", out)
        self.assertIn("2 A: 02ab9aa0:02a00000:1", out)
        self.assertIn("B: 02ab9aa0:02a00000:1 *02ab9aa0:02cc4870:0 *?2", out)
        # no RN lines (an older build): said so
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks), self.g, self.v))
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, self.blocks), gb, self.v))
        rc, out = run_logs(a, b)
        self.assertIn("rng differs: no RN lines in either log", out)

    def test_load_draws_named(self):
        # 0161: the RP lines (run 99's Smashville: g.rng differed at session frame 0, the stage's time of day each PC's own)
        gb = list(self.g)
        gb[0] = (0, "gX", "rng=rX f0=a0 f1=b0 ground=c0")
        rp_a = "RP 1 3 02ab9aa0:025d0c5c:0 02ab9aa0:025d0c5c:0 02ab9aa0:025d0c5c:0\n"
        rp_b = "RP 1 3 02ab9aa0:025d0c5c:0 02ab9aa0:025d0c5c:0 02ab9aa0:025d1e14:0\n"
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks), self.g, self.v) + rp_a)
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, self.blocks), gb, self.v) + rp_b)
        self.assertEqual(cc.parse_log(b)[1].rp, (3, ["02ab9aa0:025d0c5c:0", "02ab9aa0:025d0c5c:0", "02ab9aa0:025d1e14:0"]))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("the battle's load (0161's RP lines: site:caller:instance): A 3 draws, B 3; the first that differs is #3: "
                      "A 02ab9aa0:025d0c5c:0, B 02ab9aa0:025d1e14:0", out)
        self.assertIn("the draws whose counts differ: 02ab9aa0:025d0c5c:0 A x3 B x2; 02ab9aa0:025d1e14:0 A x0 B x1", out)
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, self.blocks), gb, self.v) + rp_a)
        rc, out = run_logs(a, b)
        self.assertIn("the battle's load (0161's RP lines): the same 3 draws on both sides", out)

    def test_values_from_an_earlier_frame(self):
        gb = list(self.g)
        gb[3] = (3, "gZ", "rng=rZ f0=a3 f1=b3 ground=c0")
        a, b = self.logs(g_b=gb)
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("fields that differ there: rng", out)
        self.assertIn("decoded values (V lines) at frame 0 (the last frame both have before it): all equal", out)

    def test_healed_and_after_the_match(self):
        gb = list(self.g)
        gb[2] = (2, "gX", "rng=r2 f0=aX f1=b2 ground=c0")
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks, end=(3, 1)), self.g))
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, self.blocks, end=(3, 1)), gb))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("FIRST DIFFERENCE at frame 2 (after the battle world's last step: the match had ended)", out)
        self.assertIn("equal again at 1 frames after it (first 3)", out)
        self.assertIn("(no V lines in both logs at or before frame 2)", out)

    def test_gameplay_in_one_log_only(self):
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, self.blocks), self.g))
        b = self.t.write("b.log", make_log(self.frames, self.blocks))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 0, out)
        self.assertIn("gameplay (G lines): only in A; the memory checksum decides", out)
        fb = [(f, w, t + "x", d, h) for f, w, t, d, h in self.frames]
        b = self.t.write("b2.log", make_log(fb, self.blocks))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)

    def test_parse_g_and_v(self):
        a, _ = self.logs()
        s = cc.parse_log(a)[1]
        self.assertEqual(s.g[1], ("g1", {"rng": "r1", "f0": "a1", "f1": "b1", "ground": "c0"}))
        self.assertEqual(s.v[0][1], "f0 id=0x00000000 st=0 pos=1,2,3")
        self.assertEqual(cc.values_by_object(s.v[0])["world"], "speed=1.0000 battle_frames=4")

    def test_bad_g_line(self):
        a = self.t.write("a.log", HEADER + "G 1 notaframe abc\n")
        self.assertEqual(cc.main([a, a]), 2)


class Phase1After0005Tests(unittest.TestCase):
    """0005: G lines with other fields (timer, fm, e<i>), the battle world's pauses, L lines."""

    def setUp(self):
        self.t = Tmp()
        # frames 0-1 step, 2-3 paused (a freeze), 4 steps, 5-6 paused (after the battle: not a pause between steps)
        self.frames = [(0, 1, "a0", "d", "h"), (1, 1, "a1", "d", "h"), (2, 0, "a2", "d", "h"), (3, 0, "a3", "d", "h"),
                       (4, 1, "a4", "d", "h"), (5, 0, "a5", "d", "h"), (6, 0, "a6", "d", "h")]

    def tearDown(self):
        self.t.dir.cleanup()

    def g(self, extra=""):
        return [(f, "t%d%s" % (f, extra), "rng=r%d speed=s %s" % (f, extra)) for f in range(7)]

    def test_pauses(self):
        s = cc.parse_log(self.t.write("a.log", make_log(self.frames, [])))[1]
        self.assertEqual(cc.pauses(s), [(2, 3)])
        self.assertEqual(cc.fmt_pauses([(2, 3), (10, 30)]), "2-3 (2), 10-30 (21)")
        self.assertEqual(cc.fmt_pauses([]), "none")

    def test_pauses_same_and_different(self):
        a = self.t.write("a.log", make_log(self.frames, []))
        rc, out = run_logs(a, a)
        self.assertEqual(rc, 0, out)
        self.assertIn("battle world paused (same in both): 2-3 (2)", out)
        fb = [(f, w, "a%d" % f, "d", "h") for f, w in ((0, 1), (1, 1), (2, 0), (3, 0), (4, 0), (5, 1), (6, 0))]  # one frame longer (run 3's C9)
        b = self.t.write("b.log", make_log(fb, []))
        rc, out = run_logs(a, b)
        self.assertIn("battle world paused: DIFFERENT", out)
        self.assertIn("A 2-3 (2)", out)
        self.assertIn("B 2-4 (3)", out)

    def test_other_field_lists_compared_on_common_fields(self):
        old = [(f, "t%d" % f, "rng=r%d speed=s" % f) for f in range(7)]
        new = [(f, "n%d" % f, "rng=r%d speed=s timer=c%d fm=m e0=x e1=y" % (f, f)) for f in range(7)]
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, []), old))
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, []), new))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 0, out)
        self.assertIn("fields only in A: none; only in B: e, fm, timer (another build); compared on the others", out)
        self.assertIn("IDENTICAL on all 7 frames", out)
        new[3] = (3, "n3", "rng=rX speed=s timer=c3 fm=m e0=x e1=y")
        b = self.t.write("b2.log", with_gameplay(make_log(self.frames, []), new))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("FIRST DIFFERENCE at frame 3", out)
        self.assertIn("fields that differ there: rng", out)

    def test_same_field_lists_compare_totals(self):
        g = [(f, "t%d" % f, "rng=r%d timer=c%d e0=x" % (f, f)) for f in range(7)]
        gb = list(g)
        gb[5] = (5, "tX", "rng=r5 timer=c5 e0=z")
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, []), g))
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, []), gb))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("FIRST DIFFERENCE at frame 5", out)
        self.assertIn("fields that differ there: e0", out)
        self.assertNotIn("another build", out)
        self.assertTrue(cc.g_equal(("t", {"a": "1"}), ("t", {"a": "2"})))          # no ignored kinds: the totals decide
        self.assertTrue(cc.g_equal(("t", {"a": "1"}), ("u", {"a": "1", "b2": "2"}), frozenset({"b"})))
        self.assertFalse(cc.g_equal(("t", {"a": "1", "f1": "x"}), ("u", {"a": "1", "b2": "2"}), frozenset({"b"})))  # f1 missing

    def test_a_fighter_missing_in_one_log_is_a_difference(self):
        g = [(f, "t%d" % f, "rng=r f0=a f1=b fighters=2") for f in range(7)]
        gb = list(g)
        gb[3] = (3, "tX", "rng=r f0=a fighters=1")              # same build, f1 gone in B
        a = self.t.write("a.log", with_gameplay(make_log(self.frames, []), g))
        b = self.t.write("b.log", with_gameplay(make_log(self.frames, []), gb))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("FIRST DIFFERENCE at frame 3", out)
        self.assertIn("fields that differ there: f1, fighters", out)
        self.assertNotIn("another build", out)

    def test_hold_lines(self):
        text = make_log(self.frames, []) + "L 1 3970 A 0 3940 3944 3970 0.0\nL 1 3971 B 1 3941 -1 3971 12.5\n"
        a = self.t.write("a.log", text)
        s = cc.parse_log(a)[1]
        self.assertEqual(s.holds[0], (3970, "A", 0, 3940, 3944, 3970, 0.0))
        rc, out = run_logs(a, a)
        self.assertEqual(rc, 0, out)
        self.assertIn("panel A slot 0: polled from 3940, really loaded at 3944, released at 3970", out)
        self.assertIn("panel B slot 1: polled from 3941, really loaded at -, released at 3971 after waiting 12.5 ms", out)


class MatchEndTests(unittest.TestCase):
    """0006: the E ... match_end line, H lines and --to-end."""

    def setUp(self):
        self.t = Tmp()
        self.frames = [(f, 1 if f < 6 else 0, "t%d" % f, "d%d" % f, "h") for f in range(10)]

    def tearDown(self):
        self.t.dir.cleanup()

    def log(self, g, end=None, extra=""):
        text = with_gameplay(make_log(self.frames, [], end=(9, 5)), g)
        if end is not None:
            text += "E 1 %d match_end game_set timer=3600 fighters=2 last_world_frame=%d\n" % (end, end)
        return self.t.write("l%d.log" % len(os.listdir(self.t.dir.name)), text + extra)

    def run_to_end(self, a, b):
        out = io.StringIO()
        rc = cc.compare_logs(a, b, out=out, to_end=True)
        return rc, out.getvalue()

    def g(self, differ_from=None, fields="rng=r f0=a"):
        return [(f, "x%d" % f if differ_from is not None and f >= differ_from else "t%d" % f, fields) for f in range(10)]

    def test_parse_match_end_and_remakes(self):
        a = self.log(self.g(), end=4, extra="H 1 8 0 6 5 8\nH 1 8 1 9 5 8\n")
        s = cc.parse_log(a)[1]
        self.assertEqual(s.match_end, (4, "game_set timer=3600 fighters=2 last_world_frame=4"))
        self.assertEqual(s.end, (9, 5, "the battle world hasn't stepped for 3600 frames"))   # the session's end still read
        self.assertEqual(s.remakes, [(8, 0, 6, 5, 8), (8, 1, 9, 5, 8)])
        rc, out = run_logs(a, a)
        self.assertEqual(rc, 0, out)
        self.assertIn("match end (A): frame 4 (game_set timer=3600", out)
        self.assertIn("player 0 at 8 (state 4 from 6, anchor 5, release 8)", out)
        self.assertIn("player 1 at 8 (state 4 from 9, anchor 5, release 8, LATE)", out)
        self.assertIn("re-make frames: same in both", out)

    def test_remake_frames_different(self):
        a = self.log(self.g(), end=4, extra="H 1 8 0 6 5 8\n")
        b = self.log(self.g(), end=4, extra="H 1 9 0 9 5 8\n")
        _rc, out = run_logs(a, b)
        self.assertIn("re-make frames: DIFFERENT", out)

    def test_to_end_leaves_out_the_frames_after_it(self):
        a = self.log(self.g(), end=4)
        b = self.log(self.g(differ_from=6), end=4)
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 1, out)                       # without --to-end the difference at 6 counts
        self.assertIn("FIRST DIFFERENCE at frame 6", out)
        rc, out = self.run_to_end(a, b)
        self.assertEqual(rc, 0, out)
        self.assertIn("match end: frame 4; frames after it left out (--to-end)", out)
        self.assertIn("IDENTICAL on all 5 frames both logs have (0-4)", out)

    def test_to_end_still_finds_a_difference_before_it(self):
        a = self.log(self.g(), end=4)
        b = self.log(self.g(differ_from=3), end=4)
        rc, out = self.run_to_end(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("FIRST DIFFERENCE at frame 3", out)
        self.assertIn("2 of 2 frames from there differ", out)

    def test_to_end_different_match_ends(self):
        a = self.log(self.g(), end=4)
        b = self.log(self.g(), end=5)
        rc, out = self.run_to_end(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("match end: DIFFERENT, A at frame 4, B at 5; compared up to 4", out)

    def test_to_end_with_the_line_in_one_log(self):
        a = self.log(self.g(), end=None)                   # a build before 0006
        b = self.log(self.g(differ_from=6), end=4)
        rc, out = self.run_to_end(a, b)
        self.assertEqual(rc, 0, out)
        self.assertIn("match end: frame 4 (only B has the line)", out)

    def test_to_end_without_the_line(self):
        a = self.log(self.g(), end=None)
        b = self.log(self.g(differ_from=6), end=None)
        rc, out = self.run_to_end(a, b)
        self.assertEqual(rc, 1, out)
        self.assertIn("no E ... match_end line in either log (builds before 0006): every frame compared", out)

    def test_to_end_cuts_pauses_and_memory(self):
        # the world stops at 6 in both, and the memory (F) differs after the end only
        a = self.log(self.g(), end=4)
        frames_b = [(f, w, "u%d" % f if f > 4 else t, d, h) for f, w, t, d, h in self.frames]
        text = with_gameplay(make_log(frames_b, [], end=(9, 5)), self.g())
        text += "E 1 4 match_end game_set timer=3600 fighters=2 last_world_frame=4\n"
        b = self.t.write("b.log", text)
        out = io.StringIO()
        rc = cc.compare_logs(a, b, out=out, memory=True, to_end=True)
        self.assertEqual(rc, 0, out.getvalue())
        self.assertIn("IDENTICAL: every frame both logs have matches", out.getvalue())
        rc = cc.compare_logs(a, b, out=io.StringIO(), memory=True)
        self.assertEqual(rc, 1)

    def test_main_to_end_option(self):
        a = self.log(self.g(), end=4)
        b = self.log(self.g(differ_from=6), end=4)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cc.main([a, b]), 1)
            self.assertEqual(cc.main([a, b, "--to-end"]), 0)

    def test_bad_h_line(self):
        a = self.log(self.g(), end=4, extra="H 1 8 0 6\n")
        with self.assertRaises(ValueError):
            cc.parse_log(a)

    # 0165: a transformation's steps (TF) and the polls waited for (TW)
    TF = ("TF 1 3 0 state 6 3 30 61\nTF 1 3 0 sub -1 0 30 61\nTF 1 4 0 sub 0 1 30 61\nTF 1 7 0 state 3 6 30 61\n"
          "TF 1 8 2 rebirth 0 3 58 15\n")

    def test_parse_transforms(self):
        a = self.log(self.g(), extra=self.TF + "TW 1 5 0 0 7 41 40.5 1\nTW 1 6 0 0 9 1 0.0 1\nTW 1 8 2 1 3 2000 20.0 0\n")
        s = cc.parse_log(a)[1]
        self.assertEqual(s.tf[0], (3, 0, "state", 6, 3, 30, 61))
        self.assertEqual(s.tf[-1], (8, 2, "rebirth", 0, 3, 58, 15))
        self.assertEqual(s.tw[0], (5, 0, 0, 7, 41, 40.5, 1))
        rc, out = run_logs(a, a)
        self.assertEqual(rc, 0, out)
        self.assertIn("fighters re-made (0165, A): player 0 from 3 (kind 30 -> 61); player 0 done at 7; player 2 rebirth state 3 at 8; "
                      "polls waited for 2 (60.5 ms in all); LATE (the wait ran out): player 2 rebirth state 3 at 8", out)
        self.assertIn("re-make steps (0165): same frames in both (5 steps)", out)

    def test_transform_frames_different(self):
        a = self.log(self.g(), extra=self.TF)
        b = self.log(self.g(), extra=self.TF.replace("TF 1 7 0 state 3 6", "TF 1 9 0 state 3 6"))
        rc, out = run_logs(a, b)
        self.assertEqual(rc, 0, out)                       # the checksums decide; the steps are reported
        self.assertIn("re-make steps (0165): DIFFERENT from step 4: A player 0 state 3 -> 6 at frame 7, B player 0 state 3 -> 6 at frame 9", out)
        _rc, out = run_logs(a, self.log(self.g()))
        self.assertIn("fighters re-made (0165, B): none; polls waited for 0 (0.0 ms in all)", out)
        self.assertNotIn("re-make steps (0165)", out)

    def test_bad_tf_line(self):
        a = self.log(self.g(), extra="TF 1 3 0 state 6\n")
        with self.assertRaises(ValueError):
            cc.parse_log(a)


if __name__ == "__main__":
    unittest.main()
