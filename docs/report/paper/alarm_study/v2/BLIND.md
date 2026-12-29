# Blind test: rule and forecast, committed BEFORE the recordings were opened (29 December 2026)

**The rule, fixed now.** Ten times a second: lost = 1 - (way over ground / way of the wheels), both over the last **0.3 s**. Call when lost is over **0.5** for **3 samples in a row**. **No call in the first 3 s** after the wheels begin to turn forward (over 0.03 m/s).
Every part was chosen after seeing the other recordings (0.2 s looked about as good; 0.3 s is the value already reported).

**Recordings.** RoBivaL [Zenodo 10.5281/zenodo.12547116, CC BY 4.0], the six-wheeled rover ARTEMIS, experiments `sill_crossing` (13 runs with wheel speed and GNSS), `turn_around` (3), `obstacle_avoidance` (1). Only their file names and sizes have been looked at. About 124 MB.
Not a fully new source: same robot, same site, same days as the pulls already used. The other robots of the set have no wheel speed.

**Reading, fixed now.** Wheel speed = 0.138 m (radius from the straight drives, not fitted again) x mean absolute speed of the drive wheels (turning motors left out). Way = straight distance between the last arrived RTK positions 0.3 s apart. A run is used with an RTK fix for 90 % of it; runs marked INVALID are left out. A position that is missing is not repaired.

**Scoring.** Events and standstill exactly as in `../PLAN.md` (with its 1 s signal). In time: a call from 10 s to 1 s before. Other calls: outside 10 s before to 5 s after every event, per 10 minutes of forward driving. The plan's old rule (1 s, no quiet start) is shown beside it. One run of the program; whatever comes out is reported.

**Forecast.**
1. At least half of the 17 runs fall out for lack of an RTK fix (the moist runs of the pulls did); possibly all.
2. Events: 0, 1 or 2. An event at a sill comes suddenly, so it is more likely late than in time.
3. Other calls: a few in total, 0 to 5; per 10 minutes anywhere from 0 to 30, because the driving time is only minutes.
4. The fixed rule calls at least as often as the old 1 s rule.

## Outcome (added after the run; the text above is unchanged)

`blind.txt`. 13 of 17 runs fell out (12 without an RTK fix, 1 marked invalid). Used: 4 short sill crossings, 1.2 min forward.

| | events | in time | late | other calls | per 10 min |
|---|---|---|---|---|---|
| fixed rule (0.3 s, quiet 3 s) | 1 | 0 | 1 | 4 | 32 |
| old plan rule (1 s) | 1 | 0 | 1 | 1 | 8 |

Forecasts 1, 2 and 4 held. Forecast 3 held for the number of calls (4, expected 0 to 5) and missed for the rate (32, expected up to 30). **The fixed rule did worse here than the old one:** as late on the one event, four extra calls instead of one. One event and 72 s say very little either way.

    python3 blind_fetch.py . FOLDER     (about 124 MB; blind.sha256)
    python3 blind.py FOLDER
