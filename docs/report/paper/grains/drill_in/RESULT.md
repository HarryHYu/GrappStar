# Does the drill get in? (grain simulation)

29 December 2026. **Everything here is simulated or calculated, nothing is measured.** One drill in its true printed shape (16 mm, 12 mm a turn, 63.5 mm of thread), 100 turns a minute.

**Answer.** In loose ground: yes, all the way, with the rope slack. In a soft dug bed: yes, to about 45 to 50 mm of thread (tip 32 to 35 mm deep at 45 degrees), but only with **about 1 N of pull on the rope**; there one drill reaches 87 N mm of torque and the dart stops its motor. In a middle bed (twice as hard) it stops at about 20 mm. **Careful: books give about 0.2 to 1 MPa for a dug bed, so my soft bed (0.12) is softer than most real beds.** Settled garden soil is harder still and was **not** simulated.

## How hard must the rope tug, by ground?

| Simulated ground (hardness: 1 cm² cone at 25 mm) | Push along the drill that got it in | Rope pull for that at 27 / 35 / 45 / 50 degrees | Turns to 5 / 15 / 30 / 50 mm | Torque there (N mm) | Where it ends |
|---|---|---|---|---|---|
| Dry sand, loose and dense (0.01 MPa) | 0.25 N | 0, rope slack | dense: 0.2 / 1.1 / 2.8 / 5.3 | under 1 / 1 / 2 / 5 | all in, 6 to 7 turns |
| Moist soil, stickiness of settled soil (0.03 MPa) | 0.25 N | 0, rope slack | 1.1 / 2.5 / 4.4 / 7.5 | under 1 / 3 / 7 / 13 | all in, 9 turns |
| **Soft dug bed (0.12 MPa)** | **0.65 N** (0.25 N: stuck at 7 mm) | **1.0 / 0.9 / 0.75 / 0.65 N** | 2.4 / 3.7 / 5.6 / not run so far | 7 / 25 / 46 / about 80 | **motor stop at 51 to 53 mm** |
| Middle bed (0.23 MPa) | 1.25 N (less was not tried) | 1.9 / 1.9 / 2.1 / 2.4 N | 2.0 / 4.1 / - / - | 34 / 73 / 123 (run with 2.75 N) / - | **motor stop at about 21 mm** |

- The 0.65 N run was cut off by the computer's time limit at 48 mm, still going in. The torque at 50 mm and the 51 to 53 mm are from the runs with 1.25 and 2.75 N. The torque hardly depends on the push. These torques are smoothed; in single peaks 87 N mm was passed a little earlier (soft bed 45 to 52 mm, middle bed 19 to 20 mm).
- **The push is only needed for the first 2 cm.** After that the thread mostly pulls itself in, 7 to 10 mm a turn; now and then it still needs a little push (`img/rope.png`, left).
- More push is quicker, not deeper: soft bed all in after 9 turns with 1.25 N and 6.7 turns with 2.75 N, if the motor did not stop.
- **Turning is what does it:** the same push without turning gets stuck at 26 mm in the moist soil where turning brings it all in.
- **The start angle hardly matters** (27 to 90 degrees: 4.9 to 5.7 turns in the moist soil). Going in at 27, 35, 45 degrees in steps works too: all in in the moist soil, 41 mm in the soft bed when the run ended.

## The other limit: the dart slides or tips

Calculated from the project's own lever sum, arms on their stops. If the points hold nothing, the dart slides at about 1.4 N (1.1 to 1.7) in soil and 1.1 N (0.8 to 1.3) on grass and sand. It tips back at 2.2 / 2.7 / 4.3 / 7.2 N at 27 / 35 / 45 / 50 degrees.

- **Soft bed: the window is real but narrow.** About 1 N works; sliding can start at 1.1 N.
- **Middle bed: no safe window at the start.** It wants about 2 N, more than the points hold before they are in, and at 27 degrees that is almost the tipping pull.
- Loose ground: no rope pull needed.

## How sure?

- **Fairly sure:** it has to turn; the push is needed at the start; angle, turning speed (50 to 200 a minute), nearer walls and another random bed change the result little (5.1 to 5.6 turns to about the full depth; the run at 50 a minute was cut off at 53 mm; all checked in the moist soil only).
- **Not sure: the newtons and the torque.** Nearly every case was run once. With finer grains (2.1 instead of 3 mm) the push needed at 5 mm fell from 1.6 to 1.1 N and the torque stayed 6 N mm, checked only to 14 mm. So the push may be about a third too high at the start.
- **The two beds are made hard with strong friction and stickiness.** They fit a real bed in cone hardness only. That may hold the thread too strongly, so the torque may be too high.
- **The moist soil with the right stickiness is far too soft against a cone** (0.03 MPa; books give about 0.2 to 1 MPa for a dug bed). Do not use the first two lines for a real garden.
- **The method cannot do:** stones, roots, grass, crust, water, a bending drill, a wobbling dart. The drill was held straight on its line, the ground ends 30 mm below the deepest point, and only one drill turned.
- **The test that would settle it:** push a 1 cm² rod 25 mm into the real bed on a kitchen scale (12 N = the soft bed here, 23 N = the middle one), then drill once with a 1 N tug and read the depth.

## Pictures and files

`img/push.png` depth by push, `img/rope.png` push needed and what the rope gives, `img/torque_check.png` torque and checks, `img/angle.png` angles and steps. Program `drill_dem.cpp`; every case with its settings and end result in `summary.csv` (three runs cut off by the time limit are marked), start lines in `cases.txt`, curves in `runs/`; `need.py` and `rope.py` make the table numbers, `figs.py` the pictures.
