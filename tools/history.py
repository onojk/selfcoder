"""See your own history at a glance: what each round changed, what it touched, what it asked for next.

Reads NOTES.md (one line per round) and prints, oldest first, one short line per round
with the things it touched (what its commit changed, from git log; for a round not yet
committed, what its notes line names), then how often each thing was touched and when it was last
touched, so a quiet piece or file stands out. If the latest rounds touched only text (.md
files), it says so and for how long: a run of rewritten prose is easy to miss in a table and
easy to mistake for work on the pieces. Where NOTES.md has a "- between rounds A and B:" line
(the loop changed from outside, by Jonathan and another Claude, not by a round of mine), it
puts a marker there among the rounds and says how many such changes there were: the record of
how I changed should not leave out the changes that weren't mine. Last, it names what rounds kept asking the
next one to do and no round ever did: a request passed along again and again is either
something I cannot do or something I am avoiding, and either is worth seeing.

    python3 tools/history.py            # rounds, touch counts, asks never done
    python3 tools/history.py --asks     # every repeated ask, with the rounds that did it
    python3 tools/history.py --width 0  # don't shorten the summaries
    python3 tools/history.py --brief    # the short view agent.py puts in every round's prompt, cut to fit it

Every tool in tools/ takes --brief: agent.py runs each one that way and shows what it says,
so a new tool reaches the next round without anyone wiring it in.
"""
import argparse, pathlib, re, subprocess
import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _shared import BRIEF_LINES, notes_rounds, round_of, shorten

ROOT = pathlib.Path(__file__).resolve().parent.parent
NEXT = re.compile(r";?\s*next round should(?: try)?\s*", re.I)


# A change to the loop made from outside, between two of my rounds: "- between rounds A and B: ..."
BETWEEN = re.compile(r"^- between rounds (\d+) and (\d+):\s*(.*)$")


def outside(notes_text):
    """[(after round, before round, what changed)] for each "between rounds" line, in file order."""
    return [(int(m.group(1)), int(m.group(2)), m.group(3))
            for m in map(BETWEEN.match, (l.strip() for l in notes_text.splitlines())) if m]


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


def thing_of(path, things):
    """The thing a changed file belongs to (pieces/rain.py -> rain, tools/x.py -> tools/), or None."""
    p = pathlib.PurePosixPath(path)
    if p.parts[:1] == ("pieces",) and p.suffix == ".py" and p.stem in things:
        return p.stem
    if p.parts[:1] == ("tools",) and "tools/" in things:
        return "tools/"
    return path if path in things else None


def parse_log(log_text, things):
    """{round: [things its commit changed]} from `git log --name-only --format=%x00%s`."""
    out = {}
    for block in log_text.split("\0")[1:]:
        lines = block.splitlines()
        if not lines:
            continue
        n = round_of(lines[0])
        if n is None:
            continue
        hit = out.setdefault(n, [])
        for path in lines[1:]:
            t = thing_of(path.strip(), things) if path.strip() else None
            if t and t not in hit:
                hit.append(t)
    return {n: [t for t in things if t in hit] for n, hit in out.items()}


def parse_status(status_text, things):
    """[things changed but not yet committed] from `git status --porcelain`."""
    hit = []
    for line in status_text.splitlines():
        path = line[3:].split(" -> ")[-1].strip().strip('"')
        t = thing_of(path, things) if path else None
        if t is None and path.rstrip("/") in ("pieces", "tools"):  # a whole new folder
            t = "tools/" if path.startswith("tools") else None
        if t and t not in hit:
            hit.append(t)
    return [t for t in things if t in hit]


def git(args, root, timeout):
    try:
        r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def changed_files(things, root=ROOT, timeout=20):
    """What each round really changed, read from git; {} if git can't say. The round in
    progress (one past the last committed) gets what the working tree has changed so far."""
    log = git(["log", "--name-only", "--format=%x00%s"], root, timeout)
    if log is None:
        return {}
    out = parse_log(log, things)
    status = git(["status", "--porcelain", "-uall"], root, timeout)
    if out and status:
        out[max(out) + 1] = parse_status(status, things)
    return out


def rounds(notes_text, things, diffs=None):
    """[(n, changed, next, touched)] for each 'round N:' line, in order. touched is what the
    round's commit changed when diffs (from changed_files) knows the round; otherwise, for a
    round not yet committed, what its notes line names. Words about a thing are not the thing."""
    diffs = diffs or {}
    out = []
    for n, body in notes_rounds(notes_text):
        parts = NEXT.split(body, maxsplit=1)
        changed = parts[0].strip().rstrip(";,. ")
        nxt = parts[1].strip() if len(parts) > 1 else ""
        out.append((n, changed, nxt, diffs[n] if n in diffs else mentions(changed, things)))
    return out


def tally(rows, things):
    """{thing: (times touched, last round touched or None)}."""
    t = {x: [0, None] for x in things}
    for n, _, _, touched in rows:
        for x in touched:
            t[x][0] += 1
            t[x][1] = n
    return {k: tuple(v) for k, v in t.items()}


def report(notes_text, things, width=90):
    return report_rows(rounds(notes_text, things), things, width, between=outside(notes_text))


BRIEF_ROUNDS = 10   # --brief shows at most this many latest rounds; the counts still cover them all
# BRIEF_LINES comes from _shared, the same for every tool: agent.py keeps only the last that many
# lines of a --brief view, so history's --brief drops its oldest rounds until the whole view fits,
# rather than promising ten rounds and losing its own header off the top of the prompt


