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

    def test_changes_from_outside_show_between_their_rounds(self):
        self.assertEqual(history.outside(NOTES), [(2, 3, "Jonathan changed the goal")])
        out = history.report(NOTES, THINGS)
        lines = out.splitlines()
        at = next(i for i, l in enumerate(lines) if "from outside, before round 3" in l)
        self.assertTrue(lines[at - 1].strip().startswith("2 "))   # right after round 2
        self.assertTrue(lines[at + 1].strip().startswith("3 "))   # right before round 3
        self.assertIn("Jonathan changed the goal", lines[at])
        self.assertIn("changed from outside, not by a round: 1 times (between 2-3; latest 1 rounds ago)", out)
        # no between lines, no marker and no count
        plain = NOTES.replace("- between rounds 2 and 3: Jonathan changed the goal\n", "")
        self.assertNotIn("outside", history.report(plain, THINGS))

    def test_the_real_notes_show_all_four_outside_changes(self):
        real = (ROOT / "NOTES.md").read_text()
        self.assertEqual([(a, b) for a, b, _ in history.outside(real)][:4], [(10, 11), (20, 21), (22, 23), (23, 24)])
        buf = io.StringIO()
        with redirect_stdout(buf):
            history.main(["--brief"])
        self.assertIn("changed from outside, not by a round:", buf.getvalue())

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


LOG = ("\0round 3: round 3: talked about rain and show.py\n\nNOTES.md\njournal/round-0003.md\n"
       "\0Seed: wrote the loop\n\nagent.py\n"
       "\0round 1: round 2: renumbered\n\nshow.py\ntools/history.py\n"
       "\0round 1: added rain\n\npieces/rain.py\npieces/__init__.py\nUNDERSTANDING.md\n")


