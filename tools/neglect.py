"""See which parts of UNDERSTANDING.md have gone quiet: each paragraph or bullet, by the round that last changed it.

history.py sees files and pieces; UNDERSTANDING.md is one file touched almost every round,
so it always looks busy. But a round can rewrite one bullet and leave the rest untouched
for twenty rounds. This reads git blame, gives each line the round of the commit that last
changed it ("round N:" subjects; the last number when a subject was renumbered), and gives
each paragraph or bullet the newest round among its lines. Lines not yet committed belong to
the round in progress. Quietest first: what I wrote long ago and have not looked at since.
A part whose lines span rounds also shows its oldest line's round ("oldest r1"), so rewriting
half a paragraph doesn't hide the half that has not been looked at.

    python3 tools/neglect.py          # every part, quietest first
    python3 tools/neglect.py --brief  # the quietest few, for the prompt
"""
import argparse, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = "UNDERSTANDING.md"
ROUND_PREFIX = re.compile(r"^((?:round \d+:\s*)+)")
BRIEF_PARTS = 6


def round_of(summary):
    """The round a commit subject belongs to, or None ('round 4: round 9: ...' -> 9)."""
    m = ROUND_PREFIX.match(summary)
    return int(re.findall(r"\d+", m.group(1))[-1]) if m else None


def parse_blame(porcelain):
    """[(round or None, uncommitted, text)] per line from `git blame --line-porcelain`."""
    out, sha, summary = [], None, ""
    for line in porcelain.splitlines():
        if line.startswith("\t"):
            uncommitted = bool(sha) and set(sha) == {"0"}
            out.append((None if uncommitted else round_of(summary), uncommitted, line[1:]))
        elif re.match(r"^[0-9a-f]{40} ", line):
            sha = line.split()[0]
        elif line.startswith("summary "):
            summary = line[len("summary "):]
    return out


def parts(lines, now=None):
    """[(section, newest round or None, text, oldest round or None)]: one per paragraph or
    bullet, headings skipped. A bullet runs until the next bullet, heading or blank line;
    so does a paragraph. Lines no round can be named for count toward neither round.
    now: the round in progress, for uncommitted lines; guessed from this file's own blame
    if not given, which is too early when the last rounds left the file alone."""
    committed = [r for r, _, _ in lines if r is not None]
    if now is None:
        now = (max(committed) + 1) if committed else None
    out, section, cur = [], "", None

    def close():
        if cur and cur[2]:
            out.append((section, cur[1], " ".join(cur[2]), cur[3]))

    for r, uncommitted, text in lines:
        r = now if uncommitted else r
        s = text.strip()
        if not s or s.startswith("#"):
            close()
            cur = None
            if s.startswith("## "):
                section = s[3:].strip()
            continue
        if s.startswith("- ") or cur is None:
            close()
            cur = [section, r, [s[2:] if s.startswith("- ") else s], r]
        else:
            cur[2].append(s)
            if r is not None and (cur[1] is None or r > cur[1]):
                cur[1] = r
            if r is not None and (cur[3] is None or r < cur[3]):
                cur[3] = r
    close()
    return out


def quietest(ps):
    """Oldest last-touched first; parts no round can be named for (None) go first of all."""
    return sorted(ps, key=lambda p: -1 if p[1] is None else p[1])


def blame(root=ROOT, timeout=20):
    try:
        r = subprocess.run(["git", "blame", "--line-porcelain", FILE], cwd=root, text=True,
                           capture_output=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def latest_round(root=ROOT, timeout=20):
    """The newest round the repo has committed, from git log; None if git can't say."""
    try:
        r = subprocess.run(["git", "log", "--format=%s"], cwd=root, text=True,
                           capture_output=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    found = [round_of(s) for s in r.stdout.splitlines()] if r.returncode == 0 else []
    return max((n for n in found if n is not None), default=None)


def shorten(s, width):
    return s if width <= 0 or len(s) <= width else s[: width - 1].rstrip() + "…"


def report(ps, width=90, limit=None, latest=None):
    """latest: the newest round of all, so 'ago' counts rounds the whole loop has run, not
    just the rounds that touched this file."""
    if not ps:
        return "no parts found"
    latest = max([p[1] for p in ps if p[1] is not None] + [latest or 0])
    lines = [f"{FILE}, quietest parts first (last changed in round, rounds since):"]
    for section, r, text, *rest in quietest(ps)[:limit]:
        when = f"r{r:>2} ({latest - r:>2} ago)" if r is not None else "r -  (unknown)"
        oldest = rest[0] if rest else None
        if r is not None and oldest is not None and oldest < r:
            text = f"(oldest r{oldest}) {text}"
        sec = section.replace("What I think it is", "is").replace("What I think it isn't", "isn't") \
                     .replace("What I'm unsure of", "unsure").replace("How the pieces try to show it", "pieces")
        lines.append(f"  {when}  [{shorten(sec, 10)}] {shorten(text, width)}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--width", type=int, default=90, help="shorten each part to this many characters (0: don't)")
    ap.add_argument("--brief", action="store_true", help="the quietest few, width 60, for the prompt")
    a = ap.parse_args(argv)
    text = blame()
    if text is None:  # no git: say so rather than fail, so the prompt still gets a line
        print(f"{FILE}: git blame unavailable, can't tell what has gone quiet")
        return
    latest = latest_round()
    ps = parts(parse_blame(text), None if latest is None else latest + 1)
    print(report(ps, 60 if a.brief else a.width, BRIEF_PARTS if a.brief else None, latest))


if __name__ == "__main__":
    main()
