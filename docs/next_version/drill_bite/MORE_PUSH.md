# What would give the drills more push in the first 2 cm?

24 December 2026. **All CALCULATED, nothing tried.** Push = along each drill, average over the first 2 cm, dart of 255 g, arms on their stops, no new motor and no bought part. Sums: `tricks/more_push.py`, results in `more_push.txt`.

**Answer: fold the leg out in front of the nose and pull 1 N on the rope. That gives about 87 g instead of 26 g, and only programs change, plus something springy in the rope (see the end). Without that: leg only, 47 g.** More than about 1 N of rope helps only after the points are 1 cm in; before that the dart slides.

![All ways side by side, and the best one](img/more_push.png)

| Way | Gained, g | Who changes | Holding force later | Catch |
|---|---|---|---|---|
| Rope 5 N | +241 | rover | less, if it slides (GUESSED) | slides, then lifts the nose |
| Rope 3 N | +157 | rover | the same | the same |
| Leg out + rope 2 N | +116 | dart + rover | nothing, if it does not slide | only after 1 to 2 cm; 2.0 N tips it back |
| Rope 2 N | +111 | rover | nothing, if it does not slide | the same |
| Sitting on the tail, rope slack | +72 | dart + rover | nothing known | needs a first bite and 2 N to get there |
| **Leg out + rope 1 N** | **+62** | **dart + rover** | nothing, leg folds back | leg end may sink in soft soil |
| Arms stop at 60 degrees + rope 1 N | +55 | shape + rover | **22 % more** | tips back at 1.6 N, not 2.0 |
| **Rope 1 N** (or 0 degrees up, not 8: +45) | **+40** | rover | nothing | slides on some grass and sand |
| 100 g more at the tail end | +24 | shape | 3 to 9 % more | flies less far, arm motor at its limit (0.20 of 0.21 N m) |
| **Leg out alone** | **+21** | **dart only** | nothing | the same as above |
| One drill after the other | 0 at the start, +8 at 1 cm | new wires | nothing | the dart rolls. **130 g on one is not there:** nose and both points share the weight |
| Arms stop at 60 degrees | +7 | shape | **22 % more** | |
| A jerk on the rope | 2 to 5, for a moment | rover | | the dart is too light and slow |
| Arms wait at 30 or 40 degrees | -3 to -1 | dart | nothing | worse than the stops with 1 N too |
| Drills turn while the arms swing | 0 | | | the program does it already |
| More from the arms' motor | 0 | | | it already lifts the tail with 0.10 of 0.21 N m (GUESSED from 180 mA). The weight is the limit, not the motor |
| 100 g more in the nose | **-4** | shape | 3 to 9 % more | the nose carries it, not the drills |

**How much rope before it slides?** In x of 100 grounds it stays. It tips back at 2.0 N, if it has not slid before. Rubbing of the dart GUESSED: soil 0.4 to 0.8, grass and sand 0.3 to 0.6.

| Points in | Grass: 1 / 2 / 3 / 5 N | Soil: 1 / 2 / 3 / 5 N | Dry sand: 1 / 2 / 3 / 5 N |
|---|---|---|---|
| 0 mm | 63 / 0 / 0 / 0 | 97 / 0 / 0 / 0 | 63 / 0 / 0 / 0 |
| 5 mm | 100 / 58 / 23 / 2 | 100 / 48 / 15 / 1 | 66 / 0 / 0 / 0 |
| 10 mm | 100 / 100 / 91 / 38 | 100 / 94 / 46 / 29 | 72 / 0 / 0 / 0 |

**What do the grams buy?** One flat drill, 90 turns, past 2 cm in x of 100 grounds (first / second sum), if nothing slides:

| Push | 26 g, now | 47 g, leg | 66 g, rope 1 N | **87 g, both** | 137 g, rope 2 N |
|---|---|---|---|---|---|
| Settled soil | 4 / 29 | 9 / 36 | 16 / 41 | **23 / 48** | 34 / 62 |
| Dug bed | 16 / 45 | 31 / 69 | 40 / 82 | **54 / 88** | 71 / 96 |
| Firm lawn | 5 / 18 | 9 / 21 | 13 / 23 | **20 / 25** | 30 / 33 |

