# Jetson software report (22 Dec 2026)

How the program in `jetson/` was tested, what was decided, what is still a guess. The documents to work with are README.md and
`docs/`. Reports of earlier rounds (D50 base, dart v31 to v34, the vision worker) are in git history.

It fits base firmware `base-3.0.8` (3.0.7 still works) and dart firmware `kedge-dart-v5.3` (4.7 and 4.8 still work, with gentle pulls only).

On real hardware so far (11 to 13 Dec 2026): installed on the Orin Nano; the USB link to the bare base board, the WiFi link to
the bare dart board and the video dongle work. No motor has moved and no real picture from the dart camera has been
analysed.

## Tests (on a PC)

| What | Result |
|---|---|
| Fast suite: `python3 -m pytest` | 579 of 579, about 30 minutes on a busy computer |
| With the real base firmware logic and the real dart firmware in a simulator: `python3 -m pytest -m slow` | 29 of 29, 7 minutes |
| Whole missions with both firmwares and this program: `systest/` | 23 of 23, about an hour one after the other. `dart_drags20` needs a rover that passed the tipping test (`tip_pull_n` in its settings) |
| How well the dart vision works on artificial flights | README section 13 |

## What changed for the new base (22 Dec 2026)

- The shot table is the physics of the base as designed now, with one column per number of springs. The base says how many springs it
  is set to, and the distance follows.
- The landing distance can be typed in after measuring it (`range_m`, page or settings).
- The gentle wind-in while the dart drills (CODE_GUIDE.md 5.3), with a switch on the page.
- The base's watchdog is always on: if this program hangs or is closed, the motor stops within 2.5 s. The command line
  tools stay until the motion has ended.
- The page says "NOT KNOWN SAFE" when the base does not answer, and counts the launcher as loaded from the first cock move.
- `settings.json`: a misspelled name gives a warning instead of being ignored.

## Decisions

1. STOP wins over everything: it takes the same lock as every motion command, stops the base first and works during any prompt.
2. The dart is always armed with `auto=0`: the Jetson sends `/auto` itself, after the operator has confirmed the landing.
3. A distance seen by the video only is never told to the base: a wrong `line_m` could weaken the pull limit close to the base.
4. TOW is refused until the pull has been calibrated (`tension_cal`).
5. Whatever goes wrong with the gentle wind-in, the anchor sequence of the dart goes on.
6. No answer from the dart for up to 10 s is a gap in the WiFi, not a failure. After 3 s the dart itself stops an anchor or release (dart 5.1), and the mission asks.

## Numbers that are guesses

the loose line after a landing (0.8 m from the physics, `drag_in_slack_m`), `drag_in_max_n`, the expected distance (4.8 / 3.5 / 1.7 m for three, two, one spring: physics),
`dart_video_latency_s` 0.06, `dart_hfov_deg` 135, `imu_axes`, `deck_height`, `tow_limit` 40 N (use what the dart really held by hand, minus
10 N), all time limits in `MissionConfig`, and every threshold of the vision (tuned on artificial pictures only).

## To measure or set up (README has the steps)

1. Deck height above the ground, the sensor directions of the dart, the lens of both cameras.
2. The landing distance with a tape: `range_m`, or `learn flight` after five or more shots.
3. The capture delay (`learn latency`) and the ground types (`learn terrain`) from real recordings.
4. The pull calibration on the base (firmware/base/CALIBRATION.md).

## Known limits

- The rover cannot be driven by this program: the tow asks the operator to drive (`grappstar/rover.py` is the hook).
- Without the dart's flight log the distance from the video alone is now and then far off (when the landing is not seen).
- The verdict about the ground is advice for the operator, never an automatic decision.
