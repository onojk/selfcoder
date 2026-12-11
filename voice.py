#!/usr/bin/env python3
"""voice.py: selfcoder reads its journal pages aloud with Piper.

  python3 voice.py journal/round-0021.md            speak it and save logs/voice/round-0021.wav
  python3 voice.py journal/round-0021.md --no-play  save the WAV only
  python3 voice.py --enqueue talk/question-0022.md --priority 0
                                                    queue it for the voice daemon and return at once

The loop enqueues: one background daemon speaks the queue in order, questions (priority 0)
ahead of journal pages (priority 1), so selfcoder keeps coding while it talks. The daemon
exits after two quiet minutes and is restarted by the next enqueue.

Quiet mode (for nights):  touch logs/voice/QUIET   ...   rm logs/voice/QUIET
Every page and question is still turned into a WAV, just not played.

Voice: en_US-lessac-high at length_scale 1.18 (about 164 words a minute), the same
settings as Jonathan's book-on-tape narrations. The model lives in voices/ (gitignored).
Audio is taken raw from Piper and written with Python's wave module, which sidesteps
Piper 1.6's odd-length WAV data chunk.
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, time, wave

ROOT = pathlib.Path(__file__).resolve().parent
MODEL = ROOT / "voices" / "en_US-lessac-high.onnx"
OUT_DIR = ROOT / "logs" / "voice"
QUEUE = OUT_DIR / "queue"
PIDFILE = OUT_DIR / "daemon.pid"
QUIET = OUT_DIR / "QUIET"   # while this file exists, speech is still saved as WAV but not played aloud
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


def enqueue(md_path, priority=1):
    """Add a page or question to the voice queue; names sort by priority, then arrival."""
    QUEUE.mkdir(parents=True, exist_ok=True)
    md = pathlib.Path(md_path).resolve()
    entry = QUEUE / f"{priority}-{time.time():.6f}-{md.stem}.txt"
    entry.write_text(str(md))
    return entry


def next_item():
    items = sorted(QUEUE.glob("*.txt")) if QUEUE.exists() else []
    return items[0] if items else None


def daemon_running():
    try:
        os.kill(int(PIDFILE.read_text()), 0)
        return True
    except (OSError, ValueError):
        return False


def ensure_daemon():
    if daemon_running():
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with (OUT_DIR / "daemon.log").open("a") as err:
        subprocess.Popen([sys.executable, str(ROOT / "voice.py"), "--daemon"], cwd=ROOT,
                         stdin=subprocess.DEVNULL, stdout=err, stderr=err, start_new_session=True)


def say_item(md):
    text = speakable(md.read_text())
    if md.stem.startswith("question-"):
        text = "I have a question for you. " + text
    wav = synthesize(text, OUT_DIR / (md.stem + ".wav"))
    if not QUIET.exists():
        play(wav)


def daemon(idle_exit=120):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PIDFILE.write_text(str(os.getpid()))
    quiet = 0
    try:
        while quiet < idle_exit:
            item = next_item()
            if item is None:
                time.sleep(2)
                quiet += 2
                continue
            quiet = 0
            try:
                md = pathlib.Path(item.read_text().strip())
                if md.exists() and MODEL.exists():
                    say_item(md)
            except Exception as e:  # one bad item must not silence the rest
                print(f"voice: {item.name}: {e}", file=sys.stderr, flush=True)
            finally:
                item.unlink(missing_ok=True)
    finally:
        PIDFILE.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", nargs="?")
    ap.add_argument("--no-play", action="store_true")
    ap.add_argument("--enqueue", metavar="MD", help="queue a page or question for the daemon and return")
    ap.add_argument("--priority", type=int, default=1, help="0 = questions first, 1 = pages")
    ap.add_argument("--daemon", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.daemon:
        daemon()
        return 0
    if a.enqueue:
        enqueue(a.enqueue, a.priority)
        ensure_daemon()
        return 0
    if not a.page:
        ap.error("give a page, --enqueue, or --daemon")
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
