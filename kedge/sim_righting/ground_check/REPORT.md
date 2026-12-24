# Does the dart stand up on real ground?

Everything here is calculated. No real dart has done this yet.

**Asked:** the old simulation knew only flat, clean ground. What about slopes, bumps, stones, soft soil and a tired motor?

**Short answer:** with dart program 4.8 it stands up and drills in on smooth ground, level or sloping by up to 15 degrees, whichever way the nose points: 1409 of 1410 simulated landings. Program 4.7 often failed from 7 degrees on. On rough ground it is better than before, but far from sure.

**How:** a simulation with the shapes and weights of the final design. The dart's real program runs inside it and gives the orders. 10,460 runs: 6090 with version 4.7, 4370 with version 4.8, on the same landings where both ran. "Works" means: upright within the program's 6 tries, both drills at least 25 mm deep (46 is normal), moved less than 1 m. Brackets: 95 % range.

## Slopes
![map](fig_slope_map.png)

| Smooth ground, laid down and thrown | Program 4.7 | Program 4.8 |
|---|---|---|
| level and 5 degrees | 740 of 740 | 360 of 360 |
| 7 and 8 degrees | 618 of 800 (77 %) | 410 of 410 |
| 10, 12 and 15 degrees | 414 of 880 (47 %) | 639 of 640 |
| 20 degrees | 161 of 350 (46 %) | 207 of 240 (86 %, 81 to 90) |
| 25 degrees | 83 of 260 (32 %) | 135 of 210 (64 %, 58 to 71) |
| 30 and 35 degrees | 23 of 400 | 8 of 100, it slides away |
| thrown, nose downhill, 10 to 20 degrees | 10 of 100 | 80 of 80 |

**With a shaking sensor** (wrong by 2 degrees on average, twice a second by 10 to 15, and 0.05 to 0.15 s late): 210 of 210 up to 15 degrees, 55 of 60 on 20. With 1 and with 4 degrees, on a 15 degree slope: 60 of 60 each.

**Why 4.7 failed** (`fig_why.png`). The arms turn the dart upright in one second. But 4.7 only stopped them when the tilt was below 10 degrees, and it measures tilt against gravity. On a 15 degree slope a dart that lies perfectly still reads 15. So the arms pushed on, lifted the tail, the program folded them again and the dart fell back on its side.

**What 4.8 does.** It looks at how far the arms have turned the dart. More than 35 degrees: then a rest angle of up to 30 is only the slope, and it counts as upright. The arms always swing at least about half way, and the angle must hold for 0.1 s, so one wrong reading cannot stop them.

## Rough ground (`fig_rough.png`)

| Ground, level on average | Program 4.7 | Program 4.8 |
|---|---|---|
| bumps 5 and 10 mm (lawn) | 115 of 120 | 118 of 120 |
| bumps 20 mm (dug bed) | 34 of 60 | 45 of 60 (75 %, 63 to 84) |
| bumps 40 mm (clods) | 12 of 40 | 16 of 40 (40 %, 26 to 55) |
| one stone, 20 to 60 mm | 80 of 90 | 84 of 90 |
| furrows 40 to 100 mm deep | 28 of 90 | 42 of 90 (47 %, 37 to 57) |
| wall at its side, level / 15 degree slope | 35 of 40 / 27 of 60 | 35 of 40 / 45 of 60 |
| wall touching or close behind the tail | 8 of 40 | 8 of 40 |

On bumps and in furrows it is mostly upright, but one drill hangs over a hollow and ends too shallow.

## A false "upright"
Counted: the program says upright, but the belly is more than 20 degrees off the average ground.

| | Program 4.7 | Program 4.8 |
|---|---|---|
| smooth ground, up to 15 degrees | 45 of 2420 | 0 of 1410 |
| rough ground | 2 of 580 | **56 of 580** |

So on rough ground 4.8 is worse here. That is the price for the slopes: it now accepts up to 32 degrees. 37 of these 56 still drilled in well, 19 did not. Landings that began under 42 degrees and first got worse: 122 with 4.8, of these 3 false (all in furrows).

**An extra proof for the next version** (not built in yet): after drilling the dart says "not sure" when the arms did not reach their stops, or when it has turned by more than 15 degrees while it drilled. On rough ground 86 landings were accepted without both drills deep: this finds 78 of them and wrongly doubts 35 of 434 good ones. With the shaking sensor: 35 of 37, and 20 of 216. On smooth slopes it doubts 0 of 423. The 15 was chosen on these same runs. The simulation knows the true arm angle; the real program only counts motor time, so it will do a little worse. The rest angle alone is no proof: a good dart on a 20 degree slope reads the same.

## Soil, line and leg motor
- Lawn, loam, dug bed, sand, mud, all level: 4.7 360 of 360, 4.8 120 of 120.
- **The line must be loose.** Pull of 1 newton: 20 of 20. With 2 or 3 newtons: 0 of 40, and at 3 newtons the program even calls it upright. The same with 4.7.
- **The leg has little to spare** (`fig_leg.png`). It is needed on the back, about 37 of 100 landings. By hand it needs 0.138 N m on the level. The design papers give the motor 0.21 N m (worked out from the current, never measured). In 4.8 the leg may push for 3 s before it counts as stuck (4.7: 1.5 s). Motor 30 % weaker: 30 of 30 on level ground (4.7: 0 of 30), but 0 of 20 on 15 degrees with the nose uphill. 35 % weaker: 0 of 30. With 2.5 s only 8 of 30, so 3 s is the shortest that works. A normal motor fails only at 6.5 V and cold.

## Can we believe it?
**Checked and right:** sliding against the formula, no energy from nowhere, resting positions, weights and shapes, leg force by hand. Smaller time steps and a harder working solver give the same on smooth ground. On bumps, and across 20 degrees, single runs change: trust those numbers to about 15 points.

**Do not trust:** slopes above 20 degrees (friction is assumed: 0.6 loam, 0.5 sand); how the drills bite (a simple guess, so "drilled in" is weaker than "upright"); grass, roots and sticky clay (not in it); soil giving way under the body; the motor's real force. It was never compared with a real dart.

## Not solved
Slopes of 20 degrees across, and everything steeper: it slides or rolls away. Clods, furrows, a wall at the tail. The false "upright" on rough ground. On slopes above 5 degrees the program can say "tail is up" although the drills are in: a try to mend that hid real cases, so it was taken out again.

## What we may say
"In our computer simulation the dart stands up and drills in on smooth ground that is level or slopes by up to 15 degrees. We have not tested this with a real dart yet." **Not:** "on any ground" or "in every landing".

## Test this first
The board test in `testkit/protocols/T3_righting.md`: board of 60 cm with a doormat, dart on its side, nose downhill, line loose, ten tries with the upper end 5 cm up, ten with 10 cm. The simulation says 10 of 10 both times.

**Run it again:** `fw/build.sh` (makes both programs), `node run_ground.mjs RUNS 0 1`, `python3 summarize_ground.py RUNS` (writes `ground_check.json`), `python3 proof.py RUNS` (the extra proof), `figures.py`, `validate.mjs` for the checks, `node trace.mjs T.json` and `strips.py T.json fig_why.png` for the pictures.
