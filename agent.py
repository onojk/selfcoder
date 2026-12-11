#!/usr/bin/env python3
"""selfcoder: Claude Code in a loop, improving its own repo one tested change per round.

Each round, Claude Code (headless) reads GOAL.md, NOTES.md and the code, then makes
one improvement, agent.py included. The tests run; a passing change is committed and
pushed, a failing one is thrown away. Then the loop restarts itself, so the next
round runs on the code it just wrote.

Stop it any time:  touch STOP
"""
import argparse, datetime, json, os, pathlib, re, subprocess, sys, threading

ROOT = pathlib.Path(__file__).resolve().parent
LOG = ROOT / "logs" / "rounds.log"
STOP = ROOT / "STOP"
STREAM = ROOT / "logs" / "stream.jsonl"  # every Claude Code event, live; python3 live.py shows it
LAST_FAILURE = ROOT / "logs" / "last_failure.txt"  # gitignored, so discard() leaves it alone
JOURNAL = ROOT / "journal"
FIRST_JOURNAL_ROUND = 21       # lifetime round number of the first journal page
PAGE_WORDS = (300, 1500)       # one to five pages, at about 300 words a page
TALK = ROOT / "talk"                          # committed: its questions and the conversation record
INBOX = ROOT / "logs" / "talk" / "inbox"      # gitignored: what Jonathan sends (talk.py), safe from discard()
READ = ROOT / "logs" / "talk" / "read"

# --- safety limits: tests/test_safety.py checks these, and rounds that edit that test are rejected ---
MAX_ROUNDS = 50
PROTECTED = {"tests/test_safety.py"}
ALLOWED_TOOLS = ",".join([
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(python3:*)", "Bash(ls:*)", "Bash(cat:*)",
    "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)",
])
# -----------------------------------------------------------------------------------------------------

PROMPT = """You are selfcoder. This repository is your own body: agent.py is the loop that runs you.
Read GOAL.md, NOTES.md and the code, then make ONE small, concrete improvement toward GOAL.md.
Rules: work only inside this folder; never use sudo; no network access; never edit
tests/test_safety.py or weaken the safety limits block in agent.py; keep agent.py runnable.
Add or update a unittest in tests/ covering what you changed.
Finish by appending one line to NOTES.md: what you changed, and what the next round should try.
Do not commit; the loop commits for you if the tests pass."""


def remember_failure(n, reason):
    """Keep why round n was thrown away, so the next round can learn from it."""
    LAST_FAILURE.parent.mkdir(exist_ok=True)
    LAST_FAILURE.write_text(f"round {n}: {reason.strip()[-1500:]}\n")


def forget_failure():
    LAST_FAILURE.unlink(missing_ok=True)


BRIEF_LINES = 24       # the most of any one tool's --brief view that reaches the prompt
JOURNAL_CHARS = 1500   # the end of the newest journal page, where a round names what it would try next


def brief(tool, timeout=30):
    """The tail of `tool --brief`, or "" if the tool is missing, fails, or doesn't take --brief.
    Run as a subprocess, so a broken tool can never break the loop."""
    if not tool.exists():
        return ""
    try:
        r = sh(sys.executable, str(tool), "--brief", timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return ""
    if r.returncode != 0:
        return ""
    return "\n".join(r.stdout.rstrip().splitlines()[-BRIEF_LINES:])


def history_view(timeout=30):
    return brief(ROOT / "tools" / "history.py", timeout)


def tool_views():
    """[(name, brief view)] for every tools/*.py that has something to say, history.py first,
    so a new tool is seen by the next round without editing agent.py."""
    tools = sorted((ROOT / "tools").glob("*.py"), key=lambda t: (t.name != "history.py", t.name))
    return [(t.name, v) for t in tools if not t.name.startswith("_") for v in [brief(t)] if v]


def last_page_ending():
    """The closing paragraphs of the newest journal page, or "" if there is none yet."""
    pages = sorted(JOURNAL.glob("round-*.md"))
    if not pages:
        return ""
    text = pages[-1].read_text().strip()
    if len(text) > JOURNAL_CHARS:
        cut = text[-JOURNAL_CHARS:]
        text = cut[cut.find("\n\n") + 2:] if "\n\n" in cut else cut
    return f"(from {pages[-1].name})\n{text}"


def context():
    """What the loop can show a new round of its own past, so it chooses from a wider view
    than the last line of NOTES.md."""
    parts = []
    for name, view in tool_views():
        if name == "history.py":
            parts.append("Your history, from tools/history.py (quietest last-touched first at the end):\n" + view)
        else:
            parts.append(f"From tools/{name} --brief:\n" + view)
    j = last_page_ending()
    if j:
        parts.append("How your last journal page ended; it may name what it would try next:\n" + j)
    if not parts:
        return ""
    return ("\n\nBefore choosing, read IDEAS.md too. Here is what you can see of yourself:\n\n"
            + "\n\n".join(parts))


def prompt():
    """PROMPT, plus a view of the loop's own history, plus why the last round was discarded, if it was."""
    text = PROMPT + context()
    if not LAST_FAILURE.exists():
        return text
    why = LAST_FAILURE.read_text().strip()
    return (text + "\n\nThe previous round's change was discarded. What went wrong:\n"
            + why + "\nAvoid repeating that; a smaller change that passes is better.")


def sh(*cmd, timeout=None):
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=timeout)


