# Does the dart stand up on real ground?

Everything here is calculated. No real dart has done this yet.

**State 23 December, 23:20:** the change is in the dart program now, as version 4.8. The numbers of 4.8 are already in `ground_check.json` (names with `v48_`) and in the big report. The text and the pictures below still show the trial with 4.7 and are being written anew.

**Asked:** we say the dart stands up in all of 125 different landings, on flat ground. What about slopes, bumps, stones, soft soil and a tired motor?

**Short answer:** on smooth ground it works up to a slope of 6 degrees, whichever way the nose points (1440 of 1440 simulated landings). From 7 degrees with the nose downhill it often fails. The reason is a rule in the program, not a weak part. A small change repairs it up to 15 degrees.

**How:** a new simulation with the shapes and weights of the final design. The dart's real program (version 4.7) runs inside it and gives the orders. 11,560 runs. "Works" means: upright within the program's 6 tries, both drills at least 25 mm deep (46 is normal), moved less than 1 m. Brackets: 95 % range.

## Slopes
![map](fig_slope_map.png)

| Landings | Program as it is | With the change |
|---|---|---|
| 0, 5, 6 degrees, loam and sand, laid down or thrown | 1440 of 1440 (99.7 to 100 %) | the same at 0 and 5 |
| 8 degrees, laid down | 194 of 270 (72 %, 66 to 77) | not run |
| 10 and 15 degrees, laid down | 204 of 400 (51 %, 46 to 56) | 400 of 400 (99 to 100) |
| 10 degrees, thrown | 42 of 90 (47 %, 37 to 57) | 90 of 90 (96 to 100) |
| 20 degrees, thrown | 29 of 90 (32 %, 23 to 42) | 72 of 90 (80 %, 71 to 87) |
| 35 degrees, laid down | 0 of 200, slides away | 0 of 200 |

**Why it fails** (pictures in `fig_why.png`). The arms turn the dart upright in one second. But the program only stops them when the tilt is below 10 degrees, and it measures tilt against gravity. On a 15 degree slope a dart that lies perfectly still reads 15. So the arms push on and lift the tail, the program thinks "not upright" and folds the arms, and the dart falls on its side again. After 6 tries it gives up.

**Worst everyday case:** thrown with the nose down a slope of 10 to 20 degrees: 7 of 60 (12 %, 6 to 22).

## Rough ground (`fig_rough.png`)

| Ground | Upright | Upright and drilled in |
|---|---|---|
| bumps 5 mm / 10 mm (lawn) | 110 of 110 / 96 of 100 | 109 of 110 / 90 of 100 (83 to 94 %) |
| bumps 20 mm (dug bed) | 73 of 100 | 52 of 100 (42 to 62) |
| bumps 40 mm (clods) | 28 of 60 | 14 of 60 (14 to 35) |
| one stone, 20 to 60 mm | 171 of 180 | 166 of 180 (87 to 95) |
| furrows 40 to 100 mm deep | 46 of 120 | 33 of 120 (20 to 36) |

With the change: 20 mm bumps 100 of 100 upright, 70 drilled in; furrows 114 of 120 upright, 68 drilled in. **Can both drills reach the ground?** Nearly always (305 of 307 upright landings on bumps). But in 82 of them the second drill first hung more than 5 mm in the air (49 at most), and then it often ends too shallow. **A wall** touching the tail is bad: 5 of 30. Touching the side: 19 of 30. In front of the nose: 90 of 90.

## Soil, line and leg motor
- Lawn, loam, dug bed, sand, mud, all level: 360 of 360. The leg sinks 1 to 5 mm, in dry sand 19. Friction 0.3 to 0.9: 280 of 280.
- **The line must be loose.** Pull up to 1 newton: 260 of 260. With 2 or 3 newtons: 0 of 260.
- **The leg has little to spare** (`fig_leg.png`). It is needed on the back, about 37 of 100 landings. By hand it needs 0.138 N m on the level and 0.153 on 30 degrees nose uphill (simulation: 0.135 and 0.141). The design papers give the motor 0.21 N m (`kedge/V37_PROGRESS.md`; worked out from the current, never measured, perhaps 0.157 to 0.262). 25 % weaker: 30 of 30. **30 % weaker: 0 of 30**, unless the battery is full and warm. A normal motor fails only at 6.5 V and cold.