**The test follows the dart as it can be built today: 50 g, flat** (leg out, rope loose, `tricks/how_many_grams.py`). 40 turns by hand, past 2 cm in x of 100 gardens, first / second sum:

| | 50 g, leg | 70 g, rope 1 N | 90 g, both |
|---|---|---|---|
| Settled soil, all gardens | 5 / 29 | 8 / 36 | 16 / 43 |
| Settled soil, only gardens with a yes at 150 g | **17 / 47** | 26 / 58 | 55 / 69 |
| Dug bed, only with a yes at 150 g | **40 / 73** | 55 / 85 | 71 / 92 |
| Lawn, only with a yes at 150 g | **18 / 71** | 31 / 76 | 49 / 78 |

So it helps a lot in a dug bed. In settled soil and lawn it stays more no than yes.

**Check it on a table first, 15 minutes, no soil, no motor:** [TABLE_CHECK](TABLE_CHECK.md), with the plastic dart. We expect 95 g on the scale with the leg back and 180 g with the leg out.

## The order of moves, for the dart's program (nothing is changed yet, all CALCULATED)

1. Lands, turns over, leg back: as now. **Rope: see below.** Arms down with the drills turning, as now.
2. Arms on their stops: drills off, **leg out** over the nose, about 4 s without load, until it stands (165 mA) or 20 s. It lifts the nose about 9 mm and carries 0.08 of 0.21 N m. Then drills on again, at most 90 s.
3. Note the tilt now. It should be about 21 degrees (26 without the leg).
4. **Rope 1 N from the start.** 2 N only when the tail has sunk **3 degrees** (2 cm in). At 1 cm it is only 1.3 degrees: too little to trust.
5. **Never 3 N at 2 cm:** 2.2 N already tips the dart back there, 2.3 at 3 cm, 2.6 at 4, 3.1 at 5. So 2 N is the most until the tilt is under 7 degrees.
6. **Does it slide?** Not by shaking (the drills shake it all the time) and not by heading (it slides straight). The sign is: 4 cm of rope came in, and the tail sank less than 2 degrees. When it drills well, 4 cm of rope mean about 8 degrees. The dart reports the tilt, the rover knows the rope.
7. It slides: stop the winch, drills go on for 20 s with the leg only. Still nothing: drills off, one new try 10 cm nearer, at most three tries.
8. Turned by more than 10 degrees to one side: only one drill holds. Stop the rope (GUESSED).
9. **Leg back when the tail has sunk 5 degrees** since step 3 (on level ground from 21 to 16, 3 cm in): from there the nose touches the ground again and the leg hangs in the air. Drills off for these 4 s, then on. The leg must be back before "tail is down" can count.
10. Nose up by more than 35 degrees: rope loose at once, drills go on. It sits on its tail.

**Can the winch hold 1 N? Not by feeling.** 1 N changes its current by 0.06 A, and that current jumps by 0.2 to 0.3 A by itself. One step winds in 10 mm, and a tight rope 5 m long needs under 1 mm to go from 0.5 to 1 N. So each step pulls until the dart slides, at 1.0 to 1.7 N. The rope's own weight gives only about 0.1 N (GUESSED 0.6 g for each metre). **As it is built today: rope loose, leg only, 47 g.**

**What would give 1 N (an idea, GUESSED):** a household rubber band beside the last bit of rope at the dart, so that 20 cm of rope lie in a loop and the band is stretched instead. Right band: 100 g make it about 10 cm longer. Then one step of the winch is 0.1 N. A strong pull stretches the loop straight, and the rope carries it. To start: wind in until the dart just moves, then stop. The band keeps a bit less than the pull that slides it. To try: does the loop tangle in the throw?