def report_rows(rows, things, width=90, last=None, between=()):
    lines = ["rounds:"]
    for n, changed, _, touched in (rows[-last:] if last else rows):
        lines.append(f"  {n:>3}  [{', '.join(touched) or '-'}]  {shorten(changed, width)}")
        for a, b, what in between:
            if a == n:
                lines.append(f"   --  from outside, before round {b}: {shorten(what, width)}")
    latest = rows[-1][0] if rows else 0
    if between:
        when = ", ".join(f"{a}-{b}" for a, b, _ in between)
        lines.append(f"  changed from outside, not by a round: {len(between)} times (between {when}; "
                     f"latest {latest - between[-1][0]} rounds ago)")
    lines.append("")
    lines.append("touched (times, last round, rounds since), quietest first:")
    counts = tally(rows, things)
    order = sorted(things, key=lambda x: (counts[x][1] if counts[x][1] is not None else -1, counts[x][0]))
    for x in order:
        times, last = counts[x]
        since = "never" if last is None else f"{latest - last} ago"
        lines.append(f"  {x:<18} {times:>3}  last {last if last is not None else '-':>3}  ({since})")
    return "\n".join(lines)


STREAK = 3   # this many text-only rounds in a row, and the tool says so out loud


def text_only(touched):
    """True if a round changed nothing but .md files (UNDERSTANDING.md, IDEAS.md): no piece,
    no show.py, no agent.py, no tool. Changing nothing tracked counts as text too."""
    return all(t.endswith(".md") for t in touched)


def text_streak(rows):
    """[rounds], oldest first, of the unbroken run of text-only rounds at the end of rows."""
    run = []
    for n, _, _, touched in reversed(rows):
        if not text_only(touched):
            break
        run.append(n)
    return run[::-1]


def report_streak(rows, at_least=STREAK):
    run = text_streak(rows)
    if len(run) < at_least:
        return ""
    last_code = next((n for n, _, _, t in reversed(rows) if not text_only(t)), None)
    since = f"; the last round to change code was {last_code}" if last_code is not None else ""
    return (f"text only: rounds {run[0]}-{run[-1]} ({len(run)} in a row) touched nothing but .md files{since}.\n"
            f"  Words about the pieces are not the pieces; a piece, show.py, agent.py or a tool may be due.")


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


# An ask that hangs on someone else ("act on Jonathan's answer if it has come") is a wait, not
# an avoidance: no round could have done it alone. Such clauses are set apart, so "never done"
# keeps meaning "could have, didn't".
CLAUSE = re.compile(r",\s*(?:or\s+|and\s+)?|;\s*|\s+or\s+")
WAIT = re.compile(r"\bif (?:it|one|an answer|his answer|the answer|a reply) (?:has (?:come|arrived)|comes|arrives)\b"
                  r"|\bonce (?:he|jonathan) (?:has )?answer|\bwhen (?:he|jonathan) answers\b", re.I)


def split_waits(text):
    """(the ask with its waiting clauses taken out, [the waiting clauses])."""
    clauses = [c.strip() for c in CLAUSE.split(text) if c and c.strip()]
    waits = [c for c in clauses if WAIT.search(c)]
    return " ; ".join(c for c in clauses if not WAIT.search(c)), waits


def waits(rows):
    """[(round, waiting clause)] for every round whose ask hung on someone else, in order."""
    return [(n, w) for n, _, nxt, _ in rows for w in split_waits(nxt)[1]]


def report_waits(rows):
    found = waits(rows)
    if not found:
        return ""
    ns = sorted({n for n, _ in found})
    return (f"waiting, not dodging (left out of the asks above): {len(ns)} rounds hung an ask on someone else,\n"
            f"  rounds {ns[0]}-{ns[-1]}; latest: \"{shorten(found[-1][1], 80)}\"")


def asks(rows, min_rounds=3):
    """[(phrase, rounds that asked it, rounds that did it)] for phrases asked in at least
    min_rounds rounds, most asked first. 'Did it' means a round from the first ask on whose
    change names the phrase. A phrase that shares a word with a bigger one and was asked
    only in rounds it covers is left out, so one deferred ask shows once rather than as each
    of its word pairs, while a different ask made in the same rounds still shows."""
    asked = {}
    for n, _, nxt, _ in rows:
        for p in phrases(split_waits(nxt)[0]):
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
    ap.add_argument("--brief", action="store_true", help="the short view for the prompt: latest rounds, width 70")
    a = ap.parse_args(argv)
    if a.brief:
        a.width = 70
    notes = (ROOT / "NOTES.md").read_text()
    things = targets()
    rows = rounds(notes, things, changed_files(things))
    if a.asks:
        print(report_asks(rows) or "no ask was repeated")
        return
    print(view(rows, things, a.width, BRIEF_ROUNDS if a.brief else None, outside(notes),
               BRIEF_LINES if a.brief else None))


def view(rows, things, width=90, last=None, between=(), fit=None):
    """The whole report as one text. With fit, show fewer of the latest rounds (never fewer than
    one) until the text is at most fit lines, so whoever keeps only fit lines keeps all of it."""
    def render(k):
        parts = [report_rows(rows, things, width, k, between)]
        parts += [x for x in (report_streak(rows), report_asks(rows, only_undone=True), report_waits(rows)) if x]
        return "\n\n".join(parts)
    text = render(last)
    k = last or len(rows)
    while fit and len(text.splitlines()) > fit and k > 1:
        k -= 1
        text = render(k)
    return text

if __name__ == "__main__":
    main()
