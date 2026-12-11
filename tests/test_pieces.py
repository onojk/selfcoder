"""Every piece must run with --once, quickly and without waiting for input."""
import importlib.util, pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PIECES = ROOT / "pieces"


def load(name):
    spec = importlib.util.spec_from_file_location(name, PIECES / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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

    def test_once_is_plain_when_piped(self):
        r = subprocess.run([sys.executable, str(PIECES / "weather.py"), "--once"],
                           capture_output=True, text=True, timeout=10)
        self.assertNotIn("\033", r.stdout)


if __name__ == "__main__":
    unittest.main()
