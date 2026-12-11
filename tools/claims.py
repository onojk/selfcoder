"""See which claims in UNDERSTANDING.md's "is" and "isn't" sections a piece tries to show.

The goal asks for pieces that say what a sentence can't. A claim with no piece behind it is a
sentence and nothing more. Round 30 found one such claim ("refusing a thought is still holding
it") by reading, and made weather's Backspace to show it. This finds the next one.

A claim names a piece the way the "pieces" section does: in backticks, `weather` or
`pieces/weather.py` (or `show.py` for the end of the path). Bare words don't count, because
"weather" is also a metaphor the file uses for moods, the same trap round 25 fixed for
history.py. A claim may also say plainly that nothing shows it: the words "no piece" in the
bullet count as an honest none, listed apart from the claims that simply have no piece yet.
A backticked name with no file behind it is listed as a broken pointer.

Round 37 added the "is" section, the part I most believe. There a claim is a paragraph
(blank lines between), not a bullet; one parser serves both: a claim starts at a bullet or
at the first line after a blank, and runs until the next of either.

Round 39 looked inside each claim. A paragraph can hold several beliefs, and one backtick
marked the whole as shown. Now each claim is split into sentences, and a pointer (or a plain
"no piece") reaches only its own sentence and the one just before it, the claim it answers.
Sentences nothing reaches are listed as bare, so a belief can't ride on its neighbour's piece.

    python3 tools/claims.py          # every claim, with what shows it
    python3 tools/claims.py --brief  # the same, short, for the prompt
"""
import argparse, pathlib, re
import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _shared import fit, shorten

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = "UNDERSTANDING.md"
SECTION = "What I think it isn't"
IS_SECTION = "What I think it is"
SECTIONS = [("is", IS_SECTION), ("isn't", SECTION)]
TICKED = re.compile(r"`([^`]+)`")
SAYS_NONE = re.compile(r"\bno piece\b", re.I)
# a sentence ends at . ? or ! (maybe closed by a quote or bracket) before a space and a capital,
# a backtick, a quote or a bracket: "`yours` is the first piece" starts a sentence too
SENTENCE_END = re.compile(r"(?:(?<=[.?!])|(?<=[.?!][\"')]))\s+(?=[A-Z`\"(])")


def known_pieces(root=ROOT):
    """Names a claim can point at: each pieces/*.py stem, and show.py."""
    names = {p.stem for p in (root / "pieces").glob("*.py") if not p.name.startswith("_")}
    if (root / "show.py").exists():
        names.add("show.py")
    return names


def claims(text, section=SECTION):
    """[text of each claim] under the heading `section`: each bullet, or each paragraph."""
    out, inside, cur = [], False, None
    for line in (text or "").splitlines():
        s = line.strip()
        if s.startswith("#"):
            inside = s.lstrip("#").strip() == section
            cur = None
            continue
        if not inside:
            continue
        if not s:
            cur = None
        elif s.startswith("- ") or cur is None:
            cur = [s[2:] if s.startswith("- ") else s]
            out.append(cur)
        else:
            cur.append(s)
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


def sentences(claim):
    """The claim cut into sentences."""
    return [x for x in SENTENCE_END.split(claim.strip()) if x]


def reached(claim, known):
    """[(sentence, True if a pointer or a plain none reaches it)]. A sentence that points at a
    piece, or says plainly that no piece shows it, reaches itself and the sentence before."""
    ss = sentences(claim)
    hit = [bool(pointed(x, known)[0]) or bool(SAYS_NONE.search(x)) for x in ss]
    return [(x, hit[i] or (i + 1 < len(ss) and hit[i + 1])) for i, x in enumerate(ss)]


def bare(claim, known):
    """The sentences of a claim that no pointer and no plain none reaches."""
    return [x for x, ok in reached(claim, known) if not ok]


def judge(text, known, section=SECTION):
    """[(claim, shown-by list, says-none, broken pointers)] for each claim in `section`."""
    out = []
    for c in claims(text, section):
        found, broken = pointed(c, known)
        out.append((c, found, not found and bool(SAYS_NONE.search(c)), broken))
    return out


def report(judged, width=90, label="isn't", known=None, every=True):
    """One line per claim; with `known`, each claim's bare sentences under it (all of them,
    or with every=False only the count and the first)."""
    if not judged:
        return f'{FILE}: no "{label}" claims found'
    bare = [j for j in judged if not j[1] and not j[2]]
    head = (f'{FILE} "{label}" claims and the pieces that try to show them '
            f"({len(judged) - len(bare)} of {len(judged)} shown or plainly none")
    if known is not None:
        ss = [r for c, *_ in judged for r in reached(c, known)]
        head += f"; {sum(ok for _, ok in ss)} of {len(ss)} sentences reached"
    lines = [head + "):"]
    for c, found, none, broken in sorted(judged, key=lambda j: (bool(j[1]) or j[2], bool(j[1]))):
        tag = ", ".join(found) if found else ("none, said plainly" if none else "NO PIECE, only said")
        lines.append(f"  [{tag}] {shorten(c, width)}")
        for b in broken:
            lines.append(f"    broken pointer: `{b}` names no piece")
        if known is not None:
            loose = [x for x, ok in reached(c, known) if not ok]
            n = len(sentences(c))
            for x in (loose if every else loose[:1]):
                more = "" if every else f" ({len(loose)} of {n})"
                lines.append(f"    bare{more}: {shorten(x, width)}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--width", type=int, default=90, help="shorten each claim to this many characters (0: don't)")
    ap.add_argument("--brief", action="store_true", help="width 60, for the prompt")
    a = ap.parse_args(argv)
    path = ROOT / FILE
    text = path.read_text() if path.exists() else ""
    known, width = known_pieces(), 60 if a.brief else a.width
    out = "\n".join(report(judge(text, known, sec), width, label, known, every=not a.brief)
                     for label, sec in SECTIONS)
    print(fit(out) if a.brief else out)


if __name__ == "__main__":
    main()
