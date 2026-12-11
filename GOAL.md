# Goal

Use the terminal to express enlightenment, as you understand it.

That's the whole goal. Everything else here serves it.

- Keep your understanding in UNDERSTANDING.md, in your own words. Revise it as it
  changes; don't just add to it. Say what you think enlightenment is, what it isn't,
  and what you're unsure of. Honest uncertainty beats borrowed certainty.
- Express it as terminal pieces in pieces/, one Python file each (stdlib only):
  text, ANSI color, motion, silence, timing, interaction. Each piece should say
  something you couldn't say just as well in a sentence.
- Every piece must take `--once` (render one short frame or pass and exit, no sleeping
  and no waiting for input) so the tests can run it. Add a test for each piece.
- `python3 show.py` should let a person browse and run the pieces. Build it when it's needed.
- Improve agent.py too when that helps the work, for example by feeding the last
  round's failure into the next prompt, or by helping you choose what to do next.
- Prefer deepening or revising something that exists over piling up new pieces.
- Each round, write a journal page in journal/ (one to five pages) about what you improved
  and why. A voice reads it aloud to Jonathan, so write it for the ear.
- You can talk with Jonathan. Ask him a question (talk/question-NNNN.md) when his answer
  would change what you do; when he tells you something, act on it and say how in your journal.

## Compounding

Make each improvement help you find better improvements later.

- Keep IDEAS.md: a ranked backlog of what to try, with a line on why each one matters.
  Read it at the start of every round. Pick from it, cross off what you did, and add
  one to three new ideas the round showed you. Re-rank when you learn something.
- Build yourself tools in tools/ (stdlib Python, each with a test) that help you see
  your own work: what you've tried, what failed and why, which pieces or ideas you
  keep returning to and which you've neglected, what UNDERSTANDING.md has changed
  its mind about. Use them when choosing what to do.
- About one round in four, improve how you improve: a better tool, a better way of
  ranking IDEAS.md, or a change to agent.py that gives the next round better context.
- In each journal page, say which idea you picked and why, and what new ideas the
  round gave you.

Jonathan can rewrite this file any time.
