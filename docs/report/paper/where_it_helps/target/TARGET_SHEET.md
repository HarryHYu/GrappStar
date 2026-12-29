# Target sheet: what must the anchor do?

**Newer:** [TARGET_NOW](TARGET_NOW.md), with a third sum after measured wheels, and the winch.

29 December 2026. **Calculated from guesses, nothing tested. Read every number as "about":** one changed guess moves a box from 16 to 73 newtons, or makes it impossible.

**Corrected 29 December: tipping was counted too hard** (the rope exit sinks with the rover). Old, now, for a 1 kg kit, save 20, sits 90, set 1 / set 2: 5 kg 24 / 50, now 20 / 32 N; 7 kg 32 / 56, now 27 / 39 N; 10 kg 42 / 66, now 37 / 50 N. The old sentence "saving 30 is not possible" was wrong.

What is counted: rovers in dry sand that need **more than reversing**. The alarm and reversing come first, then **one** thrown anchor. Rope 3 cm over the deck, wheels turning slowly. The line jams in 10 of 100, the blade breaks in 20. "Sits 60" = sits in 60 of 100 tries.

## Newtons the anchor must hold (our guesses / grain simulation)

| Rover | Kit | Save 10, sits 60 | Save 10, sits 80 | Save 20, sits 80 | Save 20, sits 90 |
|---|---|---|---|---|---|
| 5 kg | 0.5 kg | 11 / 18 | 8 / 14 | 22 / 36 | 19 / 29 |
| 5 kg | 1 kg | 12 / 20 | 9 / 15 | 24 / 39 | 20 / 32 |
| 5 kg | 2 kg | more than a third of the rover, too heavy | | | |
| 7 kg | 0.5 kg | 15 / 23 | 11 / 18 | 30 / 45 | 25 / 37 |
| 7 kg | 1 kg | 16 / 25 | 12 / 19 | 32 / 48 | 27 / 39 |
| 7 kg | 2 kg | 18 / 28 | 14 / 21 | 36 / 54 | 30 / 44 |
| 10 kg | 0.5 kg | 21 / 29 | 16 / 22 | 42 / 57 | 35 / 48 |
| 10 kg | 1 kg | 22 / 31 | 17 / 23 | 43 / 60 | 37 / 50 |
| 10 kg | 2 kg | 24 / 33 | 18 / 25 | 47 / 66 | 40 / 55 |

Middle values. Single anchors scatter by about 2.5 times up or down.

- **Aim for: sits in 90 of 100, holds about 55 N, line and blade do not fail more often than we guess.** That saves about 20 in every box up to a 1 kg kit. (50 N gives 19 to 27 by the second program; only the 10 kg rover in the grain simulation stays just under 20.)
- **Save 30** needs an anchor that sits in 95 of 100 and holds about 70 to 110 N in our guesses. In the grain simulation it is only just reached by an anchor that always sits and is far stronger. Not a realistic goal.
- "Sits 90" is a little kinder to the designer than it sounds: sand and place differ, so in the sum it is about 85 on average.
- **If it sits in only 40 of 100:** save 10 needs 20 to 43 N, or 33 to 63 N.
- The weight of the kit changes little here. That is too kind: a heavier rover digs in more often.

## What moves the sheet most (7 kg, 1 kg kit, save 20, sits 90: 27 / 39 N)

| Changed | Newtons |
|---|---|
| Drag of the dug in rover x 1.5 | 38 / not possible |
| Drag x 0.67 | 21 / 24 |
| Blade whole in 56 of 100, not 80 | 73 / not possible |
| Only half of the tipping pull may be used, not two thirds | 31 / 78 |
| All slopes up / all down | 62 / 78, and 16 / 24 |

## Never hold wheels while the rope pulls

What the anchor adds, of 100 (sits 60, 47 N, 1.1 kg):

| The wheels during the pull | Our guesses | Grain simulation |
|---|---|---|
| All blocked | 3 | 0 |
| Four held, two turning, stiff frame | 6 | 1 |
| All rolling freely | 13 | 4 |
| **All turning slowly** | **17** | **15** |

"Slowly" = in the simulation the wheels turned 1.3 times as fast as the rope pulled.

## A rival: inching

Some wheels stand and hold, the others move, then they change. It needs joints between the wheels, so a new chassis. A 400 kg vehicle pulled 33 to 37 % of its weight this way and 25 to 27 % when rolling ([2015](https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf)). Put into this sum, with no weight for the extra motors, which is kind:

| Of 100 that need more than reversing | Our guesses | Grain simulation |
|---|---|---|
| Alarm and normal reversing | 16 | 6 |
| Alarm and inching, no anchor | 25 to 30 | 13 to 19 |
| Alarm, reversing, thrown anchor | 33 | 21 |
| Alarm, inching, thrown anchor | 40 to 43 | 28 to 34 |

Inching does not clearly win, but it is close, and both together are best. Whether it works on a 5 kg rover is not known.

## Two programs

A second program was written by another helper from the rules, without a look at `target.py`. It needs a little more: on average 0.6 N more for "save 10" and 2 N more (5 %) for "save 20", at most 5 N more in a single box. Its own chance error is about 6 %. Both share the same rules, so this checks the sum, not the guesses. Its table: `second_program.csv`.

Files: `target.py`, all numbers in `target.txt` and `target.csv`. The rules of the sum: [../system/RULES.md](../system/RULES.md).
