# What was checked and what is a guess

Nothing in NEXT_VERSION.md was measured by us. No soil, no throw, no model was tested.

**Run it again:** `OMP_NUM_THREADS=1 kedge/.venv/bin/python -W ignore docs/next_version/src/nv_numbers.py` (about one minute). It works out every number, writes `numbers.json`, and fills the text `src/NEXT_VERSION.tpl.md` to make `NEXT_VERSION.md`. So change the template, never NEXT_VERSION.md itself. If the ranking or another conclusion stops being true, the script stops with an error. `src/sketches.py` draws the pictures. `src/make_pdf.sh out.pdf` makes a PDF to count pages (now 6).
Don't start other Python scripts inside this folder: Python itself has a module called `numbers`, and our file hides it.

## Checked a second way

| Sum | This way | Second way | Result |
|---|---|---|---|
| Wedge of soil in front of a drill | my fast copy | project's soil program | the same |
| Long peg, 30 mm thick, 30 cm deep, loam | 473 / 139 N (two formulas) | closed formula: 476 / 141 N | agrees. **But the two formulas differ by 3 times** |
| The same in sand | 59 / 55 N | 60 / 56 N | agrees |
| Present dart, four soils (dry, damp, bed, loam) | 7 / 14 / 16 / 36 N | published 6 / 14 / 17 / 38 N | agrees. The method was tuned with these numbers, so this is no proof |
| Tent peg 15 cm, loam | 77 N | measured by others 83 N | agrees |
| Tent peg 23 cm, loam | 131 N | measured by others 243 N | **my sum is too low** |
| Tent pegs in sandy soil, 15 and 23 cm | 27 and 51 N (damp) | measured by others 32 and 108 N | **the longer one is too low** |
| Upright posts 18 cm thick, 46 to 97 cm deep, clay and gravel | low formula | measured by others: 2.6 to 5.3 times the low formula, but in stiff clay 0.93 times | **the low formula is mostly much too low.** From kedge/soil/stick.py of another helper. I ran it, but did not check its input values |
| The same posts | high formula with the wedge limit | measured by others: 1.1 to 4.3 times, in stiff clay 0.75 times | mostly on the safe side. These posts are far thicker than our screw |
| Torque of the 30 mm screw, loam | 2.3 N m | rule of the screw pile trade 2.5 N m (rule from memory) | agrees |
| Throw, 0.5 kg | 4 m by formula | step by step with air drag 4.2 m | agrees |
| Tipping of the present launcher, 5 / 10 / 15 kg | 27 / 40 / 53 N | rover study 27 / 40 / 53 N | agrees, but I took its weight point and lever |
| Plough in dry sand, 80 mm wide | wedge 68 N | wall formula 99 N | only roughly. The size was fitted to the measured 75 N |
| Other random soils (other seed) | 79 / 73 / 70 points | 79 / 73 / 70 points (before the weight of idea 6 was corrected) | same order, holds move by 5 N at most in the best estimates |

## Changed after a correction

An older version said that turning wheels need 40 % less pull. That is wrong for us: the army manual gives it for tracks and not for wheels. It is out. The new wheel numbers (net push 0, range -0.25 to +0.15 of the load on loose sand; -0.4, range -0.5 to -0.25 half dug in) are **taken over** from docs/rover/ROVER_FIT.md, part 5.3b. I did not work them out again. They are for small wheels with 22 to 52 N on them. A 17 kg robot has about 47 N on each of 4 wheels, so it is inside that range, near the end.
**The ranking does not change.** No points in the table used the 40 %. With goals of 75, 100, 150 and 200 N idea 6 is always first, by 4 to 5 points.

**Corrected on 24 December 2026: the weight of idea 6.** The study had guessed 300 g for its mast. The drawing (CONCEPT.md) gives 1597 g for the whole set, so 659 g are left for the mast. The points fall from 79 to 77, idea 7 from 70 to 68. With only the 30 mm screw that is drawn (73, 109, 95 and 221 N) it is 72, against 73 for the plough. If the plough only skates in settled soil it gets 67. An outside reader worked the points out again by hand and got the same. **So on paper the two are level.**

## Read in sources

- The launched plough: 75 N on average (58 to 90, read off figure 9) after 60 cm of dragging in dry sand, five level pulls (20 at four angles; about 25 N at 30 degrees), 250 g plough, 543 g launcher (paper, ICRA 2025, read by me). It helped the test rover by only 2 degrees of slope.
- Gear motor: 195 g, 4.4 N m when held, 76 turns a minute, 5.5 A; for long 1.0, for a short time 2.5 N m (maker's page and data sheet, read by me).
- Tent pegs: taken from the project's soil check. I could not open the page again to compare.
- Present set (weights, springs, printed parts, 4.6 cm drill depth): the project's own files.

## Guesses

- **Every weight marked G**, the number of printed parts, and the 20 % reserve.
- **Ploughs outside dry sand.** I assumed it reaches 0, half or all of its sand depth in loam, and 40, 70 or 100 % in a bed. Nobody measured that. Double weight giving double hold is a guess too.
- Two ploughs together hold 0.85 of the sum. The plough with a screw point uses the same burial guesses.
- The best estimate for deep screws is the middle (geometric mean) of two formulas. If the low one is right in every soil, all holds of idea 6 fall by up to 1.8 times. Then it falls below the plough (73). So test 1 matters most.
- Losses in the throw (15 % and 12 %), hardness of the lawn, push needed for the test screw.
- Grip 0.6 for the 110 N test pull; grip 0.55 and drag 0.15 for the carrier.
- Robot: wheel base 30 cm, balance point in the middle, level ground. Other robots tip at other pulls. Hardest push on the screw (70 N; CONCEPT.md later found 76 N, there the rear wheels lift, not the front): mast 10 cm behind the rear wheels.
- Points for proof, stuck, simple, law and back are my judgement. The gap was 6 points. Since the correction of 24 December it is 4 (77 to 73), too small to say anything.

## Not looked at

- Stones, roots, frost, wet clay. A line that cuts into the ground. A pull from the side.
- Idea 7 was worked out with a screw leaning 15 degrees. The sketch shows it upright. Upright holds less.
- Whether the robot finds the screw again by following the line, and whether the latch lets go in dirt.
- Prices. The law: only that nothing flies in ideas 6 to 8. This is no legal advice.
- The study on a lighter present launcher had no report yet when this was written.
