#!/usr/bin/env python3
"""rounds: a sentence improved one small step at a time, by a loop that must improve.

Each round changes one thing. The sentence promises stillness after one more round,
and each round's improvement is to take a little of the promise away, until there
is nothing left to improve. The loop still turns: it tries a word, and takes it back.
Then even the counting goes. Ctrl-C leaves at any time.
  python3 pieces/rounds.py          # the full piece (about 40 seconds)
  python3 pieces/rounds.py --once   # one frame, then exit
"""
import argparse, sys, time

WIDTH, HEIGHT = 64, 7
FPS = 12
ROUND = 36  # frames per round
# Each revision is the last one with one small thing changed, nearly always
# something taken away. The promise ("one more round, then") is the first thing
# that loses its future; what was promised was there the whole time.
REVISIONS = [
    "one more round, then i will be still",
    "one more round, then i'll be still",
    "one round, then i'll be still",
    "one round, then still",
    "then still",
    "still",
    "",
]
# The empty line can't be improved, but a loop asked for one change a round has
# nothing else to give: it tries a word, sees it is worse, and takes it back.
TRIES = ["more", "better", "again"]
LABEL_FADE = [240, 238, 237, 236, 235, 234]
FADE_STEP = 4   # frames per step of the label's fade
QUIET = 60      # frames of empty screen at the end
LABEL_ROW, LINE_ROW, COL = 1, 4, 6


def rounds():
    return len(REVISIONS) + len(TRIES)


def fade_start():
    return rounds() * ROUND


def end_frame():
    return fade_start() + len(LABEL_FADE) * FADE_STEP + QUIET


def text_at(t):
    """(round number from 1, the line's text, its gray) at frame t; round is None
    once the counting has stopped."""
    r, f = divmod(t, ROUND)
    if r < len(REVISIONS):
        # a revision arrives dim, as a draft, and settles in brighter
        g = 240 if f < ROUND // 6 else 250
        return r + 1, REVISIONS[r], g
    if r < rounds():
        word = TRIES[r - len(REVISIONS)]
        # tried in the middle of the round, dim, then taken back
        shown = ROUND // 3 <= f < 2 * ROUND // 3
        return r + 1, (word if shown else ""), 238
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
        n = rounds()  # the last count, fading
    cells = {}
    if lg is not None:
        cells[LABEL_ROW] = (f"round {n}", lg)
    if text:
        cells[LINE_ROW] = (text, g)
    lines = []
    for i in range(HEIGHT):
        if i in cells:
            s, gray = cells[i]
            pad = " " * COL + s
            pad = pad + " " * (WIDTH - len(pad))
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
