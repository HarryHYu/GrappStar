# The webcam on the rover: how to mount it, when to believe it

**DRAFT, 24 December: some runs are still going. Do not print yet.**

The program can say **DIGGING IN** before it says **STUCK**. This page comes from made-up videos, 14 kinds, 12 minutes of driving and 24 times digging in for each. **Nobody has tried it on a real rover that got stuck.** So first believe your eyes, then the screen.

## Mount it

1. **About 40 cm above the ground, looking forward and 10 degrees down.** A third of the picture may be sky. Do not put it low and steep: at 25 cm and 30 degrees the ground runs through the picture too fast, and the program was blind half of the time.
2. **On something stiff.** Push the camera with a finger: it must not swing. A soft arm that shakes makes false warnings.
3. **Measure height and angle and type them in.** 10 degrees wrong changes the speed on the screen a lot (it shows 0.7 or 1.6 times the real one). The warning still works then, because it only compares now with just before.
4. A wheel in a corner of the picture, or your rover's own shadow, did no harm. A few minutes of sun in the lens neither, as long as you can still see the ground.
5. **Plug the webcam straight into the Jetson,** no long cable, no other camera program open. Missing pictures cost it warnings.

## Before every drive, two minutes

- Drive on firm ground for 20 seconds: the screen says **MOVING** all the time.
- Hold the rover from behind with a glove, wheels just turning, 3 seconds: the screen says **DIGGING IN** or **STUCK**. It does not? Then do not trust it today.

## When to believe the warning

| You see | Do |
|---|---|
| **DIGGING IN**, on sand or bare soil | believe it. **Stop the wheels at once.** Then look, then drive back the way you came |
| **DIGGING IN** on long grass, wind blows, you drive slowly | look at a wheel. In the videos about two false warnings a minute. The grass moves, not the rover |
| It says nothing | that proves nothing. If a rover digs in within 2 seconds, the warning comes too late: always |
| **CANNOT TELL** | stop. Clean the lens, more light, wait |
| **STUCK** | stop. More turning only digs deeper |

## The rule that matters more than the program

Drive slowly on sand, and **stop the wheels as soon as the rover slows down.** How many turns are too many, nobody knows for our rover: by sums anything from a tenth of a turn to several. So do not count, stop.
