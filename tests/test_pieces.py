"""Every piece must run with --once, quickly and without waiting for input."""
import importlib.util, pathlib, re, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PIECES = ROOT / "pieces"


def load(name):
    spec = importlib.util.spec_from_file_location(name, PIECES / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Screen:
    """A tiny terminal: enough of one (home, clear, erase line, carriage return,
    256-gray, cursor shown or hidden, newline, text) to ask whether what is on the
    glass depends only on the frame drawn last."""
    import re as _re
    TOK = _re.compile(r"\033\[([0-9;?]*)([A-Za-z])|(\n)|(\r)|(.)", _re.S)

    def __init__(self, w=120, h=40):
        self.w, self.h = w, h
        self.cells = [[(" ", None)] * w for _ in range(h)]
        self.r = self.c = 0
        self.g = None
        self.cursor = True

    def feed(self, text):
        for m in self.TOK.finditer(text):
            args, cmd, nl, cr, ch = m.groups()
            if cmd == "H":
                self.r = self.c = 0
            elif cmd == "J" and args == "2":
                self.cells = [[(" ", None)] * self.w for _ in range(self.h)]
            elif cmd == "K" and args == "2":
                if self.r < self.h:
                    self.cells[self.r] = [(" ", None)] * self.w
            elif cmd in ("l", "h") and args == "?25":
                self.cursor = cmd == "h"
            elif cr:
                self.c = 0
            elif cmd == "m":
                p = args.split(";")
                self.g = int(p[2]) if p[:2] == ["38", "5"] else None
            elif nl:
                self.r, self.c = self.r + 1, 0
                if self.r == self.h:  # the bottom line: the page scrolls up
                    self.cells = self.cells[1:] + [[(" ", None)] * self.w]
                    self.r = self.h - 1
            elif ch is not None:
                if self.r < self.h and self.c < self.w:
                    self.cells[self.r][self.c] = (ch, self.g)
                self.c += 1
        return self

    def glass(self):
        return [tuple(row) for row in self.cells]


def drawn(lines):
    return "\033[H" + "\n".join(lines) + "\n"


class AllPieces(unittest.TestCase):
    def test_every_piece_runs_once(self):
        pieces = sorted(PIECES.glob("*.py"))
        self.assertTrue(pieces, "no pieces yet")
        for p in pieces:
            with self.subTest(piece=p.name):
                r = subprocess.run([sys.executable, str(p), "--once"], cwd=ROOT,
                                   capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(r.stdout.strip(), "printed nothing")


class Weather(unittest.TestCase):
    def setUp(self):
        self.w = load("weather")

    def test_field_keeps_its_shape(self):
        for t in (0, 30, 200, self.w.end_frame() - 1):
            lines = self.w.frame(t, color=False)
            self.assertEqual(len(lines), self.w.HEIGHT)
            self.assertTrue(all(len(l) == self.w.WIDTH for l in lines))

    def test_thoughts_pass_and_field_is_left_empty(self):
        self.assertTrue(any(l.strip() for l in self.w.frame(30, color=False)))
        last = self.w.frame(self.w.end_frame() - 1, color=False)
        self.assertFalse(any(l.strip() for l in last))

    def test_a_thought_reached_for_slips_away(self):
        w = self.w
        t = 60
        grasped = {}
        i = w.reach(t, grasped)
        self.assertIsNotNone(i)
        word = w.THOUGHTS[i][0]
        # left alone it would still be here a while later
        self.assertIn(word, "\n".join(w.frame(t + w.SLIP, color=False)))
        # reached for, it is gone by then, and the field keeps its shape
        later = w.frame(t + w.SLIP, color=False, grasped=grasped)
        self.assertNotIn(word, "\n".join(later))
        self.assertTrue(all(len(l) == w.WIDTH for l in later))
        # reaching again doesn't catch the same thought twice
        self.assertNotEqual(w.reach(t + 1, grasped), i)

    def test_naming_the_space_is_weather_too(self):
        w = self.w
        name, _, start, speed = w.THOUGHTS[w.LAST_WORD]
        self.assertIn("space", name)
        others_gone = max(s + w.lifespan(word, sp)
                          for k, (word, _, s, sp) in enumerate(w.THOUGHTS) if k != w.LAST_WORD)
        # it only comes once the field has been empty a while
        self.assertGreater(start, others_gone)
        self.assertFalse(any(l.strip() for l in w.frame(others_gone, color=False)))
        # it passes through like any thought...
        mid = start + w.lifespan(name, speed) // 2
        self.assertIn(name, "\n".join(w.frame(mid, color=False)))
        # ...it can be reached for and slips like any thought...
        grasped = {}
        self.assertEqual(w.reach(mid, grasped), w.LAST_WORD)
        self.assertNotIn(name, "\n".join(w.frame(mid + w.SLIP, color=False, grasped=grasped)))
        # ...and the field outlasts it
        self.assertLess(start + w.lifespan(name, speed), w.end_frame())

    def test_the_pleasant_thought_is_weather_too(self):
        w = self.w
        word, _, start, speed = w.THOUGHTS[w.PLEASANT]
        self.assertIn("peace", word)
        hard = [k for k, th in enumerate(w.THOUGHTS) if k not in (w.PLEASANT, w.LAST_WORD)]
        # it drifts no slower than the hard thoughts: wanting it doesn't make it stay
        self.assertLessEqual(speed, max(w.THOUGHTS[k][3] for k in hard))
        mid = start + w.lifespan(word, speed) // 2
        self.assertIn(word, "\n".join(w.frame(mid, color=False)))
        # it is gone on its own before the field is named, and the field is empty after it
        gone = start + w.lifespan(word, speed)
        self.assertLess(gone, w.THOUGHTS[w.LAST_WORD][2])
        self.assertNotIn("peace", "\n".join(w.frame(gone, color=False)))
        # reached for, it is the newest thought there, and it slips like any other
        grasped = {}
        self.assertEqual(w.reach(mid, grasped), w.PLEASANT)
        self.assertNotIn(word, "\n".join(w.frame(mid + w.SLIP, color=False, grasped=grasped)))

    def test_a_thought_let_be_crosses_once(self):
        w = self.w
        word, _, start, speed = w.THOUGHTS[0]
        later = [w.frame(t, color=False) for t in range(start + w.lifespan(word, speed), w.end_frame())]
        self.assertFalse(any(word in "\n".join(f) for f in later))

    def test_a_thought_reached_for_comes_back(self):
        w = self.w
        t, grasped, echoes = 60, {}, []
        i = w.reach(t, grasped, echoes)
        word, row, _, speed = w.THOUGHTS[i]
        # it slips away as before...
        self.assertNotIn(word, "\n".join(w.frame(t + w.SLIP, color=False, grasped=grasped, echoes=echoes)))
        # ...and returns on its row, as bright as a thought that was never reached for
        self.assertEqual(echoes, [(word, row, t + w.RETURN, speed)])
        back = t + w.RETURN + w.lifespan(word, speed) // 2
        self.assertIn(word, w.frame(back, color=False, grasped=grasped, echoes=echoes)[row])
        j = len(w.THOUGHTS)
        self.assertIn(j, w.visible(back, grasped, echoes))
        # without the reach being remembered, nothing comes back: the old behaviour stays
        self.assertNotIn(word, w.frame(back, color=False, grasped=grasped)[row])

    def test_reaching_again_brings_it_round_again_and_keeps_the_piece_going(self):
        w = self.w
        grasped, echoes = {}, []
        name, _, start, speed = w.THOUGHTS[w.LAST_WORD]
        t = start + w.lifespan(name, speed) // 2
        self.assertEqual(w.reach(t, grasped, echoes), w.LAST_WORD)
        first_end = w.end_frame(echoes)
        self.assertGreater(first_end, w.end_frame(), "a reach pushes the end further off")
        back = t + w.RETURN + w.lifespan(name, speed) // 2
        self.assertEqual(w.reach(back, grasped, echoes), len(w.THOUGHTS), "the returned thought is reached")
        self.assertEqual(len(echoes), 2)
        self.assertGreater(w.end_frame(echoes), first_end)
        # once the reaching stops, the field is still left empty at the end
        last = w.frame(w.end_frame(echoes) - 1, color=False, grasped=grasped, echoes=echoes)
        self.assertFalse(any(l.strip() for l in last))
        self.assertTrue(all(len(l) == w.WIDTH for l in last))

    def test_a_thought_pushed_away_comes_straight_back(self):
        w = self.w
        t, grasped, echoes, pushed = 60, {}, [], set()
        i = w.push(t, grasped, echoes, pushed)
        word, row, start, speed = w.THOUGHTS[i]
        self.assertIn(i, pushed)
        # shoved back the way it came: further right than it was, not further left
        before = w.frame(t, color=False)[row].index(word)
        shoved = w.frame(t + 2, color=False, grasped=grasped, echoes=echoes, pushed=pushed)[row]
        if word in shoved:
            self.assertGreater(shoved.index(word), before)
        # it returns the moment it is gone, sooner than a thought reached for
        self.assertEqual(echoes, [(word, row, t + w.SLIP, speed)])
        self.assertLess(w.SLIP, w.RETURN)
        back = t + w.SLIP + w.lifespan(word, speed) // 2
        self.assertIn(word, w.frame(back, color=False, grasped=grasped, echoes=echoes, pushed=pushed)[row])
        # refusing keeps the word on the field longer than letting it be would have
        self.assertGreater(t + w.SLIP + w.lifespan(word, speed), start + w.lifespan(word, speed))
        self.assertIn(b"\x7f", w.PUSH_KEYS)

    def test_the_field_keeps_no_mark_but_the_return(self):
        # round 34: reach or push any thought at any moment, then compare every
        # frame with the untouched field. Only that thought's row may differ, only
        # from the grab until its return has gone; before the grab (the past is
        # not rewritten) and after the return (nothing lingers), the field is the
        # same field. Until this round a grab redrew the frames before it.
        w = self.w
        plain_end = w.end_frame()
        checked = 0
        for kind in ("reach", "push"):
            for t0 in range(0, plain_end, 5):
                grasped, echoes, pushed = {}, [], set()
                i = (w.reach(t0, grasped, echoes) if kind == "reach"
                     else w.push(t0, grasped, echoes, pushed))
                if i is None:
                    continue
                checked += 1
                row = w.everything(echoes)[i][1]
                word, _, back, speed = echoes[-1]
                gone = back + w.lifespan(word, speed)
                for t in range(0, max(w.end_frame(echoes), plain_end)):
                    touched = w.frame(t, True, grasped, echoes, pushed)
                    plain = w.frame(t, True)
                    differ = [r for r in range(w.HEIGHT) if touched[r] != plain[r]]
                    if t0 <= t < gone:
                        self.assertIn(differ, ([], [row]), (kind, t0, t))
                    else:
                        self.assertEqual(differ, [], (kind, t0, t))
        self.assertGreater(checked, 50)

    def test_pushing_into_empty_field_finds_nothing(self):
        self.assertIsNone(self.w.push(self.w.end_frame() - 1, {}, [], set()))

    def test_reaching_into_empty_field_finds_nothing(self):
        self.assertIsNone(self.w.reach(self.w.end_frame() - 1, {}))

    def test_once_is_plain_when_piped(self):
        r = subprocess.run([sys.executable, str(PIECES / "weather.py"), "--once"],
                           capture_output=True, text=True, timeout=10)
        self.assertNotIn("\033", r.stdout)


class Yours(unittest.TestCase):
    def setUp(self):
        self.y = load("yours")

    def test_a_finished_word_leaves_the_line(self):
        y = self.y
        f = y.Field()
        for ch in "mine":
            f.key(ch, 0)
        self.assertIn("mine", f.frame(0, color=False)[-1])
        f.key(" ", 0)
        lines = f.frame(y.RISE, color=False)
        self.assertNotIn("mine", lines[-1])          # gone from the line...
        self.assertIn("mine", "\n".join(lines[:-1]))  # ...rising above it
        self.assertTrue(all(len(l) == y.WIDTH for l in lines))
        self.assertEqual(len(lines), y.HEIGHT)

    def test_an_unfinished_word_does_not_wait_for_you(self):
        y = self.y
        f = y.Field()
        for ch in "holding":
            f.key(ch, 0)
        f.tick(y.HOLD - 1)
        self.assertEqual(f.buf, "holding")
        f.tick(y.HOLD)
        self.assertEqual(f.buf, "")
        self.assertIn("holding", "\n".join(f.frame(y.HOLD + y.RISE, color=False)))

    def test_the_line_keeps_no_mark_of_what_passed(self):
        """'You are not any one of them', checked word by word: once all have gone,
        the line is exactly as it was before the first, and the next word starts
        at the prompt, not where the last one left off."""
        y = self.y
        fresh = y.Field()
        f = y.Field()
        for ch in "i am the one typing ":
            f.key(ch, 0)
        self.assertGreater(f.col, len(y.PROMPT))  # while they rise, words don't overlap
        f.tick(y.lifespan() - 1)
        self.assertGreater(f.col, len(y.PROMPT))  # not reset while anything is still there
        gone = y.lifespan()
        f.tick(gone)
        self.assertTrue(f.empty())
        self.assertEqual(f.col, fresh.col)
        self.assertEqual(f.frame(gone, color=False), fresh.frame(0, color=False))
        for ch in "again":
            f.key(ch, gone + 1)
        self.assertTrue(f.frame(gone + 1, color=False)[-1].startswith(y.PROMPT + "again"))

    def test_everything_typed_is_gone_and_the_field_stays(self):
        y = self.y
        end = max(at for at, _ in y.SCRIPT) + y.HOLD + y.lifespan() + 1
        f = y.play(y.SCRIPT, end)
        self.assertTrue(f.empty())
        lines = f.frame(end, color=False)
        self.assertEqual([l.strip() for l in lines], [""] * (y.HEIGHT - 1) + [y.PROMPT.strip()])

    def test_a_rising_word_comes_apart(self):
        y = self.y
        f = y.Field()
        f.col = y.WIDTH // 3  # mid-line, so no letter drifts off the edge
        for ch in "rain ":
            f.key(ch, 0)
        self.assertEqual(y.loosen(0), 0)
        self.assertIn("rain", "\n".join(f.frame(y.RISE, color=False)))  # still a word
        top = (y.HEIGHT - 2) * y.RISE  # the last age at which it is still visible (row 0)
        self.assertGreater(y.loosen(top), 0)
        lines = f.frame(top, color=False)
        self.assertNotIn("rain", "\n".join(lines))  # no longer a word...
        self.assertEqual(lines[0].replace(" ", ""), "rain")  # ...only its letters, apart
        self.assertTrue(all(len(l) == y.WIDTH for l in lines))
        self.assertEqual([y.loosen(a) for a in range(y.lifespan())],
                         sorted(y.loosen(a) for a in range(y.lifespan())))  # it never closes back up

    def test_the_claim_of_an_owner_comes_apart_first(self):
        y = self.y
        f = y.Field()
        f.col = y.WIDTH // 3
        for ch in "mine rain ":
            f.key(ch, 0)
        self.assertIn("mine", "\n".join(f.frame(y.RISE, color=False)))  # it leaves the line whole
        early = 3 * y.RISE  # a few rows up, well below halfway
        self.assertGreater(y.loosen(early, "mine"), 0)
        self.assertEqual(y.loosen(early, "rain"), 0)
        text = "\n".join(f.frame(early, color=False))
        self.assertIn("rain", text)     # an ordinary word is still a word here...
        self.assertNotIn("mine", text)  # ...but the claim is already only letters
        for w in ("I", "me", "My", "mine,"):
            self.assertGreater(y.loosen(early, w), 0)
        # it is not taken sooner, only seen through sooner: same rise, same end
        for a in range(y.lifespan()):
            self.assertGreaterEqual(y.loosen(a, "mine"), y.loosen(a, "rain"))

    def test_a_rising_word_sinks_into_the_dark(self):
        y = self.y
        seen = (y.HEIGHT - 1) * y.RISE - 1  # last visible age (top row)
        self.assertEqual(y.shade(0), y.BRIGHT)
        self.assertLessEqual(y.shade(seen), y.DARK + 1)  # the last glimpse is already dim
        shades = [y.shade(a) for a in range(y.lifespan())]
        self.assertEqual(shades, sorted(shades, reverse=True))  # it never brightens again
        self.assertTrue(all(232 <= g <= 255 for g in shades))  # stays on the gray ramp
        half = seen // 2
        self.assertGreater(y.shade(half) - y.shade(seen), y.shade(0) - y.shade(half))  # most of the fade comes late
        f = y.Field()
        f.col = y.WIDTH // 3
        for ch in "rain ":
            f.key(ch, 0)
        self.assertIn(f"38;5;{y.shade(seen)}m", f.frame(seen)[0])  # the top row is drawn that dim

    def test_left_untouched_the_prompt_settles_but_stays(self):
        y = self.y
        self.assertEqual(y.prompt_shade(0), y.PROMPT_LIT)
        shades = [y.prompt_shade(i) for i in range(y.QUIET)]
        self.assertEqual(shades, sorted(shades, reverse=True))  # it only settles
        self.assertEqual(y.prompt_shade(y.SETTLE), y.PROMPT_REST)
        self.assertLess(y.PROMPT_REST, y.PROMPT_LIT)
        self.assertGreater(y.PROMPT_REST, y.DARK)  # dim, never gone
        f = y.Field()  # nothing typed at all
        f.tick(y.SETTLE)
        bottom = f.frame(y.SETTLE)[-1]
        self.assertIn(f"38;5;{y.PROMPT_REST}m>", bottom)
        self.assertEqual(f.frame(y.SETTLE, color=False)[-1].strip(), y.PROMPT.strip())
        f.key("a", y.SETTLE)  # a keystroke lights it again
        self.assertIn(f"38;5;{y.PROMPT_LIT}m>", f.frame(y.SETTLE)[-1])
        f.key(" ", y.SETTLE)  # while a word is rising, it stays lit
        f.tick(y.SETTLE + y.lifespan() - 1)
        self.assertIn(f"38;5;{y.PROMPT_LIT}m>", f.frame(y.SETTLE + y.lifespan() - 1)[-1])
        end = y.SETTLE + y.lifespan()
        f.tick(end)  # the field empties; it settles from then, not from the keystroke
        self.assertLessEqual(f.idle(end), 1)
        self.assertEqual(f.idle(end + 5) - f.idle(end), 5)

    def test_once_is_plain_when_piped(self):
        r = subprocess.run([sys.executable, str(PIECES / "yours.py"), "--once"],
                           capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        self.assertNotIn("\033", r.stdout)
        self.assertIn("typing", r.stdout)


class Rounds(unittest.TestCase):
    def setUp(self):
        self.r = load("rounds")

    def test_screen_keeps_its_shape(self):
        r = self.r
        for t in range(0, r.end_frame(), 7):
            lines = r.frame(t, color=False)
            self.assertEqual(len(lines), r.HEIGHT)
            self.assertTrue(all(len(l) == r.WIDTH for l in lines))

    def test_each_revision_changes_one_small_thing_toward_empty(self):
        revs = self.r.REVISIONS
        self.assertIn("one more round", revs[0])
        self.assertEqual(revs[-1], "")
        for a, b in zip(revs, revs[1:]):
            self.assertLess(len(b), len(a))  # each improvement takes something away
            self.assertEqual(len(set(revs)), len(revs))  # and each round does change it

    def test_after_empty_the_loop_tries_words_and_takes_them_back(self):
        r = self.r
        for k, word in enumerate(r.TRIES):
            start = (len(r.REVISIONS) + k) * r.ROUND
            seen = [r.text_at(t)[1] for t in range(start, start + r.ROUND)]
            self.assertIn(word, seen)          # tried
            self.assertEqual(seen[0], "")      # not there when the round begins
            self.assertEqual(seen[-1], "")     # and taken back before it ends

    def test_counting_stops_and_the_screen_is_left_empty(self):
        r = self.r
        self.assertIn(f"round {r.START}", "\n".join(r.frame(0, color=False)))
        last = r.frame(r.end_frame() - 1, color=False)
        self.assertFalse(any(l.strip() for l in last))
        self.assertLess(r.fade_start() + len(r.LABEL_FADE) * r.FADE_STEP, r.end_frame())


    def test_the_tries_leave_the_line_as_it_was(self):
        # round 35 (IDEAS #18): outside the moment a word is shown, a try round is the
        # empty round again; only the counter differs, and that mark is meant
        r = self.r
        empty = (len(r.REVISIONS) - 1) * r.ROUND
        for k in range(len(r.TRIES)):
            start = (len(r.REVISIONS) + k) * r.ROUND
            for f in range(r.ROUND):
                if r.text_at(start + f)[1]:
                    continue
                a, b = r.frame(empty + f), r.frame(start + f)
                diff = [i for i in range(r.HEIGHT) if a[i] != b[i]]
                self.assertEqual(diff, [r.LABEL_ROW], (k, f))

    def test_the_count_is_mine(self):
        # round 47 (IDEAS #0, was #7): the counter starts at the round after the last
        # one in NOTES.md, so the loop on screen is this loop; 1 with no notes
        import os, tempfile
        r = self.r
        with open(r.NOTES, encoding="utf-8") as f:
            last = max(int(m) for m in re.findall(r"^- round (\d+):", f.read(), re.M))
        self.assertEqual(r.START, last + 1)
        self.assertEqual(r.text_at(0)[0], r.START)
        self.assertEqual(r.text_at(r.fade_start() - 1)[0], r.START + r.rounds() - 1)
        fading = "\n".join(r.frame(r.fade_start() + 1, color=False))
        self.assertIn(f"round {r.START + r.rounds() - 1}", fading)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(r.first_round(os.path.join(d, "missing.md")), 1)
            p = os.path.join(d, "NOTES.md")
            with open(p, "w") as f:
                f.write("# notes\n- round 3: a\n- round 12: b\nnot - round 99: c\n")
            self.assertEqual(r.first_round(p), 13)
            with open(p, "w") as f:
                f.write("nothing counted yet\n")
            self.assertEqual(r.first_round(p), 1)

    def test_the_tries_are_mine(self):
        # round 49 (IDEAS #0, was #40): the words tried on the empty line are the verbs
        # my last three rounds began with in NOTES.md; file names and quotes skipped
        import os, tempfile
        r = self.r
        with open(r.NOTES, encoding="utf-8") as f:
            firsts = re.findall(r"^- round \d+: (\S+)", f.read(), re.M)
        verbs = [w for w in firsts if re.fullmatch(r"[a-z]+(-[a-z]+)*", w)]
        self.assertEqual(r.TRIES, verbs[-3:])
        for w in r.TRIES:
            self.assertLessEqual(r.COL + len(w), r.WIDTH)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(r.my_tries(os.path.join(d, "missing.md")), r.DEFAULT_TRIES)
            p = os.path.join(d, "NOTES.md")
            with open(p, "w") as f:
                f.write("- round 9: made x\n- round 2: re-read y\n- round 10: tools/a.py z\n"
                        '- round 11: "quoted" w\n- round 12: merged v\n')
            self.assertEqual(r.my_tries(p), ["re-read", "made", "merged"])
            with open(p, "w") as f:
                f.write("- round 1: made x\n- round 2: tools/a.py\n")
            self.assertEqual(r.my_tries(p), r.DEFAULT_TRIES)

    def test_the_piece_says_it_once(self):
        # round 53 (IDEAS #0, was #47): a round that only took things out. The notes are
        # opened in one place, and "mine" is said in the docstring, not again in comments
        import inspect, os, tempfile
        r = self.r
        src = inspect.getsource(r)
        self.assertEqual(src.count("open("), 1)
        body = src.split('"""', 2)[2]
        self.assertNotIn("are mine", body)
        self.assertNotIn("is mine", body)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(r.read(os.path.join(d, "missing.md")), "")

    def test_only_real_subtractions_settle_bright(self):
        # round 54 (IDEAS #0, was #48): a shortening of the promise settles bright only
        # if a round of mine really left its work shorter (tools/subtract.py); the
        # rest arrive dim and stay dim, pictured
        import os, tempfile
        r = self.r
        self.assertGreaterEqual(r.DONE, 3)  # rounds 50, 52, 53 on the real history
        self.assertLessEqual(r.DONE, len(r.REVISIONS) - 1)
        settled = lambda i: r.text_at(i * r.ROUND + r.ROUND // 2)[2]
        draft = lambda i: r.text_at(i * r.ROUND)[2]
        old = r.DONE
        try:
            r.DONE = 2
            self.assertEqual([settled(i) for i in range(5)], [250, 250, 250, 240, 240])
            self.assertTrue(all(draft(i) == 240 for i in range(len(r.REVISIONS))))
            r.DONE = 0
            self.assertEqual(settled(0), 250)  # the promise itself is mine already
            self.assertEqual(settled(1), 240)
        finally:
            r.DONE = old
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(r.my_subtractions(os.path.join(d, "missing.py")), 0)

    def test_the_end_is_the_screen_before_it_began(self):
        r = self.r
        before = Screen().feed("\033[2J").glass()
        after = Screen().feed("\033[2J" + drawn(r.frame(r.end_frame() - 1))).glass()
        self.assertEqual(before, after)


class Glass(unittest.TestCase):
    """round 35: the model can be clean and the glass still keep a trace (a shorter
    line drawn over a longer one leaves its tail). Drawn frame after frame, the
    screen must equal the same frame drawn on a clean screen."""

    def assertNoTrace(self, frames):
        live = Screen().feed("\033[2J")
        for t, lines in frames:
            live.feed(drawn(lines))
            self.assertEqual(live.glass(), Screen().feed(drawn(lines)).glass(), t)

    def test_rounds(self):
        r = load("rounds")
        self.assertNoTrace((t, r.frame(t)) for t in range(r.end_frame()))

    def test_weather(self):
        w = load("weather")
        self.assertNoTrace((t, w.frame(t)) for t in range(0, 600, 3))

    def test_yours_while_typed_into(self):
        y = load("yours")
        f = y.Field()
        keys = {5: "h", 6: "e", 7: "l", 8: "l", 9: "o", 10: " ", 30: "x", 31: "y", 80: "\x7f", 81: "a"}

        def frames():
            for t in range(400):
                if t in keys:
                    f.key(keys[t], t)
                f.tick(t)
                yield t, f.frame(t)
        self.assertNoTrace(frames())


if __name__ == "__main__":
    unittest.main()
