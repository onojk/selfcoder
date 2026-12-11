"""The loop tells the next round why the last one was thrown away."""
import importlib.util, pathlib, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("agent_under_test", ROOT / "agent.py")
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


class FailureMemory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = agent.LAST_FAILURE
        agent.LAST_FAILURE = pathlib.Path(self.tmp.name) / "logs" / "last_failure.txt"
        self.saved_context = agent.context
        agent.context = lambda: ""

    def tearDown(self):
        agent.LAST_FAILURE = self.saved
        agent.context = self.saved_context
        self.tmp.cleanup()

    def test_plain_prompt_when_nothing_failed(self):
        self.assertEqual(agent.prompt(), agent.PROMPT)

    def test_failure_is_fed_into_next_prompt(self):
        agent.remember_failure(4, "tests failed:\nAssertionError: field not empty")
        p = agent.prompt()
        self.assertTrue(p.startswith(agent.PROMPT))  # the rules are never dropped
        self.assertIn("round 4", p)
        self.assertIn("field not empty", p)

    def test_failure_is_forgotten_after_a_success(self):
        agent.remember_failure(4, "timed out")
        agent.forget_failure()
        self.assertEqual(agent.prompt(), agent.PROMPT)
        agent.forget_failure()  # forgetting twice is fine

    def test_long_failures_are_trimmed(self):
        agent.remember_failure(1, "x" * 10000)
        self.assertLess(len(agent.LAST_FAILURE.read_text()), 1600)

    def test_failure_file_is_gitignored(self):
        self.assertIn("logs/", (ROOT / ".gitignore").read_text().split())
        self.assertEqual(self.saved.parent, ROOT / "logs")


class SeeingYourself(unittest.TestCase):
    """Each round starts with tools/history.py's view and the end of the newest journal page."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = (agent.ROOT, agent.JOURNAL, agent.LAST_FAILURE)
        root = pathlib.Path(self.tmp.name)
        agent.ROOT, agent.JOURNAL = root, root / "journal"
        agent.LAST_FAILURE = root / "logs" / "last_failure.txt"

    def tearDown(self):
        agent.ROOT, agent.JOURNAL, agent.LAST_FAILURE = self.saved
        self.tmp.cleanup()

    def write(self, rel, text):
        p = agent.ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def test_nothing_to_see_leaves_the_prompt_plain(self):
        self.assertEqual(agent.context(), "")
        self.assertEqual(agent.prompt(), agent.PROMPT)

    def test_newest_journal_page_ending_is_shown(self):
        self.write("journal/round-0021.md", "old page, old idea")
        self.write("journal/round-0022.md", "first paragraph\n\nnext I would try a piece about the loop")
        c = agent.context()
        self.assertIn("round-0022.md", c)
        self.assertIn("a piece about the loop", c)
        self.assertNotIn("old idea", c)
        self.assertIn("IDEAS.md", c)

    def test_long_pages_are_cut_at_a_paragraph(self):
        self.write("journal/round-0030.md", "x" * 3000 + "\n\nthe ending, which matters")
        j = agent.last_page_ending()
        self.assertLess(len(j), agent.JOURNAL_CHARS + 100)
        self.assertNotIn("xxx", j)  # no half paragraph
        self.assertTrue(j.endswith("the ending, which matters"))

    def test_history_tool_output_is_shown_tail_only(self):
        self.write("tools/history.py", "for i in range(100): print('line', i)\n")
        h = agent.history_view()
        self.assertEqual(len(h.splitlines()), agent.BRIEF_LINES)
        self.assertTrue(h.endswith("line 99"))
        self.assertIn("line 99", agent.context())

    def test_a_broken_tool_never_breaks_the_prompt(self):
        self.write("tools/history.py", "raise SystemExit('broken')\n")
        self.assertEqual(agent.history_view(), "")
        self.assertEqual(agent.prompt(), agent.PROMPT)

    def test_every_tool_with_a_brief_is_shown_history_first(self):
        self.write("tools/history.py", "print('the history view')\n")
        self.write("tools/aardvark.py", "import sys\nprint('aardvark says', sys.argv[1:])\n")
        self.write("tools/_helper.py", "print('a helper, not a tool')\n")
        names = [n for n, _ in agent.tool_views()]
        self.assertEqual(names, ["history.py", "aardvark.py"])
        c = agent.context()
        self.assertIn("aardvark says ['--brief']", c)
        self.assertLess(c.index("the history view"), c.index("aardvark says"))
        self.assertNotIn("helper", c)

    def test_a_tool_without_brief_is_left_out_not_fatal(self):
        self.write("tools/history.py", "print('the history view')\n")
        self.write("tools/old.py", "import argparse\nargparse.ArgumentParser().parse_args()\nprint('old')\n")
        self.assertEqual([n for n, _ in agent.tool_views()], ["history.py"])

    def test_rules_come_first_and_failure_still_follows(self):
        self.write("journal/round-0021.md", "an ending")
        agent.remember_failure(7, "tests failed")
        p = agent.prompt()
        self.assertTrue(p.startswith(agent.PROMPT))
        self.assertLess(p.index("an ending"), p.index("tests failed"))


class RealHistory(unittest.TestCase):
    def test_real_repo_view_names_the_quiet(self):
        h = agent.history_view()
        self.assertIn("quietest first", h)


if __name__ == "__main__":
    unittest.main()
