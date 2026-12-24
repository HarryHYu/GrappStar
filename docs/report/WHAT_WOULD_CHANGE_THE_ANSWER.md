# What would change the answer

**Today, for a rover of 3 kg: most likely build none of our machines.** 58 of 100 imagined places end with none, 32 with a scoop laid out by hand, 10 with a small screw set before. An imagined place is one draw of all our guessed numbers at once. Nothing has been measured.

Three measurements of the next ten days can turn this round, each alone. "Turn round" means: fewer than 50 of 100 end with no machine. The numbers come from the sum behind the answer (`docs/next_version/which_way`), run again with one measurement set to a number and everything else still a guess: `python3 docs/report/what_would_change.py`.

| Measurement | It turns the answer round if | No machine then | Our guess before |
|---|---|---|---|
| 1. [Sand morning 1](../next_version/which_ground/SAND_DAY.md): drag the 5 kg cart, dug in, while a helper turns its wheels | the pull is under 2.15 kg | 47 at 2.0 kg, 39 at 1.0 kg | 1.7 kg (0.7 to 4.2) |
| 2. [Sand morning 2](../next_version/which_ground/SAND_DAY.md): the heavier scoop, laid out by hand | it holds 4.4 kg or more | 32 | 5.5 kg |
| 3. [First hour](../next_version/set_before/machine/FIRST_HOUR.md): the small screw in the garden | 2 of the first 3 hold 2.5 kg, then 8 of 10 more | 32 | it passes in about 15 of 100 gardens |

## What the report's first page would say then

- **The cart needs under 2.15 kg** (at 1.0 kg): "A machine is more likely than not worth building: in 46 of 100 imagined places a scoop, in 15 a small screw, in 39 none." **At 2.5 kg or more** the answer gets firmer: none in 60, and in 76 at 4 kg.
- **The scoop holds 4.4 kg or more:** "Build the scoop and lay it out by hand before the crossing: 58 of 100. None: 32." **Under that:** none in 90, the screw in 10.
- **The screw passes:** "Set a small screw before the crossing: 68 of 100. None: 32." **It fails:** none in 63, the scoop in 37.

## What these numbers cannot do

- **The steps are our own pass marks.** The scoop's step is the hold that the sum asks for (43 N, about 4.4 kg). A result just above or just below it says little. The cart sheet itself calls 2.1 to 2.9 kg too close to call.
- **One garden and one sandbox are one place.** A screw that passes in your garden is an answer for your garden, not for 100 gardens.
- **Each line changes one measurement only.** Two results together are not in this table.
- **Our guess for turning wheels may be too kind.** Two numbers of others point to about 0.6 of the weight, which is 3 kg for this cart. Then none would be about 80 of 100.
- The dart's drill test is not in the list: it moves none of these shares.
