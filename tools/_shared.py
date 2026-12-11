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
