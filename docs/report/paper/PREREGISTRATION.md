# The plan, fixed before the first pull

Pattern for a pre registration. **Write it again in your own words** before you date and sign it. Some fairs do not allow a plan written by an AI (VENUES.md).

Date: ________  Dice: __ __ __ __ __ __  Signed by the student: ________  Seen by the teacher: ________

## 1. Question and predictions

Main question: pulled level, does a printed screw hold more or less than a plain peg of the same outside width and depth?

- Ratio 1: the outside width counts. Ratio about 0.81: only the core counts (Brinch Hansen, average of all sizes, calculated by `predict.py`). Anything else is possible too. We have no favourite.
- Upward the screw should clearly hold more. This is the check of the test itself.
- Calculated pulls of the pegs: `experiment/predictions.csv`. They are not changed after today.

## 2. What is compared

| | |
|---|---|
| Shape | screw, peg |
| Outside width | 16 mm, 24 mm |
| Depth | 50 mm, 100 mm |
| Soil state | dug over 20 cm deep 7 days before, or left alone. A coin decides for each strip |
| Level pulls | each of the 8 pins once in each half strip: 16 a strip |
| Upward pulls | peg and screw, 16 mm, 100 mm deep, once in each half strip: 4 a strip |

6 strips: **96 level and 24 upward pulls, 120 in all.** `draw.py` draws sides, spots and order from six throws of a die.

## 3. Why 6 strips

`power.py`, two ways, same answer. Level pulls only, two sided, 5 %. The scatter of single pulls is a guess.

| Scatter | Strips | Chance to find a true +25 % | Chance to show "practically the same" if it is so |
|---|---|---|---|
| 0.20 | 6 | 91 % | 94 % |
| **0.25** | **6** | **81 %** | **85 %** |
| 0.30 | 6 | 72 % | 71 % |
| 0.30 | 8 | 87 % | 89 % |
| 0.40 | 8 | 70 % | 66 % |

**Pilot:** 8 pulls with one kind of peg (16 mm, 100 mm deep) in soil left alone, outside the strips. Scatter = standard deviation of the natural logarithm. Up to 0.30: 6 strips. Over 0.30: 8 strips. Over 0.40: improve the method and do the pilot again. No screw is pulled in the pilot. **If ONE_MORNING.md was done before:** its 12 stick pulls take the place of the pilot. The student then already knows one result, for one other size. This is reported, and the two tests are never added together. Pilot pulls are not used in the result. After this the number of strips does not change.

## 4. Doing a pull

1. Go to the spot on the list. Tap the peg in, or turn the screw in, upright, until the thick part is level with the ground.
2. Loop of cord round the thin neck, 6 mm above the ground. Pull level toward the **round** side of the pin. For pegs the list says which way it faces. A screw faces where it stops.
3. Film scale and code card. Nothing else is in the picture, and nobody says the name of the pin.
4. Half a kilo more each second, in dug soil a quarter. Stop when it lets go or at the limit: 10 kg for 16 mm, 20 kg for 24 mm, or two thirds of what broke the spare pin, if that is less.
5. Write `let go`, `limit` or `never went in`. Look into the hole for stones and roots, and write that **now**.

## 5. Reading

The reader was not there and gets films and codes only. Reader = highest number before the pin lets go. Every fifth film is read by a second person. If two readings differ by more than 0.1 kg, both look again, still without knowing the pin. The mean counts. The scale is checked with 12 known loads before and after; one straight line corrects all pulls.

## 6. Which pulls are left out

Only for one of four reasons, written before the film is read: stone or root touching the pin, pin broke, film unreadable, wrong pin or depth. The pull is done again in a spare spot. Unreadable can only be seen by the reader, who does not know the pin.

Everything else stays: low, high, strange. A pull at the limit counts as the limit. A pin that never went in has no number. It is counted and reported. A strip with fewer than 6 complete pairs is dropped and named.

## 7. Analysis (`analyse.py`, not changed after today)

- Main number: for every strip the mean of its 8 log ratios screw / peg. One strip = one observation. Two sided t test over the strips, 5 %, with a 95 % range. Second way: sign flip test.
- "The screw holds more (less)": p under 0.05. "Practically the same": the 90 % range lies inside 0.80 to 1.25, and at most 10 % of the level pulls ended at the limit. Both can be true: a small but real difference. Neither: "not decided".
- Side questions, with the correction of Holm: left against dug; does the ratio depend on the soil state; upward pull.
- Only described, no test: powers of depth and width, measured against both formulas.
- Everything found by looking around later is called "found afterwards" in the paper.

With 6 strips the sign flip test cannot give less than 0.031. It is a check, not the judge.

## 8. Stop and changes

The test ends when all strips are done, not when it looks good. Rain between strips is fine. Rain within a strip: finish that strip another day, and say so. Every change of this plan is written down here with date and reason, and reported.
