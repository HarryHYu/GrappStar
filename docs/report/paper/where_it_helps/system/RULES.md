# The whole rescue as one chain: the rules, fixed before the first run

29 December 2026. **Nothing was tested by us.** M measured by others, P calculated or judged earlier in this repository, G guessed now. "a (b to c)" as in [../INPUTS.md](../INPUTS.md): middle, 90 of 100 between b and c. The ground sums (S, D, T, k, slope, tipping, hold uphill, dead motors) are those of ../INPUTS.md as corrected, dry sand only.

## Who goes in

100 rovers of 5, 7 or 10 kg (all equally often) in dry sand that **would be stuck for good going forward if nobody did anything**: drawn as "stuck" in the first study, with the depth d where they would end.

## Step 1, alarm "half of the way is lost"

- Called in time in 72 of 100 (M: 13 of 18 real dig-ins of a big robot; the simulation says 94). Dead motors: the alarm cannot help, the rover stands at d.
- In time: it stops at depth d_a = 0.3 + (d - 0.3) x u, u 0 to 0.6 (G). Not in time or no alarm: d.

## Step 2, back straight out

One try, at the depth of step 1: free if k D cos b - T cos b - sin b <= 0 (motors alive). Otherwise the rover stands where it is.

## Step 3, the anchor. Two directions

- **In front (thrown):** the pull goes forward and uphill. Need N = W (x cos b + sin b), wheels turning slowly; wheels off: W (S cos b + sin b). Hold x (1 - tan b/tan 35). Tips at W (0.5 L cos b + 0.35 L sin b)/lever.
- **Behind (set before the crossing by an arm or a person):** the pull goes back out of the own track and downhill. N = W (k D cos b - T cos b - sin b), wheels off: W (S cos b - sin b). Never under 0. The anchor stands uphill or downhill of nothing steep: hold not reduced. Tips over the REAR wheels at W (0.5 L cos b - 0.35 L sin b)/lever.
- Dead motors: always "wheels off". Turning never needs more than off.
- W = (rover + set) g. Free if the smallest of hold, winch limit and two thirds of the tipping pull is at least N.
- **Lever** = height of the rope above the ground + 0.6 x depth x wheel radius. Deck 0.15 m x (M/5)^(1/3) above the ground (P for 5 kg). Rope 3 cm or 9 cm above the deck, or 55 cm above the GROUND (that is what our launcher of today has; it is 40 cm above the deck).

## The anchor itself

- **Blade, 0.3 kg:** middle hold 50 N (G: between our light scoop, 30 N P, and the plough of a university team, 75 N M). It scatters exp(0.55 z): 0.35 z1 common to one place, 0.42 z2 new for every try (0.35^2 + 0.42^2 = 0.55^2).
- **Rides on top:** 5 N (P: under 5).
- **Dart of today:** middle 6 N, sits always (kind).
- One try sits with probability p. Tries in the same sand are not independent: for each rover p' = p with 0.2 x bell curve added, kept between 0.02 and 0.98.

| Way | p for one try | Kind | Tries, only if the pull test tells |
|---|---|---|---|
| A thrown as today, no dragging looked at | 0.15 | P: 12 to 17 | 1 |
| B1 thrown, dragged until it dives, blade like our scoop | 0.15 (the 50 cm of dragging are already in it) | P | up to 3 |
| B2 the same, blade as a flat V with a heavy nose | 0.70 | P: 68 to 84, never drawn or tested; careful: 0.70 | up to 3 |
| C set down and pressed in by an arm, before the crossing | 0.75 | G: between "10 to 100, plan with 85" by hand and what an arm can do worse | up to 3 |
| D laid by a person before the crossing | 0.85 | P | up to 3 |

- **Every throw:** line runs free 0.9; blade stays whole 0.9 (P, both guessed there; a broken blade ends it). Arm: works 0.85 for all tries together (G). Person: line free 0.9 (P).
- **Way:** the light launcher throws 4.6 m, a try gives 0.7 to 1.1 of it; dragging costs 0.6 m (0.3 to 1.2); 0.5 m stay in front of the rover. At least 0.6 m must be left (P). Behind: always enough.
- **An anchor behind is only there if it was set before THIS place:** 0.9 (G; it means setting at every unknown soft place).
- **Pull test:** the winch pulls with 25 N (P: 2.5 kg is the pass mark of our sheets) before the anchor is trusted. It passes if the hold is at least 25 N. If not: a new try, at most 3 in all. After 3 without a pass: thrown = the last one is used anyway; behind = the rover does not drive in. That is counted by itself as "stayed out", not as freed. Without a test: one try, used as it is.

## The machines

| | Set on the rover, kg | Winch pulls at most | Rope | Way |
|---|---|---|---|---|
| **Today** | 6.26 (P) | 40 N (P, limit of the program) | 55 cm above the ground | dart, 1 throw |
| **Light launcher with blade** | 0.85 to 1.2 (launcher 0.55 to 0.9 with winch + blade 0.3) | 80 N (P, short limit) | 3 cm above the deck | B2, and B1 beside it |
| **Arm with blade** | 1.4 to 1.6 (arm with winch 1.1 + blade 0.3 + 0 to 0.2 G) | 80 N | 3 cm above the deck | C |
| Person with blade | 0.4 to 0.7 (winch only, G) | 80 N | 3 cm above the deck | D |

There is no carrying limit here; it is written beside the result where the set weighs more than a third of the rover. All machines get the same 100 rovers.

## What comes out

1. Chain picture for today, light launcher, arm: where each of 100 gets out or is lost (backs out before the alarm would matter / because of the alarm / anchor / too heavy to pull / tips / anchor does not sit / holds too little / breaks or fails / stayed out).
2. All ways A to D x rope 3, 9, 55 cm x test yes, no x wheels off, turning, with the weight of the light set, so that only the way differs.
3. What each part gives: put into today's machine alone, and taken out of the best machine. Then per 100 g and per hour of work (hours G, printing P where the repository has it).
4. The three unknown numbers that move the answer most: each number once at its low and once at its high end.

40,000 rovers a machine. A second program is written from this page alone, and an attacker looks for what is too kind.
