# The plan for the pins, fixed before the first pull

(The cart has its own plan: CART_PAPER_PROTOCOL.md.)

Pattern for a pre registration. **Write it again in your own words** before you date and sign it. Some fairs do not allow a plan written by an AI (VENUES.md).

Date: ________  Dice: __ __ __ __ __ __  Signed by the student: ________  Seen by the teacher: ________

## 1. Question and predictions

Main question: pulled level, does a turned in printed screw hold like a **full peg** (as wide as the screw outside) or like a **thin peg** (as thick as its core)?

- (A) The outside width counts: screw = full peg. (B) Only the core counts: screw = thin peg. Anything else is possible too. We have no favourite.
- Calculated: the thin peg holds 0.82 of the full one (Brinch Hansen, mean of both sizes; `predict.py`).
- Upward the screw should clearly hold more than the peg. This is the check of the test itself.
- Calculated pulls of the pegs: `experiment/predictions.csv`. They are not changed after today.

## 2. What is compared

| Size | Thin peg | Screw | Full peg |
|---|---|---|---|
| Small | 12 mm | 16 mm outside, 12 mm core | 16 mm |
| Big | 16 mm | 24 mm outside, 16 mm core | 24 mm |

These are **five pins**, because the 16 mm peg does two jobs. All stand 75 mm deep. One half of every strip is dug over 20 cm deep 7 days before, the other is left alone. A coin decides for each strip.

One strip: every pin once in each half, level: 10 pulls. In the half left alone also the 16 mm peg and the 16 mm screw straight up: 2 pulls. **10 strips: 120 pulls. 14 strips: 168.** `draw.py` draws sides, spots and order from six throws of a die.

Pegs are tapped in, screws are turned in. So this test compares pins as they are used. It cannot say if a difference comes from the thread or from the turning in.

## 3. How many strips

Two things are guessed: the scatter of single pulls, and how much the advantage of the screw changes from strip to strip. Trial pulls of one peg cannot show the second. So:

**After strip 5: read those films, then `python3 analyse.py spread data`.** It prints only the spread of the strips, never the ratio. **0.21 or less: 10 strips in all. More: 14.** Nobody works out a ratio before the last strip.

Chance that this plan sees the difference if (A) or (B) is exactly true (`power.py`, two ways, same answer):

| Scatter of single pulls | Change from strip to strip 5 % | 15 % | 25 % |
|---|---|---|---|
| 20 % | 95 % | 84 % | 64 % |
| **25 %** | **89 %** | **78 %** | **59 %** |
| 30 % | 82 % | 70 % | 54 % |
| 40 % | 64 % | 56 % | 45 % |

**Trial day before:** 8 pulls with the 16 mm peg in soil left alone, outside the strips, to practise. Scatter = standard deviation of the natural logarithm. Over 0.40: improve the method and try again. Trial pulls are not used in the result. If ONE_MORNING.md was done before, its 12 stick pulls take the place of the trial. The student then already knows one result, for one other size. This is reported, and the two tests are never added together.

## 4. Doing a pull

1. Go to the spot on the list. Tap the peg in, or turn the screw in, upright, until the thick part is level with the ground.
2. Loop of cord round the thin neck, 6 mm above the ground. Pull level toward the **round** side of the pin. For pegs the list says which way it faces. A screw faces where it stops: write the direction into `round_side`.
3. Film scale and code card. Nothing else is in the picture, and nobody says the name of the pin.
4. Half a kilo more each second, in dug soil a quarter. Stop when it lets go or at the limit: 10 kg for the 12 mm peg and the 16 mm screw, 15 kg for the others, or two thirds of what broke the spare pin, if that is less.
5. Write `let go`, `limit` or `never went in`. Look into the hole for stones and roots, and write that **now**.

## 5. Reading

The reader was not there and gets films and codes only. Reader = highest number before the pin lets go. Every fifth film is read by a second person. If two readings differ by more than 0.1 kg, both look again, still without knowing the pin. The mean counts. The scale is checked with 12 known loads before and after; one straight line corrects all pulls.

## 6. Which pulls are left out

Only for one of four reasons, written before the film is read: stone or root touching the pin, pin broke, film unreadable, wrong pin or depth. The pull is done again in a spare spot. Unreadable can only be seen by the reader, who does not know the pin.

Everything else stays: low, high, strange. A pull at the limit counts as the limit. A pin that never went in has no number. It is counted and reported. A strip with fewer than 3 of the 4 pairs, screw to full peg or screw to thin peg, is dropped and named.

## 7. Analysis (`analyse.py`, not changed after today)

- For every strip two numbers: the mean of 4 log ratios screw / full peg, and of 4 log ratios screw / thin peg. One strip = one observation. Two sided t test over the strips, 5 %, with a 95 % range. Second way: sign flip test.
- Clearly more than the thin peg, and not clearly less than the full peg: "fits (A) and speaks against (B)". The other way round: "fits (B) and speaks against (A)". Both clear: "the screw lies between". Neither: "not decided". More than the full peg, or less than the thin peg: say that.
- **Never "the same".** Always give the two ranges. "Fits (A)" does not rule out a true value between the pegs: if the truth lies half way, this plan says "not decided" in 46 of 100 cases, and (A) or (B) in about 27 each. "Between" is hardly ever clear with so few strips.
- If the thin and the full peg do not differ clearly, the test cannot tell (A) from (B). Say so.
- Over 5 % of the level pulls at the limit: say that all ratios lean toward 1.
- Side questions, with the correction of Holm: left against dug; does the ratio depend on the soil state; upward pull.
- Only described, no test: the power of the width, measured against both formulas.
- Everything found by looking around later is called "found afterwards" in the paper.

## 8. Stop and changes

The test ends when all strips are done, not when it looks good. Rain between strips is fine. Rain within a strip: finish that strip another day, and say so. Every change of this plan is written down here with date and reason, and reported.

**Changed on 23 December 2026, before anything was printed or pulled,** after a review (docs/review/peer_review): thin pegs added, one depth instead of two, more and smaller strips, the look at the spread, no more "practically the same".
