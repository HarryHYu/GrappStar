# Count the wheel turns without buying anything

**Why:** the best sign of digging in is "the wheels turn and I don't move". On real drives of a big robot, "half of the way lost and current 1.3 times the usual" came in time in 12 of 18 cases (`REAL_SLIP.md`). For that the rover must know how fast its wheels turn. 24 December 2026. **Everything here is calculated, nothing was tried.**

## How exact must it be? Not at all exact

Tried on the same 45 km of real drives, with the wheel speed made worse on purpose:

| Wheel speed is | In time | False alarms in 10 minutes |
|---|---|---|
| right | 12 of 18 | 1.0 |
| 20 % too high or too low | 11 of 18 | 1.3 |
| 0.4 s late | 13 of 18 | 1.1 |
| 0.8 s late | 13 of 18 | **2.8** |
| jumping by 20 % | 12 of 18 | 1.8 |

**So 20 % wrong and 0.4 s late is good enough.** (Differences of 1 are chance.)

## Four ways

| | Way | Sum | Verdict |
|---|---|---|---|
| 1 | **Calculate it from volts and current** | A motor turns as fast as the volts that are left after its own resistance. Ours: 8.0 V, 0.35 A when it stands (measured), so 23 ohm. Free, at 33 mA: 7.2 V are left. At 100 mA: 5.7 V, so 79 % of the free speed. If the 23 ohm are 20 % wrong, that makes 6 % at 100 mA | **First choice.** No new part: the board of evening D has both numbers. And you get the current for free. Wrong when the motor is hot or the driver cuts the power into pieces and nobody counts that in |
| 2 | **A switch: foil and a bare wire on the wheel** | 10 cm wheel at 0.2 m/s: 0.64 turns a second. Two contacts a turn (as in evening D) come every 0.8 s: too slow. **Eight strips of foil: every 0.2 s, good. At 0.1 m/s every 0.4 s: just enough** | **Second choice.** Real turns, not calculated ones. Sand and rust are its enemies. The program of evening D ignores contacts closer than 0.25 s; that must become about 0.05 s |
| 3 | **The webcam sees dots on a wheel** | At 0.2 m/s and 30 pictures a second the wheel turns 8 degrees from picture to picture. That is easy to follow: over 0.3 s about 5 % wrong | Good for tests. On the rover the wheel must stand in a corner of the picture, sand covers the dots, and in the dark it is blind just when the other eye is blind too |
| 4 | **The ripple of the motor current** | The little motor inside turns about 10 000 to 20 000 times a minute (guessed), 6 ripples a turn: 1000 to 2000 a second, each perhaps 3 mA high. Our current sensor gives at most 1900 fine readings a second, or faster ones in steps of 0.8 mA | **Last.** Possible on paper, but only with full power without pulses, and a lot of program |

**Magnets** need a sensor that feels them. The one we have sits in the launcher.

## Ten minutes each, on the table

Everything with the motor and board of evening D (`firmware/set_before/EVENING_D.pdf`), finished and tried. **An adult is there. Battery out before a hand goes to the motor.** Glasses on.

**Test 1, volts and current.** The motor clamped at the edge of the table, as on page 2 of evening D. Hold "right". Film the window or use a stopwatch: 5 turns, write the mA. Then with the bottle, 500 g with its water: again. Feet and hands away.

| | Our guess: mA, seconds for 5 turns | You |
|---|---|---|
| free | 33 mA, 4.5 s | |
| lifts 500 g | about 125 mA, 6.4 s | |

Your sum: (8 - mA x 0.023) for both, divide one by the other. **Good:** the seconds change by the same factor, within 20 %. **Bad:** then way 2.

**Test 2, the switch.** The cork of evening D already is one, with 2 contacts a turn. Let it run 50 turns, count with your eyes and compare with the window. Then sprinkle a pinch of dry sand on the wires, 50 turns again. **Good:** 1 turn wrong at most, both times. **Bad with sand:** it needs a cover. Good: 8 strips of foil on a wheel next.

**Test 3, the dots.** One paper from `DIG_IN_DOTS.pdf` taped flat over the bottle cap (string off), webcam or phone in front, lamp on. Film 20 turns, count aloud.

```bash
python3 ~/GrappStar/jetson_smart/start.py digin --count --film turns.mp4
```

**Good:** 19.5 to 20.5. Again with a finger before the red dot now and then.

**Test 4, the ripple.** No wires: hold a phone to the motor and record its sound, free and while it lifts the 500 g. **Is there one clear tone, and does it get lower by about 3 in 10?** Then the ripple is worth a second look. Only noise: drop it.

## What is not known

**The rover's own motors, and what drives them.** All sums here are for the small motor of evening D. Way 1 needs one measurement at each rover motor: the current while its wheel is blocked for one second. An adult does that, with a block of wood, not with a hand. Way 2 works with every motor. The warning program uses none of the four yet.
