# Film it: how fast does a small rover dig in?

*Do `DIG_IN.md` first: one wheel in a tin of salt, and the program reads the film by itself. This page is the bigger test on real sand, read by eye.*

One page, 30 minutes, no launcher and no dart. **Why:** by our sums a rover on sand has a quarter of a second to 2 seconds before it can't back out any more. Nobody has measured it for a rover like ours. Your film decides whether our warning comes in time.

**You need:** a toy car with a motor, or the printed cart. Dry sand, 10 cm deep, in a box or on a beach. Two phones or one phone and the webcam. A ruler, white tape, a lamp or the sun.

**Get ready**

1. A strip of white tape from the middle of a wheel to its rim. Now you can count turns.
2. Write down: weight, wheel diameter, wheel width, **smooth or with ribs**.
3. Smooth the sand and don't press it. Wet sand is another test.

**Side view (the important one)**

- Phone on something firm, 40 cm to the side, **as low as the wheel's middle**. Not in the hand.
- Ruler upright in the sand beside the way, zero at the sand, in the picture.
- Slow motion, 120 or 240 pictures a second. Lots of light.

**Forward view (what our program would see)**

- Second phone or the webcam on the car, 10 to 30 cm up, looking forward and a little down. Normal speed, held level. **The sand fills the lower half.**
- Start both, then clap once in front of both. The clap tells you later which moments belong together.

**Do it**

1. Drive over the sand for **at least 5 s**, so that the film shows how it normally rolls.
2. Hold it back with a thread, or let it climb a small heap, until it digs in. Let the wheels turn 3 s more. Off.
3. Lift it out by hand, smooth the sand. **Five times fast, five times at a quarter of the speed.** Keep sand out of the gears.

**Read it off the side view, picture by picture**

| Try | Speed (cm/s) | Seconds from the first slip to the stop | Turns in that time | How deep at the stop (mm) | How deep after 1 more turn | Comes out backwards by itself? |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |

"First slip": the wheel turns farther than the car comes. "Stop": the car stands, the wheel turns.

**Let the program watch your forward film**

```bash
python3 ~/GrappStar/jetson_smart/start.py demo --camera ~/film.mp4 --height 0.15
```

Put in how high your lens was, in metres. Write down when it says DIGGING IN, and when the car really stopped.

**What the numbers mean**

| From the first slip to the stop | Then |
|---|---|
| 4 s or more | the warning comes about 2 s before the stop |
| 2 to 4 s | about 1 s before: only good if the program itself switches the wheels off |
| under 2 s | too late on the way in. Drive slower, or keep off the sand |

How hard it is to pull out after each turn is another test: `docs/next_version/who_gets_stuck/point_of_no_return/TURN_TEST.pdf`.
