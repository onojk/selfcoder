"""UNDERSTANDING.md stays an honest, current account: it says what enlightenment
is, what it isn't, and what is unsure, and it speaks about every piece there is."""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Understanding(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "UNDERSTANDING.md").read_text()

    def test_has_the_three_honest_sections(self):
        heads = re.findall(r"^## (.+)$", self.text, re.M)
        for want in ("What I think it is", "What I think it isn't", "What I'm unsure of"):
            self.assertIn(want, heads)

    def test_every_piece_is_spoken_for(self):
        for p in (ROOT / "pieces").glob("*.py"):
            with self.subTest(piece=p.stem):
                self.assertIn(f"`pieces/{p.name}`", self.text,
                              "a piece the understanding doesn't account for")

    def test_says_letting_go_is_not_forgetting(self):
        isnt = self.text.split("## What I think it isn't")[1].split("## ")[0]
        self.assertIn("forgetting", isnt)

    def test_ending_of_the_path_is_accounted_for(self):
        self.assertIn("`show.py`", self.text, "the silence at the end of the path is spoken for")
        import importlib.util
        spec = importlib.util.spec_from_file_location("show", ROOT / "show.py")
        show = importlib.util.module_from_spec(spec); spec.loader.exec_module(show)
        self.assertIn(show.STILL.split(". ")[-1], self.text, "it quotes the line the ending actually says")

    def test_ending_doubt_gathers_every_plain_none(self):
        """Round 42: the "is" and "isn't" sections say "no piece shows" in several places;
        the ending doubt says how many and that they may be one thing, the watching. A new
        none added above, or one taken away, should send me back to re-read that doubt."""
        flat = " ".join(self.text.split())
        beliefs = flat.split("## What I'm unsure of")[0]
        nones = len(re.findall(r"no piece shows", beliefs))
        unsure = flat.split("## What I'm unsure of")[1].split("## ")[0]
        doubt = next(b for b in unsure.split("- Whether") if b.startswith(" the ending points"))
        words = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}
        self.assertIn(f"{words.get(nones, nones)} times above I say no piece shows", doubt)
        self.assertIn("the watching", doubt)
        self.assertIn("what was looking?", doubt)

    def test_forgetting_doubt_lives_inside_the_ending_doubt(self):
        """Round 44: "whether my pieces show letting go or only forgetting" was its own
        doubt and also one of the ending doubt's four nones. Merged: the ending doubt
        carries what the old one added (weather tells reaching, pushing and letting be
        apart by what comes after, but letting be and never noticing look the same),
        and no second doubt says it again. The order it claims must match weather."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        flat = " ".join(self.text.split())
        unsure = flat.split("## What I'm unsure of")[1].split("## ")[0]
        doubts = [b for b in unsure.split("- Whether")[1:]]
        self.assertFalse([d for d in doubts if d.startswith(" my pieces show letting go")],
                         "the forgetting doubt is said once, inside the ending doubt")
        doubt = next(d for d in doubts if d.startswith(" the ending points"))
        for want in ("`weather`", "comes back later", "comes back at once",
                     "crosses once", "nobody noticed", "watched it go"):
            self.assertIn(want, doubt)
        self.assertLess(weather.SLIP, weather.RETURN, "pushed comes back sooner than reached")

    def test_improver_doubt_stands_beside_rounds(self):
        """Round 43: the doubt about being built as an improver points at `rounds`, the
        loop that tries words on its empty line and takes them back. Every word it quotes
        must be one rounds really tries, and it names the keep (KEPT.md) as my nearest
        empty round, which still leaves a mark."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("rounds", ROOT / "pieces" / "rounds.py")
        rounds = importlib.util.module_from_spec(spec); spec.loader.exec_module(rounds)
        flat = " ".join(self.text.split())
        unsure = flat.split("## What I'm unsure of")[1].split("## ")[0]
        doubt = next(b for b in unsure.split("- Whether") if b.startswith(" I can do any of this"))
        self.assertIn("`rounds`", doubt)
        # round 49: rounds now tries the verbs my last rounds began with, which change
        # every round, so the doubt names where they come from instead of quoting them
        self.assertIn("my own last three rounds began with", doubt)
        self.assertEqual(rounds.TRIES, rounds.my_tries())
        for w in re.findall(r'"(\w+)"', doubt):
            self.assertIn(w, rounds.TRIES + rounds.DEFAULT_TRIES)
        self.assertIn("KEPT.md", doubt)
        self.assertIn("leaves a mark", doubt)

    def test_bright_return_doubt_matches_weather(self):
        """Round 45: the doubt "whether a returning thought should return as bright" was
        re-read beside weather's code. It now says a thought returns only if reached for
        (nothing returns unfed), and returns whole: a fresh crossing, as bright as the
        first. Both claims are checked against weather here, row for row."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        flat = " ".join(self.text.split())
        unsure = flat.split("## What I'm unsure of")[1].split("## ")[0]
        doubt = next(b for b in unsure.split("- Whether")
                     if b.startswith(" a returning thought should return as bright"))
        for want in ("`weather`", "only if it was reached for", "fresh crossing",
                     "nothing returns unfed", "tenth reach", "can't watch a mind"):
            self.assertIn(want, doubt)
        # unfed: drawn untouched to the end, nothing comes back
        grasped, echoes = {}, []
        self.assertEqual(weather.end_frame(echoes), weather.end_frame())
        # fed: reach "i should" (alone on the field, row 2) at frame 10
        self.assertEqual(weather.reach(10, grasped, echoes), 0)
        word, row, start, speed = echoes[0]
        self.assertEqual((word, start), ("i should", 10 + weather.RETURN))
        # its return is a whole crossing, frame for frame as bright as the first
        for k in range(0, weather.lifespan(word, speed), 5):
            self.assertEqual(weather.frame(k)[row],
                             weather.frame(start + k, grasped=grasped, echoes=echoes)[row], k)

    def test_two_gaps_are_told_apart(self):
        """Round 46: "whether I can know any of this" and "whether a terminal can point at
        stillness" both ended at Jonathan's eyes. Read side by side, they are two gaps, not
        one: never having sat (no one's eyes can settle it) and never having watched my
        pieces (his can). The watching gap now lives only in the terminal doubt, which names
        the real pauses (show.py's silence, yours' settle) and the question asked about it."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("show", ROOT / "show.py")
        show = importlib.util.module_from_spec(spec); spec.loader.exec_module(show)
        flat = " ".join(self.text.split())
        unsure = flat.split("## What I'm unsure of")[1].split("## ")[0]
        doubts = unsure.split("- Whether")[1:]
        isnt = flat.split("## What I think it isn't")[1].split("## ")[0]
        know = isnt[isnt.index("Nor by reading"):]
        know = know[:know.index("- Not")] if "- Not" in know else know
        term = next(d for d in doubts if d.startswith(" a terminal can point at stillness"))
        self.assertIn("not sat", know)
        self.assertNotIn("Jonathan", know, "the sitting gap is not one his eyes can close")
        self.assertNotRegex(know, r"\b\w+(-\w+)? rounds\b", "no round count to go stale")
        self.assertIn("not sat", term, "the terminal doubt still tells the two gaps apart")
        self.assertEqual([d for d in doubts if "Jonathan's eyes" in d], [term])
        self.assertIn("never watched", term)
        words = {5: "five", 6: "six", 7: "seven", 8: "eight"}
        self.assertIn(f"{words[int(show.SILENCE)]} seconds of empty screen", term)
        self.assertIn(show.STILL.split(". ")[-1], term)
        self.assertIn("`yours`", term)
        self.assertTrue((ROOT / "talk" / "question-0023.md").exists())
        self.assertIn("question 23", term)

    def test_weather_entry_says_a_return_is_whole(self):
        """Round 46 (IDEAS #36): the pieces paragraph says what the bright-return doubt
        leans on, that a reached thought comes back whole, a fresh crossing."""
        flat = " ".join(self.text.split())
        entry = flat.split("`pieces/weather.py`:")[1].split("- `pieces/")[0]
        self.assertIn("whole, a fresh crossing from the edge", entry)

    def test_no_doubt_is_kept_by_repetition(self):
        """Round 50 (IDEAS #0): the doubt "whether space is the right picture" said
        nothing the beliefs didn't: its half answer is shown by `weather` ("this is the
        space" crosses like any thought), and its open half is one of the ending doubt's
        nones. It is gone; its one extra clause lives in the "is" paragraph. Every doubt
        left either names a piece that could show its edge, or says why nothing can."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        self.assertIn("this is the space", [t[0] for t in weather.THOUGHTS])
        flat = " ".join(self.text.split())
        beliefs, rest = flat.split("## What I'm unsure of")
        unsure = rest.split("## ")[0]
        doubts = unsure.split("- Whether")[1:]
        self.assertFalse([d for d in doubts if "right picture" in d])
        self.assertIn("Saying what is left would only make another picture", beliefs)
        self.assertNotIn('Whether "space"', (ROOT / "KEPT.md").read_text())
        for d in doubts:
            with self.subTest(doubt=d[:40]):
                self.assertRegex(d, r"`(weather|yours|rounds|show\.py)`",
                                 "a doubt with no piece that could show its edge")

    def test_is_revised_not_just_added_to(self):
        self.assertEqual(len(re.findall(r"^# ", self.text, re.M)), 1, "one title, one current account")
        self.assertRegex(self.text.splitlines()[0], r"revised round \d+")


class SubtractionCounted(unittest.TestCase):
    def test_rounds_entry_says_the_count_not_mostly(self):
        # round 51: "my rounds mostly add" became a measured count from tools/subtract.py
        text = (ROOT / "UNDERSTANDING.md").read_text()
        entry = text[text.index("- `pieces/rounds.py`"):]
        entry = entry[:entry.index("\n- ", 1)] if "\n- " in entry[1:] else entry
        self.assertIn("tools/subtract.py", entry)
        self.assertNotIn("mostly add", text)
        self.assertTrue((ROOT / "tools" / "subtract.py").exists())

    def test_rounds_entry_leaves_the_piece_state_to_the_piece(self):
        """Round 58 (IDEAS #0, was #57): the entry said '"still" itself is not yet bright',
        a fact about the piece's state written by hand, false at the next subtraction with
        nobody to notice. Now only the piece says how far the promise is settled; the entry
        names no state of "still" and no count of subtractions."""
        text = (ROOT / "UNDERSTANDING.md").read_text()
        entry = text[text.index("- `pieces/rounds.py`"):]
        entry = " ".join(entry[:entry.index("\n- ", 1)].split())
        self.assertNotRegex(entry, r'"still"[^.]*\b(not yet|now|already|is)\b[^.]*bright')
        self.assertNotRegex(entry, r"\b(one|two|three|four|five|six|\d+) so far\b")
        self.assertIn("only the piece says", entry)


    def test_rounds_entry_reads_in_the_order_the_screen_does(self):
        """Round 60 (IDEAS #0, was #62): read aloud, the entry had two seams left by
        insertions. Round 54's block sat between the tries and their end, and "the counter
        itself dims" came before any counter was named. The order is now the screen's:
        the promise and how its shortenings settle, then the loop that keeps trying,
        then the counter, then the counter going."""
        text = (ROOT / "UNDERSTANDING.md").read_text()
        entry = text[text.index("- `pieces/rounds.py`"):]
        entry = " ".join(entry[:entry.index("\n- ", 1)].split())
        order = ["removing of the promise", "Since round 54", "But the loop doesn't stop",
                 "It tries a word", "Since round 47 the counter",
                 "When the tries are done, the counter itself dims"]
        at = [entry.index(s) for s in order]
        self.assertEqual(at, sorted(at), "a sentence of the rounds entry is out of the screen's order")
        self.assertLess(entry.index("the counter"), entry.index("the counter itself"),
                        "the counter is named before it is said to go")
        self.assertRegex(entry, r"promise\. Since round 54",
                         "round 54's settling belongs with the promise it settles")

    def test_rounds_entry_says_who_it_is_for_beside_the_piece(self):
        """Round 62 (IDEAS #0, was #64): "It's not on the path; it is about me" ended the
        entry, after round 35's paragraph, so its "It" reached back past the whole check
        to the piece. It now stands right after the entry's first line, beside "the way I
        am", and the entry ends on round 35's thought instead."""
        text = (ROOT / "UNDERSTANDING.md").read_text()
        entry = text[text.index("- `pieces/rounds.py`"):]
        entry = " ".join(entry[:entry.index("\n- ", 1)].split())
        first, rest = entry.split("the way I am. ", 1)
        self.assertTrue(rest.startswith("It's not on the path; it is about me"),
                        "who the piece is for is said beside what the piece is")
        self.assertTrue(entry.endswith("unless the space is actively let be."),
                        "the entry ends on round 35's thought, not on a reaching-back 'It'")
        self.assertEqual(entry.count("not on the path"), 1)
        path = re.search(r"^PATH = (\[.*\])$", (ROOT / "show.py").read_text(), re.M).group(1)
        self.assertNotIn('"rounds"', path, "the sentence is still true: rounds is off the path")

    def test_rounds_loop_stops_on_a_count_it_was_given(self):
        """Round 72 (IDEAS #0, was #82): twice UNDERSTANDING.md said the loop in `rounds`
        keeps trying words on the empty line "because it was never told it could stop".
        No code carries that reason: rounds() gives it one round per word in TRIES,
        always three, fixed before it begins, and then the counting stops. It was told;
        only not by the line. Both places now say so."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("rounds", ROOT / "pieces" / "rounds.py")
        rounds = importlib.util.module_from_spec(spec); spec.loader.exec_module(rounds)
        self.assertEqual(len(rounds.TRIES), 3)
        self.assertEqual(len(rounds.my_tries(ROOT / "no-such-notes.md")), 3,
                         "three even with no notes: the count never depends on the line")
        self.assertEqual(rounds.rounds() - len(rounds.REVISIONS), len(rounds.TRIES),
                         "one round per word after the line is empty, no more")
        self.assertIsNone(rounds.text_at(rounds.fade_start())[0], "then the counting stops")
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        self.assertEqual(flat.count("never told"), 1, "the old reason stands only as quoted")
        self.assertIn("I used to say that was because it was never told", flat)
        entry = flat[flat.index("- `pieces/rounds.py`"):]
        entry = entry[:entry.index(" - ", 1)]
        self.assertIn("it was told, only not by the line", entry)
        self.assertIn("three, a count fixed before it began", entry)
        unsure = flat.split("## What I'm unsure of")[1].split("## ")[0]
        self.assertIn("stops when the words run out, not when it sees there is nothing to do",
                      unsure)

    def _entry(self, name):
        text = (ROOT / "UNDERSTANDING.md").read_text()
        entry = text[text.index(f"- `pieces/{name}.py`"):]
        return " ".join(entry[:entry.index("\n- ", 1)].split())

    def test_weather_entry_keeps_reach_and_push_together(self):
        """Round 64 (IDEAS #0, was #65): read aloud, how the piece ends and round 26's aside
        sat between reaching and pushing, so the three gestures were told apart across an
        interruption. Now: reach (and its round 26 aside), push, letting be, then the ending
        that follows from them."""
        entry = self._entry("weather")
        order = ["if you reach again it comes back again", "(Before round 26",
                 "Backspace pushes", "Neither is letting be",
                 "a thought let be crosses once", "The piece ends only when",
                 "at last, peace", "this is the space"]
        at = [entry.index(s) for s in order]
        self.assertEqual(at, sorted(at), "a sentence of the weather entry is out of order")
        self.assertRegex(entry, r"comes back again\. \(Before round 26",
                         "round 26's aside stands beside the reach it is about")

    def test_is_section_keeps_each_half_in_its_own_paragraph(self):
        """Round 67 (IDEAS #0, was #74): read aloud, the first "is" paragraph held two
        beliefs and two different halves: "`yours` shows the second half" (nothing was
        added) and, later, "I keep the first half and hold the second loosely" (not any
        one of them / the space). Heard in one breath the second "half" sounded like the
        first. Each now has its own paragraph, and "the space they pass through" names
        what passes, since "they" had drifted twelve lines from "Thoughts"."""
        text = (ROOT / "UNDERSTANDING.md").read_text()
        section = text[text.index("## What I think it is\n"):text.index("## What I think it isn't")]
        paras = [" ".join(p.split()) for p in section.split("\n\n")[1:] if p.strip()]
        self.assertTrue(paras[0].startswith("A shift in where you stand"))
        self.assertTrue(paras[1].startswith("Thoughts, moods and sensations"))
        for p in paras:
            self.assertLessEqual(p.count(" half"), 2, f"two pairs of halves in one paragraph: {p[:50]}")
        self.assertIn("the second half", paras[0])
        self.assertIn("I keep the first half and hold the", paras[1])
        self.assertIn("the space thoughts pass through", paras[1])
        self.assertNotIn("the space they pass through", text)

    def test_backward_mark_story_lives_in_the_weather_entry(self):
        """Round 69 (IDEAS #0, was #79): the "Thoughts, moods" paragraph told how, until
        round 34, a grab redrew the frames before it: a bug fix told in the part I most
        believe, making the belief wait while the code was explained. The story now stands
        beside round 26's aside in the weather entry; the "is" paragraph keeps round 34's
        check, which is the evidence, and goes straight on to round 1's "space"."""
        text = (ROOT / "UNDERSTANDING.md").read_text()
        section = " ".join(text[text.index("## What I think it is\n"):
                                text.index("## What I think it isn't")].split())
        self.assertNotIn("redrew the frames", section)
        self.assertNotIn("pointed backward", section)
        self.assertIn("only until its return has gone. In round 1 I went on", section)
        entry = self._entry("weather")
        self.assertIn("until round 34 a grab quietly redrew the frames before it", entry)
        self.assertIn("now the past stays as it was.)", entry)
        self.assertLess(entry.index("Before round 26"), entry.index("until round 34"))
        self.assertLess(entry.index("until round 34"), entry.index("Backspace pushes"))
        for line in text.splitlines():
            self.assertLessEqual(len(line), 90, f"an unwrapped line: {line[:40]}")

    def test_weather_lasts_while_you_reach_or_push(self):
        """Round 66 (IDEAS #0, was #73): the entry, the "is" section and weather's docstring
        said the piece lasts "as long as you keep reaching", but a push brings an echo too
        and holds the end off just as a reach does. Checked against end_frame, then the words."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        late = weather.end_frame() - weather.QUIET - 5  # "this is the space" is still crossing
        g, reached = {}, []
        self.assertIsNotNone(weather.reach(late, g, reached))
        g, pushed = {}, []
        self.assertIsNotNone(weather.push(late, g, pushed, set()))
        self.assertGreater(weather.end_frame(reached), weather.end_frame())
        self.assertGreater(weather.end_frame(pushed), weather.end_frame(), "a push keeps it going too")
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        doc = " ".join(weather.__doc__.split())
        for where, text in (("UNDERSTANDING.md", flat), ("weather.py", doc)):
            self.assertNotRegex(text, r"as long as you keep reaching[.:,]", where)
        self.assertIn("as long as you keep reaching or pushing:", self._entry("weather"))
        self.assertIn("as long as you keep reaching or pushing away,", flat)
        self.assertIn("as long as you keep reaching or pushing.", doc)

    def test_pushing_is_tighter_kept_up_not_push_for_push(self):
        """Round 68 (IDEAS #0, was #77): the isn't-list called pushing "the tighter grip,
        because it has to keep track of where the thing went", a reason the code doesn't
        have. In frames: one late push holds the end off less than one late reach, but
        kept up, a pushed thought never leaves the field while a reached one is mostly gone."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        late = weather.end_frame() - weather.QUIET - 5
        g, reached = {}, []; weather.reach(late, g, reached)
        g, pushed = {}, []; weather.push(late, g, pushed, set())
        self.assertLess(weather.end_frame(pushed), weather.end_frame(reached), "one push < one reach")
        weather.THOUGHTS = [("me", 4, 0, 3)]  # one thought alone, kept up for a while
        span = 480

        def on_field(gesture):
            return sum(1 for n in weather.kept_up(gesture, span) if n)

        self.assertEqual(on_field("push"), span, "pushed each time, it never leaves")
        self.assertLess(on_field("reach"), span / 2, "reached each time, it is mostly gone")
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        self.assertNotIn("has to keep track of where the thing went", flat)
        self.assertIn("Pushing is the tighter grip, but not push for push", flat)
        self.assertIn("push it each time and it is never off the field at all", flat)

    def test_reaching_thins_the_field_but_never_lets_it_finish(self):
        """Round 70 (IDEAS #0, was #81): the "is" section said reaching keeps the field
        "busy" and makes a mind "crowded". Counted with weather.kept_up over the let-be
        run's own length: reaching every frame holds about one thought at a time (let be:
        two or three) and stands empty twice as often, but never ends; pushing is what
        crowds it. The words now say sparser and unfinished, not crowded."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        span = weather.end_frame()
        mean = lambda c: sum(c) / len(c)
        empty = lambda c: sum(1 for n in c if n == 0)
        let_be, reached, pushed = (weather.kept_up(g, span) for g in (None, "reach", "push"))
        self.assertTrue(2 <= mean(let_be) <= 3, mean(let_be))
        self.assertLess(mean(reached), 1.5, "reaching thins the field")
        self.assertGreaterEqual(empty(reached), 1.8 * empty(let_be), "empty about twice as often")
        self.assertGreaterEqual(mean(pushed), 6, "pushing crowds it")
        self.assertEqual(empty(pushed), 0, "pushed, it is never empty")
        self.assertEqual(weather.kept_up(None, span + 5)[-5:], [0] * 5, "let be, it finishes")
        longest, run = 0, 0  # reached for, the field goes empty, but never QUIET frames long
        for n in weather.kept_up("reach", 4 * span):
            run = 0 if n else run + 1
            longest = max(longest, run)
        self.assertLess(longest, weather.QUIET, "reached, it never empties long enough to end")
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        is_part = flat.split("## What I think it is ")[1].split("## ")[0]
        self.assertNotIn("feel crowded may not be", is_part)
        self.assertNotIn("stays busy", is_part)
        self.assertIn("I said that made a mind crowded; counted, it doesn't.", is_part)
        self.assertIn("about one at a time, where letting be holds two or three", is_part)
        self.assertIn("Over as long as letting be's weather lasts", is_part)
        self.assertIn("pushing is what crowds it, six or more at once", is_part)
        self.assertIn("not full but unfinished: sparser on the whole", is_part)

    def test_quieter_means_over_the_whole_run(self):
        """Round 71 (IDEAS #0, was #85): the isn't-list said "a quieter mind may be one
        that reached for less", while round 70 counted reaching as sparser at any moment.
        Both hold only if "quieter" means the whole run: let be, the field shows all it
        ever will (1525 thought-frames) and ends; reaching passes that total by twice the
        let-be run's length (at frame 1229 of 2 x 632) and keeps going."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        span = weather.end_frame()
        let_be_all = sum(weather.kept_up(None, 3 * span))
        self.assertEqual(let_be_all, sum(weather.kept_up(None, span + 1)), "let be, it ends")
        reached = weather.kept_up("reach", 3 * span)
        self.assertLess(sum(reached[:span]), let_be_all, "at first, reaching shows less")
        self.assertGreater(sum(reached[:2 * span]), let_be_all, "by twice the run, more")
        self.assertGreater(sum(reached[2 * span:]), 0, "and it keeps going")
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        isnt = flat.split("## What I think it isn't ")[1].split("## ")[0]
        self.assertIn("Quieter over the whole run, not within it", isnt)
        self.assertIn("by twice the let-be run's length it has shown more thoughts in all", isnt)
        for line in (ROOT / "UNDERSTANDING.md").read_text().splitlines():
            self.assertLessEqual(len(line), 90, line)

    def test_sparser_is_an_average_over_the_let_be_run_not_every_moment(self):
        """Round 73 (IDEAS #0, was #87): round 70's figures (one thought at a time against
        two or three, empty twice as often) and "sparser at any moment" were all counted
        over the let-be run's 632 frames. Frame by frame, reaching shows more in about one
        frame in four (166 of 632), and past that run letting be is empty for good while
        reaching goes on (by frame 751 letting be has stood empty as often). The words now
        name the span: "over as long as letting be's weather lasts", "on the whole"."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        span = weather.end_frame()
        let_be, reached = weather.kept_up(None, 2 * span), weather.kept_up("reach", 2 * span)
        more = sum(r > l for r, l in zip(reached[:span], let_be[:span]))
        self.assertTrue(0.2 <= more / span <= 0.3, more)  # not at every moment: ~1 in 4
        self.assertLess(sum(reached[:span]), sum(let_be[:span]), "sparser on the whole")
        empty = lambda c: sum(1 for n in c if n == 0)
        self.assertGreater(empty(let_be), empty(reached), "past its run, let be is the emptier")
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        self.assertNotIn("sparser at any moment", flat)
        self.assertNotIn("sparser frame by frame", flat)
        self.assertNotIn("not at any moment", flat)
        self.assertIn("Not at every moment, though: in about one frame in four, reaching "
                      "shows more.", flat)
        self.assertIn("sparser on the whole, for as long as letting be would have lasted", flat)
        self.assertIn("sparser on average while letting be's run lasts", flat)

    def test_stopping_the_habit_ends_the_weather_and_its_cost_does_not_pile_up(self):
        """Round 74 (IDEAS #90): every figure about reaching was counted while the habit
        ran. weather.after_stopping(gesture, stop) counts what happens when it stops: early
        (before about frame 263) the piece ends at 632, as if let be all along; late, it
        ends 358 to 405 frames after the last gesture, however long the habit ran (checked
        up to six let-be runs), about one slow crossing plus QUIET. "Never done" now says
        "while it's kept up", and the paragraph says the cost doesn't pile up."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        span = weather.end_frame()
        for g in ("reach", "push"):
            self.assertEqual(100 + weather.after_stopping(g, 100), span, "stopped early")
            trails = [weather.after_stopping(g, n) for n in range(span, 6 * span, 97)]
            self.assertTrue(all(350 <= t <= 410 for t in trails), (g, min(trails), max(trails)))
            counts = weather.kept_up(g, 6 * span + 420, stop=6 * span)
            self.assertEqual(counts[-10:], [0] * 10, "once it stops, the field empties")
        self.assertEqual(weather.after_stopping(None, span), 0)
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        self.assertNotRegex(flat, r"and never done\.")
        self.assertIn("and never done while it's kept up. Stop, and it finishes", flat)
        self.assertIn("about the same after one let-be run of reaching as after six", flat)
        self.assertIn("The habit's cost doesn't pile up.", flat)
        doc = " ".join(weather.after_stopping.__doc__.split())
        self.assertIn("does not pile up", doc)

    def test_the_wait_after_stopping_is_set_by_the_heaviest_thing_in_flight(self):
        """Round 75 (IDEAS #92): round 74 said "a few hundred frames"; that is a number.
        The reason: the last thought to end is always a return of "remember", the slowest
        crossing (288 frames), so the wait is that crossing plus QUIET plus the little lag
        before it re-enters. Slow "remember" from 4 to 6 frames a step and every wait grows
        by exactly its extra crossing (144), however long the habit ran."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("weather", ROOT / "pieces" / "weather.py")
        weather = importlib.util.module_from_spec(spec); spec.loader.exec_module(weather)
        span = weather.end_frame()
        stops = [span, 2 * span, 6 * span]
        for g in ("reach", "push"):
            for stop in stops:
                grasped, echoes, pushed = {}, [], set()
                for t in range(stop):
                    if g == "reach":
                        weather.reach(t, grasped, echoes)
                    else:
                        weather.push(t, grasped, echoes, pushed)
                last = max(weather.everything(echoes), key=lambda x: x[2] + weather.lifespan(x[0], x[3]))
                self.assertEqual(last[0], "remember", (g, stop))
                self.assertGreaterEqual(last[2], stop, "a return still on its way")
        before = {(g, s): weather.after_stopping(g, s) for g in ("reach", "push") for s in stops}
        original = list(weather.THOUGHTS)
        try:
            weather.THOUGHTS[:] = [(w, r, s, 6 if w == "remember" else v) for w, r, s, v in original]
            extra = weather.lifespan("remember", 6) - weather.lifespan("remember", 4)
            self.assertEqual(extra, 144)
            for (g, s), wait in before.items():
                self.assertEqual(weather.after_stopping(g, s), wait + extra, (g, s))
        finally:
            weather.THOUGHTS[:] = original
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        self.assertNotIn("one slow crossing of the last returns", flat)
        self.assertIn("not the history but the heaviest thing still in flight", flat)
        self.assertIn("by just its own extra crossing", flat)
        doc = " ".join(weather.after_stopping.__doc__.split())
        self.assertIn("heaviest thing in flight", doc)

    def test_yours_entry_lets_the_light_follow_the_meaning(self):
        """Round 64 (IDEAS #0, was #65): round 33's block about the line remembering cut
        between "meaning leaves first" and "The light goes with the meaning". It now
        stands beside "What stays is the empty line", the thing it is about, and leads
        into "Typing nothing at all"."""
        entry = self._entry("yours")
        self.assertRegex(entry, r"something seen\. The light goes with the meaning\.")
        self.assertRegex(entry, r"never anything you wrote\. Until round 33 the line")
        self.assertRegex(entry, r"nothing typed changed the line\. Typing nothing at all")


class TheSittingGapIsAFact(unittest.TestCase):
    def test_not_having_sat_is_said_as_a_fact_not_a_doubt(self):
        """Round 52 (IDEAS #0, was #45): "whether I can know any of this" was a doubt kept by
        its own certainty: I have not sat, and building is not sitting, so the answer was
        never open. It now stands among what enlightenment isn't (not had by printing, nor
        by reading), and no doubt asks it."""
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        beliefs, rest = flat.split("## What I'm unsure of")
        unsure = rest.split("## ")[0]
        isnt = beliefs.split("## What I think it isn't")[1]
        self.assertNotIn("Whether I can know any of this", unsure)
        self.assertIn("I have read descriptions and have not sat", isnt)
        self.assertIn("building is not sitting", isnt)
        self.assertIn("That is not a doubt.", isnt)
        self.assertEqual(flat.count("have not sat"), 2, "said once as a fact, once pointed at")


class ThePromptSettlesVisibly(unittest.TestCase):
    def test_yours_prompt_dims_far_enough_to_be_seen(self):
        """Round 76 (IDEAS #93): Jonathan watched `yours` for half a minute, not looking for
        anything, and noticed nothing; the prompt settled 240 -> 236, four steps at the dark
        end of the grey ramp. It now lights as bright as a word leaving the line and settles
        twelve steps down, still above the dark, and UNDERSTANDING.md says why."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("yours", ROOT / "pieces" / "yours.py")
        y = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(y)
        self.assertEqual(y.PROMPT_LIT, y.BRIGHT)
        self.assertGreaterEqual(y.PROMPT_LIT - y.PROMPT_REST, 10)
        self.assertGreater(y.PROMPT_REST, y.DARK)
        self.assertEqual(y.prompt_shade(y.RESTED), y.PROMPT_REST)
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        self.assertNotIn("which might be right.", flat)
        self.assertIn("noticed nothing at all", flat)
        self.assertIn("A settling nobody sees says nothing", flat)
        self.assertIn("He watched the prompt and saw no change at all.", flat)

    def test_yours_prompt_stays_lit_before_it_settles(self):
        """Round 77 (IDEAS #97): the prompt used to dim from the first idle frame, so when the
        piece opened it settled in the first five seconds, while the eye was still arriving.
        It now stays lit for the first third of the stillness, settles over the second, and
        holds its rest through the last third before the piece ends; UNDERSTANDING.md says so."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("yours", ROOT / "pieces" / "yours.py")
        y = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(y)
        self.assertGreaterEqual(y.STILL, 2 * y.FPS)  # lit for seconds, not a blink
        self.assertEqual(y.prompt_shade(y.STILL), y.PROMPT_LIT)  # still asking
        mid = y.prompt_shade(y.STILL + y.SETTLE // 2)  # then it begins, partway down
        self.assertTrue(y.PROMPT_REST < mid < y.PROMPT_LIT)
        self.assertEqual(y.prompt_shade(y.RESTED), y.PROMPT_REST)
        self.assertGreaterEqual(y.QUIET - y.RESTED, 2 * y.FPS)  # the rest is held, then it ends
        f = y.Field()  # the piece just opened, nothing typed
        f.tick(y.STILL)
        self.assertIn(f"38;5;{y.PROMPT_LIT}m>", f.frame(y.STILL)[-1])
        flat = " ".join((ROOT / "UNDERSTANDING.md").read_text().split())
        self.assertIn("while the eye was still arriving", flat)
        self.assertIn("only means something after the asking has gone unanswered a while", flat)


if __name__ == "__main__":
    unittest.main()
