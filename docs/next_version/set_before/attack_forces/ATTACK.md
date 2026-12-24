# Attack on the machine that sets the screw before the crossing: the forces

24 December 2026. The machine: [MACHINE.md](../machine/MACHINE.md). **Everything here is calculated or guessed. Nothing was built or tried.**

> **This page attacks the first drawing (commit 9d52987f), with the long spindle.** The machine's team is replacing it with a lower one: the screw runs through a small nut, the line sits on a loose ring. I have not seen the new drawing. **Still open for it:** rows 1, 2, 3b, 3c and 6, and the first test in section 7. **Only for the old one:** rows 3a, 4 and 5. A nut on the screw eats turning force too, that must be calculated again.

| | Question | Verdict | The number |
|---|---|---|---|
| 1 | Push against lifting of the rear wheels | **weak** (fine for 5 kg) | Lifts at 10 / 15 / 24 N for 2 / 3 / 5 kg on the level. Nose 15 degrees **down**: 8 / 12 / 20. **Their sum has a wrong sign downhill** |
| 2a | Getting in: dug bed, loose sand | **fine** | 3 kg gets all the way in 88 to 100 of 100 (I), 83 (their model, dug bed). But in dry sand it holds almost nothing (theirs) |
| 2b | Getting in: settled garden soil | **weak** | 0 of 100 (I), 40 (their model), 12 (their model with twice the turning force) |
| 2c | Getting in: lawn, dry hard ground | **dead** as set today | Lawn: 0 (I), 15 (their model). With 0.25 N m their model gives 42 for 3 kg |
| 3a | Coarse spindle in its printed nut | **weak** | Eats 0.064 of 0.13 N m at 10 N push, 0.092 with dust. They have 0.046, for a thinner thread than they drew |
| 3b | Drum and two rollers | **fine** | 15 N at the start, 11 N at 9 mm. Agrees with theirs (16 and about 11) |
| 3c | Motor heat | **fine** if the current is cut | About 0.2 degrees a second at work, 13 s for one way. Stalled at 12 V: 1 degree a second or more. **But 0.25 A is not 0.13 N m** |
| 4a | Slot lets go, straight and clean | **fine** | 6 N against 8 N push of a 3 kg rover on sand |
| 4b | Slot with sand, or the screw leans 5 degrees | **dead** as drawn | Sand: 16 N. Leaning: play allows 2.6 degrees across. Then roughly 25 N in soft soil and more in firm |
| 4c | Screw turns with the spindle on the way out | **dead** if nobody notices | Then it comes back up with the spindle. Nothing holds it except friction in the soil |
| 5 | Line round the neck | **weak** | A tight, free loop slips. A caught loop winds up 35 cm of line and twists it 14 times. From 40 mm of the way on, a tight line rubs on the turning spindle |
| 6 | Line goes loose while winding with turning wheels | **fine** up to 40 mm/s of wheel speed, **weak** above | The drum takes in 41 mm/s loaded and 59 nearly free at the start |

**Would I build it? Not yet, not as a whole.** First two small things that can kill it in one afternoon: the hand key with the screw in the own garden (section 7), and the slot with sand in it, the screw leaning. The part that winds back is sound and works with a screw set by hand.

## How this was done, and what is independent

- My sums are `src/own.py`. They were committed (b6609f05) **before** I opened `MACHINE.md`, `sums.py`, `holds.py`, `check.py` or their results. I knew the drawing program, two pictures and the motor's numbers. **One slip:** a list of function names showed me one line of `holds.py`, the formula of the feed thread. It is the common formula for screws, and I used other sizes.
- Then I ran **their** model with single inputs changed: `src/theirs_changed.py`. It uses two of their three ways of counting. That is why its "40" is not their "47".
- Soil classes in my sum are guesses. **Friction of printed PLA on PLA with dust: I found no good measured number for this case**, so 0.2 to 0.45 is a guess.

## 1. Lifting the rear wheels

Push in N at which the rear wheels leave the ground. Spindle 6 cm behind the rear axle, machine 0.33 kg. First number: middle of mass halfway between the axles. In brackets: 60 % and 40 % of the way to the front.

| | Nose down 15 | Nose down 10 | Level | Nose up 10 | Nose up 15 |
|---|---|---|---|---|---|
| 2 kg, axles 17 cm | 8 (6 to 10) | 9 (7 to 11) | 10 (9 to 12) | 12 (10 to 14) | 12 (10 to 14) |
| 3 kg, axles 25 cm | 12 (10 to 15) | 13 (11 to 16) | 15 (12 to 18) | 16 (13 to 19) | 17 (14 to 20) |
| 5 kg, axles 30 cm | 20 (15 to 24) | 21 (17 to 26) | 24 (19 to 28) | 25 (20 to 30) | 26 (21 to 31) |

