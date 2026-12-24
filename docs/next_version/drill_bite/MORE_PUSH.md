# What would give the drills more push in the first 2 cm?

24 December 2026. **All CALCULATED, nothing tried.** Push = along each drill, average over the first 2 cm, dart of 255 g, arms on their stops, no new motor and no bought part. Sums: `tricks/more_push.py`, results in `more_push.txt`.

**Answer: fold the leg out in front of the nose and pull 1 N on the rope. That gives about 87 g instead of 26 g, and only programs change.** More than about 1 N of rope helps only after the points are 1 cm in; before that the dart slides.

![All ways side by side, and the best one](img/more_push.png)

| Way | Gained, g | Who changes | Holding force later | Catch |
|---|---|---|---|---|
| Rope 5 N | +241 | rover | less, if it slides (GUESSED) | slides, then lifts the nose |
| Rope 3 N | +157 | rover | the same | the same |
| Leg out + rope 2 N | +116 | dart + rover | nothing, if it does not slide | only after 1 cm; 2.0 N tips it back |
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

So it helps a lot in a dug bed. In settled soil and lawn it stays more no than yes.

**Check it on a table first, 10 minutes, no soil:** arms down, both drill points on a kitchen scale, the nose on a book as high as the scale. Expected: about 112 g. Then the same with the leg out, its end on the book: about 188 g. If the second number is not clearly higher, forget the leg.

## Written down for the people who make the programs (nothing is changed yet)

1. **Dart program: leg out.** Arms to their stops first, as now. Then the leg swings out (178 degrees). The leg motor carries about 0.08 N m. When the tail has sunk 5 degrees, fold the leg back. The rule "arms never go down with the leg out" can stay. To check: leg motor and drills on at once, and that "tail is down" does not come too early.
2. **Dart program: sitting on the tail.** Nose up more than 35 degrees: tell the rover to let the rope go slack.
3. **Rover program: a steady 1 N, 2 N only after 1 cm.** Today's gentle wind-in goes in pulses, takes 3 N as "tight" and ends at 6 N. By these sums that slides or tips the dart. The rover cannot feel 1 N, so it needs a soft, springy piece in the rope (an idea, GUESSED).
