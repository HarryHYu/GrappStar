# The rover's webcam: mount it, believe it or not

The program can say **DIGGING IN** before it says **STUCK**. This page comes from made-up videos: 14 conditions, for each 12 minutes of driving and 24 times digging in. **Nobody has tried it on a real rover that got stuck.** So believe your eyes first, then the screen.

## Mount it

**This is for the real rover. For the demo on the table: 20 cm up, 20 degrees down** (page JETSON_FIRST).

1. **About 40 cm above the ground, looking forward and 10 degrees down.** Some sky in the picture is fine. Do not put it low and steep: at 25 cm and 30 degrees the program was blind half of the time.
2. **On something stiff.** Push the camera with a finger: it must not swing. Half the vibration made all false warnings from shaking go away.
3. **Measure height and angle and type them in.** 10 degrees wrong, and the speed on the screen is 0.7 or 1.6 times the real one. The warning still works then.
4. A wheel in a corner, your rover's own shadow or some sun in the lens did no harm, as long as you can see the ground.
5. **Plug the webcam straight into the Jetson** and close other camera programs. Missing pictures may cost warnings.

## Before every drive, two minutes

- Drive 20 seconds on firm ground: the screen must say **MOVING** all the time.
- Let the rover push gently against a wall, wheels turning for 5 seconds at the lowest speed, hands away: the screen must say **DIGGING IN** or **STUCK**. It does not? Do not trust it today.

## When to believe the warning

| You see | Do |
|---|---|
| **DIGGING IN** on sand or bare soil | Believe it. **Stop the wheels at once.** Then look, then drive back the way you came |
| **DIGGING IN** on long grass in wind | Stop and look at a wheel. In the videos: about two false warnings a minute, and seven or eight at 0.1 m/s. The grass moves, not the rover. A light breeze did no harm |
| Nothing | Proves nothing. If a rover digs in within 1.5 seconds, the warning comes too late |
| **CANNOT TELL** | Stop. Clean the lens, more light, wait |
| **STUCK** | Stop. More turning only digs deeper |

## The rule that matters more than the program

**On sand drive slowly, and stop the wheels as soon as the rover slows down.** How many turns are too many for our rover, nobody knows: by the sums anything from a tenth of a turn to several. So do not count. Stop.
