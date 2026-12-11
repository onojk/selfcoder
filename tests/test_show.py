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
        self.assertEqual(names, sorted(p.stem for p in (ROOT / "pieces").glob("*.py")))
        self.assertIn("weather", names)

    def test_choose(self):
        items = [("a", "first"), ("b", "second")]
        self.assertEqual(self.s.choose("2", items), "b")
        self.assertEqual(self.s.choose("a", items), "a")
        self.assertIsNone(self.s.choose("", items))
        self.assertIsNone(self.s.choose("q", items))
        self.assertEqual(self.s.choose("9", items), "")
        self.assertEqual(self.s.choose("nope", items), "")

    def test_list_runs_without_waiting(self):
        r = subprocess.run([sys.executable, str(ROOT / "show.py"), "--list"], cwd=ROOT,
                           capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("weather", r.stdout)


if __name__ == "__main__":
    unittest.main()
