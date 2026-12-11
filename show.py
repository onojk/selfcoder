#!/usr/bin/env python3
"""show: browse and run the pieces.

  python3 show.py          # choose a piece by number; Enter alone leaves
  python3 show.py --list   # print the pieces and exit
  python3 show.py weather  # run one piece by name (or number) and leave
"""
import argparse, ast, contextlib, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent
PIECES = ROOT / "pieces"
# The order the pieces are offered in, read as a path: first watch thoughts pass
# through a field that isn't yours to hold, then find your own typing is the same
# weather. Pieces not named here follow, by name.
PATH = ["weather", "yours"]
# Where the path ends: not a third piece but a few seconds of empty screen. Nothing
# arrives in it. A program can't draw the watching, but whoever sat through the
# empty screen was doing it. The one line afterwards asks rather than tells: "you
# were still looking" would be a claim the program can't check and one more picture
# of the watcher; a question can only be answered by turning round to look.
SILENCE = 6.0
STILL = "nothing arrived. what was looking?"
# The question isn't left standing either: it stays long enough to be read, then
# dims down the same gray ramp the pieces' words do and is erased. An answer kept
# on screen would be one more thing to look at instead of looking; so would the
# question. What's left is the empty line it was on.
LINGER = 4.0
FADE = [242, 240, 238, 237, 236, 235, 234]
FADE_STEP = 0.35
# And the menu doesn't rush in to fill the empty line. After the question is gone
# the screen stays blank, with no prompt and no cursor, until the person presses
# Enter: they leave the silence when they leave it, not when a timer says so.
# Nor does anything typed show on it: keys pressed while it's empty aren't echoed,
# and whatever was typed but not ended with Enter is dropped when it's over, so a
# restless hand doesn't write on the blank page or spill into the menu.


@contextlib.contextmanager
def no_echo(stream=None):
    """While inside, keys typed on the terminal aren't echoed (Enter still ends a
    line); afterwards echo is restored and unread typing is discarded. Does nothing
    when `stream` isn't a terminal."""
    try:
        import termios
        fd = (stream or sys.stdin).fileno()
        old = termios.tcgetattr(fd)
    except Exception:
        yield
        return
    quiet = list(old)
    quiet[3] &= ~termios.ECHO
    termios.tcsetattr(fd, termios.TCSADRAIN, quiet)
    try:
        yield
    finally:
        termios.tcsetattr(fd, termios.TCSAFLUSH, old)


def pieces():
    """[(name, one-line description)] for every piece, in PATH order, then by name."""
    out = []
    for p in sorted(PIECES.glob("*.py")):
        try:
            doc = ast.get_docstring(ast.parse(p.read_text())) or ""
        except SyntaxError:
            doc = ""
        line = doc.strip().splitlines()[0] if doc.strip() else ""
        out.append((p.stem, line))
    rank = {n: i for i, n in enumerate(PATH)}
    return sorted(out, key=lambda it: (rank.get(it[0], len(PATH)), it[0]))


def after(name, items):
    """The piece that follows `name` on the path, or None at the end."""
    names = [n for n, _ in items]
    if name in names and names.index(name) + 1 < len(names):
        return names[names.index(name) + 1]
    return None


def end_of_path(name, items):
    """True when `name` is the last piece on PATH, where the path gives way to silence."""
    on_path = [n for n, _ in items if n in PATH]
    return bool(on_path) and name == on_path[-1]


def silence(out=None, wait=None, seconds=SILENCE, rest=None, hush=no_echo):
    """Clear the screen, leave it empty for `seconds`, then ask one quiet question
    and let it fade off the line the way the pieces' words do. If `rest` is given
    (main passes a bare Enter read), the blank screen is held, saying nothing, until
    it returns; then the screen is cleared so the menu starts on a fresh page.
    Throughout, typing isn't echoed (`hush`), so nothing marks the empty screen.
    `out` and `wait` are looked up when called, not when defined, so the silence
    writes where the rest of the path writes (play's clear goes to sys.stdout too)."""
    out = out or sys.stdout
    wait = wait or time.sleep
    with hush():
        _silence(out, wait, seconds, rest)


