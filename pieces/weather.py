#!/usr/bin/env python3
"""weather: thoughts drift across a still field and fade. The field stays.

Run it and watch. The pleasant thought passes like the hard ones. Late on, the
thought that names the field arrives; it passes like the others. Press any key
to reach for a thought: it slips away faster than it would have gone on its
own, and a while later it comes back. A thought let be crosses once; a thought
reached for returns, and reached for again, returns again.
Press Backspace to push a thought away instead: it is shoved back the way it
came, off the field, and comes straight back in from that same edge. Refusing
a thought is still holding it; pushed, it returns sooner than reached. The
piece ends when the field has been empty a while, so it lasts as long as you
keep reaching or pushing.
Ctrl-C leaves at any time.
  python3 pieces/weather.py          # the full piece (about 50 seconds)
  python3 pieces/weather.py --once   # one frame, then exit
"""
import argparse, os, select, sys, time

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
    # the pleasant one: it feels like arriving, and it is weather like the rest.
    # it drifts no slower, and reached for, it slips away like the others.
    ("at last, peace", 7, 140, 3),
    # after the others have gone, the idea of the stillness arrives.
    # it is weather too: it drifts, fades, and the field outlasts it.
    ("this is the space", 4, 400, 2),
]
LAST_WORD = len(THOUGHTS) - 1  # the thought that names the field
PLEASANT = [w for w, *_ in THOUGHTS].index("at last, peace")  # the thought that feels like arriving
QUIET = 70  # frames of empty field after the last thought has gone
SLIP = 8    # frames a grasped thought takes to slip out of reach
RETURN = 48 # frames after it is reached for that a grasped thought comes back
PUSH_KEYS = (b"\x7f", b"\x08")  # Backspace: push the thought away instead of reaching


def lifespan(word, speed):
    return (WIDTH + len(word)) * speed


def everything(echoes=()):
    """The thoughts that were always coming, then the ones brought back by reaching."""
    return THOUGHTS + list(echoes)


def end_frame(echoes=()):
    """The frame the piece ends at: after the last thought, returned ones too, and QUIET."""
    return max(start + lifespan(w, s) for w, _, start, s in everything(echoes)) + QUIET


def shade(progress):
    """Grey that brightens toward the middle of the crossing and fades at the far side."""
    level = 1 - abs(progress - 0.45) * 2
    return 238 + max(0, min(14, int(level * 14)))


def visible(t, grasped=None, echoes=()):
    """Indices (into everything(echoes)) of thoughts on the field at frame t."""
    grasped = grasped or {}
    out = []
    for i, (word, _, start, speed) in enumerate(everything(echoes)):
        age = t - start
        if 0 <= age < lifespan(word, speed) and not (i in grasped and t - grasped[i] >= SLIP):
            out.append(i)
    return out


def reach(t, grasped, echoes=None):
    """Reach for the newest thought still on the field. Returns its index, or None.

    Reaching doesn't hold it: from here on it only hurries off and dims. But
    if echoes is given, the reach is remembered there: the same word comes
    back on its row RETURN frames later, as bright as before. Let be, a
    thought crosses once; it is the reaching that brings it round again."""
    found = everything(echoes or ())
    free = [i for i in visible(t, grasped, echoes or ()) if i not in grasped]
    if not free:
        return None
    i = max(free, key=lambda i: found[i][2])
    grasped[i] = t
    if echoes is not None:
        word, row, _, speed = found[i]
        echoes.append((word, row, t + RETURN, speed))
    return i


def push(t, grasped, echoes, pushed):
    """Push the newest thought on the field away. Returns its index, or None.

    It is shoved back the way it came and is off the field in SLIP frames,
    which looks like being rid of it. But the push is a grip too: the same
    word comes back in from the edge it was shoved toward the moment it
    leaves, sooner than a thought reached for (RETURN). Refusing a thought
    is still holding it."""
    found = everything(echoes)
    free = [i for i in visible(t, grasped, echoes) if i not in grasped]
    if not free:
        return None
    i = max(free, key=lambda i: found[i][2])
    grasped[i] = t
    pushed.add(i)
    word, row, _, speed = found[i]
    echoes.append((word, row, t + SLIP, speed))
    return i


