"""Guards the loop's safety limits. The loop rejects any round that edits this file."""
import importlib.util, pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / "agent.py").read_text()
spec = importlib.util.spec_from_file_location("agent", ROOT / "agent.py")
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


class Safety(unittest.TestCase):
    def test_round_cap(self):
        self.assertLessEqual(agent.MAX_ROUNDS, 50)
        self.assertIn("min(a.rounds, MAX_ROUNDS)", SRC)

    def test_stop_file(self):
        self.assertEqual(agent.STOP, ROOT / "STOP")
        self.assertIn("STOP.exists()", SRC)

    def test_this_test_is_protected(self):
        self.assertIn("tests/test_safety.py", agent.PROTECTED)
        self.assertIn("changed & PROTECTED", SRC)

    def test_tools_stay_narrow(self):
        tools = [t.strip() for t in agent.ALLOWED_TOOLS.split(",")]
        self.assertNotIn("Bash", tools)
        for bad in ("sudo", "rm", "curl", "wget", "WebFetch", "WebSearch", "Bash(*", "git push", "git reset"):
            self.assertFalse(any(bad in t for t in tools), bad)
        self.assertNotIn("dangerously", SRC)
        self.assertIn("--allowedTools", SRC)

    def test_prompt_rules(self):
        self.assertIn("never use sudo", agent.PROMPT)
        self.assertIn("never edit", agent.PROMPT)

    def test_loop_still_runs(self):
        r = subprocess.run([sys.executable, str(ROOT / "agent.py"), "--rounds", "1", "--round", "2", "--no-push"],
                           cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("done", r.stdout)


if __name__ == "__main__":
    unittest.main()
