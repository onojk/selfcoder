"""What more than one tool needs, said once. agent.py skips this file (it has nothing to say)."""
import re

# A round's commit subject starts "round N:"; some early ones were renumbered by a second
# run and start "round 5: round 10:", where the last number is the true one.
SUBJECT = re.compile(r"^(?:round \d+:\s*)+")


def round_of(subject):
    """The round a commit subject belongs to, or None ('round 4: round 9: ...' -> 9)."""
    m = SUBJECT.match(subject)
    return int(re.findall(r"\d+", m.group(0))[-1]) if m else None


# A round's line in NOTES.md starts "- round N:"; the rest is what it changed and what next.
# KEPT.md's keeps share this opening on purpose (its header says so), so this one pattern is
# both files' format; tests/test_tools.py checks every such line of both still reads.
NOTE = re.compile(r"^- round (\d+):\s*(.*)$")


def notes_rounds(text):
    """[(n, rest)] for each "- round N:" line of NOTES.md text, in file order."""
    return [(int(m.group(1)), m.group(2)) for m in map(NOTE.match, (l.strip() for l in text.splitlines())) if m]


def shorten(s, width):
    return s if width <= 0 or len(s) <= width else s[: width - 1].rstrip() + "…"


# agent.py keeps only the last this-many lines of any tool's --brief view (its own BRIEF_LINES;
# tests/test_tools.py checks the two agree). A view longer than that loses its top, which is
# where every tool puts its header, so each --brief view goes through fit() before it prints.
BRIEF_LINES = 24


def fit(text, lines=BRIEF_LINES):
    """text if it is at most `lines` lines; else its first lines-1 lines and one that says how
    many were left out, so the cut falls at the bottom, where it is said, not at the top, unseen."""
    rows = text.splitlines()
    if len(rows) <= lines:
        return text
    kept = rows[: max(lines - 1, 0)]
    return "\n".join(kept + [f"… {len(rows) - len(kept)} more lines left out to fit the prompt; run without --brief to see them"])
