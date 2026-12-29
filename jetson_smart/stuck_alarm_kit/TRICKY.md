# Drives that fool the stuck alarm

Twelve drives we made up to break `stuck_alarm.py`, ten samples a second, in `tricky/`. **None was recorded on a rover.** Check one with `python3 replay.py tricky/07_reverse_without_stopping.csv`.

| Drive | What happens | Should | Old program said | Now says |
|---|---|---|---|---|
| 01 creeping on a slope | wheels 25 mm/s, rover stands | shout | **quiet** | stop now, 3.1 s |
| 02 stuck from the start | wheels turn, rover never moves | shout | stop now | stop now, 4.1 s |
| 03 sliding back uphill | wheels forward, rover goes back | shout | stop now | stop now, 3.5 s |
| 04 start from standstill | rover picks up speed over 2 s | quiet | **slipping** | quiet |
| 05 braking downhill | rover faster than its wheels | quiet | quiet | quiet |
| 06 bump of half a second | ground reads 0 for 0.6 s | quiet | **slipping** | **slipping** |
| 07 reverse without stopping | forward, then straight back | quiet | **stop now** | quiet |
| 08 ground sensor frozen low | rover drives, sensor stuck at 60 | quiet | **stop now** | **stop now** |
| 09 stuck, data has holes | ground value missing now and then | shout | only **slipping** | stop now, 3.9 s |
| 10 wheel sensor frozen | rover stands still on purpose, wheel value stuck high | quiet | **stop now** | **stop now** |
| 11 one other wheel spins | the measured wheel grips | shout | **quiet** | **quiet** |
| 12 half a second missing | a gap, then stuck | shout | stop now | stop now, 3.7 s |

## What was changed

- "Standing" is now under 10 mm/s, not under 30, and at least 10 mm/s must be missing before it speaks.
- Changing between forward and back starts the count again.
- A hole in the data under one second no longer wipes the count.
- The first 3 seconds after the wheels begin are silent (`start=30`). On the recordings of other robots, many calls with nothing behind them came just then. The price: **stuck from the first moment is told up to 3 s later** (drive 02: 4.1 s; with 1 quiet second it was 2.1 s). The older excuse for a rover still picking up speed in its first 2 s is still in the program, but with 3 quiet seconds it never runs.

On the same records as before ([README](README.md)): real dig-ins in time 12 of 18, as before; calls with no dig-in 2.4 per 10 minutes (3.2 with 1 quiet second). Pretend drives: false "slipping" 12.1 an hour (13.8 with 1 quiet second).

## The four that two numbers cannot solve

- **06, bump.** Half a second of "stands" looks exactly like the first half second of being stuck. Waiting longer would cure it, and would call every real dig-in later.
- **08, frozen ground sensor.** A sensor stuck at 60 and a rover really doing 60 send the same numbers. We tried "the same value for 3 s means broken": it also silenced stuck drives whose ground value was steady (our own tests caught that), so we took it out.
- **10, frozen wheel sensor.** It sends the same numbers as a rover that is stuck.
- **11, one other wheel spins.** The number for that wheel never arrives.

## Also not caught

- Losing 45 % of the way for ever: below the line of 50 %, so always `fine`.
- Creeping: wheels under 10 mm/s; or wheels at 18 mm/s with half lost (only 9 mm/s is missing).
- A rover that digs in within the first 3 seconds is called only after them.
