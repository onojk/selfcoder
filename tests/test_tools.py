"""Tools in tools/ that help the loop see its own work."""
import importlib.util, io, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(rel):
    path = ROOT / rel
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


history = load("tools/history.py")

NOTES = """# Notes
- round 0: seed; next round should write a piece
- round 1: added pieces/rain.py and UNDERSTANDING.md; next round should try show.py
- round 2: show.py lists rain; next round should deepen rain
- between rounds 2 and 3: Jonathan changed the goal
- round 3: rainy day talk only, nothing named
"""
THINGS = ["rain", "sun", "show.py", "agent.py", "UNDERSTANDING.md"]


class History(unittest.TestCase):
    def test_rounds_split_change_from_next(self):
        rows = history.rounds(NOTES, THINGS)
        self.assertEqual([r[0] for r in rows], [0, 1, 2, 3])  # 'between rounds' line is not a round
        n, changed, nxt, touched = rows[1]
        self.assertEqual(changed, "added pieces/rain.py and UNDERSTANDING.md")
        self.assertEqual(nxt, "show.py")
        self.assertEqual(touched, ["rain", "UNDERSTANDING.md"])  # the ask for next round is not a touch

    def test_piece_names_match_whole_words(self):
        self.assertEqual(history.mentions("rainy day", THINGS), [])
        self.assertEqual(history.mentions("rain.py now", THINGS), ["rain"])

    def test_tally_counts_and_last_round(self):
        counts = history.tally(history.rounds(NOTES, THINGS), THINGS)
        self.assertEqual(counts["rain"], (2, 2))
        self.assertEqual(counts["sun"], (0, None))
        self.assertEqual(counts["agent.py"], (0, None))

    def test_report_puts_the_quiet_first(self):
        out = history.report(NOTES, THINGS)
        quiet = out.split("quietest first:")[1].strip().splitlines()
        self.assertTrue(quiet[0].split()[0] in ("sun", "agent.py"))
        self.assertIn("never", quiet[0])
        self.assertEqual(quiet[-1].split()[0], "rain")  # last touched in round 2, and more often than show.py

    def test_targets_include_real_pieces(self):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "pieces").mkdir()
            (pathlib.Path(d) / "pieces" / "moon.py").write_text("")
            self.assertIn("moon", history.targets(pathlib.Path(d)))
            self.assertIn("agent.py", history.targets(pathlib.Path(d)))

    def test_runs_on_the_real_notes(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            history.main([])
        self.assertIn("weather", buf.getvalue())
        self.assertIn("rounds since", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
