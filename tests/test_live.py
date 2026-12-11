import io, json, pathlib, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import live  # noqa: E402

EVENTS = [
    {"type": "round", "n": 11, "at": "04:30:00"},
    {"type": "assistant", "message": {"content": [
        {"type": "text", "text": "Reading the goal."},
        {"type": "tool_use", "name": "Read", "input": {"file_path": "GOAL.md"}}]}},
    {"type": "user", "message": {"content": [
        {"type": "tool_result", "content": [{"type": "text", "text": "1\t# Goal\n2\tline two"}]}]}},
    {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Edit", "input": {"file_path": "x.py", "old_string": "a = 1", "new_string": "a = 2"}},
        {"type": "tool_use", "name": "Bash", "input": {"command": "python3 -m unittest"}}]}},
    {"type": "result", "duration_ms": 42000, "num_turns": 7, "result": "done"},
]


class Live(unittest.TestCase):
    def render(self, lines):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "stream.jsonl"
            p.write_text("\n".join(lines) + "\n")
            buf, old = io.StringIO(), sys.stdout
            sys.stdout = buf
            try:
                self.assertEqual(live.main(["--once", "--file", str(p)]), 0)
            finally:
                sys.stdout = old
            return buf.getvalue()

    def test_shows_everything(self):
        text = self.render([json.dumps(e) for e in EVENTS])
        for want in ("ROUND 11", "Reading the goal.", "read   GOAL.md", "# Goal",
                     "- a = 1", "+ a = 2", "$ python3 -m unittest", "finished in 42s, 7 turns"):
            self.assertIn(want, text)

    def test_survives_junk(self):
        text = self.render(["not json", "[1,2]", json.dumps({"type": "mystery"})])
        self.assertIn("not json", text)

    def test_missing_file_is_fine(self):
        self.assertEqual(live.main(["--once", "--file", "/nonexistent/stream.jsonl"]), 0)


if __name__ == "__main__":
    unittest.main()
