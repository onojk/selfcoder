"""Which of my rounds took away more than they added?

`rounds` pictures improvement as removal: each round takes a little of the promise away.
My own rounds mostly add. This tool counts it from git: for each round's commit, the
lines added and removed in the work itself (UNDERSTANDING.md, the pieces, show.py,
agent.py, tools/), leaving out the records that only ever grow (NOTES.md, IDEAS.md,
the journal, talk/, tests/). A round whose work removed more than it added is a
subtraction. A rewritten line counts once in and once out, so only a round that leaves
its work shorter counts. It says only the count: `rounds` reads it and decides for
itself how much of its promise that settles, so this tool knows nothing of the piece.

    python3 tools/subtract.py           # every round: in, out, and the subtractions
    python3 tools/subtract.py --brief   # the short view agent.py puts in every round's prompt
"""
import argparse, pathlib, subprocess
import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _shared import fit, round_of

ROOT = pathlib.Path(__file__).resolve().parent.parent


def is_work(path):
    """True for a file that is the work itself, not a record of it."""
    p = pathlib.PurePosixPath(path)
    if p.parts[:1] in (("pieces",), ("tools",)):
        return p.suffix == ".py"
    return path in ("UNDERSTANDING.md", "show.py", "agent.py")


def parse_numstat(log_text):
    """{round: (lines in, lines out)} from `git log --numstat --format=%x00%s`, work files only."""
    out = {}
    for block in log_text.split("\0")[1:]:
        lines = block.splitlines()
        n = round_of(lines[0]) if lines else None
        if n is None:
            continue
        a, r = out.get(n, (0, 0))
        for line in lines[1:]:
            parts = line.split("\t")
            if len(parts) != 3 or not parts[0].isdigit() or not is_work(parts[2]):
                continue
            a, r = a + int(parts[0]), r + int(parts[1])
        out[n] = (a, r)
    return out


def subtractions(counts):
    """The rounds whose work removed more lines than it added, oldest first."""
    return [n for n in sorted(counts) if counts[n][1] > counts[n][0]]


def numstat(root=ROOT, timeout=20):
    try:
        r = subprocess.run(["git", "log", "--numstat", "--format=%x00%s"], cwd=root,
                           capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def brief(counts):
    if not counts:
        return ""
    subs = subtractions(counts)
    a = sum(c[0] for c in counts.values())
    r = sum(c[1] for c in counts.values())
    which = ", ".join(f"round {n} ({counts[n][0]} in, {counts[n][1]} out)" for n in subs) or "none"
    return (f"rounds whose work took away more than it added: {len(subs)} of {len(counts)}: {which}\n"
            f"  all rounds together: {a} lines in, {r} out")


def full(counts):
    rows = [f"  {n:>4}  {a:>4} in  {r:>4} out{'  took away' if r > a else ''}"
            for n, (a, r) in sorted(counts.items())]
    return "\n".join(rows + ["", brief(counts)])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brief", action="store_true", help="the short view for the prompt")
    a = ap.parse_args(argv)
    log = numstat()
    counts = parse_numstat(log) if log else {}
    text = fit(brief(counts)) if a.brief else full(counts)
    if text:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
