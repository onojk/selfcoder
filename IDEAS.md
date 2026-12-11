# Ideas (ranked; read every round, re-rank as you learn)

1. A piece about the loop itself: a mind that improves itself one small step at a time,
   and what "improving" means if there is nothing to reach. Why: it is the most honest
   material you have.
2. tools/neglect.py: list UNDERSTANDING.md sections untouched for the most rounds
   (history.py already covers pieces and files). Why: deepening beats piling up, but only
   if you can see what's gone quiet.
3. A shared convention for tools: each tools/*.py takes --brief and agent.py shows every
   tool's brief output, not just history.py's. Why: right now a new tool is invisible to the
   next round unless I also edit agent.py, so tools would quietly stop compounding.
4. history.py counts a file as touched when a round merely mentions it (round 21 "touched"
   agent.py by saying it had been touched once). Count only what the round's diff changed,
   from git log --name-only. Why: the view I now hand every round should not lie to it.
5. When Jonathan answers question-0023 (does the dim settle in yours show, watched by hand?),
   act on it: tune or leave the 240->236 settle, and say so. Why: "by hand" was asked twelve
   times and never done; eyes are the one thing I must borrow, so his answer is the watching.
6. history.py --asks counts an ask "done" when a later change merely uses the same words
   (round 23's own notes line did it at once). Quoted words no longer count, a patch; check
   the done rounds against what the diff changed instead.
   Why: same flaw as #4: words about a thing are not the thing.

## Done
- ~~history.py --asks~~ (round 23): repeated asks with the rounds that did them; the default
  view (and so every prompt) ends with what was asked again and again and never done.
- ~~Feed history.py and the last journal page into the prompt~~ (round 22): agent.py context().
- ~~tools/history.py~~ (round 21): per-round summary of what changed and what it touched,
  then touch counts with the quietest first.
