# Which rope limit? (calculated)

29 December 2026. **CALCULATED with a finite element program; nothing was loaded or broken.** Factor = strength / stress. Under 1 (bold) breaks. Both drills holding; **if one drill holds alone, halve every arm and drill factor.** Dry, at room temperature. Frame pulled straight is left out: factor 6 or more, PLA too (at 40 N).

## The limit I would sign: **25 N (2.5 kg)** for the black dart, **20 N (2 kg)** for the plain plastic one
- At 40 N the black arm stands at 1.08 with careful values: no reserve (the finer mesh alone moved stresses by up to 10 %), and with one drill holding it is 0.54, broken. At 25 N it is 1.7 (one drill alone 0.87, data sheet 1.6).
- At 30 N the arm is 1.45 and one drill alone 0.72: too thin for a part that gives no warning. Plain PLA at 30 N is under 1 (0.94) at the arm.
- The hang test ([testkit/hang_test](../../testkit/hang_test/hang_test.pdf)) settles it for a few cents. If a black arm holds 5.5 L, 4 kg can stay.
- The older rule "warm or damp: half" is not covered by this calculation; keeping it gives about 1.2 kg (judgement).

| rope | direction | part | black PPA-CF, careful 60 / 30 | black, data sheet | plain PLA, data sheet | what you see before it breaks (expected, not calculated) |
|---|---|---|---|---|---|---|
| 20 N (2 kg) | straight | Arm (tongue root) | 2.2 | 4.1 | 1.42 | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 20 N (2 kg) | 45 deg | Arm (tongue root) | 2.2 | 4.2 | 2.1 | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 20 N (2 kg) | straight | Drill (neck behind the sleeve) | 3.2 | 6.0 | 3.7 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 20 N (2 kg) | 45 deg | Drill (neck behind the sleeve) | 2.4 | 4.6 | 2.8 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 20 N (2 kg) | 45 deg | Frame (keel behind the front block) | 2.6 | 7.3 | 1.68 | the keel bows; PLA: a pale line before it cracks; black: little warning |
| 25 N (2.5 kg) | straight | Arm (tongue root) | 1.74 | 3.3 | 1.13 | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 25 N (2.5 kg) | 45 deg | Arm (tongue root) | 1.79 | 3.4 | 1.66 | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 25 N (2.5 kg) | straight | Drill (neck behind the sleeve) | 2.5 | 4.8 | 2.9 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 25 N (2.5 kg) | 45 deg | Drill (neck behind the sleeve) | 1.92 | 3.7 | 2.2 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 25 N (2.5 kg) | 45 deg | Frame (keel behind the front block) | 2.1 | 5.8 | 1.34 | the keel bows; PLA: a pale line before it cracks; black: little warning |
| 30 N (3 kg) | straight | Arm (tongue root) | 1.45 | 2.7 | **0.94** | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 30 N (3 kg) | 45 deg | Arm (tongue root) | 1.49 | 2.8 | 1.39 | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 30 N (3 kg) | straight | Drill (neck behind the sleeve) | 2.1 | 4.0 | 2.5 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 30 N (3 kg) | 45 deg | Drill (neck behind the sleeve) | 1.60 | 3.1 | 1.87 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 30 N (3 kg) | 45 deg | Frame (keel behind the front block) | 1.73 | 4.9 | 1.12 | the keel bows; PLA: a pale line before it cracks; black: little warning |
| 40 N (4 kg) | straight | Arm (tongue root) | 1.09 | 2.1 | **0.71** | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 40 N (4 kg) | 45 deg | Arm (tongue root) | 1.12 | 2.1 | 1.04 | black: nearly nothing, a sharp crack; the tongues are hidden inside the drill. The drill tip hangs lower or wobbles more. PLA: a pale line at the root |
| 40 N (4 kg) | straight | Drill (neck behind the sleeve) | 1.58 | 3.0 | 1.84 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 40 N (4 kg) | 45 deg | Drill (neck behind the sleeve) | 1.20 | 2.3 | 1.40 | black: nothing, it snaps straight across (between layers). PLA: maybe a pale ring |
| 40 N (4 kg) | 45 deg | Frame (keel behind the front block) | 1.30 | 3.6 | **0.84** | the keel bows; PLA: a pale line before it cracks; black: little warning |

