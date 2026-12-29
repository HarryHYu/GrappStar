# A science fair experiment: which small anchor holds most in salt?

**One student, two evenings** (about 70 minutes of pulling each), card, table salt, water and a kitchen scale.

**Every number here is calculated, not measured.** Nothing was built or pulled. The forces are Broms' sum for a short pile; how unsteady a person's hands are is our assumption.

## The question

For the **same area** of card under the salt: which shape holds most, and does **depth** or **width** count more?

Five anchors of card: A wide (60 x 20 mm), B middle (40 x 30), C deep (30 x 40), D waist (narrow, a wide band, narrow, 45 deep), each with 48 squares of 5 mm under the salt, and H, the handle alone, as the control.

**Our calculated grams are on one separate page, `7_calculated_open_after_the_forecast.pdf`.** Do not open it, `design.py` or `design.txt` before your forecast is signed.

## Order of work

1. Read `6_in_your_own_words.pdf` and your fair's rules. Fill in `3_risk_sheet.pdf` with an adult.
2. **Forecast first:** `1_question_and_forecast.pdf`, signed, before the first pull. Only then page 7.
3. Cut the anchors (`5_anchors_to_cut.pdf`, print at 100 %), **two sets**: a fresh set for evening 2.
4. Two evenings, **54 pulls**: each anchor 12 times, the handle alone 6 times. Order by lot: each round, slips A B C D from a cup.
5. Log every pull (`2_logbook.pdf`), type it into a file `log.csv` (`pull,evening,anchor,grams,note`).
6. `python analyse.py log.csv --most C --counts depth` (with YOUR two guesses), or open `analyse.html`. Both give two figures and the verdicts: **holds, wrong or open**. By hand: `4_table.pdf`.

## One pull, the same every time (about 2.5 minutes)

**Lots, every round.** Stir the salt, level it with a ruler, tap the box 10 times. Box at the table edge, salt 6 cm deep. Push the anchor straight down, flat side to the pull, until its salt line is at the salt. Toothpick one finger in front of the handle. Thread from the hole over the box's rim to the cup, which hangs free. Pour water slowly until the handle touches the toothpick. Weigh cup and water. Write. Empty.

## Can it see a real difference? (simulated, `design.py`, `design.txt`)

A guess is called right or wrong only when one anchor beats the other in 80 of 100 pairs of pulls.

| One anchor truly holds | named correctly, hands as assumed | hands 1.5 x worse | hands 2 x worse |
|---|---|---|---|
| 3 x the other | 100 % | 100 % | 98 % |
| 1.5 x | 78 % | 38 % | 20 % |
| 1.3 x | 33 % | 14 % | 7 % |
| the same | fooled in about 1 % | 1 % | 1 % |

A difference of 1.5 times may well come out **open**: that is a result, not a failure.

## Mistakes that could make the verdict lie

[MISTAKES.md](MISTAKES.md): eleven of them simulated, and what catches each.

## What could be wrong

- Broms' sum was not made for anchors this small. The pulls decide, not the sum.
- Card may bend, above all D's narrow neck. Look, and write it in the log.
- Damp or dry salt changes all numbers. Rounds and lots spread that over all anchors.
- Your forecast is only worth something if it was written first.

## Files

`design.py` numbers and chances · `mistakes.py` the mistakes · `make_papers.py` the pages · `analyse.py`, `analyse.html` the result · `test_both.py` checks that both say the same (on simulated logs).
