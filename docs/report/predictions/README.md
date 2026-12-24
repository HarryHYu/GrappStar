# All guesses before the first test

24 December 2026. **Nothing has been tested.** This folder holds every guess that stands on a test sheet, so that the sums can be judged afterwards. **307 guesses,** and 17 older ones that were replaced. **Only 70 of them can be answered by the pages until 15 January.** The others are marked "not tested in these weeks" ([WHAT_IS_TESTED.md](WHAT_IS_TESTED.md)). That mark belongs to the mark of the list, so nobody can say afterwards "that one did not count".

**Student, do this once, best before the first test. 3 minutes, no printer:**

1. Open [PREDICTIONS.pdf](PREDICTIONS.pdf) on the phone and read the numbers.
2. Write by hand on any sheet of paper: "I have read the guesses. Mark (the ten signs from the page). Tests already done: none." Date, time, initials. An adult who watched: initials.
3. Photo into the chat and to that adult. Keep the sheet.

**A test is already done?** Sign all the same, and write which one and when. See "What can be proved" below.

![How a result will look, with invented numbers](pretend/result.png)

*Invented numbers. They only show what comes out.*

## After a test

**`python3 scripts/after_a_test.py FILE` does steps 1 to 3 for you.** By hand:

1. Your files go where they always go: `testkit/data` for the test kit. Garden pulls (`my_pulls.csv`) and sand test (`sand_short.csv`) go into this folder.
2. All other tests: write `measured.csv` here, one line for each guess: `id,value,tries,note`. The ids stand in [predictions.csv](predictions.csv). Stopped at the limit? The note begins with `at least`.
3. `python docs/report/predictions/score.py`. It writes `RESULT.md` and a picture: how often we were right against how sure we said we were, and which sum was too kind or too dark.

It needs 3 tries for most guesses, 5 for pulls. With fewer it says "too few tries".

## Were the guesses good, or only wide?

`RESULT.md` answers it in one small table, from the 10th question on:

- **We:** how many were right.
- **What our own percentages promised.** Fewer than normal luck allows: we were too sure.
- **A blind guess:** somebody who knows how far the ruler or the scale goes, and nothing else, with ranges as wide as ours. A range from 4 to 61 mm on a ruler that ends at 61 is right in 9 of 10 cases without knowing anything.

"Better than blind" is only said when pure luck gets that many or more in 5 of 100 cases at most. **Ten results are few:** even if our percentages are honest, the program can say it then in only about 4 of 10 cases, and in about 9 of 10 when all pages are done (calculated, last lines of [last_guesses.txt](last_guesses.txt)). An invented example with ten results: [pretend/first_ten/RESULT.md](pretend/first_ten/RESULT.md). There 7 of 10 are right, and it is **not** shown to be better than blind.

## What stands in the list

One line for each guess: the day it was fixed, the sheet, the question in plain words, what is measured, best guess, low, high, the sum it comes from, and **how sure we are** in %.

- **Two teams disagree? Both lines stay,** marked A and B or sum 1 and sum 2. For the dart in soil there are even three.
- **"How sure" is new.** No sheet had it. One judgement, by the team that knows all the sums, given on 24 December before any test. On average 60 %.
- **Some sheets had only a best guess.** Then the range was set on 24 December, also before any test. The column `range_from` says "today" there. 38 lines.
- **`reading`:** so much a ruler or a scale can be off. A value that close to the edge still counts as right.

**Not in the list,** because no result could prove them wrong: "0 to 3 of 3" on the drill sheet (four lines), and shares of 100 gardens, which one garden cannot test. Also not: the drill ends test, "pull it there", the button test, the weekend test.

## Nobody changes a guess

- `collect.py --check` and `docs/build/test_predictions.py` go red when a sheet says another guess than its line, when a line was changed, or when one is missing.
- **A new guess before its test is allowed:** a new line in `collect.py` with its own date and `replaces="old id"`. The old line stays. Then `python collect.py` and `python make_page.py`.
- **It has happened once already,** on the first evening: the one motor sheet went from 3 to 8 seconds to 4 to 5, before any test. The check saw it. Both lines stand in the list, only the new one counts.
- The whole list has a mark of ten signs. It stands on the page you sign. One changed number, and the mark is another one.
- **That is no lock.** Somebody who changes list, marks and page together is not caught by the program, only by your signed paper and by the dates in git.

## What can be proved, and what not

- **The date in a git commit proves nothing.** The computer that writes the commit sets it.
- **GitHub keeps its own clock.** The page "Activity" of the repository lists every push with the time on GitHub's computer. The number of the commit belongs to exactly one content, and from that content `collect.py --check` makes the mark. So anybody can see: this list was there at that time at the latest. Looked at on 24 December: it works.
- **It does not prove that no test was done before.** No history can. Only the signed sheet with a witness speaks about that, and the dates on the test forms.
- **It holds as long as the repository stays public and is not deleted.** We do not know how long GitHub keeps that page. The photo at an adult does not hang on it.
- **Tested before signing?** The honest sentence: "guesses fixed on GitHub on 24 December with mark (ten signs), not signed before the test".
- **The 19 newest lines** ([LAST_GUESSES.md](LAST_GUESSES.md)) were written on the evening of 24 December. A drill test on that day or before does not count for them. The program leaves them out by itself.

## The three we trust least

1. **The dart holds 20 to 60 N in settled soil** (test kit, 20 % sure). Our newer sums say that the drills hardly get deep enough: 2 to 10 N in the middle.
2. **The scoops dig into table salt** (40 to 45 %). One of our two sums says that they slide on top: then 25 g instead of 160.
3. **The pull after one turn on the spot** (40 and 45 %): 1.6 kg or 0.4 kg, the two sums are 4 times apart. At least one must be wrong.

## Weak points

- **Changed on 24 December 2026, before the first pull:** two guesses about the same pulls (two sums, or two sheets) count as one question. In the evening, still before any pull: when only one of the two is right, that is half a point. Before, both had to be right, and two sums whose ranges do not touch could never win that. Before that, the sand pulls counted for two sheets. And "how many times as much" in the garden is now the same middle as in the garden program, so that one number stands everywhere. No guess was changed.
- Many lines of one sheet come from one garden. They are right or wrong together. So the program also counts every sheet only once.
- Wide ranges make it easy to be right. The program says how many were 10 times wide or more.
- "Too kind" and "too dark" need at least three lines to mean something.

Files: `last_guesses.py`, `collect.py`, `predictions.csv`, `fixed.txt` (marks), `score.py`, `make_page.py`, `pretend.py` and `pretend/` (all invented).
