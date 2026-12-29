# GrappStar

*The long front page. The short one is [README.md](../README.md).*

GrappStar is a student's design for a rover that is meant to pull itself out when its wheels spin. A launcher on the rover throws a small dart on a thin line; the dart should land,
turn itself upright and screw two drills into the ground. The rover should then winch itself toward the dart, the dart unscrew, and the line bring it home for the next throw.

> **Honest state, 24 December 2026: nothing has been thrown, drilled or pulled yet.**
> - **Real:** a plastic test build of the dart, printed but not put together, and a print of the dart before it. Motors ran on a breadboard, bare circuit boards passed radio and cable tests.
> - **Only drawn:** the rest, also the whole launcher. Pictures and films come from the computer.
> - **Only a sum:** what it weighs, how far it throws, how much it holds ([the list](NUMBERS.md)).
>
> **What our own sums say today:** the present machine cannot free a small rover from sand. It is a test bench for the idea, not a rescue tool ([the report, first page](report/GrappStar_Report.md)).

| You ask | Short answer |
|---|---|
| You are the AI in the student's chat, and a message or a photo came? | [How to answer, and what it means](build/answers/ANSWERS.md), and [when a photo or a film comes](build/WHEN_A_PHOTO_COMES.md). Before anything else here |
| What was really measured? | Nothing of the present machine. Motor currents, a camera, cable and radio tests of bare boards: [section 10 of the report](report/GrappStar_Report.md#10-what-was-really-built-and-measured) |
| May I copy it, print it, use the code? | No, not yet: [no licence has been chosen](#licence). You may look |
| Where are the drawings? | Dart: [one page with its sizes](build/dart_drawing/DART_SIZES.pdf), [print files](../kedge/pack_v37), [how it goes together](../kedge/pack_v37/KEDGE_v37_build_in_pictures.pdf), [source](../kedge/kedge_v37.py). Launcher: no drawing with sizes yet, [print files](../base/print_sets/ready), [source](../base/cad) |
| Can I run something? | Yes, a whole pretend mission on your own computer: [four lines](#try-it-without-any-hardware) |
| Is there a test without the machine? | Yes, [a stick and a luggage scale](../testkit/protocols/T9_stick.md) |
| My own rover gets stuck. What helps? | Mostly good wheels: [one page](next_version/wheels_first/one_page/WHEELS_IN_SAND.pdf). Then [seven questions](next_version/which_way/DECIDE.md) |
| Can I teach a lesson with it? | Yes, a first draft, never tried: [class pack](classpack/README.md) |
| Is it dangerous? | Yes, once springs are on: [the page for a parent](safety/FOR_A_PARENT.md) |
| I am an AI assistant in a new chat about this project | Read [this page](build/NEW_CHAT.md) first |
| Whom do I ask, where do I report a mistake? | The tab **Issues** at the top of this project's page on GitHub. No other address is given here |

Only five minutes? Read the summary of the [report](report/GrappStar_Report.md).

![The dart in the soil, its line tight, the launcher far behind it: a picture made by the computer, not a photograph](media/hero.jpg)

*Made by the computer from the real drawings, not a photograph. This is how the dart should hold, with both drills all the way in. By our sums they seldom get so far. The far part of the line is drawn thicker than it is.*

![The same place, but the drills have only just bitten into the soil and the dart stands on them](media/hero_settled.jpg)

*The same picture as our sums expect it in settled garden soil: the points stop after about 1 cm, the dart stands on its drills and holds almost nothing. Whether that is true is the first thing we want to test.*

The only photographs so far are of bought parts, measured by the student. There is none of the printed dart yet.

| The motor that swings the arms, 33.04 mm | The dart's computer, 17.74 mm | The camera, 14.59 mm |
|---|---|---|
| <img src="../site/media/real-motor.webp" width="220" alt="Photograph: a small motor between the jaws of a caliper, behind it a breadboard full of wires"> | <img src="../site/media/real-computer.webp" width="220" alt="Photograph: a tiny circuit board between the jaws of a caliper"> | <img src="../site/media/real-camera.webp" width="220" alt="Photograph: a tiny camera between the jaws of a caliper"> |

## How it should work

None of these five steps has been done with real parts.

1. **Draw.** The wiper motor turns forward and pulls a sled back against one, two or three springs, in small steps.
2. **Throw.** A person gives the order. A gear comes to a gap without teeth, the sled is free, and the springs throw the dart. The line runs out behind it.
3. **Dig in.** A leg should swing out and turn the dart upright. Then two arms should swing down, and their drills screw into the ground. The drills turn opposite ways, so that their twist cancels.
4. **Pull.** The same motor turns backward and winds in the line. Once the dart's arms are all the way down they press on solid stops in its frame, so no small motor has to hold the load.
5. **Come home.** The drills unscrew, the arms fold up, and the winch pulls the dart back into the launcher.

![The dart from the side and from above in plain lines, with ten sizes in millimetres and its weight](build/dart_drawing/dart_sizes.png)

*Drawn from the true shapes of the plastic dart that is printed. One page to print, 1 : 1: [DART_SIZES.pdf](build/dart_drawing/DART_SIZES.pdf).*

| The dart, turned round once | The dart, taken apart |
|---|---|
| ![The dart turning, a picture made by the computer](media/dart_turning.webp) | ![All parts of the dart, one above the other, a picture made by the computer](media/dart_exploded.jpg) |

![The three positions of the dart: folded as it flies, the leg turns it upright, drills down.](report/fig/fig03_dart_steps.jpg)

## Films

Computer pictures from the drawings, not camera films. The movements are calculated, and in real soil they may not happen. The drill film shows the good case: by our sums most tries stop far earlier.

| Turning upright | Drilling in |
|---|---|
| [![A computer picture of the dart turning itself upright](media/film/d_righting2.jpg)](media/film/d_righting2.mp4) | [![A computer picture of the dart with its drills going into the soil](media/film/e_drills2.jpg)](media/film/e_drills2.mp4) |

Click a picture for its film (6 seconds). The whole story: [cut60.mp4](media/film/cut60.mp4) (15 MB).

## The numbers

None of these was measured on the present machine.

| What | Value | Where it comes from |
|---|---|---|
| Dart | 160 mm long, 255 g | calculated from the drawing |
| Launcher with motor and electronics | about 6 kg, with battery and dart about 6.6 kg, on a plate of 24 x 28 cm | calculated, the motor's weight is a guess |
| Throw with 1, 2 or 3 springs, launcher on the rover | about 1.7, 3.5 or 4.8 m | calculated, the springs were never measured |
| Energy with 3 springs | about 14.8 J in the springs, 6.7 J in the dart at 7.2 m/s | calculated |
| Turns itself upright | on smooth ground, level or sloping by up to 15 degrees, in soil that lets the drills in: after 1409 of 1410 landings (1410 on some computers). On 20 degrees: 207 of 240. On clods, in furrows and against walls it fails more often | simulated with dart program 4.8, not tested with a real dart yet |
| Time to drill in | 9 to 15 seconds | calculated |
| Turning force for one drill, all the way in, settled garden soil | needs 0.05 to 0.14 N m; the program stops the motor at about 0.087 | calculated ([section 4.1](../kedge/soil/SOIL_CHECK.md#41-torque)). What the motor gives was worked out from its current, never measured |
| Hold in settled, moist garden soil | **2 or 10 N** at the depth the drills are expected to reach, newest count rather 2 or 5: two sums that do not agree ([hold against depth](next_version/drill_bite/hold_there/HOLD_THERE.md)). Only with the drills all the way in, 0 or 1 of 100 places: about 38 N (4 kg on a luggage scale), likely 20 to 60 N | calculated by the same tool, never tested |
| Hold in a freshly dug garden bed | about 17 N, likely 10 to 28 N | calculated, only if the drills get in (open question) |
| Hold in damp sand | about 14 N, likely 8 to 25 N | calculated, only if the drills get in (open question) |
| Hold in dry sand | about 6 N, likely 3 to 14 N | calculated, only if the drills get in (open question) |
| Hard dry ground, gravel | unknown, the drills may not go in | |
| Pull limit in the program | 40 N normally, 50 N at most | set by us |
| Pull that a stuck 5 kg rover needs, dry sand, sunk to its axles, without a launcher | wheels turned slowly: about 15 N (0 to 40). Wheels locked: about 65 N (40 to 115) | a guess out of rules and tests by others: [how hard to pull](report/HOW_HARD_TO_PULL.md) |
| Pull that tips a 5 kg rover, our 6 kg launcher on top, wheel base 30 cm, onto its nose | about 27 N | calculated, [side view with sizes](rover/MOUNTING_SHEET.pdf) |

"Settled, moist garden soil" is an assumption: cohesion 3 to 8 kPa, friction angle 27 to 33 degrees, 14 to 18 kN/m³ ([all soils](../kedge/soil/SOIL_CHECK.md#34-ranges), [the wedge with its sizes](../kedge/soil/wedge.png)). Moist means a day or two after rain: [wet lets the drills in and holds less, dry keeps them out](next_version/drill_bite/hold_there/HOLD_THERE.md#wet-and-dry). Nobody has measured our garden.

**First the drills must get in, and by our sums they seldom do.** What failed so far, and how we noticed: [section 6 of the report](report/GrappStar_Report.md#6-where-we-were-proved-wrong).

<details><summary>In how many of 100 places? All the numbers</summary>

(The black dart is the next one, in the stronger plastic; its drills are thinner, 13 mm and not 16.) All calculated. The hold counts only if the drills get into the ground, and the first 2 cm are the open question. In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested. With that guess, in freshly dug beds it is 31 to 71 of 100, in damp sands 86 to 100, by two sums. All with the leg out in front and the rope loose. The program does not swing the leg out yet: with it as it is, 2 to 8 of 100 settled soils. The 38 N are for drills about 5 cm deep. Where they really stop, even with a gentle pull while drilling, only 6 to 8 of 100 settled soils hold that much, 14 to 42 if the top 2 cm are firm. (Corrected on 24 December with turning tests by others.) A test of 20 minutes by hand decides it.

</details>

**What the hold would mean.** On a 30 degree slope with wheels that roll freely but do not push, 38 N would move about 5 to 6 kg, rover and launcher together. The launcher alone would weigh about that much.
The line would also pull high up, 55 cm above the ground, so by our sums a light rover can fall onto its nose before the anchor lets go, and the program does not notice it
([launcher and rover as one machine](rover/ROVER_FIT.md)). So today this is a demonstrator and a measuring tool, not a rescue product. At best it could help a rover whose own wheels still do
most of the work. **Most likely none of our machines is worth building** for a 3 kg rover: in 58 of 100 imagined places, by guesses put into one sum ("worth building" = it would pass our own strict test marks; in about half of the 58 the scoop or the screw might still have held, by the same sum) ([which way](next_version/which_way/README.md)). What would count for a next one: [what counts today](next_version/README.md).

The sums and their weak points are in the [report](report/GrappStar_Report.md). How the hold was worked out: [kedge/soil/SOIL_CHECK.md](../kedge/soil/SOIL_CHECK.md).

## Others did this before

- **Resettable Land Anchor Launcher (2025),** a university team working with NASA ([paper](https://doi.org/10.1109/ICRA55743.2025.11128100)). A spring launcher on a small rover
  throws a 250 g plough on a line, and the rover winches itself along. They built it and **measured** 75 N on average (five level pulls, 58 to 90 N; each is the highest force during up to 60 cm of pulling, after a first 60 cm of dragging to bury it), in dry unprepared beach sand. In dry sand that is far better than our calculated 6 N.
- **Anchoring device, Germany 1986** ([patent DE 36 17 566](https://patents.google.com/patent/DE3617566A1/en), expired). The closest one: a vehicle that cannot climb a river bank throws an anchor on a rope, legs stand it up, a screw is driven in by a powder charge, and the winch pulls the vehicle up.
- **Remote Anchoring Module, Tethers Unlimited** ([US patent application 2017/0121927](https://patents.google.com/patent/US20170121927A1/en)). A launched anchor on a line that turns upright and drills itself in. The application was abandoned.
- **Rocket thrown ground anchor for armoured vehicles** ([US patent 3,828,497, 1974](https://patents.google.com/patent/US3828497A/en), expired). It rights itself when the line is pulled and digs in, and the vehicle winches itself out.

So the basic idea is not new.

This project puts known ideas together in the drawing of a small printed machine whose anchor should screw itself out again and be wound home. More relatives, also ways out of the sand that need no anchor, are in section 2 of the
[report](report/GrappStar_Report.md). We searched the web, not a patent office, so there may be others.

## Safety

- **This is not a toy.** By our sums three drawn springs hold about 15 J, and the dart has two sharp drills. A hit can blind somebody, and safety glasses do not stop it.
- Nobody stands in front of the launcher, ever. Safety glasses for everybody from the moment a spring goes on. An adult is there for every shot. The real dart never flies without its line.
- No pull with the winch on a rover before the tipping test on the [mounting sheet](rover/MOUNTING_SHEET.pdf).
- Once the springs are drawn there is no way back: only a shot empties the launcher.
- **The law must be checked.** In some places a device that throws something with a spring can count as a weapon. First ask a lawyer or a free legal line, then the responsible police office in writing, before any spring goes on. We have not settled this ourselves.
- Unplug the battery before you touch or move a wire. Never charge lithium cells without somebody in the room.
- Read before the test day: test day cards for shots [by hand](safety/TEST_DAY_CARD_HAND.md) and [with the motor](safety/TEST_DAY_CARD_MOTOR.md), [emergency card](safety/EMERGENCY_CARD.md), [battery card](safety/BATTERY_CARD.md),
  [risk assessment](safety/RISK_ASSESSMENT.md) (a draft that an adult has to check) and [what can go wrong inside the machine](safety/HAZARD_ANALYSIS.md).

## What is in which folder

| Folder | What |
|---|---|
| [docs](.) | all papers. Its own page says where to begin |
| [docs/build](build) | how to build it: begin with [START_HERE](build/START_HERE.md); wiring; test plan |
| [docs/report](report) | the engineering report, with a source for its numbers |
| [docs/safety](safety), [docs/rover](rover) | cards and forms for the test days; how the launcher stands on the rover, and when it falls over |
| [docs/learn](learn) | the whole machine explained, with every sum done by hand and questions to test yourself; and [the strongest argument against it](learn/AGAINST.md) |
| [docs/review](review) | checks, mostly by the same AI tool: the physics worked out again, readers played by the tool |
| [docs/next_version](next_version) | studies and small tests for the next version. Which paper counts today: [the map](next_version/README.md) |
| [docs/media](media), [site](../site) | sources of the pictures and films; a website, still being made |
| [docs/classpack](classpack) | sheets for a school lesson |
| [testkit](../testkit) | ten tests with things found at home, sheets to print, and a program that compares the results with the predictions |
| [REPRODUCE.md](../REPRODUCE.md) | one command that runs the sums and the program tests again, about half an hour, and says for each: same, differs, or can not run here |
| [base](../base) | the launcher. Print files with every setting inside: [base/print_sets/ready](../base/print_sets/ready). The same launcher in small steps, each with a test: [base/stages](../base/stages). How it works: [base/spec/D51.md](../base/spec/D51.md) |
| [kedge](../kedge) | the dart, called KEDGE. Print files and building sheets of the present one: [kedge/pack_v37](../kedge/pack_v37). Lower numbers are older darts. 38 and 39 are the next print rounds, 10 and 11: not printed yet |
| [firmware](../firmware) | the programs of the two small circuit boards, with wiring and bench tests |
| [jetson](../jetson) | the program of the rover's computer: cameras, aiming, the mission, the web page for the operator |
| [jetson_smart](../jetson_smart) | experiments with a webcam: does the rover move, is it digging in? It only looks and suggests |
| [systest](../systest) | plays whole missions with all three programs against simulated machines |
| [render](../render) | an animation of an older version, made in November |
| `review`, `knowledge`, `originals` | history: old reviews, plans and source files. They describe older machines and older hopes, not this one |

**About the numbers in the names.** The present dart is v37. The present launcher is D65, with small changes up to D70. Its idea (one motor, and the direction picks the job)
is decision D51, so its files still carry "d51" in their names. What changed when: [docs/LOG.md](LOG.md).

## Build it

**This part is for the student who builds it.** For everybody else: no licence has been chosen, so you may read along, but not copy or build from these files yet (see [Licence](#licence)). And the law on spring launchers is not settled (see [Safety](#safety)).

You need a 3D printer with a bed of 256 mm, PLA, PPA-CF, PETG and TPU, a 12 V car wiper motor, pull springs, two one-way bearings and hobby electronics. The parts are worth about
A$932 used up, A$1,211 at the till (our own price list of December 2026). What parts: [the list](build/GrappStar_Build_Guide.md#3-parts). One kind of screw is used everywhere: M3 x 8.

1. Read [docs/build/START_HERE.md](build/START_HERE.md): what to print, in which order, and what to test before the next step.
2. Dart: the sheet with pictures, [KEDGE_v37_build_in_pictures.pdf](../kedge/pack_v37/KEDGE_v37_build_in_pictures.pdf).
3. Launcher: [BOOK_1_launcher_by_hand.pdf](../base/print_sets/BOOK_1_launcher_by_hand.pdf), turned by a hand crank, two pages for every plate, then [HOW_TO_BUILD_2_motor_side.pdf](../base/print_sets/HOW_TO_BUILD_2_motor_side.pdf).
4. Wires: [ELECTRONICS_BUILD.pdf](build/ELECTRONICS_BUILD.pdf). Tests, from the table to the garden: [TEST_PLAN.md](build/TEST_PLAN.md).
5. Measure. Three tests need no machine at all, only a luggage scale, a wooden stick and a jar: T0, T7 and T9 in the [testkit](../testkit/README.md).

What was guessed because nobody could measure it yet: [the launcher's list](../base/spec/ASSUMPTIONS.md), and for the dart the list near the end of [V37_PROGRESS.md](../kedge/V37_PROGRESS.md).

The whole repository is more than 6 GB, because the drawings of old versions are in it. Do not clone all of it: one line at the top of [START_HERE.md](build/START_HERE.md) gets only what a builder needs, about 280 MB. The same line goes on after a break and brings the newest files later.

## Try it without any hardware

You need git and Python 3.10, 3.11 or 3.12. Copy the address of the project from the green button **Code** on its page, put it in place of ADDRESS, and type the lines one after the other. They fetch only this one folder, about 7 MB.

```bash
git clone --depth 1 --filter=blob:none --sparse -b dart-v1 ADDRESS grappstar
cd grappstar && git sparse-checkout set jetson && cd jetson
python3 -m venv .venv && . .venv/bin/activate      # a place of its own for the packages
python3 -m pip install -r requirements.txt opencv-python-headless
python3 -m grappstar serve --sim
```

On Windows type `py` instead of `python3`, use the program Git Bash, and `. .venv/Scripts/activate` instead of `. .venv/bin/activate` (not tried on Windows). For the exact versions that were last tried: `jetson/requirements_pc_exact.txt`. Then open http://localhost:8080 in your browser. Ctrl and C ends it. You can play a whole mission on the operator's page, against a simulated launcher, dart and cameras.

## Run the tests

| What | Command | Time |
|---|---|---|
| Program of the launcher | `sh firmware/base/test/run_tests.sh` | about 3 minutes |
| Program of the dart | `sh firmware/dart/test/run_tests.sh` | a few minutes |
| Program of the rover's computer | `cd jetson && python3 -m pytest -q` | 30 to 40 minutes |
| Whole missions, all three programs together | `sh systest/batch.sh 2` | about 40 minutes |
| All of these and the drawing tools | `scripts/check_all.sh` | about 75 minutes |

The small copy from START_HERE (`scripts/get.sh`, 800 MB) was tried with the upper two rows and with the simulator; the last row needs the whole repository. They need Linux or a Mac with Python 3 and a C++ compiler (g++), and take longer on a busy computer. On 24 December 23 of 23 simulated missions passed, with launcher 3.0.8 and dart 5.0 ([table](../systest/results/COMPARED.md)). New program: `python3 systest/again.py`. A passed test shows that the programs do what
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
