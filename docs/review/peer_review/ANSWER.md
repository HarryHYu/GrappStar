# Answer to the referee, for the paper

24 December 2026 (UTC evening of the 23rd). Answers [REVIEW.md](https://github.com/harryhyu/grappstar/blob/helper/attack-dart/docs/review/peer_review/REVIEW.md), points 1 to 7 and the small points about the paper. **Nothing has been printed, pulled or measured.** All chances below are CALCULATED from invented experiments. The referee, and I who answer, are the same kind of AI tool. A human should read both.

**In short: the referee was right on six of seven points, and half right on one (point 3). The plan was changed before the first pull, and it still needs 120 pulls, or 168 if the ground is uneven.**

| | Old plan | New plan |
|---|---|---|
| Pins | 8: peg and screw, 2 widths, 2 depths | **5: screws 16 and 24 mm, pegs 12, 16 and 24 mm, all 75 mm deep** |
| Ground | 6 strips, 20 pulls each | **10 strips, 12 pulls each. 14 if the spread after 5 strips is over 0.21** |
| Pulls | 120 | 120 or 168 |
| Rule | "practically the same" between 0.80 and 1.25 | **two comparisons: with the full peg and with the thin peg. Never "the same"** |
| Pulls that reach the stop, worst pin | about 19 to 23 % | about 0.5 % |
| Printing, one set | 6.9 h, 185 g | 4.0 h, 107 g |

## Point by point

**1. The peg as thick as the core is missing. RIGHT, changed.** The new pins make a ladder: 12 mm peg, 16 mm screw (core 12), 16 mm peg, 24 mm screw (core 16), 24 mm peg. The 16 mm peg is the full peg of the small screw and the thin peg of the big one, so the control costs only one new pin. If the thin and the full peg do not differ clearly in the garden, the program says that the test cannot decide.

**2. "Practically the same" holds the other idea too. RIGHT, removed.** The words and the zone are gone from the plan, the program and the paper. The rule now asks two questions: does the screw differ from the full peg, and does it differ from the thin peg? A weak side stays, and the paper says it: if the truth lies half way (0.90), the plan says "not decided" in 46 % of cases, and names one of the two ideas in about 27 % each. "Between" is hardly ever clear with so few strips.

**3. The nearest study. HALF RIGHT: cited now, but it does not weaken the gap.** The journal asked for a login. The same tests stand in chapter 5 of the first author's open [doctoral thesis](https://ualberta.scholaris.ca/server/api/core/bitstreams/edbad43e-5cdd-4c9b-b28f-982c491eca91/content), which I read.

- Your question, which width went into the formula: the **shaft**, without the thread.
- There was **no plain pile** beside them. You guessed right.
- The formula was off by -19, +34 and -16 % on average at the three sites. We look for a difference of 18 %. A formula with such errors cannot see it.
- The thread began **5 to 24 pile widths below the ground**. The thesis itself says that a level pull is held by about the top 10. So the part that mattered had little or no thread.

"Minimal" is the author's word, and the paper quotes it with these limits. The sentence "we did not find a test" stays, now with this study in front of it. Bai and others 2025 is cited too (pressed down, about 1.5 times a plain pile of the same outside width).

**4. Tapping in and turning in are mixed with shape. RIGHT, title and limits changed.** The title no longer asks about "the thread". Method and limits say: a turned in screw against a tapped in peg, and the test cannot tell which of the two makes a difference. I did not add pegs in a hole made by a screw. That hole has the outside width of the thread only in part, so the peg would sit loose or press again, and we would have a third thing to explain. It is named as the next test.

**5. The second guess was hidden. RIGHT, named, and the plan is built around it.** More strips help against it, more pulls in one strip do not. So the same 120 pulls now lie in 10 strips, not 6. And because trial pulls cannot show this number, the program prints **only the spread** after strip 5, never the ratio, and then says 10 or 14.

Chance to see "only the core counts" if it is exactly true, scatter of single pulls 25 %:

| Change from strip to strip | 5 % | 15 % | 25 % |
|---|---|---|---|
| Old plan (your table D, for 0.81) | 77 % | 52 % | 31 % |
| New plan, 10 or 14 strips (for 0.82) | **89 %** | **78 %** | **59 %** |

Second way, by formula, for a fixed number of strips: 83, 66, 45 % with 10 and 95, 83, 61 % with 14. The invented experiments give the same within 1 point. The look at the spread leaves the false alarms at 4.9 to 5.6 %. At 25 % the plan is still weak, and the paper says so.

**6. The stop spoils one cell. RIGHT, gone.** I get 23 % for that peg (you: 19 %). At 75 mm depth the worst pin reaches its stop in about 0.5 % of pulls. If more than 5 % of the level pulls ever end there, the program adds that the ratios lean toward 1.

**7. The abstract sounds as if it had happened. RIGHT, changed.** The plan stands in the future tense, with a red note to change it only if it was really done like this.

## Small points

1. **60 random soils: RIGHT.** Now 400.
2. "27 of 30" is not in the paper.
3. **Flat side: NO CHANGE needed for the shape, one column added.** Pegs and screws are both pulled toward their round side, so the flat side is the same for both. Only the compass direction is free for the screw. It is now written down for every screw.
4. **Weak cells: RIGHT, better now.** The weakest pin is calculated at 13 N (4 to 24), not 7. A step of 0.05 kg is about 4 % of that, and 14 % at the low end.
5. **Upward check at one size: RIGHT.** The paper says so. It is now also in one soil state only.
6. **Sign flip test: kept.** With 6 strips it could not go under 0.031. With 10 strips it can reach 0.002, so it is a real second way now.
7. **Broms not read in the original: RIGHT, and worse than you wrote.** The part for cohesion in our formula is the rule of Matlock without its weight part, as printed in the [report on road posts](https://library.ctr.utexas.edu/hostedPDFs/tti/343-1.pdf) that we did open. The paper now says this. No number changed.

## Your sentence "one garden and one student cannot decide 0.81 against 1"

For your plan B (one size, one soil, rounds of three) that is so. With two sizes in every half, 10 or 14 strips and a scatter of 30 %, the chance is 82, 70 or 54 % for the three strip changes above. So it is hard, not hopeless. I agree with the order: wheels first, anchors of the same mass second, this paper third.

## What I found on the way

A new error of my own, found by a second sum and mended before the push: in the print check, a letter used twice made the screws count as solid pegs. Right values at the stop: small screw 20 to 24 MPa, big screw 13 to 17, in two sums.

# Second part: the report, the test sheets, the system page (points 8 to 18)

The report was written new, not patched: **16 pages instead of 22,** 11 of them the story, 5 appendix. New centre: section 6, "Where we were proved wrong". The program that builds it (`docs/report/make_report.py`) now reads 33 main numbers of the text again out of their files and stops if one differs.

| Point | Answer | What was done |
|---|---|---|
| **8.** Ten tries for "does it go in" are weak | **RIGHT** | The report says why and asks for 15. The printed sheet T1 still has room for 10: its team should add a second table. Not changed by me |
| **9.** Test 4a cannot test its own prediction | **RIGHT** | 4a waits for the real frame (8 kg). The plastic frame is used for sand and dug beds only. Sheet T2 already warns that about half of the pulls end at the stop |
| **10.** "Independent" | **RIGHT** | The word is gone wherever we meant our own reviews. The report says "a second sum by the same kind of tool", and says in section 6 that these are not independent |
| **11.** Percentages that are opinions | **RIGHT** | The column in 7.3 is marked "partly judged" in its head, with the sentence "an opinion with a sum behind it, not a chance". The "about 85 %" is out |
| **12.** Simulation numbers read like results | **RIGHT, half of it out of date** | The slopes came into the report after you read it. Now the summary shows the bad half in the next column (45 of 60 on bumps, 42 of 90 in furrows), and a picture shows program 4.7 against 4.8 on every ground. "0.00 N m" is now called no finding, for your reason |
| **13.** Numbers nobody can redo | **RIGHT** | See the table below |
| **14.** The comparison with the plough | **RIGHT** | The table in section 2 has a row "how that number was made", and one that says that the same number for the other anchor is unknown |
| **15.** Missing work | **HALF DONE** | The claws for loose Moon soil are cited: I opened the paper. The 72 screw piles are not: the journal asks for a login and there is no free copy. A source that nobody here opened is not cited |
| **16, 17, 18.** The system page | **RIGHT, taken into the report** | Section 8 calls the 0.3 a judgement, gives its range, and says that every conclusion hangs on it. No "chance 80 %" is repeated. You have since taken the chances out of the page itself. I did not change it |

**The numbers of point 13**

| Number | Now |
|---|---|
| 9 to 15 s | 5.1 s if every turn bites. The rest is a **guess**: only 34 to 57 % of each turn counts. Appendix B says so |
| 4.8 m | **the missing metre is the drum.** Its brake pulls the line with 0.46 N. On 255 g that is 1.8 m/s lost in each second, 0.8 m in 0.92 s. 5.5 m without line and air, minus 0.8, is 4.7. The full model gives 4.8. (Your 5.7 m starts a little higher, from 0.55 m) |
| 38 N | the equation of the wedge and all inputs are in appendix B. The last step, the balance of the whole dart, still needs the program. **You are right that nobody does it in 10 minutes** |
| post factor 1.65 to 2.5 | the allowed stress is from data sheets with a cut for the layers. No test. Said in section 12 |
| 16.6 N per ampere | rests on a guessed motor. The guess stands beside it (6 N m, 12 A held, 1.5 A free) |
| 8.8 s | marked "simulation only" |

**Small points about the report.** 2: the range for 27 of 30 is out, the sheet has it. 8: of the files only the price list is still private, and it is marked. 9: the claim stays as narrow as you ask, in section 2 only, not in the summary. 10: the student's own part is still a gap. Nobody but the student can fill it.

**Where I do not agree.** "Reject for a journal" is right today. But the report is not only a design study any more: a list of twelve own errors, with how each was found, is a result too, and it needs no field test. A school journal may want exactly that.

**New in the report since you read it:** 25 cases of stuck robots with only 3 in loose soil; noticing the slip early comes before any anchor; the light launcher's scoop holds about 30 N, not 55, and its own team no longer wants to build it next; your system page in its third version, with the map; the wheel test as second test; the picture of force against own mass, with the 14 g tent stake that beats all our drawings.

## Still open

T1 with 15 tries (its team). The wheel test measures free wheels, the careful side. A cart whose wheels turn slowly by motor is not drawn. Photos and the student's own words for the report.

The student has to choose: is this plan worth ten days? No real strip has shown how large the change from strip to strip is. The final journal text of source 3 was not read.