- **On the level we agree:** they have 9 / 14 / 22 N.
- **Downhill they are wrong.** `holds.py`, function `lift`: for a slope below 0 the extra "* -1" turns the sign round. It says that nose down is *better* than level (2 kg: 10.4 N at 15 degrees). Put right, their own sum gives **7.5 N in place of 10.4**, 11.3 in place of 14.8 and 19.2 in place of 23.8. MACHINE.md uses only the level, so its tables do not change.
- **Size of real rovers:** a [2 kg chassis is 252 mm long with 80 mm wheels](https://www.waveshare.com/product/ugv02.htm), a [2.7 kg one 420 mm with six wheels](https://www.pololu.com/product/1562). **No maker I found states the middle of mass.** So "the real middle of mass" is still open: weigh the own rover on two kitchen scales, front and rear.
- Lifting does not break anything. But the machine then does not know how deep the screw is: turns counted are no longer depth.

## 2. Getting in

Push from outside and turning force at the screw to reach 10 cm, long point, my sum. Middle value, in brackets 10 to 90 of 100 draws.

| Soil (guessed hardness at 10 cm) | Push, N | Turning force, N m |
|---|---|---|
| Loose dry sand (0.1 to 0.4 MPa) | 5 (3 to 8) | 0.02 |
| Dug garden bed (0.1 to 0.5) | 3 (0 to 9) | 0.05 (0.03 to 0.08) |
| Settled moist garden soil (0.4 to 1.5) | 15 (2 to 36) | **0.26 (0.18 to 0.36)** |
| Firm lawn (0.8 to 2.5) | 26 (6 to 62) | **0.54 (0.37 to 0.74)** |
| Dry hard ground (2 to 6) | 66 (18 to 143) | 1.1 (0.8 to 1.6) |

**Here we differ most, and it decides the machine.** Their model turns the screw against the strength of *stirred* soil round the thread. Mine rubs the full side pressure of the soil on the core and on both faces of the thread, and rubs the point. **Mine is probably too high, because soil that has been stirred is softer. Theirs may be too low, because they leave the point and the core's pressure out of the turning force.** Nobody here has measured it.

Their "53 of 100" is a 2 kg rover in settled soil that lifts itself first. What moves their result, long point, all the way in of 100:

| Their model, changed | 2 kg settled | 3 kg settled | 3 kg dug bed | 3 kg lawn |
|---|---|---|---|---|
| As they have it | 28 | 40 | 83 | 15 |
| All of the lifting force, not two thirds | 40 | 51 | 93 | 16 |
| Push needed 1.5 times as high (more friction on core and point) | **12** | **25** | 63 | 7 |
| Push needed 0.6 times | 56 | 62 | 96 | 25 |
| Turning force of the soil twice as high | **9** | **12** | 68 | 1 |
| Thread as drawn, dust in the nut | 28 | 37 | 82 | 15 |
| Motor allowed 0.25 N m | 38 | 55 | 83 | 42 |

**So:** more push does little, a stronger limit for the motor helps more, and the turning force of the real soil matters most.

**Added after the check of the hold** ([hold_checked](https://github.com/HarryHYu/GrappStar/tree/helper/attack-dart/docs/next_version/set_before/hold_checked)): seven Danish fields had a stickiness of 9.7 to 16.8 kPa. The model for the depth already draws such soils (middle 11 kPa). Only with soils inside that band, 3 kg gets all the way in 40 of 100, the same as before. Above 17 kPa it is 10 of 100 at 0.13 N m and 58 at 0.25: there the motor stops first, not the rover ([sticky.txt](src/sticky.txt)). **By that check (as mended in 0f54c6e7) a screw that the motor gets all the way in holds about 75 N (39 to 131), mostly more than the 49 N the plastic allows. So the depth decides, and the depth hangs on the turning force.**

## 3. The motor

**Feed thread.** `holds.py` uses radius 9 mm and flanks of 30 degrees. `parts.py` draws radius 10.2 to 12.7, so 11.45 in the middle, and flanks of 45 degrees.

| N m eaten at a push of | 5 N | 10 N | 15 N | 20 N |
|---|---|---|---|---|
| Friction 0.2 | 0.023 | 0.047 | 0.070 | 0.093 |
| Friction 0.3 | 0.032 | **0.064** (theirs 0.046) | 0.097 | 0.129 |
| Friction 0.45, dust | 0.046 | 0.092 | 0.138 | 0.184 |

Only 14 to 27 % of the work reaches the push. In their model this changes little (3 kg settled: 40 to 37), because the push is seldom at its limit when the motor stops. In my harder soil it does.

**Winding.** Two rollers and the drum's bearing leave 15 N at the start, 11 N at 9 mm and 8 N at 12 mm radius. We agree. The drum is full at 5 m: 12.6 mm of line against a flange of 12.2. They say 4 m, that is right.

**Heat.** At 0.13 N m about 0.9 W is lost. With 10 g of metal: about 3 degrees for one way in, some 17 degrees for a winding of 80 s, no cooling counted. **Stalled it gets dangerous after about a minute.**

**The cut at 0.25 A is not 0.13 N m.** The stall of 0.35 A a motor was measured at the bench, about 8 V. If that is 0.26 N m, then 0.13 N m is about **0.19 A**, and 0.25 A is 0.18 N m. If it is 0.36 N m: 0.15 A and 0.25 N m. That is not bad for getting in, but the sums and the machine do not speak of the same limit.

## 4. Letting go

Side force to slide the head 14 mm out, friction 0.4:

| | Slot straight back | 30 degrees off | 45 off | 60 off |
|---|---|---|---|---|
| Screw still pressed with 8 N | 3 N | 5 | 8 | 21 |
| Same, motor still twists with 0.03 N m | 6 N | 10 | 15 | 42 |
| Same, motor twists with 0.13 N m | **17 N** | 26 | 41 | 112 |
| Line 2 and sand that needs 10 N | **16 N** | 25 | 39 | 107 |

A rover pushes about 5 / 8 / 13 N on loose ground (0.26 of its weight) and 10 / 15 / 25 N on firm ground.

- **Good idea of theirs:** pull gently and let the motor turn slowly, so the slot finds the direction itself. Counting turns alone would fail: 1 % of 14 turns is 50 degrees.
- **But the window is short.** The slot looks back within 45 degrees for 0.23 s at 64 turns a minute. The rover would have to come 14 mm in that time, 60 mm/s from standing. **At 10 turns a minute it is 1.5 s and 9 mm/s.** And the motor must be free of twist: 17 N against 6.
- **If the motor turns on while the head is half out,** the slot closes on it and levers the screw.
- **Leaning screw:** the play allows 4.6 degrees along the way out and only **2.6 degrees across**. At 5 degrees the edges bite until soil or rover gives. My estimate of 25 N in a dug bed and more in firm soil is rough and an upper end. A rover that stands on a bump after the screwing is enough for 5 degrees.
- **Sand:** the play is 0.25 mm at the neck. That is the size of a grain. One grain can wedge it.
- **On the way out:** the motor turns left, and left is also the way out for the ground screw. If the head is still in the slot, **the screw comes up with the spindle.** The rover then crosses with its anchor in its hand.

## 5. The line at the neck

- A tight line on a free round loop stands 1.5 mm beside the middle and slips. It does not wind.
- A loose loop is dragged along until the line is tight. With a knot or sand it can catch: then 14 turns take **35 cm** and twist the line 14 times.
- **The line has no free way out.** The neck is 3.45 mm thick, the spindle right above it 10.2 mm. The lower the spindle, the steeper the line. From about 40 mm of the 110 mm on, a tight line touches the lower edge of the turning spindle. That edge drags it round.

## 6. Winding with turning wheels

- Start: 41 mm/s with load, 59 mm/s nearly free. Later more, up to 80, because the drum gets thicker.
- **If the wheels are a little faster, it corrects itself:** the load is gone, the motor speeds up and takes the line in. Only above about 59 mm/s does loose line stay.
- At the same speed as the *full* drum the line is loose at the *start*. **So set the wheels by the empty drum: 30 to 40 mm/s.** That is also the slow speed that digs least ([own wheels](../../who_gets_stuck/own_wheels/OWN_WHEELS.md)).
- 10 % too fast for 10 s makes 6 cm of loose line, about one turn. One turn can jump over the flange when the drum is nearly full.

## 7. What to repair, in this order

1. **Measure the turning force before anything else.** Hand key, screw, own garden: pull at **one end of the key** with the luggage scale, square to it, while the other hand only steadies the middle. **0.13 N m is about 350 g there, 0.25 N m about 670 g.** Over 700 g before 8 cm: the machine is dead in that soil. This costs one print of half an hour.
2. **Slot:** play 0.6 to 0.8 mm in place of 0.25, a mouth that widens outward, a rounded top of the T so that it can lean 6 to 8 degrees any way, a hole at the closed end where sand falls out. Check the neck again, it gets thinner or the slot weaker.
3. **Let go:** at 10 turns a minute or less, then motor off and free of twist. **Before lifting, the rover must drive 5 cm forward.** Then a check: line tugged, or the camera sees the head in the ground.
4. **Line:** a loose ring or eye on the neck that reaches out past the spindle, about 13 mm from the middle. The kit already has such an eye.
5. **Numbers:** the sign in `lift`, the thread's radius and flank in `holds.py`, one limit for the motor in both current and N m.
6. **Drum:** flange at 14 mm or a stop at 4 m, and the wheels at 30 to 40 mm/s.
7. **Not on a slope with the nose down,** not with 2 kg.

## 8. How sure

- The sign error and the thread's size: 98 %, both can be read in the files.
- The slot as drawn jams in real garden soil in at least one of five tries: 75 %.
- The turning force in settled soil is over 0.13 N m: 60 %.
- The line rubs on the spindle: 80 %. That it winds itself up because of it: 35 %.
- A 3 kg rover sets the screw to 10 cm in a dug bed: 70 %.

Numbers: [own.txt](src/own.txt), [theirs_changed.txt](src/theirs_changed.txt), [after.txt](src/after.txt).
