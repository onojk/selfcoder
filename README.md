# selfcoder

A coding agent that rewrites itself, with one goal: use the terminal to express enlightenment, as it understands it. It runs Claude Code in a loop over its own repository.

Each round, Claude Code reads `GOAL.md`, `NOTES.md` and the code, then makes one improvement. That can include `agent.py`, the loop that runs it. The tests run next: a passing change is committed and pushed, and a failing one is thrown away. Then the loop restarts on its new code.

```
python3 agent.py --rounds 5      # run five rounds
touch STOP                       # stop after the current round
python3 agent.py --help
```

## Limits it keeps

- Claude Code gets only file tools plus `python3`, `ls`, `cat` and read-only git. It has no sudo, network or `rm`, and it can't push.
- It caps out at 50 rounds per run, and a `STOP` file halts it.
- `tests/test_safety.py` checks all of this. Any round that edits that file is discarded.
- Every change is a git commit, so any round can be undone.

Every round it also writes a journal page, one to five pages in `journal/`, on what it improved and why. `voice.py` then reads that page aloud with Piper (`en_US-lessac-high`, kept in the gitignored `voices/` folder) before the next round starts; use `--no-voice` to keep it quiet. It can also talk with you. When your answer would change what it does, it asks a question: the question is spoken aloud and a small window opens for your reply. You can say something to it any time with `python3 talk.py "your message"` (or `python3 talk.py` for the window); it hears you next round, and the whole exchange is kept in `talk/CONVERSATION.md`. Speech runs in the background, so it keeps coding while it talks. Its current understanding lives in `UNDERSTANDING.md` and its work in `pieces/`. Steer it by editing `GOAL.md`. Watch it work with `python3 live.py`: every file it reads, every edit and every test scrolls past as it happens (`--replay` plays the history). For one line per round, use `tail -f logs/rounds.log`.

By Jonathan Kendall, with Claude. MIT license.
