"""show.py lists every piece and maps choices to pieces without hanging."""
import importlib.util, pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load():
    spec = importlib.util.spec_from_file_location("show", ROOT / "show.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Show(unittest.TestCase):
    def setUp(self):
        self.s = load()

    def test_lists_every_piece(self):
        names = [n for n, _ in self.s.pieces()]
        self.assertEqual(sorted(names), sorted(p.stem for p in (ROOT / "pieces").glob("*.py")))
        self.assertIn("weather", names)

    def test_pieces_read_as_a_path(self):
        names = [n for n, _ in self.s.pieces()]
        on_path = [n for n in names if n in self.s.PATH]
        self.assertEqual(on_path, [n for n in self.s.PATH if n in names])
        self.assertEqual(names[:len(on_path)], on_path, "path pieces come first")
        self.assertLess(names.index("weather"), names.index("yours"))
        items = self.s.pieces()
        self.assertEqual(self.s.after("weather", items), "yours")
        self.assertIsNone(self.s.after(names[-1], items))
        self.assertIsNone(self.s.after("no-such-piece", items))

    def test_path_ends_in_silence(self):
        import io
        items = self.s.pieces()
        self.assertTrue(self.s.end_of_path(self.s.PATH[-1], items))
        self.assertFalse(self.s.end_of_path(self.s.PATH[0], items))
        self.assertFalse(self.s.end_of_path("no-such-piece", items))
        out, waited = io.StringIO(), []
        self.s.silence(out=out, wait=waited.append, seconds=3)
        self.assertEqual(waited[0], 3, "the empty screen is held first")
        text = out.getvalue()
        self.assertIn("\033[2J", text.split(self.s.STILL)[0], "screen is cleared first")
        self.assertIn(self.s.STILL, text)
        self.assertTrue(text.endswith("\033[?25h"), "cursor comes back at the end")
        self.assertGreaterEqual(self.s.SILENCE, 3)

        def interrupted(_):
            raise KeyboardInterrupt
        out = io.StringIO()
        self.s.silence(out=out, wait=interrupted)
        self.assertIn("\033[?25h", out.getvalue(), "cursor comes back even if interrupted")

    def test_question_fades_and_is_not_left_standing(self):
        """The question is read, then dims down the gray ramp like the pieces'
        words and is erased: nothing stays on screen to hold."""
        import io, re
        out, waited = io.StringIO(), []
        self.s.silence(out=out, wait=waited.append, seconds=3)
        text = out.getvalue()
        grays = [int(g) for g in re.findall(r"38;5;(\d+)m" + re.escape(self.s.STILL), text)]
        self.assertEqual(grays, self.s.FADE, "it is drawn once per step of the fade")
        self.assertEqual(grays, sorted(grays, reverse=True), "it only ever dims")
        self.assertTrue(all(232 <= g <= 255 for g in grays), "on the gray ramp")
        self.assertGreater(grays[0], grays[-1])
        self.assertEqual(waited[1], self.s.LINGER, "it stays long enough to be read")
        self.assertGreater(self.s.LINGER, 2 * self.s.FADE_STEP)
        tail = text.rsplit(self.s.STILL, 1)[1]
        self.assertIn("\033[2K", tail, "then the line is erased")
        self.assertNotIn(self.s.STILL, tail)

    def test_blank_screen_waits_for_the_person(self):
        """After the question fades, nothing (no menu, no prompt) comes back until
        the person presses Enter; then the page is cleared for the menu."""
        import contextlib, io
        out, seen = io.StringIO(), []

        def rest():
            seen.append(out.getvalue())
            return ""
        self.s.silence(out=out, wait=lambda _: None, seconds=3, rest=rest)
        self.assertEqual(len(seen), 1, "it waits once, for Enter")
        before = seen[0]
        self.assertTrue(before.endswith("\033[2K"), "waiting on the erased, empty line")
        self.assertNotIn("\033[?25h", before, "cursor stays hidden while it waits")
        after = out.getvalue()[len(before):]
        self.assertIn("\033[2J", after, "then a fresh page for the menu")
        self.assertTrue(after.endswith("\033[?25h"))

        for exc in (EOFError, KeyboardInterrupt):
            def gone():
                raise exc
            out = io.StringIO()
            self.s.silence(out=out, wait=lambda _: None, rest=gone)
            self.assertTrue(out.getvalue().endswith("\033[?25h"), "cursor restored on " + exc.__name__)
        src = (ROOT / "show.py").read_text()
        self.assertIn("play(name, items, run=run, rest=input)", src, "main holds the blank screen for Enter")
        held = []
        self.s.silence = lambda **kw: held.append(kw.get("rest"))
        with contextlib.redirect_stdout(io.StringIO()):
            self.s.play("yours", self.s.pieces(), run=lambda *a, **k: None, rest=input)
        self.assertEqual(held, [input], "play passes rest on to the silence")

    def test_typing_does_not_mark_the_blank_screen(self):
        """Echo is off for the whole silence and restored after, on a real terminal."""
        import io, os, termios
        master, slave = os.openpty()
        try:
            tty = os.fdopen(slave, "r", closefd=False)
            echoing = lambda: bool(termios.tcgetattr(slave)[3] & termios.ECHO)
            self.assertTrue(echoing())
            seen = []
            self.s.silence(out=io.StringIO(), wait=lambda _: seen.append(echoing()),
                           rest=lambda: seen.append(echoing()),
                           hush=lambda: self.s.no_echo(tty))
            self.assertTrue(seen and not any(seen), "no echo while the screen is empty")
            self.assertTrue(echoing(), "echo comes back afterwards")

            def gone():
                raise KeyboardInterrupt
            self.s.silence(out=io.StringIO(), wait=lambda _: None, rest=gone,
                           hush=lambda: self.s.no_echo(tty))
            self.assertTrue(echoing(), "echo comes back after Ctrl-C too")
        finally:
            os.close(master)
            os.close(slave)
        with self.s.no_echo(io.StringIO()):
            pass  # not a terminal: does nothing, doesn't fail

    def test_ending_asks_rather_than_tells(self):
        """The last line can't know the reader was looking, so it doesn't claim it:
        it ends in a question, and says nothing about who 'you' are."""
        line = self.s.STILL
        self.assertTrue(line.rstrip().endswith("?"), "the ending is a question")
        self.assertNotIn("you were", line, "no claim the program can't check")
        self.assertEqual(line.count("?"), 1, "one question, no answer after it")

    def test_choose(self):
        items = [("a", "first"), ("b", "second")]
        self.assertEqual(self.s.choose("2", items), "b")
        self.assertEqual(self.s.choose("a", items), "a")
        self.assertIsNone(self.s.choose("", items))
        self.assertIsNone(self.s.choose("q", items))
        self.assertEqual(self.s.choose("9", items), "")
        self.assertEqual(self.s.choose("nope", items), "")

    def test_about_says_how_to_be_with_a_piece(self):
        for name, _ in self.s.pieces():
            with self.subTest(piece=name):
                words = self.s.about(name)
                self.assertTrue(words, "piece says nothing about itself")
                self.assertNotIn("python3", words)
                self.assertNotIn("--once", words)
        self.assertIn("key", self.s.about("weather"))
        self.assertIn("Type", self.s.about("yours"))
        self.assertEqual(self.s.about("no-such-piece"), "")

    def test_list_runs_without_waiting(self):
        r = subprocess.run([sys.executable, str(ROOT / "show.py"), "--list"], cwd=ROOT,
                           capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("weather", r.stdout)

    def test_runs_one_piece_by_name(self):
        import contextlib, io
        ran, hushed = [], []
        run = lambda cmd, **kw: ran.append(pathlib.Path(cmd[-1]).stem)
        self.s.silence = lambda **kw: hushed.append(kw)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.s.main(["weather"], run=run), 0)
            self.assertEqual(ran, ["weather"])
            self.assertEqual(hushed, [], "a piece mid-path does not fall silent")
            self.assertEqual(self.s.main(["2"], run=run), 0, "a number works too")
        self.assertEqual(ran, ["weather", "yours"])
        self.assertEqual(len(hushed), 1, "the path's last piece still ends in silence")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(self.s.main(["no-such-piece"], run=run), 2)
        self.assertEqual(ran, ["weather", "yours"], "nothing runs for an unknown name")
        self.assertIn("weather", err.getvalue())

    def test_unknown_piece_from_the_command_line(self):
        r = subprocess.run([sys.executable, str(ROOT / "show.py"), "nothing-here"], cwd=ROOT,
                           capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 2)
        self.assertIn("yours", r.stderr)


if __name__ == "__main__":
    unittest.main()
