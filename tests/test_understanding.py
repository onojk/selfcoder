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

    def test_is_revised_not_just_added_to(self):
        self.assertEqual(len(re.findall(r"^# ", self.text, re.M)), 1, "one title, one current account")
        self.assertRegex(self.text.splitlines()[0], r"revised round \d+")


if __name__ == "__main__":
    unittest.main()
