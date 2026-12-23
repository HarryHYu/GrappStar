# How far must the scoop be thrown, and is it worth it?

24 December 2026. One page of sums by two teams: the light launcher team and the system team. **Everything is calculated or guessed. Nothing was built, thrown or pulled.** Dry loose sand, level ground, wheels turning slowly.

## The answer

1. **As a help for real stuck rovers: no thrown scoop is worth it as the next machine.** Setting a screw *before* the crossing is lighter, throws nothing, and can be tested by its own pull. A person with a rope is better wherever a person can stand.
2. **If the thrown scoop is still built, as the idea this project began with: 3.0 m.** It is the smallest throw that still leaves enough way when two things go wrong at once: a short throw and slow digging. More throw brings almost nothing. The new drawing is this one.
3. **One number decides more than the throw:** how hard the stuck rover must be pulled, divided by its weight (the *wheel share*). Nobody has measured it. **So the wheel test comes first.**

## Four throws, same launcher, 104 g scoop

| | 2.1 m | 2.4 m | **3.0 m** | 3.6 m |
|---|---|---|---|---|
| Energy in the spring | 2.6 J | 3.0 J | **4.0 J** | 4.9 J |
| Pull of the hand to draw it | 25 N | 27 N | **31 N** | 34 N |
| Leaves at, energy in flight | 5.0 m/s, 1.3 J | 5.3, 1.5 J | **6.1, 2.0 J** | 6.8, 2.4 J |
| Rail, deck needed | 42, 36 cm | 43, 37 cm | **47, 40 cm** | 49, 43 cm |
| Mass by hand / with motor | 698 / 765 g | 705 / 772 | **719 / 786** | 732 / 799 |
| Nose on landing, normal / firm dry sand | 3.0 / 1.5 | 2.9 / 1.4 | **2.5 / 1.2** | 2.3 / 1.1 |
| Short throw, if our guesses are off | 1.7 m | 1.9 m | **2.4 m** | 2.8 m |
| Way left: expected throw, digging 40 cm | 0.76 m | 1.0 m | **1.6 m** | 2.2 m |
| **Way left: short throw, digging 66 cm** | **0.06 m** | 0.26 m | **0.76 m** | 1.2 m |

- **Needed: 0.5 to 0.6 m.** Way = throw minus 0.18 m (the line begins ahead of the rail), minus digging, minus 0.8 m rest where the line gets steep.
- **Nose:** the factor against breaking, from `../../one_scoop/NOSE.md`, for the speed without a line. Below 1.5 I would not trust it. **So firm sand is out for all four.**
- **Tipping, 3 kg rover,** line 12 cm high: at 38 N level, 30 N with the line 10 degrees down, 24 N at 30 degrees. Nearly the same for all four. Needed: 12 N at a wheel share of 0.3, 19 N at 0.5.
- **Danger zone: 20 x 10 m, the same for all four.** Without a line, light scoop, no losses, thrown at 40 degrees: 3.8 / 4.3 / 5.2 / 6.1 m, up to 8.7 m/s. Bouncing and mistakes need the rest.

## In how many simulated sands does the rover get 60 cm on?

Of 100 sands and throws, both drag sums count half. The scoop drags until it holds enough, then the rover moves, the line gets steeper. In brackets our harsh case: the scoop holds a quarter less, the line acts twice as steep, the last 50 cm are not used.

| Wheel share | Rover | 2.1 m | 2.4 m | **3.0 m** | 3.6 m |
|---|---|---|---|---|---|
| 0.3 | 2 kg | 87 (85) | 87 (85) | **87 (85)** | 87 (85) |
| 0.3 | 3 kg | 85 (81) | 85 (81) | **85 (84)** | 85 (84) |
| 0.3 | 5 kg | 81 (50) | 81 (63) | **81 (69)** | 81 (70) |
| 0.5 | 2 kg | 57 (46) | 64 (53) | **85 (79)** | 85 (79) |
| 0.5 | 3 kg | 79 (46) | 79 (59) | **81 (66)** | 81 (66) |
| 0.5 | 5 kg | 54 (20) | 59 (25) | **64 (35)** | 65 (39) |
| 0.8 | all | 0 | 0 | **0** | 0 |

