# Which rope limit? (calculated)

29 December 2026. **CALCULATED with a finite element program; nothing was loaded or broken.** Factor = strength / stress. Under 1 (bold) breaks. Both drills holding; **if one drill holds alone, halve every arm and drill factor.** Dry, at room temperature. Frame pulled straight is left out: factor 6 or more, PLA too (at 40 N).

## The limit I would sign: **25 N (2.5 kg)** for the black dart, **20 N (2 kg)** for the plain plastic one
- At 40 N the black arm stands at 1.08 with careful values: no reserve (the finer mesh alone moved stresses by up to 10 %), and with one drill holding it is 0.54, broken. At 25 N it is 1.7 (one drill alone 0.87, data sheet 1.6).
- At 30 N the arm is 1.45 and one drill alone 0.72: too thin for a part that gives no warning. Plain PLA at 30 N is under 1 (0.94) at the arm.
- The hang test ([testkit/hang_test](../../testkit/hang_test/hang_test.pdf)) settles it for a few cents. If a black arm holds 6 L, 4 kg can stay.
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

## Decided
**Decided: the lower stop holds until the hang test is done.** It stands beside the 4 kg in `testkit/protocols/T2_pull_out.md`, `kedge/DART_PULLTEST.md`, `testkit/README.md` and `docs/test_runs/FORCE_LIMITS.md`; no program was changed. The 5 kg drill test on the run sheet is now this hang test.
