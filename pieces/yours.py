#!/usr/bin/env python3
"""yours: what you type rises off the line and fades. None of it stays yours.

Type. Each word you finish (space or Enter) lets go of the line and drifts up
and away. A word you stop typing halfway doesn't wait for you either: after a
moment it leaves on its own. As they rise, words come apart into letters
that no longer say anything; the words that claim an owner (i, me, mine)
come apart first. Left untouched a while, the prompt itself settles dim: the
line is still there with nothing typed, it just stops asking. Once every word has
gone, the line is as it was before the first: the next word is written right
after the prompt again, not where the last one left off. The line was never
any of them. The typing is weather too. Esc or Ctrl-C leaves; so does a long
stillness once the field is empty.
  python3 pieces/yours.py          # type into it
  python3 pieces/yours.py --once   # one frame of a typed line leaving, then exit
"""
import argparse, os, select, sys, time

WIDTH, HEIGHT = 64, 9
FPS = 12
RISE = 6      # frames per row a released word rises
HOLD = 36     # frames an untouched, unfinished word waits before it leaves anyway
QUIET = 120   # frames of empty, untouched field after which the piece ends
PROMPT = "> "
# what the piece types for itself when nobody is there (frame, keys)
# words that claim someone is doing the typing: they leave like the rest, only sooner apart
SELF = {"i", "i'm", "im", "me", "my", "mine", "myself"}
SCRIPT = [(0, "this "), (14, "is "), (24, "mine "), (40, "i am "), (56, "the one typing")]


def lifespan():
    return HEIGHT * RISE  # frames from leaving the line to being gone