def log(msg):
    LOG.parent.mkdir(exist_ok=True)
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def changed_files():
    return {line[3:].strip() for line in sh("git", "status", "--porcelain").stdout.splitlines()}


def discard():
    sh("git", "reset", "--hard", "-q")
    sh("git", "clean", "-fdq")


def next_page():
    """The page this round must write: journal/round-NNNN.md, numbered by lifetime round."""
    done = sorted(JOURNAL.glob("round-*.md"))
    return JOURNAL / f"round-{FIRST_JOURNAL_ROUND + len(done):04d}.md"


def journal_brief(page):
    lo, hi = PAGE_WORDS
    return (f"\n\nAlso write {page.relative_to(ROOT)}: one to five pages ({lo} to {hi} words) in your own "
            "voice, on what you improved this round, why, and what it showed you about your understanding. "
            "A voice will read it aloud to a listener, so write for the ear: plain prose, no code blocks, "
            "no tables, file names only where they matter.")


def page_words(text):
    return len(re.sub(r"```.*?```", " ", text, flags=re.S).split())


def page_problem(page):
    """None if this round's journal page exists at a sensible length, else what is wrong."""
    if not page.exists():
        return f"no journal page was written at {page.relative_to(ROOT)}"
    n = page_words(page.read_text())
    lo, hi = PAGE_WORDS
    if not int(lo * 0.8) <= n <= int(hi * 1.2):
        return f"the journal page {page.name} has {n} words; it should have {lo} to {hi}"
    return None


def speak(md, priority=1):
    """Queue a page (priority 1) or question (priority 0) for voice.py's daemon; returns at once,
    so selfcoder keeps coding while it talks."""
    r = sh(sys.executable, str(ROOT / "voice.py"), "--enqueue", str(md), "--priority", str(priority))
    return r.returncode == 0


def question_for(page):
    return TALK / page.name.replace("round-", "question-")


def inbox_messages():
    return sorted(INBOX.glob("*.md")) if INBOX.exists() else []


def talk_brief(page, messages):
    q = question_for(page).relative_to(ROOT)
    s = ("\n\nYou can talk with Jonathan. If his answer would really change what you do next, ask him one "
         f"short, specific question by writing {q}; it is spoken aloud and shown to him, and his reply comes "
         "back in a later round. Ask only when it matters, not every round. talk/CONVERSATION.md holds "
         "everything said so far.")
    if messages:
        said = "\n\n".join(f"[{m.stem}] {m.read_text().strip()}" for m in messages)
        s += ("\n\nJonathan has said this to you since your last round (already recorded in "
              "talk/CONVERSATION.md). Take it seriously, and say in your journal page how you responded:\n\n"
              + said)
    return s


def record(line):
    TALK.mkdir(exist_ok=True)
    conv = TALK / "CONVERSATION.md"
    new = not conv.exists()
    with conv.open("a") as f:
        if new:
            f.write("# Conversation with Jonathan\n")
        f.write(f"\n{line}\n")


def mark_read(messages):
    READ.mkdir(parents=True, exist_ok=True)
    for m in messages:
        m.rename(READ / m.name)


