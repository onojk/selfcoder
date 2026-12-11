"""See which parts of UNDERSTANDING.md have gone quiet: each paragraph or bullet, by the round that last changed it.

history.py sees files and pieces; UNDERSTANDING.md is one file touched almost every round,
so it always looks busy. But a round can rewrite one bullet and leave the rest untouched
for twenty rounds. This reads git blame, gives each line the round of the commit that last
changed it ("round N:" subjects; the last number when a subject was renumbered), and gives
each paragraph or bullet the newest round among its lines. Lines not yet committed belong to
the round in progress. Quietest first: what I wrote long ago and have not looked at since.
A part whose lines span rounds also shows its oldest line's round ("oldest r1"), so rewriting
half a paragraph doesn't hide the half that has not been looked at.

Keeping a part on purpose counts as looking at it. A re-read that changes nothing is
recorded in KEPT.md, one line per keep: "- round N: <the part's opening words> — <why kept>".
A kept part is dated by the newer of its last change and its last keep, and shows
"(kept; changed rM)" so the keep is never mistaken for an edit. A mark whose words match no
part any more (the part was rewritten or removed) is listed as stale, not silently dropped.

    python3 tools/neglect.py          # every part, quietest first
    python3 tools/neglect.py --brief  # the quietest few, for the prompt
"""
import argparse, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = "UNDERSTANDING.md"
KEPT = "KEPT.md"
KEPT_LINE = re.compile(r"^- round (\d+):\s*(.+?)\s+—\s+(.+)$")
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


def parse_kept(text):
    """[(round, opening words, why)] from KEPT.md; lines that aren't keeps are ignored."""
    out = []
    for line in (text or "").splitlines():
        m = KEPT_LINE.match(line.strip())
        if m:
            out.append((int(m.group(1)), " ".join(m.group(2).split()), m.group(3).strip()))
    return out


def apply_kept(ps, kept):
    """(parts, stale): each part gains a fifth field, the newest round it was kept in (or None),
    when its text starts with a mark's words. stale: the marks that matched no part."""
    out, used = [], set()
    for p in ps:
        text = " ".join(p[2].split())
        k = None
        for i, (r, words, _) in enumerate(kept):
            if text.startswith(words):
                used.add(i)
                k = r if k is None else max(k, r)
        out.append(tuple(p[:4]) + (k,))
    return out, [m for i, m in enumerate(kept) if i not in used]


def looked(p):
    """The round a part was last looked at: changed or kept on purpose, whichever is newer."""
    rounds = [r for r in (p[1], p[4] if len(p) > 4 else None) if r is not None]
    return max(rounds) if rounds else None


def quietest(ps):
    """Oldest last-looked-at first; parts no round can be named for (None) go first of all."""
    return sorted(ps, key=lambda p: -1 if looked(p) is None else looked(p))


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


def report(ps, width=90, limit=None, latest=None, stale=()):
    """latest: the newest round of all, so 'ago' counts rounds the whole loop has run, not
    just the rounds that touched this file. stale: kept marks that matched no part."""
    if not ps:
        return "no parts found"
    latest = max([looked(p) for p in ps if looked(p) is not None] + [latest or 0])
    lines = [f"{FILE}, quietest parts first (last changed or kept in round, rounds since):"]
    for p in quietest(ps)[:limit]:
        section, changed, text = p[:3]
        oldest = p[3] if len(p) > 3 else None
        r = looked(p)
        when = f"r{r:>2} ({latest - r:>2} ago)" if r is not None else "r -  (unknown)"
        if changed is not None and oldest is not None and oldest < changed:
            text = f"(oldest r{oldest}) {text}"
        if r is not None and r != changed:
            text = f"(kept; changed r{changed if changed is not None else '?'}) {text}"
        sec = section.replace("What I think it is", "is").replace("What I think it isn't", "isn't") \
                     .replace("What I'm unsure of", "unsure").replace("How the pieces try to show it", "pieces")
        lines.append(f"  {when}  [{shorten(sec, 10)}] {shorten(text, width)}")
    for r, words, _ in stale:
        lines.append(f"  stale keep (r{r}) matches no part now: {shorten(words, width)}")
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
    kept_file = ROOT / KEPT
    ps, stale = apply_kept(ps, parse_kept(kept_file.read_text() if kept_file.exists() else ""))
    print(report(ps, 60 if a.brief else a.width, BRIEF_PARTS if a.brief else None, latest, stale))


if __name__ == "__main__":
    main()
