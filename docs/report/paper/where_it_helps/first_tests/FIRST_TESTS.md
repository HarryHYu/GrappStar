# What to measure first

29 December 2026. **Calculated, nothing tested.** Light launcher, one throw: our guesses say 44 of 100 stuck rovers get out, the grain simulation says 27. Which measurement would bring the two numbers together?

## The answer

**First pull the dug in car BACKWARDS in its own track.** Not forwards, as we had thought.

| Rank | Test with a toy car and a scale | The gap of 17 becomes |
|---|---|---|
| **1** | **Pull back in the own track, wheels turning slowly** | **4** |
| **2** | **The same pull forward** (same box, same car) | 14 alone, **1 together with test 1** |
| **3** | **Blade laid by hand and dragged:** how often it sits, what it holds | not changed: it is the same guess in both numbers |

There is a second way to count: let all guesses vary at once. Then the answer lies between 22 and 52, a range 31 wide. Knowing the pulls of tests 1 and 2 (and the blocked wheels) makes it about 9 narrower, the blade 1 to 2 more.

- **Why backwards?** The gap comes nearly all from the rovers that drive back out after the alarm: 29 or 12 of 100. The anchor adds about the same in both.
- **Rank 3 is weak.** Tipping (0 to 2) and the line in the sand (0 to 1) are too close to the blade to tell them apart. We take the blade because one test gives two numbers.
- **Wheels blocked:** the gap stays 16. **Wheels rolling freely:** no change at all. Leave both for later.
- **Even with all three tests the range is still about 21 wide.** The next big one is not a kitchen test: does the alarm come in time on the real rover (2 to 3 of 31).

## Test 1 without a scale: ten minutes

**Read this first.** The column "grain simulation" is their pull FORWARD times our own guess for going back. Backwards is not simulated yet. And [WHY_BACK](../why_back/WHY_BACK.md) shows that one more thing decides: how much deeper the wheels stand than their own track. **So always measure both depths.** A third sum with that in it gives 47 of 100 at 0.4, right between the two. So "4 to 6 of 10" is a likely result, and a useful one.

The two sets disagree so much that a yes or no is enough. Roll a motor car forward one car length through dry sand, so that it has a track. Press all wheels in to the same mark, then let it drive back slowly in its own track, 2 seconds.

| Wheels in, share of the wheel radius | Drives back out by itself, of 100: our guesses | Grain simulation, 5 kg | 10 kg |
|---|---|---|---|
| 0.4 | 83 | 13 | 41 |
| 0.6 | 45 | 2 | 10 |
| 0.8 | 16 | 0 | 1 |

Try each depth 10 times, smooth the sand in between. One car is one case, and the table is about many different ones. So this is a hint, not a proof. **At 0.4: 7 or more of 10 speaks for our guesses, 3 or fewer for the simulation, 4 to 6 speaks for the third sum.** Write down for every try: depth of the wheel, depth of the track behind it, out or not. The third sum says: out if the wheel stands less than about 0.15 to 0.2 of its radius deeper than the track.

## Tests 1 and 2 with a kitchen scale

A kitchen scale can only be pressed. So put a full bottle on it, tie the string to the bottle, lead it over a smooth round pencil and level to the car. **What the scale loses is the pull.** The bottle must be heavier than the pull.

1. Weigh the car. Measure the depth of the track too, every time. Dry sand at least three wheel radii deep. Mark the wheels at 0.4 and at 1.0 of the radius.
2. Roll the car forward one car length, so that it has a track, and press it in to the mark. Wheels turn slowly in the direction of the pull. Pull until it moves. Write down the largest loss.
3. Ten times back, ten times forward, at both depths, in an order drawn by lot. 40 pulls, about an hour and a half.
4. Divide by the weight of the car.

| Middle pull as a share of the weight | Our guesses | Grain simulation, 5 kg / 10 kg |
|---|---|---|
| Back, wheels in to the axles | 0.32 (0 to 0.9) | 0.67 (0.2 to 1.3) / 0.56 (0.2 to 1.1) |
| Forward, in to the axles | 0.43 | 0.90 / 0.77 |
| Back, 0.4 of the radius | none, it drives out | 0.16 / 0.03 |
| Forward, 0.4 of the radius | none | 0.26 / 0.12 |

In brackets: 90 of 100 rovers. The ranges overlap, so one pull says nothing.

## Test 3

Lay the blade by hand, drag it level over 50 cm, 20 times. Does it dive or ride on top? Read the largest pull.

## Careful

- **A toy car is not a 5 kg rover.** Small light wheels stand differently on the same sand. In the simulation the lighter rover needs more. A toy car tells which picture is right for a toy car. The same test with 5 kg is what counts in the end.
- In the sum each measured number is known exactly. A real one is not, so the real gain is smaller.
- The unsure ranges are guesses themselves. Other ranges give another list, most of all below rank 2.

## Checked twice

A second program, written from [RULES.md](RULES.md) alone:

| | First program | Second program |
|---|---|---|
| Gap, nothing measured | 16.9 | 17.3 |
| Back fixed | 4.1 | 4.3 |
| Forward fixed | 14.3 | 14.5 |
| Blocked fixed | 16.0 | 16.4 |
| Back and forward fixed | 0.9 | 0.9 |
| Whole range, nothing known | 30.7 | 31.4 |
| Narrower if the sand forces are known | 5.1 | 4.9 |
| Narrower: k / alarm / blade sits / blade holds / tipping / line | 2.8 / 2.2 / 1.1 / 1.9 / 1.8 / 1.2 | 2.5 / 2.4 / 1.8 / 0.0 / -0.5 / 0.0 |

The gap agrees within half a rover. In the small numbers of the last line the two programs differ by up to 2: that is chance, and it is why ranks after the second are weak. "About 9 of 31" and "1 to 2 more" come from the first program only (`first_tests_c.txt`).

Files: `first_tests.py` (`a` the gap, `b` one number known, `c` one test known), `second_program.py`, tables as `.csv` and `.txt`.
