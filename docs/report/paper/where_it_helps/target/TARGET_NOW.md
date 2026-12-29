# The target now, with the drag that others measured

**No, the anchor does not have to hold twice as much. About 55 newtons and "sits in 90 of 100" stays right for 5 and 7 kg, and just reaches a 10 kg rover. The weak point is the way of the line, not the anchor.**

29 December 2026. **Calculated from guesses, nothing tested by us.** The new row is the third sum of [WHY_BACK](../why_back/WHY_BACK.md): drag after a published curve for free wheels in loose sand (measured points of one 1.2 m wheel), our own guess for the push of the wheels and the depth of the track. Rules as in [TARGET_SHEET](TARGET_SHEET.md): alarm and reversing first, one throw, kit 1 kg, wheels turning, of 100 rovers that need more than reversing.

## The anchor (line leaves 3 cm over the deck)

Newtons it must hold, middle value. 10 N is about 1 kg on a luggage scale.

| Rover | Save 10, sits 60 | Save 10, sits 80 | Save 20, sits 80 | **Save 20, sits 90** | If the drag is 1.25 times that | What 55 N, sits 90, saves |
|---|---|---|---|---|---|---|
| **5 kg** | 18 (before 12 / 20) | 14 (9 / 15) | 35 (24 / 39) | **29** (20 / 32) | 51 | 25 |
| **7 kg** | 25 (16 / 25) | 19 (12 / 19) | 46 (32 / 48) | **39** (27 / 39) | 65 | 24 |
| **10 kg** | 34 (22 / 31) | 26 (17 / 23) | 62 (43 / 60) | **53** (37 / 50) | 85 | 21 |

In brackets: our old guesses / the grain simulation. **The third sum lands beside the simulation, not beside our guesses.** So plan with the higher number of each pair. If the real drag is a quarter higher still, the 10 kg rover needs about 85 N. Only a pull in sand can tell.

**From 55 cm, a lower line gives more than a stronger anchor, if the anchor holds about 20 N or more.** At 18 cm twice the strength is worth at least as much, and at 10 N or less strength comes first ([second version of the paper](../note_2/paper.pdf)). Same anchor (55 N, sits 90), line at 55, 18 and 8 cm over hard ground: 5 kg saves 6, 25, 34. 7 kg: 7, 25, 29. 10 kg: 9, 22, 23.

## The winch: what must arrive at the rover, line at 8 cm?

With an anchor of 55 N that sits in 90 of 100, read between the steps of `target_now.txt`:

| Rover | Pull to save 10 | Pull to save 20 | All it can save |
|---|---|---|---|
| 5 kg | 15 N | 27 N | 34 |
| 7 kg | 20 N | 38 N | 29 |
| 10 kg | 28 N | 67 N | 23 |

What the machines of this project give, by their own pages (calculated, nothing pulled):

| Winch | Pull that arrives | 5 kg | 7 kg | 10 kg |
|---|---|---|---|---|
| **Hand winch, line at about 5 cm** ([WINCH_RESCUE](../../../../next_version/winch_rescue/README.md)) | 49 N, its own stop rule | yes | yes | saves 10, not 20 |
| **Launcher, line straight from the top, 55 cm** (program stops at 40 N) | 33 to 36 N ([LOW_ROPE](../../../../rover/LOW_ROPE.md)) | tips first | tips first | tips first |
| **Launcher, line bent down to a low hook, no rollers** | 13 to 21 N of 40 ([LOW_ROPE](../../../../rover/LOW_ROPE.md)) | saves about 10 | about 10 at best | no |
| **Launcher, two rollers that turn, line at 8 cm** | about 32 to 36 N of 40, if each roller takes 5 to 10 % (guess) | yes | saves 10, nearly 20 | saves 10, not 20 |
| **The same, both rollers stuck with sand** | about 18 to 25 N of 40, friction 0.15 to 0.25 round two right angles (our sum) | saves 10, at best nearly 20 | about 10 | no |

- **So the limit of the launcher is its program (40 N) and the bends, not the pins.** The pins of today's reel break at 149 N (full drum) to 202 N (empty), at the reel itself ([RANGE_NOTE](../../../../../base/out/d51/physics/RANGE_NOTE.md)). After two bends that is still about 70 to 160 N, depending on the friction. So the pins are above every number here. The launcher's own specification gives 55 N at the dart as the most it should pull.
- **A dirty roller costs about as much as a lighter rover brings:** from 34 to 22 N the 7 kg rover falls from about 18 to about 12 saved.
- **Do not simply bend the line down on today's launcher.** By [LOW_ROPE](../../../../rover/LOW_ROPE.md) the line then pushes the sled back and can draw the springs. That page says no to it. A low line needs its own winch, low on the rover.
- The launcher weighs 6 kg. These numbers count a kit of 1 kg.

## What to do with it

1. Anchor: 55 N in sand, 9 of 10 sit. Not stronger. Better: sits more often, does not break.
2. Winch: 40 N at the rover for 5 and 7 kg, 70 N for 10 kg, line at 8 cm, as few bends as possible.
3. First measure the drag. Without it, 53 N for the 10 kg rover may be 42 or 85.

Program: `target_now.py`, numbers: `target_now.txt`, the third set: `../why_back/third_set.py`. No second program for the third set yet.
