# Best drill shape (grain simulation, part 7)

**Answer (SIMULATED, not measured):** "P3", 18 mm wide with a 20 mm pitch, gets 45 mm into the soil with 1.3 N of push in **2.34 turns (2.32 to 2.37 over 3 soil beds)**; today's drill needs **3.36 turns (3.32 to 3.41)**. That is 30 % fewer turns (1.4 s instead of 2.0 s at 100 rpm).
It does **not** hold clearly more: 3.37 N (3.09 to 3.57) against today's 3.33 N (3.07 to 3.50), one drill pulled horizontally, the drill leaning 45 degrees. Peak torque 12 mNm against 8.6 mNm.

**Grain size changes the numbers a lot.** With finer grains near the drill (1.4 mm instead of 2.0, the same stickiness per area; 2 beds) today's drill needs 2.10 turns and P3 1.76: only **16 % fewer turns**, not 30 %. Both hold much less: today 1.37 and 1.39 N, P3 1.57 and 1.57 N. So P3 goes in easier in every case with moist soil, but how much is uncertain (16 to 30 %), and the newtons are not to be trusted.

STL: `drill_P3_left.stl`, `drill_P3_right.stl` (mirror image). Never printed.

## Exact sizes of P3 (mm)
| | today (print file) | P3 |
|---|---|---|
| Outside width of the thread | 16 | **18** |
| Pitch | 12 | **20** (one thread, same turning sense as today) |
| Core thickness | about 9 near the motor end, 7 near the point | **6.6** (6.4 at 10.4 behind the point) |
| Wing at its outer edge | 0.6 to 0.8 | **1.6** |
| Wing flank facing the motor | about 45 degrees | 0.95 mm along the axis per mm outwards |
| Wing flank facing the point | steeper | 0.4 mm along the axis per mm outwards |
| Thread grows to full width over | - | 14, starting 5.2 behind the point |
| Point | thin needle, about 10 long | 10.4 long, 1.2 blunt end, 6.4 thick at its base |
| Motor sleeve, shaft and nut holes | 18.7 outside | unchanged (cut from today's file) |
| Total length | 93.9 | 93.8 |

Print it as today's: standing on the sleeve, point up, 0.4 nozzle. By its geometry the underside of the wing leans at most about 45 degrees from upright, so it should need no supports. Walls round the shaft hole are 1.6 mm or more. The file is one closed body (manifold union).

## One change at a time (SIMULATED, mean of 2 soil beds)
Today in these two beds: 3.37 turns, 3.25 N. Torque is the peak. "Turns" = turns to get 45 mm in.

| change | turns | hold, N | torque, mNm |
|---|---|---|---|
| today (16 wide, pitch 12) | 3.37 | 3.25 | 8.6 |
| pitch 8 | 4.00 | 2.92 | 7.6 |
| pitch 16 | 2.79 | 2.99 | 8.8 |
| width 13 | 3.09 | 2.79 | 5.6 |
| width 19 | 3.65 | 3.57 | 12.5 |
| core 6.4 | 3.33 | 3.21 | 8.0 |
| core 10 | 3.52 | 3.18 | 9.3 |
| cone: full width after 40 (today 14) | 3.02 | 2.72 | 7.5 |
| straight: full width after 5 | 3.75 | 3.70 | 9.2 |
| two threads | 3.51 | 3.40 | 12.6 |
| blunt point, 4 long | 3.67 | 3.54 | 9.8 |
| long point, 16 | 3.27 | 3.14 | 8.5 |
| wing 4 wide at the core (today 8) | 3.25 | 3.34 | 7.9 |
| wing 10 at the core, 1.6 edge | 3.49 | 3.28 | 9.3 |

Read it like this (`fig1_turns.png`, `fig2_hold.png`):
- **Goes in clearly easier:** longer pitch (16 mm: 17 % fewer turns), cone shape (thread grows slowly: 10 %), narrower (8 %). A longer point, thinner core or thinner wing change under 4 %: noise.
- **Goes in harder:** pitch 8 mm, straight (not cone-shaped), blunt point, wider; a little harder: two threads, thicker core, wider wing.
- **Holds more:** wider, straight, blunt point. **Holds less:** narrow, cone, pitch 16 alone. Differences under about 10 % are noise (the soil beds alone differ by that much).
- **Torque:** grows with width and with a second thread. All values are far under the motor's 87 mNm stall, but this soil is much softer than a settled garden, so it says nothing safe about the motor.

## Printable candidates (SIMULATED, mean of 3 soil beds)
| shape | width / pitch | turns to 45 mm | hold, N | peak torque, mNm |
|---|---|---|---|---|
| today | 16 / 12 | 3.36 | 3.33 | 8.6 |
| P1 | 16 / 16 | 2.68 | 3.27 | 9.3 |
| P2 | 18 / 16 | 2.79 | 3.44 | 12.5 |
| **P3** | **18 / 20** | **2.34** | **3.37** | **12.0** |
| P4 | 20 / 20 | 2.35 | 3.64 | 16.9 |

P4 holds about 9 % more than today (within the spread of the beds) but is 20 mm wide, more than the 18.7 mm sleeve, and needs more torque. P3 is chosen because it stays inside the sleeve's width.

## Checks
| check (SIMULATED) | today: turns / hold N | P3: turns / hold N |
|---|---|---|
| coarse grains 2.0 mm, 3 beds | 3.36 / 3.33 | 2.34 / 3.37 |
| fine grains 1.4 mm, stickiness matched, 2 beds | 2.10 / 1.37 and 1.39 | 1.76 / 1.57 and 1.57 |
| fine grains 1.4 mm, same 0.03 N per contact (stickier soil), 1 bed | 2.36 / 2.09 | 1.82 / 1.99 |
| stickier soil, 0.06 N, coarse, 1 bed | 3.99 / 4.62 | 2.64 / 4.41 |
| dry soil, coarse, 1 bed | 1.61 / 1.09 | 1.58 / 1.26 |

- Stickier soil: the gain in turns is larger (33 %); P4 there: 2.70 turns, 4.80 N, 25 mNm.
- Dry soil: both sink almost freely, no difference in turns.
- The thread's turning sense in the program was checked: turned the wrong way, today's drill goes in clearly slower (9.4 mm against 13.1 mm in 2 turns at 0.4 N push).

## How it was simulated
Own small program (`grains.cpp`): round grains, spring and damper contacts, friction 0.6, rolling resistance 0.2, a constant pull of 0.03 N at every contact for moisture (for 2 mm grains about "settled moist garden soil" in the settings of film/spirit, 7500 Pa; that was not checked with a squeeze test here). Grains 2.0 mm near the drill, 3.6 and 6.2 mm farther out, round box of 180 mm, about 50 mm deep, about 14000 grains. Drill: rigid, its surface from `drill.py` (today's drill is a parametric copy, not the STL itself). Turned at a fixed 100 rpm, pushed with 1.3 N along its axis, leaning 45 degrees. Then pulled horizontally 7 mm with 1.2 N weight on it; "hold" is the largest force. Every run with all settings: `results.csv`. Depth over turns: `fig3_depth.png`. Cut through both drills: `fig4_section.png`.

## What this can NOT tell
- Nothing is measured. The soil has no water, roots, stones or crust, and is far softer than a settled garden bed; today's drill pushes in here with 1.3 N, which real settled loam may well not allow (`docs/next_version/drill_bite/DRILL_BITE.md`).
- The grains are coarse (8 to 9 across the drill). Absolute forces and turns change with grain size (see above).
- The motor is not modelled (the speed never drops), nor the dart, the rope, or two drills together.
- Not checked: whether an 18 mm thread fits the dart where the drill lies folded; whether the print comes out as drawn; whether it breaks.
- Before changing the dart: print one P3 and one of today's, drive both into the same box of soil with the same weight on them, count turns, pull with a spring scale.

## Run it again
`g++ -O3 -march=native -ffast-math -o grains grains.cpp`; `./grains bed bed1.bin seed=1`; `python drill.py P3_d18_p20 P3.sdf`; `./grains drill bed1.bin P3.sdf out/P3_d18_p20_b1 turns=4 coh=0.03`; `python analyze.py <folder with out/>`; `python make_stl.py P3_d18_p20 <today's left drill.stl> drill_P3_left.stl drill_P3_right.stl`. Python: numpy, scipy, scikit-image, matplotlib, manifold3d, fast_simplification.