def loosen(age, word=""):
    """Spaces between a released word's letters: none at first, then more as it rises.

    Near the line it is still a word, still yours. Higher up the letters drift
    apart, and before it is gone it is only marks, no longer saying anything.
    A word that names an owner ("i", "mine") holds together least: it comes
    apart one row off the line, as if the claim were the thinnest part."""
    start = RISE if word.lower().strip(".,!?") in SELF else lifespan() // 2
    return max(0, (age - start) // RISE)


BRIGHT, DARK = 250, 234  # a word's gray as it leaves the line, and just before it is gone


def shade(age):
    """A released word's gray at `age`: it keeps most of its light low down,
    then sinks toward the dark as it comes apart, nearly gone by the top row.

    The fade is measured against the rows it can actually be seen in, not its
    whole lifespan, so the last glimpse of it is already dim."""
    seen = (HEIGHT - 1) * RISE - 1  # the last age at which it is still on screen
    k = min(1.0, max(0, age) / seen) ** 2
    return BRIGHT - round(k * (BRIGHT - DARK))


# the prompt's gray just after a keystroke, and when long untouched: lit as bright as a word
# leaving the line, settled near the dark but above it. Until round 76 this was 240 -> 236,
# four steps at the dark end of the ramp; Jonathan watched it for half a minute and saw nothing.
PROMPT_LIT, PROMPT_REST = BRIGHT, 238
# Until round 77 it began to settle on the first idle frame, so when the piece opened it dimmed
# in the first five seconds, while the eye was still arriving. Now it stays lit a while first,
# the asking left unanswered, and settles only once the field has been still that long; the
# rest it reaches is held for the last third before the piece ends.
STILL = QUIET // 3   # frames of empty, untouched field before the prompt begins to settle
SETTLE = QUIET // 3  # frames over which it then settles
RESTED = STILL + SETTLE  # idle frames by which it is at rest


def prompt_shade(idle):
    """The prompt's gray after `idle` frames of empty, untouched field.

    A keystroke lights it; it stays lit for STILL frames, as if still asking,
    then, nothing typed, dims to rest over SETTLE frames, but never goes:
    the empty line doesn't need typing to be there, it only stops asking."""
    k = min(1.0, max(0, idle - STILL) / SETTLE)
    return PROMPT_LIT - round(k * (PROMPT_LIT - PROMPT_REST))


class Field:
    """The line you type on, and the words that have left it."""

    def __init__(self):
        self.buf = ""
        self.touched = 0      # frame of the last keystroke
        self.released = []    # [(word, column, frame it let go)]
        self.col = len(PROMPT)  # where on the line the next word is written
        self.busy = 0         # last frame anything was on the field

    def key(self, ch, t):
        self.touched = t
        if ch in (" ", "\n", "\r"):
            self.let_go(t)
        elif ch in ("\x7f", "\b"):
            self.buf = self.buf[:-1]
        elif ch.isprintable():
            self.buf += ch
            if self.col + len(self.buf) >= WIDTH:
                self.let_go(t)

    def let_go(self, t):
        """The word on the line leaves it, from where it was written."""
        if self.buf.strip():
            self.released.append((self.buf, self.col, t))
            self.col += len(self.buf) + 1
            if self.col >= WIDTH - 8:
                self.col = len(PROMPT)
        self.buf = ""

    def tick(self, t):
        """Time passes: an unfinished word left alone goes anyway; gone words are forgotten."""
        if self.buf and t - self.touched >= HOLD:
            self.let_go(t)
        self.released = [r for r in self.released if t - r[2] < lifespan()]
        if not self.empty():
            self.busy = t
        else:
            self.col = len(PROMPT)  # the line keeps no mark of what passed: none of it was the line

    def idle(self, t):
        """Frames the field has been empty and untouched."""
        if not self.empty():
            return 0
        return max(0, t - max(self.touched, self.busy))

    def empty(self):
        return not self.buf and not self.released

    def frame(self, t, color=True):
        """HEIGHT rows of visible width WIDTH; the bottom row is the line you type on."""
        grid = [[(" ", None)] * WIDTH for _ in range(HEIGHT)]
        for word, col, start in self.released:
            age = t - start
            if not 0 <= age < lifespan():
                continue
            row = HEIGHT - 1 - (age // RISE + 1)
            if row < 0:
                continue
            x = col - age // (RISE * 2)  # it drifts a little as it rises
            g = shade(age)  # and dims toward the dark
            gap = loosen(age, word)  # high up, it comes apart into letters
            for i, ch in enumerate(word):
                cx = x + i * (1 + gap)
                if 0 <= cx < WIDTH:
                    grid[row][cx] = (ch, g)
        for i, ch in enumerate(PROMPT):
            grid[HEIGHT - 1][i] = (ch, prompt_shade(self.idle(t)))
        for i, ch in enumerate(self.buf[:WIDTH - self.col]):
            grid[HEIGHT - 1][self.col + i] = (ch, 252)
        out = []
        for cells in grid:
            if color:
                out.append("".join(f"\033[38;5;{g}m{c}\033[0m" if g else c for c, g in cells))
            else:
                out.append("".join(c for c, _ in cells))
        return out


def play(script, until):
    """Run a script of (frame, keys) up to frame `until`; returns the Field."""
    f = Field()
    for t in range(until + 1):
        for at, keys in script:
            if at == t:
                for ch in keys:
                    f.key(ch, t)
        f.tick(t)
    return f


def draw(f, t, color=True):
    if color:
        sys.stdout.write("\033[H")
    sys.stdout.write("\n".join(f.frame(t, color)) + "\n")
    sys.stdout.flush()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--once", action="store_true", help="render one frame and exit")
    a = ap.parse_args(argv)
    if a.once:
        t = 60
        draw(play(SCRIPT, t), t, color=sys.stdout.isatty())
        return 0
    keys, saved = None, None
    if sys.stdin.isatty():
        import termios, tty
        keys = sys.stdin.fileno()
        saved = termios.tcgetattr(keys)
        tty.setcbreak(keys)
    f = Field()
    script = list(SCRIPT) if keys is None else []
    sys.stdout.write("\033[2J\033[?25l")
    try:
        t = 0
        while True:
            for at, ks in script:
                if at == t:
                    for ch in ks:
                        f.key(ch, t)
            f.tick(t)
            draw(f, t)
            if f.empty() and t - f.touched >= QUIET:
                break
            deadline = time.monotonic() + 1 / FPS
            while (left := deadline - time.monotonic()) > 0:
                if keys is None:
                    time.sleep(left)
                    break
                if select.select([keys], [], [], left)[0]:
                    for ch in os.read(keys, 32).decode(errors="ignore"):
                        if ch == "\x1b":
                            return 0
                        f.key(ch, t)
            t += 1
    except KeyboardInterrupt:
        pass
    finally:
        if saved is not None:
            termios.tcsetattr(keys, termios.TCSADRAIN, saved)
        sys.stdout.write("\033[?25h\033[0m\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
