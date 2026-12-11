"""The journal page each round writes, and how voice.py prepares it to be read aloud."""
import importlib.util, pathlib, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


agent = load("agent")
voice = load("voice")


class Journal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = agent.JOURNAL, agent.ROOT
        agent.ROOT = pathlib.Path(self.tmp.name)
        agent.JOURNAL = agent.ROOT / "journal"
        agent.JOURNAL.mkdir()

    def tearDown(self):
        agent.JOURNAL, agent.ROOT = self.old
        self.tmp.cleanup()

    def test_pages_number_by_lifetime_round(self):
        self.assertEqual(agent.next_page().name, f"round-{agent.FIRST_JOURNAL_ROUND:04d}.md")
        (agent.JOURNAL / agent.next_page().name).write_text("x")
        self.assertEqual(agent.next_page().name, f"round-{agent.FIRST_JOURNAL_ROUND + 1:04d}.md")

    def test_missing_page_is_a_problem(self):
        self.assertIn("no journal page", agent.page_problem(agent.next_page()))

    def test_length_is_checked(self):
        page = agent.next_page()
        page.write_text("too short")
        self.assertIn("words", agent.page_problem(page))
        page.write_text("word " * 600)
        self.assertIsNone(agent.page_problem(page))
        page.write_text("word " * 5000)
        self.assertIn("words", agent.page_problem(page))

    def test_brief_names_the_page_and_the_ear(self):
        brief = agent.journal_brief(agent.next_page())
        self.assertIn("journal/round-", brief)
        self.assertIn("read it aloud", brief)


class Speakable(unittest.TestCase):
    def test_markdown_becomes_plain_speech(self):
        md = "# What changed\n\nI made **weather** slower.\n\n```python\nx = 1\n```\n\n- one `show.py` thing\n"
        text = voice.speakable(md)
        self.assertIn("What changed.", text)
        self.assertIn("I made weather slower.", text)
        self.assertIn("one show.py thing", text)
        for gone in ("#", "**", "```", "x = 1", "- "):
            self.assertNotIn(gone, text)

    def test_word_count_ignores_code(self):
        self.assertEqual(voice.word_count("two words\n\n```\nlots of code here\n```"), 2)


if __name__ == "__main__":
    unittest.main()