- **The second team's own sum** (`../../system_sum/how_far_own.py`, committed before they saw this page), 3 kg, 60 cm replaced by 50 cm:

| Wheel share, 104 g scoop | 2.1 m | 2.4 m | 3.0 m | 3.6 m |
|---|---|---|---|---|
| 0.3, theirs / ours | 84 / 85 | 86 / 85 | 86 / 85 | 86 / 85 |
| 0.5, theirs / ours | 77 / 79 | 81 / 79 | 82 / 81 | 82 / 81 |

- **Where we differ:** in their sum 2.4 m is already almost as good as 3.0 m. They let the throw vary by 10 %, we take up to 20 % short, and only we count tipping and the line getting steeper. So 3.0 m is the careful choice, not a must.
- **Not independent:** both use the same simulated sands and the same digging. If those are wrong, both are wrong.
- **Light scoop, 69 g:** the same up to 3 kg at 0.3. Worse for 5 kg (73 at 3.0 m) and at 0.5 (67 for 3 kg).
- **Other shape, 104 g:** steeper blades were tried. 33 degrees holds more in the good sands but skates in more of them: 80 for 3 kg at 0.3, 62 at 0.5. 37 degrees: about 50. **The present 28 degrees stays.**
- **About 15 of 100 sands never hold it, at any throw.**
- **This is not the chance of a rescue.** The scoop must also land right (about 78 of 100 in a simulation on hard ground), the line must run free and the nose must stay whole (I guess 90 of 100 each). **All together about half,** and only if the wheel share is 0.5 or less.
- **Uphill 15 degrees: nothing.** The rover needs about twice as much and the scoop holds a third less.

## Against the other two

| | Thrown scoop, 3.0 m | Screw set before the crossing | A person with a rope |
|---|---|---|---|
| Extra mass on the rover | about 0.87 kg with motor and battery | 0.45 kg (guess) | an eye to hook in |
| Ground | loose dry sand only | garden soil, dug bed, damp sand. **Not dry sand** | any |
| Slope | no | yes, back downhill | yes |
| Already stuck, nobody near | **yes, its only strong point** | no, must be set before | no |
| Known to hold before it is needed | no | **yes, by its own pull** | yes |
| Something flies, letter to the police | yes | **no** | no |
| Must be bought | motor, driver | nothing for the first test | nothing |
| 25 real stuck robots: likely / maybe helped (judged by one person) | **0 / 0** | 0 / 5 | 1 / 7 to 2 / 13 |

From `../../set_before/`, `../../SYSTEM_SUM.md` and `../../who_gets_stuck/`. Best of all in that list costs nothing: **notice early that the wheels slip, stop, drive back** (6 likely, 5 maybe).

In dry sand the screw does not hold. **There the same scoop, laid down by hand or by the rover before the crossing, needs no launcher at all.** Nobody has drawn that yet.

## What the letter to the police would have to say

The same for all four throws, only the numbers change. **The present draft describes another machine and must be rewritten,** an adult sends it, and nothing gets a spring before the answer. We do not know what the law says. New facts for it:

- One steel spring, 31 N, 4.0 J stored. No rubber. No barrel, no grip, no sights. Open rail on a rover, 47 cm.
- It throws one blunt plastic scoop of 69 to 104 g on a line, at about 6 m/s with 2 J, about 3 m far.
- **Let go by hand: two cords, each lifts one hook.** No gear, no motor. (The old draft says a gear with a gap. The question "is this a trigger or similar device?" must be asked for the hooks.)
- A red bar and a third cord block it until everybody stands 3 m behind.

## Would change our mind

- **Wheel share under 0.35 in the test, and the scoop holds 2.5 kg in 8 of 10 pulls after 66 cm,** and the letter is answered with yes: then the thrown one is worth building, 3.0 m.
- Wheel share over 0.7: drop it, whatever the throw.
- The scoop's nose breaks in the drop test from 2.5 m on loose sand: drop it, or go back to 2.1 m for rovers up to 3 kg.

**Sums:** `how_far.py`, results `how_far.txt`. **Signed:** light launcher team, yes. System team: *asked, not answered yet.*
