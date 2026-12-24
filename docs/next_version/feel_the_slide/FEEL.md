# Can the dart feel that it slides?

24 December 2026. **All of it is calculated. No dart was pulled, no sensor was shaken.** The question comes from [the page of what the machine cannot do yet](../../learn/NOT_YET.md): dragged at 20 N, the person hears it after 153 seconds. It should be 3.3 seconds, the time for 5 cm.

**Short answer: only when the slide also turns or tips the dart. A dart that slides flat feels nothing, and no rule can change that with these sensors.** So the page stays as it is. For the slides that do turn or tip it there is a better rule than today's, as a proposal with a switch that is off.

## What was played

1500 good pulls of a minute each, and 1500 slides of each kind, through the dart's real program. Every guess is a wide range, drawn anew for each pull. "In time" means before the dart has slid 5 cm.

| Dart program | False alarms in 100 good pulls | Slides flat and evenly | In jerks | Nose comes up | Turns to one side |
|---|---|---|---|---|---|
| **Today,** rope trembles from the start | 46 | 0 of 100 in time | 1 | 54 | 0 |
| **Today,** rope still in the first 1.5 s | 2 | 0 | 2 | 87 | 0 |
| **Proposal,** in both cases | under 1 | 0 | 0 | 83, middle 1.8 s | 85, middle 1.6 s |

The rover's program asks the dart a few times a second, so the person hears it up to about half a second later.

- **Which slide is the likely one?** By the project's own sum of the forces the nose comes up first in every soil that was tried ([SOIL_CHECK](../../../kedge/soil/SOIL_CHECK.md), 3.1). At 5 degrees the dart still holds about nine tenths in garden soil (37 of 40 N, same sum). So 4.5 degrees comes early enough there. In dry sand about eight tenths are left.
- **How often a dart turns to one side, nobody knows.** The 85 are of slides in which it turns by 3 to 20 degrees.

## Why a flat slide cannot be felt

- **Even speed feels like standing still.** The sensor feels pushes and turns. A dart that slides evenly at 1.5 cm a second is not pushed. Only the first moment is a push, and it drowns in the jerks of the rope: line at 346 mm a second against the 15 mm a second we look for.
- **Jerks (stick and slip) do not help either.** Rods dragged through glass beads jerk with roughly 8 to 20 % of the force ([measured by others](https://arxiv.org/abs/cond-mat/0102523), read off their figures 3, 10 and 15 by us). We played 5 to 25 %. But they were dragged at about 1 mm a second or slower. Ours is ten times faster and on a stiff rope, so the jerks run together. And a trembling rope shakes a good dart just as hard.
- **Today's rule "0.15 g off" is nearly blind along the ground:** a push of 0.5 g forward makes the total only 0.12 g bigger.

## The trick with the drills: no

Turn the drills forward for a moment, and see how much current they need ([trick.txt](trick.txt)). It does not work, for three reasons:

1. **The rope presses the drills into the soil with the same force, holding or sliding.** So the rubbing is the same. In dry sand the current is 235 mA holding and 230 mA sliding.
2. **The first turn loosens the soil round the thread just as a slide does.** After that 1 of 100 slides is caught.
3. **It harms the anchor.** A quarter turn is over before the program looks at the current. The shortest useful turn is half a turn. Every 3 seconds, that is 10 turns in one pull, in a hole 4 threads deep.

## The proposal

Today the tilt comes from the direction of the push. A trembling rope spoils it, most of all in the short moment when the program takes its reference: then every later tilt is measured from a wrong start. The chip also reports a direction that contains its gyroscope. The program already reads it, for the flight log.

- **New rule:** "moving" when that direction has tilted by more than 4.5 degrees or turned by more than 5 degrees since the anchoring, for 0.2 seconds. If the report dies, the old rule counts.
- **Patch:** [feel_turn.patch](feel_turn.patch), for dart program 5.0. Switch `KEDGE_FEEL_TURN`, **0 as delivered**. All 456 old checks pass with 0 and with 1. They do not try the new rule itself: in them the chip's direction never moves, so the old rule steps in. The new rule is tried by the pulls above.
- **It is not in the dart's program.** Whoever keeps that program decides.

**Before anybody switches it on: ten minutes with the bare board.** If the chip's direction wanders twice as much as assumed here, the rule gives 31 false alarms in 100. So measure it:

1. Lay the board on the table, note roll and pitch and the direction for 3 minutes.
2. Put it on something that trembles (a running washing machine, a phone that buzzes) for 3 minutes.
3. More than 1.5 degrees of wandering in either: leave the switch off.

## What was assumed

| What | Value | How we know it |
|---|---|---|
| Steps of the push sensor | 12 bit over 8 g each way, 4 thousandths of a g | [data sheet of the sister chip BNO080](https://cdn.sparkfun.com/assets/b/e/e/7/4/BNO080.pdf), pages 6 and 48. The sheet of our BNO085 was not read |
| Its noise | 150 millionths of a g per root hertz | guessed. The sheet gives none, only 0.3 m/s2 of error in motion |
| Direction | error 1.5 degrees still, 2.5 in motion, heading drifts 0.5 degrees a minute | same sheet, page 48 |
| How much of that comes as slow wandering | up to 1 degree (one sigma) | **guessed, and the result hangs on it** |
| Trembling of the rope | 0.1 to 3 N, 2 to 40 times a second, and a jerk up to 1 g when it gets tight | guessed |
| A good dart gives way | about 1 mm, 0.3 to 5 | guessed |
| Nose comes up | the drills climb by 5 to 80 % of the way they slide | guessed. 1 mm is 0.57 degrees: drawing |
| Speed of the slide | 1.5 cm a second | [simulated winch](../../../systest/results/KNOWN_GAPS.md) |

Run it again: `python3 feel.py` (each signal alone, [feel.txt](feel.txt)), `python3 real_program.py` ([real_program.txt](real_program.txt)), `python3 trick.py`, test: `test_feel.py`. Needs numpy, scipy, g++ and patch.

**Not looked at:** the dart's camera. It sees the ground, and a flat slide would show in its picture. That may be the way for the flat slide, but nothing of it was calculated.
