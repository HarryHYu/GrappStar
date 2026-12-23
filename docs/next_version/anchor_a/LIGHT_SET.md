# The light set: what can be tried with the parts you own

23 December 2026. **Calculated, nothing was printed or tested.** The whole light set (launcher, winch, trigger, anchor) comes to about 490 g on paper ([ANCHOR_A.md](ANCHOR_A.md)). **You do not need the set to find out if it is worth building.** You need one scoop, a luggage scale and dry sand.

## Can I build it now?

| Part | With what you own? |
|---|---|
| **Anchor** | **yes.** Print in PLA, coins as weights. The steel nose of my wide head needs a scrap of 3 mm steel |
| Line | yes, Dyneema |
| Thrower | for trials yes: two of your three springs, printed rails instead of carbon tubes. Heavier, and only after step 4 |
| **Winch** | **no.** The spare drill motor stalls at 0.13 to 0.18 N m. On a 5 mm drum, at two thirds, that is 18 to 25 N. It can just draw one spring, it cannot pull 75 N. The wiper motor can, but weighs 1.28 kg |
| Pull tests | yes: by hand with the scale, later the present winch up to its 40 N limit |

**One thing to buy, but only after step 3:** a 20 mm gear motor, 47 g, about US$32 ([maker's page](https://www.pololu.com/product/3485)). It gives 77 to 100 N, no more.

## In which order

**Before: print** team C's `middle_plate_PLA.3mf` (folder `anchor_c`, 1.7 hours, 59 g). It is sliced already and needs no steel. Glasses on, nobody in line with the line. Pull straight: stay within 6 degrees of the arm, **stop at 5 kg** (its team lowered it on 23 December: the arm is thin). **A PLA arm of my wide head breaks at about 15 degrees to the side** (71 MPa at 8 kg, PLA about 50).

**Step 1. Does it stand up? 20 minutes, dry sand or a dug bed.** Drop it from 50 cm, any way up. Pull slowly and low, 45 cm. 10 times as drawn, then 10 times with **14 g of coins taped to the line end of the arm**. Count how often it stands on its nose and line end, or digs in.

| Simulated, hard ground, 100 throws each | Friction 0.4 | 0.5 |
|---|---|---|
| Middle size as drawn | not run | 9 % |
| with 9 g at the line end | 37 % | 99 % |
| with 14 g | **98 %** | not run |

It nearly always landed right way up (94 % or more), but then it slid along flat. **If the coins change nothing, my landing sums are wrong.** Leave them off.

**Step 2. Does it dig? 20 minutes, dry sand,** a lane at least 1.2 m long. Set it on nose and line end, pull 1.2 m, note the highest pull after 60 cm. 5 times. Team C's sums say 34 N (20 to 65), mine 26 N (19 to 31). So this size cannot tell whose sums are right, only whether both are wrong. **Under 10 N on average (1 kg): stop, both are wrong.**

**Step 3. Which blade? Half a day, dry sand.** Print team C's large one (tape 24 g to its line end) and my wide head (`stl/wide_*`). Same sand, 5 pulls each, in turns. Here the sums disagree badly, though both were fitted to measured tests:

| Large size, dry sand, pull after 60 cm | Team C's sums | My sums |
|---|---|---|
| Team C's blade, 121 g | 71 N (46 to 108) | **9 N** (3 to 18) |
| My wide head, 148 g, set on its nose | grips in 88 % of the soils, 77 N after about 20 cm | 205 N (168 to 245) |

- Team C's blade over 40 N: my sums are wrong for flat blades. Take theirs, it is lighter and also works lying flat in their sums.
- Under 20 N: it is too flat, take mine.
- **Go on only if one of them reaches 75 N (7.6 kg) in 4 of 5 pulls.** Both under 50 N: the plough of the others is better, stop.

**Step 4. Throw it by hand,** 3 m, 10 times, then pull. **Step 5. Then the thrower with two springs. Step 6. Then buy the motor.** An adult is there from step 4 on, and the safety zone of the present launcher applies from step 5 on.

## What I found in team C's sums

- **Same mistake as mine:** a skin of sticky soil 4 mm thick presses the blade down with full strength. Mended in their own program: settled loam **50 % -> 0 %** of the soils, damp sand 88 -> 54 %, dug bed 100 -> 88 %. With the soil twice as hard all three are 0 %. **Dry sand stays at 100 %.** So it is a scoop for dry sand and loose beds.
- Not broken: start depth 0.5 to 10 mm, lying flat, 16 g more at the line end. A line that leaves 55 cm high: dry sand 100 -> 83 %, damp sand 54 -> 38 %.
- **The winch stop** at 77 N does no harm. But in dry sand their large blade needs about 50 cm of way to get there, my wide head about 20 cm.
- In *their* program my wide head also works only in dry sand (88 % of the soils, 17 % if the sand is twice as hard).

Sums: `sums/team_c.py`, `sums/attack_c.py` (add `skin`), `cad/land_c.py`. Results: `sums/team_c_dry.txt`, `sums/team_c_attack.txt`, `cad/land_c_results.txt`.