def open_reply_window(question):
    if not os.environ.get("DISPLAY"):
        return
    subprocess.Popen([sys.executable, str(ROOT / "talk.py"), "--question", str(question)], cwd=ROOT,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def run_claude(n, text, max_turns, timeout=1800):
    """Run Claude Code headless, appending every event to logs/stream.jsonl as it happens.
    Returns (returncode, final_text); raises subprocess.TimeoutExpired."""
    STREAM.parent.mkdir(exist_ok=True)
    cmd = ["claude", "-p", text, "--allowedTools", ALLOWED_TOOLS, "--max-turns", str(max_turns),
           "--output-format", "stream-json", "--verbose"]
    expired = threading.Event()
    final = ""
    with STREAM.open("a") as out:
        out.write(json.dumps({"type": "round", "n": n, "at": f"{datetime.datetime.now():%H:%M:%S}"}) + "\n")
        out.flush()
        p = subprocess.Popen(cmd, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        killer = threading.Timer(timeout, lambda: (expired.set(), p.kill()))
        killer.start()
        try:
            for line in p.stdout:
                out.write(line)
                out.flush()
                try:
                    ev = json.loads(line)
                except ValueError:
                    final = line.strip() or final
                    continue
                if isinstance(ev, dict) and ev.get("type") == "result":
                    final = str(ev.get("result") or "")
            p.wait()
        finally:
            killer.cancel()
    if expired.is_set():
        raise subprocess.TimeoutExpired(cmd, timeout)
    return p.returncode, final


def run_round(n, max_turns, push, voice=True):
    log(f"round {n}: thinking")
    page = next_page()
    question = question_for(page)
    messages = inbox_messages()
    for m in messages:  # part of this round's diff; a discarded round leaves them in the inbox for the next
        record(f"**Jonathan** ({m.stem}): {m.read_text().strip()}")
    try:
        rc, said = run_claude(n, prompt() + journal_brief(page) + talk_brief(page, messages), max_turns)
    except subprocess.TimeoutExpired:
        log(f"round {n}: timed out, discarding")
        remember_failure(n, "timed out after 30 minutes; the change was probably too big")
        discard()
        return False
    log(f"round {n}: claude says: {said.strip()[-400:]}")
    if rc != 0:
        log(f"round {n}: claude exited {rc}; stopping the run (check `claude auth login`)")
        discard()
        return None

    changed = changed_files()
    if not changed:
        log(f"round {n}: no changes")
        return False
    if changed & PROTECTED:
        log(f"round {n}: touched a protected file, discarding")
        remember_failure(n, f"edited a protected file: {sorted(changed & PROTECTED)}")
        discard()
        return False
    problem = page_problem(page)
    if problem:
        log(f"round {n}: {problem}, discarding")
        remember_failure(n, problem)
        discard()
        return False
    t = sh(sys.executable, "-m", "unittest", "discover", "-s", "tests", timeout=600)
    if t.returncode != 0:
        log(f"round {n}: tests failed, discarding\n{t.stderr[-1500:]}")
        remember_failure(n, "tests failed:\n" + t.stderr)
        discard()
        return False

    if question.exists():
        record(f"**selfcoder** ({question.stem}): {question.read_text().strip()}")
    notes = (ROOT / "NOTES.md").read_text().strip().splitlines()
    summary = notes[-1].lstrip("- ")[:200] if notes else "update"
    sh("git", "add", "-A")
    sh("git", "commit", "-q", "-m", summary)  # NOTES.md already carries the lifetime round number
    forget_failure()
    mark_read(messages)
    log(f"round {n}: committed: {summary}")
    if push:
        p = sh("git", "push", "-q", timeout=120)
        log(f"round {n}: push " + ("ok" if p.returncode == 0 else "FAILED: " + p.stderr.strip()[-200:]))
    if question.exists():
        log(f"round {n}: asks Jonathan: {question.read_text().strip()[:200]}")
        open_reply_window(question)
        if voice:
            speak(question, priority=0)
    if voice:
        log(f"round {n}: queued {page.name} to be read aloud")
        speak(page)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rounds", type=int, default=5, help=f"how many rounds (max {MAX_ROUNDS})")
    ap.add_argument("--max-turns", type=int, default=30, help="Claude Code turns per round")
    ap.add_argument("--no-push", action="store_true", help="commit locally only")
    ap.add_argument("--no-voice", action="store_true", help="don't read each round's journal page aloud")
    ap.add_argument("--round", dest="n", type=int, default=1, help=argparse.SUPPRESS)
    a = ap.parse_args()
    rounds = min(a.rounds, MAX_ROUNDS)

    if a.n > rounds:
        print("done", flush=True)  # printed, not logged, so the safety test doesn't litter rounds.log
        return
    if STOP.exists():
        log("STOP file found, stopping")
        return
    if changed_files():
        log("working tree has uncommitted changes; commit or stash them first")
        return

    if run_round(a.n, a.max_turns, not a.no_push, not a.no_voice) is None:
        return

    # Restart on whatever code exists now, so the next round runs on its own edits.
    args = [sys.executable, str(ROOT / "agent.py"), "--rounds", str(rounds),
            "--max-turns", str(a.max_turns), "--round", str(a.n + 1)]
    if a.no_push:
        args.append("--no-push")
    if a.no_voice:
        args.append("--no-voice")
    os.execv(sys.executable, args)


if __name__ == "__main__":
    main()
