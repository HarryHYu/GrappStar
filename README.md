# GrappStar

GrappStar is a student's design for a rover that is meant to pull itself out when its wheels spin. A launcher on the rover throws a small dart on a thin line; the dart should land,
turn itself upright and screw two drills into the ground. The rover then winches itself toward the dart, the dart unscrews, and the line brings it home for the next throw.

> **Honest state, 24 December 2026: nothing has been thrown, drilled or pulled yet.** Every number on this page is calculated. The launcher is not printed yet. A plastic test
> build of the dart is printed, but not put together. What is real so far: a plastic print of the dart before this one, motors running on a breadboard, and radio and cable tests of
> the bare circuit boards.
>
> **What our own sums say today:** the present machine cannot free a small rover from sand. It is a test bench for the idea, not a rescue tool ([the report, first page](docs/report/GrappStar_Report.md)).

**Short of time?** One minute: the pictures and films on this page. Five minutes: the summary of the [report](docs/report/GrappStar_Report.md). Worried about safety: [the page for a parent](docs/safety/FOR_A_PARENT.md). Want to build it: read [Safety](#safety) and [Licence](#licence) first.

![The launcher with the dart in place, a picture made by the computer from the drawings, not a photograph](docs/media/hero.jpg)

*Made by the computer from the real drawings, not a photograph. The rail stands at 34 degrees. One car wiper motor does all the work.*

## How it should work

None of these five steps has been done with real parts.

1. **Draw.** The wiper motor turns forward and pulls a sled back against one, two or three springs, in small steps.
2. **Throw.** A person gives the order. A gear comes to a gap without teeth, the sled is free, and the springs throw the dart. The line runs out behind it.
3. **Dig in.** A leg swings out and turns the dart upright. Then two arms swing down, and their drills screw into the ground. The drills turn opposite ways, so their twist cancels.
4. **Pull.** The same motor turns backward and winds in the line. Once the dart's arms are all the way down they press on solid stops in its frame, so no small motor has to hold the load.
5. **Come home.** The drills unscrew, the arms fold up, and the winch pulls the dart back into the launcher.

| The dart, turned round once | The dart, taken apart |
|---|---|
| ![The dart turning, a picture made by the computer](docs/media/dart_turning.webp) | ![All parts of the dart, one above the other, a picture made by the computer](docs/media/dart_exploded.jpg) |

![The three positions of the dart: folded as it flies, the leg turns it upright, drills down.](docs/report/fig/fig03_dart_steps.jpg)

## Films

Computer pictures from the drawings, not camera films. The movements are calculated, and in real soil they may not happen.

| Turning upright | Drilling in |
|---|---|
| [![A computer picture of the dart turning itself upright](docs/media/film/d_righting2.jpg)](docs/media/film/d_righting2.mp4) | [![A computer picture of the dart with its drills going into the soil](docs/media/film/e_drills2.jpg)](docs/media/film/e_drills2.mp4) |

Click a picture for its film (6 seconds). The whole story in about a minute: [cut60.mp4](docs/media/film/cut60.mp4) (15 MB).

## The numbers

None of these was measured on the present machine.

| What | Value | Where it comes from |
|---|---|---|
| Dart | 160 mm long, 255 g | calculated from the drawing |
| Launcher with motor and electronics | about 6 kg, with battery and dart about 6.6 kg, on a plate of 24 x 28 cm | calculated, the motor's weight is a guess |
| Throw with 1, 2 or 3 springs, launcher on the rover | about 1.7, 3.5 or 4.8 m | calculated, the springs were never measured |
| Energy with 3 springs | about 14.8 J in the springs, 6.7 J in the dart at 7.2 m/s | calculated |
| Turns itself upright | on smooth ground, level or sloping by up to 15 degrees: after 1409 of 1410 landings. On 20 degrees: 207 of 240. On clods, in furrows and against walls it fails more often | simulated with dart program 4.8, not tested with a real dart yet |
| Time to drill in | 9 to 15 seconds | calculated |
| Hold in settled, moist garden soil | about 38 N (4 kg on a luggage scale), likely 20 to 60 N, **only with the drills all the way in**. At the depth they are expected to reach: 2 or 10 N | calculated by two sums, never tested |
| Hold in a freshly dug garden bed | about 17 N, likely 10 to 28 N | calculated, only if the drills get in (open question) |
| Hold in damp sand | about 14 N, likely 8 to 25 N | calculated, only if the drills get in (open question) |
| Hold in dry sand | about 6 N, likely 3 to 14 N | calculated, only if the drills get in (open question) |
| Hard dry ground, gravel | unknown, the drills may not go in | |
| Pull limit in the program | 40 N normally, 50 N at most | set by us |
| Pull that tips a 5 kg rover with a wheel base of 30 cm onto its nose | about 27 N | calculated |

**First the drills must get in.** Calculated, never tested. The hold counts only if the drills get into the ground, and the first 2 cm are the open question: by two sums the drill passes them in about 15 to 25 of 100 settled garden soils with a gentle pull, in 40 to 80 of 100 freshly dug beds and in over 90 of 100 damp sands. The 38 N are for drills about 5 cm deep. Where they really stop, only 6 to 8 of 100 settled soils hold that much, 14 to 42 if the top 2 cm are firm. (Corrected on 24 December with turning tests by others.) A test of 20 minutes by hand decides it.

**What the hold would mean.** On a 30 degree slope with wheels that roll freely but do not push, 38 N moves about 5 to 6 kg, rover and launcher together. The launcher alone weighs about that much.
The line also pulls high up, 55 cm above the ground, so a light rover can fall onto its nose before the anchor lets go, and the program does not notice it
([launcher and rover as one machine](docs/rover/ROVER_FIT.md)). So today this is a demonstrator and a measuring tool, not a rescue product. It can help a rover whose own wheels still do
most of the work. The next version needs less weight and a stronger hold: [study of the next version](docs/next_version/NEXT_VERSION.md).

The sums and their weak points are in the [report](docs/report/GrappStar_Report.md). How the hold was worked out: [kedge/soil/SOIL_CHECK.md](kedge/soil/SOIL_CHECK.md).

## Others did this before

- **Resettable Land Anchor Launcher (2025),** a university team working with NASA ([paper](https://doi.org/10.1109/ICRA55743.2025.11128100)). A spring launcher on a small rover
  throws a 250 g plough on a line, and the rover winches itself along. They built it and **measured** 75 N on average (five level pulls, 58 to 90 N; each is the highest force during up to 60 cm of pulling, after a first 60 cm of dragging to bury it), in dry unprepared beach sand. In dry sand that is far better than our calculated 6 N.
- **Remote Anchoring Module, Tethers Unlimited** ([US patent application 2017/0121927](https://patents.google.com/patent/US20170121927A1/en)). A launched anchor on a line that turns upright and drills itself in. The application was abandoned.
- **Rocket thrown ground anchor for armoured vehicles** ([US patent 3,828,497, 1974](https://patents.google.com/patent/US3828497A/en), expired). It rights itself when the line is pulled and digs in, and the vehicle winches itself out.

So the basic idea is not new, and we do not claim it.

This project puts known ideas together in a small printed machine whose anchor screws itself out again and is wound home. More relatives, also ways out of the sand that need no anchor, are in section 2 of the
[report](docs/report/GrappStar_Report.md). We searched the web, not a patent office, so there may be others.

## Safety

- **This is not a toy.** Three drawn springs hold about 15 J, and the dart has two sharp drills. A hit can blind somebody, and safety glasses do not stop it.
- Nobody stands in front of the launcher, ever. Safety glasses for everybody from the moment a spring goes on. An adult is there for every shot. The real dart never flies without its line.
- No pull with the winch on a rover before the tipping test on the [mounting sheet](docs/rover/MOUNTING_SHEET.pdf).
- Once the springs are drawn there is no way back: only a shot empties the launcher.
- **The law must be checked.** In some places a device that throws something with a spring can count as a weapon. Ask the responsible police office in writing before any spring goes on. We have not settled this ourselves.
- Unplug the battery before you touch or move a wire. Never charge lithium cells without somebody in the room.
- Read before the test day: test day cards for shots [by hand](docs/safety/TEST_DAY_CARD_HAND.md) and [with the motor](docs/safety/TEST_DAY_CARD_MOTOR.md), [emergency card](docs/safety/EMERGENCY_CARD.md), [battery card](docs/safety/BATTERY_CARD.md),
  [risk assessment](docs/safety/RISK_ASSESSMENT.md) (a draft that an adult has to check) and [what can go wrong inside the machine](docs/safety/HAZARD_ANALYSIS.md).

## What is in which folder

| Folder | What |
|---|---|
| [docs/build](docs/build) | how to build it: begin with [START_HERE](docs/build/START_HERE.md); wiring; test plan |
| [docs/report](docs/report) | the engineering report, with a source for its numbers |
| [docs/safety](docs/safety), [docs/rover](docs/rover) | cards and forms for the test days; how the launcher stands on the rover, and when it falls over |
| [docs/learn](docs/learn) | the whole machine explained, with every sum done by hand and questions to test yourself; and [the strongest argument against it](docs/learn/AGAINST.md) |
| [docs/review](docs/review) | independent checks: the physics worked out a second time, and a reader who tried to follow the building sheets |
| [docs/next_version](docs/next_version) | studies and small tests for the next version. Which paper counts today: [the map](docs/next_version/README.md) |
| [docs/media](docs/media), [site](site) | sources of the pictures and films; a website, still being made |
| [docs/classpack](docs/classpack) | sheets for a school lesson |
| [testkit](testkit) | ten tests with things found at home, sheets to print, and a program that compares the results with the predictions |
| [base](base) | the launcher. Printing files: [base/print_sets](base/print_sets) (few big plates) or [base/stages](base/stages) (small steps, each with a test). How it works: [base/spec/D51.md](base/spec/D51.md) |
| [kedge](kedge) | the dart, called KEDGE. Printing files and building sheets: [kedge/pack_v37](kedge/pack_v37). Everything there with a lower number than 37 is an older dart |
| [firmware](firmware) | the programs of the two small circuit boards, with wiring and bench tests |
| [jetson](jetson) | the program of the rover's computer: cameras, aiming, the mission, the web page for the operator |
| [systest](systest) | plays whole missions with all three programs against simulated machines |
| [render](render) | an animation of an older version, made in November |
| `review`, `knowledge`, `originals` | history: old reviews, plans and source files. They describe older machines and older hopes, not this one |

**About the numbers in the names.** The present dart is v37. The present launcher is D65: that is the number of the latest change of its shape. Its idea (one motor, and the direction picks the job)
is decision D51, so its files still carry "d51" in their names. What changed when: [docs/LOG.md](docs/LOG.md).

## Build it

**Read this first:** no licence has been chosen, so you may look but not copy or build from these files yet (see [Licence](#licence)). And the law on spring launchers is not settled (see [Safety](#safety)).

You need a 3D printer with a bed of 256 mm, PLA, PPA-CF, PETG and TPU, a 12 V car wiper motor, pull springs, two one-way bearings and hobby electronics. The parts are worth about
A$956 in shops (our own price list of December 2026, not published). One kind of screw is used everywhere: M3 x 8.

1. Read [docs/build/START_HERE.md](docs/build/START_HERE.md): what to print, in which order, and what to test before the next step.
2. Dart: the sheet with pictures, [KEDGE_v37_build_in_pictures.pdf](kedge/pack_v37/KEDGE_v37_build_in_pictures.pdf).
3. Launcher: [BOOK_1_launcher_by_hand.pdf](base/print_sets/BOOK_1_launcher_by_hand.pdf), turned by a hand crank, two pages for every plate, then [HOW_TO_BUILD_2_motor_side.pdf](base/print_sets/HOW_TO_BUILD_2_motor_side.pdf).
4. Wires: [ELECTRONICS_BUILD.pdf](docs/build/ELECTRONICS_BUILD.pdf). Tests, from the table to the garden: [TEST_PLAN.md](docs/build/TEST_PLAN.md).
5. Measure. Three tests need no machine at all, only a luggage scale, a wooden stick and a jar: [testkit](testkit/README.md).

What was guessed because nobody could measure it yet: [the launcher's list](base/spec/ASSUMPTIONS.md), and for the dart the list near the end of [V37_PROGRESS.md](kedge/V37_PROGRESS.md).

The whole repository is more than 5 GB, because the drawings of old versions are in it. These lines get only what a builder needs, about 100 MB. Keep `-b dart-v1`: without it you get an older state of the project:

```bash
git clone -b dart-v1 --filter=blob:none --sparse <address of this page> grappstar
cd grappstar
git sparse-checkout set docs base/spec base/print_sets base/stages base/out/d51/physics kedge/pack_v37 kedge/soil kedge/fw firmware jetson systest scripts testkit
```

## Try it without any hardware

```bash
cd jetson
python3 -m pip install -r requirements.txt opencv-python-headless
python3 -m grappstar serve --sim
```

Open http://localhost:8080. You can play a whole mission on the operator's page, against a simulated launcher, dart and cameras.

## Run the tests

| What | Command | Time |
|---|---|---|
| Program of the launcher | `sh firmware/base/test/run_tests.sh` | about 3 minutes |
| Program of the dart | `sh firmware/dart/test/run_tests.sh` | a few minutes |
| Program of the rover's computer | `cd jetson && python3 -m pytest -q` | about 15 minutes |
| Whole missions, all three programs together | `sh systest/batch.sh 2` | about 40 minutes |
| All of these and the drawing tools | `scripts/check_all.sh` | about 75 minutes |

The small copy above was tried with the upper two rows and with the simulator; the last row needs the whole repository. They need Linux or a Mac with Python 3 and a C++ compiler (g++), and take longer on a busy computer. On 23 December 23 of 23 simulated missions passed. They ran with launcher program 3.0.8 and dart program 4.7; when one of them changes, run them again. A passed test shows that the programs do what
their tests ask. It does not show that the machine works.

The drawings are programs too. `kedge/run_all37.sh` makes the dart again (about 65 minutes, up to 11 GB of memory), `bash base/run_all.sh d51` the launcher (about an hour). Both need the
Python packages in `kedge/requirements.txt`. The launcher's sizes are in `base/spec/params.py`, the dart's gaps in the table `FIT` in `kedge/kedge_v37.py`.

## How an AI tool was used

Most of the drawings, programs, simulations, checks and texts were made with an AI tool, Claude, under the direction of a student. The student set the goals, chose between the designs,
and does the printing, the wiring and the testing by hand. The reviews of the drawings were mostly made by the same tool, so they can share its blind spots. One example: two motors were
drawn turned by a quarter turn. The computer's checks passed, and only photographs of the real motors showed the mistake. And the springs were counted too strong until the physics was worked out a second time from the start. That is why real tests count more here than any table.

## Licence

No licence has been chosen yet. Until there is one, normal copyright counts: you may look at it, but nobody has permission to copy, change or sell it. The 3D library three.js, in
`kedge/vendor` and `base/tools/web/vendor`, belongs to its authors and keeps its own licence (MIT).
