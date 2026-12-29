# The leg out in front before the drills: the exact change for the dart's program

24 December 2026. For the owner of the dart's program (4.9). **Nothing is coded here.** All numbers CALCULATED (`tricks/leg_cases.py`, `more_push.py`), the free and blocked motor currents measured on the bench. Why: 26 g on each drill as the program runs today, **47 g with the leg out**, rope loose.

**A switch, off at first:** `legFront`. Turn it on when the table check ([TABLE_CHECK](TABLE_CHECK.md)) says that the leg helps.

## The new order

| Step | What | Ends when | Limit |
|---|---|---|---|
| `D_DEPLOY` | as now: arms down, drills turning. The rule "arms never go down with the leg out" stays | arms on their stops | as now |
| **`D_LEG_OUT`** (new) | drills off, wait 0.5 s, keep the direction of gravity as **g1**. Leg motor out, alone, full power | leg stands at its far stop: over 165 mA for 0.3 s, as other stalls (scaled by voltage) | 8 s |
| **`D_LEG_SET`** (new) | all off, wait 0.5 s, keep the direction of gravity as **g2** | reading there, or 2 s | 2 s |
| `D_AFTER` | drills on. **At most 90 s with the leg, not 25** | leg goes back (next line), or drills stall, or time | 90 s |
| **`D_LEG_BACK`** (new) | drills off, leg in, alone, to its fold stop | stall = folded, as `RT_LEG_BACK` | 15 s, as now |
| `D_AFTER` again | drills on for what is left of the 90 s, at least 5 s. "Tail is down" counts only from here | as now, then the ground verdict of 4.9 | rest |

- **When back:** gravity has turned by **5 degrees since g2** for 0.5 s (`turnedDeg`, not the tilt number: on a slope the tilt can grow while the tail sinks). On level ground that is a tilt from 21 to 16, about 3 cm in. From there the nose stands on the ground again and the leg hangs in the air. Time is up without the 5 degrees: drills off, leg back all the same, then the verdict. It must not say "in".
- **`deployTilt0` stays** the tilt from before the arms. Do not take a new one with the leg out.
- **Do not make it when** the arms are not surely on their stops, the drills stalled on the way (stone), the leg's position is unknown and it cannot be folded first, or the battery is critical. Then everything as in 4.9.

## What the numbers should look like

| | Free swing | Leg lifts the nose | At its far stop |
|---|---|---|---|
| Leg motor | 30 mA | **about 90 mA** (0.08 of 0.21 N m) | about 180 mA |
| Time at 8.0 / 7.2 V | 3.8 / 4.2 s | the last bit, under 1 s more (GUESSED) | |

It touches only at the very end of its swing and lifts the nose by 9 mm. The tilt falls from 26 to 21 degrees.

## If the leg does not find good ground

How far gravity turned between g1 and g2 says it. Level ground: 5 degrees.

| Under the end of the leg | Turned | Push on each drill | What to do |
|---|---|---|---|
| Hole, 3 cm deep | 0 | 22 g | nothing gained, nothing lost. **Under 2 degrees: leg back at once, go on as in 4.9 (25 s), say "leg found no ground"** |
| Hole, 2 cm | 0 | 38 g | the same: the program cannot see the difference |
| Hole, 1 cm | 2 | 42 g | go on |
| Level | 5 | 45 g | go on |
| Stone, 2 cm | 10 | 53 g | go on, it even helps |
| Stone, 4 cm | 15 | 61 g | go on. **Over 18 degrees, or nose up: leg back at once,** it is tipping the dart |

- **Stops early** (stall before 60 % of the way): something blocks the swing. Leg back, go on as in 4.9, warning. No fault.
- **Slope along the dart:** no change in the leg's reach, it stands on the same slope. The turned angle is the same, that is why it is used. The push changes with the slope: not worked out.
- **Slope across, or the end of the leg on one side of a stone:** the dart may roll. Roll changed by more than 10 degrees: leg back (GUESSED).
- **Leg jams on the way back:** warning, not a fault. The drills finish. Once the dart is flat, the leg is about 3 cm above level ground. The verdict should then be "not sure".
- **Release:** drills out and arms up, then the leg to its fold stop, as now. **Stop or abort with the leg out:** the next start already folds it first.
- **Time:** the new steps cost about 9 s. The limit of 240 s for the whole anchor holds, except after long milling: 90 s of arms, 9 s and 90 s of drills are 189 s, plus the righting. If less than 100 s are left, skip the leg.
- **Heat:** 90 s of drills, then 60 s of rest before another try.

## Tests to write (on the PC)

1. Level: order of motors, never leg and drills at once, leg back at 5 degrees, "in" only with the leg folded.
2. Slopes of 10 and 20 degrees, nose up and nose down: leg back at the same depth.
3. Hole (turned 0), stone of 4 cm (15), too high (over 18).
4. Leg blocked half way, leg motor's wire open, no reading of the tilt after the swing. Without a tilt: no leg.
5. Tail never sinks: ends after 90 s, leg folded, not "in".
6. Leg jams on the way back. 7. Stop, disarm and battery critical in each new step. 8. Switch off: every old test as before.

## What it buys

Whole dart, rope loose, drills 90 s: past 2 cm / all the way in, of 100 grounds, first and second sum.

| Ground | 4.9 today, 25 s | Leg out, 90 s |
|---|---|---|
| Settled, moist garden soil | 2 and 8 / 0 and 1 | **9 and 21 / 0 and 1** |
| Dug bed | 6 and 36 / 4 and 6 | 31 and 71 / 17 and 6 |
| Damp sand | 100 and 59 / 64 and 22 | 100 and 86 / 63 and 22 |
| Lawn | 1 and 2 / 0 | 8 and 4 / 0 |

**So it helps the first 2 cm, not the rest.** The whole black dart will most likely stay on top. In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested. (The third sum: [SECOND_CHANCE](second_chance/SECOND_CHANCE.md).)
