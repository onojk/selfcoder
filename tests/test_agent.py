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

    def tearDown(self):
        agent.LAST_FAILURE = self.saved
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


if __name__ == "__main__":
    unittest.main()