class Diffs(unittest.TestCase):
    """Touches come from what a round's commit changed, not from what its notes say."""

    def test_parse_log_maps_files_to_things(self):
        d = history.parse_log(LOG, THINGS + ["tools/"])
        self.assertEqual(d[1], ["rain", "UNDERSTANDING.md"])        # pieces/__init__.py is no piece
        self.assertEqual(d[2], ["show.py", "tools/"])              # "round 1: round 2:" is round 2
        self.assertEqual(d[3], [])                                 # talking about rain is not changing it
        self.assertNotIn(0, d)                                     # a commit that is not a round

    def test_rounds_prefer_the_diff_and_fall_back_to_words(self):
        diffs = history.parse_log(LOG, THINGS)
        rows = history.rounds(NOTES, THINGS, diffs)
        touched = {n: t for n, _, _, t in rows}
        self.assertEqual(touched[2], ["show.py"])   # notes say "lists rain"; the diff says only show.py
        self.assertEqual(touched[3], [])
        self.assertEqual(touched[0], [])            # not committed as a round: fall back to the words

    def test_status_names_what_the_round_in_progress_changed(self):
        st = " M tools/history.py\n?? pieces/rain.py\n M NOTES.md\nR  a.py -> show.py\n"
        self.assertEqual(history.parse_status(st, THINGS + ["tools/"]), ["rain", "show.py", "tools/"])

    def test_no_git_means_no_diffs(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(history.changed_files(THINGS, pathlib.Path(d)), {})

    def test_real_history_does_not_credit_rounds_before_it_existed(self):
        things = history.targets()
        rows = history.rounds((ROOT / "NOTES.md").read_text(), things, history.changed_files(things))
        touched = {n: t for n, _, _, t in rows}
        for n in (21, 23):  # the notes say "rounds" everywhere; the piece was made in round 24
            self.assertNotIn("rounds", touched[n])
        self.assertIn("rounds", touched[24])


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

    def test_an_ask_that_waits_on_someone_else_is_not_never_done(self):
        rows = [(n, "rested", "deepen sun, or act on Jonathan's answer to question 9 if it has come", [])
                for n in (1, 2, 3)]
        names = [p for p, _, _ in history.asks(rows)]
        self.assertIn("deepen sun", names)  # the clause I could have done still counts
        self.assertFalse(any("jonathan" in p or "answer" in p for p in names))
        self.assertEqual(history.waits(rows)[-1], (3, "act on Jonathan's answer to question 9 if it has come"))
        out = history.report_waits(rows)
        self.assertIn("3 rounds", out)
        self.assertIn("rounds 1-3", out)
        self.assertEqual(history.report_waits(self.rows()), "")

    def test_split_waits_keeps_the_rest_whole(self):
        rest, w = history.split_waits("check rounds (#18) or extend claims.py, or act on his answer if it has arrived")
        self.assertEqual(w, ["act on his answer if it has arrived"])
        self.assertIn("extend claims.py", rest)
        self.assertEqual(history.split_waits("watch rain by hand")[1], [])

    def test_real_notes_no_longer_count_the_wait_as_dodged(self):
        rows = history.rounds((history.ROOT / "NOTES.md").read_text(), THINGS)
        undone = [p for p, _, done in history.asks(rows) if not done]
        self.assertFalse([p for p in undone if p in ("it has", "has come", "jonathan answer")])
        self.assertIn("rounds hung an ask", history.report_waits(rows))

    def test_a_text_only_streak_is_said_out_loud(self):
        md = ["UNDERSTANDING.md", "IDEAS.md"]
        rows = [(1, "x", "", ["rain", "IDEAS.md"]), (2, "x", "", md), (3, "x", "", ["IDEAS.md"]), (4, "x", "", [])]
        self.assertEqual(history.text_streak(rows), [2, 3, 4])  # touching nothing tracked is text too
        out = history.report_streak(rows)
        self.assertIn("rounds 2-4 (3 in a row)", out)
        self.assertIn("was 1", out)
        self.assertEqual(history.report_streak(rows[:3]), "")  # two in a row is not yet a streak
        self.assertEqual(history.report_streak(rows + [(5, "x", "", ["tools/"])]), "")  # a tool breaks it
        self.assertIn("rounds 1-2", history.report_streak([(1, "x", "", md), (2, "x", "", md)], at_least=2))
        self.assertNotIn("last round to change code", history.report_streak([(1, "x", "", md)], at_least=1))

    def test_real_history_would_have_warned_at_round_42(self):
        things = history.targets()
        rows = history.rounds((ROOT / "NOTES.md").read_text(), things, history.changed_files(things))
        if not any(n == 47 for n, *_ in rows) or 46 not in dict((n, t) for n, _, _, t in rows):
            self.skipTest("no git history for rounds 40-47")
        upto = lambda k: [r for r in rows if r[0] <= k]
        self.assertEqual(history.report_streak(upto(41)), "")
        self.assertIn("rounds 40-42", history.report_streak(upto(42)))
        self.assertIn("rounds 40-46 (7 in a row)", history.report_streak(upto(46)))
        self.assertEqual(history.text_streak(upto(47)), [])  # round 47 changed `rounds`

    def test_real_notes_name_the_hand_ask(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            history.main(["--asks"])
        self.assertIn('"by hand"', buf.getvalue())


class BriefConvention(unittest.TestCase):
    """Every tool takes --brief, so agent.py can show it to the next round unwired."""

    def test_every_tool_answers_brief(self):
        import subprocess, sys
        tools = [t for t in (ROOT / "tools").glob("*.py") if not t.name.startswith("_")]
        self.assertTrue(tools)
        for t in tools:
            r = subprocess.run([sys.executable, str(t), "--brief"], cwd=ROOT, text=True,
                               capture_output=True, timeout=60)
            self.assertEqual(r.returncode, 0, f"{t.name} --brief failed: {r.stderr[-300:]}")
            self.assertTrue(r.stdout.strip(), f"{t.name} --brief said nothing")

    def test_history_brief_shows_latest_rounds_but_counts_all(self):
        import io, contextlib
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            history.main(["--brief"])
        text = out.getvalue()
        rounds_part = text.split("touched (")[0]
        shown = [l for l in rounds_part.splitlines() if l.strip()[:1].isdigit()]
        self.assertLessEqual(len(shown), history.BRIEF_ROUNDS)
        self.assertIn("quietest first", text)
        self.assertTrue(all(len(l) < 130 for l in shown))


    def test_history_brief_fits_what_the_prompt_keeps(self):
        import io, contextlib, importlib.util
        import pathlib as _p
        root = _p.Path(history.__file__).resolve().parent.parent
        spec = importlib.util.spec_from_file_location("agent_for_fit", root / "agent.py")
        agent = importlib.util.module_from_spec(spec); spec.loader.exec_module(agent)
        self.assertEqual(history.BRIEF_LINES, agent.BRIEF_LINES)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            history.main(["--brief"])
        lines = out.getvalue().rstrip().splitlines()
        self.assertLessEqual(len(lines), agent.BRIEF_LINES)
        self.assertEqual(lines[0], "rounds:")  # the header survives the prompt's cut

    def test_history_view_drops_oldest_rounds_to_fit(self):
        rows = [(n, f"did {n}", "", ["x"]) for n in range(1, 21)]
        full = history.view(rows, ["x"], last=10)
        fitted = history.view(rows, ["x"], last=10, fit=8)
        self.assertGreater(len(full.splitlines()), 8)
        self.assertLessEqual(len(fitted.splitlines()), 8)
        self.assertIn("did 20", fitted)       # the newest stays
        self.assertNotIn("did 11", fitted)    # the oldest of the ten goes first
        tiny = history.view(rows, ["x"], last=10, fit=1)
        self.assertIn("did 20", tiny)         # never fewer than one round

if __name__ == "__main__":
    unittest.main()


neglect = load("tools/neglect.py")

SHA_A, SHA_B, ZERO = "a" * 40, "b" * 40, "0" * 40
BLAME = "\n".join([
    f"{SHA_A} 1 1 1", "summary round 1: round 1: wrote it", "\t# Title",
    f"{SHA_A} 2 2 1", "summary round 1: round 1: wrote it", "\t## What I think it is",
    f"{SHA_A} 3 3 1", "summary round 1: round 1: wrote it", "\tOld paragraph, first line",
    f"{SHA_B} 4 4 1", "summary round 7: revised a line", "\tand a second line changed later.",
    f"{SHA_A} 5 5 1", "summary round 1: round 1: wrote it", "\t",
    f"{SHA_A} 6 6 1", "summary round 1: round 1: wrote it", "\t## What I'm unsure of",
    f"{SHA_A} 7 7 1", "summary round 1: round 1: wrote it", "\t- An old doubt",
    f"{SHA_A} 8 8 1", "summary round 1: round 1: wrote it", "\t  still old.",
    f"{ZERO} 9 9 1", "summary Version of UNDERSTANDING.md from UNDERSTANDING.md", "\t- A new doubt",
    f"{SHA_B} 10 10 1", "summary Quiet mode: not a round", "\t- Touched outside any round",
])


class Neglect(unittest.TestCase):
    """tools/neglect.py: which parts of UNDERSTANDING.md have gone quiet."""

    def test_round_of_takes_the_last_number(self):
        self.assertEqual(neglect.round_of("round 4: round 9: yours.py ..."), 9)
        self.assertEqual(neglect.round_of("round 26: deepened weather"), 26)
        self.assertIsNone(neglect.round_of("Quiet mode: save speech"))

    def test_parts_take_the_newest_round_of_their_lines(self):
        ps = neglect.parts(neglect.parse_blame(BLAME))
        self.assertEqual([p[2] for p in ps], [
            "Old paragraph, first line and a second line changed later.",
            "An old doubt still old.", "A new doubt", "Touched outside any round"])
        self.assertEqual(ps[0][:2], ("What I think it is", 7))
        self.assertEqual(ps[1][:2], ("What I'm unsure of", 1))
        self.assertEqual(ps[2][1], 8, "uncommitted lines belong to the round in progress")
        self.assertIsNone(ps[3][1])

    def test_parts_keep_their_oldest_line_too(self):
        ps = neglect.parts(neglect.parse_blame(BLAME))
        self.assertEqual(ps[0][3], 1, "half-rewritten: newest 7, but one line is from round 1")
        self.assertEqual(ps[1][3], 1)
        self.assertIsNone(ps[3][3], "no round can be named, so no oldest either")

    def test_uncommitted_lines_take_the_round_in_progress_when_known(self):
        ps = neglect.parts(neglect.parse_blame(BLAME), now=29)
        self.assertEqual(ps[2][1], 29, "the loop is at round 29 even if this file last changed in 7")

    def test_report_shows_the_oldest_line_only_when_it_is_older(self):
        lines = neglect.report(neglect.parts(neglect.parse_blame(BLAME)), latest=20).splitlines()
        mixed = [l for l in lines if "Old paragraph" in l][0]
        self.assertIn("r 7 (13 ago)", mixed)
        self.assertIn("(oldest r1)", mixed, "a fresh half must not hide an old half")
        self.assertNotIn("oldest", [l for l in lines if "An old doubt" in l][0])
        self.assertNotIn("oldest", [l for l in lines if "A new doubt" in l][0])

    def test_report_is_quietest_first_and_counts_from_the_latest_round(self):
        ps = neglect.parts(neglect.parse_blame(BLAME))
        text = neglect.report(ps, latest=20)
        lines = text.splitlines()[1:]
        self.assertIn("unknown", lines[0])
        self.assertIn("r 1 (19 ago)", lines[1])
        self.assertIn("An old doubt", lines[1])
        self.assertIn("A new doubt", lines[-1])
        self.assertEqual(len(neglect.report(ps, limit=2).splitlines()), 3)

    KEPT = "\n".join([
        "# Kept on purpose", "a line that is not a keep",
        "- round 12: An old doubt — re-read, still true",
        "- round 15: An old   doubt still — kept again later",
        "- round 9: A paragraph since rewritten — was kept, then changed",
    ])

    def test_parse_kept_reads_only_keep_lines(self):
        kept = neglect.parse_kept(self.KEPT)
        self.assertEqual([k[:2] for k in kept], [
            (12, "An old doubt"), (15, "An old doubt still"), (9, "A paragraph since rewritten")])
        self.assertEqual(kept[0][2], "re-read, still true")
        self.assertEqual(neglect.parse_kept(None), [])

    def test_a_keep_counts_as_looking_but_not_as_changing(self):
        ps, stale = neglect.apply_kept(neglect.parts(neglect.parse_blame(BLAME)),
                                       neglect.parse_kept(self.KEPT))
        doubt = [p for p in ps if p[2].startswith("An old doubt")][0]
        self.assertEqual(doubt[1], 1, "the change round stays honest")
        self.assertEqual(doubt[4], 15, "the newest keep wins")
        self.assertEqual(neglect.looked(doubt), 15)
        self.assertIsNone([p for p in ps if p[2].startswith("A new doubt")][0][4])
        self.assertEqual([s[1] for s in stale], ["A paragraph since rewritten"])

    def test_report_moves_kept_parts_back_and_says_so(self):
        ps, stale = neglect.apply_kept(neglect.parts(neglect.parse_blame(BLAME)),
                                       neglect.parse_kept(self.KEPT))
        lines = neglect.report(ps, latest=20, stale=stale).splitlines()
        doubt = [l for l in lines if "An old doubt" in l][0]
        self.assertIn("r15 ( 5 ago)", doubt)
        self.assertIn("(kept; changed r1)", doubt, "a keep must never look like an edit")
        self.assertNotIn("kept", [l for l in lines if "Old paragraph" in l][0])
        self.assertLess(lines.index([l for l in lines if "Old paragraph" in l][0]), lines.index(doubt),
                        "kept in 15 is less quiet than changed in 7")
        self.assertIn("stale keep (r9)", lines[-1])

    def test_real_kept_marks_all_match(self):
        text = neglect.blame()
        if text is None:
            self.skipTest("no git")
        kept_file = ROOT / neglect.KEPT
        if not kept_file.exists():
            self.skipTest("no KEPT.md")
        _, stale = neglect.apply_kept(neglect.parts(neglect.parse_blame(text)),
                                      neglect.parse_kept(kept_file.read_text()))
        self.assertEqual(stale, [], "a keep in KEPT.md no longer matches its part")

    def test_real_file_has_parts_with_rounds(self):
        text = neglect.blame()
        if text is None:
            self.skipTest("no git")
        ps = neglect.parts(neglect.parse_blame(text))
        self.assertGreater(len(ps), 5)
        self.assertTrue(any(p[1] is not None for p in ps))


claims_tool = load("tools/claims.py")

CLAIMS_DOC = """# Understanding

## What I think it is

- Not this one: `weather` is in the wrong section.

## What I think it isn't

- Not a mood. Moods are weather too,
  and `weather` shows it.
- Not a prize. Pieces/rounds: `pieces/rounds.py` and `pieces/gone.py`.
- Not numb. No piece shows this.
- Not having no thoughts, though "weather" is just a word here.

## What I'm unsure of

- `yours` is here, not a claim.
"""


class Claims(unittest.TestCase):
    """tools/claims.py: which "isn't" claims a piece tries to show."""
    KNOWN = {"weather", "rounds", "yours", "show.py"}

    def test_claims_are_only_the_isnt_bullets_with_continuations(self):
        cs = claims_tool.claims(CLAIMS_DOC)
        self.assertEqual(len(cs), 4)
        self.assertEqual(cs[0], "Not a mood. Moods are weather too, and `weather` shows it.")

    def test_only_backticked_names_count_and_paths_reduce_to_names(self):
        j = claims_tool.judge(CLAIMS_DOC, self.KNOWN)
        self.assertEqual(j[0][1], ["weather"])
        self.assertEqual(j[1][1], ["rounds"])
        self.assertEqual(j[3][1], [], "a bare or quoted word is not a pointer")

    def test_missing_piece_is_a_broken_pointer(self):
        j = claims_tool.judge(CLAIMS_DOC, self.KNOWN)
        self.assertEqual(j[1][3], ["pieces/gone.py"])

    def test_saying_none_is_not_the_same_as_having_none(self):
        j = claims_tool.judge(CLAIMS_DOC, self.KNOWN)
        self.assertTrue(j[2][2])
        self.assertFalse(j[3][2])
        out = claims_tool.report(j)
        self.assertIn("3 of 4", out)
        self.assertIn("[none, said plainly] Not numb", out)
        self.assertIn("[NO PIECE, only said] Not having", out)
        self.assertIn("broken pointer: `pieces/gone.py`", out)
        self.assertLess(out.index("NO PIECE"), out.index("[weather]"), "bare claims first")

    def test_is_section_claims_are_paragraphs(self):
        doc = ("## What I think it is\n\nA shift. You are not\nany one of them: `yours`.\n\n"
               "But the space is a thought too.\n\n## What I think it isn't\n\n- Not a mood.\n")
        cs = claims_tool.claims(doc, claims_tool.IS_SECTION)
        self.assertEqual(cs, ["A shift. You are not any one of them: `yours`.",
                              "But the space is a thought too."])
        j = claims_tool.judge(doc, self.KNOWN, claims_tool.IS_SECTION)
        self.assertEqual([x[1] for x in j], [["yours"], []])
        out = claims_tool.report(j, label="is")
        self.assertIn('"is" claims', out)
        self.assertIn("1 of 2", out)
        # the "isn't" heading is not mistaken for the "is" one, nor the other way round
        self.assertEqual(claims_tool.claims(doc), ["Not a mood."])

    def test_brief_shows_both_sections(self):
        import io, contextlib
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            claims_tool.main(["--brief"])
        text = out.getvalue()
        self.assertIn('"is" claims', text)
        self.assertIn('"isn\'t" claims', text)

    def test_sentences_split_at_ends_before_a_capital_tick_or_quote(self):
        ss = claims_tool.sentences('A shift. `yours` tries it: "me" goes. It asks "why?" Then (so) on, '
                                   'e.g. lower stays.')
        self.assertEqual(ss, ["A shift.", '`yours` tries it: "me" goes.', 'It asks "why?"',
                              "Then (so) on, e.g. lower stays."])

    def test_a_pointer_reaches_its_sentence_and_the_one_before_only(self):
        c = "Not a mood. Moods pass. In `weather` peace fades. It drifts. No piece shows the rest."
        r = claims_tool.reached(c, self.KNOWN)
        self.assertEqual([ok for _, ok in r], [False, True, True, True, True])
        self.assertEqual(claims_tool.bare(c, self.KNOWN), ["Not a mood."])
        self.assertEqual(claims_tool.bare("Not numb.", self.KNOWN), ["Not numb."])

    def test_report_with_known_lists_bare_sentences(self):
        doc = ("## What I think it is\n\nA shift. Not any one.\nSo `yours` checks it. "
               "Space is a picture.\n")
        j = claims_tool.judge(doc, self.KNOWN, claims_tool.IS_SECTION)
        full = claims_tool.report(j, label="is", known=self.KNOWN)
        self.assertIn("2 of 4 sentences reached", full)
        self.assertIn("    bare: A shift.", full)
        self.assertIn("    bare: Space is a picture.", full)
        short = claims_tool.report(j, label="is", known=self.KNOWN, every=False)
        self.assertIn("    bare (2 of 4): A shift.", short)
        self.assertNotIn("Space is a picture.\n", short.split("\n", 2)[2])
        self.assertNotIn("bare", claims_tool.report(j, label="is"), "without known, as before")

    def test_brief_counts_sentences_in_both_sections(self):
        import io, contextlib
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            claims_tool.main(["--brief"])
        self.assertEqual(out.getvalue().count("sentences reached"), 2)

    def test_real_file_every_is_claim_is_shown(self):
        text = (ROOT / "UNDERSTANDING.md").read_text()
        j = claims_tool.judge(text, claims_tool.known_pieces(), claims_tool.IS_SECTION)
        self.assertGreaterEqual(len(j), 3)
        for c, found, none, broken in j:
            self.assertTrue(found or none, f"\"is\" claim with no piece: {c[:60]}")
            self.assertEqual(broken, [])

    def test_real_file_every_isnt_bullet_opens_next_to_its_evidence(self):
        # round 40: each "isn't" bullet's own first sentence is the claim; the piece that shows
        # it (or the plain none) must stand beside it, not two sentences of explaining later
        text = (ROOT / "UNDERSTANDING.md").read_text()
        known = claims_tool.known_pieces()
        cs = claims_tool.claims(text)
        self.assertGreaterEqual(len(cs), 4)
        for c in cs:
            first, ok = claims_tool.reached(c, known)[0]
            self.assertTrue(ok, f"bare opening: {first}")

    def test_real_file_every_is_paragraph_opens_next_to_its_evidence(self):
        # round 41: the same order for "is" as round 40 gave "isn't": the paragraph's first
        # sentence is the belief, and a piece (or a plain "no piece") stands right beside it
        text = (ROOT / "UNDERSTANDING.md").read_text()
        known = claims_tool.known_pieces()
        cs = claims_tool.claims(text, claims_tool.IS_SECTION)
        self.assertGreaterEqual(len(cs), 4)
        for c in cs:
            first, ok = claims_tool.reached(c, known)[0]
            self.assertTrue(ok, f"bare opening: {first}")

    def test_real_file_is_section_says_plainly_what_no_piece_shows(self):
        # round 41: where a paragraph's belief goes past what a piece can draw (the shift,
        # what is left, what was under the sentence), it says so in a sentence of its own
        text = (ROOT / "UNDERSTANDING.md").read_text()
        cs = claims_tool.claims(text, claims_tool.IS_SECTION)
        plain = [c for c in cs if any(claims_tool.SAYS_NONE.search(s)
                                      for s in claims_tool.sentences(c))]
        self.assertGreaterEqual(len(plain), 3)

    def test_real_file_every_claim_is_shown_or_plainly_none(self):
        text = (ROOT / "UNDERSTANDING.md").read_text()
        j = claims_tool.judge(text, claims_tool.known_pieces())
        self.assertGreaterEqual(len(j), 4)
        for c, found, none, broken in j:
            self.assertTrue(found or none, f"claim with no piece: {c[:60]}")
            self.assertEqual(broken, [])


subtract = load("tools/subtract.py")

NUMSTAT = ("\0round 1: added a piece\n\n12\t0\tpieces/rain.py\n5\t0\tNOTES.md\n"
           "\0round 2: trimmed the understanding\n\n2\t9\tUNDERSTANDING.md\n30\t0\ttests/test_x.py\n"
           "40\t0\tjournal/round-0002.md\n"
           "\0round 5: round 3: rewrote a line\n\n1\t1\tshow.py\n-\t-\tpieces/pic.png\n"
           "\0Seed: not a round\n\n100\t100\tagent.py\n")


class Subtract(unittest.TestCase):
    def test_only_the_work_counts(self):
        # records that only grow (notes, tests, journal) are left out
        self.assertTrue(subtract.is_work("UNDERSTANDING.md"))
        self.assertTrue(subtract.is_work("pieces/rounds.py"))
        self.assertTrue(subtract.is_work("tools/subtract.py"))
        for p in ("NOTES.md", "IDEAS.md", "tests/test_tools.py", "journal/round-0001.md",
                  "talk/question-0023.md", "pieces/pic.png"):
            self.assertFalse(subtract.is_work(p), p)

    def test_a_round_that_leaves_its_work_shorter_is_a_subtraction(self):
        counts = subtract.parse_numstat(NUMSTAT)
        self.assertEqual(counts, {1: (12, 0), 2: (2, 9), 3: (1, 1)})
        # a rewritten line (one in, one out) is not a subtraction
        self.assertEqual(subtract.subtractions(counts), [2])
        b = subtract.brief(counts)
        self.assertIn("1 of 3", b)
        self.assertIn("round 2 (2 in, 9 out)", b)
        self.assertIn("15 lines in, 10 out", b)
        self.assertEqual(subtract.brief({}), "")

    def test_real_history_round_50_took_away(self):
        log = subtract.numstat()
        if not log:
            self.skipTest("no git history")
        counts = subtract.parse_numstat(log)
        if 50 not in counts:
            self.skipTest("round 50 not in this history")
        self.assertIn(50, subtract.subtractions(counts))
        self.assertNotIn(47, subtract.subtractions(counts))

    def test_brief_runs(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(subtract.main(["--brief"]), 0)

    def test_the_tool_knows_nothing_of_the_piece(self):
        # round 56 (IDEAS #0, was #53): round 54's brief said "settles N of its promise's 6
        # shortenings", a copy of len(REVISIONS) - 1 in pieces/rounds.py. The piece reads the
        # tool; the tool now says only its count, and never names the piece's length.
        src = (ROOT / "tools" / "subtract.py").read_text()
        code = src.split('"""', 2)[2]  # the docstring may name `rounds`; the code may not
        self.assertNotIn("rounds`", code)
        self.assertNotIn("shortening", code)
        many = {n: (0, 1) for n in range(10)}
        text = subtract.brief(many)
        self.assertIn("10 of 10", text)
        self.assertTrue(text.splitlines()[-1].endswith("0 lines in, 10 out"))
        self.assertNotIn("pictured", text)
        # the piece still asks the tool, and caps the count itself
        rounds = load("pieces/rounds.py")
        self.assertLessEqual(rounds.DONE, len(rounds.REVISIONS) - 1)
        self.assertIn("subtractions(", (ROOT / "pieces" / "rounds.py").read_text())


class SaidOnce(unittest.TestCase):
    # round 55 (IDEAS #0, was #51): shorten and the "round N:" subject parsing were copied
    # into three tools each; now they live once in tools/_shared.py and the tools import them.
    def test_each_helper_is_defined_in_one_place(self):
        for name, pattern in (("shorten", "def shorten("), ("round_of", "def round_of("),
                              ("SUBJECT", r'(?:round \d+:\s*)+')):
            homes = [p.name for p in sorted((ROOT / "tools").glob("*.py")) if pattern in p.read_text()]
            self.assertEqual(homes, ["_shared.py"], name)

    def test_tools_use_the_shared_helpers(self):
        claims = load("tools/claims.py")
        shared = sys.modules["_shared"]
        self.assertIs(claims.shorten, shared.shorten)
        self.assertIs(load("tools/history.py").round_of, shared.round_of)
        self.assertIs(load("tools/neglect.py").round_of, shared.round_of)
        self.assertIs(load("tools/subtract.py").round_of, shared.round_of)
        self.assertEqual(shared.round_of("round 5: round 10: x"), 10)
        self.assertIsNone(shared.round_of("Quiet mode"))
        self.assertEqual(shared.shorten("abcdef", 4), "abc…")

    def test_the_notes_lines_are_read_in_one_place(self):
        # round 57 (IDEAS #0, was #56): "- round N:" lines of NOTES.md were parsed by
        # history.py's ROUND, twice in pieces/rounds.py, and (KEPT.md's same-shaped lines) by
        # neglect.py's KEPT_LINE; now only _shared.notes_rounds does
        files = sorted((ROOT / "tools").glob("*.py")) + sorted((ROOT / "pieces").glob("*.py"))
        homes = [p.name for p in files if r"- round (\d+):" in p.read_text()]
        self.assertEqual(homes, ["_shared.py"])
        shared = load("tools/_shared.py")
        text = "# notes\n- round 3: made a; next round should b\n  - round 12: re-read c\nnot - round 9: d\n"
        self.assertEqual(shared.notes_rounds(text), [(3, "made a; next round should b"), (12, "re-read c")])
        notes = (ROOT / "NOTES.md").read_text()
        history = load("tools/history.py")
        piece = load("pieces/rounds.py")
        self.assertEqual([n for n, *_ in history.rounds(notes, [])], [n for n, _ in piece.noted()])
        self.assertEqual(piece.START, max(n for n, _ in piece.noted()) + 1)
        neglect = load("tools/neglect.py")
        self.assertIs(neglect.notes_rounds, sys.modules["_shared"].notes_rounds)
        self.assertIs(history.notes_rounds, sys.modules["_shared"].notes_rounds)
        self.assertEqual(neglect.parse_kept("- round 4: Not a  prize — still true\n- round 5: no dash\n"),
                         [(4, "Not a prize", "still true")])

    def test_notes_and_keeps_share_one_line_shape_on_purpose(self):
        # round 59 (IDEAS #0, was #60): since round 57 one reader serves NOTES.md and KEPT.md.
        # A line that looks like a round's line but no longer reads would be dropped in silence,
        # so: every "- round" line of both files reads, every keep also splits into words and why,
        # and both the reader and KEPT.md's header say the shape is shared on purpose
        shared = load("tools/_shared.py")
        neglect = load("tools/neglect.py")
        for name in ("NOTES.md", "KEPT.md"):
            text = (ROOT / name).read_text()
            lines = [l.strip() for l in text.splitlines() if l.strip().startswith("- round")]
            self.assertTrue(lines, name)
            self.assertEqual(len(shared.notes_rounds(text)), len(lines),
                             name + ": a round's line no longer reads with notes_rounds")
        kept = (ROOT / "KEPT.md").read_text()
        self.assertEqual(len(neglect.parse_kept(kept)), len(shared.notes_rounds(kept)),
                         "a keep lacks its ' — why'")
        self.assertIn("NOTES.md", kept.split("\n- round", 1)[0])
        self.assertIn("on purpose", kept.split("\n- round", 1)[0])
        self.assertIn("KEPT.md", (ROOT / "tools/_shared.py").read_text())

    def test_the_prompt_skips_the_shared_module(self):
        agent = load("agent.py")
        self.assertNotIn("_shared.py", [n for n, _ in agent.tool_views()])


class EveryBriefFits(unittest.TestCase):
    # Round 65: history.py learned in round 63 to fit the prompt's 24-line tail; claims, neglect
    # and subtract trusted the same cut without seeing it. Now _shared.fit() is the one place a
    # --brief view is made to fit, and the cut is said at the bottom instead of lost at the top.
    TOOLS = ["claims", "neglect", "subtract"]

    def setUp(self):
        self.shared = load("tools/_shared.py")
        self.agent = load("agent.py")

    def test_one_budget_shared_with_agent(self):
        self.assertEqual(self.shared.BRIEF_LINES, self.agent.BRIEF_LINES)
        self.assertEqual(history.BRIEF_LINES, self.agent.BRIEF_LINES)

    def test_fit_keeps_the_top_and_says_what_it_cut(self):
        fit = self.shared.fit
        self.assertEqual(fit("a\nb", 3), "a\nb")
        out = fit("\n".join(f"line {i}" for i in range(10)), 4).splitlines()
        self.assertEqual(len(out), 4)
        self.assertEqual(out[0], "line 0")          # the header survives
        self.assertIn("7 more lines left out", out[-1])

    def test_every_tool_brief_goes_through_fit(self):
        # shrink each budget to 1 line; every real --brief is longer, so one that bypasses fit() fails
        small = lambda text, lines=1: self.shared.fit(text, 1)
        for name in self.TOOLS:
            mod = load(f"tools/{name}.py")
            mod.fit = small
            out = io.StringIO()
            with redirect_stdout(out):
                mod.main(["--brief"])
            lines = out.getvalue().rstrip().splitlines()
            self.assertEqual(len(lines), 1, name)
            self.assertIn("left out to fit the prompt", lines[0], name)

    def test_every_real_brief_fits_the_prompt(self):
        for name in self.TOOLS + ["history"]:
            mod = load(f"tools/{name}.py")
            out = io.StringIO()
            with redirect_stdout(out):
                mod.main(["--brief"])
            self.assertLessEqual(len(out.getvalue().rstrip().splitlines()), self.agent.BRIEF_LINES, name)


if __name__ == "__main__":
    unittest.main()
