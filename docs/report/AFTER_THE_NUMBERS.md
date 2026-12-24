# After the numbers

What to do when the January numbers are in. Rehearsed on 24 December 2026 with **invented** data, in a copy outside the project: drill 24 tries, small screw 2 of the first 3, garden 12 rounds of which 9 whole, cart 6 rounds, scoop 5 rounds. Nobody has tried this with a real phone file.

## 1. The commands, from the project folder

| | Command | What fills itself |
|---|---|---|
| 1 | `python3 scripts/after_a_test.py FILE --day 2027-01-03` once for each saved file | a table of the numbers in the long report, the table of the short report, the plan, pages of facts for the logbook, the comparison with our guesses |
| 2 | `python3 docs/report/what_would_change.py --mine docs/report/predictions/sand_short.csv --screw open` (or `pass`, `fail`) | says your answer, or why there is none yet |
| 3 | `cd docs/report/paper/cart_paper`, then `python3 cart.py from-sand ../../predictions/sand_short.csv my_pulls.csv 5.0` (5.0: what cart and load weighed), `python3 cart.py analyse my_pulls.csv real`, `sh make_cart_paper.sh real` | the outdoor half of the cart paper |
| 4 | only after all 12 garden rounds, at least 8 of them whole: `python3 docs/report/paper/garden_pulls/fill.py docs/report/predictions/my_pulls.csv` | the garden paper. Before that it refuses |
| 5 | `python3 docs/report/make_report.py --pdf-only` | the PDFs of both reports, **with their old sentences** |
| 6 | `python3 -m pytest -q docs/build/test_nothing_yet.py` | names every sentence that is no longer true |

Commands 3 and 4 need LaTeX. A wrong file: `python3 scripts/after_a_test.py --undo`.

With the invented data: command 2 said **no answer yet**, because 2 of the first 3 screws is not the end of the screw's test (ten more). Command 4 filled the garden paper: all 12 rounds were pulled and 9 were whole. With 11 rounds, or 7 whole ones, it refuses.

## 2. What you type yourself, in this order

In the short report a note `DECIDE` stands above each place (not printed), and command 1 lists the lines. It gives a question, never the sentence.

1. **Short report, first page:** "Nothing has been tried in soil or sand yet." and "We have not tested this yet." Say what was tried, on which day, and that it was one garden and one sandbox.
2. **Short report, the table "What will be measured":** command 1 fills the columns Measured and Date itself. Look at each box; an empty one has no number yet, say why. Never change the column "Our guess".
3. **Short report, chart and text beside it:** "White marks: our own guesses and sums, never tested", "because we found nobody who measured it on a robot that is dug in", and after the scoop "Nobody has tested that yet." Your cart and scoop numbers stand beside the guesses, not in their place.
4. **Long report, "Read this first" and title line:** "No drill of the dart has been in soil.", "before field tests".
5. **Long report, the summary table and sections 7.5 and 12:** "Nothing is tested.", "nobody has tried one drill yet", "Nothing of ours is measured yet.", "Untested: everything in sections 7 and 8."
6. **README, the box "Honest state".**
7. **WHAT_WOULD_CHANGE_THE_ANSWER and WHAT_THE_TESTS_MUST_ANSWER:** "Nothing has been measured."
8. **Cart paper:** "This is the plan of a test of that pull", and everywhere it says eight rounds at the table, if you pulled none there. The table half stays red.
9. **Poster:** all its gaps, by hand, and only after all 12 garden rounds, at least 8 whole.
10. Then `python3 docs/build/test_nothing_yet.py --write`, and run command 6 once more. It is done when it passes.

Our guess for the whole list: **one to two hours**, most of it reading each sentence against what really happened. Nobody has timed it.

## From notes to pages

The plan says "Write" on 29 and 31 December, on 2 January and up to 7 January, and the text is planned with 3 to 5 double spaced pages (**look at the official page first, it decides the length and what the text must say**). Played on 24 December 2026 with **invented** numbers: every form filled, then only what stands on it put into plain notes.

| After | On paper then | Plain notes, words | On no form |
|---|---|---|---|
| Drill, pages 4 and 6 | own guess, mm and "going" for each try, some kg, ground dry or moist | 134 | what looked or felt different, and in which try |
| Small red screw | depth, a few kg | 57 | where it stopped, how that felt |
| Garden, page 8 | own guess, 36 kilos, which rounds were void | 97 | the holes, stick beside screw |
| Salt, page 9 | ten times Y or N | 47 | what the scoop did when it was N |
| Sand, page 12 | 8 kilos, wheels, how deep it was dry | 99 | what the sand did around the wheels |
| Films | what happened, with ruler and scale | 0 | why, and what somebody thought |
| **All five** | | **434** | |

A double spaced page holds about 300 to 400 words (laid out: 375 to 435 without any paragraph, so less with them). **So all five tests together fill 1 to 1 1/2 pages, the drill alone less than half a page.** One reader wrote these notes once: take the words as rough.

**What follows from it**
1. **One question, the same evening, one minute,** spoken or written into one note on the phone. `after_a_test.py` puts it first in its list; the last column above is the same question. In January the answer means looking through all films again, and a film does not know what somebody felt or thought. Our guess: that saves about an hour.
2. **The second question, on every evening:** What did you think before, what do you think now? It is the only part of the story that no paper of ours has.
3. **The other 2 to 3 1/2 pages come from no test,** so they need not wait for one. A day with "Write" and no new number is for these, from the student's head, spoken first: Who gets stuck, and what does it cost them? What have others done already? What is your idea in your own words, and what did you drop on the way? Who did you ask, and what did they say? What did the AI tool do, and when did you not believe it? More questions: [TWELVE_MINUTES](../learn/judges/TWELVE_MINUTES.md), part 2, and [QUESTIONS](logbook/QUESTIONS.md), 5, 9 and 10. Facts to look up: [WHAT_IS_IT_FOR](WHAT_IS_IT_FOR.md).
4. **Do not fill pages with tables.** A list of 36 kilos is no page of text. One number with its number of tries, and what it does not tell, is enough for each test.

The chat asks and checks numbers. It writes no sentence for the hand-in, also no example.

## If the results are bad

Played through on 24 December with invented bad results.

| Result | What carries it | Still worth reading? |
|---|---|---|
| The drill never goes in | the numbers table of the long report, "0 of 3" in the short one. The chart row says "our dart, if its drills get in" | Yes: a named idea failed a test that was written down before. The chart and figure 7 of the long report are calculations for drills that are in: say beside them that yours did not get in |
| Garden still "not decided" after 20 rounds | the garden paper's second figure (every pull, both ratios with their ranges, our guess in grey) and its table of all pulls | Yes: it can say which large differences are ruled out, and it never says the pieces are equal |
| Rain ends the cart after 3 rounds | a figure of which rounds were pulled. No kilos, no comparison | As a result, no. As a plan, yes. Say why it ended, or go again |

## 3. What NOT to conclude

**Not that an anchor pulls a robot out.** A helper turned the wheels, not a motor. The scoop was laid down by hand, not thrown. One drill turned by hand is not the dart drilling. Two screws of three are not a pass. A garden with rounds missing says less than a whole one. One garden and one sandbox are not "soil" and "sand".

The screw and peg paper gets nothing from these five tests: it has its own.