**An existing test instruction loads more than this calculation says the arm takes:** `kedge/round37.py` line 81 asks for 5 kg on one black arm; forecast of the break here is 2.9 kg (careful) to 5.5 kg (data sheet). Its "2 times" was a sum for the drill's sleeve, not for the tongues.

## Files on dart-v1 that give 40 N or 4 kg as the dart's limit (none changed)
| path : line | sentence now | new sentence |
|---|---|---|
| `docs/NUMBERS.md`:21 | Pull limit in the program: **40 N, at most 50 N** | Pull limit in the program: **25 N, at most 25 N** (with the dart's drills in the ground) |
| `docs/NUMBERS.md`:56 | strong dart, drills in the ground: 4 kg | 2.5 kg |
| `docs/README_long.md`:93 | 40 N normally, 50 N at most | 25 N, never more with the drills in the ground |
| `docs/build/TEST_NUMBERS.md`:15, 16 | Stop: PLA dart **4 kg**; strong black dart **4 kg** | PLA **2 kg**; black **2.5 kg** |
| `docs/build/TEST_PLAN.md`:35 | never over 40 N for the first pulls | never over 25 N (PLA dart 20 N) |
| `testkit/protocols/T2_pull_out.md`:5, 22, 54 | 4 kg on PLA, 4 kg on the strong dart. Never more. | 2 kg on PLA, 2.5 kg on the strong dart. Never more. |
| `testkit/README.md`:50, 56, 122, 155 | PLA only up to 4 kg; strong dart never over 4 kg too | PLA never over 2 kg; strong dart never over 2.5 kg |
| `kedge/DART_PULLTEST.md`:98 | the scale reaches **4 kg (about 40 N), black or plastic dart**: stop there | the scale reaches **2.5 kg (black) or 2 kg (plain plastic)**: stop there |
| `docs/test_runs/FORCE_LIMITS.md`:6, 50 | one limit, 4 kg (40 N), for as long as the dart's drills are in the ground | one limit, 2.5 kg (25 N) |
| `docs/safety/THE_25_FACTS.md`:20, 21 | stop at 4 kg; winch stops at 40 N, never over 50 N | stop at 2.5 kg (plain 2 kg); winch stops at 25 N |
| `docs/safety/RISK_ASSESSMENT.md`:20 | Pull limit 40 N | Pull limit 25 N |
| `docs/report/GrappStar_Report.md`:89, 285 | program stops at 40 N, at 50 N at most; PLA and black may be pulled with 4 kg | stops at 25 N; PLA 2 kg, black 2.5 kg |
| `kedge/round11/socket/SOCKET.md`:42 | The pull limit stays 4 kg, warm or damp 2 kg. | The pull limit is 2.5 kg (the arm's tongues, not the sleeve, set it). |
| `base/spec/params.py`:466 (and `firmware/base/grappstar_base/params_gen.h`:85, 86, made from it) | tow_limit_n=40.0, tow_limit_max_n=50.0 | tow_limit_n=25.0, tow_limit_max_n=25.0 |
| `base/spec/params.py`:252, 253 | tow_limit_n=50.0, max 55.0 | 25.0, 25.0 |
| `base/spec/D51.md`:146, 156; `base/spec/DECISIONS.md` D51d | 40 N, never over 50 | 25 N |

The rover program's own limit (`jetson/grappstar`, `--tow-limit`) and every page, PDF and film text made from these also carry it. All lines found by a word search are in [rope_limit_mentions.txt](rope_limit_mentions.txt) (it also catches lines that are not limits). `kedge/DART_PULLTEST.md`:72, the 40 N test of the rope post on a PLA frame, loads the post only and can stay.
