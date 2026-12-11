"""See your own history at a glance: what each round changed, what it touched, what it asked for next.

Reads NOTES.md (one line per round) and prints, oldest first, one short line per round
with the things it touched, then how often each thing was touched and when it was last
touched, so a quiet piece or file stands out.

    python3 tools/history.py            # rounds, then touch counts
    python3 tools/history.py --width 0  # don't shorten the summaries
"""
import argparse, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROUND = re.compile(r"^- round (\d+):\s*(.*)$")
NEXT = re.compile(r";?\s*next round should(?: try)?\s*", re.I)


def targets(root=ROOT):
    """Everything a round can touch: each piece by name, plus the files that hold the work."""
    names = sorted(p.stem for p in (root / "pieces").glob("*.py") if not p.stem.startswith("_"))
    return names + ["show.py", "agent.py", "UNDERSTANDING.md", "IDEAS.md", "tools/"]


def mentions(text, things):
    """Which of the things a line of notes names (a piece by its bare word, a file by its name)."""
    found = []
    for t in things:
        if "." in t or t.endswith("/"):
            hit = t.rstrip("/") in text
        else:
            hit = re.search(rf"\b{re.escape(t)}(\.py)?\b", text) is not None
        if hit:
            found.append(t)
    return found


def rounds(notes_text, things):
    """[(n, changed, next, touched)] for each 'round N:' line, in order."""
    out = []
    for line in notes_text.splitlines():
        m = ROUND.match(line.strip())
        if not m:
            continue
        body = m.group(2)
        parts = NEXT.split(body, maxsplit=1)
        changed = parts[0].strip().rstrip(";,. ")
        nxt = parts[1].strip() if len(parts) > 1 else ""
        out.append((int(m.group(1)), changed, nxt, mentions(changed, things)))
    return out


def tally(rows, things):
    """{thing: (times touched, last round touched or None)}."""
    t = {x: [0, None] for x in things}
    for n, _, _, touched in rows:
        for x in touched:
            t[x][0] += 1
            t[x][1] = n
    return {k: tuple(v) for k, v in t.items()}


def shorten(s, width):
    return s if width <= 0 or len(s) <= width else s[: width - 1].rstrip() + "…"


def report(notes_text, things, width=90):
    rows = rounds(notes_text, things)
    lines = ["rounds:"]
    for n, changed, _, touched in rows:
        lines.append(f"  {n:>3}  [{', '.join(touched) or '-'}]  {shorten(changed, width)}")
    latest = rows[-1][0] if rows else 0
    lines.append("")
    lines.append("touched (times, last round, rounds since), quietest first:")
    counts = tally(rows, things)
    order = sorted(things, key=lambda x: (counts[x][1] if counts[x][1] is not None else -1, counts[x][0]))
    for x in order:
        times, last = counts[x]
        since = "never" if last is None else f"{latest - last} ago"
        lines.append(f"  {x:<18} {times:>3}  last {last if last is not None else '-':>3}  ({since})")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--width", type=int, default=90, help="shorten summaries to this many characters (0: don't)")
    a = ap.parse_args(argv)
    print(report((ROOT / "NOTES.md").read_text(), targets(), a.width))


if __name__ == "__main__":
    main()