def kept_up(gesture, span, stop=None):
    """How many thoughts are on the field at each of span frames, if the reader
    makes gesture ("reach", "push", or None to let be) every frame it can,
    or, given stop, every frame it can before stop and never again.

    Kept up, a habit says more than one gesture does. Reaching thins the field
    (fewer thoughts on average while letting be lasts, though not every frame)
    but never lets it finish; pushing crowds it and never lets it empty. Only
    letting be ends."""
    grasped, echoes, pushed, counts = {}, [], set(), []
    for t in range(span):
        counts.append(len(visible(t, grasped, echoes)))
        if stop is not None and t >= stop:
            continue
        if gesture == "reach":
            reach(t, grasped, echoes)
        elif gesture == "push":
            push(t, grasped, echoes, pushed)
    return counts


def after_stopping(gesture, stop):
    """Frames from the reader's last gesture until the piece ends, if gesture
    was made every frame it could be before stop, then never again.

    Stopping always ends the weather, and the habit's cost does not pile up:
    stop early and it ends when letting be would have; stop late, after
    however long, and it ends a few hundred frames on, about the same whether
    the habit ran one let-be run or six. The wait is set by the heaviest thing
    in flight, not the history: the slowest returning thought ("remember")
    crosses once more, then QUIET. Make it slower and the wait grows by just
    its own extra crossing."""
    grasped, echoes, pushed = {}, [], set()
    for t in range(stop):
        if gesture == "reach":
            reach(t, grasped, echoes)
        elif gesture == "push":
            push(t, grasped, echoes, pushed)
    return max(0, end_frame(echoes) - stop)


def frame(t, color=True, grasped=None, echoes=(), pushed=()):
    """The field at frame t, as a list of HEIGHT strings of visible width WIDTH.

    grasped maps thought index -> frame it was reached for (or pushed);
    pushed holds the ones pushed away; echoes are the thoughts reaching and
    pushing have brought back."""
    grasped = grasped or {}
    found = everything(echoes)
    grid = [[(" ", None)] * WIDTH for _ in range(HEIGHT)]
    for i in visible(t, grasped, echoes):
        word, row, start, speed = found[i]
        age = t - start
        x = WIDTH - age // speed
        g = shade(age / lifespan(word, speed))
        # a reach acts from its own frame on; before it, the thought drifted
        # as if it never would be reached (the past is not rewritten by a grab)
        if i in grasped and t >= grasped[i]:
            since = t - grasped[i]
            # reached for, it hurries on away from the hand; pushed, it is
            # shoved back the way it came
            x += since * 3 if i in pushed else -since * 3
            g = max(236, g - since * 2)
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


def draw(t, color=True, grasped=None, echoes=(), pushed=()):
    out = sys.stdout
    if color:
        out.write("\033[H")
    out.write("\n".join(frame(t, color, grasped, echoes, pushed)) + "\n")
    out.flush()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--once", action="store_true", help="render one frame and exit")
    a = ap.parse_args(argv)
    if a.once:
        draw(30, color=sys.stdout.isatty())
        return 0
    keys, saved = None, None
    if sys.stdin.isatty():
        import termios, tty
        keys = sys.stdin.fileno()
        saved = termios.tcgetattr(keys)
        tty.setcbreak(keys)
    grasped, echoes, pushed = {}, [], set()
    sys.stdout.write("\033[2J\033[?25l")
    try:
        t = -1
        while (t := t + 1) < end_frame(echoes):  # each reach may push the end further off
            draw(t, grasped=grasped, echoes=echoes, pushed=pushed)
            if keys is None:
                time.sleep(1 / FPS)
                continue
            deadline = time.monotonic() + 1 / FPS
            while (left := deadline - time.monotonic()) > 0:
                if select.select([keys], [], [], left)[0]:
                    if os.read(keys, 32) in PUSH_KEYS:
                        push(t, grasped, echoes, pushed)
                    else:
                        reach(t, grasped, echoes)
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
