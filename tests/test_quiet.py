"""Quiet mode: speech is still saved as a WAV, but not played aloud."""
import importlib.util, pathlib, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("voice", ROOT / "voice.py")
voice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voice)


class Quiet(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name)
        self.saved = voice.OUT_DIR, voice.QUIET, voice.synthesize, voice.play
        voice.OUT_DIR, voice.QUIET = base, base / "QUIET"
        self.played, self.made = [], []
        voice.synthesize = lambda text, wav: self.made.append(wav) or wav
        voice.play = lambda wav: self.played.append(wav)
        self.page = base / "round-0099.md"
        self.page.write_text("# Hello\n\nA quiet page.")

    def tearDown(self):
        voice.OUT_DIR, voice.QUIET, voice.synthesize, voice.play = self.saved
        self.tmp.cleanup()

    def test_plays_normally(self):
        voice.say_item(self.page)
        self.assertEqual(len(self.made), 1)
        self.assertEqual(len(self.played), 1)

    def test_quiet_saves_but_does_not_play(self):
        voice.QUIET.touch()
        voice.say_item(self.page)
        self.assertEqual(len(self.made), 1)
        self.assertEqual(self.played, [])


if __name__ == "__main__":
    unittest.main()
