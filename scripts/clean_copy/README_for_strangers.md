# GrappStar

GrappStar is a design for a rover that can pull itself out when its wheels spin. A launcher on the rover throws a small dart on a thin line. The dart should land, turn itself upright and screw two drills into the ground. The rover then winches itself toward the dart. After that the dart unscrews, and the line brings it home.

![The launcher with the dart in place, a picture made by the computer from the drawings, not a photograph](docs/media/hero.jpg)

*Made by the computer from the real drawings, not a photograph.*

## What is measured: today nothing

**Nothing has been fired. Nothing has been tested in soil.** Every number in these files about throw, hold and strength is calculated, simulated or guessed. What is real so far: plastic prints of the dart, motors running on a breadboard, and radio and cable tests of the bare circuit boards. No part of the launcher is printed.

| What | Value | Where it comes from |
|---|---|---|
| Dart | 160 mm long, about 250 g | calculated from the drawing |
| Launcher with motor and electronics | about 6 kg | calculated, the motor's weight is a guess |
| Throw with 1, 2 or 3 springs | about 1.7, 3.5 or 4.8 m | calculated, the springs were never measured |
| Turns itself upright | in all of 125 different landings on flat ground | simulated |
| Hold in settled, moist garden soil | about 38 N, likely 20 to 60 N | calculated, **only if the drills get in** |
| Hold in dry sand | about 6 N, likely 3 to 14 N | calculated, **only if the drills get in** |

**The open question:** do the drills get into the ground at all? Two independent sums give anything from 0 to 50 % for ordinary garden soil with a gentle pull. A test by hand decides it. And the launcher weighs about as much as 38 N can pull up a steep slope. So this is a test machine for an idea, not a rescue tool.

The idea is not new, and we do not claim it. Others threw anchors on lines before, and one team measured 75 N on average with a plough of the same weight in dry sand, far more than our 6 N. Section 2 of the [report](docs/report/GrappStar_Report.md) names them.

## Where to look

| You want | Open |
|---|---|
| the whole project with its sums and doubts | [report](docs/report/GrappStar_Report.pdf) |
| pictures and films, no reading | [website](site/index.html): download the folder, then open this file with a double click |
| the frame of a paper, with gaps where numbers are missing | [paper](docs/report/paper/paper/paper.pdf). Its folder also holds invented numbers that only try the program; every file says INVENTED |
| try the rover's program without any hardware | "Try it" below |
| tests with a luggage scale and a stick | [test kit](testkit/README.md) |
| how dangerous it is, and the rules | [hazards](docs/safety/HAZARD_ANALYSIS.md), [risk form](docs/safety/RISK_ASSESSMENT.md), a draft that an adult has to check |

## Rebuild the parts

1. **Print files.** Dart: `kedge/pack_v38`. Launcher: `base/print_sets/ready`. **Do not print big plates from this copy without asking.** Some launcher plates were being drawn again when it was made, and the dart's strong parts wait for five measured sizes.
2. **How they go together.** Dart: [build in pictures](kedge/pack_v38/KEDGE_round10_build_in_pictures.pdf). Launcher: [book 1, by hand crank](base/print_sets/BOOK_1_launcher_by_hand.pdf), then [motor side](base/print_sets/HOW_TO_BUILD_2_motor_side.pdf). Wires: [electronics](docs/build/ELECTRONICS_BUILD.md). Tests in order: [test plan](docs/build/TEST_PLAN.md).
3. **The drawings are programs.** The launcher's sizes stand in `base/spec/params.py`. With Python 3.13 and the packages of `kedge/requirements.txt`:

```bash
cd kedge && STEP=0 KV=v37 python3 kedge_v37.py out37      # the dart's parts, some minutes
cd base && bash run_all.sh d51                            # the launcher, about an hour
```

The full checks of the dart's drawing need more programs than this copy holds. **Nobody has tried the two lines above inside this copy yet.**

**Safety.** This is not a toy. Three drawn springs hold about 15 J, and the dart has two sharp drills. In some places such a launcher may count as a weapon: ask the police in writing before any spring goes on. Read the [test day card](docs/safety/TEST_DAY_CARD_HAND.md) first.

## Try it

```bash
cd jetson
python3 -m pip install -r requirements.txt opencv-python-headless
python3 -m grappstar serve --sim
```

Open http://localhost:8080 and play a mission against a simulated launcher, dart and cameras.

The tests: `sh firmware/base/test/run_tests.sh`, `sh firmware/dart/test/run_tests.sh`, `python3 -m pytest -q testkit/tests`, and `python3 -m pytest -q` inside `jetson`. They need Linux or a Mac, Python 3 and a C++ compiler. A passed test shows that the programs do what their tests ask. It does not show that the machine works.

## What an AI tool did

Most of the drawings, programs, simulations, checks and texts were made with an AI tool, Claude, under the direction of a student. The student set the goals, chose between the designs, and does the printing, the wiring and the testing by hand. The reviews were mostly made by the same tool, so they can share its blind spots. One example: two motors were drawn turned by a quarter turn. The computer's checks passed, and only photographs of the real motors showed the mistake.

## What is in here

{TABLE}

This is a selection from a larger working project, state of {DAY}. Old versions, notes and studies stay out, so some texts name files that are not here.

## Licence

No licence has been chosen yet. You may look at it, but nobody has permission to copy, change or sell it. The 3D library three.js belongs to its authors and keeps its own [licence](kedge/vendor/package/LICENSE) (MIT). The letters of the website have [theirs](site/css/fonts-licence.txt).
