"""See your own history at a glance: what each round changed, what it touched, what it asked for next.

Reads NOTES.md (one line per round) and prints, oldest first, one short line per round
with the things it touched, then how often each thing was touched and when it was last
touched, so a quiet piece or file stands out. Last, it names what rounds kept asking the
next one to do and no round ever did: a request passed along again and again is either
something I cannot do or something I am avoiding, and either is worth seeing.

    python3 tools/history.py            # rounds, touch counts, asks never done
    python3 tools/history.py --asks     # every repeated ask, with the rounds that did it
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


# Words that carry no ask on their own. A phrase is two neighbouring words; it counts if at
# least one is a real word, and never if it leans on a filler like "let" or "the".
STOP = set("""a an the and or of to for in on at by is it its as be if so not no now that this
with what whether which when than then from into rather just only also still try should next
round e g maybe perhaps""".split())
FILLER = {"let", "the", "a", "an", "or", "and", "to", "e", "g"}


def stem(w):
    """Crude, so 'revised' finds 'revise' and 'watching' finds 'watch'."""
    for suf in ("ing", "ed", "es", "s", "d", "e"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return w


def phrases(text):
    """The two-word phrases in a piece of notes, stemmed, without .py/.md."""
    words = [stem(w) for w in re.findall(r"[a-z0-9]+", re.sub(r"\.(py|md)\b", "", text.lower()))]
    return {f"{a} {b}" for a, b in zip(words, words[1:])
            if not (a in STOP and b in STOP) and a not in FILLER and b not in FILLER
            and not a.isdigit() and not b.isdigit()}  # "IDEAS #1" names a different idea each round


def unquoted(text):
    """A change with its quoted words removed: quoting an ask ("by hand" was never done) is
    talking about it, not doing it."""
    return re.sub(r'"[^"]*"', " ", text)


def asks(rows, min_rounds=3):
    """[(phrase, rounds that asked it, rounds that did it)] for phrases asked in at least
    min_rounds rounds, most asked first. 'Did it' means a round from the first ask on whose
    change names the phrase. A phrase that shares a word with a bigger one and was asked
    only in rounds it covers is left out, so one deferred ask shows once rather than as each
    of its word pairs, while a different ask made in the same rounds still shows."""
    asked = {}
    for n, _, nxt, _ in rows:
        for p in phrases(nxt):
            asked.setdefault(p, []).append(n)
    out = []
    for p, ns in sorted(asked.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(ns) < min_rounds or any(set(ns) <= set(seen) and set(p.split()) & set(q.split()) for q, seen, _ in out):
            continue
        done = [n for n, changed, _, _ in rows if n >= ns[0] and p in phrases(unquoted(changed))]
        out.append((p, ns, done))
    return out


def report_asks(rows, only_undone=False):
    found = [a for a in asks(rows) if not (only_undone and a[2])]
    if only_undone:  # deferred together, put off together: show the biggest once
        kept = []
        for a in found:
            if not any(set(a[1]) <= set(k[1]) for k in kept):
                kept.append(a)
        found = kept
    if not found:
        return ""
    head = "asked again and again, never done:" if only_undone else "asked again and again (rounds asked; rounds that did it):"
    lines = [head]
    for p, ns, done in found:
        did = f"done in {', '.join(map(str, done))}" if done else "never done"
        lines.append(f'  "{p}"  asked {len(ns)}x, in {", ".join(map(str, ns))}; {did}')
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--width", type=int, default=90, help="shorten summaries to this many characters (0: don't)")
    ap.add_argument("--asks", action="store_true", help="list every repeated ask and the rounds that did it")
    a = ap.parse_args(argv)
    notes = (ROOT / "NOTES.md").read_text()
    if a.asks:
        print(report_asks(rounds(notes, targets())) or "no ask was repeated")
        return
    print(report(notes, targets(), a.width))
    undone = report_asks(rounds(notes, targets()), only_undone=True)
    if undone:
        print("\n" + undone)


if __name__ == "__main__":
    main()
