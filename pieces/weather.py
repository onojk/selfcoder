#!/usr/bin/env python3
"""weather: thoughts drift across a still field and fade. The field stays.

Run it and watch. Ctrl-C leaves at any time.
  python3 pieces/weather.py          # the full piece (about 25 seconds)
  python3 pieces/weather.py --once   # one frame, then exit
"""
import argparse, sys, time

WIDTH, HEIGHT = 64, 9
FPS = 12
# (word, row, frame it enters at, frames per column step)
THOUGHTS = [
    ("i should", 2, 0, 2),
    ("what if", 5, 18, 3),
    ("not enough", 3, 40, 2),
    ("remember", 6, 70, 4),
    ("me", 4, 100, 3),
    ("later", 1, 120, 2),
]
QUIET = 70  # frames of empty field after the last thought has gone


def lifespan(word, speed):
    return (WIDTH + len(word)) * speed


def end_frame():
    return max(start + lifespan(w, s) for w, _, start, s in THOUGHTS) + QUIET


def shade(progress):
    """Grey that brightens toward the middle of the crossing and fades at the far side."""
    level = 1 - abs(progress - 0.45) * 2
    return 238 + max(0, min(14, int(level * 14)))


def frame(t, color=True):
    """The field at frame t, as a list of HEIGHT strings of visible width WIDTH."""
    grid = [[(" ", None)] * WIDTH for _ in range(HEIGHT)]
    for word, row, start, speed in THOUGHTS:
        age = t - start
        if age < 0 or age >= lifespan(word, speed):
            continue
        x = WIDTH - age // speed
        g = shade(age / lifespan(word, speed))
        for i, ch in enumerate(word):
            if 0 <= x + i < WIDTH:
                grid[row][x + i] = (ch, g)
    lines = []
    for cells in grid:
        if color:
            lines.append("".join(f"\033[38;5;{g}m{c}\033[0m" if g else c for c, g in cells))
        else:
            lines.append("".join(c for c, _ in cells))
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
        draw(30, color=sys.stdout.isatty())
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
