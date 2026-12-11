#!/usr/bin/env python3
"""voice.py: selfcoder reads its journal pages aloud with Piper.

  python3 voice.py journal/round-0021.md            speak it and save logs/voice/round-0021.wav
  python3 voice.py journal/round-0021.md --no-play  save the WAV only

Voice: en_US-lessac-high at length_scale 1.18 (about 164 words a minute), the same
settings as Jonathan's book-on-tape narrations. The model lives in voices/ (gitignored).
Audio is taken raw from Piper and written with Python's wave module, which sidesteps
Piper 1.6's odd-length WAV data chunk.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys, wave

ROOT = pathlib.Path(__file__).resolve().parent
MODEL = ROOT / "voices" / "en_US-lessac-high.onnx"
OUT_DIR = ROOT / "logs" / "voice"
LENGTH_SCALE = 1.18


def speakable(markdown):
    """Turn a markdown page into plain text that reads well aloud."""
    text = re.sub(r"```.*?```", " ", markdown, flags=re.S)          # code blocks are not for the ear
    text = re.sub(r"`([^`]*)`", r"\1", text)                        # inline code keeps its words
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)               # images
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)            # links keep their words
    text = re.sub(r"^\s{0,3}#{1,6}\s*(.+?)\s*#*\s*$", r"\1.", text, flags=re.M)  # headings become sentences
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.M)            # bullets
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)                # quotes
    text = re.sub(r"(\*\*|__|\*|_)(\S.*?\S|\S)\1", r"\2", text)     # emphasis
    text = re.sub(r"^\s*([-*_]\s*){3,}$", " ", text, flags=re.M)    # rules
    text = re.sub(r"\.\.+", ".", text)
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    return "\n\n".join(p for p in paras if p)


def word_count(markdown):
    return len(speakable(markdown).split())


def synthesize(text, wav_path, model=MODEL):
    piper = shutil.which("piper") or str(pathlib.Path.home() / ".local" / "bin" / "piper")
    rate = json.loads(pathlib.Path(str(model) + ".json").read_text())["audio"]["sample_rate"]
    raw = subprocess.run([piper, "-m", str(model), "--output-raw", "--length-scale", str(LENGTH_SCALE)],
                         input=text.encode(), capture_output=True, check=True).stdout
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(raw[: len(raw) // 2 * 2])
    return wav_path


def play(wav_path):
    player = shutil.which("paplay") or shutil.which("aplay")
    if player:
        subprocess.run([player, str(wav_path)], check=False)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--no-play", action="store_true")
    a = ap.parse_args(argv)
    page = pathlib.Path(a.page)
    if not MODEL.exists():
        print(f"no voice model at {MODEL}; skipping", file=sys.stderr)
        return 0
    wav = synthesize(speakable(page.read_text()), OUT_DIR / (page.stem + ".wav"))
    print(f"spoke {page} -> {wav}")
    if not a.no_play:
        play(wav)
    return 0


if __name__ == "__main__":
    sys.exit(main())
