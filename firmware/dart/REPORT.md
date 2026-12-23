# Dart firmware report (kedge-dart-v4.7, dart v37, 23 Dec 2026)

How it was tested, what was decided, what is still a guess. The documents to work with are README.md, WIRING.md,
BENCH_TEST.md, API.md and FAILURE_MODES.md. Reports on older darts (v29 to v35) are in git history.

On real hardware so far: v4.4 booted on the bare XIAO on 12 Dec 2026 and answered over its WiFi. No motor, sensor or battery
has been driven by this firmware yet.

## What is new in v4.7

A second reader went through the whole program without knowing the first one's notes. What came out:

- **The dart now says whether its arms stand on the printed stops** (`arms_on_stops`: yes, no, or not known). The dart holds
  a hard pull only on the stops; before them the small gear of the arm motor would carry it. In the PC model some anchors in
  firm soil ended at 27 to 32 deg without any warning. Now they always warn, and the launcher side pulls hard only on "yes".
- **The leg has up to 20 s to lift the dart** (was 9 s). Below about 7.3 V nine seconds are too short, so a dart on its back
  with a half empty battery would have given up. The arms also get longer when the battery is low.
- **A sensor with an open wire no longer blocks the program.** The library kept writing for ever; the motor checks and the web
  page stood still. It is now asked again every 2 s, at most three times each.
- The web page greys out old data instead of showing it as if it were fresh.

All tests pass on the PC, and both copies of the sketch compile for the XIAO ESP32-S3. Not tested on hardware. Known and left
as it is: `/key?c=` looks only at the first letter of what it gets.

## What is new in v4.6

Two things the hand calculation of the final v37 showed: the pods now swing 49.75 deg (tips touch at 18.2 deg), and the
hardest landing can turn a pod's printed coupler on the motor shaft by up to 16 deg. The damaged side of the coupler is the
one that folds the pod; the side that pushes it down stays good. The PC model now has pods that hang 0, 8 or 16 deg lower than
the motor says, both or one side only, and runs righting, anchor and release with each. What came out:

- **`/auto` does not fold the pods first.** After a slip, folding takes the motor up to 16 deg past its old zero. A count
  started there reaches "down" too early, and pods held by firm soil at 36 of 50 deg passed for down. Without folding first,
  every slip case ends at 44 deg or more.
- A release, or a pod roll that did not work, does fold them. The program then sees that the motor turned further back than
  it went down, and keeps that difference.
- The tilt after a pod roll was taken for a slope, so the drills stopped with the screws 35 to 38 of 46 mm in. Now 42 or more.
- With the attitude sensor silent just after the landing, the dart anchored as it lay, also on its back. It now waits up to 4 s.
- `podsTravelMs` 1550 (was 1400).

## What came in v4.5

`kedge/entry37.py` showed that the pods cannot push the screws into the ground: when the tips touch, the pods lift the tail, at
half speed and about 110 mA, and the screws then pull the tail down again in 5 s or more. So the pods wait at about 10 deg
until the drills are at full speed; the time the pods need is judged with the load seen; the drills run 5 to 25 s after the
pods, until the tilt says that the tail is down; warning `tail_up` when it is not; the release unscrews for 6 s first; holding
`!` until the pods stop resets a wrong travel count (the way out of a false `PODS_JAM`); every event line fits the 63
characters of the sketch's queue.

## Tests (on a PC, `test/run_tests.sh`)

| What | Result |
|---|---|
| Logic checks with a model of motors, soil and battery | 364 of 364 |
| Fuzz: random keys, commands, faults and soils, 12 rules checked at every step | no rule broken |
| Replays of runs that failed in the past | pass |
| The real sketch in a simulator, over HTTP | 16 of 16 |
| The Jetson's own dart client against that simulator | 10 of 10 |
| The control page in a real browser (Chromium) | 12 of 12 |
| Compile for the XIAO ESP32S3 (esp32 core 3.3.12) | 1,026,579 bytes (30 %), RAM 70,916 bytes (21 %), no warnings |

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

`podsTravelMs` 1550, `kickSwingMs` 3800, all stall and free currents (deploy line 150 mA, 160 in the pods step; leg 150;
drill pair 600 and 700), `podsLoadedMa` 80, `podsLoadSpeed` 0.45, `podsTouchFrac` 0.37, `podsPlayMin` 0.05 and `podsPlayMax` 0.4, `drillLeadMs` 6000, `drillAfterMs`
5000 and `drillAfterMaxMs` 25000, `tailDownDeg` 5, `impactG` 3.5, `lowRailV` 5.6.

## Known limits

- One dead drill, or a drill wired backwards, cannot be detected: check the turning directions on the bench.
- A leg jam in the last 40 % of the way back is not noticed.
- After a slipped coupler, folding by hand and then very firm soil: the pods can stop at 36 of 50 deg and be reported as down.
- One slipped pod stays hanging a little low after a release: the good one stops the motor.
- A manual key at a very low speed setting is stopped by the 8 s limit only, not by the current.
- After hand keys in soil a false `PODS_JAM` can stay although the pods are up: hold `!` until they stop, or fold them and power off
  and on.
