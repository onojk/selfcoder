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

Jonathan can rewrite this file any time.
