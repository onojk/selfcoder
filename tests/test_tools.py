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


ASKS = """# Notes
- round 1: added rain; next round should watch rain by hand, or deepen sun
- round 2: deepened sun; next round should watch rain by hand for pace
- round 3: revised UNDERSTANDING.md; next round should watch the ending by hand, or revise UNDERSTANDING.md
- round 4: show.py lists rain; next round should try rain by hand, or revise UNDERSTANDING.md again
- round 5: revising UNDERSTANDING.md on rain; next round should rest
"""


class Asks(unittest.TestCase):
    def rows(self):
        return history.rounds(ASKS, THINGS)

    def test_phrases_stem_and_skip_fillers(self):
        p = history.phrases("let show.py revised UNDERSTANDING.md by hand")
        self.assertIn("by hand", p)
        self.assertIn("revis understand", p)
        self.assertNotIn("let show", p)
        self.assertFalse(any(w.isdigit() for q in history.phrases("try IDEAS #1 now") for w in q.split()))

    def test_repeated_ask_never_done_is_flagged(self):
        found = {p: (ns, done) for p, ns, done in history.asks(self.rows())}
        self.assertEqual(found["by hand"], ([1, 2, 3, 4], []))

    def test_an_ask_a_round_did_is_not_never_done(self):
        found = {p: (ns, done) for p, ns, done in history.asks(self.rows(), min_rounds=2)}
        self.assertEqual(found["revis understand"], ([3, 4], [3, 5]))  # "revised" and "revising" count as doing it

    def test_quoting_an_ask_is_not_doing_it(self):
        rows = self.rows() + [(5, 'found "by hand" never done', "rest", [])]
        found = {p: done for p, _, done in history.asks(rows)}
        self.assertEqual(found["by hand"], [])

    def test_asks_once_or_twice_are_not_repeats(self):
        self.assertNotIn("deepen sun", [p for p, _, _ in history.asks(self.rows())])

    def test_word_pairs_of_one_ask_show_once(self):
        names = [p for p, _, _ in history.asks(self.rows())]
        self.assertIn("by hand", names)
        self.assertNotIn("rain by", names)  # asked in rounds 1, 2, 4: all covered by "by hand"

    def test_report_only_undone(self):
        out = history.report_asks(self.rows(), only_undone=True)
        self.assertIn('"by hand"', out)
        self.assertIn("never done", out)
        self.assertEqual(history.report_asks(history.rounds(NOTES, THINGS), only_undone=True), "")

    def test_undone_view_shows_a_shared_deferral_once(self):
        rows = self.rows()
        rows += [(n, "rested", "watch rain by hand for timing", []) for n in (6, 7, 8)]
        self.assertIn("for timing", [p for p, _, done in history.asks(rows) if not done])
        out = history.report_asks(rows, only_undone=True)
        entries = [l for l in out.splitlines() if l.startswith('  "')]
        self.assertEqual(len(entries), 1)  # "for timing" was only ever asked alongside "by hand"
        self.assertIn('"by hand"', entries[0])

    def test_real_notes_name_the_hand_ask(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            history.main(["--asks"])
        self.assertIn('"by hand"', buf.getvalue())


if __name__ == "__main__":
    unittest.main()