## Can we believe it?
**Checked and right:** sliding against the formula, no energy from nowhere, resting positions, weights and shapes, leg force by hand. Smaller time steps and a harder working solver give the same on smooth ground. On bumps, and across 20 degrees, single runs change: trust those numbers to about 15 points.

**Do not trust:** slopes above 20 degrees (friction is assumed: 0.6 loam, 0.5 sand); how the drills bite (a simple guess, so "drilled in" is weaker than "upright"); grass, roots and sticky clay (not in it); soil giving way under the body; the motor's real force. It was never compared with a real dart.

**The old simulation** used its own rules, not the program's: other moves, a line that helps to straighten the dart, slower arms, a leg about 7 times too hard to turn. On flat ground both agree.

## What to change (a proposal, the program is untouched)
All in `firmware/dart/kedge_dart/kedge_logic.h`.

1. **Slope rule** (line 158, `assess()` line 747, `RT_PODS` line 1053; ready as `fw/proposal.patch`). Remember the smallest tilt while the arms turn the dart. When it grows again by 3 degrees, the dart has just been upright: stop and accept. The program's own 392 checks still pass.
2. **More patience for the leg** (line 163, `legStallMs` 1500 to 4000). A 30 % weaker motor then lifts the dart: 0 of 30 becomes 30 of 30. Check first that the motor stays cool. At 35 % weaker it still fails.
3. Seen while reading, not simulated: on slopes above 5 degrees the program will say "tail is up, drills not all in" after the arms have turned the dart, even if they are in (lines 102, 534, 698).

Until then: loose line, full battery, and aim **up** a slope. Thrown at 10 to 20 degrees, nose uphill: 45 of 60 (75 %, 63 to 84). Nose downhill: 7 of 60. Other leg speeds and wiggling were not tried.

## What we may say
**Website:** "In our computer simulation the dart stands up and drills in after every landing on smooth ground that is level or slopes by up to 5 degrees. We have not tested this with a real dart yet."
**Not:** "on any ground" or "in every landing".

**Sentences elsewhere that should say "on level or gently sloping ground (up to 5 degrees), simulated":** `README.md` 38; `docs/report/GrappStar_Report.md` 26, 211, 248, 440; `site/src/pages/index.html` 42, `proof.html` 24, `dart.html` 71; `docs/competitions/FACTS.md` 30, `CONRAD_JUDGE.md` 25, `CONRAD_WORKBOOK.md` 155, `CONRAD_AI_STATEMENT.md` 23, `PUBLISHING.md` 172, `diamond/07_HARD_QUESTIONS.md` 119, `diamond/09_NUMBERS.md` 52; in `docs/competitions/poster_and_paper`: `ABSTRACTS.md` 60, `make_checklist.py` 18, `make_paper.py` 85 and 133, `make_poster.py` 108, `numbers.json` 40; `docs/learn/KNOW_YOUR_MACHINE.md` 102, `docs/learn/practice/content.js` 111. `site/src/facts.txt` has no such sentence. `testkit/protocols/T3_righting.md` 11 asks for a place that falls a hand's width in half a metre (about 10 degrees): there the program as it is will often fail.

## Test this first
A board 60 cm long with a doormat on it. Lay the dart on its side, leaning on one arm, nose downhill, line loose. Start the automatic anchoring, hands away from the drills. Ten tries each with the upper end raised 5 cm (5 degrees) and 10 cm. The simulation says 10 of 10 at 5 cm, but only about 4 of 10 at 10 cm. If the real dart also gives up at 10 cm, the fault is real. Then lay it on its back on the flat, battery half empty: does the leg lift it?

**Run it again:** `node run_ground.mjs RUNS 0 1`, then `python3 summarize_ground.py RUNS` (writes `ground_check.json`), `figures.py`, `validate.mjs` for the checks, `trace.mjs` and `strips.py` for the pictures.
