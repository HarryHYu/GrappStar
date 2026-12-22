# Dart firmware report (kedge-dart-v4.5, dart v37, 22 Dec 2026)

How it was tested, what was decided, what is still a guess. The documents to work with are README.md, WIRING.md,
BENCH_TEST.md, API.md and FAILURE_MODES.md. Reports on older darts (v29 to v35) are in git history.

On real hardware so far: v4.4 booted on the bare XIAO on 12 Dec 2026 and answered over its WiFi. No motor, sensor or battery
has been driven by this firmware yet.

## What is new in v4.5

`kedge/entry37.py` showed that the pods cannot push the screws into the ground. When the tips touch (17 of 46.75 deg) the
pods lift the tail, up to 24 deg, at half speed and about 110 mA, and the screws then pull the tail down again in 5 s or
more. Against a model of that ground (now in both PC tests and in the simulator) v4.4:

- took that load for soil in some runs and ended with a false `pods_time_limit`;
- started the drills only about 0.2 s before the tips touched (less with fast pods);
- stopped the drills 3 s after the pods, whether or not the screws were in, and then reported a plain `anchored`.

Changed: the pods wait at about 10 deg until the drills are at full speed; the time the pods need is judged with the load
seen; the drills run 5 to 25 s after the pods, until the tilt says that the tail is down; warning `tail_up` when it is
not; the release unscrews for 6 s first; holding `!` until the pods stop resets a wrong travel count (the way out of a
false `PODS_JAM`); every event line now fits the 63 characters of the sketch's queue (longer ones were cut).

## Tests (on a PC, `test/run_tests.sh`)

| What | Result |
|---|---|
| Logic checks with a model of motors, soil and battery | 343 of 343 |
| Fuzz: random keys, commands, faults and soils, 12 rules checked at every step | no rule broken |
| Replays of runs that failed in the past | pass |
| The real sketch in a simulator, over HTTP | 16 of 16 |
| The Jetson's own dart client against that simulator | 10 of 10 |
| The control page in a real browser (Chromium) | 12 of 12 |
| Compile for the XIAO ESP32S3 (esp32 core 3.3.12) | 1,026,231 bytes (30 %), RAM 70,900 bytes (21 %), no warnings |

## Decisions

1. `/auto`, `/release` and keys are refused in FLIGHT. FLIGHT always ends: landing, 15 s, or `/stop`.
2. `/auto` while armed disarms and starts (a refusal would block the Jetson after a missed launch).
3. The sequence starts by itself only after a landing with a real impact, and only when it was asked for (`auto=1`). The Jetson
   always arms with `auto=0` and sends `/auto` itself.
4. A launch is only looked for while armed. `/stop` disarms, and locks the keys pressed in the last 600 ms until they are released.
5. Refusals are HTTP 409 with `refused: <reason>`. `/auto` and `/release` may be repeated while they run.
6. No current sensor: no sequences, and keys run at most 2 s. No tilt sensor: no arming.
7. A restart after a low battery or a hang ends in `FAULT` with the motors off, until a command clears it.
8. The travel of pods and leg is counted from power-on, so power on with everything folded.
9. Two motors at once: the pods pause 150 ms every 550 ms so that the drills can be read alone.

## Numbers that are guesses (BENCH_TEST.md measures them, `Tuning` in `kedge_logic.h` holds them)

`podsTravelMs` 1400, `kickSwingMs` 3800, all stall and free currents (deploy line 150 mA, 160 in the pods step; leg 150;
drill pair 600 and 700), `podsLoadedMa` 80, `podsLoadSpeed` 0.45, `podsTouchFrac` 0.37, `drillLeadMs` 6000, `drillAfterMs`
5000 and `drillAfterMaxMs` 25000, `tailDownDeg` 5, `impactG` 3.5, `lowRailV` 5.6.

## Known limits

- One dead drill, or a drill wired backwards, cannot be detected: check the turning directions on the bench.
- A leg jam in the last 40 % of the way back is not noticed.
- A manual key at a very low speed setting is stopped by the 8 s limit only, not by the current.
- After hand keys in soil a false `PODS_JAM` can stay although the pods are up: hold `!` until they stop, or fold them and power off
  and on.
