# Why did the weakest pull in loam fall from 46 to 32 N?

24 Dec 2026, simulated. The soil's strength is an input of this simulation, not a result. **Short answer: the drills do not hold less. The dart may slide 3 to 5 cm once before it holds.**

| Landings in loam, same start for both | Round 10 | Round 11 |
|---|---|---|
| Landings | 800 | 800 |
| Middle pull when it had moved 20 mm | 49.8 N | 49.7 N |
| Under 46 N | 24 | 41 |
| Under 42 N | 10 | 12 |
| Lowest | 40.0 N | 31.7 N |
| The weak ones of the first 320, stopped at 100 mm and not at 20 mm: held 55 N to the end | 10 of 10 | 19 of 19 |
| They had moved by then | 35 to 51 mm | 30 to 50 mm |

**The one case (seed 1027).** The dart lies jammed, 3 degrees nose up, moved 5 mm, both drills firm. At 32 N it lets go and jumps in a blink to 10 degrees nose up, the place where every other landing ends too. That jump is more than 20 mm, and there the old rule stopped and wrote "moved at 32 N". Left alone, it held on to 54 N almost without moving.
In round 10 the same landing rolled differently, the winch turned its tail to the rope first, and it did not jam.

**Shape, mass or chance?** Mostly the way it came to lie. With only 0.01 g more, 9 of 80 landings change by 2 to 5.5 N. But 41 against 24 would come from pure chance only about once in 24 times, so round 11 probably jams a little more often (5 against 3 in 100). Which of its small changes does that (1.3 g more body, balance point 0.2 mm further forward) was not found.
**What helps:** the tail in line with the rope. Two thirds of round 11's weak pulls (28 of 41) began 10 to 15 degrees out of line, though only 96 of 800 landings lay like that.

**For the rover:** pull slowly, and expect one jerk of 3 to 5 cm. That is not yet the anchor coming out.

Run again: `node pull_study.mjs "$(cat JOB)"` with a job like `../F39_rigid_tie.job` (loam, n and seed0 changed); `pull_far.mjs` counts at 100 mm. Numbers: `weak_pull.json`.
