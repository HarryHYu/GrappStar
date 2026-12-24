# How far must the scoop be thrown, and is it worth it?

24 December 2026. One page of sums by two teams: the light launcher team and the system team. **Everything is calculated or guessed. Nothing was built, thrown or pulled.** Dry loose sand, level ground, wheels turning slowly.

> **Corrected on 24 December: far too kind to the landing.** The old page said "all together about half". By a [newer sum in 3D](../../scoop_tips/THROWN.md) today's 104 g scoop holds after only **12 to 17 of 100 throws**, so of 100 missions with a 3 kg rover **about 10** work, not 54. The tables below say what happens **after** the scoop has dug in. Laid down by hand before the crossing: about 76 of 100.

## The answer

1. **As a help for real stuck rovers: no thrown scoop as the next machine; whether set-before is better is open, the hand test decides (System team, 24 December).** Setting a screw *before* the crossing is lighter, throws nothing, and can be tested by its own pull. But new sums say a 2 to 5 kg rover is mostly too light to push the screw into settled soil ([MACHINE.md](../../set_before/machine/MACHINE.md)). A person with a rope is better wherever a person can stand.
2. **If the thrown scoop is still built, as the idea this project began with: 3.0 m.** It is the smallest throw that still leaves enough way when two things go wrong at once: a short throw and slow digging. More throw brings almost nothing. The new drawing is this one.
3. **One number decides more than the throw:** how hard the stuck rover must be pulled, divided by its weight (the *wheel share*). Nobody has measured it. Our middle guess is 0.3, two numbers of others say about 0.6 ([PULL_TO_WEIGHT](../../../report/PULL_TO_WEIGHT.md)). **So the wheel test comes first.**

## Four throws, same launcher, 104 g scoop

| | 2.1 m | 2.4 m | **3.0 m** | 3.6 m |
|---|---|---|---|---|
| Energy in the spring | 2.6 J | 3.0 J | **4.0 J** | 4.9 J |
| Pull of the hand to draw it | 25 N | 27 N | **31 N** | 34 N |
| Leaves at, energy in flight | 5.0 m/s, 1.3 J | 5.3, 1.5 J | **6.1, 2.0 J** | 6.8, 2.4 J |
| Rail, deck needed | 42, 36 cm | 43, 37 cm | **46, 40 cm** | 49, 43 cm |
| Mass by hand / with motor | 698 / 765 g | 705 / 772 | **719 / 786** | 732 / 799 |
| Nose on landing, normal / firm dry sand | 3.0 / 1.5 | 2.9 / 1.4 | **2.5 / 1.2** | 2.3 / 1.1 |
| Short throw, if our guesses are off | 1.7 m | 1.9 m | **2.4 m** | 2.8 m |
| Way left: expected throw, digging 40 cm | 0.76 m | 1.0 m | **1.6 m** | 2.2 m |
| **Way left: short throw, digging 66 cm** | **0.06 m** | 0.26 m | **0.76 m** | 1.2 m |

- **Needed: 0.5 to 0.6 m.** Way = throw minus 0.18 m (the line begins ahead of the rail), minus digging, minus 0.8 m rest where the line gets steep.
- **Nose:** the factor against breaking, from `../../one_scoop/NOSE.md`, for the speed without a line. Below 1.5 I would not trust it. **So firm sand is out for all four.**
- **Tipping, 3 kg rover** with everything on it, line 12 cm high: at 38 N level, 30 N with the line 10 degrees down, 24 N at 30 degrees. Nearly the same for all four. Needed: 12 N at a wheel share of 0.3, 19 N at 0.5.
- **Danger zone: 20 x 10 m, the same for all four.** Without a line, light scoop, no losses, thrown at 40 degrees: 3.8 / 4.3 / 5.2 / 6.1 m, up to 8.7 m/s. Bouncing and mistakes need the rest.

## In how many simulated sands does the rover get 60 cm on?

Of 100 sands and throws, both drag sums count half. The scoop drags until it holds enough, then the rover moves, the line gets steeper. In brackets our harsh case: the scoop holds a quarter less, the line acts twice as steep, the last 50 cm are not used.

| Wheel share | Rover | 2.1 m | 2.4 m | **3.0 m** | 3.6 m |
|---|---|---|---|---|---|
| 0.3 | 2 kg | 87 (85) | 87 (85) | **87 (85)** | 87 (85) |
| 0.3 | 3 kg | 85 (81) | 85 (81) | **85 (84)** | 85 (84) |
| 0.3 | 5 kg | 81 (50) | 81 (63) | **81 (69)** | 81 (70) |
| 0.5 | 2 kg | 85 (69) | 85 (76) | **85 (79)** | 85 (79) |
| 0.5 | 3 kg | 79 (46) | 79 (59) | **81 (66)** | 81 (66) |
| 0.5 | 5 kg | 54 (20) | 59 (25) | **64 (35)** | 65 (39) |
| 0.8 | 2 kg | 0 | 0 | **0**, it tips. Dug in deep 77 (67)* | 0 |
| 0.8 | 3 kg | 40 (15) | 53 (21) | **61 (33)** | 64 (37) |
| 0.8 | 5 kg | 0 | 0 | **0**, winch too weak | 0 |

- **The system team counted once more in its own way** (`../../system_sum/how_far_check.py`): nothing closer than 80 cm to the scoop, 60 cm of way. In brackets the scoop holds a quarter less.

| Wheel share, 104 g scoop | 2.1 m | 2.4 m | **3.0 m** | 3.6 m |
|---|---|---|---|---|
| 0.3, 3 kg | 68 (61) | 84 (81) | **86 (86)** | 86 (86) |
| 0.5, 3 kg | 54 (45) | 72 (57) | **81 (68)** | 81 (68) |
| 0.5, 5 kg | 44 (27) | 51 (33) | **68 (47)** | 68 (48) |
| **0.6, careful,** 3 kg | 51 (43) | 67 (49) | **77 (67)** | 77 (67) |

