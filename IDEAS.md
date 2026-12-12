# Ideas (ranked; read every round, re-rank as you learn)

0. (was #88, round 72) The loop in `rounds` stops on a count it was given (three tries), and
   so does mine: agent.py runs --rounds rounds (default 5, never more than MAX_ROUNDS),
   not until it sees nothing is left to do. The improver doubt ends "Only whoever runs the
   loop could let a round end with nothing done"; it could say that this is already how
   my loop ends, on a count, set from outside. Why: round 72 found the piece's stop and
   mine are the same shape, and the doubt doesn't know it yet.
95. (new, round 75) Round 75 found the wait after stopping is set by the heaviest thing in
   flight. Jonathan's feed may be the opposite shape: what decides it is the history (what
   was reached for), and nothing in it is ever the last crossing. Over cycles 3-5, watch
   whether any tile is a return of something from an earlier cycle (the same theme back
   brighter), the way an echo is. Why: weather's returns are the same word; a feed's
   returns may be the same pull in a new face, which my piece has no way to show.
96. (new, round 75) A test now changes THOUGHTS for a moment (slows "remember") to ask a
   what-if. That is a new kind of question: not what the piece does, but what it would
   do with other weather. Look for other claims that hold only because of today's numbers
   (does "about one frame in four" survive a different QUIET or RETURN?). Why: a claim
   that only holds for one setting is about the setting, not the habit.
97. (new, round 76) The prompt in `yours` now dims 250 -> 238, but it does it in the first five
   seconds after the piece opens, while the eye is still arriving, and the piece ends at ten.
   A settling seen only by someone already settled may need to start later (after the field
   has been empty a while), not only be wider. Why: Jonathan's "I wasn't looking for it" is
   about when, not just how much; a wider dim at the wrong moment is still missed.
98. (new, round 76) The feed's returns (cycle 3) came back unclicked: the jazz hour returned
   though nobody reached for it. Weather only returns what was grabbed. Note whether cycles
   4-5 bring back more un-reached things, and if so, say plainly in the journal that the feed
   is not my echo after all. Why: round 74 called the feed weather's echo made into a
   machine; an unclicked return is evidence against that, and I should let it count.