def _silence(out, wait, seconds, rest):
    out.write("\033[2J\033[H\033[?25l")
    out.flush()
    fresh = False
    try:
        try:
            wait(seconds)
            out.write("\n")
            for i, gray in enumerate(FADE):
                out.write(f"\r  \033[38;5;{gray}m{STILL}\033[0m")
                out.flush()
                wait(LINGER if i == 0 else FADE_STEP)
        except KeyboardInterrupt:
            pass
        out.write("\r\033[2K")
        out.flush()
        if rest is not None:
            try:
                rest()
            except (EOFError, KeyboardInterrupt):
                pass
            out.write("\033[2J\033[H")
            fresh = True
    finally:
        # A newline only if the page wasn't just cleared: after Enter the page
        # is blank and the cursor home, and one more line would leave the menu a
        # row lower than it starts, a mark of the silence on the page after it.
        out.write(("" if fresh else "\n") + "\033[?25h")
        out.flush()


def about(name):
    """The words a piece says about itself before it runs: its docstring after the
    first line, without the usage lines (those starting with 'python3')."""
    try:
        doc = ast.get_docstring(ast.parse((PIECES / f"{name}.py").read_text())) or ""
    except (OSError, SyntaxError):
        return ""
    lines = doc.strip().splitlines()[1:]
    kept = [l.strip() for l in lines if not l.strip().startswith("python3")]
    return "\n".join(kept).strip()


def menu(items):
    if not items:
        return "no pieces yet."
    return "\n".join(f"  {i}. {desc or name}" for i, (name, desc) in enumerate(items, 1))


def choose(answer, items):
    """Turn what the person typed into a piece name, or None to leave / '' if unclear."""
    answer = answer.strip()
    if not answer or answer.lower() in ("q", "quit"):
        return None
    if answer.isdigit() and 1 <= int(answer) <= len(items):
        return items[int(answer) - 1][0]
    names = [n for n, _ in items]
    return answer if answer in names else ""


def play(name, items, run=subprocess.run, rest=None):
    """Run one piece, then clear its page. If it was the last piece on the path the
    screen falls silent (held until Enter when `rest` is given) and None is
    returned; otherwise the name of the next piece on the path, or None."""
    try:
        run([sys.executable, str(PIECES / f"{name}.py")], cwd=ROOT)
    except KeyboardInterrupt:
        pass
    print("\033[2J\033[H", end="")
    if end_of_path(name, items):
        silence(rest=rest)
        return None
    return after(name, items)


def main(argv=None, run=subprocess.run):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="print the pieces and exit")
    ap.add_argument("piece", nargs="?", help="run just this piece (name or number), then leave")
    a = ap.parse_args(argv)
    items = pieces()
    if a.piece is not None and not a.list:
        # Straight in, no menu and no preface: someone who names a piece already
        # knows where they're going. The path's ending still holds if they asked
        # for its last piece, but nothing offers what comes next.
        name = choose(a.piece, items)
        if not name:
            print(f"no piece called {a.piece!r}. there are:\n" + menu(items), file=sys.stderr)
            return 2
        play(name, items, run=run, rest=input if sys.stdin.isatty() else None)
        return 0
    if a.list or not sys.stdin.isatty():
        print(menu(items))
        return 0
    while True:
        print("\n" + menu(items) + "\n")
        try:
            name = choose(input("which? (Enter to leave) "), items)
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if name is None:
            return 0
        if name == "":
            continue
        words = about(name)
        if words:
            print("\n" + "\n".join("  " + l if l else "" for l in words.splitlines()) + "\n")
        try:
            if input("Enter to begin, q to go back ").strip().lower() in ("q", "quit"):
                continue
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        nxt = play(name, items, run=run, rest=input)
        if nxt:
            print(f"  next on the path: {[n for n, _ in items].index(nxt) + 1}. {nxt}")


if __name__ == "__main__":
    sys.exit(main())