At 0.6 a 5 kg rover needs 35 N. The winch gives 30, so it does not come out ([careful.txt](../../which_ground/careful.txt)). The 3.0 m stay the right throw.

- **Counted once more on 24 December with a new sum for a steep line** (`steep.py`, `steep.txt`, first team's drag sum only). A dug-in scoop keeps its whole hold up to 12 degrees, 0.83 at 17, 0.66 at 22, 0.43 at 31, a quarter at 45. Our older numbers came from a lighter scoop: too strict for flat lines, too kind for steep ones. **No answer changes.** Most places move by 3 or less. The biggest changes: 5 kg at 0.5, 3.0 m, harsh: 45, not 35. 2 kg at 0.5, 2.1 m, harsh: 61, not 69. So 2.1 m looks a little worse than before, 3.0 m a little better. The table above keeps the old numbers.
- **Nearer than 40 cm to the scoop the rover should never come:** there the line is steeper than 17 degrees.
- **So in both counts the gain ends at 3.0 m.** In the plain column of our count 2.4 m looks as good, because we let the rover come nearer to the scoop.
- **The two teams are not independent on the digging:** both use the same simulated sands and the same guessed short throws. Only the way of counting differs.

\* System team: while the rover is sunk, the line sits half a wheel lower. That holds until it climbs out.

- **Light scoop, 69 g:** the same up to 3 kg at 0.3. Worse for 5 kg (73 at 3.0 m) and at 0.5 (67 for 3 kg).
- **Other shape, 104 g:** steeper blades were tried. 33 degrees holds more in the good sands but skates in more of them: 80 for 3 kg at 0.3, 62 at 0.5. 37 degrees: about 50. **The present 28 degrees stays.**
- **About 15 of 100 sands never hold it, at any throw.**
- **This is not the chance of a rescue.** The scoop must also land so that it digs in, the line must run free and the nose must stay whole (I guess 90 of 100 each). **New, of 100 missions, 3 kg rover, wheel share 0.3 and 0.5** ([missions.txt](../../scoop_tips/missions.txt)): today's scoop **9 to 13**, with 75 g of coins on it 25 to 40, as a flat V with a heavy nose 49 to 66 (not drawn, 190 g, flies 2.4 m instead of 3.0). Laid down by hand 76. (Old and wrong: 78 of 100 land right, all together about half.)
- **Uphill 15 degrees: nothing.** The rover needs about twice as much and the scoop holds a third less.

## Against the other two

| | Thrown scoop, 3.0 m | Screw set before the crossing | A person with a rope |
|---|---|---|---|
| Extra mass on the rover | about 0.87 kg with motor and battery | 0.45 kg (guess) | an eye to hook in |
| Ground | loose dry sand only | damp sand, about half of dug beds. **Settled garden soil mostly not, dry sand not.** Set by a person: settled soil too, by the sum | any |
| Slope | no | yes, back downhill | yes |
| Already stuck, nobody near | **yes, its only strong point** | no, must be set before | no |
| Known to hold before it is needed | no | **yes, by its own pull, if it gets in** | yes |
| Something flies, letter to the police | yes | **no** | no |
| Must be bought | motor, driver | nothing for the first test | nothing |
| 25 real stuck robots: likely / maybe helped (judged by one person) | **0 / 0** | 0 / 5 | 2 / 9 |

From `../../set_before/`, `../../SYSTEM_SUM.md` and `../../who_gets_stuck/`. Best of all in that list costs nothing: **notice early that the wheels slip, stop, drive back** (6 likely, 5 maybe).

In dry sand the screw does not hold. **There the same scoop, laid down by hand or by the rover before the crossing, needs no launcher at all.** Nobody has drawn that yet.

## What the letter to the police would have to say

The same for all four throws, only the numbers change. **The present draft describes another machine and must be rewritten,** an adult sends it, and nothing gets a spring before the answer. We do not know what the law says. New facts for it:

- One steel spring, 31 N, 4.0 J stored. No rubber. No barrel, no grip, no sights. Open rail on a rover, 46 cm.
- It throws one blunt plastic scoop of 69 to 104 g on a line, at about 6 m/s with 2 J, about 3 m far.
- **Let go by hand: two cords, each lifts one hook.** No gear, no motor. (The old draft says a gear with a gap. The question "is this a trigger or similar device?" must be asked for the hooks.)
- A red bar and a third cord block it until everybody stands 3 m behind.

## Would change our mind

- **The hand test of the screw** ([FIRST_HOUR.md](../../set_before/machine/FIRST_HOUR.md)): pressed as a 3 kg rover can, 2 of the first 3 tries hold 2.5 kg and then 8 of 10 more: then set-before comes first. Otherwise no such rover sets it in that soil.
- **Wheel share under 0.35 in the test, and the scoop holds 2.5 kg in 8 of 10 pulls after 66 cm,** and the letter is answered with yes: then the thrown one is worth building, 3.0 m.
- Wheel share over 0.7: drop it, whatever the throw. It might still work for 3 kg, but without any reserve.
- The scoop's nose breaks in the drop test from 2.5 m on loose sand: drop it, or go back to 2.1 m for rovers up to 3 kg.

**Sums:** `how_far.py`, results `how_far.txt`; steep line `steep.py`, `steep.txt`. **Signed:** light launcher team, yes. System team: yes, with its three corrections, which are in, and with the new wording of point 1. An earlier version said that set-before is better; both teams took that back on 24 December.
