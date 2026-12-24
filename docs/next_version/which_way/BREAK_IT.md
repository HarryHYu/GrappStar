# Break it: what would prove this page wrong?

24 December 2026, version 5 with the one pass rule. The answer has turned round twice, so do not trust it before somebody has tried this. **Nothing here has been tested.**

## The five sentences it stands on

As it is now, 3 kg rover, of 100 imagined places: screw 10, scoop laid out by hand 32, **no machine 58**. (The tables below still split the scoop by the letter: add thrown and laid out. A thrown scoop does not count any more, [THROWN](../scoop_tips/THROWN.md).)

| | The sentence | Cheapest look that proves it false | If it is false |
|---|---|---|---|
| 1 | **A 3 kg rover can press a screw down with only about 0.9 kg.** | 10 minutes, nothing printed. Load your rover or a toy truck to 3 kg. Kitchen scale beside its end wheels, push a stick from its deck down on the scale until those wheels lift. **False if the scale shows 1.5 kg or more.** | no machine 50, screw 27 |
| 2 | **Pressed like that, the small screw stops 2 to 6 cm deep in settled soil.** | The first hour, one printed screw (`02_small_screw_and_key`, 46 minutes, 21 g). Three places in a lawn or path edge, 0.9 kg of push. **False if 2 of 3 go in 8 cm or more.** | about as in a dug bed: no machine 55, screw 18 |
| 3 | **At that depth it holds less than 2.5 kg in 4 of 5 places.** | The same hour: pull each with a luggage scale. **False if all 3 hold 2.5 kg.** | if it held everywhere: no machine 32, screw 68 |
| 4 | **A dug-in rover that turns its wheels still needs about a third of its weight, sometimes two thirds.** | One hour, nothing printed: toy truck or pram, 5 kg, sunk to the axles in dry sand. Wheels turned a little faster than you pull, 8 pulls. **False if most need under 0.75 kg.** | no machine 39, scoop 46. If they need as much as blocked wheels: **no machine 98** |
| 5 | **The 104 g scoop holds about 3 kg in loose dry sand after 66 cm of dragging, and nothing in 15 of 100 sands.** | The dearest look. Print the scoop, 5 pulls. **False if the middle one holds under 1 kg, or over 6 kg.** With the 140 g scoop of the sand day: under 1.7 or over 10 kg. | it never holds: no machine 90. It always holds, twice as hard: 34 |

**Sentences 4 and 5 move the answer most, and both are answered by the sand day.** 1 costs nothing. Do it today. From [break_it.txt](break_it.txt).

**A sixth sentence, found later the same day: our high sum for the hold in soil is the right one.** If the low one is, the screw falls from 10 to 0, the scoop has 37, no machine 63. The first hour asks this too, and so does the thick stick in the garden ([both ends](../anchor_tests/LOW_END.md)).

**And one choice of ours, which no look can prove false:** the doors are strict. If the wheels need more than half of the weight, the page stops, before the scoop is even asked. Without that one stop "no machine" would be 39 instead of 58. We keep it, because a machine without reserve fails on the first bad day. You may decide otherwise.

## Somebody else did the sum again

Two programs, each written blind: from our words only, without our program. The second got no results to look at either.

| Try | What it was given | "No machine" | Screw and scoop |
|---|---|---|---|
| First, version 4 | the README | within 3 at every weight | **not within 3.** 3 kg, screw: 0.4 against 10 in its first run. That was a slip in its own program; with it mended, 14 |
| **Second, version 5** | [RULES.md](RULES.md) and the table of places | **within 1** | **within 1** |

The second one, screw / thrown / laid out / no machine:

| Rover | Ours | The second program |
|---|---|---|
| 2 kg | 5 / 17 / 17 / 60 | 5 / 17 / 17 / 61 |
| 3 kg | 10 / 16 / 16 / 58 | 10 / 16 / 16 / 58 |
| 5 kg | 0 / 12 / 12 / 76 | 0 / 12 / 12 / 76 |
| 10 kg | 0 / 6 / 6 / 88 | 0 / 6 / 6 / 88 |
| 20 kg | 0 / 3 / 3 / 94 | 0 / 3 / 3 / 94 |

It was written twice: for the rules of this morning, and again after the one pass rule. Both times within 1.

**What the first try was good for:**
- The README never said where the doors are. Now RULES.md says everything.
- **It found a real mistake of ours:** the 2 kg rover pressed with 0.9 kg in our sum, but it can give only 0.6. Its screw falls from 12 to 4 of 100.

**What this does not show.** Both programs use the same guesses and the same table of screw depths. Agreement means: the sum is done right. It does not mean that the guesses are right. Only the five looks above can show that.

Files: [second_program.py](second_program.py), [second_program.txt](second_program.txt), first try in `first_try/` (its first output, and its program after the mend).
