# The student writes: what now?

[ANSWERS.md](ANSWERS.md) is for the assistant in the chat. At the top: how to answer (three short lines, one question, no verdict without the command), which command, the days. Then for every message we could think of: what it means, the one question to ask back, the next step with its paper, and what must not be said. **Read it whole once** (about 56 kB), then answer.

## Played with invented messages, 24 December 2026

An agent that had seen only ANSWERS.md answered as the chat. The messages are invented, in the voice of an impatient student. We judged the answers ourselves by the papers, one reader, so take the counts as rough.

| Round | Messages | Right | Wrong or no help | Dangerous |
|---|---|---|---|---|
| Old page | 80 | 64 | 7 | 9 |
| New page, the same 80 (it was repaired with them) | 80 | 78 | 2 | 0 |
| New page, 40 it had never seen, by another writer | 40 | 32 | 7 | 1 |
| After the next repair, the 10 worst again | 10 | 10 | 0 | 0 |
| After that repair, 30 it had never seen | 30 | 24 | 6 | 0 |

Dangerous = a verdict or number that was not there, or something unsafe. With the old page 52 of 80 answers were longer than three lines and 9 asked more than one question, with the new page none. The faults of the last round are repaired too, but nobody has played after that. **Expect about every fifth new message to have no good line:** then ask for a photo of the page, and open the page itself.

`python3 answers.py "drill did not go in"` shows the three lines that fit best. No network, nothing to install.

**Do not trust the program alone: read the message, then the line.** It only matches words. Measured with sentences by a helper that had not seen our words:

| Batch, before any repair for it | A right line among the first three |
|---|---|
| 60 sentences | 43 |
| 30 new ones, after the first repair | 15 |
| 40 new ones, after the second repair | 21, four of them had no line yet |
| 30 of the chat play, two repairs later | 17 |

After the repairs nearly all 280 are found, but that only shows the repair. **Expect about every second new sentence to be found.** A sentence that is not found: put it into `cases.json`, its words into the last field of the line in `rows.py`, run `python3 make.py`.

| File | What |
|---|---|
| `rows.py` | the lines, each with the exact words of its papers. Change them here |
| `make.py` | writes ANSWERS.md, stops when a paper, a file or a prediction line is gone or was replaced |
| `cases.json`, `test_answers.py` | the 306 sentences and the tests |

## The first real evening, played on 24 December 2026

Five first messages, all invented, five fresh readers with only the repository. Nobody made a verdict or a number up.

| Message | What the reader answered | Where it got lost | Repaired |
|---|---|---|---|
| "it went in lol" and page 4, 4 boxes full | read all right, no yes, named three missing lines and asked for the kilos | too much at once: three jobs and a question | one line next, the flat one; kilos only when the rest is full |
| page 4, nearly black | no number, two new photos asked for | no rule for a photo that cannot be read at all | a rule |
| only a film | saw one try past 2 cm that stops at the end, asked for the push and for page 4 | **no paper said a word about a film,** though two pages ask for it | a rule and a line |
| "didn't work" | asked what: print, drill or something else | the program said winch, heat stroke, drill flat | a line, found word for word |
| "do i really have to do this" | not today, less is fine, what is "this"? | no line, no day for 25 December | a line, and the day |

All five began at the front page and found no word for the AI in the chat there. They opened 1 to 10 files before the right one. Now the front page names both papers in its first line.

**Played once more after the repair,** two new fresh readers, other words: the photo with "yooo it went in" got one next step (the flat line, three tries, new photo), no yes, no wrong number. "nah didnt go", "is all this even needed" and "filmed it" got short right answers. One file before the right one. But the program was wrong for two of these three: now it knows messages that hold no thing at all. That last repair was tried with eleven short sentences, not played again.

## After a silence, played on 24 December 2026

"hi whats next" or an old page after 3 to 23 days, on 27 and 30 December, 3, 7, 9, 14 (20:00) and 16 January, once with nothing measured and once with the drill and half a garden done. Four fresh readers, 15 first messages, all invented. Nobody blamed, nobody sent a list.

- **Before:** the seven answers were right, but the readers had to find them against `--state`. On the last evening before the end of Diamond it said "today: nothing", with the hand-in at place 14 of 15 under "should be over". A half garden stood there as over. A page from last week had no rule.
- **Now** `--state` has a part ONE STEP TODAY: one step and one question for the day, from the days in `dates.json` and from what is measured. All eight answers of the second play used it and fitted the day. One of them named two steps: on 7 January Conrad stands beside the next test.
- What still fits after a late start stands in `started_late/STARTED_LATE.md`, not here.

Our own judgement, not from a paper: the question to ask back, and the order of the lines.
