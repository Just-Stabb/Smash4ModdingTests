"""align_frames.py: the console log's frames moved onto the Cemu log's by the battle's own frame counter."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import align_frames as af  # noqa: E402


def write(d, name, lines):
    p = os.path.join(d, name)
    with open(p, "w") as f:
        f.write("\n".join(lines) + "\n")
    return p


class AlignTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.cemu = write(self.d, "cemu.log", [
            "S 0 start", "G 0 10 aaaa rng=1 f0=2", "V 0 10 world speed=1.0000 battle_frames=7 counter20=0",
            "G 0 11 bbbb rng=1 f0=3", "V 0 11 world speed=1.0000 battle_frames=8 counter20=0"])
        self.console = write(self.d, "console.log", [
            "# rb_probe", "G 0 7 aaaa rng=1 f0=2", "V 0 7 world speed=1.0000 battle_frames=7 timer=0",
            "G 0 8 bbbb rng=1 f0=3", "V 0 8 world speed=1.0000 battle_frames=8 timer=0", "G 1 3 cccc rng=1"])

    def test_moves_by_the_counter(self):
        out = os.path.join(self.d, "out.log")
        self.assertEqual(af.main([self.cemu, self.console, out]), 0)
        with open(out) as f:
            lines = f.read().splitlines()
        self.assertIn("G 0 10 aaaa rng=1 f0=2", lines)
        self.assertIn("G 0 11 bbbb rng=1 f0=3", lines)
        self.assertIn("# rb_probe", lines)
        self.assertFalse(any(l.startswith("G 1 ") for l in lines))   # no Cemu session 1: left out

    def test_session_pairing(self):
        moves = af.offsets({3: {7: 10}}, {0: {7: 7}}, {0: 3})
        self.assertEqual(moves, {0: (3, 3)})

    def test_disagreeing_offsets_stop(self):
        with self.assertRaises(ValueError):
            af.offsets({0: {7: 10, 8: 12}}, {0: {7: 7, 8: 8}}, {})

    def test_nothing_in_common(self):
        out = os.path.join(self.d, "out.log")
        empty = write(self.d, "e.log", ["G 0 1 x"])
        self.assertEqual(af.main([empty, self.console, out]), 2)


if __name__ == "__main__":
    unittest.main()
