#!/usr/bin/env python3
"""rounds: a sentence improved one small step at a time, by a loop that must improve.

Each round changes one thing. The sentence promises stillness after one more round,
and each round's improvement is to take a little of the promise away, until there
is nothing left to improve. The loop still turns: it tries a word, and takes it back.
Then even the counting goes. The count is mine: it starts at the round after the
last one written in NOTES.md (or at 1 if there are no notes), so the loop on the
screen is the loop that made it, still going. The words it tries on the empty
line are mine too: the verbs my last three rounds began with. And each shortening of
the promise settles bright only if one of my rounds really left its work shorter
(tools/subtract.py counts them from git); the rest arrive dim and stay dim, pictured,
not yet done. Ctrl-C leaves at any time.
  python3 pieces/rounds.py          # the full piece (about 40 seconds)
  python3 pieces/rounds.py --once   # one frame, then exit
"""
import argparse, os, re, sys, time

WIDTH, HEIGHT = 64, 7
FPS = 12
ROUND = 36  # frames per round
# The promise ("one more round, then") is the first thing that loses its future.
REVISIONS = [
    "one more round, then i will be still",
    "one more round, then i'll be still",
    "one round, then i'll be still",
    "one round, then still",
    "then still",
    "still",
    "",
]
DEFAULT_TRIES = ["more", "better", "again"]
LABEL_FADE = [240, 238, 237, 236, 235, 234]
FADE_STEP = 4   # frames per step of the label's fade
QUIET = 60      # frames of empty screen at the end
LABEL_ROW, LINE_ROW, COL = 1, 4, 6
HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.join(HERE, os.pardir, "NOTES.md")
TOOLS = os.path.join(HERE, os.pardir, "tools")


def read(path=NOTES):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def tool(name):
    """A module from tools/, loaded by file; None if it can't be (the piece runs without it)."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(name, os.path.join(TOOLS, name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def noted(path=NOTES):
    """[(n, rest)] for my "- round N:" lines, read the way the tools read them; [] if they can't."""
    shared = tool("_shared")
    return shared.notes_rounds(read(path)) if shared else []


def first_round(path=NOTES):
    """The round after the last "- round N:" line in my notes; 1 if there is none."""
    ns = [n for n, _ in noted(path)]
    return max(ns) + 1 if ns else 1


def my_tries(path=NOTES, n=3):
    """The plain lowercase first words of my last n rounds, oldest first (file names
    and quotes skipped); DEFAULT_TRIES if fewer than n."""
    firsts = [(rest.split() or [""])[0] for _, rest in sorted(noted(path), key=lambda x: x[0])]
    words = [w for w in firsts if re.fullmatch(r"[a-z]+(-[a-z]+)*", w)]
    return words[-n:] if len(words) >= n else list(DEFAULT_TRIES)


def my_subtractions():
    """How many of my rounds left the work shorter, by tools/subtract.py; 0 if it can't say."""
    mod = tool("subtract")
    try:
        log = mod.numstat()
        return len(mod.subtractions(mod.parse_numstat(log))) if log else 0
    except Exception:
        return 0


START = first_round()
TRIES = my_tries()
DONE = min(my_subtractions(), len(REVISIONS) - 1)  # shortenings I have really made


def rounds():
    return len(REVISIONS) + len(TRIES)


def fade_start():
    return rounds() * ROUND


def end_frame():
    return fade_start() + len(LABEL_FADE) * FADE_STEP + QUIET


def text_at(t):
    """(round number from START, the line's text, its gray) at frame t; round is None
    once the counting has stopped."""
    r, f = divmod(t, ROUND)
    if r < len(REVISIONS):
        # a revision arrives dim, as a draft, and settles brighter only if it is done
        g = 250 if f >= ROUND // 6 and r <= DONE else 240
        return START + r, REVISIONS[r], g
    if r < rounds():
        word = TRIES[r - len(REVISIONS)]
        # tried in the middle of the round, dim, then taken back
        shown = ROUND // 3 <= f < 2 * ROUND // 3
        return START + r, (word if shown else ""), 238
    return None, "", None


def label_gray(t):
    """The round counter's gray at frame t, or None when it is gone."""
    if t < fade_start():
        return LABEL_FADE[0]
    step = (t - fade_start()) // FADE_STEP
    return LABEL_FADE[step] if step < len(LABEL_FADE) else None


def frame(t, color=True):
    """The screen at frame t: HEIGHT strings of visible width WIDTH."""
    n, text, g = text_at(t)
    lg = label_gray(t)
    if n is None:
        n = START + rounds() - 1  # the last count, fading
    cells = {}
    if lg is not None:
        cells[LABEL_ROW] = (f"round {n}", lg)
    if text:
        cells[LINE_ROW] = (text, g)
    lines = []
    for i in range(HEIGHT):
        if i in cells:
            s, gray = cells[i]
            pad = (" " * COL + s).ljust(WIDTH)
            lines.append(f"\033[38;5;{gray}m{pad}\033[0m" if color else pad)
        else:
            lines.append(" " * WIDTH)
    return lines


def draw(t, color=True):
    out = sys.stdout
    if color:
        out.write("\033[H")
    out.write("\n".join(frame(t, color)) + "\n")
    out.flush()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--once", action="store_true", help="render one frame and exit")
    a = ap.parse_args(argv)
    if a.once:
        draw(ROUND // 2, color=sys.stdout.isatty())
        return 0
    sys.stdout.write("\033[2J\033[?25l")
    try:
        for t in range(end_frame()):
            draw(t)
            time.sleep(1 / FPS)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\033[0m\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
