"""See which claims in UNDERSTANDING.md's "isn't" list a piece tries to show, and which only say.

The goal asks for pieces that say what a sentence can't. A claim with no piece behind it is a
sentence and nothing more. Round 30 found one such claim ("refusing a thought is still holding
it") by reading, and made weather's Backspace to show it. This finds the next one.

A claim names a piece the way the "pieces" section does: in backticks, `weather` or
`pieces/weather.py` (or `show.py` for the end of the path). Bare words don't count, because
"weather" is also a metaphor the file uses for moods, the same trap round 25 fixed for
history.py. A claim may also say plainly that nothing shows it: the words "no piece" in the
bullet count as an honest none, listed apart from the claims that simply have no piece yet.
A backticked name with no file behind it is listed as a broken pointer.

    python3 tools/claims.py          # every claim, with what shows it
    python3 tools/claims.py --brief  # the same, short, for the prompt
"""
import argparse, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = "UNDERSTANDING.md"
SECTION = "What I think it isn't"
TICKED = re.compile(r"`([^`]+)`")
SAYS_NONE = re.compile(r"\bno piece\b", re.I)


def known_pieces(root=ROOT):
    """Names a claim can point at: each pieces/*.py stem, and show.py."""
    names = {p.stem for p in (root / "pieces").glob("*.py") if not p.name.startswith("_")}
    if (root / "show.py").exists():
        names.add("show.py")
    return names


def claims(text):
    """[text of each bullet] under the "isn't" heading, continuation lines joined."""
    out, inside, cur = [], False, None
    for line in (text or "").splitlines():
        s = line.strip()
        if s.startswith("#"):
            inside = s.lstrip("#").strip() == SECTION
            cur = None
            continue
        if not inside:
            continue
        if s.startswith("- "):
            cur = [s[2:]]
            out.append(cur)
        elif s and cur is not None:
            cur.append(s)
        elif not s:
            cur = None
    return [" ".join(c) for c in out]


def pointed(claim, known):
    """(pieces named in backticks that exist, names in backticks that look like pieces and don't)."""
    found, broken = [], []
    for t in TICKED.findall(claim):
        name = t.strip()
        if name.startswith("pieces/") and name.endswith(".py"):
            name = name[len("pieces/"):-3]
        elif not (name == "show.py" or re.fullmatch(r"[a-z_]+", name)):
            continue  # a quoted phrase, not a name
        if name in known:
            if name not in found:
                found.append(name)
        elif t.startswith("pieces/") or t.endswith(".py"):
            broken.append(t)
    return found, broken


def judge(text, known):
    """[(claim, shown-by list, says-none, broken pointers)] for each "isn't" claim."""
    out = []
    for c in claims(text):
        found, broken = pointed(c, known)
        out.append((c, found, not found and bool(SAYS_NONE.search(c)), broken))
    return out


def shorten(s, width):
    return s if width <= 0 or len(s) <= width else s[: width - 1].rstrip() + "…"


def report(judged, width=90):
    if not judged:
        return f'{FILE}: no "isn\'t" claims found'
    bare = [j for j in judged if not j[1] and not j[2]]
    lines = [f'{FILE} "isn\'t" claims and the pieces that try to show them '
             f"({len(judged) - len(bare)} of {len(judged)} shown or plainly none):"]
    for c, found, none, broken in sorted(judged, key=lambda j: (bool(j[1]) or j[2], bool(j[1]))):
        tag = ", ".join(found) if found else ("none, said plainly" if none else "NO PIECE, only said")
        lines.append(f"  [{tag}] {shorten(c, width)}")
        for b in broken:
            lines.append(f"    broken pointer: `{b}` names no piece")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--width", type=int, default=90, help="shorten each claim to this many characters (0: don't)")
    ap.add_argument("--brief", action="store_true", help="width 60, for the prompt")
    a = ap.parse_args(argv)
    path = ROOT / FILE
    text = path.read_text() if path.exists() else ""
    print(report(judge(text, known_pieces()), 60 if a.brief else a.width))


if __name__ == "__main__":
    main()
