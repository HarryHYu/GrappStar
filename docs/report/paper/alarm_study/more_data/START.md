# Calls at the start of a drive (29 December 2026)

Cures were chosen after seeing the calls, so none of this is a fresh test. `study.py`, the paper and the kit are unchanged. Numbers: `start_calls.txt`, `kit_start.txt`.

## Why (the seven calls on the firm slopes)
- **Five are starts from standstill.** The measured way of the body trails the wheels by about 0.5 s while the speed climbs (over whole runs the best shift is 0.2 s). With a 1 s window on a rising speed that looks like more than half lost. Whether the wheels really turn first, or the LiDAR position is late, these data cannot say.
- **One (exp6, 13.5 s) is a 1 s hole in the position.** The last position is reused, so the body seems to stand. Cure: say nothing when the position is older than 0.3 s (not tested here).
- **One (exp15, 92.5 s) is a drive off after turning on the spot.**

The 1 s filter itself is not still filling: it is full before the rule may speak.

## Cures for the plan's rule ("half lost", all six sets, 618 min forward, 12 events)

| | in time | late | missed | other calls | per hour (95 %) |
|---|---|---|---|---|---|
| as it is | 5 | 6 | 1 | 208 | 20 (18 to 23) |
| quiet 1 s after the wheels begin | 5 | 6 | 1 | 205 | 20 (17 to 23) |
| quiet 2 s | 5 | 6 | 1 | 170 | 17 (14 to 19) |
| **quiet 3 s** | 5 | 6 | 1 | 143 | 14 (12 to 16) |
| no call while the wheels speed up (also silent for the first 2 s) | 6 | 6 | 0 | 170 | 17 (14 to 19) |
| must hold 1 s | 3 | 8 | 1 | 118 | 11 (9 to 14) |
| wheels taken 0.5 s late | 7 | 5 | 0 | 285 | 28 (25 to 31) |

- **Simplest cure: quiet for 3 s.** No event is lost or later. A "both signs" rule with motor current was already in the paper and calls for too little; Argo and SPICE have no current.
- **What it costs cannot be seen here:** every event of the plan begins with 2 s of coming along. A robot that is stuck from the first moment is told up to 3 s later.
- **It is not enough.** 14 calls an hour is one every four minutes. Most calls are mid-drive with more than 40 % of the way measured as lost; the recordings cannot say which of them were real slip.
- The range treats calls as independent. They come in bunches, so the true range is wider. Argo has 0.2 h and SPICE 0.04 h: far too little for a rate of their own.

## The kit (`jetson_smart/stuck_alarm_kit`)
It already has two guards (quiet for 1 s, and an excuse while picking up speed). Its drawn start from standstill stays quiet. On the recordings, forward driving only:

| | in time | late | missed | other calls | per hour (95 %) | of them in the first 3 s of a drive |
|---|---|---|---|---|---|---|
| as it is (`start=10`) | 5 | 6 | 1 | 198 | 19 (17 to 22) | 88 |
| `start=20` | 5 | 6 | 1 | 177 | 17 (15 to 20) | 67 |
| `start=30` | 5 | 6 | 1 | 148 | 14 (12 to 17) | 13 |

So **yes, it has the fault**, mostly not on the firm slopes (2 calls there, one of them the position hole) but on the field drives: 88 of 198 calls come within 3 s of a start. A longer speed-up excuse (`run < 30, 40, 60`) does not help (203, 205, 209 calls).

**Repair, two lines (not applied):**

    stuck_alarm.py                  def __init__(self, lost=50, hold=3, long=10, deep=85, start=30, slow=10, missing=10):
    arduino/stuck_alarm/StuckAlarm.h    int16_t start = 30;   // nothing in the first samples after the wheels begin to turn

Price, seen on the kit's own tricky drive 02 (stuck from the start): "stop now" at 4.1 s instead of 2.1 s (`start=20`: 3.1 s). That number in `TRICKY.md` would have to change with it. Tried on copies: 18 kit tests pass with 10, 20 and 30; the 19th (webcam) cannot run in a copy, it needs the folder beside it.
