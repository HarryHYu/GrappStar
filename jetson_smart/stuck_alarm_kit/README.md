# Stuck alarm kit: stop your rover before it digs itself in

A wheel that turns while the rover stands digs a pit. This says so early, so that you can stop and drive back the way you came. **It only warns. It touches no motor.** Never run on a rover by us.

**It needs two numbers, ten times a second:** how fast the wheel rim goes, and how fast the rover really moves. It answers `fine`, `slipping` (half of the way is lost) or `stop now` (still so a second later, or nearly all lost). **`fine` can also mean "cannot tell"** (standing, the first 3 seconds after the wheels begin, movement unknown: `sure` is then false). **What the 3 quiet seconds cost: a rover stuck from the first moment is told up to 3 s later** (2 s later than with the 1 quiet second before).

## Plug it in

```python
from stuck_alarm import StuckAlarm                      # one file, plain Python, nothing to install
alarm = StuckAlarm()
state = alarm.update(wheel_mm_s, ground_mm_s)           # every 0.1 s; ground None if not known
```
Arduino: copy `arduino/stuck_alarm/`. `StuckAlarm.h` is the same rule with the same answers (tested on a computer on over 40,000 samples); `stuck_alarm.ino` reads two pulse counters. **The sketch never ran on a board.**

## Three ways to know the real movement

| Way | How | Good | Bad |
|---|---|---|---|
| **Webcam looking at the ground** | `python3 webcam_log.py --wheel 0.2` (needs OpenCV); 20 cm up, 45 to 60° down, a lamp | no new wheel, sees sliding too | you give the wheel speed; blind without grain or light; on real pictures from a forward camera it was often wrong |
| **Counter on a driven wheel and on a dragged fifth wheel** | the Arduino sketch | cheap, no light needed | the fifth wheel must stay on the ground and turn freely: in sand it can sink or drag and then cries wrongly |
| **Motor current alone** | **we give no program** | nothing to add | **weakest**: on another robot's records, "1.5 times the usual" found 7 of 18 dig-ins and cried 38 times in 10 minutes (hills, starts) |

## Test it in ten minutes

1. **Doormat (5 min):** drive 2 minutes with curves and stops. It should stay `fine`. Then tie the rover back with a string so the wheels spin: `stop now` within 2 to 3 s. Hands away from the wheels.
2. **Sand box (5 min):** drive into loose, dry sand five times. Write down: did it call before the rover stopped coming? Did backing out work?
3. **Afterwards:** `python3 replay.py drive.csv --radius 0.05 --width 0.04 --ribs` says when it would have called and how deep the wheels were **by our guess**. Try it: `logs/example_made_up.csv`. Log: `t_s,wheel_mm_s,ground_mm_s`, one line each 0.1 s.

## How the threshold was chosen (`python3 false_alarms.py`)

1,000 **pretend** drives on hard ground (noise, curves, stops, gaps, kerbs), 1,000 pretend dig-ins, and **real** records of a bigger robot ([FoMo](https://registry.opendata.aws/fomo-norlab/), Norlab, Université Laval, CC BY 4.0; satellite speed stands in for the camera).

| Half lost = `lost`, samples = `hold` | false "slipping" per hour | false "stop now" per hour | real dig-ins in time (of 18) | real calls with no dig-in, per 10 min |
|---|---|---|---|---|
| 40 %, 3 | 49 | 5 | 16 | 3.3 |
| 50 %, 1 | 22 | 0.5 | 15 | 2.9 |
| **50 %, 3 (set)** | **12** | **0.1** | **12** | **2.4** |
| 60 %, 3 | 3 | 0 | 7 | 1.6 |
| 70 %, 3 | 0.3 | 0 | 4 | 1.1 |

**The choice is a trade:** `hold=1` catches three more real dig-ins and calls falsely twice as often. All pretend dig-ins were caught at every setting, about 1.7 s after they began: they are **too easy**, so trust the real column.

## What we do not know

- How fast **your** rover digs in. If it is under 2 s, this calls too late.
- Whether backing out works on your ground. Stopping is safe; backing out can dig too.
- The depth guess: sums, never measured on a small wheel.
- Wheels slower than 1 cm/s, sliding sideways, turning on the spot: not handled.
- A bump of half a second, a frozen sensor, a wheel that is not measured: two numbers cannot tell. See [the drives that fool it](TRICKY.md).
- Anything about a real webcam, board or rover of ours: **not tested.**
