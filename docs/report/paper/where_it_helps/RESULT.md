# Where does an anchor plus winch really help?

29 December 2026. **Calculated from guesses. Nothing was tested, by us or by this sum.** 200,000 imagined stuck rovers, each with five anchors and three ways to get out.

![Map: weight across, ground up, colour = of 100 stuck rovers, how many come out only because of the anchor](map.png)

## The sweet spot, in one sentence

**In a calculation from guesses: a rover of 5 to 10 kg in loose dry sand, on level or nearly level ground, wheels still turning slowly, a set of at most a third of its weight, a rope that leaves low, and an anchor that really holds 40 N (5 kg) to 75 N (7 to 10 kg): of 100 stuck rovers 43 to 54 come out only because of it on level ground (27 to 38 if the pull comes from the grain simulation), and 23 to 32 over our whole mixture of slopes up to 20 degrees.**

**Corrected 29 December: tipping was counted too hard.** When the wheels dig in, the whole rover sinks and the rope with it; the first sum had left the rope at its old height. Old and new: 7 kg with 75 N 27, now 32; on level ground 47, now 54; best box on Earth 38, now 50; Moon 33 to 43, now 48 to 61. The order of the boxes hardly changes.

The highest numbers on Earth stand further right (45 kg with 1000 N: 40 to 50). But that set weighs 5 to 12 kg, nobody here has an anchor like that, and a rover of that size can carry a bought winch.

## Three places where it is useless

1. **Steep ground, 15 degrees uphill: 0 to 9 of 100** with 40 or 75 N, at 5 to 10 kg. Most rovers there roll back out by themselves, and the others need too much pull while the anchor holds less.
2. **Very small rovers, 2 to 3 kg: 0 to 10 of 100** on Earth. Every anchor that is strong enough is too heavy to carry. Lift the rover out by hand.
3. **Heavy rovers with a light anchor: 1 to 5 of 100** from 20 kg up with 40 N, on Earth.

**And our launcher of today is a test bench, too heavy for a rover of 5 to 10 kg:** it weighs about 6 kg. Its dart, which holds 6 N in dry sand, frees 0 to 5 of 100 on Earth, even without that weight.

## What this means for the next machine

For 7 kg and 75 N in dry sand, one thing changed at a time:

| | Free only because of the anchor, of 100 |
|---|---|
| As on the map, anchor laid down well (sits in 85 of 100) | **32** |
| Anchor sits in 50 of 100 | 19 |
| **Thrown as today (sits in 15 of 100)** | **7** |
| **Rope 55 cm above the ground, as on our launcher** | **7** |
| Both | **3** |
| Motors dead, wheels stand still | 17 |

1. **First make the anchor sit, and let the rope leave low.** Each of them costs three quarters of the rescues. A stronger anchor does not make up for it: at 10 kg, 200 N frees 33 and 75 N frees 24, but a set for 200 N is too heavy for some of them.
2. **40 N for 5 kg and 75 N for 7 to 10 kg is enough.** With a low rope, tipping stops the rescue in only about 10 of 100 cases (28 before the correction). With the rope 55 cm up it decides nearly everything: [the rule for the rope](rope_rule/ROPE_RULE.md).
3. **Turn the wheels slowly.** Rope alone gets 6 to 15 of 100 out, rope and wheels 42 to 52 (with those that need no anchor).
4. **First of all try to drive backwards.** 17 to 37 of 100 get out that way without any machine.

**The Moon looks better (about 48 to 61), but be careful:** N is what the anchor holds THERE. A plough that holds 75 N in dry sand holds only 20 to 26 N in Moon dust (calculated earlier).

## How sure is this?

- **The sum: good.** A second program, written by another helper from the rules alone, agrees in all 250 boxes within 2 of 100 (chance). About 15,900 rescues, played step by step in the project's own rescue yard, give the same answer in 99.9 of 100. The yard shares the same guesses, so this checks the sum and not the guesses.
- **The guesses: weak.** Nobody we found has measured the pull on a small dug in rover. Moist sand, garden soil and mud are nearly blind; do not read differences between those rows.
- **Change one guess and the best box (7 kg, 75 N, dry sand) moves between 6 and 53.** What moves it most: slope, whether the anchor sits, height of the rope, how easily a rover backs out.
- **We are probably still too kind.** The one real machine of this kind, a 75 N set of a university team, brought its rover from 15 to 17 degrees of slope, then the ground at the anchor gave way. Our sum promises 23 to 30 degrees.
- **Too kind also:** no second try of the wheels, no rocking. **Too harsh:** only one try of the anchor.
- **What was corrected on the way:** the first map was up to 50 points higher in a single box (1000 N, 20 kg, mud). A wrong sign in the tipping sum was found by the second program; big anchors were too light and sat too often, found by the attack on the inputs. All changes stand at the end of [INPUTS.md](INPUTS.md), the first map in `first_run_map.csv`.

**The two measurements that would settle most:** the pull on a dug in rover of 5 kg with turning wheels, and how often a thrown anchor sits in 20 throws. Both need only sand and a luggage scale, and the second one a safe way to throw.

## Files

[INPUTS.md](INPUTS.md) rules, ranges, sources, changes. [ATTACK.md](ATTACK.md) outside sources against the inputs. [map.csv](map.csv) all 250 boxes with the three ways. [numbers.txt](numbers.txt) tables and 19 other looks. [checks.txt](checks.txt) comparison, what stops the rescues, the real machine. `helps.py` the sum (2 seconds), `second_program.py` the second one, `yard_check.py`, `checks.py`, `picture.py`.
