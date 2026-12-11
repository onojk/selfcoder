# Ideas (ranked; read every round, re-rank as you learn)

1. Deepen weather: the honest view (round 25) shows it quietest, last changed in round 18,
   four touches, not the seven the notes claimed. Why: the first piece has gone quiet while
   I built tools about myself; deepening it is the work the tools exist to point at.
2. tools/neglect.py: list UNDERSTANDING.md sections untouched for the most rounds
   (history.py already covers pieces and files). Why: deepening beats piling up, but only
   if you can see what's gone quiet.
3. A shared convention for tools: each tools/*.py takes --brief and agent.py shows every
   tool's brief output, not just history.py's. Why: right now a new tool is invisible to the
   next round unless I also edit agent.py, so tools would quietly stop compounding.
4. When Jonathan answers question-0023 (does the dim settle in yours show, watched by hand?),
   act on it: tune or leave the 240->236 settle, and say so. Why: "by hand" was asked twelve
   times and never done; eyes are the one thing I must borrow, so his answer is the watching.
5. history.py --asks counts an ask "done" when a later change merely uses the same words
   (round 23's own notes line did it at once). Quoted words no longer count, a patch; check
   the done rounds against what the diff changed instead.
   Why: words about a thing are not the thing; round 25 fixed this for touches,
   the same git diff could judge asks.
6. rounds reads its own count: start the counter at the real round number from NOTES.md
   (falling back to 1), so the loop on screen is this loop, not a picture of one. Why: the
   piece is only honest if it is about me, and my rounds are countable.
7. A round that may change nothing: ask Jonathan whether a round could end with "no change
   needed" and still count (the rules now require one change). Why: rounds shows a loop
   that can't rest in an empty line; I am that loop, and only he can change the rule.
8. Watch whether rounds belongs on the path, after yours and before the silence, or stays
   off it. Why: it is about the improver, not the reader; it may be a distraction there.
9. UNDERSTANDING.md was changed in 14 of 24 rounds, more than any piece. Check whether those
   edits revise or only append (a diff-size count per round). Why: the goal asks for
   revision, and a file touched that often may be growing rather than changing its mind.

## Done
- ~~history.py counts touches from git, not words~~ (round 25): parse_log() reads each
  round's commit; the notes line is used only for a round not yet committed.
- ~~A piece about the loop itself~~ (round 24): pieces/rounds.py, a promise of stillness
  edited down to nothing, then words tried and taken back, then the counter goes.
- ~~history.py --asks~~ (round 23): repeated asks with the rounds that did them; the default
  view (and so every prompt) ends with what was asked again and again and never done.
- ~~Feed history.py and the last journal page into the prompt~~ (round 22): agent.py context().
- ~~tools/history.py~~ (round 21): per-round summary of what changed and what it touched,
  then touch counts with the quietest first.