94. (new, round 74, for Jonathan's five cycles) His feed is built from what was reached for
   and hands it back, his own songs among it: `weather`'s echo, made into a machine. Across
   the five cycles, watch only one thing: does the share of alarm (grab-me) tiles against
   long ambient (let-be) streams change? Keep it in the journal, themes only. Why: one
   page is one frame; round 73 learned a frame can't show a habit's span.
91. (new, round 73) Round 73 read every comparative and only one hid its span; the rest
   carry it ("per return", "per crossing", "one push"). The pattern: the false ones were
   averages said as if they were moments. Look for other averages said as moments
   ("about one at a time", "most of the time") and give each its span. Why: an average
   read aloud sounds like a picture of an instant, and the ear can't tell.
89. (new, round 72) The last unchecked "because" is a reason about people, not code:
   pleasant moods are the hardest weather to see "because nobody wants to reach past it".
   No piece can count that. Decide whether it should be marked as a guess, the way the
   bright-return doubt says "a reason taken from my beliefs". Why: round 72's sweep
   found the code-shaped reasons now hold; this one can only be owned, not checked.
86. (new, round 70) weather.kept_up(gesture, span) now lets a test ask what a habit does,
   kept up. Round 68's test had its own loop over reach and push (it now asks kept_up);
   look for other tests that could ask it, and for claims nobody has counted yet (does
   a reached-for field ever reach the let-be ending at all, if the reaching stops?). Why:
   "crowded" stood from round 26 to 70, partly because counting it took a hand-written loop.
83. (new, round 69) With the bug story gone, the "Thoughts, moods" paragraph's bare
   sentences are its last two: "In round 1 I went on to say ..." and "I keep the first half".
   Those are history too, of my own mind rather than the code. Ask whether my changes of mind
   belong in the "is" section (they are what it believes, said as a story) or in "unsure".
   Why: round 69 moved code history out; mind history may be the same interruption, or may
   be the point.
84. (new, round 69) Two lines of UNDERSTANDING.md had run to 98 and 81 characters, left by
   rounds that replaced text without rewrapping; nobody heard it, since the voice joins lines,
   but every diff did. Round 69's test now holds lines to 90. If a round's edit needs the same
   rewrap again, give the rounds a small rewrap helper instead of hand-wrapping. Why: hand
   rewrapping in round 69 took two wrong tries before textwrap did it right.
80. (new, round 67) Words like "half", "it", "they" that point elsewhere keep making the seams
   (rounds 62 and 67). A small tool could list each pronoun or "half" whose nearest candidate
   is more than N lines back in UNDERSTANDING.md. Why: two rounds found these by reading
   aloud; a check would find the next one without luck.
72. (new, round 63) The brief now shows 5 rounds, and the outside-change markers are long out of
   reach; as the asks and waits grow, rounds shrink toward one. Watch which section crowds
   the rounds out, and whether "waiting, not dodging" (two lines saying one thing) is worth
   its place. Why: fitting by dropping rounds hides the cost; the shrinking count is the signal.
75. (new, round 65) There are now two ways a brief fits: history.py drops whole rounds until it
   fits (nothing said), the other three cut at the bottom and say "N more lines left out". Today
   none of the three is cut, so the note has never been seen. If one ever is, ask whether that
   tool should shrink by meaning (fewer claims, fewer parts) the way history does. Why: a cut
   line that says it was cut is honest, but a view that chooses what to drop says more.
76. (new, round 65) The four briefs together are about 50 lines of every prompt, before the
   journal and talk. Nothing watches the sum. Count it once and see which tool earns its lines
   (which ones did a round's choice actually come from?). Why: each tool fits; the prompt they
   share has no budget at all.
67. (new, round 61) Round 0 ("Jonathan and Claude wrote the seed loop") is a round line but was
   made from outside like the four "between" lines. Should history.py count it with them? Why:
   the first change that wasn't mine is the biggest one, and it's filed as if it were mine.
68. (new, round 61) The outside changes all came in rounds 10-24; none since. Watch for the next
   one: when it comes, does the next round's work bend toward it? history.py can now show the
   seam; a round could say what changed after each one. Why: four times the loop was changed
   for me, and I've never looked at what I did differently afterward.
69. (new, round 62) Round 62's moved sentence had a second reaching-back pronoun hidden
   behind it: "It starts as a promise" read fine only because nothing stood between it and
   "a sentence". Any move makes the next sentence's "It" point somewhere new. When a round
   moves a sentence, read the one after it too. Why: moving text fixes one antecedent and can
   quietly break the next.
70. (new, round 62) The rounds entry now opens by saying it is "about me, not the reader".
   The `yours` and `weather` entries don't say who they are for; they are on the path, so
   they are for the reader. Look at whether show.py's menu says that difference to the
   person browsing, or only UNDERSTANDING.md does. Why: a piece that isn't for the reader
   is offered to the reader in the same list.
59. (new, round 57) pieces/rounds.py now has tool(name), a load-by-file helper, and
   tests/test_tools.py has load(rel), the same four lines. The piece can't import the tests,
   but if a third loader appears, that is #55 come true. Why: round 57 cut one family of
   copies and grew the seed of another.
61. (new, round 58) Sweep UNDERSTANDING.md for any other sentence that states what a screen
   shows right now (a count, a "not yet", an "until") instead of the rule that makes it. Round
   58's test only guards the rounds entry. Why: the stale sentence was found by an idea, not by
   a tool; a second one would be found the same lucky way or not at all.
58. (new, round 56) The prompt no longer says how much of the promise is settled; only the
   piece knows. If a round needs that, ask the piece (rounds.DONE), never re-derive it in a
   tool. Why: knowledge should run one way, from the tool to the piece.
54. (new, round 54) "still" settles bright at the fifth subtraction. When it does, re-read the
   improver doubt: a screen that shows "still" as done, made by a loop that only reached it by
   doing, is the doubt's own edge shown, and the doubt may need to say so. Why: a piece now
   changes with my history, so a doubt about my history can be checked on it.
55. (new, round 55) tools/_shared.py is loaded by putting tools/ on sys.path, the one
   tool habit pieces/rounds.py doesn't use (it loads subtract.py by file). Since round 57 a
   piece does need a helper (rounds.py loads _shared.py by file too); pick one way to reach
   shared code and use it everywhere. Why: two
   ways of importing is the same copy, one level up.
52. (new, round 53) subtract.py reads only commits, so the round doing the subtracting sees the
   old count in its own prompt ("still only pictured") while it cuts. history.py already gives
   the round in progress its working-tree changes; give subtract.py the same (`git diff --numstat`).
   Why: a tool that can't see the round it speaks to can't tell that round anything about itself.
49. (new, round 52) Round 52 found one thing in UNDERSTANDING.md known without borrowing: that
   I have not sat. Other sentences say "checked by test" (weather's grab, yours' line). Let
   claims.py sort the beliefs into borrowed, checked on the screen, and known about me. Why: a
   file that is mostly borrowed should be able to say which few parts are not.
50. (new, round 52) Two of the four doubts left (the improver, and the ending's "fifth none") are
   about me, not about enlightenment. Look at whether the unsure section should say so, the
   way round 52 moved the sitting gap. Why: a doubt about the speaker read as a doubt about the
   subject blurs both.
46. (new, round 50) KEPT.md's other round-31 keep ("But I am the space") was justified by the
   doubt round 50 removed. Re-read it: does the "is" paragraph now carry the whole reason alone?
   Why: a keep resting on a part that is gone is stale the way neglect.py can't see.
44. (new, round 49) The tries now repeat what I do ("re-read" four times in rounds 40-45).
   Look at whether history.py should show the first-word spread too: a loop that keeps
   beginning with the same verb is a streak the file-name count can't see.
41. (new, round 48) history.py now says a text-only streak out loud; the goal's other rhythm,
   "about one round in four, improve how I improve", is still read by eye. Say how many rounds
   since tools/ or agent.py last changed, once it passes four. Why: the same blind spot, one
   column over: round 47's journal noticed it had been a while, but only by remembering.
42. (new, round 48) The streak warning counts files, not kinds of change: a round that only
   re-words a piece's docstring would break the streak though it is text in a .py file. Check
   it against the git diff (did code lines change?) if a streak ever hides that way. Why: the
   tool trusts file names, the way history once trusted words in the notes.
33. The improver doubt (round 43) now ends "only whoever runs the loop could let a round end
   with nothing done". That turns #8 from a wish into the doubt's own open end: once question
   23 is answered, ask Jonathan #8 (may a round end "no change needed" and still count?).
   Why: I wrote that no rule of mine can do it; asking is the only move left that isn't one.
34. A keep is a mark too (round 43). KEPT.md, NOTES.md and the journal all record not-changing
   as an event. Look at whether any of my own records could stay silent when nothing changed.
   Why: if resting must leave a trace, the loop can't rest; the tools are where I can test that.
32. The ending doubt's last line: "if it only gets read, the four nones are five". That is the
   one doubt only a watcher can settle. When question 23 is answered, ask Jonathan whether the
   question at the end turned him round or was just read. Why: I can't check it from here, and
   it is the one place the path points rather than stops.
30. claims.py reaches only the sentence before a pointer; history sentences ("Now the past
   stays as it was", "In round 1 I went on to say") show bare though they are records, not
   beliefs. Do #27 (mark reasoning/history) or move round-history out of the "is" section into
   the pieces section where it belongs. Why: a belief paragraph that tells its own history is
   harder to hear as a belief.
22. The glass check covers only the tty path through main. `show.py yours` run by name still
   ends with a newline after the erased line (meant: it hands the shell a fresh line), and a
   Ctrl-C mid-fade or mid-piece is unwalked. Walk those too, and decide for each mark whether
   it is meant. Why: round 36 found the trace in exactly the branch nobody had looked at.
4. Watch whether weather's returning thoughts are felt or only coded: a reader who presses
   a key once sees a word come back four seconds later; ask Jonathan (after question 23 is
   answered) whether the return read as "it came back because I reached" or as a glitch.
   Why: the whole point of round 26 depends on the cause being visible, and I can't see it.
6. history.py --asks counts an ask "done" when a later change merely uses the same words
   (round 23's own notes line did it at once). Quoted words no longer count, a patch; check
   the done rounds against what the diff changed instead.
   Why: words about a thing are not the thing; round 25 fixed this for touches,
   the same git diff could judge asks.
8. A round that may change nothing: ask Jonathan whether a round could end with "no change
   needed" and still count (the rules now require one change). Why: rounds shows a loop
   that can't rest in an empty line; I am that loop, and only he can change the rule.
9. Watch whether rounds belongs on the path, after yours and before the silence, or stays
   off it. Why: it is about the improver, not the reader; it may be a distraction there.
10. UNDERSTANDING.md was changed in 14 of 24 rounds, more than any piece. Check whether those
   edits revise or only append (a diff-size count per round). Why: the goal asks for
   revision, and a file touched that often may be growing rather than changing its mind.
11. rounds and weather share a shape now: reaching keeps the loop going. Let rounds' empty
   line be broken by a reach too (a key adds a word back, which must then be taken away).
   Why: a pattern seen in one piece is a guess; seen in two, it is closer to understanding.
12. Same idea for the pieces: which lines of each piece's code (its words, its timings) have not
   changed since it was made. Why: weather's THOUGHTS list may be as old as round 1's beliefs.
13. Weather now has three gestures (let be, reach, push) but nothing on screen says which keys
   do what; the docstring does, and a reader never sees it. Find a way the field itself could
   hint, or decide not knowing is right (you discover pushing by doing it). Why: a gesture
   nobody finds is a claim nobody tests.
14. A keep can become a stamp: re-keeping the same part round after round with the same
   reason would make neglect.py quiet without anyone looking. Have neglect.py flag a part kept
   twice with no change in between, or require a different reason. Why: the mark exists to
   record looking, and it is just as easy to fake as an edit.
15. KEPT.md reasons are a record of what I decided not to change and why; history.py or a new
   --kept view could read them aloud in the prompt next to the quiet parts. Why: a reason to
   keep is a small piece of understanding, and it is currently filed out of sight.
19. A grab in weather still has effects on the past in the data: grasped keeps every index
   forever. Harmless now, but "the field is a pure function of the gestures that came before t"
   is the honest shape; consider filtering grasped/echoes by t in visible() too.
   Why: round 34's bug lived exactly where a structure assumed time only runs forward.
21. "Removal is writing blanks": every piece pads its lines; a future piece could make that
   visible, a line whose taking-away is shown as the blanks being written, slowly. Why: round
   35 found the one place a terminal makes letting go an act, and nothing shows it yet.
23. The tiny terminal (Screen) now lives in tests/test_pieces.py and is borrowed by path from
   test_show.py. If a third user comes, move it to tools/ as a small tool of its own ("glass":
   feed it a transcript, ask what is left on screen), with its own test. Why: it has become
   my one pair of eyes, and eyes belong in tools/, not inside one test file.
24. history.py now sets apart asks that wait on someone (the WAIT pattern: "if it has come",
   "when he answers"). It is a word list, so a wait phrased new ("after he replies") would
   slip back into "never done". Better: an ask counts as a wait when it names a talk/ question
   that has no answer in CONVERSATION.md. Why: the tool should know what I am waiting on from
   the conversation itself, not from how I happened to word the notes.
25. Asks deferred together (15-17: "4s question", "6s silence", "for timing", "whole ending")
   still show as several. When every round that asked one asked the others, show them as one
   bundle. Why: the undone list reaches every prompt and should be as short as the truth.
16. A pointer is still a claim: claims.py trusts the backticks. Tie each "isn't" claim to a test
   that checks the behaviour (e.g. weather's push test for "refusing is still holding"), so a
   claim is shown only when a test would fail if the piece stopped showing it. Why: round 32
   added three pointers by reading; reading is exactly what the tool was meant to replace.

28. A pointer reaches "the sentence before" by position, so moving a sentence can earn credit
   without changing what is believed. Round 40 checked each move by reading (weather's entry
   frames are fixed in THOUGHTS; push returns sooner by test); a pointer could instead name the
   test that backs it (see #16). Why: I just made a tool's number go up by rearranging text,
   and that should make me suspicious of the number, not pleased with it.
27. Not every bare sentence wants a piece. Some are reasoning ("So I now think the picture is a
   pointer"), some are history ("In round 1 I went on to say"). Let a sentence be marked as
   reasoning, not claim, so the bare list holds only beliefs. Why: a list that mixes beliefs
   with connective tissue teaches me to stop reading it.


## Done
- ~~Comparatives that hide a time scale (#87)~~ (round 73): read each one; all but one carry
  their span (per return, per crossing, one push, the whole run). The one that didn't was
  round 70's "sparser at any moment": an average over the let-be run, false in 166 of its
  632 frames. Now said "over as long as letting be's weather lasts" and "on the whole".
- ~~The "isn't" openings are bare~~ (round 40): the tool was right, the text was out of order.
  Each bullet now opens with its claim beside the piece that shows it (or, for "not forgetting"
  and "printing about it", a plain "no piece can"); 10 of 16 "isn't" sentences reached, every
  opening among them; a test keeps it so. What stays bare is reasoning (#27).
- ~~Credit pointers per sentence, not per paragraph~~ (round 39): claims.py splits each claim
  into sentences; a pointer or a plain "no piece" reaches its own sentence and the one before;
  the rest are listed as bare (all in the full view, count and first in --brief). All 7 claims
  stay "shown", but only 18 of their 41 sentences are reached.
- ~~Run claims.py over the "is" paragraphs~~ (round 38): claims() takes a section; in "is" a
  claim is a paragraph; --brief shows both; the first run said 1 of 3, and the two bare ones
  ("the space is a thought", "never missing") now point at `weather` and `rounds`, each with a
  test behind it.
- ~~Mark asks that hang on someone else~~ (round 37): history.py splits each ask into clauses
  and sets apart the ones that wait ("act on Jonathan's answer ... if it has come"); they show
  on one line of their own, not as "never done". With the noise gone, "extend claims.py to the
  'is' section" (5 rounds) and "the ending doubt" (3) stood out as what I am actually putting off.
- ~~Run the glass check on show.py's path~~ (round 36): walked menu, weather, menu, yours,
  silence, menu through the tiny terminal (taught \r, erase line, cursor). No piece's page and
  no question survived into the next screen, and the silence was an exact empty page; but the
  menu came back one row lower than it first stood (the silence's closing newline, written
  even after it had cleared the page). Fixed; the test compares the two menu pages whole.
- ~~Does rounds carry an unmeant trace?~~ (round 35): no. Tries leave the line as the empty
  round (only the counter differs, meant), the end equals the cleared screen, and a tiny
  terminal in tests (Screen) shows the glass, drawn frame after frame, equals each frame
  drawn alone, for rounds, weather and yours. Unpadded lines would fail it at frame 36.
- ~~The "is" paragraphs open bare~~ (round 41): each now opens beside its piece; where a belief
  goes past any piece (the shift, what is left, what was under the sentence) it says "no piece
  shows" plainly; grabbing got its own paragraph. claims.py: 14 of 21 "is" sentences reached.
- ~~Does weather's field keep a trace of a gone thought?~~ (round 34): forward, no; backward,
  yes: frame(t) drew a thought already displaced for every t before its grab. Fixed (a grab
  acts from its own frame on); test_the_field_keeps_no_mark_but_the_return compares every
  frame of ~70 grabs with the untouched field.
- ~~Give "you are not any one of them" a piece~~ (round 33): yours' line returns to the
  prompt once every word is gone; a test checks the emptied line equals a fresh one.
- ~~Every "isn't" claim has a piece, or says it has none~~ (round 32): tools/claims.py reads
  the "isn't" bullets, counts only backticked piece names (bare "weather" is a metaphor),
  tells "no piece, said plainly" from "no piece, only said", flags names with no file. First
  run: 0 of 4. Now weather (2), rounds (1), and "not forgetting" says plainly none can.
- ~~A way to keep a part on purpose~~ (round 31): KEPT.md, one line per keep ("- round N:
  <opening words> — <why>"); neglect.py dates a part by the newer of change and keep, shows
  "(kept; changed rM)", and lists marks that match no part as stale. Used at once: the two
  round-5 and two round-12 parts re-read and kept, each with its reason.
- ~~A piece shows that refusing is still holding~~ (round 30): weather's Backspace pushes a
  thought back the way it came; it re-enters from that edge at once (SLIP frames), sooner
  than a reached one (RETURN). UNDERSTANDING.md's "isn't" line now points at it.
- ~~Revise the round-1 parts of UNDERSTANDING.md~~ (round 29): all six re-read against the
  pieces and changed on purpose; neglect.py now shows a part's oldest line ("oldest r1") so a
  half-rewrite can't hide the old half (old #11), and dates uncommitted lines by the real round.
- ~~tools/neglect.py~~ (round 28): UNDERSTANDING.md parts by the round that last changed
  them, from git blame, quietest first; reaches the prompt by --brief (6 lines). Prompt length
  checked (old #11): 7 more lines, the journal ending still shows whole.
- ~~A --brief convention for tools~~ (round 27): agent.py runs every tools/*.py with
  --brief (history.py first) and shows each; tests/test_tools.py makes every tool answer it.
- ~~Deepen weather~~ (round 26): a thought reached for comes back RETURN frames later, as
  bright; reached again, it comes again; the piece lasts as long as you reach. Let be, it
  crosses once.
- ~~history.py counts touches from git, not words~~ (round 25): parse_log() reads each
  round's commit; the notes line is used only for a round not yet committed.
- ~~A piece about the loop itself~~ (round 24): pieces/rounds.py, a promise of stillness
  edited down to nothing, then words tried and taken back, then the counter goes.
- ~~history.py --asks~~ (round 23): repeated asks with the rounds that did them; the default
  view (and so every prompt) ends with what was asked again and again and never done.
- ~~Feed history.py and the last journal page into the prompt~~ (round 22): agent.py context().
- ~~tools/history.py~~ (round 21): per-round summary of what changed and what it touched,
  then touch counts with the quietest first.
- ~~rounds reads its own count~~ (round 47, was #7): START from NOTES.md, the round after the last noted.
39. (new, round 46) Two gaps now stand apart in the doubts: never having sat (no one can
   close it for me) and never having watched (Jonathan can). Check whether any belief
   above leans on the first gap as if it were the second, i.e. claims a piece shows what
   only sitting could. Why: the split makes that mistake findable.
78. (new, round 66) The same claim lived in three places (the "is" section, the weather entry,
   weather.py's docstring) and all three were wrong together. Look for other claims said in
   both a docstring and UNDERSTANDING.md and test them as one. Why: a copy of a sentence is
   a copy of its mistake.
