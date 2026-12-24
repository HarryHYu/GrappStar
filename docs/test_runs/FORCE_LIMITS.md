# All pull limits, programs and papers, one line each

24 December 2026. Read from the code and the papers. No limit was changed. Every number is calculated or set by us, none is
measured. 1 kg on the luggage scale is about 9.8 N.

## Programs

| Limit | N | kg | Where |
|---|---|---|---|
| Launcher: pull limit if none is sent (`reel`, `tow`) | 40 | 4.1 | `config.h` `limitN` (`params` `TENSION_TOW_LIMIT_N`) |
| Launcher: the most any command may ask | 50 | 5.1 | `config.h` `limitMaxN` |
| Launcher: with the dart close (carriage pushed back) | lower than 40 under 2 m of line | | `base_logic.h` `towCapN` |
| Launcher: coming home, last 1.5 m | 20 | 2.0 | `config.h` `approachN` |
| Launcher: gentle wind-in, default and most | 6 and 12 | 0.6 and 1.2 | `config.h` `creepMaxN`, `creepMaxNCap` |
| Launcher: winding in by hand (jog) | 10 | 1.0 | `config.h` `jogMaxN` |
| Rover: tow limit (page: 1 to 50) | 40 | 4.1 | `mission.py` `tow_limit_n` |
| Rover: while the tipping test is missing | 15 | 1.5 | `untested_tow_n` |
| Rover: after the tipping test | two thirds of the tipping pull | | `TIP_SHARE` |
| Rover: check pull | 15 | 1.5 | `check_n` |
| Rover: dart not surely in, or arms not down | 5 | 0.5 | `gentle_pull_n` |
| Rover: rope while the dart drills | 2.5, first 8 cm 4 | 0.25, 0.4 | `drag_in_max_n`, `RUN_UP_N` |
| Rover: coming home | 20 (5 if the arms may be out) | 2.0 (0.5) | `retrieve_limit_n` |
| Dart program | none: it cannot feel a pull | | |

## Papers

| Limit | N | kg | Where |
|---|---|---|---|
| Hand pull of the strong black dart, drills in | 39 | 4 | `FIRST_REAL_PULL.pdf`, `T2_pull_out`, `testkit/README.md` |
| Hand pull of the PLA dart | 39 | 4 | `T2_pull_out`, the report |
| Steps of the first real pull | 5, 15, 29, 39 | 0.5, 1.5, 3, 4 | `FIRST_REAL_PULL.pdf` |
| Arms not down on their stops | 5 | 0.5 | `T1`, `T2`, `testkit/README.md` |
| Rope while the dart drills, by hand | 2 to 3 | 0.2 to 0.3 | `TEST_PLAN.md`, `T1`, `START_HERE.md` |
| First winch pulls | 80 % of your own measurement, never over 40 | 4.1 | `TEST_PLAN.md` part B |
| Winch pulls with both together | 15, 25, then your limit | 1.5, 2.5 | `TEST_PLAN.md` C5 |
| On the rover | two thirds of tipping, never over 40 | 4.1 | `MOUNTING_SHEET.pdf`, `TEST_PLAN.md` |
| Risk sheets | 40, "only the program keeps it" | 4.1 | `RISK_ASSESSMENT.md`, `HAZARD_ANALYSIS.md` |

## Do they agree?

| | |
|---|---|
| 5 N when the arms are not down | **yes** |
| Rope while drilling, 2 to 3 N | **yes**, except the program's first 8 cm at 4 N |
| Check pull 15 N, the 1.5 kg step of the card | **yes**, but the card looks at the stick there (one drill alone) and the program cannot |
| The hardest pull | **no** |

**The one real disagreement.** The papers stop this dart at 4 kg (39 N). The winch pulls 40 N (4.1 kg) as it is set, and the
rover's page lets a student type up to 50 N (5.1 kg). The launcher's pull is worked out from the motor current and has never been
compared with a scale, so the true pull may be more. `TEST_PLAN.md` asks for 80 % of your own measurement, but no program knows
that number unless a person types it.

**Proposed, not done:** until the dart has held 4 kg by hand and the launcher's pull is calibrated, set the rover's tow limit to
80 % of the hand result (31 N after a full 4 kg), and do not let the page go over 39 N. The launcher program stays as it is.

A sliding dart at 25 N (an open point in `HARD_GROUND.md`) is inside both limits: no limit protects against it. Watch the dart.
