# The student writes: what now?

[ANSWERS.md](ANSWERS.md) is for the assistant in the chat. At the top: how to answer (three short lines, one question, no verdict without the command), which command, the days. Then for every message we could think of: what it means, the one question to ask back, the next step with its paper, and what must not be said. **Read it whole once** (about 51 kB), then answer.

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

Our own judgement, not from a paper: the question to ask back, and the order of the lines.
