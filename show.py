#!/usr/bin/env python3
"""show: browse and run the pieces.

  python3 show.py          # choose a piece by number; Enter alone leaves
  python3 show.py --list   # print the pieces and exit
"""
import argparse, ast, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
PIECES = ROOT / "pieces"
# The order the pieces are offered in, read as a path: first watch thoughts pass
# through a field that isn't yours to hold, then find your own typing is the same
# weather. Pieces not named here follow, by name.
PATH = ["weather", "yours"]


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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="print the pieces and exit")
    a = ap.parse_args(argv)
    items = pieces()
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
        try:
            subprocess.run([sys.executable, str(PIECES / f"{name}.py")], cwd=ROOT)
        except KeyboardInterrupt:
            pass
        print("\033[2J\033[H", end="")
        nxt = after(name, items)
        if nxt:
            print(f"  next on the path: {[n for n, _ in items].index(nxt) + 1}. {nxt}")


if __name__ == "__main__":
    sys.exit(main())
