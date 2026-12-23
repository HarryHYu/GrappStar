# GrappStar

A rover fires an anchor dart (KEDGE) on a rope. The dart films its flight, lands, turns itself upright with a leg, swings two drills down and screws
itself into the ground. The rover pulls itself out against it, then the dart lets go and is wound home.

**Start with `docs/build/START_HERE.pdf`**: what to print first, what to test, what to send back.

## The two machines

| | Dart (KEDGE v37) | Base (D55) |
|---|---|---|
| What it is | 160 mm long, 255 g, printed frame that carries all the load, covers that slide on, soft nose, 5 screws, no glue | one 12 V wiper motor for everything: turning forward it draws and fires the springs, turning backward it winds the rope |
| Numbers | 75 N design pull; should hold about 4 kg in settled garden soil and half a kilogram in dry sand (calculated, a pull test decides) | about 2.0, 4.4 or 6.0 m with 1, 2 or 3 springs, rail fixed at 34 deg, pulls 50 N at most |
| State, 22 Dec 2026 | finished and checked on the computer, test prints next | split into stages 0 to 5, each with its own print files and sheet |
| Print files | `kedge/pack_v37` | `base/stages` |
| How to build it | `KEDGE_v37_run_sheet.pdf` in the same folder | the PDF in each stage's folder |
| What was guessed | end of `kedge/V37_PROGRESS.md` | `base/spec/ASSUMPTIONS.md` |
| Program on its board | `firmware/dart` (v4.6) | `firmware/base` (base-3.0.3) |

Nothing has to be bought. Nothing of this version has run on real parts yet: every number above comes from drawings and calculations.

## Look at it

- Dart in 3D: https://claude.ai/artifact/Sqt8tF67veTYfxQjUFTZ5f
- The whole mission on any computer, against a simulated base, dart and cameras: `cd jetson && python3 -m grappstar serve --sim`, then open
  http://localhost:8080

## Where things are

| Path | What |
|---|---|
| `docs/build/` | START_HERE, the electronics guide (every wire), the big build guide, first tests (`TEST_PLAN.md`), the rover's electrical system |
| `docs/LOG.md` | what changed when, and why |
| `kedge/` | the dart: generator `kedge_v37.py`, checks, print pack. `kedge/CLAUDE.md` is the full handover |
| `base/spec/` | the base: every number in `params.py`, decisions in `DECISIONS.md` (now D53 to D55), mechanism in `D51.md` |
| `base/cad/`, `base/tools/`, `base/physics/` | base parts, checks and print packs, flight and motor models |
| `firmware/` | programs of the two boards, wiring, bench tests, tests that run on a PC |
| `jetson/` | the rover's computer: video, aiming, mission, operator web page |
| `systest/` | the real programs of all three run together against simulated machines |
| `originals/`, `kedge/measurements.pdf` | source files and photos, untouched |

## Rebuild and test

```bash
scripts/check_all.sh
```

```bash
cd kedge && ./run_all37.sh
```

```bash
cd base && JOBS=3 AUDIT_ARGS="--global-refine" bash run_all.sh d51
```

The dart takes about 65 minutes and up to 11 GB of memory. A changed number for the base goes into `base/spec/params.py`, for the dart's gaps into the table
`FIT` in `kedge/kedge_v37.py`.

## Rules

- Battery unplugged before any wire moves. On the dart never the ON plug and the USB cable together.
- Nothing is fired without the rope tied on, and nobody stands in front of a drawn launcher.
- Every change of a shape goes through the collision check before anybody prints it.
- Only parts already in hand.

Older versions: `docs/README_dec2026_old.md` (bases D50 to D52), `docs/README_sep2026.md`, branch `archive/d50-final`.
