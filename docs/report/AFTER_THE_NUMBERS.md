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
