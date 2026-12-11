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
        quoted = re.findall(r'"(\w+)"', doubt)
        self.assertTrue(quoted, "the doubt quotes what rounds tries")
        for w in quoted:
            self.assertIn(w, rounds.TRIES)
        self.assertIn("KEPT.md", doubt)
        self.assertIn("leaves a mark", doubt)

    def test_is_revised_not_just_added_to(self):
        self.assertEqual(len(re.findall(r"^# ", self.text, re.M)), 1, "one title, one current account")
        self.assertRegex(self.text.splitlines()[0], r"revised round \d+")


if __name__ == "__main__":
    unittest.main()
