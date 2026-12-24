# One sentence comes back: what now?

[ANSWERS.md](ANSWERS.md) is for the assistant that reads the student's messages. For every result of envelopes 1 to 3 (and the leg motor test): what the student may write, what it means, the one question to ask back, the next step with its file, the prediction line it fills, and what must not be concluded.

`python3 answers.py "drill did not go in"` shows the three lines that fit best. No network, nothing to install.

**Do not trust the program alone: read the message, then the line.** It only matches words. Measured with sentences by a helper that had not seen our words:

| Batch, before any repair for it | A right line among the first three |
|---|---|
| 60 sentences | 43 |
| 30 new ones, after the first repair | 15 |
| 40 new ones, after the second repair | 21, four of them had no line yet |

After the repairs all 130 are found, but that only shows the repair. **Expect about every second new sentence to be found.** A sentence that is not found: put it into `cases.json`, its words into the last field of the line in `rows.py`, run `python3 make.py`.

| File | What |
|---|---|
| `rows.py` | the lines, each with the exact words of its papers. Change them here |
| `make.py` | writes ANSWERS.md, stops when a paper, a file or a prediction line is gone or was replaced |
| `cases.json`, `test_answers.py` | the 130 sentences and the tests |

Our own judgement, not from a paper: the question to ask back, and the order of the lines.
