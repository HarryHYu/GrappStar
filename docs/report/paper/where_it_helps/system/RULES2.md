# The second set of inputs, and the hard test load: rules fixed before the run

29 December 2026. **Nothing was tested by us.** Two results of other helpers came in after the first run. Both are **simulated, not measured**, and both are called rough by their makers. They do not replace the first set. They stand beside it: **set 1** = the guesses of [../INPUTS.md](../INPUTS.md), **set 2** = this page.

## 1. Pull on a dug in rover, from a simulation of sand grains

Dry sand, level, all four wheels dug in, belly free. Pull as a share of the weight:

| | Depth | d = depth / 75 mm | Wheels blocked S | Rolling freely F | Turning 1.3 times as fast as the rope X |
|---|---|---|---|---|---|
| 5 kg | 30 mm | 0.4 | 1.13 | 0.61 | 0.26 |
| 5 kg | 75 mm (axle) | 1 | 2.31 | 1.36 | 0.83 |
| 10 kg | 30 mm | 0.4 | 1.05 | 0.55 | 0.12 |
| 10 kg | 60 mm | 0.8 | 1.45 | 0.79 | 0.49 |
| 10 kg | 75 mm (axle) | 1 | 1.62 | 1.21 | 0.70 |
| 30 kg | 75 mm (axle) | 1 | 1.35 | 0.87 | 0.39 |

How I read it (all G, guessed now):

- **D = F** (drag), **T = F - X** (what the turning wheels push). In set 1 T was 0.09 to 0.35 and the same at all depths; here it is 0.30 to 0.53, up and down with depth, probably noise of the simulation.
- Between depths: straight line. Between weights: straight line in the logarithm of the weight. Missing points (5 kg at 60 mm, 30 kg at 30 and 60 mm) take the shape of the 10 kg rover between its ends. Under 10 kg to 5 kg, over 10 to 30 kg; nothing outside.
- Below 30 mm: the line goes on to d = 0.3, never under 0. Over the axles: twice the value at d = 1.5, as in set 1.
- Every rover is different: S and F each x (0.7 to 1.4, 90 of 100, one draw for both); T + a draw from -0.13 to 0.13 (the width T has in set 1).
- **Belly:** on top, from d = 0.8 on: 0.1 to 0.4 of the weight x (d - 0.8)/0.7, added to S and D.
- Going back: k x D - T, k 0.6 to 1.1, as in set 1. Slopes, tipping, dead motors, alarm, anchors: all as in set 1.
- Who counts as stuck: the same rule, so **another crowd of rovers** (more shallow ones).

## 2. The hard test load

Reported to me: test with 1.5 times the needed pull for 30 seconds, up to 3 throws: failed pulls fall from 33 to 2 of 100 for an unknown anchor, 19 give up.

In this chain: the winch pulls 1.5 x N on the anchor while the wheels are **blocked**. It cannot pull more than the winch (80 N), the tipping limit, and what the blocked wheels hold (S). Passed if the anchor holds the smaller of these. No pass in 3 tries: gives up, counted as lost for a thrown anchor, as "stays out" for one behind. Kind: the machine knows N exactly. The 30 seconds bring nothing here, because my anchors do not creep.

## 3. What comes out

1. Set 1 against set 2: S and X at 5, 7, 10 kg and four depths, and how far apart.
2. The map of the first study, dry sand, 5 to 30 kg, with both.
3. The chain with both, for all machines, and with 25 N and the hard test.

## Changes after the attack, written before the third run

- All changes at the end of [RULES.md](RULES.md) count here too (slopes both ways, alarm 0.60 and so on).
- **Hard test load:** nobody knows the need exactly. In front: the guess of the need is wrong by x 0.7 to 1.4. Behind: tested before the crossing, so one fixed load of 0.75 of the weight, at most what the blocked wheels hold at d = 0.3.
- 1 bad anchor in 20 passes, as with the light test. So the reported "33 to 2 failed pulls" is not a result of this chain.
- A look beside it: set 2 with the push T of set 1, because F - X comes from a rover on a rope, not from one that backs out alone.
