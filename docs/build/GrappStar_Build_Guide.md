# GrappStar build guide

One guide from parts to first mission: print, wire, flash, calibrate, test. Every hands-on step is in order. Every
wiring step starts with the battery unplugged.


Built 2026-12-29 20:20 Sydney time from commit `a080b73`.


How to use it: read section 1 and 2 first, then work through the "Order of work" list in section 1. Where a section
says "From `some/file.md`", that text comes straight from the repo, so it is always the latest version. Re-build the
guide after any change, from the repo folder: `kedge/.venv/bin/python docs/build/make_guide.py`.



*From `docs/build/START_HERE.md`:*

## Start here

*A visitor? This page is for the student who builds it. Yours is the [front page](../../README.md).*

**Today: open [`docs/student`](../student) and print `0_THE_THIN_FOLDER.pdf`, 12 pages. Page 1 says what comes today. Want to know more? Folder `1_NOW_the_first_three_days`. This page is for looking things up.**

**Get the files, one line.** On the Mac, in the Terminal (about 800 MB on the disk, 300 MB of it over the line, 2 minutes on a line of 20 Mbit per second):

```
curl -fsSL https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s mac
```

On the Jetson, in its Terminal (about 10 MB):

```
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
```

Wait for the word DONE. The files are then in the folder `GrappStar` in your home folder. **The internet broke, or you closed the window? Type the same line again**, it goes on where it stopped. **Newest files later? The same line again.** It overwrites nothing that you changed.

**Which plate may be printed?**

**Printing needs a computer with Bambu Studio; a phone is not enough.** **First three prints: [`First_week.zip`](../next_version/faster_print/First_week.zip)**, with their sheets.

**The easy way: one folder with the next prints in order, plain names, every setting inside:** [`Print_these_next.zip`](../next_version/faster_print/Print_these_next.zip). The page in front shows each one with time and weight. What must wait lies in the folder "wait", with the reason in its name.

**For every print: somebody is at home and awake until it ends. Big prints start at 7 in the morning. Smoke alarm in the room. An adult knows about it.**

| Plate | Now? |
|---|---|
| garden pieces, the first three: `01a_garden_first_three.3mf` in the zip above (2 h 52, 110 g). Then the other six, `01b_garden_other_six.3mf` | **yes, first** |
| white card, dart's soft parts | yes |
| the key test, [`0_try_the_keys_first_PLA_with_brim.3mf`](../../base/print_sets/ready/0_try_the_keys_first_PLA_with_brim.3mf) | **only after a yes from the police** and both competitions are handed in. Then it is the first launcher print (50 minutes, 20 g), not after a NO in the drill test. With its sheet [`TRY_THE_KEYS_FIRST.pdf`](../../base/print_sets/TRY_THE_KEYS_FIRST.pdf) |
| launcher's soft parts, and by hand 1a and 1b, the winch | **only after a yes from the police** and both competitions are handed in, then after the key test, when the keys fit |
| all other files "by hand" | only after all checks of the winch are good, after the answer to the photo of the five things, and when your plan after the drill test allows it (now: after 8 January) |
| motor side, four plates | after BOOK_1, and after the answer to the photo of the five things |
| the fit test, [`1a`](../../base/stages/1_fit_test/1a_fit_test_PLA.3mf) (4 h 20, 124 g) and 1b (black) | before the first black launcher part. Sooner if plate 1 is too tight |
| black files 5a and 5b | after BOOK_1 is finished, and after the fit test. They go in before the first spring |
| black file 5c | later, with the motor. **Not needed before the first spring** |
| after motor photos, black file 6 | wait for the photos of the motor |

[`TODAY_2.pdf`](TODAY_2.pdf) starts the launcher, only after a yes from the police: first the key test, then the winch in two prints. **Files of the launcher from before 24 December 2026 (evening) do not fit the steel bearings: throw them away.** What you do before 8 January stands in your plan after the drill test (folder `2_AFTER_THE_DRILL_TEST`).

State of 24 December 2026. The big plate of the dart is printed. No machine part has to be bought. The short version of this page, with ticks and pictures for the phone: [GrappStar today](https://claude.ai/artifact/S2bbqVftDPjXAJat3d7cAq).

### 1. Print these

Look at the table above first: it says when. All files in the folder `ready` open the same way: drag the file into Bambu Studio, choose "Open as project", change nothing, slice, print. Every setting is inside. (Row 3 lies in the folder `base/stages/0_measuring_card` and has no settings inside. Take the white card from the zip instead, it is the same card with every setting.) One page shows how: [`HOW_TO_OPEN_AND_PRINT.pdf`](../../base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf).

| | File | Material | Weight | Time | What it is for |
|---|---|---|---|---|---|
| 1 | [`3_dart_test_build_PLA.3mf`](../../kedge/pack_v37/3_dart_test_build_PLA.3mf) (printed) | PLA, tree supports, brim on six parts, see below | | done | every hard part of the dart, on one plate |
| 2 | [`3_dart_soft_parts_TPU.3mf`](../../base/print_sets/ready/3_dart_soft_parts_TPU.3mf) | TPU | | 40 min | the dart's rubbery nose and two battery clamps |
| 3 | [`measuring_card.3mf`](../../base/stages/0_measuring_card/measuring_card.3mf) (measuring card) | PLA, light colour, 0.2 mm layers | | 1 h | you lay the open wiper motor in it and take photos, that measures it |
| 4 | **Not now: the dart comes first, then point 2 below.** [`1_launcher_by_hand_PLA`](../../base/print_sets/ready), 12 prints, the longest 11 h 35 | PLA | 2.8 kg | 73 h | the whole launcher and its winch, turned by hand: no motor, no wires |
| 5 | **Not now: the dart comes first, then point 2 below.** [`2_launcher_soft_parts_TPU`](../../base/print_sets/ready/2_launcher_soft_parts_TPU.3mf) | TPU | 51 g | 3 h 55 | two soft bumpers, two soft fingers |
| 6 | **Not now: the dart comes first, then point 2 below.** [`3_launcher_motor_side_PLA`](../../base/print_sets/ready), 5 prints | PLA | 1.3 kg | 33 h | gears, stands, electronics box |
| 7 | **Not now: the dart comes first, then point 2 below.** [`4_launcher_after_motor_photos_PLA`](../../base/print_sets/ready/4_launcher_after_motor_photos_PLA.3mf) | PLA | 0.21 kg | 5 h 25 | **waits for the photos of row 3**: the parts that touch the wiper motor, and four small helpers for its first test |
| 8 | **Not now: the dart comes first, then point 2 below.** [`5_launcher_strong_parts_PPACF`](../../base/print_sets/ready), 3 prints | PPA-CF | 0.46 kg | 6 h 15, 10 h 25, 5 h 40 | the loaded parts again in strong plastic, once the PLA ones fit and turn well. a and b go in **before the first spring**, c is for the motor |
| 9 | **Not now: the dart comes first, then point 2 below.** [`6_motor_strong_parts_PPACF`](../../base/print_sets/ready/6_motor_strong_parts_PPACF.3mf) | PPA-CF | 0.12 kg | 5 h 20 | **last, after the photos too**: the three parts on the wiper motor in strong plastic |

**The best order for row 4 and 5 is not the order of the numbers.** By hand 1a and 1b, then the soft bumpers, then by hand 6a, 6b, 4, 3, 7a, 7b, 5a, 5b, 5c and 2. Start each print at 7 in the morning, nobody sleeps while it prints. So the winch should work after two days, and the gears should turn after 26 hours of printing. What to look at while it prints, when to stop and what to save: [`PRINT_DOCTOR.pdf`](../next_version/faster_print/doctor/PRINT_DOCTOR.pdf). The big flat tile, which can wait, comes last. Two pages for every plate show what to clean, what to check, what to build and how to test it: [`BOOK_1_launcher_by_hand.pdf`](../../base/print_sets/BOOK_1_launcher_by_hand.pdf).

**Weigh your rolls first:** the launcher needs about 4.3 kg of PLA. Too little? Say so in the chat before you start. Make nothing lighter by yourself: every part stays at 100 % (a newer sum of 24 December 2026 shows that a light deck tile without solid blocks is too weak). The launcher files are in [`base/print_sets/ready`](../../base/print_sets/ready), the books one folder higher: BOOK_1, then [`HOW_TO_BUILD_2_motor_side.pdf`](../../base/print_sets/HOW_TO_BUILD_2_motor_side.pdf), and [`BOOK_3_springs_and_shots.pdf`](../../base/print_sets/BOOK_3_springs_and_shots.pdf) for later. The dart's building steps in pictures: [`KEDGE_v37_build_in_pictures.pdf`](../../kedge/pack_v37/KEDGE_v37_build_in_pictures.pdf).

**Too much at once?** The same launcher is in [`base/stages`](../../base/stages) in 24 smaller files, with a small fit test first (`1a_fit_test_PLA`, 4 h 20). If a hole or a gap comes out wrong on the first launcher plate, stop there and send a photo: one number changes all of them.

**The dart's fit test was skipped.** That is fine for a plastic test build. If parts are too tight or too loose, write down which ones; the numbers are then changed before the strong plastic is printed. [`1_dart_fit_test_PLA.3mf`](../../kedge/pack_v37/1_dart_fit_test_PLA.3mf) (3 h 30) still shows the right gaps if you want them sooner.

**The dart's drills can catch.** New on 23 December: on the way out a drill's thread can touch the body's rear corner. File both corners to a slope before you try the arms, the cleaning sheet shows where. The next version has this slope in its drawing, longer drills and a coarser thread. It passed all checks on 23 December and waits for your three photos of the dart evening, which decide its gaps. So **do not print the strong black dart yet**, and never put the new drills on the first plastic body: they only fit the new one.

**Settings for the big dart plate.** Tree supports, *on build plate only*, and an 8 mm brim on six parts: the frame, both covers, the leg and the two drills (orange in the picture of the file).
In Bambu Studio: click these six parts with Ctrl (Mac: Cmd) held, then Others, Brim type "Outer brim only", width 8. Do not press "arrange": everything is already in its place.

**Taking the supports off.** Pull sideways, in small pieces, never lever against a thin wall. The frame has supports inside too: along the whole long bay under the two long lips, in the front
well and in the motor's pocket. Scrape the undersides of the two lips smooth with a small flat screwdriver, until a tray slides under them by hand. On the drill arms clean the underside of the
tube and the groove round it (the paperclip runs there). Trim the brim of both covers flush with a sharp knife.

### 2. Do these, in this order (the days stand in your plan after the drill test)

**Put these on the table first. Most of it is in the house:** soldering iron, sharp knife, fine flat file, pliers, side cutters, tweezers, the key for the small screws, a caliper or a ruler, kitchen scale, luggage scale, multimeter, vaseline, sticky tape, a thick glove, safety glasses for everybody, a board about 60 x 40 cm, 13 wood screws 3 x 20 mm, a round stick 20 mm thick, a full 2 litre bottle, paperclips. And the two steel one-way bearings: rings, 47 mm wide, with a 20 mm hole.

1. **Garden tests.** First one printed drill, by hand: [`BITE_TEST.pdf`](../next_version/drill_bite/BITE_TEST.pdf). Then the nine printed pieces: [`GARDEN_PULL_TEST.pdf`](../next_version/anchor_tests/GARDEN_PULL_TEST.pdf), pages 1 to 3, with [`PULL_FORM.pdf`](../next_version/anchor_tests/PULL_FORM.pdf). Page 4 is for later. Later one drill on its motor and arm in your hand: [`T1_drill_bite.pdf`](../../testkit/protocols/T1_drill_bite.pdf), part A. Solder two 50 cm wires to the drill motor's tabs before it goes into its arm. Power: the small spare supply board set to 8.0 V, on the battery wire with the 10 A fuse ([`docs/build/ELECTRONICS_BUILD.pdf`](ELECTRONICS_BUILD.pdf), step D3), never bare cells. Battery out before you touch the drill.
2. **The letter.** An adult asks the police Firearms Registry in writing whether the launcher needs a licence or a permit ([`docs/safety/LETTER_FIREARMS_REGISTRY.md`](../safety/LETTER_FIREARMS_REGISTRY.md) is a draft to fill in). First ask a lawyer or a free legal line, then sign and send it. No hurry. The answer has to be there before the first spring goes on. **Also before any part of the launcher is printed, the winch too:** the letter says that nothing of it is printed. All tests with dart, soil, sand and motor photos go on meanwhile.
3. **Wiper motor photos**, sheet [`0_measuring_card.pdf`](../../base/stages/0_measuring_card/0_measuring_card.pdf). Four parts of the motor drive wait for them.
4. **Take the supports off and put the dart together** in plastic, without the electronics first: [`KEDGE_v37_after_the_print.pdf`](../../kedge/pack_v37/KEDGE_v37_after_the_print.pdf) shows what to clean, five things to measure and the dry build. Does the right-angle motor (its two metal tabs cut and folded first) drop into its place and hang on its shaft?
5. **Count your M3 x 8 screws.** The launcher needs 57 (3 more if the old screws of the wiper motor's cover are gone), the dart 5. 11 more screws if the rover's plate is plastic or thin metal. Inserts: 19 for the launcher, 7 for the dart, 1 more if you print the launcher's small fit test. Parts you print a second
   time in strong plastic need their inserts again (7 for the launcher, 5 for the dart): take them out of the PLA parts or use new ones, your 40 are enough. **Send the photo of the five things** (TODAY, job 3) before you melt any insert in. About 4 mm wide is right. About 5 mm wide: melt nothing in.
6. **Springs:** count them, then an adult keeps them, in their bag, apart from everything else. **Hang nothing on them before a yes from the police.** After that, safety glasses on: measure one from hook to hook, then with 1, 2 and 3 kg of water bottles.
7. **Real numbers without any launcher:** [`testkit/README.md`](../../testkit/README.md). Three tests work with things from the house: how right is the scale, what soil is it, how strong is it today. The lists are on the sheets. Start the soil jar first, it stands for 2 days; the oven only with an adult. The stick shows which soil is stronger and by how much, it does not say what the dart will hold.
8. If there is time, flash both small boards on the USB cable, no battery: [`firmware/dart/README.md`](../../firmware/dart/README.md) and [`firmware/base/README.md`](../../firmware/base/README.md), parts A to C.
   The dart's board got very hot on USB last time. Most of that is normal: with its WiFi on all the time it runs at 50 to 60 C. Too hot to touch within ONE minute is not normal: unplug it, use the spare, and do the small test in [`firmware/dart/README.md`](../../firmware/dart/README.md), "Is this board too hot?".

**Send back in the chat:** what did not fit, the motor photos, the spring lengths, a video of the garden test, the number of screws.

### 3. Not yet

- No strong plastic (PPA-CF) for the big parts before the plain ones fit. The first black print is one small piece of 44 minutes, after drying the roll for 12 hours: [the page about the black plastic](../next_version/faster_print/BLACK_PLASTIC.pdf). The strong black dart waits for your three photos and for round 11.
- The file "after motor photos" waits for the photos.
- No springs before the launcher has passed its tests without them, and before the answer to the letter. Nothing is ever fired without the line tied on, except the dummy in BOOK_3.
- An adult is there for the ten minute brake test and for every shot. The two test day cards (by hand, with the motor), the emergency card and the risk form in [`docs/safety`](../safety) are one page each: print them.
- No pull with the winch on the rover before the tipping test ([`docs/rover/MOUNTING_SHEET.pdf`](../rover/MOUNTING_SHEET.pdf)): the rope would pull high up, and by our sums a light rover falls onto its nose.
- Battery unplugged before you touch, add or move a wire. On the dart: the plug in the tail out, and never in together with the USB cable.
- No battery cell goes into the dart before every tick of steps 1 to 4 is on [`CHECK_BEFORE_POWER.pdf`](../review/attack_wiring/CHECK_BEFORE_POWER.pdf). The plug in the tail must never go into the wide white socket beside it.

### 4. What changed that you should know

- **The dart you printed in PLA could not have held its two right-angle motors.** They were drawn turned by a quarter turn, with the shaft 2 mm off. I found
  it by measuring your photos again, and the makers' drawings of this motor say the same. The new frame is built round their true shape, and the plastic test build shows whether it is right.
- The drills are held on by a bent paperclip, the rope runs round a printed post in the frame, the nose clicks on, there is no glue. Five screws in the whole dart.
- The launcher's giant gear wheel is gone. Three small gears, held on both sides, are to carry the turn from the motor to the winch. They turn on three plain posts, so these need vaseline. If you kept older launcher files, throw them away.
- The order of building the dart is new: you switch it on and test the motors while everything is still open. The lid, the covers and the tail go on after that.
- By our sums the dart is too light to push its drills into the ground. A gentle pull on the rope (200 to 300 g) should help the tips a little, so the
  program winds in slowly while the dart drills. By our newest sums the winch cannot hold so gentle a pull, and whether the drills get in hangs on the first 5 cm of soil. Nothing is tested.
- The base uses only the white wheel of your wiper motor: a printed cover replaces the steel one, a disc sits on the wheel. One motor is to do it all: one way
  it draws and fires the springs, the other way it winds the rope.

### 5. The guesses that matter most

I guessed these because nobody has measured them. If one is wrong, only the parts named here are made again.

| Guess | What I used | If it is wrong | How you find out |
|---|---|---|---|
| Shape of the right-angle motors | read from your photos, the makers' drawings agree | the dart's frame and holder | put the motor in |
| Size of the wiper motor's gearbox and white wheel | 71.4 mm across, wheel 7 mm deep | the parts of files 7 and 9 that touch the motor | the photos |
| Strength of the wiper motor | 6 N m, that is 4 kg on the scale | less than 2.2 kg on the scale: two springs instead of three | the scale test on the second building sheet |
| Number and strength of the springs | 2 or 3, 4 N to open them and 11.4 N more per 10 cm | distance and pull: about 1.7, 3.5 or 4.8 m with 1, 2 or 3 springs | section 2, step 6 |
| The drill tip bites in your soil at 150 g | open: by two sums 3 or 6 tries of 10 in settled soil | the drills, maybe the whole anchor | the 20 minute drill test |
| Size of the dart's small battery board | 40.8 x 8 x 2.1 mm, from the shop's page | its pocket in the frame | hold a ruler to it |
| Size of the brass inserts | 4 mm wide, 5 mm long | all insert holes (one number each) | hold one to a ruler |
| Where the thread stops on the drill motors | within 2.5 mm of the box | the nut's place | run sheet step 4.14 |
| Plus and minus on the small 5 V board | drawn the usual way | nothing to print: follow the labels on the board | read them |
| Free place on the rover | 24 x 28 cm, flat | the base's bottom plate | tape measure |

All the base's guesses: [`base/spec/ASSUMPTIONS.md`](../../base/spec/ASSUMPTIONS.md). All the dart's: the end of [`kedge/V37_PROGRESS.md`](../../kedge/V37_PROGRESS.md).

### 6. Where everything is

| What | Where |
|---|---|
| **Every sheet in the order of use**, six folders: open only `1_NOW_the_first_three_days` | [`docs/student`](../student) |
| Which paper about the next version counts today | [`docs/next_version/README.md`](../next_version/README.md) |
| Dart: print files, fit test sheet, building steps in pictures, run sheet (the same steps with all the details) | [`kedge/pack_v37`](../../kedge/pack_v37) |
| Launcher: the clean set of print files and the books | [`base/print_sets`](../../base/print_sets) |
| Launcher: the same in 24 small files, one folder for each stage; a picture of every file: [`WHAT_IS_IN_EACH_FILE.pdf`](../../base/stages/WHAT_IS_IN_EACH_FILE.pdf) | [`base/stages`](../../base/stages) |
| Wiring, with every wire's length and a picture of the pads | [`docs/build/ELECTRONICS_BUILD.pdf`](ELECTRONICS_BUILD.pdf); every dart wire at its true length, to cut on: [`KEDGE_round10_wire_cutting_sheet.pdf`](../../kedge/pack_v38/KEDGE_round10_wire_cutting_sheet.pdf) |
| **Building it step by step in 3D**, dart and launcher, 69 steps, made for the phone next to you on the table | [open it](https://claude.ai/artifact/MuPtm1Wj6R8qgop6avRWrA) |
| **Three small electronics evenings** without dart and launcher: camera, small board, first solder joints | [`ELECTRONICS_BENCH.pdf`](ELECTRONICS_BENCH.pdf), also in folder `4_LATER_motor_side`, file `6_Electronics_evenings_when_it_rains` |
| Practise first: solder joints, meter, wires, on the screen | [open it](https://claude.ai/artifact/9Y5CgCco9NP8KcFaSdmUcc) |
| **Practise with the real iron, on the board that is already dead:** 8 joints, then the three that go wrong most often. Before the first dart board | [`PRACTICE_JOINTS.pdf`](practice_joints/PRACTICE_JOINTS.pdf), 2 pages |
| Wire the dart, one wire a page, with a test for each | [open it](https://claude.ai/artifact/FuGN2Fn2k51Vdsd3LozFMX) |
| Wire the launcher, the same way | [open it](https://claude.ai/artifact/RuB2cGGjK6ikA7UkaSpUuk) |
| Garden test day: stopwatch, keypad and result picture | [open it](https://claude.ai/artifact/QGF86sda5SYdfYjXH2otcT) |
| Judge practice: one of you asks, the others answer aloud | [open it](https://claude.ai/artifact/PLkg1axqvYhsxKxjED5QpB) |
| Dart in 3D: turn it, take it apart, cut it open | [open it](https://claude.ai/artifact/Sqt8tF67veTYfxQjUFTZ5f) |
| The whole mission as a computer film, nothing of it has happened yet: load, fire, land, dig in, pull, come home | [open it](https://claude.ai/artifact/1ViGrPqAX8p8bqLS6EPbs1) |
| How the launcher should work, seven small moving models | [open it](https://claude.ai/artifact/4FS4cuki8LGmEv3vkZhPgt) |
| Garden and pull tests of the dart | [`kedge/DART_PULLTEST.md`](../../kedge/DART_PULLTEST.md); with tables to print and a program that does the sums: [`testkit`](../../testkit) |
| Safety: two test day cards, emergency card, battery card, risk form | [`docs/safety`](../safety) |
| The launcher on the rover | [`docs/rover/MOUNTING_SHEET.pdf`](../rover/MOUNTING_SHEET.pdf) |
| How everything should work, ten sums by hand, fifty questions and answers | [`docs/learn/KNOW_YOUR_MACHINE.pdf`](../learn/KNOW_YOUR_MACHINE.pdf) |
| How the design got here, sixteen steps with their proof | [`docs/report/HOW_IT_GOT_HERE.md`](../report/HOW_IT_GOT_HERE.md) |
| Dart, next version: what changed and what the checks said | [`docs/test_runs/2026-12-23_dart_round10.md`](../test_runs/2026-12-23_dart_round10.md) |
| How well the dart should hold, and why | [`kedge/soil/SOIL_CHECK.md`](../../kedge/soil/SOIL_CHECK.md) |
| First power, bench tests | [`firmware/dart/BENCH_TEST.md`](../../firmware/dart/BENCH_TEST.md), [`firmware/base/BENCH_TEST.md`](../../firmware/base/BENCH_TEST.md) |


# 1. What the system is

GrappStar is a rover that can pull itself out of trouble. A launcher on the rover throws a small dart (KEDGE) on a thin strong rope. The dart lands,
screws itself into the soil, and the rover winds itself toward it. Then the dart lets go and is wound home.

Three parts:

- **Rover.** A Jetson Orin Nano on the rover's 3S LiPo. It runs the mission, the web page for the operator and the video (rover camera Razer Kiyo X,
  the dart's camera through an RC832 receiver and a USB capture stick).
- **Base** (on the rover; how it works in detail: `base/spec/D51.md`). ONE 12 V wiper motor drives everything, and nothing is shifted: the direction
  of the motor picks the job.
  - The motor's gearbox is open. A printed disc sits on its white wheel, a printed cover takes the place of the steel one, and a small gear on the
    shaft turns the main gear. Two bits of filament in the small gear are the fuse: they break before anything else does.
  - FORWARD: a gear draws a sled back along a rail, tooth by tooth, against one, two or three long springs. Then a gap without teeth comes round, the
    sled is free and throws the dart.
  - BACKWARD: the big gear stands still (a one-way bearing holds it) and a drum behind the rail winds the rope in. The drum couples itself in: a
    collar on a coarse screw walks into its teeth when the motor turns backward, and out again when it turns forward.
  - STOPPED: the motor's gearbox holds everything, also without power. There is no way to let a drawn launcher down again: it is emptied by a shot.
  - The rail stands at 34 degrees, always. A computer board (ESP32-S3), a motor driver (BTS7960) and three printed contact levers (sled at the front,
    dart in the launcher, bumps of the main gear) do the rest.
- **Dart (KEDGE v37).** 160 mm long, 42 mm thick, about 255 g, with its own small computer (XIAO ESP32S3), two 18350 cells and its own WiFi. After the
  landing a leg swings over the nose and turns it upright, then two arms with drills swing down, tips raked back toward the rover like tent pegs, and
  screw in. The rope is tied round a post in the frame. A camera in the nose sends pictures at 5.8 GHz.

How they talk: the Jetson talks to the base over USB (`firmware/base/PROTOCOL.md`) and to the dart over WiFi (`firmware/dart/API.md`).

A mission: `cock` draws the springs in 24 small steps and winds in the slack after each; `arm` and `fire` after your confirmation; the dart flies, lands,
turns upright and drills itself in while the base winds very gently; `tow` winds the rope up to the set pull (40 N, never over 50); the dart unscrews;
`retrieve` winds it home, tail first into the launcher.

Range with three springs, worked out from the design (rail at 34 degrees, on the rover): about 4.8 m with 0.5 N of brake on the free drum, leaving the rail at about 7.2 m/s; about 4.1 m with 1 N. Your own springs, motor and drum will change these numbers a little.

With fewer springs: about 3.5 m with two and 1.7 m with one. On the floor it flies a little less: all distances stand in one table in section 12.

## Order of work

`docs/build/START_HERE.pdf` is the shorter version of this list: what to print now, what must wait. When the two differ, it is right. Dart and base do not wait for each other before step 9.

0. Get the files onto the Mac, in the Terminal. The same line again after a break, and for newer files:
   `curl -fsSL https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s mac`
1. The measuring card (base stage 0) and the base's fit test (stage 1). The dart's fit test only if parts of the plastic dart did not fit. Send the answers and the photos.
2. Flash both boards on USB, no battery (section 8).
3. Dart: print, wire and build it by its run sheet (sections 6 and 7), then its bench test (section 11).
4. Base stages 2 and 3 on the table: the motor with its test arm, then the winch turned by hand (section 5).
5. The dart in the garden by hand: do the drills bite, how hard can you pull (section 12, part C).
6. Base stage 4: the launcher turned by hand, dummy dart (section 5).
7. Base stage 5: everything together, with the motor and the electronics (sections 5, 7 and 11).
8. Jetson on its own wall supply, then on the rover (section 9).
9. First shots with the real dart, pulls, and the whole mission (section 12).

# 2. Safety

Read this before any hands-on step.

## Electrical

- **Battery unplugged before you touch, add or move any wire.** On the dart that means the power loop plug out. The
  first XIAO died from wiring with the battery live.
- Order for every power-up: USB cables in first, battery last. Power-down: battery out first. The base ESP32 may stay on
  the Mac's USB while the battery goes in (firmware/base/WIRING.md Part C does this), but never plug the USB in
  while the battery is in. The dart: never USB and the power loop plug in at the same time.
- Check for shorts with the meter on beep before the first power-on of anything you wired: red to black must not beep.
- The 3S LiPo can deliver over 100 A into a short. Keep the 20 A and 10 A fuses in their leads. Never bypass them.
- LiPo care: charge on the iMax B6 in balance mode at 1C (5.2 A) or less, on a non-flammable surface (tile,
  concrete, a LiPo bag), never unattended and never overnight. Recharge when the pack reads 3.6 V per cell at rest
  (10.8 V); never run it below 3.3 V per cell under load (9.9 V).
- LiPo storage: if it will sit for more than a few days, use the B6 "storage" mode (3.8 V per cell), keep it in a
  LiPo bag or metal box, away from heat (never in a hot car). **Hot, hissing, smelling, smoking or getting bigger: do not touch it, do not carry it, everybody out, door closed, 000.** Only a pack
  that is found puffed or dented **and cold** goes outside on concrete, then to battery recycling. Never puncture or short one.
- 18350 cells: never let both cells touch metal at the same time. Charge out of the dart in the XTAR MC2, or through
  the tail balance socket with the loop plug out: on the B6 choose Li-ion (LiIo) 2S balance, 1.0 A or less (not the
  LiPo 3S program). Step by step: `docs/build/ELECTRONICS_BUILD.pdf` section 4.10, and the `BATTERY_CARD.pdf` in `docs/safety`. Check each cell's
  direction against the marks in the cell bay and meter the pack before the loop plug goes in: **7.4 to 8.4 V. Under 7.4 V: charge first.** (All battery numbers: one table, section 4.1 there.) Look the cells over after a hard landing; a dented cell is scrapped.
- The dart's loop plug (2 pins) never goes into the charge socket (3 pins): that shorts a bare cell, and no fuse is in that path. Use it only in its
  printed key. With the key out, a cap sits on the charge socket.
- Setting a buck on the live LiPo (dart step 3, base WIRING Part A): use clip leads or insulate every free lead end
  first, so nothing loose can touch.
- The dart's DRV8833 motor supply (VM) never goes to the rover LiPo.
- The dart VTX must have its antenna on before it is powered.

## Mechanical

- The wiper motor is strong and holds by itself when it is off. Hands out of the gears, the winch and the rail
  while the battery is plugged in. The main shaft, the hand crank end and the winch gears turn whenever the motor turns and have no
  guard: keep fingers and loose clothing away, and take the hand crank off before the battery goes in.
- **Stopping (the same everywhere), in this order:**
  1. Send `estop` or `stop` (both stop the motor).
  2. Anything still moves: pull lead #2's XT60. The wiper loses power, the Jetson stays up. Keep that plug within arm's reach whenever the
     base is powered: it is the physical kill switch.
  3. Only then the main battery plug.
- **Cutting power freezes stored energy, it does not release it.** The wiper worm self-locks and the big gear has a
  backstop, so a drawn spring and a line under tension stay loaded with the power off. The dart has its own battery.
- **A drawn launcher cannot be let down again.** A one-way bearing stops the big gear turning back, so it is emptied only by
  firing it, tether tied on, area clear. Count it as loaded from the moment `cock` is sent, and as able to go off by itself while
  it is being drawn: a wrong setting or a worn part could let go early. So clear the area before `cock`, not before `fire`. If the firmware cannot fire (a fault you cannot clear): yellow plug out (the gears
  hold the springs where they are), nobody touches anything, then with the adult the steps in section 5 under **"It is drawn and the motor does not
  run any more"** (they are on the sheet of base stage 5 too). They say when the red bar goes in, when the bits of filament come out and when the crank may be used. Never take a spring off a drawn launcher.
- **Before you walk up to the base or the dart** (to measure a range, fetch the dart, or touch anything): `stop`;
  lead #2 out; telemetry shows `phase` `REST` and `H` (SW_HOME) closed in `sw`; the line is slack (no tension); the
  dart reads IDLE on the operator page, or its loop plug is out.
  A look at the line of a drawn launcher: from 2 m away, at the side and behind the front end, or with the zoom of a phone.
- The launch springs store energy. Cocked carriage = loaded. Never put a hand in front of the rail or the carriage.
  There is no guard over the springs: the free zone is 20 m long and 10 m wide (15 m only in front of a solid end, see the test day card), and nobody is in it while the launcher is drawn, except the one person at the hand crank, with a thick board between the springs and the face, look at the loops of all springs every
  session, draw only as part of a shot. The springs are pulled close to their rated load at full draw (34 N of 38 N): a spring that stays
  longer than the others is thrown away. **`stop` and the yellow plug (lead #2) out, then the red safety bar in, only then a hand comes near a drawn sled.** It goes in from
  the left through both walls of the rail, into the window just in front of the sled's cross piece (there are two windows: never one behind it).
  No window is free in front of it: nobody goes near. Out again before `fire`. Nobody in front, also not with the bar in: it stops the sled, not the dart.
- **Never shoot an empty launcher with springs on.** Without a dart the rubber bumpers at the front would have to take 530 to 870 N; they are made for
  559 N. The base refuses it, but look yourself: dart or dummy in, tied to the line.
- **Line under tension:** the motor's gearbox holds the line, also with the power off. During any pull (hand test or tow) stand beside or behind the rover, never in line
  with the dart, glasses on. To slacken it, release the dart or drive the rover toward the dart.
  Calibrate the pull (firmware/base/CALIBRATION.md section 4) before any tow. The first real pull is on a strong post with the luggage scale in the rope, never on the dart, nobody in line with the rope: only the program keeps the pull low, the motor could pull several times as hard.
- Chock or brake the rover during every shot and every pull test. When the rover itself is to be pulled: wheels free and turning slowly, tipping test done before (`docs/rover/MOUNTING_SHEET.pdf`), one person watches the rear wheels. Strap the LiPo down under a cover on the rover.
- **Picking up a landed dart:** send dart STOP, check it reads IDLE (an armed dart can start anchoring when moved),
  then pull its loop plug before you touch it.
- The dart is about 255 g and leaves the rail at about 7 m/s with three springs. The safety papers reckon with 8 m/s, to be on the safe side: about 8 J, with sharp
  augers: enough to blind an eye. Safety glasses are for splinters, they do not stop the dart. Only distance does. From the first spring test on: safety glasses on, nobody in front of the rail or within 5 m to either side of the flight path,
  and the area in front clear for 20 m (15 m only in front of a solid end; it flies about 5 m, at most 7, and can bounce on).
- Before every shot: look along the rail, call "firing" out loud, keep hands off the rail and carriage.
- Treat the base as LOADED unless telemetry shows `phase` `REST` AND `H` (SW_HOME) closed in `sw`. Unknown
  (`cock_deg` null while not at rest) counts as loaded.
- **Never fire with the motor without the tether tied on**, dummy or real. The tether keeps it nose first; without it the
  dart can tumble or come down tail first. The only shots without it are the dummy shots with the hand crank (base stage 4).
- The drills are sharp and turn with force. Hold the dart by the body, never near an arm or the leg.
- Soldering: iron on its stand, fan on for fumes, 3 s at most per joint near PLA. Heat gun on low, no lighter near PLA.

# 3. Parts

Nothing has to be bought. Everything below is in the box already; section 14 group C lists the few things to look for or count.

## Base and rover

| Part | How many | What it looks like, what it is for |
|---|---|---|
| Car wiper motor, 12 V | 1 | silver round gearbox with a black can on its side. It is opened: only the white wheel inside is used, a printed cover replaces the steel one |
| Pull springs (Century C-243) | 1 to 3 | 165 mm long, 16 mm thick, a loop at each end. They throw the dart. The base works with one, two or three |
| One-way bearings CSK20PP | 2 | heavy steel rings, 47 mm outside, 20 mm hole. They turn freely one way and grip the other way |
| Rope: Dyneema braid, 1 mm | 9 m, and 2 m for the loops through the springs | thin and very strong (150 lb). Not more than 9 m on the drum: a loose loop would climb over its rim |
| M3 x 8 screws | 57 | the only screw in the base (3 more if the old screws of the motor's cover are gone) |
| Brass inserts M3 x 4 x 5 | 20, or 27 | small brass rings with a thread inside, melted into the plastic. 20 when you pull 7 of them out of the PLA test parts and use them again |
| Computer board ESP32-S3 DevKitC-1 | 1 | the base's small computer, on the USB cable to the Jetson |
| Motor driver BTS7960 | 1 | the board with the big black heat sink: drives the wiper motor both ways |
| Resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k, a 1 uF capacitor | 1 set | on a piece of hole board, 55 x 31 mm (`firmware/base/WIRING.md`) |
| 3S battery 5200 mAh, charger iMax B6 | 1 | runs the whole rover |
| Lead with a yellow XT60 plug and a 20 A fuse | 1 | motor driver. Pulling this plug is the emergency stop |
| Lead with a yellow XT60 plug and a 10 A fuse, round plug 5.5 x 2.5 mm | 1 | Jetson |
| Jetson Orin Nano Super | 1 | the rover's computer |
| Camera Razer Kiyo X | 1 | looks forward from the rover |
| Video receiver RC832, USB video stick, yellow video cable | 1 each | picture from the dart |
| Wires 14, 18, 22 and 26 AWG, heat shrink, jumper wires | | |

Not used any more, keep them: the small motor of the old drum with its driver board, the load cell with its amplifier, the angle sensor with its
magnet, the 8 mm steel rod, the small ball bearings of the old launcher.

## Dart (KEDGE)

The full list with quantities is in the dart's run sheet, section 2. In short: XIAO ESP32S3, two DRV8833, INA219, BNO085, one MP1584 set to 5.04 V, OTOTEC
2S battery board, two 18350 cells, two right-angle motors, two drill motors, Caddx Ant camera, Zeus video transmitter with its antenna, sockets, one
Schottky diode, one capacitor, 5 screws M3 x 8 and 7 inserts (6 more for its fit test).

## Tools

Soldering iron (with a tip for the inserts if there is one), solder, flux, multimeter, wire strippers, side cutters, pliers, heat gun, caliper, the key or
screwdriver for the M3 screws, tweezers, kitchen scale, luggage scale, tape measure, a thick glove, vaseline, cable ties. Safety glasses for everybody in the
room. For the holes in the rover: a drill with a 2.5 mm bit for a plastic plate (the screws cut their own thread) or a 3.4 mm bit for thin metal (nut below). The base's deck is its own drill guide. How to fix it and where: `docs/rover/MOUNTING_SHEET.pdf`.

## Every printed part and every screw of the base

The test stages print some more pieces that are not in the finished machine (the measuring card, the fit test, the test arm, the dummy dart, the crank, and the PLA
sets that are tried before the PPA-CF ones). They are in section 4.


*From `base/out/d51/BOM.md`:*

### Bill of materials

#### Printed parts

| part | subsystem | material | qty | mass g each | mass g total | notes |
|---|---|---|---|---|---|---|
| drum_coupler | drum | PLA | 1 | 232.2 | 232.2 | Main gear, one print: 44 teeth towards the motor, six bumps for the contact lever, 30 teeth towards the winch, a six sided hole for the main shaft; turns on the motor plate's stub |
| frame_deck_1 | frame | PLA | 1 | 563.1 | 563.1 | deck, motor side: 7 holes for M3 bolts into the rover (it is its own drill template); the bridges on it hold the launcher's feet down, the low ridges place the other parts |
| frame_deck_2 | frame | PLA | 1 | 144.3 | 144.3 | deck, left side: 4 holes for M3 bolts into the rover (it is its own drill template); the bridges on it hold the launcher's feet down, the low ridges place the other parts |
| frame_ebay | frame | PLA | 1 | 173.0 | 173.0 | electronics box: places for the ESP32 (USB slot in the rear wall), the motor driver with air slots, the fuse and the small board; two tongues go under the bridges on the deck, one M3 x 8 through the tab on its left into the deck |
| frame_ebay_esp_clamp | frame | PLA | 1 | 1.6 | 1.6 | bar over the ESP32: one end in the slot, one M3 x 8 at the other |
| frame_ebay_lid | frame | PLA | 1 | 55.3 | 55.3 | lid of the electronics box: slides in from the left in its two grooves, one M3 x 8 at its left end |
| launch_rail_front | launch | PLA | 1 | 330.8 | 330.8 | Front rail: the same channel with the two stop ears and the gate the springs hook onto; prints standing on its front end |
| launch_rail_rear | launch | PLA | 1 | 217.3 | 217.3 | Rear rail: a U channel with the sled's track; prints standing on its rear end, no support |
| launch_side_l | launch | PLA | 1 | 232.3 | 232.3 | Left side plate of the launcher: its foot goes under the bridge on the deck and takes one M3 x 8 at the front; it holds the gears' bearings and both rail pieces (lugs and 4 x M3 x 8); prints lying on its flat inner face |
| launch_side_r | launch | PLA | 1 | 218.1 | 218.1 | Right side plate of the launcher: its foot goes under the bridge on the deck and takes one M3 x 8 at the front; it holds the gears' bearings and both rail pieces (lugs and 4 x M3 x 8); prints lying on its flat inner face |
| launch_spacer_big | launch | PLA | 1 | 13.3 | 13.3 | Loose ring between the big gear and the left side plate |
| launch_spacer_drive | launch | PLA | 1 | 14.7 | 14.7 | Loose ring between the drive gear and the left side plate |
| launch_sw_home | launch | PLA | 1 | 4.4 | 4.4 | Contact lever felt by the carriage: closed when the carriage is home; the same print as the other one |
| launch_sw_seated | launch | PLA | 1 | 4.4 | 4.4 | Contact lever felt by the dart's motor pod: closed when the dart sits on the pusher; the same print as the other one |
| launch_winch_key_l | launch | PLA | 1 | 1.9 | 1.9 | Loose square block, half in the rail's rear end, half in the winch frame: it takes the sideways load off the screws |
| launch_winch_key_r | launch | PLA | 1 | 1.9 | 1.9 | Loose square block, half in the rail's rear end, half in the winch frame: it takes the sideways load off the screws |
| motor_plate | motor | PLA | 1 | 224.3 | 224.3 | Motor plate with its deck foot, ribs and the round stub that the main gear turns on, one print on its back face, no support |
| winch_bracket | winch | PLA | 1 | 282.1 | 282.1 | Gear stand: three posts for the three equal gears, the tower for the index contact lever, 2 x M3 x 8 into the deck; prints lying on its front face, no support |
| winch_frame | winch | PLA | 1 | 124.5 | 124.5 | Winch frame: three walls on a floor. Bolts to the rear end of the rail (2 x M3 x 8 and two loose square blocks), stands on a table on its floor; prints standing on its bolting face, no support |
| winch_idler_1 | winch | PLA | 1 | 43.3 | 43.3 | One of three equal gears, 26 teeth, in a row between the main gear and the winch gear |
| winch_idler_2 | winch | PLA | 1 | 43.3 | 43.3 | One of three equal gears, 26 teeth, in a row between the main gear and the winch gear |
| winch_idler_3 | winch | PLA | 1 | 43.3 | 43.3 | One of three equal gears, 26 teeth, in a row between the main gear and the winch gear |
| winch_idler_bar | winch | PLA | 1 | 51.1 | 51.1 | Bar over the ends of the three posts: holds them together, keeps the three gears on and the winch gear at the right distance; 2 x M3 x 8 |
| winch_sw_index | winch | PLA | 1 | 4.4 | 4.4 | Contact lever felt by the main gear's six bumps: tells the computer how far the shaft has turned; the same print as the two on the launcher |
| drum_shaft | drum | PPA-CF | 1 | 43.5 | 43.5 | Main shaft: a six sided bar (22 across) with a short round end that sits inside the launch sleeve; prints standing on its thick end with a brim |
| launch_big_gear | launch | PPA-CF | 1 | 153.2 | 153.2 | Big gear: 27 of 40 teeth for the rack and a full ring of 40 for the small gear; the one-way bearing sits in its back |
| launch_carriage | launch | PPA-CF | 1 | 65.2 | 65.2 | Sled: runs in the track, rack teeth underneath, round nose for the line in front; prints standing on its long side edge |
| launch_carriage_yoke | launch | PPA-CF | 1 | 81.8 | 81.8 | Yoke: pushes the dart, carries the springs and the dart's half pipe, its lobes hit the bumpers; on the sled with a tongue and 4 x M3 x 8 from below; prints standing on its flat rear face |
| launch_drive_gear | launch | PPA-CF | 1 | 26.9 | 26.9 | Small drive gear, 26 teeth, with the other one-way bearing |
| launch_gear_stub | launch | PPA-CF | 1 | 54.5 | 54.5 | Fixed axle of the big gear: the square sits in the right side plate, two M3 x 8 through the flange hold it; prints standing on its flange |
| launch_key_backstop | launch | PPA-CF | 1 | 0.6 | 0.6 | Loose key in the big gear's pocket: a narrow nose for a bearing with a 3 mm slot, a wide one on the other side for a 6 mm slot; the bearing keeps it in; prints standing |
| launch_key_sprag | launch | PPA-CF | 1 | 0.6 | 0.6 | Loose key in the drive gear's pocket: a narrow nose for a bearing with a 3 mm slot, a wide one on the other side for a 6 mm slot; the bearing keeps it in; prints standing |
| launch_pin_gate_l | launch | PPA-CF | 1 | 2.5 | 2.5 | Spring pin in the front rail's gate, one M3 x 8 from above keeps it in |
| launch_pin_gate_r | launch | PPA-CF | 1 | 2.5 | 2.5 | Spring pin in the front rail's gate, one M3 x 8 from above keeps it in |
| launch_pin_yoke_l | launch | PPA-CF | 1 | 2.5 | 2.5 | Spring pin in the yoke, one M3 x 8 from above keeps it in |
| launch_pin_yoke_r | launch | PPA-CF | 1 | 2.5 | 2.5 | Spring pin in the yoke, one M3 x 8 from above keeps it in |
| launch_sleeve | launch | PPA-CF | 1 | 61.2 | 61.2 | Launch sleeve: its hex cup sits loose on the main shaft (36 deg of play on purpose), its key drives the bearing in the drive gear, the hex at the far end takes the hand crank; prints standing on the cup |
| motor_cover | motor | PPA-CF | 1 | 97.6 | 97.6 | Printed gearbox cover and motor mount: on the gearbox's own ear screws, three inserts on the front for the motor plate, a plain round hole for the shaft. Print it again when the motor is measured |
| motor_disc | motor | PPA-CF | 1 | 20.1 | 20.1 | Drive disc on the white wheel: slot for the wheel's crank pin, 4 x M3 x 8 into the nylon, two dogs. Print it again when the motor is measured |
| motor_pinion | motor | PPA-CF | 1 | 24.1 | 24.1 | Small gear on the motor, 16 teeth, prints gear down; held by the two bits of filament |
| motor_puck | motor | PPA-CF | 1 | 13.1 | 13.1 | Floating joint: loose between disc and shaft, takes up to 1.5 mm of offset |
| motor_shaft | motor | PPA-CF | 1 | 30.8 | 30.8 | Shaft, 20 mm thick, with its flange; prints on the flange |
| winch_bushing | winch | PPA-CF | 1 | 7.6 | 7.6 | Round bearing plate at the shaft's thick end: a peg and one M3 x 8; take it off and the shaft comes out |
| winch_collar | winch | PPA-CF | 1 | 29.5 | 29.5 | Screw collar: a big nut with 6 teeth on its face. Motor backward screws it into the drum, forward out of it |
| winch_drum | winch | PPA-CF | 1 | 40.7 | 40.7 | Line drum in one print, 6 teeth on its motor side; prints on its flat side, no support |
| winch_gear | winch | PPA-CF | 1 | 33.5 | 33.5 | Winch gear, 20 teeth, on the shaft's six sided end, one M3 x 8 through its hub; the hub runs in the bar over the posts |
| winch_shaft | winch | PPA-CF | 1 | 70.7 | 70.7 | Winch shaft with a coarse screw on it; prints standing on its thick end with a brim, no support |
| launch_bumper_l | launch | TPU | 1 | 22.3 | 22.3 | Bumper: two soft rings that stop the carriage; its foot sits on the square peg of the stop ear, one M3 x 8 from outside holds it |
| launch_bumper_r | launch | TPU | 1 | 22.3 | 22.3 | Bumper: two soft rings that stop the carriage; its foot sits on the square peg of the stop ear, one M3 x 8 from outside holds it |
| winch_finger_collar | winch | TPU | 1 | 2.6 | 2.6 | Soft rubbing finger, the same print twice, one M3 x 8 through its foot into the winch frame: holds the collar back a little so that it screws along the shaft |
| winch_finger_drum | winch | TPU | 1 | 2.6 | 2.6 | Soft rubbing finger, the same print twice, one M3 x 8 through its foot into the winch frame: a light brake on the drum, so the line does not overrun |

#### Printed totals

| material | parts | mass g | filament m (1.75 mm) |
|---|---|---|---|
| PLA | 24 | 3025 | 1014.2 |
| PPA-CF | 23 | 865 | 287.8 |
| TPU | 4 | 50 | 17.1 |

#### Screws, inserts and the other things

Only one kind of screw: M3 x 8. Brass inserts M3 x 4 x 5. 57 screws and 20 inserts in all (27 if the inserts of the two PLA try parts are not pulled out and used again: cover 3, yoke 4; the base may use 27 of the 40 inserts). Three more screws if the old ones of the motor's cover are gone.

| stage | place | screws | inserts | the screw goes into |
|---|---|---|---|---|
| 2 | motor plate onto the printed gearbox cover | 3 | 3 | insert in the cover |
| 2 | drive disc onto the white wheel | 4 |  | the white nylon wheel |
| 3 | bearing plate on the winch frame | 1 |  | plastic |
| 3 | the two soft fingers, through their feet into the winch frame | 2 |  | plastic |
| 5 | winch gear, from the side through its hub into the shaft | 1 |  | plastic |
| 5 | bar over the gears, into the first and the last post | 2 |  | plastic |
| 4 | yoke onto the sled | 4 | 4 | insert in the yoke |
| 4 | side plates onto the rail | 8 | 4 | insert in the rail on the left, plastic on the right |
| 4 | axle of the big gear, through its flange into the right side plate | 2 |  | plastic |
| 4 | spring pins, from above, 2 at the yoke and 2 at the front rail | 4 |  | the pin |
| 4 | soft bumpers, from outside into the square pegs | 2 |  | plastic |
| 4 | extension of the hand crank on the launch sleeve 1, crank on the extension 1 | 2 |  | plastic |
| 4 | launcher's feet, front | 2 | 2 | insert in the deck |
| 5 | two contact levers on the rail (3 each: foot, moving contact, fixed contact) | 6 |  | plastic |
| 4 | winch frame onto the rail's rear end | 2 | 2 | insert in the rail |
| 5 | motor plate's foot | 2 | 2 | insert in the deck |
| 5 | gear stand | 2 | 2 | insert in the deck |
| 5 | third contact lever, on the gear stand | 3 |  | plastic |
| 5 | electronics box: tab on the deck 1, lid 1, bar over the ESP32 1, motor driver 2 | 5 |  | plastic |
| 1 | small bar with three holes of the fit test |  | 1 | |

| other things | count | where |
|---|---|---|
| Pull springs, 165 mm long and 16 mm thick (Century C-243, Bunnings 0487961) | 1 to 3 | between the front rail and the yoke; the machine works with 1, 2 or 3 |
| One-way bearing, 20 mm hole, 47 mm outside | 2 | one in the drive gear, one in the big gear |
| Car wiper motor with its white wheel and its steel pin | 1 | behind the motor plate, printed cover instead of the steel one |
| Filament 1.75 mm, plain PLA | about 1 m | two 40 mm bits are the fuse of the drive (new ones every 10 shots with three springs); 40 mm bits with two melted heads keep pins, axle and rings on |
| Rope: Dyneema braid, 1 mm thick | 9 m | on the drum (12 would fit, but a loose loop then climbs over the rim); the other end is tied into the dart |
| Computer board ESP32-S3 DevKitC-1 | 1 | electronics box |
| Motor driver BTS7960 (IBT-2, the one with the big heat sink) | 1 | electronics box |
| Fuse holder for a wire with a 20 A fuse | 1 | electronics box |
| Piece of hole board, 55 x 31 mm, with the resistors | 1 | electronics box (firmware/base/WIRING.md) |
| Thin wire | about 3 m | six wires for the three contact levers |
| Cable ties | 2 | fuse holder in the box, strap of the Jetson |


# 4. Printing

Printer: Bambu X2D (bed 256 x 256 x 260 mm).

**Every setting is inside the files.** Drag a file into Bambu Studio, choose "Open as project", change nothing, put in the right filament, slice, print. One page shows
how: `base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf`. The one exception is the measuring card, it holds only the shape: printer X2D, 0.4 nozzle, light PLA, 0.2 mm.

You only need this to check what the program shows. It is the same for every plate of the dart and of the base: 0.2 mm layers, 100 % infill, 4 walls, hole compensation 0.

| | Supports | Brim |
|---|---|---|
| Dart | tree, build plate only, on the parts named below; none on the fit test | where the table below says so |
| Base | none, on no plate | 5 mm where the table below says so |

"X-Y hole compensation" is in Bambu Studio under Process, Quality (the name may move between versions).
If the fit tests say that a gap is wrong, the number is changed in the design (one table for each machine) and the files are made again; the slicer stays at 0.

Material:

- **PLA** for everything that is large and quiet, for the dummy parts and for every first try.
- **PPA-CF** (black, with carbon) for what moves and carries load. Hardened steel nozzle, never a brass one (the X2D comes with a hardened one).
  Main nozzle, spool outside, not through the AMS. Dry the spool first: on the printer's heatbed at 110 to 120 °C for 12 hours, under its cardboard box, turned over after 6 hours
  with gloves. Another brand: what its label says. Never in a kitchen oven. Wet filament prints weak. Wash the plate, then a thin coat of glue stick. Use the Bambu PPA-CF profile
  only if the label says so, else Generic PPA-CF. Fresh air in the room, gloves and glasses when you take supports off, a dust mask when you sand or trim it.
  The first black print is one small piece of 44 minutes: `docs/next_version/faster_print/BLACK_PLASTIC.md`.
- **TPU** (soft) for the base's bumpers and fingers and for the dart's nose and clamps. Slowly, from a spool outside, not through the AMS.

The order of the first prints is in "Start here" at the front of this guide.

## Dart prints

**Do not print the strong black dart yet, nor its covers and drills.** They wait for the three photos of the plastic dart (`docs/build/dart_one_evening/DART_ONE_EVENING.pdf`; a size only when a photo is not enough) and lie in the folder `WAIT_for_the_five_sizes`. **The black parts come in three goes, the body last: the next go only when the one before fits.** "Start here" says what is next.

The dart's print files (in `kedge/pack_v39`, round 11 in its folders called `ready`; `KEDGE_round11_what_is_in_each_file.pdf` in that folder shows each one):

| File | Print it now? |
|---|---|
| `3_dart_test_build_PLA.3mf` | the whole dart in plastic. **Printed already**, the version before this one (`kedge/pack_v37`). Print this one only when you are told to |
| `1_dart_fit_test_PLA.3mf` | only if parts of the plastic dart did not fit: it shows which gaps your printer needs |
| `1_dart_fit_test_socket_piece_only_PLA.3mf` | only if the holes for the white plug sockets were wrong |
| `1_dart_fit_test_soft_pieces_TPU.3mf` | together with the fit test |
| `round11_soft_parts_TPU.3mf` | yes: the soft bridge, collar, rings and dummy, with a new nose and clamps |
| `round11_key_PLA.3mf` | yes: the key of the ON plug, two of them |
| `round11_try_today_hard_pieces_PLA.3mf` | yes: the small plate, with its own sheet |
| `round11_try_today_soft_pieces_TPU.3mf` | yes: together with the small plate |
| `round11_dummy_cell_alone_PLA.3mf` | only if the dummy cell of the small plate is missing |
| `round11_drills_PLA_only_for_dry_tries.3mf` | **not yet**: only for the new body, dry tries |
| `round11_drills_PPA-CF.3mf` | **not yet**: after the drill test in the garden and the three photos. Print it twice: the pair that holds in the bucket goes into the dart, the other is the spare |
| `round11_covers_PETG.3mf` | **not yet**: together with the strong black parts |
| `round11_black_1_leg_and_small_pieces_PPA-CF.3mf` | **not yet**: the three photos of the plastic dart come first. Then this is the **first** black go |
| `round11_black_2_arms_caps_trays_PPA-CF.3mf` | **not yet**: only when go 1 fits |
| `round11_black_3_LAST_the_body_PPA-CF.3mf` | **not yet, always the last**: only when go 1 and go 2 fit |

What is in them (look up the size or the supports of one part here, nothing to set):

| Dart part | Material | Size on bed mm | g | Supports |
|---|---|---|---|---|
| frame | PPA-CF | 141 x 53 x 42 | 48.6 | tree, build plate only, brim 8 mm |
| tail_plate | PPA-CF | 38 x 42 x 4 | 4.2 | none |
| cover_top | PETG | 8 x 26 x 94 | 6.7 | none, brim 8 mm |
| hatch | PETG | 25 x 22 x 2 | 0.6 | tree, build plate only |
| cover_belly | PETG | 8 x 26 x 136 | 8.1 | none, brim 8 mm |
| nose | TPU | 36 x 41 x 20 | 6.5 | none |
| cap_L | PPA-CF | 27 x 15 x 17 | 1.3 | none |
| cap_R | PPA-CF | 27 x 15 x 17 | 1.3 | none |
| leg_carrier | PPA-CF | 19 x 15 x 26 | 2.7 | none |
| deck | PPA-CF | 101 x 22 x 1 | 3.0 | none |
| cell_pad_1 | TPU | 20 x 5 x 3 | 0.2 | none |
| cell_pad_2 | TPU | 20 x 5 x 3 | 0.2 | none |
| contact_bridge | TPU | 3 x 13 x 11 | 0.3 | none |
| spring_collar | TPU | 10 x 13 x 1 | 0.1 | none |
| cell_ring_1 | TPU | 18 x 18 x 0 | 0.1 | none |
| cell_ring_2 | TPU | 18 x 18 x 0 | 0.1 | none |
| on_key | PLA | 14 x 18 x 8 | 0.4 | none |
| camera_dummy | TPU | 14 x 14 x 19 | 2.5 | none |
| deck2 | PPA-CF | 99 x 22 x 1 | 2.9 | none |
| righting_leg | PPA-CF | 130 x 36 x 12 | 4.9 | tree, build plate only, brim 5 mm |
| leg_coupler_L | PPA-CF | 6 x 6 x 6 | 0.1 | none |
| leg_coupler_R | PPA-CF | 6 x 6 x 6 | 0.1 | none |
| drill_leg_L | PPA-CF | 42 x 28 x 20 | 5.0 | tree, build plate only |
| drill_leg_L_auger | PPA-CF | 20 x 20 x 98 | 8.8 | none, brim 5 mm |
| drill_leg_R | PPA-CF | 42 x 28 x 20 | 5.0 | tree, build plate only |
| drill_leg_R_auger | PPA-CF | 20 x 20 x 98 | 8.8 | none, brim 5 mm |
| coupler_L | PPA-CF | 9 x 22 x 8 | 1.5 | none |
| coupler_R | PPA-CF | 9 x 22 x 8 | 1.5 | none |


## Base prints

The base is printed in stages. One stage is printed, built and tested, then comes the next one: a wrong guess then costs one small plate and not the whole machine.
Each stage has its own folder in `base/stages` with its 3MF files and its sheet.

**Two folders hold the same launcher.** `base/print_sets` has it in the fewest files, with a book for every step: **to build it, follow `base/print_sets`** (BOOK_1 first). The
files of `base/stages` below are for testing one piece at a time, or for printing one part again. Never print both.

| Stage | File | Material | Time | Weight | When |
|---|---|---|---|---|---|
| 0 measuring card | `measuring_card.3mf` | PLA, light colour | 1 h |  |  |
| 1 fit test | `1a_fit_test_PLA.3mf` | PLA, brim 5 mm | 4 h 20 | 124 g |  |
| 1 fit test | `1b_fit_test_PPACF.3mf` | PPA-CF, brim 5 mm | 2 h 15 | 47 g | a few small pieces: the first print in PPA-CF |
| 2 motor | `2a_shaft_and_arm.3mf` | PLA | 4 h 10 | 145 g |  |
| 2 motor | `2b_motor_plate.3mf` | PLA | 5 h 05 | 226 g |  |
| 2 motor | `2c_check_sheet.3mf` | PLA | 10 min | 4 g | after the photos of the motor |
| 2 motor | `2d_cover_and_disc.3mf` | PLA | 3 h 10 | 118 g | after the photos of the motor |
| 2 motor | `2e_final_set.3mf` | PPA-CF | 6 h 55 | 180 g | when the PLA set of stage 2 fits |
| 3 winch by hand | `3a_frame_and_crank.3mf` | PLA | 6 h | 196 g |  |
| 3 winch by hand | `3b_winch_try.3mf` | PLA, brim 5 mm | 4 h 15 | 149 g | for the first tests of stage 3 |
| 3 winch by hand | `3c_soft_fingers.3mf` | TPU | 30 min | 5 g |  |
| 3 winch by hand | `3d_winch_final.3mf` | PPA-CF, brim 5 mm | 6 h 55 | 178 g | when the PLA set of stage 3 works |
| 4 launcher | `4a_deck_big.3mf` | PLA | 10 h 15 | 564 g |  |
| 4 launcher | `4b_rails.3mf` | PLA, brim 5 mm | 18 h 05 | 559 g |  |
| 4 launcher | `4c_deck_small_and_tools.3mf` | PLA | 10 h 55 | 499 g |  |
| 4 launcher | `4d_side_left.3mf` | PLA | 5 h 10 | 234 g |  |
| 4 launcher | `4e_side_right.3mf` | PLA | 4 h 55 | 220 g |  |
| 4 launcher | `4f_moving_try.3mf` | PLA, brim 5 mm | 15 h 50 | 460 g | for the tests WITHOUT springs. No spring ever goes on these plain plastic parts |
| 4 launcher | `4g_bumpers.3mf` | TPU | 3 h 40 | 46 g |  |
| 4 launcher | `4h_moving_final.3mf` | PPA-CF, brim 5 mm | 19 h 15 | 445 g | before the FIRST spring |
| 5 all together | `5a_gear_stand.3mf` | PLA | 6 h 20 | 284 g |  |
| 5 all together | `5b_three_gears.3mf` | PLA | 5 h 30 | 197 g |  |
| 5 all together | `5c_main_gear_lid.3mf` | PLA | 7 h 10 | 290 g |  |
| 5 all together | `5d_box.3mf` | PLA | 5 h 30 | 173 g |  |
| 5 all together | `5e_main_shaft.3mf` | PPA-CF, brim 5 mm | 1 h 35 | 42 g |  |

All stages together: PLA 4.4 kg in 116 h, PPA-CF 892 g in 37 h, TPU 51 g in 4 h.


If one part breaks or gets lost: every part of the finished base alone, already lying the right way round, is in
`base/out/d51/pack/grappstar_d51_print_pack.zip`, folder STL.

Do not print anything from `base/pack`: those are test pieces of an older base.

# 5. Base: print, build and test in stages

**The launcher you build comes from `base/print_sets` (BOOK_1 first).** The stages here have the same parts in smaller files, the same steps and the same tests: read them to look something up.

Six stages, from harmless to loaded. Go on only when a stage has passed; the last lines of each sheet say what to send back.

| Stage | What you do | What it proves | Motor | Springs |
|---|---|---|---|---|
| 0 | lay the open wiper motor in a printed card and take photos | the size of the motor | no, it stays unplugged | no |
| 1 | push printed pins, rings and screws together | which gaps your printer needs | no | no |
| 2 | cover, disc, shaft and test arm on the motor | the connection to the white wheel, the motor's strength | yes | no |
| 3 | turn the winch with a hand crank on a table | the winch couples in and lets go by itself | no | no |
| 4 | build the launcher, draw it with the hand crank, shoot a dummy | distance, strength of all loaded parts | no | yes |
| 5 | motor, winch, launcher and electronics together | the whole base | yes | yes |

What was guessed, how sure each guess is and how to check it: `base/spec/ASSUMPTIONS.md`. How the base works inside: `base/spec/D51.md`.

The motor's strength decides about the springs: when the scale shows less than 2.2 kg in stage 2, use two springs. Less than 1.5 kg: send the number before you go on.

General rules:

- Battery unplugged whenever a hand or a tool is in the machine.
- Brass inserts: soldering iron, 220 °C in PLA, 280 °C in PPA-CF. Slowly, straight, level with the surface, let it cool.
- A screw into plain plastic cuts its own thread. Turn it slowly, stop when the head touches. Taken out and put in again: turn it backwards first until it drops into the
  old thread.
- Turn everything by hand after each step. It must move freely before the next part goes on.
- Never lead a wire across something that moves: the gears and the winch turn whenever the motor turns.


## Stage 0: the measuring card

Files: `base/stages/0_measuring_card`. The same text to print: `0_measuring_card.pdf` in that folder.

The gearbox of your wiper motor has never been measured, and two printed parts have to fit it exactly. This card does the measuring: you lay the open motor in it and take four photos. If the white wheel lifts out easily, a fifth. The round holes in the card are at known places, so all the sizes can be worked out from the photos. You do not have to measure anything.

### Print

| File | Material | Settings | Time and weight |
|---|---|---|---|
| measuring_card.3mf | any PLA, one colour, best white or another light colour | 0.2 mm layers, no support, as it lies | about 1 h 5 min, 24 g |

No time to print? measuring_card_paper.pdf has the same dots for a normal paper printer. Print it on A4 at 100 percent (not "fit to page") and check the 100 mm line on it with a ruler.

### Get the motor ready

1. Unplug the motor from everything.
2. Take off the flat round steel cover, if it is still on. Keep it, and the small screws that held it, if you still have them.
3. Wipe the grease off the top edge of the gearbox and off the top of the white wheel, so the edges can be seen. Leave the grease in the teeth.
4. Lay the card on a table that has another colour than the card: a white card on a dark table, a dark card on white paper.
5. Lay the motor in the big opening of the card, open side up, with the long round can pointing out through the open end. The motor must not cover the four big holes in the corners.

### Take the photos

Normal camera (1x), no zoom, no flash, about 40 cm away. The whole card must be in every photo, sharp, with no bright reflections on the wheel. **Do not move the card or the motor between photos 1, 2 and 3.**

| ![](../../base/stages/0_measuring_card/img/photo_top.jpg "56 mm") | ![](../../base/stages/0_measuring_card/img/photo_left.jpg "56 mm") | ![](../../base/stages/0_measuring_card/img/photo_front.jpg "56 mm") |
|---|---|---|
| Photo 1: from straight above. | Photo 2: from the left, about half way down. | Photo 3: from the front, about half way down. |

1. From straight above.
2. From the left side, leaning about half way down.
3. From the front (the closed end of the card), about half way down.
4. Now lay the steel cover (inside facing up) and its screws, if there are any, in the opening. One photo from straight above.
5. Hold the white wheel with two fingers and try to lift it straight up, turning it a little. If it comes out easily, lay it upside down in the opening and take one photo from straight above, then put it back. If it does not come out easily, leave it in.

The pictures above are drawn by a computer to show the idea. Your motor will look a bit different.

### Send back

- The photos (as they come from the phone, not screenshots), in the chat.
- Did the wheel lift out easily: yes or no.
- Is the top of the white wheel flat, or does its middle or its edge stand up? Does a second pin stick up from it, and is that firm or loose?
- **The screws of the steel cover:** do you still have them? How many, and how long is the thread?
- **The two or three holes round the gearbox's edge:** hold one of your M3 x 8 screws to them. Does it screw in, drop through, or not go in? And how thick is the metal there? (Without the old screws the new cover is held by three of your M3 x 8, from above or from below. The answer decides which.)
- If you have a caliper: lay a ruler across the open gearbox and measure from the ruler's lower edge down to the flat top of the white wheel, and to its middle if that stands up. The photos give the same depths; two ways are better than one.

Then the cover and the disc that touch your motor are made to fit. The motor stays unplugged until the sheet of stage 2 (base/stages/2_motor/2_motor.pdf) says so.



## Stage 1: the fit test

Files: `base/stages/1_fit_test`. The same text to print: `1_fit_test.pdf` in that folder.

This small print shows how exact your printer really prints, before the big parts are made. Every joint of the base is on it, most of them in three sizes: one dot is tight, two dots is what the base uses now, three dots is loose. You only push things together and write down which one feels right. The fit test belongs to both sets of files, base/print_sets and base/stages.

### Print

| File | Material | What is on it | Settings | Time, weight |
|---|---|---|---|---|
| 1a_fit_test_PLA.3mf | PLA | A = the small keys (x2); B = the block with a square lug; C = the bar with round and six sided holes; D = the small bar with three wide holes; E = the plug with a six sided end; F = a short piece of the sled with teeth; G = the three thin rings; H = the strap with a square hole; I = the short plug with a rib; J = a short piece of the rail | 0.2 mm, 100 % infill, no support, brim 5 mm | 4 h 20 min, 124 g |
| 1b_fit_test_PPACF.3mf | PPA-CF | A = the small keys (x2); B = the plug with a six sided end; C = a short piece of the sled with teeth; D = the three thin rings; E = the short plug with a rib | 0.2 mm, 100 % infill, no support, brim 5 mm | 2 h 15 min, 47 g |

Print 1a now, with the PLA profile you want to use for the big parts. 1b is the same test for the black PPA-CF: print it before the first real PPA-CF part (dry the roll first, on the printer's own heatbed at 110 to 120 C for 12 hours under its cardboard box, turned over once with gloves; look first whether the spool can take that heat; never in the kitchen oven. Hardened nozzle, a thin coat of glue stick on the plate, door closed). The parts of 1a and 1b can be mixed: the machine has PPA-CF shafts in PLA holes.

| ![](../../base/stages/1_fit_test/img/1a_fit_test_PLA.jpg "85 mm") | ![](../../base/stages/1_fit_test/img/1b_fit_test_PPACF.jpg "85 mm") |
|---|---|
| 1a_fit_test_PLA | 1b_fit_test_PPACF |

### You need as well

- One of the two one-way bearings (the steel ring 47 mm wide, 20 mm hole).
- 2 screws M3 x 8 and 1 brass insert M3.
- A short piece of 1.75 mm filament.
- Tools: soldering iron, the key or screwdriver for the M3 screws, a caliper or a ruler.
- Nothing else, no glue. Do not file anything: a tight fit is a result too.

### Test

![](../../base/stages/1_fit_test/img/tests.jpg "165 mm")

![Test 4: the same small key (red) for both kinds of bearing. Only the side that looks at the steel ring changes.](../../base/stages/1_fit_test/img/key.jpg "120 mm")

1. **Round holes.** Push the round part of the plug into the three round holes. It should turn easily with two fingers and wobble as little as possible.
2. **Six sided holes.** The end of the plug should slide in by hand without force and turn the bar without much play.
3. **Small holes.** A piece of 1.75 filament should go through by hand and not fall out by itself.
4. **Bearing, outside.** First look: the steel ring should have a slot on its outside and one in its hole. If one of them is missing, stop and send a photo. Hold the wide nose of a small key to the outer slot. It goes in: use that side. It does not go in: turn the key round, the narrow nose fits. **Write down which one: wide or narrow.** Now lay a ring flat on the table, put the key into its pocket from inside, the right nose to the middle, and push the bearing in from above, its slot over the nose. It should go in by hand (the last bit a little harder, two small bumps press the key into the slot) and come out again by hand. The key sticks in its pocket: file its two broad sides, never a nose.
5. **Bearing, inside.** Push the short plug with the rib into the bearing's hole. Then hold the ring and turn the plug: one way it turns, the other way it grips. The rib does not go in: scrape its two sides, never its top. It has to grip at once and hold as hard as you can twist it by hand.
6. **Brass insert.** First measure one: how thick outside, how long. Then stand it, cold, on the three holes of the small bar. The right hole is the widest one it does NOT drop into. Melt it into that hole (soldering iron at about 220 °C, slowly, straight, level with the surface), let it cool and turn a screw in: the insert must not turn along or come up. **The iron burns:** hold only its handle, put it back in its stand each time, open a window.
7. **Screws in plastic.** The two holes of the block are narrow on purpose: the screw cuts its own thread, like at most places of the base. Put the strap on, the square lug in the square hole, and drive in 2 screws M3 x 8, slowly, only until the head touches. The heads must disappear in the strap and the strap must sit tight. Take one screw out and put it in again three times: it must still hold.
8. **Rail and sled.** Push the piece with the teeth through the piece of rail, teeth down. It must fall through by its own weight.
9. **Count your M3 x 8 screws and your inserts.** The base needs 57 screws (3 more if the old screws of the motor's cover are gone), the dart 5. Inserts: 19 stay in the finished base, 1 stays in this fit test, and 7 go into PLA parts that are only for trying. That is 27 in all, or only 20 when you pull those 7 out again and use them in the black parts. The dart needs 7, and 6 for its fit test.

### Write down and send

| Test | one dot | two dots | three dots | best one |
|---|---|---|---|---|
| 1  round holes |  |  |  |  |
| 2  six sided holes |  |  |  |  |
| 3  small holes for filament |  |  |  |  |
| 4  bearing in the rings |  |  |  |  |
| 6  brass insert, cold (the three holes: narrow, middle, wide) |  |  |  |  |

| Test | Choose one, or fill in | Your answer |
|---|---|---|
| 4  nose of the key that fits | wide / narrow |  |
| 5  plug in the bearing | fits / too tight / too loose |  |
| 6  the insert: thick, long | mm thick, mm long |  |
| 7  square lug in the strap | fits / too tight / too loose |  |
| 7  screw straight in plastic | holds / slips / will not go in |  |
| 8  sled in the rail | falls / slides / sticks |  |
| 9  M3 x 8 screws and inserts you have | number of screws, number of inserts |  |

**Passed** when two dots is right everywhere, or when one dot also works. Then print the next stage. If another size is better, one table is changed and all parts are made again with it, so please do not print the big parts before that.



## Stage 2: the motor

Files: `base/stages/2_motor`. The same text to print: `2_motor.pdf` in that folder.

The folder base/print_sets has the same launcher in the fewest files. **To build it, follow base/print_sets** (BOOK_1 first). This sheet is for testing one piece at a time, or for printing one part again.

This stage joins your wiper motor to the printed parts through the white wheel, and measures how strong the motor is. No springs and no launcher yet. The printed cover takes the place of the steel cover. Under it a disc sits on the white wheel and turns with it; a loose ring passes the turning on to the shaft, so nothing jams when the wheel does not sit exactly in the middle.

![All the parts in the order they go on. The numbers are used in the steps; the letters below only show where each part lies on its plate.](../../base/stages/2_motor/img/explode.jpg "128 mm")

### Print

| File | Material | What is on it | Settings | Time, weight |
|---|---|---|---|---|
| 2a_shaft_and_arm.3mf | PLA | A = the drill guide; B = the small gear; C = the loose ring between disc and shaft; D = the shaft with the flat round foot; E = thin ring 0.4 mm; F = thin ring 0.8 mm; G = the test arm | 0.2 mm, 100 % infill, no support | 4 h 10 min, 145 g |
| 2b_motor_plate.3mf | PLA | A = the motor plate | 0.2 mm, 100 % infill, no support | 5 h 5 min, 226 g |
| 2c_check_sheet.3mf | PLA | A = the check sheet | 0.2 mm, 100 % infill, no support | 10 min, 4 g |
| 2d_cover_and_disc.3mf | PLA | A = the new cover; B = the drive disc | 0.2 mm, 100 % infill, no support | 3 h 10 min, 118 g |
| 2e_final_set.3mf | PPA-CF | A = the new cover; B = the drive disc; C = the small gear; D = the loose ring between disc and shaft; E = the shaft with the flat round foot | 0.2 mm, 100 % infill, no support | 6 h 55 min, 180 g |

Print 2a and 2b when stage 1 has passed (they use its gaps); they do not depend on the photos of stage 0. **2c, 2d and 2e are still drawn from guesses: wait with them until the photos have been worked in.**

Print 2a to 2d in PLA first. If everything fits and the test is passed, print 2e (the same parts in PPA-CF) and swap them in. 2e: dry the roll first, on the printer's own heatbed at 110 to 120 C for 12 hours under its cardboard box, turned over once with gloves; look first whether the spool can take that heat; never in the kitchen oven. A thin coat of glue stick on the plate. Take the 3 brass inserts out of the PLA cover for it: a screw half way in, the hot iron on the brass, pull the screw with pliers.

| ![](../../base/stages/2_motor/img/2a_shaft_and_arm.jpg "56 mm") | ![](../../base/stages/2_motor/img/2b_motor_plate.jpg "56 mm") | ![](../../base/stages/2_motor/img/2c_check_sheet.jpg "56 mm") |
|---|---|---|
| 2a_shaft_and_arm | 2b_motor_plate | 2c_check_sheet |

| ![](../../base/stages/2_motor/img/2d_cover_and_disc.jpg "56 mm") | ![](../../base/stages/2_motor/img/2e_final_set.jpg "56 mm") |
|---|---|
| 2d_cover_and_disc | 2e_final_set |

### You need as well

- 3 screws M3 x 8 (4 more if the disc is screwed on as well) and 3 brass inserts M3.
- The small screws that held the steel cover.
- Pieces of plain PLA filament (1.75 mm), cut 40 mm long.
- A wooden board about 40 x 20 cm (a shelf, a chopping board) and 4 wood screws 3 mm thick; or two screw clamps that hold the foot of the plate on the edge of a table.
- A kitchen scale, some books, sticky tape, the 12 V battery and its wire with the 20 A fuse, vaseline or the old grease.
- Tools: soldering iron, the key or screwdriver for the M3 screws, a screwdriver for the wood screws, side cutters; perhaps a drill with a 2.5 mm bit, and then safety glasses.

> **Safety.** This motor does not stop for a finger. While the battery is connected nobody touches the shaft, the arm or the wheel, sleeves and hair tied back. Connect the battery last and take it off before you touch anything. Always through the fuse. **How to join the wires:** battery out. Twist 2 cm of bare wire of the battery wire (the one with the 20 A fuse) and of the motor together, tape round each joint by itself, and over every bare end that stays free. No thin clip leads: this motor can take over 10 A, they get hot. The yellow battery plug is the switch: battery out before any hand goes near. One person holds it and does nothing else.

### Put it together

1. **Check sheet first.** Lay the thin sheet on the open gearbox, the word UP on top, its small notch at the long can. All screw holes must line up. Look from straight above: the white wheel shows in the big hole with the same narrow gap all round (about 1 mm). If not, stop and send a photo from straight above.
2. Melt the 3 inserts into the front face of the new cover (1), the face without the big round hollow. Iron at about 220 °C for PLA, 280 °C for PPA-CF. They sit flush with the face. **The iron burns:** hold only its handle, put it back in its stand each time, open a window.
3. Grease the teeth of the white wheel and the worm again.
4. Put the drive disc (2) on the white wheel. The pin in the middle of the wheel goes into the middle hole, the second pin of the wheel goes into the slot beside it. The disc must lie flat on the wheel.
5. If the second pin is loose, or if you want to be sure: **safety glasses on**, push the drill guide into one of the four screw holes of the disc and drill with a 2.5 mm drill through it into the white wheel. Tape round the drill 20 mm from its tip: stop when the tape touches the guide, the hole in the wheel is then 6 mm deep. Screw in an M3 x 8. Do the other three the same way. Clean out all the chips.
6. Lay the loose ring (3) on the disc: the two blocks of the disc go into its two slots. Then the shaft (4), its two slots over the two blocks of the ring. A little vaseline on all the faces that slide.
7. Slide the new cover over the shaft down onto the gearbox. It must lie on the gearbox's edge all round without being pressed. If it stands off, something under it is too high: stop and send a photo. Then put the old cover screws back, a little at a time, all round. The holes are deep, no finger gets in there: stick each screw on the tool with a dab of vaseline.
8. You cannot turn the shaft by hand now: the motor's gearbox holds it, and that is right. But it must still wobble a little, and move up and down when you pull and push it: between 0.3 and 1 mm. More: take the cover off and put a thin ring on the shaft (0.4 or 0.8 mm). Nothing moves: do not switch on, loosen the screws and write it down, the cover then has to be thicker.
9. Red and black wire, a green one taped off. Hands away, battery on for ONE second: the shaft turns evenly. It stops or grinds: battery off, cover off, look.
10. **Vaseline on the shaft and into the round hole of the motor plate:** dry, this hole gets hot when the winch pulls. Slide the motor plate (5) over the shaft onto the cover, flat side to the cover, foot down. Look at the end of the shaft: the long can must point to the RIGHT. (The screws also fit turned by a third, that is wrong.) 3 screws M3 x 8. (A plate from the older file has 6 holes: it is just as good, use every second one.)
11. Screw the foot of the plate onto the board with the 4 wood screws, about in the middle of the board.

![Cut through the middle: the wheel (white) turns the disc (blue), the ring (yellow) and the shaft (dark).](../../base/stages/2_motor/img/section.jpg "96 mm")

### Test 1: does it turn

1. Nothing on the shaft yet. Hands away. Connect the battery for five seconds.
2. The shaft turns evenly, no clicking, no scraping, and the cover does not get warm. Swap the two wires: it turns the other way.
3. Put a piece of tape on the shaft as a flag and count the turns in 30 seconds.

### Test 2: how strong is it

![The arm is level when it touches the scale.](../../base/stages/2_motor/img/test.jpg "96 mm")

1. Test 1 showed which way the shaft turns with which wires. Choose the wires so that the arm will turn DOWN onto the scale on the side shown in the picture (on the other side is the thick pin of the plate).
2. Battery off. Hold the arm so that it points to the scale's side, a little above level, and slide it onto the shaft. Its round part has holes all round at three heights: turn it a little to and fro until you can look straight through at each height (that happens every 30 degrees). Push THREE pieces of filament through, one at each height.
3. Build up books and the kitchen scale on the board until the scale is just under the end of the arm. A few centimetres above or below level make no difference.
4. Set the scale to zero. Hands away. Connect the battery for ONE to TWO seconds, read the scale, disconnect. The motor stops against the scale; more than two seconds makes it hot.
5. Do this three times with a minute between. Write down the highest number each time.

| The scale shows | What it means |
|---|---|
| 2.2 kg or more, or the three pieces of filament snap | Strong enough for three springs with plenty to spare. |
| 1.5 to 2.2 kg | Good for two springs. For three, the small gear has to be changed first (send the number). |
| less than 1.5 kg | Send the number. The small gear gets fewer teeth: slower, but stronger. |

The filament is the fuse of the whole machine: if something jams, it snaps before a gear or the motor breaks. Push the old pieces out with a new one. In normal use there are two pieces, not three, and always plain PLA.

### Test 3: does it hold

With the battery off, press on the end of the arm by hand. It must not turn, only move a few millimetres. That is the worm in the motor holding. The whole machine relies on this.

### Before the motor goes into the launcher

The electronics are tested with the bare motor on this board, never for the first time in the launcher. Put the program on the small computer board (`firmware/base/README.md`, A to C), wire it on the table (`docs/build/ELECTRONICS_BUILD.pdf`, B1 to B12), then `firmware/base/BENCH_TEST.md` part 1 and `firmware/base/CALIBRATION.md`, sections 1 and 2. No springs before that.

### Send back

- The three numbers from the scale, and whether filament snapped.
- Turns in 30 seconds, both directions.
- How far the end of the arm moves by hand with the battery off.
- Which joints were too tight or too loose, and a photo of it all.



## Stage 3: the winch by hand

Files: `base/stages/3_winch_by_hand`. The same text to print: `3_winch_by_hand.pdf` in that folder.

The folder base/print_sets has the same launcher in the fewest files. **To build it, follow base/print_sets** (BOOK_1 first). This sheet is for testing one piece at a time, or for printing one part again.

The winch pulls the line in and also has to let it go in an instant when the dart flies. A collar on a coarse screw does both: turn the shaft one way and the collar walks into the drum's six teeth and takes it along, turn it the other way and the collar walks out again and the drum spins freely. This stage shows by hand that it works, without motor and without springs.

![All the parts in the order they go together. The numbers are used in the steps; the letters below only show where each part lies on its plate.](../../base/stages/3_winch_by_hand/img/explode.jpg "114 mm")

### Print

| File | Material | What is on it | Settings | Time, weight |
|---|---|---|---|---|
| 3a_frame_and_crank.3mf | PLA | A = the hand crank; B = the frame with three walls | 0.2 mm, 100 % infill, no support | 6 h, 196 g |
| 3b_winch_try.3mf | PLA | A = the round bearing plate; B = the collar with six teeth; C = the drum; D = the shaft with the coarse screw | 0.2 mm, 100 % infill, no support, brim 5 mm | 4 h 15 min, 149 g |
| 3c_soft_fingers.3mf | TPU | A = the soft rubbing fingers (x2) | 0.2 mm, 100 % infill, no support | 30 min, 5 g |
| 3d_winch_final.3mf | PPA-CF | A = the round bearing plate; B = the collar with six teeth; C = the drum; D = the winch gear (for stage 5); E = the shaft with the coarse screw | 0.2 mm, 100 % infill, no support, brim 5 mm | 6 h 55 min, 178 g |

Print 3a, 3b and 3c first and do all the tests with them. 3a and 3c are final parts. When everything works, print 3d (the same parts in PPA-CF, dry the filament first) and do tests 1 and 2 once more with them: these are the ones that stay in the machine.

| ![](../../base/stages/3_winch_by_hand/img/3a_frame_and_crank.jpg "85 mm") | ![](../../base/stages/3_winch_by_hand/img/3b_winch_try.jpg "85 mm") |
|---|---|
| 3a_frame_and_crank | 3b_winch_try |

| ![](../../base/stages/3_winch_by_hand/img/3c_soft_fingers.jpg "85 mm") | ![](../../base/stages/3_winch_by_hand/img/3d_winch_final.jpg "85 mm") |
|---|---|
| 3c_soft_fingers | 3d_winch_final |

### You need as well

- 3 screws M3 x 8. No brass insert.
- The line of the dart (braided, about 1 mm thick): 9 m, the length it has later in the machine (6 m do for these tests).
- A piece of board about 18 mm thick, 12 cm wide or wider, 30 cm or longer, and 2 wood screws 3 mm thick and 20 to 30 mm long (or strong string through the two holes, tied round the board).
- A kitchen scale and two small bags with rice or coins, one weighing 30 g and one 120 g.
- A full 2 litre bottle, a thick glove, vaseline, sticky tape, some heavy books. Tools: the key or screwdriver for the M3 screw, one for the wood screws, scissors.

### Put it together

1. The two soft fingers (1) onto the front wall inside the frame (2), 1 screw through the foot of each, straight into the plastic. They look the same and are the same. One will rub on the rim of the drum, the other on the outside of the collar: they stop both from turning by themselves. A finger does not get to the screws everywhere: stick them on the key with a dab of vaseline.
2. Push the end of the line from the groove of the drum (3) through the small hole into its big hole. Tie ONE figure of eight, pull it tight, and pull it back until it sits in its pocket. Nothing may stick into the big hole: the shaft must turn freely past the knot.
3. A thin film of vaseline on the coarse screw, on the ring at the end of that screw where the collar will stop, and on the round parts of the shaft. **That ring matters: dry, the collar can jam against it under a hard pull and the drum does not come free again.** None on the soft fingers and where they rub: they need the friction.
4. Hold the drum and the collar (4) side by side in the WIDE space of the frame, teeth to teeth: the drum next to the wall with the big round opening, the collar on the side where the crank will be. (The narrow space between the other two walls stays empty.)
5. Push the shaft (5) in through the big round opening, six sided end first: through the drum, then turn it so that the collar climbs onto the coarse screw, then through both walls until the six sided end sticks out on the other side.
6. Round bearing plate (6) over the thick end of the shaft, its small peg into the hole in the wall, 1 screw M3 x 8 straight into the plastic. Stop when the head touches.
7. Push the hand crank (7), handle outward, onto the six sided end until its tongue clicks: any of the six sides. Off again: pull the round end of the tongue away from the crank. Turn it slowly: nothing may scrape.

### Test 1: in and out

Look at the crank from its side. Turn it counter-clockwise: after a seventh of a turn, at most 0.3 of a turn when two teeth meet tip on tip, the collar has walked into the drum and the drum turns along. Turn it clockwise: after about a seventh of a turn the collar has walked out and the drum stands still. Do it 30 times, slowly and fast. It must work every time.

### Test 2: the free drum

Collar out. Wind 1 m of line onto the drum by hand. Hold the frame up in the air, its front wall (the one with the two screw holes) pointing DOWN, so that the line hangs straight down from the drum and touches nothing.

| Tie to the line | Should | If not |
|---|---|---|
| 120 g | pull the line off, slowly | The soft fingers press too hard: write it down |
| 30 g | not move | The drum runs too easily: write it down |

Then pull half a metre off with a quick jerk and stop dead. The drum may run on a little, but no loose loops may jump off it.

### Test 3: winding

Wind 5 m of line on with the crank, holding the line lightly tight with the glove and leading it slowly from side to side. The turns stay inside the two rims.

### Test 4: pulling

![The line leaves the TOP of the drum and runs over the board.](../../base/stages/3_winch_by_hand/img/bench.jpg "90 mm")

**Keep your feet away from under the bottle and never let the crank go while the bottle hangs: it spins back.** (Later the motor holds it.) Lay the board flat on the table and screw the frame with its front wall to the end of the board: 2 wood screws through the two holes in the front wall. The side with the crank must be level with the side of the board and of the table, so that the crank can swing past them. Weigh the board down with books. Lead the line over the far end of the board (stick a piece of tape on the edge) and tie it to the full 2 litre bottle on the floor. Lift it 20 cm with the crank and let it down again slowly, three times. No cracking, no jumping teeth, the frame does not bend. **Then the most important one, ten times:** lift the bottle a little, put it down so that the line is loose, turn the crank clockwise by about a seventh of a turn, and spin the drum with a finger. It must turn freely every time. It stays locked: more vaseline on the coarse screw and on the ring at its end.

### Send back

| Test | Result |
|---|---|
| 1  30 times in and out | all / failed how often |
| 2  120 g pulls the line off | yes / no |
| 2  30 g stays | yes / no |
| 2  after a jerk | tidy / loose loops |
| 3  5 m wound on | tidy / jumps over the rim |
| 4  2 kg up and down | yes / what happened |
| 4  drum free again after each lift | 10 of 10 / how often not |
| Anything too tight or too loose |  |

**Passed** when all lines are good. A photo of the drum with the line on it helps. (The free drum should start to turn at about 60 g.)



## Stage 4: the launcher

Files: `base/stages/4_launcher`. The same text to print: `4_launcher.pdf` in that folder.

The folder base/print_sets has the same launcher in the fewest files. **To build it, follow base/print_sets** (BOOK_1 first). This sheet is for testing one piece at a time, or for printing one part again.

The launcher throws the dart. Two or three long springs pull a sled forward along a rail; a yoke on the sled pushes the dart. To draw the springs, a gear pulls the sled back tooth by tooth. The gear has a gap without teeth: when the gap comes round, the sled is free and shoots forward by itself. In this stage you turn that gear by hand with the crank. No motor, no electronics. **Left, right, front and rear** are always meant as you see them when you stand behind the launcher and look the way the dart flies; the crank is on the left.

> **Springs hurt.** Three springs hold about as much energy as a hammer blow. Safety glasses on, always, for everybody in the room, from the moment the first spring is on. Nobody and nothing in front of the launcher, ever, **also not when the red bar is in**: it goes in only for the last part of the draw, and it stops the sled, not the dart. Fingers never on the rail, between yoke and ears, or on the springs while the sled is drawn back. Never shoot with an empty half pipe. In this stage only the dummy flies, never the real dart. By hand the dummy flies **without a line**: that is right here. Later, with the motor, it is tied to the line for every shot, and the real dart never flies without the line. An adult is with you for every shot.

![Finished, with one spring on, the crank on its extension and the winch from stage 3 on the rear end.](../../base/stages/4_launcher/img/ready.jpg "96 mm")

### You need as well

- 26 screws M3 x 8 and 12 brass inserts M3.
- The two one-way bearings (47 mm wide steel rings, 20 mm hole).
- The winch and the hand crank from stage 3. Tape the line's end to the drum: this stage works without the line.
- The springs, a thick glove, vaseline, and 2.5 m of the thin line of the dart (three pieces of 70 cm, one for each spring: it catches a spring that breaks).
- A luggage scale that goes to 15 kg, thin packing tape, a full 2 litre bottle and a full 1 litre bottle in a strong bag (3 kg), a thick board or strong box as a shield and something heavy to lean it on.
- Tools: soldering iron, the key or screwdriver for the M3 screws, a screwdriver for the wood screws, pliers, side cutters.
- A board about 60 x 40 cm, 11 wood screws 3 mm thick and 20 to 25 mm long, a crate of water or something else heavy to stand on the board. Or none of that: see **No board, no screws** below.
- A big cardboard box with a blanket in it, a tape measure, sticky tape (red if you have it: once round the handle of the red bar), safety glasses for everybody.

### Print

| File | Material | What is on it | Settings | Time, weight |
|---|---|---|---|---|
| 4a_deck_big.3mf | PLA | A = the big deck tile | 0.2 mm, 100 % infill, no support | 10 h 15 min, 564 g |
| 4b_rails.3mf | PLA | A = the front rail (with the two ears); B = the rear rail | 0.2 mm, 100 % infill, no support, brim 5 mm | 18 h 5 min, 559 g |
| 4c_deck_small_and_tools.3mf | PLA | A = the extension for the hand crank; B = the dummy dart; C = the small deck tile; D = the plain loose ring; E = the loose ring with a nose; F = the safety bar (print it in red if you can); G = the square blocks (x2) | 0.2 mm, 100 % infill, no support | 10 h 55 min, 499 g |
| 4d_side_left.3mf | PLA | A = the left side plate | 0.2 mm, 100 % infill, no support | 5 h 10 min, 234 g |
| 4e_side_right.3mf | PLA | A = the right side plate | 0.2 mm, 100 % infill, no support | 4 h 55 min, 220 g |
| 4f_moving_try.3mf | PLA | A = the small keys for the bearings (x2); B = the big gear; C = the sled (long, with teeth); D = the yoke (the wide fork); E = the drive gear; F = the gear axle (with the square); G = the launch sleeve (with the six sided cup); H = the spring pins (x4) | 0.2 mm, 100 % infill, no support, brim 5 mm | 15 h 50 min, 460 g |
| 4g_bumpers.3mf | TPU | A = the soft bumpers (x2) | 0.2 mm, 100 % infill, no support | 3 h 40 min, 46 g |
| 4h_moving_final.3mf | PPA-CF | the same parts as on 4f, with the same letters | 0.2 mm, 100 % infill, no support, brim 5 mm | 19 h 15 min, 445 g |

Order: 4a to 4g first. With the PLA parts of 4f do every test WITHOUT springs. Then print 4h (the same parts in PPA-CF, dry the filament first), swap them in (take the launcher apart in the reverse order of the steps) and only then hang in the first spring. **No spring on the PLA parts of 4f**: the plain yoke could crack when the bumpers stop it. The new yoke needs 4 brass inserts: pull them out of the PLA yoke (a screw half way in, the hot iron on the brass, pull the screw with pliers) or take new ones.

**Everything at 100 % infill**, also the big flat parts. An older sheet allowed 30 % for some: that sum was too good, do not use it.

| ![](../../base/stages/4_launcher/img/4a_deck_big.jpg "85 mm") | ![](../../base/stages/4_launcher/img/4b_rails.jpg "85 mm") |
|---|---|
| 4a_deck_big | 4b_rails |

| ![](../../base/stages/4_launcher/img/4c_deck_small_and_tools.jpg "85 mm") | ![](../../base/stages/4_launcher/img/4d_side_left.jpg "85 mm") |
|---|---|
| 4c_deck_small_and_tools | 4d_side_left |

| ![](../../base/stages/4_launcher/img/4e_side_right.jpg "85 mm") | ![](../../base/stages/4_launcher/img/4f_moving_try.jpg "85 mm") |
|---|---|
| 4e_side_right | 4f_moving_try, 4h |

| ![](../../base/stages/4_launcher/img/4g_bumpers.jpg "85 mm") |
|---|
| 4g_bumpers |

### Put it together

![Step 2: the same small key (red) for both kinds of bearing. Only the side that looks at the steel ring changes.](../../base/stages/4_launcher/img/key.jpg "105 mm")

![The launcher without the deck. The numbers are used in the steps.](../../base/stages/4_launcher/img/explode.jpg "170 mm")

**Every part has its screw.** Nothing in the launcher stays in place by a tight fit alone. A hole in the plan with no screw in it at the end means that one was forgotten.

1. **Inserts.** 2 into the deck (the two 4 mm holes just behind the two low steps at the front edge), 2 into the rear end of the rear rail (2), 4 into the LEFT flanks of the two rails (2 and 3; the right flanks have smaller holes, the screws go straight in there), 4 into the underside of the yoke (12). Iron at about 220 °C for PLA, 280 °C for PPA-CF; slowly, straight, level with the surface. **The iron burns:** hold only its handle, put it back in its stand each time, open a window.
2. **Bearings into the gears.** A small loose key joins each bearing to its gear. Hold the wide nose of a key to the slot on the bearing's outside. It goes in: that side looks at the bearing. It does not go in: turn the key round, the narrow nose fits. Never the narrow nose in a wide slot. Lay the big gear (4) down with its open seat up, put the key into the pocket from inside, the right nose to the middle, and push the bearing in with your thumbs, its slot over the nose. The last bit goes a little harder: two small bumps press the key into the slot. The same with the drive gear (6). The bearing now keeps the key in. For the springs the keys must be the strong black ones. **Now look with a torch along the slot of each bearing:** plastic must fill it from side to side. A gap of more than half a millimetre means: no key, or the wrong nose. Each bearing grips in one direction only. Look at the open side with the bearing and hold the gear still. DRIVE GEAR: the inner ring must grip when you turn it clockwise. BIG GEAR: the inner ring must slip when you turn it clockwise and grip counter-clockwise. Wrong way round? Drive gear: push the bearing out from behind with your thumbs. Big gear: push it out from behind with a pencil through its two holes, a little at each in turn. Then the other way up.
3. **Rails.** The big deck tile alone, without the small one, is your stand. Slide the foot of the right side plate (1, the one with the big SQUARE hole) back under the bridge on the tile until it stops, lower its front: the foot drops behind the low step. 1 screw at the front of the foot, and the plate stands by itself. Hold the rear rail (2) against the flat inner face of the plate, its square lugs in the square holes, 2 screws from outside. Then the front rail (3) in the same way, 2 screws. Turn each screw slowly and stop when the head touches: it cuts its thread in the plastic.
4. **Big gear.** Hold it in the slot under the rail, bearing towards the right side plate. Push the gear axle (5) in from outside: its square goes into the plate, its rib into the slot in the bearing. 2 screws through its round flange into the plate: **never leave these out, this axle carries the brake that holds the drawn springs.** Seen from the left, the gear must now turn clockwise only. **Against play in the brake:** the axle goes in with its rib to the FRONT. Take it out again and stick thin packing tape on the UNDERSIDE of the rib only (picture), one strip on the other, until the axle just still goes in by hand. The top side stays bare: there the steel presses when springs are drawn. Hold the axle and rock the gear: it moves less than before.
5. **Drive gear.** Its slot is just behind the big gear, bearing towards the right side plate again. Bring it up a little further back than its place, then push it forward into the teeth of the big gear. Hold it there and push the launch sleeve (7) in from outside, its rib in the slot of the bearing, until the cup is close to the plate. Turn the big gear until its long gap without teeth looks up into the rail.
6. **Left side.** Plain ring (8) onto the axle, ring with the nose (9) onto the sleeve, nose first. Left side plate (10) over both ends, 4 screws into the brass. The sleeve must turn freely one way and take the gears along the other way. If it is stiff, loosen all 8 screws and tighten them evenly. Now take the screw out of the foot, slide the launcher forward and lift it off the tile: it stands on its own two feet.
7. **Sled.** Yoke (12) onto the sled (11), its tongue into the slot, 4 screws from below. A thin film of vaseline on the sled's two running strips. **Before the sled goes in:** push the two soft bumpers (13) onto the square pegs of the two ears of the front rail, 1 screw into each from outside. Then slide the sled into the rail from the REAR end, round nose first, teeth down, all the way to the front. The bumpers press it back by about 3 mm: that is on purpose, so that the first tooth of the big gear always finds its gap. A strip of strong tape from the yoke to one of the ears holds the sled there until the winch is on, or it slides out at the rear.
8. **Winch.** The two square blocks (14) go into the two pockets of the WINCH, not of the rail (there they fall out), each with a dab of vaseline. Hold the winch with these pockets looking up, its six sided shaft end to the RIGHT, and push it onto the rail's rear end. 2 screws from behind, the long arm of the key in the screw; the holes are deep, so stick each screw on the key with a dab of vaseline. The holes do not line up: it is upside down. From now on the sled cannot slide out at the back. Take the tape off.
9. **Deck.** Slide the two deck tiles together from above: the big one is the right side (the motor stands there later), the small one the left, and the two low steps are at the front. Screw them to the board, the four holes round the two bridges first. Lift the launcher's nose a finger's width, slide both feet back under the two bridges until they stop, lower the nose: the feet drop behind the two low steps. Now press the nose down hard with your hand: the rear end must not lift at all. It does: take the launcher off, stick a layer of packing tape on top of each foot's rear tab, and try again, layer by layer, until the feet only just go under the bridges. (Every shot kicks the rear up. Without this play the bridges hold it; with play the gears would.) 1 screw at the front of each foot.
10. **Crank.** Extension (15) onto the six sided end on the left, 1 screw from the side through its cup, then the crank (16) onto the extension, 1 screw from the side as well. Turn the parts until the two holes stand in line.

![Step 4: the axle in its bearing, cut through, seen from the crank. Tape (orange, drawn too thick) only on the underside of the rib.](../../base/stages/4_launcher/img/tape.jpg "92 mm")

![One foot: its rear tab is under the bridge, its front edge behind the low step, one screw.](../../base/stages/4_launcher/img/feet.jpg "110 mm")

**No board, no screws?** Leave them out in step 9 and stand the launcher on the floor with weight on the deck: at least **2 kg for one spring, 4 kg for two, 6 kg for three.** A full 2 litre bottle is 2 kg. The first one stands in the right rear corner of the deck, close to the right edge; the next 2 kg (sugar, flour, sand in a flat bag) lie under the rail at the rear; the last bottle stands in front of the first. Nothing may touch the yoke or the springs when the sled goes back. Two screw clamps, or a belt pulled tight over the rear of the deck and round a table, hold just as well. Without weight the rear end jumps up by 2 cm with one spring and by 7 cm with three, just after the dart has gone. **By hand always weigh it down**, also with one spring. (With the motor side on it the launcher is heavier: then other words hold, on the sheet of the motor side.)

### Test 1: without springs

1. Push the sled up and down in the rail with a finger. Let it go: it must slide down to the rear by its own weight, over the whole length. Tight in the middle, where the two rails meet: the two rails are not quite in line. Put the sled across that joint, loosen all 8 screws of the two side plates by half a turn, move the sled to and fro, and tighten them evenly. Any other tight spot: write it down.
2. Hold the yoke at the front against the bumpers with one finger from behind. Look at the launcher from its left side and turn the crank COUNTER-CLOCKWISE. After a moment the teeth take the sled: let it go. The gear pulls it back.
3. Stop half way and let go of the crank: nothing moves. Turn the crank back: it turns free and the sled stays. (This is the backstop. It must never slip.)
4. Turn on. After a little more than one full turn from the start the sled comes free. Without springs it just stays at the rear. Push it to the front by hand.
5. Do this ten times. Then once more, slowly, with the red bar (18). At the rear end two lines are cut into the left edge of the rail, with the word BAR between them. When the front edge of the yoke stands between the lines, stop and push the bar from the left through the REAR window of the rail and out on the other side, right in front of the yoke. Hold it against the front edge of the window while it goes in, then let go: it slides back 3 mm and its hook sits behind the far wall. Now it cannot be knocked out. To take it out, push it forward and pull. Pull at the yoke: it cannot come forward any more.
6. Try the bar in the FRONT window too. It is for a draw that ends early, as the motor does it later with one spring. Rule: **the window just in front of the yoke, never one behind it. None free: no hand goes near.**

![Seen from the left and from above. The second line is still under the yoke: when the yoke's front edge reaches it, the sled flies.](../../base/stages/4_launcher/img/mark.jpg "130 mm")

![There the red bar goes through both walls of the rail, in front of the yoke. The front window is the free one.](../../base/stages/4_launcher/img/bar.jpg "130 mm")

**What the bar cannot do.** It goes in only for the last part of the draw: into the front window from 169 mm on, into the rear one from 210 mm on, and at 241 mm the sled flies. One push of the crank moves the yoke 50 mm. Before that nothing but the gears holds the springs: hands on the crank only. The bar stops the sled, not the dart. And it is made to hold the sled, not to catch a shot: if the sled ever hit it, look for cracks.

### Changing to the strong black parts

When: the tests without springs are passed, and **before the first spring goes on**. A calculation of the shot says why: when the bumpers stop the sled, the plain yoke is loaded up to its limit in the corner beside its middle block, already with one spring. The black one holds that more than twice over. Print the parts for the launcher in the strong black plastic (PPA-CF; dry the filament first). They are: the sled, the yoke, the four spring pins, the gear axle, the launch sleeve, **the two small keys**, and the winch's shaft and collar. The files: 4h and 3d; the black parts of the motor side are 2e and 5e, for later. The two big gears, the two rings and the drum stay as they are.

1. Springs off (sled at the front), crank off. Take the launcher off the deck, then apart in the reverse order of the steps.
2. The new yoke needs 4 brass inserts: pull the old ones out of the plain yoke (a screw half way in, the hot iron on the brass, pull the screw with pliers). New ones only when that fails: with new ones everywhere none of the 40 is left. Iron at about 280 °C for the black plastic. **The iron burns:** hold only its handle, put it back in its stand each time, open a window.
3. The two small black keys: the steel bearings have to come out of the two gears. First a pencil cross on the side of the steel that you see. Drive gear: push from behind with your thumbs. Big gear: push it out from behind with a pencil through its two holes, a little at each in turn. New key in, the cross looks at you again, then the grip test (BOOK_1, page 9).
4. Put everything together again with the black parts, fresh vaseline where it was before.
5. Do tests 1 and 2 of the winch and test 1 of the launcher once more. Then the first spring, see below.

### The first spring

> **No spring on the plain plastic parts.** The sled, the yoke, the gear axle and the launch sleeve in plain PLA are only for the tests without springs. The first spring too goes on only when the strong black parts are in (see **Changing to the strong black parts** above).

**Not yet?** In New South Wales nobody has checked yet whether this launcher needs a licence or a permit. An adult asks the police Firearms Registry in writing and waits for the answer. Everything up to here works without springs.

**1. Before any spring: hang each one.** Nobody has measured these springs. Glasses on, the thin line through the spring and tied to bag and hook. Hang the spring on a strong hook, let the bag with 3 kg down slowly by hand, 5 cm over a cushion, face and feet away. Measure the spring with its hooks. **We counted on 39 cm. 36 to 42 cm: go on. Shorter than 36 cm: it is stronger than we counted. Nobody draws, send the number.** (30 cm would be half as strong again.) Longer than 42 cm: do not use this spring.

**2. Before any spring: the pull test.** No spring is on, not even one: later too, take them off for it. Draw the sled half way with the crank and take the crank off. Hook a luggage scale to the yoke and pull it forward, along the rail, slowly, standing beside the rail and not in front of it: 5 kg before you use one spring, 10 kg before two, 15 kg before three. The sled may give up to 4 mm at the start, then it stands still. It slides: no springs, take the big gear out and look at the key and the rib. It gives more than 4 mm: the tape on the UNDERSIDE of the axle's rib is missing or worn, put on new tape (step 4). **Then the sled back to the front:** crank on, draw on until the sled comes free, push it to the front by hand.

**3. The spring.** Put it on at the marked place of "A shot", in daylight, not the evening before. Three people: one at the crank, the adult, one who only watches the way in. One is missing: no spring goes on.

1. **Safety glasses on, everybody.** Springs go on and come off only with the sled at the FRONT. Without a spring the sled slides back by itself: a second person holds the yoke against the bumpers, or a strip of strong tape does. **On the table, before the spring goes on:** the thin line through the whole spring, a small loop tied at each end, **48 cm from loop to loop.** Shorter, and it stops the sled in the middle of the draw.
2. The first spring goes on the RIGHT, away from the person at the crank. Its loop into the slot at the very front of the rail, the slot nearer to the rail. Push a pin (17) through from outside, **the small hole in the pin looking up**, through the line's loop too, until its flat plate touches.
3. Now lock the pin: 1 screw from above, right behind the pin's flat plate, down into the pin.
4. Glove on. **Face beside the launcher, never over the spring or in front of it:** if it slips out of the pliers it snaps to the front. First hang the line's loop in the fork with a bit of tape. Then pull the spring's loop back to the fork with pliers (about 1 kg), no finger in the fork. Pin through both loops, screw, the same way. The line hangs loose: if the steel ever breaks, the line catches the pieces.
5. **Stop here. Nobody draws yet.** Read "A shot" aloud, then do the 10 minute test (the next part), once. ** Only when it is good go on to "A shot".** When five shots with one spring are good: the second spring goes on the left side in the same way. **Two springs are the normal case.** A third one not before 20 good shots with two, and only for a counted series of 5 to 10 shots: it loads the plastic above the rear feet the most. **Do the 10 minute test again with every spring you add.** The third one goes on the right again, outside the first one and on the same two pins: take the pins out, hang both loops into their slots, and push each pin through both.

![One spring on the right side: a pin at each end, a screw from above right behind each flat plate.](../../base/stages/4_launcher/img/spring.jpg "130 mm")

### The 10 minute test, once, before the first shot

By hand only one thing holds the drawn spring: the one-way bearing in the big gear. So let it show that it holds, with nobody near.

1. Everything as for a shot (steps 1 to 4 of "A shot" say how to draw): free space, glasses, dummy in the half pipe, one spring.
2. Draw until the front edge of the yoke is just past the first line. Handle light? One hand stays on the crank until the red bar is in: into the rear window, from the left, only by its handle, no finger in the window. Only now let go. Mark the yoke's front edge on the rail with a thin pencil line.
3. Everybody goes back 3 m, behind the launcher, for 10 minutes. The adult and the one at the way in watch that nobody walks in front.
4. Come back from behind and look at the pencil line. **The yoke has moved less than 1 mm: good.** Bar out and shoot the dummy. **It has moved more, or it creaks: the brake is bad, and the yoke may lean on the red bar. Then only the bar holds the springs. Never pull the bar out first.** Now the adult takes the crank, everybody else stays behind: brings the handle up at the front and pushes it down slowly until the yoke comes off the bar, and KEEPS PUSHING. The other hand takes the bar out (a little forward, then pull). Push on: it shoots. Springs off, send a photo, do not draw it again.

### A shot

Print the two cards from `docs/safety` first and keep them beside you: `TEST_DAY_CARD_HAND` and `EMERGENCY_CARD` (an adult fills in the address and the phone numbers).

Where: outside on grass, or a hall, in daylight. Free space in front: **20 m long and 10 m wide** (5 m to each side), nobody in it. 15 m is enough only in front of a solid end: a brick wall, an earth bank or a closed fence, 2 m high, over the whole width, no window in it, nobody behind it. Launcher on its board on the ground, the heavy crate on the rear of the board. Put the box with the blanket where the dummy should land (table below), then look at the real distance and move it.

1. Glasses on. Look round: nobody in front. Look at the spring pins: every flat plate tight, every screw in. Stand a thick board or the side of a strong box upright between the springs and your face, leaned on something heavy, nobody holds it; your arm reaches round it and you still see the first line.
2. Sled at the front. Lay the dummy in the half pipe from above, its flat end against the yoke, its two side bumps over the edges.
3. Stand on the LEFT, behind the crank, everybody else behind you. Now use the crank like a ratchet: handle to the front (it runs free that way), **push it DOWN** to its lowest point, bring it up at the front again, push it down again. Never push it over the top: there it would tip the launcher. **Never let go of the crank while springs are drawn.** Bring the handle up slowly with your hand until it turns light: now the brake holds. **It does not turn light?** The brake does not hold. Keep holding, do not bring it up. Push on, over the top and right round, until it shoots (the heavy crate must be on the board for that), then springs off. If you let go, the springs fall back 4 mm and hit the brake about three times as hard as they pull, and that is nearly all the brake can take. It slipped out of your hand once? Finish that shot with slow hands, springs off, take the gears out and look at the teeth, the two keys and the axle's rib before you draw again. With every push the dummy goes back by about 5 cm, together with the yoke.
4. Count the pushes from the moment the dummy moves. The fourth push ends close to the first line, and in the fifth it flies, so go slowly now. Want to stop here? Front edge of the yoke just past the first line, red bar into the rear window. There is only ONE way to relax the springs: shoot the dummy. So never draw them when you could not shoot, and never leave them drawn for more than 10 minutes or in hot sun: the plastic gets soft.
5. The adult looks once more: nobody in front, and says "Clear". Red bar out. Call "Shot". Push on: it flies before this push is over. Your hand is low and far from the springs. **It does not fly, the crank breaks, the dummy falls out?** Handle up until it is light, then hands off: emergency card, box 4.
6. Bar in, or sled at the front, before anybody goes near. Then measure from the front edge of the deck to where it first touched the ground.

| Springs | Moving parts | Should fly (no line) | Good if between | Shots |
|---|---|---|---|---|
| 1 (right) | PPA-CF (4h) | 1.8 m | 1.3 and 2.6 m | 5 |
| 2 | PPA-CF (4h) | 3.9 m | 3.0 and 5.2 m | 5 |
| 3, if you have a third one | PPA-CF (4h) | 5.4 m | 4.2 and 7.0 m | 5 |

These distances are calculated, nobody has measured them yet: the dummy without a line, the launcher on the ground. Later, tied to the line, it flies a little less far, because the drum brakes it.

After every shot look at: **the inner corner above each rear foot** of the two side plates, the yoke's fork and lugs, the two ears of the front rail, the bumpers, the bridges on the deck, the screws, and the teeth of the sled. White lines, cracks or a gap that was not there before: stop and send a photo. **The thin line in each spring:** a bit of it hangs out at an end or between the turns? Sled at the front, pull it straight and push it back in before the next draw. A film from the side in slow motion with a ruler in the picture shows the speed (about 4, 6 and 7 m a second for 1, 2 and 3 springs).

### A day in the garden

- **The adult keeps the four spring pins**, at home or in a pocket. No pins, no springs, no shot. So nobody can load it alone.
- **Ground:** launcher on its board, never on bare soil. Short grass, or cardboard behind the board. Press each corner: the board must not rock.
- **Sand:** before every draw look at the gears. One grain can lock them. After the day brush them, wipe the old grease off the coarse screw, new vaseline.
- **Rain:** at the first drop shoot, or do not draw. Then a sheet over it. Never cover or carry a drawn launcher.
- **Wet line:** wind it in slowly through a dry cloth, held with a glove, not near the drum. No shot before the test with 120 g and 30 g is good again.
- **On the way:** springs and crank off, tape on line and gears. On arrival check all 8 screws of the side plates, both screws of the gear axle, and do the tests without springs.
- **Crank:** everybody uses the right hand, the face stays away from the rail. Three people while a spring is on: one at the crank, the adult, one at the way in.

### Send back

| Test | Result |
|---|---|
| 1  sled slides by its own weight | everywhere / tight at |
| 1  ten turns without springs | all / what happened |
| 1  backstop holds | always / slipped |
| 1  red bar goes in and holds | yes / no |
| Number of springs you have |  |
| Hang test, 3 kg: length of each spring |  |
| Distances, 5 shots each: with 1 spring |  |
| with 2 springs |  |
| with 3 springs |  |
| Cracks, loose screws, worn places |  |

**Passed** when every shot is in the range of the table, nothing cracked and nothing came loose. **Springs off before you put the launcher away:** sled at the front, glasses, glove, face beside it. Hold the rear loop with the pliers, rear screw and pin out, let the loop go slowly to the front, then the front pin. Never leave it in a car in the sun: the plastic gets soft and warps without looking broken. It happened? No spring goes on, all tests without springs once more.



## Stage 5: all together

Files: `base/stages/5_all_together`. The same text to print: `5_all_together.pdf` in that folder.

The folder base/print_sets has the same launcher in the fewest files. **To build it, follow base/print_sets** (BOOK_1 first). This sheet is for testing one piece at a time, or for printing one part again.

Everything comes together. The motor now does what your hand did in stages 3 and 4: turning one way it draws the launcher and lets it go, turning the other way it winds the line. It never does both, because of the one-way bearings and the collar on the coarse screw. First the parts, then every test again from the harmless one to the full one. **Left, right, front and rear** are meant as you see them when you stand behind the launcher and look the way the dart flies.

> **Rules.** Battery unplugged whenever a hand, a wire or a tool is in the machine. The emergency switch is **the yellow plug in the motor's battery wire, outside the box** (not the fuse inside it): know where it is. Safety glasses from the first spring on. Nobody in front. Free zone 20 x 10 m (15 m only in front of a solid end, see the test day card); only the adult who gives the command is near it, behind the launcher and behind a board. From the moment the draw begins the launcher counts as loaded, and only a shot empties it. Red safety bar in before a hand comes near a drawn sled, into the window just in front of the yoke; if it does not go in, nobody goes near. With springs on, no shot without the dart or the dummy **tied to the line**; nobody holds the line or stands on it. An adult is with you for every shot.

![Everything in its place, seen from the right.](../../base/stages/5_all_together/img/right.jpg "128 mm")

### Before you start

- Stages 1 to 4 are passed, and the final parts are in the machine: 2e, 3d and 4h, all in PPA-CF.
- The springs are OFF. The sled is at the front. The hand crank is off.

### You need as well

- 21 screws M3 x 8 and 4 brass inserts M3.
- The motor with its printed cover and shaft, the motor plate and the small gear from stage 2.
- Pieces of 1.75 mm filament, two cable ties, wire, vaseline. The computer board, the motor driver, the small hole board with the resistors, the fuse: how they are wired is in docs/build/ELECTRONICS_BUILD.pdf (with pictures) and firmware/base/WIRING.md (the short one).
- Two strong rubber bands, the springs, the dummy dart and the box with the blanket from stage 4. For the pulling test a luggage scale, a tree or a post, and a bungee cord or more rubber bands.
- Tools: soldering iron, multimeter, the key or screwdriver for the M3 screws, side cutters, pliers, a small file, a lighter, sticky tape, a strap for the Jetson, a thick glove, safety glasses for everybody.

### Print

| File | Material | What is on it | Settings | Time, weight |
|---|---|---|---|---|
| 5a_gear_stand.3mf | PLA | A = the gear stand | 0.2 mm, 100 % infill, no support | 6 h 20 min, 284 g |
| 5b_three_gears.3mf | PLA | A = the small bar for the computer board; B = the contact levers (print them in green if you can) (x3); C = the three equal gears (x3); D = the long bar with a big ring at one end | 0.2 mm, 100 % infill, no support | 5 h 30 min, 197 g |
| 5c_main_gear_lid.3mf | PLA | A = the main gear (two rings of teeth); B = the lid of the electronics box | 0.2 mm, 100 % infill, no support | 7 h 10 min, 290 g |
| 5d_box.3mf | PLA | A = the electronics box | 0.2 mm, 100 % infill, no support | 5 h 30 min, 173 g |
| 5e_main_shaft.3mf | PPA-CF | A = the main shaft (six sided) | 0.2 mm, 100 % infill, no support, brim 5 mm | 1 h 35 min, 42 g |

| ![](../../base/stages/5_all_together/img/5a_gear_stand.jpg "56 mm") | ![](../../base/stages/5_all_together/img/5b_three_gears.jpg "56 mm") | ![](../../base/stages/5_all_together/img/5c_main_gear_lid.jpg "56 mm") |
|---|---|---|
| 5a_gear_stand | 5b_three_gears | 5c_main_gear_lid |

| ![](../../base/stages/5_all_together/img/5d_box.jpg "56 mm") | ![](../../base/stages/5_all_together/img/5e_main_shaft.jpg "56 mm") |
|---|---|
| 5d_box | 5e_main_shaft |

All of this stays at 100 % infill: the gear stand, the gears and the shaft carry the motor's full force, and the box, the lid and the levers have such thin walls that less infill would save only 26 g.

### Gear stand and its three gears

![Seen from the right rear, the motor unit not in yet.](../../base/stages/5_all_together/img/stand.jpg "128 mm")

1. 4 inserts into the deck: 2 for the gear stand, 2 for the foot of the motor plate (the four 4 mm holes on the right half; the others are 3.4).
2. Gear stand (1) into its place between the low ridges on the deck, 2 screws. **Do this now, you cannot reach it later:** wind the bare end of a thin wire (about 60 cm long) once round one more screw and turn it right down into the small step on the front tower of the stand. The wire must be caught under the head. This is screw A of the third contact lever.
3. Winch gear from stage 3 onto the six sided end of the winch's shaft, its smooth hub pointing outward, away from the launcher, 1 screw from the side through its hub into the shaft.
4. Plenty of vaseline on the three round posts and in the three gears: dry, they eat nearly half of the motor's force. One gear (2) onto each post, teeth between teeth; the three are the same. Then the long bar (3) over the ends of all three posts and round the hub of the winch gear, and 2 screws into the first and the last post. The bar does not want to go on? Never force it. The rear rail with the winch can stand a millimetre too high or too low: loosen the 2 screws of the stand AND the 4 screws that hold the rear rail to the two side plates (2 on each side), put the bar on, then tighten first the rail, then the stand. (Do this now: with the motor in its place you cannot reach the right-hand ones any more.) Turn one gear by hand: all three turn, and the winch gear with them.
5. Feel every pair of gears: hold one, the other must rattle a tiny bit. No rattle or it runs stiffly: file the teeth lightly where they shine. Do not go on with tight gears. Then turn the whole row ten full turns: it must run evenly all the way.

### The contact levers

![The left lever. The right one is the same part, on the other wall.](../../base/stages/5_all_together/img/lever.jpg "104 mm")

1. Take the bare end of a thin wire (about 60 cm long), wind it once round screw A and turn the screw right down into the step on the wall. The wire must be caught under the head.
2. The same with a second wire and screw B, down through the end of the lever, right down.
3. The LEFT lever goes in from ABOVE, from the side the ear is in the way: flat along the wall, down behind the ear, then its foot onto the square lug. Hold it with screw C. Screws A and B now stand a little less than 1 mm apart. Press the lever: they touch. Let go: they part. Nothing to adjust.
4. The RIGHT lever on the other wall has the same three screws, but it goes on straight from the side. **Tape the wires of each lever at three places:** below the lever, at the foot of the side plate, at the box. Pull at each wire: it may reach no spring and no gear. Both levers sit on the OUTSIDE of the front rail, just in front of its two ears with the soft bumpers. When the sled is at the front it presses the RIGHT lever; a dart lying in the half pipe presses the LEFT one.

### The motor unit

![Pulled apart, seen from the left rear.](../../base/stages/5_all_together/img/unit.jpg "160 mm")

1. The motor is still on its plate from stage 2: pull the three bits of filament out, take the test arm off and unscrew the foot from the board.
2. Small gear onto the shaft, its teeth towards the plate, its smooth hub outward. The two bits of filament do NOT go in yet: the small gear must slip on the shaft for test 1.
3. Vaseline on the thick round stub of the motor plate. Main gear (6) onto it, the big ring of teeth towards the plate. Main shaft (7) into its six sided hole, thin end out.
4. Stand the unit on the deck on the right of the launcher and slide it to the left between the two ridges. The main shaft goes into the cup of the launch sleeve, the teeth go between each other. If it stops, turn the three gears a little. Never push hard. Keep a hand on it until the 2 screws through the foot are in: alone it falls over. The main gear and the first of the three must rattle a tiny bit too; if not, loosen, push the motor unit forward, tighten.
5. Third lever (5), before the small computer (the Jetson) goes in: its screw A is in the gear stand already. Put its second wire and screw B in now. Then in from the front, low, 2 cm further back than its place, then up under the main gear and forward onto its lug, screw C from the motor's side. It stands slanted, its point against the main gear from below.

### Test 1: by hand, no battery, no springs

![From the left rear: the crank with its extension goes on the six sided end.](../../base/stages/5_all_together/img/left.jpg "112 mm")

1. Crank with the extension on. Counter-clockwise, seen from the left: the sled goes back as in stage 4, but now all gears turn along, and the drum stands still and free. Nothing may scrape. The third lever clicks 6 times in one turn of the main gear.
2. Turn on until the sled comes free, push it to the front.
3. Clockwise: after a fifth to a quarter of a turn (first the play of the crank, then the collar) the drum begins to turn, and the big gear under the rail stands still.
4. Wind the line onto the drum this way, 9 m (not more: it would climb over the rim), held lightly tight with a glove, the turns side by side. Stick its end to the drum with a bit of tape. (Test 2 needs 2 m of it for a moment; then tape it back.)
5. Turn counter-clockwise by about a fifth of a turn: the drum is free again.

### The two bits of filament

The small gear and the motor's shaft have three pairs of small holes. Turn the gear until you can look through all of them. Use the two pairs nearest the teeth: a 40 mm piece of 1.75 filament straight through each, one end melted to a head, the other end left as it is, then one turn of tape round the hub over their ends, so that they cannot shake out. Do NOT cut them shorter: about 4 mm must stand out, so that you can get them out if the motor ever dies while the launcher is drawn. They are the fuse of the whole machine: if anything jams, they break first. **Always plain PLA filament, never a screw or a nail.** With three springs a draw takes up to 70 percent of what they hold, so then put two new ones in every 10 shots. Now the crank only moves by about a tenth of a turn: the motor holds everything. Crank and extension off: they stay off when the motor runs.

### Electronics

![The box from above, lid off, no wires drawn.](../../base/stages/5_all_together/img/box.jpg "114 mm")

1. Fill the box on the table. Computer board into its place, plugs to the outside, the small bar (8) over its end: one end in the slot, 1 screw at the other. The computer board does not go straight down: hold it about 6 mm away from the wall with the opening, lower it, slide its plugs into the opening, then press it down. Motor driver on its two pins, 2 screws in the other two corners. Small hole board down into its two grooves. Fuse with a cable tie.
2. Box onto the deck from the LEFT, about 1 cm behind its place (the winch hangs in the way from behind). Then push it forward: its two tongues go under the two bridges. 1 screw through the tab on its left.
3. Wires as in docs/build/ELECTRONICS_BUILD.pdf, chapter 5, with its meter checks. The contacts: right lever to pin 21, left lever to pin 41, lever for the bumps to pin 40; the second wire of each to GND.
4. Lid in from the left in its two grooves, 1 screw.
5. The Jetson into its rim on the front of the deck, a strap through the two slots. It is not needed for the tests below.

### Tests 2 to 6: with the motor

The commands and what the screen must show are in firmware/base/BENCH_TEST.md. Do them in this order. Go on only when a test is good.

**Where to type a command:** in the Serial Monitor of the Arduino program, on the computer that is plugged into the box with the USB cable (line ending "Newline"). One line, then Enter. It wants the long form with the brackets, as in BENCH_TEST.md. On the rover computer use its console instead (`python3 -m grappstar base console`): there the short words `clear`, `cock`, `arm`, `fire`, `stop` are enough.

| Test | BENCH_TEST.md | Good when |
|---|---|---|
| 0  Was the motor tested on the table with its electronics? | part 1, and CALIBRATION.md, 1 and 2 | both done. **Not done: no spring goes on.** Before that the current limit could act anywhere between 3 and 13 A |
| 2  Contacts, direction, friction | part 2, A (its step 2 was test 1), then CALIBRATION.md, 3b | every lever shows on the screen when you press it. FORWARD: the top of the main gear moves to the front of the launcher. BACKWARD: the drum winds. If not: battery out, swap the two motor wires |
| 3  Draw and shot with two rubber bands on the spring pins, no line, nothing in the half pipe | part 2, B | 5 times drawn and let go, stop works, pulling the yellow plug stops everything and nothing moves by itself |
| 4  One spring, dummy on the line | part 2, C | flies 1.6 m (1.1 to 2.3), highest current about 3 A, 5 shots |
| 5  Two springs (the normal case), three only after 20 good shots with two, and only for 5 to 10 counted shots | part 2, C | 3.4 m (2.6 to 4.6) with about 4 A; 4.7 m (3.7 to 6.2) with about 5 A; 5 shots each |
| 6  Pulling | CALIBRATION.md, 4 | the scale shows what the screen says; the frame of the winch does not bend |

**Does it stand still?** Now, with the motor side on, it weighs about 6 kg: with one or two springs it stands by itself. (Only now. By hand, without the motor side, it always needs weight on the deck.) With three springs the rear end hops about 2 cm just after the dart has gone. That does no harm; screwed to a board it stays down.

**Before test 3: a string on the yellow plug.** Tie the half of the yellow plug that comes from the battery to the deck, and a string of 3 m or more to the other half; leave that wire a little loose. Test it with the springs off: motor running, one pull at the string, the motor stops. (If the motor driver itself breaks, it can start the motor and shoot, and the program cannot stop that.) From now on: after every shot and before anybody walks up, pull the string first.

**Nothing flies after `fire`? Nobody moves for 2 minutes.** It can still come. Then stop, pull the string, and look from behind, from 3 m. **Sled not at the front: press no button any more, not `clear`, not `cock`, not `fire`.** The screen can say READY although the sled only hangs on the line. Go on with "It is drawn and the motor does not run any more", step 1. The same when it flew but the screen does not say so: no new command before you have looked. Stop during the shot locks the screen as well. It opens only when somebody has looked and says so twice: the sled is at the front.

**Before test 4:** same place, same free space (20 m long, 10 m wide) and same box with the blanket as in stage 4. Take the tape off the line, lead its end forward through the hole in the yoke and tie it to the dummy: through the hole in the flat end, a thick knot in the window; pull hard at it once. Before every shot the line must lie straight from the drum to the dummy, no loops. (The line keeps the dart straight in the air, so the real dart never flies without it.)

**A look before every shot:** the spring pins, flat plate tight and every screw in. The LEFT contact lever stands free as long as the half pipe is empty (stuck closed, the base believes a dart is there and shoots empty). **The drum must run free. Test it before the first draw of a day and after every pull:** sled at the front, dart in, then type `{"id":4,"cmd":"jog","dir":1,"ms":800}`. **Once. Not longer and never a second time, or the gear takes the sled.** The sled must still stand at the front. STOP, yellow plug out. Now pull 10 cm of line off the drum by hand: it must run off easily. It does not: **no shot.** Grease the coarse screw and the ring at its end. **And before you wind in:** no loop of line hangs over the rim of the drum. If one does, yellow plug out, lay it back by hand.

**When the winch pulls: 1 minute at most, then 3 minutes rest.** The shaft rubs in the hole of the motor plate, and plain plastic gets soft from about 54 degrees (calculated, never measured). Over 30 degrees in the shade: no pulls.

**After 5 shots with springs the motor rests 30 minutes**, yellow plug out, in the shade (calculated: it warms by about 33 degrees and needs that long to lose two thirds).

Stop and send a photo when: the two bits of filament break (they should not, but see the 10 shots above), the current goes over 7 A, the motor gets too hot to touch, a gear jumps a tooth, or anything turns white or cracks. When the dummy flies well every time, use the real dart, first with one spring.


### It is drawn and the motor does not run any more

It happens: empty battery, broken wire, a fault, or no shot after `fire`. Mostly the one-way bearing holds the sled. Sometimes only the line does.

1. **First nobody touches anything: no button, no hand.** Then only with the adult, and only in this order. (Worked out and tried in the simulation, never on a real machine.) Yellow plug out, everybody back, nobody in front, glasses on, two people. Only the adult goes on, from behind.
2. **Is the line hard like a guitar string?** The adult puts one finger on it from behind, between drum and rail. **It gives way about 1 cm:** normal, go to step 3. **It is hard: the sled hangs on the line, not on the gear.** Do nothing of this list, go to the table **The line is hard**, right below it.
3. The line gives way: red bar in from the left, into the window just in front of the yoke. No window is free there: no hand goes near. Everybody out, ask for help in the chat.
4. Try to find the fault. If the motor runs again, and you had sent `fire` before: the rover computer is locked, and only its console opens it. Type two lines while the bar is still IN: `i looked, the sled is on the gear, the line is soft`, then `i looked from 2 m, the red bar is in`. Then bar out, everybody away, shoot. (The yoke leans on the bar? Never pull it out: leave it, everybody back, ask for help.) Nothing flew again: no second try with `clear` and `cock`. Plug out, wait 2 minutes, then **feel the line again first, as in step 2.** Hard: the table **The line is hard** below, no crank. It gives way: bar in again as in step 3, then go on with step 5.
5. If not: tape off, and the two bits of filament out of the small gear: push the plain end in with the pliers, the head comes out on the other side, grip it there and pull. No room on that side: cut the head off and pull the plain end. It may click once.
6. **Free the drum.** Turn the small gear by hand, about a quarter turn, so that the top of the big main gear moves to the FRONT, until it stops. Never push on past the stop: behind it are the springs. Now pull lightly at the line between drum and rail: **the drum must turn.** It does not: no crank, everybody back, ask for help in the chat.
7. Extension onto the six sided end on the left, with its screw. Crank on, handle to the front, **without its screw**. Something must lie in the half pipe: dart or dummy.
8. Everybody behind the launcher. Bar out. (The yoke leans on the bar? Push the crank first until it comes off, keep pushing, then the bar out.) Push the handle down: it shoots. **Not shot? Read step 9 before you touch the handle again.**
9. Not shot yet? **Never bring the handle up again:** that locks the drum, and the shot then throws the crank round. Pull the crank off, put it on again with the handle to the front, push down.

**The line is hard.** No button helps. The bits of filament and the crank stay as they are. **Line, winch, gears and motor hold the springs now: if one gives way it shoots by itself, at any moment.** So: everybody else back, nobody in front, the adult behind the board, glasses on, near only to do the next step. One question after the other, from the top:

| Question | Yes | No |
|---|---|---|
| A  Does the dart or the dummy still lie in the half pipe? | go to B | Do not cut. Everybody out, ask for help in the chat. |
| B  Is the red bar in? | go to C | go to D |
| C  Does the yoke lean on the red bar? | Never pull the bar, never cut the line. Everybody back, ask for help in the chat. | The adult takes the bar out, from behind, on the left. With the bar in, the springs would stay loaded after the cut. Go to D. |
| D  Is everybody else back, is nobody in front, has the adult glasses on and a board in front of the face? | The adult cuts the line between drum and rail, from behind, with side cutters. It shoots at that moment. | Do that first. |

### Taking apart

Everything comes apart in the reverse order of the steps. These five wear out first, and you can change each of them without taking the rest apart. **Before you start: sled at the front, nothing drawn, battery unplugged.** Glasses on when a spring comes off.

| Part | How |
|---|---|
| A spring | 1 screw from above at each end, pull both pins out to the side. |
| A soft bumper | Springs off. Push the sled back by a hand's width. 1 screw from outside, pull the bumper to the rear and off. |
| A contact lever | Left: screw C out, then up and out. Right: first the springs on that side off, screw C out, off to the side. Third: first the Jetson out, screw C out, then the way it came. |
| The two bits of filament | Tape off, push the plain end in, pull at the head. The new ones do not go in? Something is in front of the hole: springs off, let the motor turn for a moment, unplug it, try again. |
| The line | Its knot sits inside the drum. Springs off. Take out the screw in the hub of the winch gear, then the screw of the round bearing plate, and that plate. Pull the winch's shaft out to the left and turn the collar with your other hand meanwhile. Lift the drum out. New line and knot as when you built the winch, vaseline on the screw, everything back in the same way. |

### Send back

| Test | Result |
|---|---|
| 1  by hand: scraping, tight places |  |
| 1  the third lever clicks 6 times | yes / no |
| 2  levers on the screen, direction | right at once / wires swapped |
| 3  rubber bands, 5 times | all / what happened |
| 4  one spring: 5 distances, highest current |  |
| 5  two springs: 5 distances, highest current |  |
| 5  three springs: 5 distances, highest current |  |
| How long a draw takes | about ... s |
| 6  scale against screen |  |
| How warm the motor gets after 5 shots | cold / warm / too hot to touch |
| Broken bits of filament, cracks, loose screws |  |

**Passed** when all six tests are good. Then the base is ready for the rover: `docs/rover/MOUNTING_SHEET.pdf`. Take the electronics box off first, 4 of the 11 holes for the rover are under it. And no pull with the winch before the tipping test on that sheet.


# 6. Dart build

The dart is the KEDGE v37. It is built from three documents:

- **The run sheet** (`kedge/pack_v38/KEDGE_round10_run_sheet.pdf`, a separate PDF: print it alongside this guide): printing, every assembly step
  in order, taking it apart, the wire cut list, first power-up, motor direction test. It is the newest one and the steps here have its numbers. The plastic dart that is
  printed already is the version before: what is different on it stands in `ELECTRONICS_BUILD.pdf` section 4.0 ("which body do you have?").
- **`docs/build/ELECTRONICS_BUILD.md`** (also as PDF): soldering skills, the pad to pad wiring table, a meter check
  after every group of wires, flashing, first power-on, bench tests with pass numbers, charging, troubleshooting. Its
  section 4 is the dart.
- **`firmware/dart/BENCH_TEST.md`** (below): the bench checks for the firmware.

LEFT is your left when the dart's NOSE POINTS AT YOU. "Seen from the LEFT" means the nose is on your right.

## Order of work

1. The test build in PLA (`3_dart_test_build_PLA`, everything hard on one plate, printed already, and `3_dart_soft_parts_TPU`): put the whole dart together once without electronics and
   take the three photos of the dart evening (the sheet `docs/build/dart_one_evening/DART_ONE_EVENING.pdf`), one word with each: tight, good or loose. No measuring: only if a photo is not enough you are asked for one of the five sizes at a time. This plastic body gets only its two small motors and **never a battery cell**. Steps 3 to 9 are for the next body.
2. Parts do not fit? Only then print the two fit test files (`1_dart_fit_test_PLA`, `1_dart_fit_test_soft_pieces_TPU`) and find your notch numbers (the fit test sheet, short form in run sheet section 0). The motor
   gauge first: it says whether the two right-angle motors fit.
3. Flash the bare XIAO (section 8.2 of this guide), set the MP1584 to 5.04 V, prepare the motors (electronics guide, steps D1 to D5).
4. The frame: brass inserts (run sheet section 3), then the battery contacts with their wires and the battery board, both right-angle motors, sockets and capacitor
   (its steps 4.1 to 4.5, electronics guide step D6). **No battery cells yet.**
5. Wire both decks on the bench, held apart by the tray racks: the lower deck's own ends first, then the upper deck (run sheet step 4.6, electronics guide
   steps D7 to D10). Meter check, then power them once on the bench supply (D11).
6. Only now the two battery cells, each with a ring of Kapton round its button, their soft clamps and the voltage check (4.7, 4.8). From here on the 3-pin socket and the battery board are live: tape over them,
   loop plug out. Then both decks slide in from the tail together and the last joints are made (4.9, 4.10).
7. **First power in the dart and the direction test of the two right-angle motors (4.11), then the flat sides of the motor stubs (4.12): lid, covers and tail cover are still
   off**, nothing is on the motor shafts. Then the two round shafts and the drills, their wires pulled in and soldered from above (4.13 to 4.15).
8. Then close it: lid, covers, line, tail cover, leg (one pod cap at a time comes off for it and goes back on), nose (4.16 to 4.22).
9. The rest of `BENCH_TEST.md` (below), then the pull test of the line and the drill bite test (run sheet section 9).

Power loop plug OUT before any wire moves, before USB goes in, and whenever the dart is not being tested.

## Dart wiring (pin map)


*From `firmware/dart/WIRING.md`:*

### KEDGE dart wiring (firmware v5.3, dart v37)

This sheet is the pin map and the checks. The soldering itself, joint by joint with a picture of every pad, is in
`docs/build/ELECTRONICS_BUILD.md` section 4. The wire list is `kedge/pack_v38/wire_cut_list.csv`: 48 wires, 47 of them laid
through the dart, number 16 is the diode's own lead at the XIAO. The wire numbers below are its numbers. All are fitted on the first build; only the
camera's three (20 to 22) may stay out.

**Which body?** Only the **strong black body** (file `round11_black_3_LAST_the_body_PPA-CF`) is the NEW BODY (round 11). Any other plastic is the PLASTIC TEST BODY, also with a slot in its tail cover (the small plate has such a cover). It gets the two small motors only and
**never a battery cell** (`docs/build/ELECTRONICS_BUILD.md` 4.0 A). This sheet is for it, with the changes in ELECTRONICS_BUILD 4.12.
For the new body: wire 1 is 40 mm and wire 3 is 65 mm long. The rear plate lies on a soft bridge and must be free to move 1 mm, so wire 3 gets a loose bow and
solder on its first 3 mm only. A soft ring lies over each cell's rim, on top of the Kapton. A soft collar sits over the battery spring. The ON plug sits in the key with the crossbar.

**LEFT is your left when the NOSE POINTS AT YOU.** "Seen from the LEFT" = the nose is on your right.

#### Rules for every step

1. **Battery unplugged.** Pull the power loop plug (the ON switch in the tail) before you touch any wire, and leave it
   out until the step says so. The first XIAO died from wiring with the battery live.
2. USB unplugged while you solder. Never have USB and the power loop plug in at the same time.
3. Heat shrink on before you solder, not after: on the pins of the two white sockets, the capacitor's legs, the diode and the drill motors' tabs.
   Joints on a board get none. Keep the iron off the PLA.
4. After each solder joint, tug the wire gently. It must not move.
5. **The cells go in late**: after both decks are wired, metered and powered once on the bench supply. From then on the BMS and the 3-pin charge
   socket are live, also with the power loop plug out: tape over both, and touch only the pads you are told to. On a cell only the button is plus,
   the rim round it is minus: a ring of Kapton lies over the rim (`docs/build/ELECTRONICS_BUILD.md`, D12).

#### Pins

Pin map (firmware v5.3, dart v37):

| XIAO pin | Goes to | What it drives |
|---|---|---|
| D0 / D1 | DRV#1 AIN1 / AIN2 (wires 33, 34) | deploy motor: swings both drill pods |
| D2 / D3 | DRV#1 BIN1 / BIN2 (35, 36) | righting leg motor (the web page and the code still call this channel "kick") |
| D8 / D9 | DRV#2 AIN1 / AIN2 (37, 38) | both drill motors together |
| D6 / D7 | nothing | (no foot on this dart; DRV#2 B stays empty) |
| D4 / D5 | INA219 + BNO085 SDA / SCL (29 to 32) | the two sensors |
| 3V3 | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN (23 to 26) | logic power |
| GND | MP1584 OUT-, INA219 GND, capacitor - (17, 27, 48) | |
| D10 | optional video switch (MOSFET gate) | nothing else; leave it empty on the first build |

What the boards are: XIAO = the thumbnail-sized board with the USB-C socket (the computer). DRV#1 and DRV#2 = the two
small motor driver boards (DRV8833). INA219 = the current sensor, the board with one large resistor. BNO085 = the tilt
and motion sensor. MP1584 = the small 5 V supply board with a tiny brass screw. VTX = the video transmitter.

Motors to drivers:

| Driver pad | Wire | Goes to |
|---|---|---|
| DRV#1 AOUT1 / AOUT2 | 39 / 40 | deploy motor red / black |
| DRV#1 BOUT1 / BOUT2 | 41 / 42 | leg motor red / black |
| DRV#2 AOUT1 | 43 and 45 | RIGHT drill red **and** LEFT drill black |
| DRV#2 AOUT2 | 44 and 46 | RIGHT drill black **and** LEFT drill red |

- **The LEFT drill is swapped on purpose**, so the two screws turn opposite ways.
- **Pad names on the driver boards** (Pololu 2130 layout, parts side up, counted from the end with the two SQUARE pads):
  logic row GND, VMM, BIN1, BIN2, AIN2, AIN1, SLP, FLT; motor row GND, **VIN**, BOUT1, BOUT2, AOUT2, AOUT1, AISEN, BISEN.
  **VIN is the motor supply** (these sheets call it VM). In the dart the square end points to the tail and the logic row
  is on the left. A purple generic board prints other names: VCC = VM, EEP = SLP, IN1 to IN4 = AIN1, AIN2, BIN1, BIN2,
  OUT1 to OUT4 = AOUT1, AOUT2, BOUT1, BOUT2.
- FLT (or ULT) and VMM stay empty. On the BNO085 only VIN, GND, SDA and SCL are used.

#### Power path

- Cells and BMS, then the power loop plug (2-pin socket at the tail face, left: the ON switch), then the MP1584 IN+ pad
  and the INA219 VIN+ pad (wires 8, 9), INA219 VIN- to DRV#1 VM (10) and on to DRV#2 VM (11). The INA219 therefore reads
  motor current only. All motors together take under 2 A, so 9, 10, 11 and the drivers' grounds 13, 14 are thin 26 AWG; 22 AWG (thick)
  is only on 1, 3, 7, 8 and 12.
- Ground: BMS P- to MP1584 **IN-** (12); from MP1584 **OUT-** on to DRV#1 GND and DRV#2 GND (13, 14), to the XIAO (17) and the VTX (19).
  The MP1584 joins IN- and OUT- on its own board. **Check it with the meter first: IN- beeps to OUT-.** If it does not on your
  board, wire 13 comes from IN- instead.
- MP1584 set to **5.04 V before anything is connected to it**. Its OUT+ goes through the Schottky diode (stripe toward
  the XIAO) to the XIAO 5V pad (15, 16).
- **The capacitor (470 to 1000 uF, 6.3 V or more, the most uF that fits its cup) sits on the XIAO's side of the diode**, XIAO 5V to GND (47, 48; the striped leg is
  minus), not across the MP1584 output: it keeps the XIAO running through a short break in the battery contact. Its two wires (28 AWG)
  are soldered to its legs **before** it goes into its cup; they hang out of the tail at the right until both decks are in.
- Deck 2's sides: the deploy motor's wires 39, 40 lie on the RIGHT of the MP1584 (with wire 9), the leg motor's 41, 42 cross over in front of
  the deck and lie on its LEFT. Six wires do not fit on one side.
- The other wires, from pad to pad:

| Wire | From | To |
|---|---|---|
| 1 | Front spring (under cell 1's flat base) | BMS B- |
| 2 | BM strip tab (the thin strip between the cells) | BMS BM |
| 3 | Rear plate (at cell 2's button) | BMS B+ |
| 4 | BMS B- | Charge socket pin 1 |
| 5 | BMS BM | Charge socket pin 2 |
| 6 | BMS B+ | Charge socket pin 3 |
| 7 | BMS P+ | Power loop socket pin 1 |
| 18 | MP1584 OUT+ | VTX 5V in |
| 20 | VTX 5V in (same pad) | Camera + (red) |
| 21 | VTX GND (same pad) | Camera - (black) |
| 22 | Camera video (yellow) | VTX video in |
| 27 | XIAO GND | INA219 GND |
| 28 | INA219 GND | BNO085 GND |

- 3-pin charge socket at the tail face, right: bench only, its pins are the bare cells. A cap sits on it, except for charging and measuring. **The power loop plug never goes in
  there: it would short a cell.** Try that once before the cells go in (ELECTRONICS_BUILD, D6).
- **Before use the pack must read 7.4 to 8.4 V** (3.7 to 4.2 V a cell). **Under 7.4 V: charge first.**
- **INA219 marking.** The large resistor must read **R100** (0.1 ohm). R010 or R050 makes every current read 10 or 2
  times too low, and the motor stops would never trip: do not fit such a board.

**Battery unplugged. Find the SLP pad** (before wires 23 and 24; it is part of step D1 in the electronics guide, and some papers call it "step B6"). On each motor driver find the pad named SLP,
nSLEEP or EEP. Meter on **ohms** (beep mode only catches a dead short): that pad to VM. **It must read 10 kilohm or more, or `OL`.
Less means it is tied to the motor supply on this board: do not connect 3V3 to it.** On the Pololu layout the board pulls SLP up through a
large resistor, which is fine; wires 23 and 24 are fitted all the same. On a generic board with a solder bridge from
SLP to VCC, open the bridge first and measure again.

#### Meter checks before the first power

Battery unplugged (power loop plug out), USB unplugged. First on the bench, before the two decks get their first power, with no cell in the dart; then
once more in the dart, after the last joints. **By then the cells are in and the BMS is live: keep the meter's
probes off the BMS and off the 3-pin charge socket.** Everything below is measured at the pads of the boards (the motors' own tabs cannot be reached any more). Meter on beep:

- No beep between any AOUT pad and any BOUT pad. No beep between XIAO pins next to each other.
- DRV#2 BOUT1, BOUT2 and XIAO D6, D7 beep to nothing.
- DRV#1 GND beeps to DRV#2 GND and to both minus pads of the MP1584 (IN- and OUT-). DRV#1 VM beeps to DRV#2 VM.
- VM to GND, 5V to GND, 3V3 to GND: a short chirp is a capacitor charging and is fine. A steady beep is a short: find it
  before power.
- Meter on ohms, only in the dart with the motors soldered on: DRV#1 AOUT1 to AOUT2 (the deploy motor) and BOUT1 to BOUT2 (the leg motor) read about 20 to 60 ohms.
  After run sheet step 4.15 also DRV#2 AOUT1 to AOUT2: both drill motors side by side, about 5 to 20 ohms. Never 0.0, never `OL`.
- By eye, after step 4.15: DRV#2 AOUT1 holds the RIGHT drill's red and the LEFT drill's black. AOUT2 holds the RIGHT drill's black and the LEFT drill's red.
- Meter on volts, in the dart, loop plug still out: loop socket pin 1 (red probe) to MP1584 IN- (black): 7.4 to 8.4 V, no minus sign. 0 V: the BMS is asleep
  (`docs/build/ELECTRONICS_BUILD.md` section 4.11).

#### Optional: video power switch (since v4.1, skip it on the first build)

Camera and VTX use about two thirds of the battery while the dart waits. With this switch the Jetson (or the web page
buttons `video on` / `video off`) can turn them off between shots; the firmware also turns them off when the battery
is low (6.8 V) and back on when the dart is armed. Without the switch nothing changes: the video is always on and the
firmware's D10 output drives nothing.

Parts: one AO3400A N-channel MOSFET (SOT-23; on a small SOT-23 adapter board it is much easier to solder), one 100 ohm
and one 100 k resistor (1/8 W or 0603), heat shrink.

**Step V1. Battery unplugged, USB unplugged.** Find wire 19 (MP1584 OUT- to VTX GND). Cut it about 30 mm from the VTX.
**Step V2. Battery unplugged.** Solder the MP1584 end of wire 19 to the MOSFET **S** (source) pin, the VTX end to the
**D** (drain) pin. Solder the 100 k resistor from **G** (gate) to **S**.
**Step V3. Battery unplugged.** Cut a white wire (28 AWG, 120 mm). Solder the 100 ohm resistor to the gate, the wire
to the other end of that resistor, and the wire's far end to **XIAO D10**. Heat shrink over everything, nothing bare.
Tape the heat-shrunk MOSFET beside the VTX. No place is modelled for it.

**Step V4. Battery unplugged. Meter on beep:** VTX GND must **not** beep to XIAO GND (the switch is the only path);
MOSFET S must beep to XIAO GND. If VTX GND beeps to XIAO GND, something else (a screw, a shield, the camera ground) joins
them: find it, or the switch does nothing (no harm, just always on).
**Step V5.** Antenna on the VTX, then power on: the page shows `video on` and the RC832 shows a picture. Press
`video off`: the picture goes. Press `video on`: it comes back within about 2 s.

#### Power-on check

This is run sheet step 4.11: both decks in the frame, all joints made, **lid, covers and tail cover still off**, nothing on the motor
shafts, the two drill motors not connected yet (they come with step 4.15). (The two decks alone were powered once before that, on the bench supply:
`docs/build/ELECTRONICS_BUILD.md` section 4.8, part A.)

1. **Battery unplugged.** Look over the joints. Nothing touches the motor shafts.
2. USB only, power loop plug out: the cable goes straight into the XIAO. Flash the firmware if it is not on yet (README.md). Serial
   Monitor at 115200. Type `z`: expect `0x40` and `0x4a` (or `0x4b`).
3. Antenna on the VTX (it can burn out without one). Unplug USB. Insert the power loop plug, a finger on the white socket (the tail
   cover holds it later, not yet; the same when you pull the plug). Nothing moves, nothing gets
   warm. Join WiFi `KEDGE`.
4. Open `http://192.168.4.1`. The status must show `IDLE`, `INA219 ok`, `BNO085 ok`, rail 7.4 to 8.4 V, and
   `battery ok` (under 7.4 V, or if it says `low` or `critical`: charge the cells first).
5. Go on with BENCH_TEST.md. While the deploy motor runs keep a finger on top of it: the lid that holds it down is not on yet.

#### Drill direction check

(BENCH_TEST.md step 4.) Hold "drills in" (key `3`) and look at each screw from its motor end toward its tip: the **LEFT
screw turns anticlockwise, the RIGHT screw clockwise**. Then both pull themselves into the ground. Each motor drives its
screw directly, so the screw turns the way its motor does.

- Both wrong: **first count the dimples** on the drills, one = left, two = right. A drill fits on the wrong arm too. Exchanged: change the drills, touch no wire.
- Both wrong and the dimples right: battery unplugged, swap the two thin wires at DRV#2 AIN1 and AIN2 (37, 38). Check again.
- Only one wrong: battery unplugged, swap that drill's own two wires at AOUT1 / AOUT2.

The other two motors, seen from the LEFT: key `1` turns the deploy stub **anticlockwise** (the drills swing down), key
`2` turns the leg stub **clockwise** (the leg lifts off the tail and goes over the nose). Wrong way round: battery
unplugged, swap that motor's two wires at its driver (39 / 40, or 41 / 42). Always fix a direction in the wiring, never by
changing a sign in the firmware.

Left out here, you do not need it to build (firmware/dart/WIRING.md has it): Why these pins (for whoever changes them).


The wiring in five parts (the numbers match the cut list). The whole drawing on one sheet, to zoom in on a screen: `docs/build/electronics/dart_v37.svg`.


![Part A: cells, battery board and the two white sockets](electronics/dart_v37_a.png)



![Part B: motor supply and grounds](electronics/dart_v37_b.png)



![Part C: 5 volts and video](electronics/dart_v37_c.png)



![Part D: 3.3 volts and the two sensors](electronics/dart_v37_d.png)



![Part E: orders to the motor drivers, and the motors](electronics/dart_v37_e.png)


### Dart wire cut list

Which way each wire runs inside the dart: the run sheet and the 3D wire guide show it.


*From `kedge/pack_v38/wire_cut_list.csv`:*

| # | from | to | colour | gauge | cut length mm | note |
|---|---|---|---|---|---|---|
| 1 | Front spring (B-, cell 1 base) | BMS B- | black | 22 AWG | 35 | solder to the spring tab before the spring goes into the frame; out the front bulkhead's left window to the BMS's front end |
| 2 | BM strip tab (between the cells) | BMS BM | white | 26 AWG | 40 | solder it to the tab in your hand; no cell is in yet; the tab sits 0.4 under the cell tops |
| 3 | Rear plate (B+, cell 2 button) | BMS B+ | red | 22 AWG | 70 | out the rear bulkhead's left window, forward beside cell 2 |
| 4 | BMS B- | Charge socket pin 1 (JST-XH 3-pin, right, tail face) | black | 26 AWG | 140 | balance charge; behind the rear bulkhead to the right header |
| 5 | BMS BM | Charge socket pin 2 (JST-XH 3-pin, right, tail face) | white | 26 AWG | 90 |  |
| 6 | BMS B+ | Charge socket pin 3 (JST-XH 3-pin, right, tail face) | red | 26 AWG | 90 |  |
| 7 | BMS P+ | Power loop socket pin 1 (JST-XH 2-pin, left, tail face) | red | 22 AWG | 75 | the shorting plug is the ON switch |
| 8 | Power loop socket pin 2 | MP1584 IN+ | red | 22 AWG | 180 | round behind the rear bulkhead to the right, forward on the RIGHT beside the cells, up over the front bulkhead (never over the cells: they go in later) |
| 9 | MP1584 IN+ (same pad) | INA219 VIN+ | red | 26 AWG | 120 | the buck taps before the shunt; back along the MP1584's right edge, across between the two boards to the LEFT and down the long window (round 7: 26 AWG, all the motors together take under 2 A) |
| 10 | INA219 VIN- | DRV#1 VM (marked VIN) | red | 26 AWG | 70 | motor supply, 6.8 to 8.4 V; up the long LEFT window, straight across the top of DRV#1 to its right row |
| 11 | DRV#1 VM (marked VIN) | DRV#2 VM (marked VIN) | red | 26 AWG | 50 | deck 2 neighbours |
| 12 | BMS P- | MP1584 IN- | black | 22 AWG | 70 | main ground |
| 13 | MP1584 OUT- | DRV#1 GND | black | 26 AWG | 70 | the MP1584's two minus pads are joined on the board (check: meter beeps IN- to OUT-) |
| 14 | DRV#1 GND | DRV#2 GND | black | 26 AWG | 55 |  |
| 15 | MP1584 OUT+ (5.04 V) | Schottky anode (diode stripe toward the XIAO) | orange | 24 AWG | 120 | set and check 5.04 V BEFORE connecting; 1N5817 or SS14 in heat shrink, at the XIAO end |
| 16 | Schottky cathode (stripe) | XIAO 5V | orange | 24 AWG | 30 | keep it short: the diode sits on the XIAO's 5V pad |
| 17 | MP1584 OUT- | XIAO GND | black | 24 AWG | 125 |  |
| 18 | MP1584 OUT+ | VTX 5V in | orange | 26 AWG | 85 | down through deck 2's left window |
| 19 | MP1584 OUT- | VTX GND | black | 26 AWG | 75 |  |
| 20 | VTX 5V in (same pad) | Camera + (red) | orange | 28 AWG | 115 | these three may stay out on the first build (18 and 19 go in): fit the camera, do not wire it yet; over the front bulkhead on the right, beside the carrier, through the camera hole |
| 21 | VTX GND (same pad) | Camera - (black) | black | 28 AWG | 125 |  |
| 22 | Camera video (yellow) | VTX video in | yellow | 28 AWG | 130 |  |
| 23 | XIAO 3V3 | DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN) | red/white | 28 AWG | 100 | wakes the driver; first the meter in ohms: SLP to VIN 10 kilohm or more, or OL (WIRING.md step B6) |
| 24 | DRV#1 SLP | DRV#2 SLP | red/white | 28 AWG | 50 |  |
| 25 | XIAO 3V3 | INA219 VCC | red/white | 28 AWG | 70 | down the short RIGHT window |
| 26 | INA219 VCC | BNO085 VIN | red/white | 28 AWG | 55 | deck 1 neighbours |
| 27 | XIAO GND | INA219 GND | black | 28 AWG | 75 | down the short RIGHT window |
| 28 | INA219 GND | BNO085 GND | black | 28 AWG | 55 |  |
| 29 | XIAO D4 | INA219 SDA | blue | 28 AWG | 60 | I2C SDA; down the short LEFT window |
| 30 | INA219 SDA | BNO085 SDA | blue | 28 AWG | 55 |  |
| 31 | XIAO D5 | INA219 SCL | green | 28 AWG | 55 | I2C SCL; down the short LEFT window |
| 32 | INA219 SCL | BNO085 SCL | green | 28 AWG | 55 |  |
| 33 | XIAO D0 | DRV#1 AIN1 | purple | 28 AWG | 95 | deploy (along deck 2's left edge) |
| 34 | XIAO D1 | DRV#1 AIN2 | grey | 28 AWG | 90 | deploy (along deck 2's left edge) |
| 35 | XIAO D2 | DRV#1 BIN1 | purple | 28 AWG | 90 | righting leg (along deck 2's left edge) |
| 36 | XIAO D3 | DRV#1 BIN2 | grey | 28 AWG | 85 | righting leg (along deck 2's left edge) |
| 37 | XIAO D8 | DRV#2 AIN1 (only AIN1: NO bridge to BIN1) | purple | 28 AWG | 65 | drills |
| 38 | XIAO D9 | DRV#2 AIN2 (only AIN2: NO bridge to BIN2) | grey | 28 AWG | 65 | drills |
| 39 | DRV#1 AOUT1 | Deploy N20 + (red) | red | 28 AWG | 110 | v37: over the front bulkhead, down the right channel, across and down the lead passage behind the holder, forward under the cradle's front wall to the end-cap tabs (never across the belly hooks) |
| 40 | DRV#1 AOUT2 | Deploy N20 - (black) | black | 28 AWG | 125 |  |
| 41 | DRV#1 BOUT1 | Leg N20 + (red) | red | 28 AWG | 175 | v37: down the right channel, across and down the lead passage, in at the back of the holder's slot to the end-cap tabs (solder before the holder goes in; 40 mm slack). On deck 2: cross to the LEFT in front of the deck, back along the MP1584's left edge, across between the two boards to DRV#1 (six wires do not fit on the right) |
| 42 | DRV#1 BOUT2 | Leg N20 - (black) | black | 28 AWG | 185 |  |
| 43 | DRV#2 AOUT1 | Drill motor RIGHT + (red) | red | 28 AWG | 155 | deck 2's right edge forward, a service loop aft beside the boards (35 mm), out of the right rail's lead slot (x 60.5 to 61.5, z 13.5 to 15.9), into the arm's lead hole on the shoulder's top (silicone wire) |
| 44 | DRV#2 AOUT2 | Drill motor RIGHT - (black) | black | 28 AWG | 160 |  |
| 45 | DRV#2 AOUT1 (same pad as the RIGHT red) | Drill motor LEFT - (black)  SWAPPED | black | 28 AWG | 170 | reversed on purpose: the pair counter-rotates (left pod = left-hand auger, as v35) |
| 46 | DRV#2 AOUT2 (same pad as the RIGHT black) | Drill motor LEFT + (red)  SWAPPED | red | 28 AWG | 170 |  |
| 47 | Capacitor + (long leg, 470 to 1000 uF) | XIAO 5V (the Schottky's cathode side) | orange | 28 AWG | 65 | solder it to the leg BEFORE the capacitor goes into its cup; out to the RIGHT past the rope block, hanging out of the tail; after the decks are in, up behind them to the XIAO. On the XIAO side of the Schottky: it holds the XIAO up through a cell-contact bounce |
| 48 | Capacitor - (striped leg) | XIAO GND | black | 28 AWG | 65 | as 47 |


## Dart bench tests


*From `firmware/dart/BENCH_TEST.md`:*

### KEDGE dart bench test (firmware v5.3, dart v37)

Goal: every motor turns the right way and stops on its own, both sensors work, the current limits are real numbers, the
dart rights itself from its back and its sides, and one full anchor and release runs on soil. About 1 hour.

The dart has three motor channels: the pods (they swing both drills down), the righting leg, and the two drills. Every
direction is set by the wiring, never in the firmware. LEFT is your left when the nose points at you; "seen from the
left" means the nose is on your right.

**First flash and first look: README.md "First flash", then come back here.**

#### First: the board alone on a USB cable (20 minutes)

The small computer of the dart, nothing soldered to it, no battery, no motor. A wired dart works too: then the **power loop plug is
out**. The program is already on the board (not flashed yet? README.md "First flash", parts A and B). Click the flat antenna onto the round gold socket, lay
the board on wood or paper, plug the USB cable into the computer. In Arduino IDE: Tools > Port (the board), then Tools > Serial
Monitor, **115200 baud**, "No line ending". Type a letter and press Enter.

| Check | Do | Good (bare board) | If not |
|---|---|---|---|
| Is it alive, and which version? | type `h` | two lines of keys, the first starting `KEDGE v5.3 (v37) ready.` | silent: other port, 115200, tap the tiny R button. An older number: flash again |
| What does it feel? | type `z` | `0 device(s). Expect 0x40 ...`, then `stop` (it stops the motors before it looks) | a wired dart shows `0x40` and `0x4a` or `0x4b` |
| Does it answer stop? | type `s` | `stop` | |
| Does the page open? | phone: WiFi `KEDGE`, password `grappstar` ("no internet" is normal), open `http://192.168.4.1` | heading `KEDGE dart v5.3 (v37)`; `IDLE`, `INA219 MISSING`, `BNO085 MISSING` (`rail -1.00 V` and `battery unknown` are normal here) | antenna not clicked on; turn mobile data off |
| Does the phone's STOP arrive? | press **STOP** on the page | a **new** line `stop` comes in the Serial Monitor | |

On a bare board the line `I2C bus stuck: recovered (9 clocks, Wire restart)` comes again every few seconds. That is right: it looks
for its two sensors. The board gets warm, 50 to 60 C on the silver lid: unplug when done. Nothing can move: there is no motor power.
This shows that the computer, its program, its WiFi and STOP work. It shows nothing about the sensors, the motors or the battery.

#### When to run each part

When to run each part:

| Steps | When |
|---|---|
| **Open:** 0 to 2, the direction and the free current in 3 and 5 (step 3.1 and 5.1), and 6 | run sheet step 4.11. Both decks are in the frame, the cells are in, both right-angle motors are connected. **Lid, covers and tail cover are still off**, nothing is on the motor shafts, the drill motors are not connected yet |
| the flat sides of the motor stubs | run sheet step 4.12, straight after that, still open |
| **Drills on, still open:** the direction and the free current in 4 (step 4.1 and 4.2) | run sheet step 4.15. The pods are on and their wires soldered; lid and covers still off |
| **Closed:** the stalls and times in 3 to 5, the holding check 3b, then 7 to 10 | the whole dart is together, pods and leg on (run sheet step 4.22 done) |
| 11, and 12 step 4 (camera picture) | after the Jetson, RC832 and capture card are set up (rover section) |

**While the dart is open:** keep a finger on top of the deploy motor (the one that swings the pods) whenever it runs, so it stays
down in its pocket; the lid does that later. Hold the white socket at the tail with a finger when you pull its plug; the tail cover does that
later. The USB plug goes straight into the XIAO, with the power loop plug out.

You need: charged 18350 cells (XTAR MC2; the two together 7.4 to 8.4 V, under 7.4 V: charge first), multimeter, phone or laptop on WiFi `KEDGE`, a stopwatch, a tray or bucket
of damp soil at least 10 cm deep, a folded towel, and this sheet to write numbers on.

Directions used below (firmware convention, +1 in `/status` `motors`):

| Key | Motor | Must do |
|---|---|---|
| `1` | pods (deploy) | the pods swing the drills **DOWN**, from lying back along the sides to pointing down and back, like tent pegs. Seen from the left the deploy stub turns **anticlockwise** |
| `2` | righting leg | the leg **lifts off the tail** (its pad leaves the tail top) and swings up **over the nose**. Seen from the left the leg stub turns **clockwise** |
| `3` | drills | the screws turn to **screw in**, seen from the motor end looking toward the tip: **left anticlockwise, right clockwise**. The motor drives the screw directly, so the screw turns the way its motor does |
| `4` / `$` | (none) | refused: `no foot on this dart`, nothing turns |

If a motor turns the wrong way: **battery unplugged**, swap that motor's two leads at its driver (pods: DRV#1 AOUT1 /
AOUT2, wires 39 / 40; leg: DRV#1 BOUT1 / BOUT2, wires 41 / 42; drills: see WIRING.md "Drill direction check"). Swapping
its two thin input wires (DRV#1 AIN1 / AIN2 or BIN1 / BIN2) does the same. Then check again. Never fix a direction by
changing a sign in the firmware.

**Once the pods and the leg are on: before loading the dart into the launcher, and before every power-on with the battery,** drive the pods with `!`
until they stall at their fold stop, and the leg with `@` until it stalls in its groove (STOP after each). The firmware
counts the pods' and the leg's travel from where they are at power-on and takes that as folded. (Holding `!` until the
pods stop by themselves also tells it that they are folded.)

#### Power: the battery, and once the bench supply

Every test in this sheet runs on the dart's own cells with the power loop plug. "Insert the plug" switches it on, "battery unplugged" means the
plug is out.
New body (round 11): the plug sits in its printed key. It goes in only with the tail cover on, so test the open dart with the plug **and** its key in
the 2-pin socket, never in the 3-pin one: without the cover the key alone does not stop it. Keep the cap on the 3-pin socket. Soft collar, soft rings and soft
bridge are in place before any cell goes in (`docs/build/ELECTRONICS_BUILD.md` 4.12).

Only the very first power of all is on the **bench supply**: the two decks alone on the table, before they go into the frame
(`docs/build/ELECTRONICS_BUILD.md` section 4.8, part A). The bench supply is the spare MP1584 (#2) set to **8.0 V**, fed
by the 3S LiPo on XT60 lead #1 (10 A fuse). There are no cells in the dart yet: they go in after this first power, just before the decks slide into the frame.

- Connect it with the LiPo unplugged: bench MP1584 OUT+ to the decks' **MP1584 IN+** pad, bench MP1584 OUT- to the decks' **MP1584 IN-** pad.
  Use small clip leads. Check the polarity twice: red to IN+, black to IN-. USB is out while it is connected.
- You can do step 0 (3 and 4), step 1 (1, 2 and 4) and step 2 (1 to 4) of this sheet like that. "The plug" is then the plug of the LiPo.
- **Before the decks go into the frame: LiPo unplugged, clip leads off.** The bench supply and the dart's own cells never go together.

#### Step 0. Set up

1. **Battery unplugged.** Wiring done and meter-checked (WIRING.md). Firmware flashed (README.md).
2. Open dart: nothing touches the motor shafts. Closed dart: the leg and the
   pods free to swing, folded, nothing near the augers. Fingers clear.
3. The u.FL antenna must be clicked onto the VTX before any power (a VTX without its antenna can burn out). Unplug USB.
   Then insert the power loop plug. Nothing moves, nothing gets warm in 30 s. If anything heats: pull the plug.
4. Join `KEDGE`, open `http://192.168.4.1`. The status line must show `IDLE`, `INA219 ok`, `BNO085 ok`, and on the
   third line `battery ok` (on the bench supply at 8.0 V too), rail 7.4 to 8.4 V. Under 7.4 V, or `battery low` or `critical`: charge the cells first.

#### Step 1. Power and current sensor

0. **Shunt marking** (once, before the INA219 board goes in): the large resistor on the board must read **R100**
   (0.1 ohm, what the firmware assumes). R010 or R050 makes every current read 10 or 2 times too low: replace the board.
   With the board fitted you can also check it in step 4: the drill pair free current must read about 60 to 70 mA, not
   about 6 or 30.
1. Meter the supply. Open dart, plug in: from the MP1584's IN+ pad (red probe) to its IN- pad (black), both at the front of the upper deck. Closed dart,
   before you put the plug in: pin 3 to pin 1 of the charge socket (red lead in the V socket of the meter; then the cap back on). Compare with
   `rail` on the page: within 0.15 V (the INA219 reads after its shunt, so `rail` can be a few tens of mV lower). **Closed dart, or whenever you metered
   before the plug went in: `rail` may be up to 0.2 V lower** (the video and the computer draw from the cells then; calculated, `firmware/dart/power/POWER.md`).
   0.3 V or more lower: a weak contact. Write both down.
2. With nothing running, `current` reads 0 to 5 mA (the INA219 sees the motor rail only).
   When a motor runs (step 3) the current must read **positive**. A negative current means INA219 VIN+ and VIN- are
   swapped: the firmware then treats the sensor as failed (`INA219 MISSING`). Battery unplugged and swap them.
3. Press `i` on the page: it prints rail, current, and the peak since the last `i`.
4. Battery state: the third status line shows `battery ok 7.xx V`. That number is the resting voltage
   with no motor running; it should match the meter within 0.15 V (metered before the plug went in: 0.2 V).

Pass: INA219 ok, rail agrees with the meter. If `INA219 MISSING`: battery unplugged, check D4/D5 and 3V3/GND to the
INA219. Then, with the plug out, plug in USB: Serial Monitor `z` must list 0x40.

5. (New body, round 11, only. The plastic test body never gets cells.) **A bump must not switch it off. Do this before the first flight** (on the dart's own cells with their Kapton rings, ELECTRONICS_BUILD D12; open dart, motors idle). Lift the rear cell off its contact for a moment with a plastic
   stick, five times. Each time the board starts again by itself: the page comes back within about 10 s. This is what a hard landing can do.
   If it stays dark until you wake the battery board (`docs/build/ELECTRONICS_BUILD.md` section 4.11): write it down and do not fly it yet.

#### Step 2. BNO085 and attitude

1. Press `b`: roll, pitch and |a| about 1.00 g with the dart still.
2. Status `IDLE`, no key pressed, hands off the leg and the pods. Tilt the dart nose up: roll or pitch changes by about 90 (which
   one depends on how the chip sits; step 7 maps the axes). Roll it on its side: the other one changes by about 90.
3. Orientation: dart flat on its belly, the third status line says `upright` and `tilt` under 15.
   Lay it on its side: `side` (tilt about 90). On its back: `inverted`. If belly down reads `inverted`, the BNO085 board
   sits upside down on its deck: set `imuUpAxis = -3` in step 10. If belly down reads `side`, the board stands on edge:
   find the up axis in step 7 and set `imuUpAxis` to it. This matters: `/auto` rights the dart first whenever the
   tilt is 15 deg or more, so a wrong axis makes it try to right a dart that already lies on its belly.
4. If `BNO085 MISSING`: battery unplugged, check wires. Then, plug still out, plug in USB: Serial `z` must list 0x4a (or 0x4b).
   If the Serial Monitor stays blank: right port, 115200 baud, tap R on the XIAO.

If a motor on the closed dart does not stop by itself at the end within 8 s (the hold cap), the default stall threshold
is above its real stall current. So press `i` once BEFORE each hold (it resets the peak), then hold, release, and
press `i` again: the peak it prints is the stall current.

The SLP pads were checked before they were wired (WIRING.md, "Find the SLP pad": SLP to VIN 10 kilohm or more, or `OL`). A driver that
does not run any motor now: battery unplugged, look at wires 23 and 24, then with power on SLP must read 3.3 V.

#### Step 3. Pods (DRV#1 A)

1. **Open dart:** a finger on top of the deploy motor, a dot of marker on the end of its shaft. Hold `pods down` (key `1`) for 1 s: the
   shaft turns **anticlockwise** seen from the left. `current` while it runs free: about 20 to 30 mA. **It turns, but `current` stays under 15 mA, or it stops by itself after 0.8 s with `draws no current`:
   the current sensor is bridged (wire 9 on VIN-, or solder between VIN- and VIN+), not the motor wire. Battery unplugged, repair it before any other step: the stops at a blocked motor do not work.** Wrong way: battery
   unplugged, swap wires 39 / 40 at DRV#1 AOUT1 / AOUT2, never the firmware.
   The rest of this step is for the **closed dart**: key `1` swings the drills **down**. Lift the dart off the table for this: on a table the tips
   push the tail up and the numbers below come out wrong.
2. Hold `1` until the pods reach the end. They stop by themselves (event `stalled: deploy at ... mA, stopped`).
   Write down that mA: **deploy stall = ____ mA**. While moving freely, `current` reads **deploy free = ____ mA**.
3. Hold `pods up` (`!`) until they fold and stop by themselves.
4. **Pods travel time.** Speed 255. Pods stowed. Hold `1` and time with the stopwatch from the start until the pods hit
   the down stop: **pods travel = ____ ms** (default 1550). This goes into `podsTravelMs` (step 10). The firmware uses
   it to tell a stall in soil (keep milling) from the down stop, so measure it carefully: repeat three times, take the
   middle value. Bring the pods back up with `!`.

#### Step 3b. Do the pods hold when they are pushed? (closed dart, battery unplugged)

Why: when the dart lands, the tail slaps down and the pods want to swing on, down, by themselves. Two small printed
couplers stop them (one on each end of the pod motor's shaft, no glue). By calculation each one holds about 0.47 N m,
with friction about twice that. An average landing stays under it, the hardest one does not. This test shows whether the
couplers sit as they should, **without breaking them. Do not hang more on a pod than the table says.**

1. Hold `1` for about 0.8 s, so that both pods hang about half way. STOP. **Plug out**: the motor must hold them with no
   power, as at a landing.
2. Lay the dart belly down on the edge of a table, on a folded towel, the pods and the tail past the edge. Hold the nose
   down with your hand. Put a loop of string round the ARM of one pod (the printed part, never round the screw, never
   on the wires).
3. Measure **R**: from the round cap of the pod (where it turns) to the string, level, not along the arm. Hang this on the string:

| R | Mass for 0.45 N m |
|---|---|
| 5 cm | 0.92 kg |
| 8 cm | 0.57 kg |
| 10 cm | 0.46 kg |

   (Any other R: mass in kg = 4.6 / R in cm. A water bottle on the kitchen scale is fine.)
4. Draw a pen line across the pod and the frame first. Let the weight hang for **10 s**. The line must still fit when you
   take it off, and nothing may click. A little spring back is normal. Then the other pod.
5. The other direction: lay the dart on its back in the same way and do both pods again.
6. Last, dart on its belly again: **both pods together**, the same mass on each (0.45 N m each, 0.9 N m in total), 10 s.
   That is the end of the test. Not more.

Write down: **left pod ok / slipped at ____ kg, right pod ok / slipped at ____ kg, both together ok / slipped.**

- It holds: good.
- It slips with less: stop here and send a photo of both couplers. They are the two round shafts (`coupler_L` and
  `coupler_R`) in `round11_black_1_leg_and_small_pieces_PPA-CF`, 8 g and 51 minutes to print again.
- Afterwards hold `!` until the pods stop by themselves.

**What a slip looks like later, after a hard landing:** the pods hang a little down (up to 3 cm at the tips) although they
should be folded. Hold `!` until they stop. If they do not come up fully, print the two couplers again. The dart can still
anchor like that: the worn side of the coupler only matters for folding.

#### Step 4. Drills (DRV#2 A, both motors)

1. **Drills on, lid still off,** the pods folded, hands clear. Hold `drills in` (`3`) for 2 s and watch the threads: on BOTH drills the ridges must seem to crawl
   from the sharp tip toward the motor. (Seen from the motor end the LEFT one turns anticlockwise, the RIGHT one clockwise.) Wrong: WIRING.md "Drill direction check".
2. **Drill pair free = ____ mA** (expect 60 to 70). Closed dart, pods down: press a printed stick or a
   pencil end lightly against one auger flight (never a cloth or fingers: cloth winds in and pulls fingers with it):
   current rises.
   Do not stall both for long (two sticks, never hands). Stalling both reads **drill pair stall = ____ mA** (expect about 700 at 8 V).
   Write it into BOTH `stallMa[DRILLS]` (85 % of it) and `drillPairStallMa` (the number itself) in step 10: the
   deploy guard stops the pods when the drills read 67 % of it, so the augers never go deeper than they can be backed out.
3. Hold `drills out` (`#`): they reverse.

#### Step 5. Righting leg (DRV#1 B)

1. **Open dart:** a dot of marker on the end of the leg motor's shaft. Hold `leg out` (`2`) for 1 s: the shaft turns **clockwise** seen from the left. (With the
   leg on, the same key **lifts the leg off the tail** and swings it **over the nose**.) Wrong way: battery
   unplugged, swap wires 41 / 42 at DRV#1 BOUT1 / BOUT2. Check again.
2. **Closed dart.** Battery unplugged. Dart belly down, leg folded in its groove, pods folded. Plug in
   (power on with them folded: the firmware counts the leg's travel from here). Speed 255. Hold `leg out` (`2`) until
   the leg stops by itself on its bed in the nose top (0 to 178 deg; a hold is capped at 8 s: if it is not there yet,
   release and hold again). While it swings, read `current` on the status line: **leg free = ____ mA**. When it stops,
   the event line says `leg travel from folded NNNN ms (at 8.0 V)`: **leg swing = ____ ms** (expect about 3800).
   This goes into `kickSwingMs` (step 10). The firmware measures it, so no stopwatch is needed.
3. Hold `leg back` (`@`) until it lies in its groove and stops by itself: **leg stall = ____ mA** (the
   `stalled: leg at ...` event). Repeat steps 2 and 3 twice more and use the middle value of the three swings.
   Reaching the nose-top bed in air is normal (it is where the leg ends when the dart is already upright); the
   righting folds it back from there.

#### Step 6. The unused key

1. Press `4`: the page log says `refused: no foot on this dart` and nothing turns. Same for `$`.

#### Step 7. BNO085 axes (for the Jetson flight analysis)

This step needs power for the IMU while you turn the dart by hand: status `IDLE` (not armed), nobody else on the
page or the Jetson, no key pressed, hands off the leg, the pods and the augers.

1. Lay the dart flat, belly down. Open `http://192.168.4.1/flightlog` and look at the last sample: `ax, ay, az`.
   The axis reading about +9.8 points **up**.
2. Stand the dart on its tail, nose up: the axis reading about +9.8 points to the **nose**.
3. Lay it on its right side: the axis reading +9.8 points **left**.
4. Write: **nose = ___ (e.g. +x), left = ___, up = ___**. The Jetson flight analysis needs this mapping.
5. In the dart the BNO085 lies flat on deck 1, parts up (up = +z), with its printed arrow to the nose. If that arrow is Y, the nose is +y (`imuNoseAxis = 2`); if it is X, the nose is +x (`imuNoseAxis = 1`).
   The check in this step decides, not the arrow.
6. The firmware needs two of them too (step 10): `imuUpAxis` = the up axis, `imuNoseAxis` = the nose axis, coded
   1 = x, 2 = y, 3 = z, with a minus sign for a minus axis (up = -z means `imuUpAxis = -3`). With `imuNoseAxis` set the
   firmware works out roll and pitch: after the upload, lay the dart flat: status `upright`, `roll_g` and `pitch_g`
   near zero. Tilt the nose up by about 20 deg (a book under the nose): `nose_up`, `pitch_g` about +20. If it reads -20 the nose
   axis sign is wrong.

#### Step 8. Flight log (safe, log only)

1. Open `http://192.168.4.1/arm?on=1&auto=0` (arm, log only: no motors will run). Status shows `ARMED`.
2. Hold the dart over the towel on the floor. Jerk it sharply upwards and let go about 40 cm above the towel.
3. Status should go `FLIGHT` then `LANDED` (or stay `ARMED` if the jerk was under 4 g: jerk harder).
4. Wait until the status shows `LANDED`, then 4 s more (if the towel landing ends as `timeout` that is about 19 s after the jerk, and the log is already frozen by then; `/flightlog` is refused while armed or in flight). Open `http://192.168.4.1/flightlog`: `frozen: true`, `t_launch_ms` and `t_land_ms` set, a few hundred
   samples. Save it. The towel drop usually reads `landing: "timeout"` or `"still"` (soft), which is correct.
5. Open `http://192.168.4.1/stop` to disarm.

**Safe to touch, after any arm or auto test:** press STOP, check the status is not `ARMED`, `FLIGHT`, `ANCHORING` or
`RELEASING` (`IDLE`, `LANDED` or `ANCHORED` is fine), pull the power loop plug (or unplug the bench LiPo), and only then pick the dart up or touch a pod or the leg. An
armed dart can start the auto sequence by itself after a knock.

#### Step 8b. Optional video switch (only if you fitted it, WIRING.md "Optional: video power switch")

1. RC832 on, picture visible. Press `video off` on the page: the picture goes within 1 s. Press `video on`: it comes back.
2. Press `arm / disarm` with the video off: arming switches it back on. Press it again to disarm.

#### Step 9. Anchor and release on soil (closed dart)

1. **Battery unplugged.** Leg and pods folded. Lay the dart on the damp soil, belly down, nose clear of the tray wall. Plug in.
2. Page: press `AUTO anchor`. **Does the WiFi break off now? Hands off:** the dart stops by itself after 3 seconds, with its arms where they are. Wait until it has been still for one minute, then connect again: the page says what to press.
   This is what you should see:
   - `auto: upright (tilt N deg)` (no righting). The pods start to swing down and stop for a moment at about 10 deg while
     the drills come up to speed.
   - **The tail lifts off the ground, up to about 26 deg.** That is normal: the pods stand the dart up on its drill tips.
     `current` rises by about 110 mA. Write that rise down: **pods carrying the tail = ____ mA**.
   - `drills finishing`: the screws pull themselves in, the tail comes back down and the dart slides back about 11 cm.
     This takes 5 to 25 s. Then `ANCHORED`.
   - A **gentle** pull on the line by hand (about the weight of a mug, 2 to 3 N) helps the screws to bite. A strong pull
     (over 5 N) drags the dart out of its holes instead.
   - `auto: anchored, but the tail is up` (warning `tail_up`): the screws did not go in. Release and try again on softer
     or damper soil, with the gentle pull.
   - In firm soil you may see `pods in soil, milling` and the pods go down in pulses (up to 150 s).
   Write down how long each step took and the `soil_mA` value from the status. Take the times from the event lines on the
   web page (not the Serial Monitor: no USB while the battery is in). Note the working currents for `loadMa`.
3. Pull the tether by hand, slowly harder: the dart should hold. The full pull test is `kedge/DART_PULLTEST.md`.
4. Press `RELEASE`: the drills unscrew for about 6 s, the pods go up, `released`. The pods end folded, the leg was never moved. Before lifting the
   dart out of the soil: STOP, status `IDLE`, plug out (the "safe to touch" rule in step 8).
5. If it stops with `FAULT`: write down the fault and the last event, press STOP, and fix the threshold (step 10).
6. Righting from its back. STOP, **battery unplugged**. Leg and pods folded (`@`, `!` to their stops). Lay the
   dart on its back on the soil, nothing within reach of the leg (it sweeps about 115 mm over the nose) or the augers.
   Plug in. Press `AUTO anchor`: `righting 1: leg flip`, the leg pushes the dart end over end over its nose (`going
   over`), folds back into its groove (`leg folded`); if it lands on a flank, `righting 2: pods roll it, drills off`:
   the pods swing down with the drills OFF and roll it onto its belly; then `upright after N righting moves`, deploy +
   drills, `ANCHORED`. Write down the moves and the time. Then `RELEASE`, STOP, battery unplugged.
7. Righting from each flank. Same as 6 with the dart on its left flank, then its right flank (leaning on a pod):
   one `pods roll it` move, then the anchor. If it ends `FAULT` `NOT_UPRIGHT` (`not upright after 6 righting moves`),
   write down the tilt in the event and what the dart did; `RELEASE` folds the pods.
8. Righting on a slope (new in v4.8). The same on a board 60 cm long with a doormat on it, one end 10 cm up (about 10 deg),
   the dart on its flank, nose downhill, line loose: one `pods roll it` move, then `upright after 1 righting move` with a
   tilt of about 10 to 18 deg. Press STOP there: the drills cannot go into a board. If it calls itself upright while it still leans on a pod, write
   that down: it must never do that. (testkit T3 has the full test.)

#### Step 10. Write the real thresholds

In `firmware/dart/kedge_dart/kedge_logic.h`, `struct Tuning`, set (all at full speed 255, battery fully charged).
The four-motor arrays are in the order {deploy, leg (the `KICK` channel), drills, foot (not fitted, leave it)}:
`stallMa[0]` is the pods, `stallMa[1]` the leg, `stallMa[2]` the drills. `impactG` is the one exception: it is in
`struct Flight`, not `Tuning`.

| Setting | Rule | Default |
|---|---|---|
| `stallMa[DEPLOY]` | 80 % of pods stall (step 3.2) | 150 |
| `podsDownStallMa` | 90 % of pods stall. It must also be at least 30 mA above "pods carrying the tail" (step 9.2): if it is not, write it down and stop here: the motor is too weak for the tail and the design needs a look | 160 |
| `podsLoadedMa` | half way between pods free and "pods carrying the tail" | 80 |
| `stallMa[KICK]` | 80 % of leg stall (step 5.3) | 150 |
| `stallMa[DRILLS]` | 85 % of drill pair stall | 600 |
| `freeMa[...]` | measured free currents (steps 3 to 5) | 30, 30, 70, (45) |
| `loadMa[...]` | typical working current in soil (step 9) | 40, 70, 420, 130 |
| `podsTravelMs` | pods travel stowed to down at full speed (step 3.4, the middle of three timings, in the air) | 1550 |
| `kickSwingMs` | leg swing from step 5 (the firmware's own `leg travel` number), in ms | 3800 |
| `impactG` | under the `peak_g` of a real landing (step 8 and the first shots), over 2 g | 3.5 |
| `kickMaxMs` | leg fold time limit: 2 x leg swing time, at least 8000 | 15000 |
| `rightedMaxDeg`, `rightTries` | righting (from the study sim): leave unless step 9.6 / 9.7 shows otherwise | 15, 6 |
| `slopeMaxDeg`, `rollTurnDeg`, `rollHalf` | righting on a slope (v4.8, from the ground check simulation): leave unless step 9.8 shows otherwise | 30, 35, 0.47 |
| `legStallMs` | how long the leg may push at its stall | 3000 |
| `drillPairStallMa` | the drill pair stall itself (step 4.2); the deploy guard is 67 % of it (`drillGuardFrac`) | 700 |
| `imuUpAxis`, `imuNoseAxis` | from step 7 (1 = x, 2 = y, 3 = z, minus for a minus axis) | 3, 0 (0 = nose not known: tilt check only) |
| `battLowV`, `battCritV` | leave unless the BMS cuts out earlier than 6.6 V at rest | 6.8, 6.6 |

The PC tests use a motor model with the old bench stall currents (pods and leg 185 mA, drills 700: `Plant` in
`test/test_logic.cpp`, and the `kStall`, `dStall`, `drStall` ranges in `test/fuzz_logic.cpp`). If a stall you
measured is higher, raise the model's number to your measured stall first, or `run_tests.sh` fails (for example
`stallMa[2]` over 700 fails "drill stall threshold below it"). The drill pair stall must stay under 1200 mA (one
DRV8833 channel).

Re-run `test/run_tests.sh`, upload, repeat steps 3 and 5 and step 9 once to see the stops still work.

#### Step 11. Jetson link (after the Jetson is set up)

From the Jetson on `KEDGE`: `python3 -m grappstar dart status` (the jetson package).
Phase `IDLE`, fields present. Or simply `curl http://192.168.4.1/status`.

#### Step 12. Look at the wires again after the tests

1. **Battery unplugged.** Take the tail cover off (two screws, untie the line) and slide the belly cover off to the tail.
2. Look at each of these:
   - Drill wires: on each side they come out through a narrow upright slot in the rail, one wire above the other. The slot
     grips them: that is wanted. Between the slot and the pod they must bow freely and not be tight with the pod down.
     A wire with a cut or a flat spot at the slot: replace it.
   - The two wires of the pod motor and of the leg motor go up behind the leg motor's holder. None of them may lie where
     the covers slide.
   - The capacitor's two wires (orange, black) come up behind both decks at the right. The tail cover must not pinch them.
   - No wire touches the leg or a screw.
   - DRV#2: the two pads BOUT1 / BOUT2 stay empty.
3. Covers back on (belly cover, then the tail cover, line tied again). Plug in and swing the pods and the leg once each
   way. Watch the drill wires while the pods move. Then fold the pods (`!`) and the leg (`@`) to their stops.
4. Camera (after the RC832 is set up): switch on the RC832 and check the picture.

Bring back: the numbers from steps 1 to 5, 7 and 9. They go into `Tuning` and the REPORT.

#### The "in the ground" limits (v4.9)

The dart says "in the ground" from the drills' current. Its two numbers are guesses (`soilInMa` 250, `soilInMs` 1500 in `kedge_logic.h`).
Before trusting them: run `/auto` in real soil and on a hard floor or a board, and write down `soil_mA`, `ground` and `ground_why` each
time. The limit must lie between the two.



# 7. Electronics and wiring (base and rover)

Battery unplugged for every step in this section. New to soldering? `docs/build/ELECTRONICS_BUILD.pdf` has the same wiring joint by joint, with
the solder skills, a picture and a meter check after every group of wires (its section 5 is the base, section 6 the rover).

1. **Base electronics, on the table** (7.2, `firmware/base/WIRING.md`): wire the ESP32, the BTS7960 and the small board with the
   resistors, run the meter checks, first power with the ESP32 on the Mac's USB. Then `firmware/base/BENCH_TEST.md` part 1. The boards go
   into the printed box, and the three contacts get their wires, in base stage 5.
2. **The whole rover** (7.1, the system page): the XT60 Y harness, the fuses, the Jetson and video, and the first
   power-on of everything together (its part 4). Do this when the Jetson joins (order of work step 8), and again after any rewiring.

One page to print for the bench: `docs/build/Wiring_Cheat_Sheet_Base.pdf`. Where 7.1 and 7.2 differ, the ESP32 pins always come from 7.2.

## 7.1 The whole system


*From `docs/build/SYSTEM_ELECTRICAL.md`:*

### GrappStar system electrical (rover, base and dart)

Diagram: `system_electrical.svg` / `system_electrical.png` (source `system_electrical.dot`). The ESP32 pin
table is owned by `firmware/base/WIRING.md` and `firmware/base/grappstar_base/pins.h`; this page shows how the
whole rover is powered and connected. If this page and WIRING.md ever disagree on a pin, WIRING.md wins. The base has
one wiper motor on one BTS7960 motor driver and three printed contacts (program in `firmware/base`).

#### 1. What is on the rover

| Block | Part | Powered from |
|---|---|---|
| Battery | Zeee 3S LiPo 5200 mAh, XT60 (9.9 V empty in use, 11.1 V nominal, 12.6 V full) | |
| Wiper branch | XT60 lead #2 with the 20 A fuse, BTS7960 module, 12 V wiper motor (red and black only; never wire the green park wire, it may switch +12 V: tape it off). FORWARD draws and fires, BACKWARD winds line in | LiPo |
| Base brain | ESP32-S3 DevKitC-1 (any variant) | Jetson USB (the port marked USB, not UART) |
| Sensors on the ESP32 | three printed contacts (green levers, two screws that touch when pressed): SW_HOME, SW_SEATED on the rail, SW_INDEX on the gear stand (the six bumps of the main gear: the angle count); the battery divider | ESP32 internal pull-ups |
| Jetson | Orin Nano Super dev kit | XT60 lead #1 (10 A fuse) to a 5.5 x 2.5 mm barrel pigtail |
| Video in | Lockmaner RC832 5.8 GHz receiver, AV (yellow RCA) out to the DIGITNOW USB capture, which plugs into the Jetson | XT60 lead #1 branch (12 V class input) |
| Rover camera | Razer Kiyo X | Jetson USB |
| Dart | KEDGE: XIAO ESP32S3, 2 x DRV8833, INA219, BNO085, Caddx Ant, Zeus VTX | its own 2S 18350 pack. No wire to the rover: the tether is Dyneema and carries no power |

#### 2. Power tree

```
3S LiPo (XT60)
  -> XT60 Y harness (one male in, two female out; made from your spare XT60s, 14 AWG)
       -> lead #2, 20 A fuse, 14 AWG -> BTS7960 B+ / B-  -> wiper motor (BTS7960 M+ / M-, 14 AWG)
       -> lead #1, 10 A fuse, 18 AWG -> barrel pigtail -> Jetson DC jack
                                   \-> 1 A inline fuse, 22 AWG -> RC832 power in
Jetson USB -> ESP32-S3 DevKitC (5 V from USB; the board makes its own 3V3)
                ESP32 3V3 -> BTS7960 VCC
Jetson USB -> DIGITNOW capture <- RC832 AV out
Jetson USB -> Kiyo X
```

Why it is laid out this way:
- The wiper branch sits behind the 20 A fuse and the Jetson branch stays separate. A wiper stall that blows the 20 A
  fuse does not reboot the Jetson.
- The thin RC832 tap gets its own 1 A inline fuse right at the tap. A 22 AWG wire behind only the 10 A fuse would burn
  before that fuse blew if it shorted.
- The ESP32 takes power only from USB. It never connects to the LiPo directly. Its ground meets battery minus
  through the BTS7960 GND wire (needed so the logic signals have a reference). There is a second
  ground path through USB, the Jetson and its barrel lead, so if the BTS7960 B- screw came loose the wiper current
  would try to return through the thin GND jumper and the USB cable. The two tests for it are in section 4, steps 10 and 11. Never run the wiper with B- disconnected.
- The wiper and the Jetson share the pack. A blocked motor (12 A or more) makes the pack voltage sag; with a low pack
  that sag can brown out the Jetson. Charge the pack when it reads 3.6 V per cell at rest (10.8 V).

#### 3. Wires and connectors

| Run | From | To | Gauge | Connector | Note |
|---|---|---|---|---|---|
| P1 | LiPo | Y harness | 14 AWG | XT60 | Make the Y from spare XT60s; solder, heat shrink each joint. This short run is the only unfused part: keep the Y's legs under 10 cm so both fuses sit right at the split, sleeve it, and strap it so it cannot rub |
| P2 | Y harness | BTS7960 B+ / B- | 14 AWG | XT60 lead #2 (20 A fuse), screw terminals at the BTS7960 | Red to B+, black to B-. 10 A blew on wiper inrush before: keep 20 A |
| P3 | BTS7960 M+ / M- | wiper motor | 14 AWG | screw terminals; spade or solder at the motor | Red wire (+) and black (-) of the rebuilt 2-wire motor |
| P7 | Y harness | Jetson DC jack | 18 AWG | XT60 lead #1 (10 A fuse), 5.5 x 2.5 mm barrel plug (same as the plug on the Jetson supply), centre positive | Check polarity with the meter before the first plug-in |
| P8 | lead #1 (after the fuse) | RC832 power in | 22 AWG | the RC832 power lead, 1 A inline fuse in the + wire at the tap | Read the RC832 label for its input range first (see MEASURE_LIST) |
| S1 | Jetson USB-A | ESP32-S3 USB port (native, marked USB) | | USB-C or micro-USB cable to suit the board | Data cable, not charge-only |
| S2 | Jetson USB-A | DIGITNOW capture | | its own USB plug | |
| S3 | RC832 AV out | DIGITNOW video in | | yellow RCA | Video only; audio not used |
| S4 | Jetson USB-A | Kiyo X | | its own USB plug | |
| L1 | ESP32 pins | BTS7960 RPWM, LPWM, R_EN, L_EN, IS, VCC, GND | 26 to 28 AWG | Dupont jumpers | Pins in firmware/base/WIRING.md (GPIO 4, 5, 6, 7, IS on 1) |
| L4 | ESP32 pins | SW_HOME (GPIO21), SW_SEATED (GPIO41), SW_INDEX (GPIO40) | 26 AWG twisted pair | plug at the ESP32; at the contact the bare end goes once round the screw, under its head | One wire to the pin, the other to GND |
| L6 | BTS7960 B+ | ESP32 battery pin through the 100 k / 22 k divider | 26 AWG | solder the 100 k resistor right at the B+ screw (in heat shrink), so the long wire only carries the divided voltage; the 22 k sits on the small hole board, from the row of GPIO2 to the row of GND | 12.6 V reads 2.27 V at the pin |

Gauges assume runs under 0.5 m. 14 AWG carries what the motor takes when it is blocked (12 A by the present guess, the 20 A fuse ends it); 18 AWG is fine for the Jetson (about 2.5 A at
10 V); 22 AWG is fine for the RC832 (about 0.2 A).

#### 4. First power-on sequence (do it in this order, once, after any rewiring)

Before you start: the pull-down and divider resistors are fitted as in firmware/base/WIRING.md (10 k from R_EN to
GND, 10 k from L_EN to GND, the IS divider, the battery divider). The wiper motor is
disconnected from the BTS7960 for this first power-on. If the base electronics already passed firmware/base/WIRING.md
Part C on the bench (the normal order of work), the motor may stay connected (nothing moves without a command): of
step 10 do only the test of the B- screw. If the Jetson is still on its wall supply: in step 7 skip the barrel plug (plug only the ESP32 USB into the
Jetson, battery out), and in step 8 expect only the RC832 and ESP32 LEDs. Multimeter ready.

1. Battery unplugged. Jetson barrel plug and ESP32 USB cable unplugged. Pull both fuses (20 A and 10 A) and the
   small inline fuse.
2. Battery unplugged. Meter on beep, check for shorts: the two pins of the Y harness male XT60; red to black at the
   BTS7960 B+ / B-; at the barrel plug; at the RC832 lead. Nothing may
   beep steadily. A short chirp that stops is a capacitor charging, not a short. A steady beep is a short: find it
   before going on.
3. Battery unplugged. Look at the wiring: no wire from B+, B-, M+ or M- goes to the ESP32; the only battery-side wire
   to the ESP32 is the divider (100 k at the B+ screw).
4. Battery unplugged. Meter on DC volts on the LiPo balance lead: each cell 3.7 to 4.2 V. Then check the bare
   leads before anything is on them: unscrew lead #2 from the BTS7960 (or check before you first screw it on), plug
   the battery into the Y harness with the fuses in only for this check (free lead ends kept apart, bare ends
   taped over, uncover just enough to touch the probes), meter the free ends of lead #2 and lead #1:
   red probe on red, battery voltage, POSITIVE. Negative or zero: unplug and fix the harness. Unplug the battery,
   pull the fuses again, and connect lead #2 to the BTS7960 (red to B+). Then add one load at a time as below.
5. Battery unplugged. Fit the 20 A fuse. Plug the battery in. Meter on DC volts:
   - BTS7960 B+ (red probe) to B- (black probe): battery voltage, positive. Negative means reversed: unplug at once.
6. Unplug the battery.
7. Battery unplugged. Fit the 10 A fuse and the 1 A inline fuse. Plug the battery in. Meter on the barrel plug
   (not in the Jetson yet): centre pin positive, battery voltage. Unplug the battery. Push the barrel into the
   Jetson and plug the ESP32 USB cable into the Jetson (USB cables in first, battery last).
8. Plug the battery in: the Jetson boots (green LED), the RC832 lights, and the ESP32 power LED lights once the
   Jetson is up.
9. On the Jetson, in `~/GrappStar/jetson`: `python3 -m grappstar base ping` (expect `"ok": true`), then
   `python3 -m grappstar base monitor`. Check `vbat` in telemetry matches the meter within 0.3 V.
10. Unplug the battery. Connect the wiper motor to BTS7960 M+ / M-. **Pull the USB cable out**, open the yellow plug of lead #2 and meter on beep: screw B- to the plug's minus contact.
    (With USB in it can beep through the computers, also when the black wire is loose.) Tug the wire. USB in, yellow plug in, battery in. Nothing moves until a command is sent.
11. In the first short run of the motor, one hand on the yellow plug: meter on volts, screw B- to the black contact in the battery's small white plug. **Under 0.1 V.** More: a bad
    screw or plug, yellow plug out.

Emergency stop: send `estop`. If that does not stop it, pull lead #2's XT60 (or its 20 A fuse): that kills the
motor and leaves the Jetson running. A drawn launcher stays drawn until a shot, also with the power off. Pull the main battery plug
only if that is not enough.

Shut-down order (every time): `estop`, then `sudo shutdown now` on the Jetson and wait for its LED to go off, then
unplug the battery. Never leave it plugged in: nothing stops the Jetson from emptying it.

#### 5. Rules

- Battery unplugged before you touch, add or move any wire, or fit a fuse. This killed the first XIAO.
- Battery unplugged before you plug the ESP32 into the Mac. Flash from the Mac; battery out is enough, the
  wiring can stay on the board (firmware/base/README.md).
- Charge the LiPo when it reads 3.6 V per cell at rest (10.8 V). Never run it below 3.3 V per cell under load (9.9 V); the
  firmware reports `vbat`. Under 9.0 V at rest: do not recharge it.
- On the dart, never put 3V3 on a DRV8833 pad called VIN, VCC or VM: on these carriers that is the motor supply.
- Dart: power loop plug out whenever a wire moves or USB is plugged in (the dart run sheet rule). It never goes into the 3-pin charge socket: that socket wears a cap.
- The VTX on the dart must have its antenna on before it is powered.


The rover's side in three parts. The whole system on one sheet, to zoom in on a screen: `docs/build/system_electrical.svg`.


![Part A: power](electronics/rover_a.png)



![Part B: cables](electronics/rover_b.png)



![Part C: radio and WiFi](electronics/rover_c.png)


## 7.2 Base ESP32 wiring (pin by pin)


*From `firmware/base/WIRING.md`:*

### Base station wiring

For firmware `base-3.0.8`. Board: ESP32-S3 DevKitC (any variant), the black board with two USB sockets side by side. Motor driver:
BTS7960, the board with a big black finned heat sink and four big screw terminals. The pin numbers are the ones in
`grappstar_base/pins.h`. This wiring has not been tested on a real base yet: check every step with the multimeter.

**The rule: battery unplugged whenever a wire or plug moves. Plug the battery in last, after the checks. Never pull a
plug while the battery is in.** The one exception: the fused plug in the motor's battery wire (lead #2) is the motor's emergency
switch and may be pulled at any time.

There are few parts: one motor driver, six resistors for measuring and safety, one capacitor and three printed contacts.

#### 1. Pin table

| GPIO | Name in pins.h | Connects to | Note |
|---|---|---|---|
| 4 | `PIN_RPWM` | BTS7960 RPWM | motor FORWARD (`dir` 1): draw, fire |
| 5 | `PIN_LPWM` | BTS7960 LPWM | motor BACKWARD (`dir` -1): wind line in |
| 6 | `PIN_REN` | BTS7960 R_EN | plus 10 k from R_EN to GND |
| 7 | `PIN_LEN` | BTS7960 L_EN | plus 10 k from L_EN to GND |
| 1 | `PIN_WIPER_IS` | BTS7960 R_IS + L_IS through 1 k | plus 680 R and a 1 uF capacitor from GPIO1 to GND (the IS divider and filter) |
| 2 | `PIN_VBAT` | battery divider middle | 100 k from 3S + (at the BTS7960 B+ screw) to GPIO2, 22 k from GPIO2 to GND |
| 21 | `PIN_SW_HOME` | contact `SW_HOME` | right green lever on the rail: the carriage is at the front |
| 41 | `PIN_SW_SEATED` | contact `SW_SEATED` | left green lever on the rail: the dart is in the launcher (readable only with the carriage at the front) |
| 40 | `PIN_SW_INDEX` | contact `SW_INDEX` | green lever on the gear stand: the six bumps on the main gear, the angle count |
| 3V3 | | BTS7960 VCC | logic supply |
| GND | | common ground (section 3) | |

Pins the firmware avoids on purpose: 0, 3, 45, 46 (boot strapping), 19 and 20 (the USB port), 26 to 32 (flash),
35 to 37 (octal PSRAM on R8 modules), 43 and 44 (UART), 38 and 48 (the RGB LED).

#### 2. Resistors and fuses: what goes where

| Part | From | To | Why | If you do not have it |
|---|---|---|---|---|
| 10 k | BTS7960 R_EN | GND (BTS7960 header) | keeps the bridge off while the ESP32 resets or is flashed | any value from 4.7 k to 47 k |
| 10 k | BTS7960 L_EN | GND (BTS7960 header) | same | any value from 4.7 k to 47 k |
| 1 k | R_IS + L_IS (tied) | GPIO1 | series protection for the pin | any value from 1 k to 4.7 k |
| 680 R | GPIO1 | GND | turns the IS current into a voltage (`amps_per_volt` = 8500 / 680 = 12.5) | any value from 470 R to 680 R, then set `amps_per_volt` to 8500 / your value. If you have a 470 R, take it (`amps_per_volt` 18.1): in a fault the module sends up to 7 mA, that is 3.3 V at the pin with 470 R and 4.8 V with 680 R, a little more than the pin likes. Never more than 680 R |
| 1 uF capacitor (strongly recommended) | GPIO1 (at the ESP32 end of the IS wire) | GND | smooths the IS pulses (the sketch already averages 16 reads across the PWM period) | 1 uF to 2.2 uF, ceramic best. The pull on the line is worked out from this reading: fit it |
| 100 k | BTS7960 B+ screw (soldered right at the screw) | the long wire to GPIO2 | battery divider top: the long wire carries only the divided voltage | leave the divider out (both resistors) and send `{"id":1,"cmd":"set","key":"vbat_wired","val":false}` after every start-up: no `vbat`, no battery checks |
| 22 k | GPIO2 | GND | battery divider bottom (12.6 V reads 2.27 V) | as above: the firmware assumes exactly 100 k / 22 k |
| 20 A fuse | battery + (XT60 lead #2) | BTS7960 B+ | main fuse | none: never run without it |

Optional: 100 nF from GPIO2 to GND (steadies `vbat`).

#### 3. Power

```
3S battery + --> 20 A fuse (XT60 lead #2) --> BTS7960 B+ screw --+--> 100 k (at the screw) --> long wire --> GPIO2 --> 22 k --> GND
3S battery - -----------------------------------------------> BTS7960 B-

BTS7960 M+ / M-  --> wiper motor red / black (never the green park switch wire)
ESP32 power: USB from the Jetson (from the Mac on the bench)
```

- **Motor:** battery, then the 20 A fuse, then BTS7960 B+ and B-. Use thick wire (14 AWG) on B+, B-, M+ and M-.
  Never connect the motor's green wire (a park switch): tape its end off.
- **ESP32:** powered over USB from the Jetson (on the bench: from the Mac). Never connect the battery to the ESP32
  5V or 3V3 pins.
- **Common ground:** ESP32 GND and the BTS7960 logic GND must be joined.
- **Battery divider:** it feeds `vbat` in telemetry, the battery checks (`NO_POWER` under 6 V, `BROWNOUT` under
  9.9 V while the motor runs) and the motor model behind the angle count (the speed at a duty depends on the battery).
  With the battery unplugged `vbat` reads about 0.

#### 4. BTS7960 details

- **10 k pull-downs on R_EN and L_EN.** While the ESP32 resets or is being flashed its pins float, and a floating
  enable pin can let the motor twitch. Solder both on the UNDERSIDE of the board, from the EN pin's joint to the one GND pin's joint (on the top side the jumper
  plugs would no longer fit). BENCH_TEST.md step 10 checks them.
- **RPWM and LPWM.** Battery out, ESP32 board not plugged in: measure ohms from RPWM to GND and from LPWM to GND at the driver. Anything under
  about 100 k is fine. Open: solder a 10 k there too. At rest the program switches both enable pins off, so one stuck wire alone cannot turn the motor.
- **VCC** to ESP32 3V3, **GND** to ESP32 GND.
- **IS divider:** tie R_IS and L_IS together, a 1 k resistor to GPIO1, a 680 R resistor from GPIO1 to GND. The IS pin
  gives motor amps divided by 8500: at 20 A that is 2.35 mA, about 1.6 V at GPIO1. So `amps_per_volt` = 12.5 (the
  default).
- **Check for an onboard IS resistor first.** Unpowered, R_IS and L_IS tied, meter (ohms) from that point to GND. Open
  means no onboard resistor: 12.5 is right. A resistance Rb changes the scale:
  `Rx = 1680 in parallel with Rb`, then `amps_per_volt = 8500 x 1680 / (Rx x 680)` (two onboard 1 k give about 54.5).
  Set it with `{"id":1,"cmd":"set","key":"amps_per_volt","val":54.5}` (your number), then calibrate it
  (CALIBRATION.md).
- **Which way is FORWARD.** FORWARD must turn the hand crank end (left side of the launcher) counter-clockwise. The motor sits
  behind a pair of gears, so its own shaft then turns clockwise. You see it on the bare motor in BENCH_TEST.md
  part 1, steps 5 and 6: FORWARD is clockwise when you look at the end of the motor's shaft. If it is the other way round:
  battery unplugged, swap the two motor wires at M+ and M-.

#### 5. Contact switches

Each contact is a printed green lever with two screws: when the lever is pressed, the two screw heads touch. A wire end sits
under each head.

- One wire of each contact goes to its pin, the other to GND. All the GND wires may share one GND pin. No resistors. Telemetry `sw` shows only the closed ones.

| Contact | Pin | Letter in `sw` | Closed means |
|---|---|---|---|
| `SW_HOME`, right lever on the rail | 21 | `H` | the carriage is at the front. Opens after the first 4 mm of a draw, closes again at the shot |
| `SW_SEATED`, left lever on the rail | 41 | `S` | the motor pod on the launcher's left side presses it (in the dart's papers this is the RIGHT pod). It is read as the draw begins; while the launcher is drawn it is open |
| `SW_INDEX`, lever on the gear stand | 40 | `I` | it sits on one of the six bumps of the main gear (24 of every 60 degrees) |

A broken wire looks like an open contact, and an open `SW_HOME` counts as a drawn launcher: the safe side.

#### 6. Build order, step by step

You need: multimeter, the 20 A fuse lead (XT60 lead #2), resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k, a 1 uF capacitor.

##### Part A: build

1. Battery unplugged. Solder the two 10 k under the BTS7960 board: R_EN to GND, L_EN to GND.
2. Battery unplugged. Check the BTS7960 for an onboard IS resistor (section 4). Write the number down.
3. Battery unplugged. Wire the IS divider: R_IS and L_IS tied, 1 k to GPIO1, 680 R from GPIO1 to GND, and the 1 uF
   capacitor from GPIO1 to GND at the ESP32 end.
4. Battery unplugged. BTS7960 logic: RPWM GPIO4, LPWM GPIO5, R_EN GPIO6, L_EN GPIO7, VCC 3V3, GND to ESP32 GND.
5. Battery unplugged. Battery divider: solder the 100 k right at the BTS7960 B+ screw, run the long wire from its
   other end to GPIO2, 22 k from GPIO2 to GND.
6. Battery unplugged. Contacts: one wire to the pin from section 5, the other to GND. Launcher not built yet: a wire from pin
   21 to GND and one from pin 41 to GND instead.
7. Battery unplugged. USB check with no power wiring yet: plug USB into the port labelled USB, do "First look" in
   README.md, close each contact and watch `sw`. Now `vbat` and `amps` must read about 0. Unplug USB.
8. The fused XT60 lead, NOT on the module yet, its two ends held well apart: battery in, red probe on the red wire: battery voltage, POSITIVE. Battery out.
   (The BTS7960 has no protection against a reversed battery.) Then, battery unplugged: lead + to BTS7960 B+, - to B-. Use 14 AWG. The 20 A fuse in the + lead.
9. Battery unplugged. Motor loose, meter on ohms: a few ohms or less between its two wires; from each wire to the motor's bare metal `OL`. Not `OL`: stop and ask.
   Then the motor to M+ and M- (red to M+, black to M-).
10. Battery unplugged. Ground: check ESP32 GND and BTS7960 GND are joined.

##### Part B: checks with the multimeter (still unplugged)

11. Beep mode: **B+ to B- must NOT beep.** A very short chirp is fine (capacitors charging from the meter). A steady
    beep is a short: stop and find it.
12. Beep mode: ESP32 GND to BTS7960 GND must beep (common ground). ESP32 3V3 to GND must not beep; 3V3 must not beep
    to B+.
13. Ohms: GPIO2 to GND about 22 k (a bit less is fine). R_EN to GND and L_EN to GND about 10 k.
14. Every motor and power screw terminal tight, no bare strand touching its neighbour.

##### Part C: first power (then BENCH_TEST.md)

15. Battery unplugged. Plug USB in first. The Serial Monitor shows telemetry with `"state":"IDLE"`.
16. The very first time with the motor's wires off M+ and M-; when all is good, battery out, motor on, and once more. Hands clear of the motor. Plug the battery in, last. Nothing should move. Compare the battery voltage at the XT60
    with `vbat` in telemetry. If anything is hot, smells or the motor moves on its own: unplug the battery at once.


# 8. Flashing both ESP32s

Rules for both boards: battery unplugged (dart: power loop plug out) before the USB cable goes in. Use a data USB
cable. Flash the dart XIAO before it is soldered in.

## 8.1 Base: ESP32-S3 DevKitC-1


*From `firmware/base/README.md`:*

### GrappStar base station firmware (base-3.0.8)

This is the program for the computer board in the base (ESP32-S3 DevKitC: a black board as long as a finger, with two USB
sockets side by side). It runs the one wiper motor that draws the launcher, fires it and winds the line in, and it reads the
three printed contacts, the motor current and the battery voltage. It fits the one-motor base (`base/spec/D51.md`, printed
parts D54). It has passed its tests on a computer; it has not run a real base yet, so go one step at a time.

#### First flash and first look (one page, about 30 minutes)

**The rule: battery unplugged whenever a wire or a plug moves. For this page the battery stays away altogether.**

**A. Once, on the Mac** (skip it if you did it for the dart)

1. Install Arduino IDE 2 (arduino.cc).
2. Arduino IDE > Settings > Additional boards manager URLs, paste:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager: search `esp32`, install **esp32 by Espressif Systems** (3.3.x). No extra library is needed.

**B. Flash**

1. USB cable (one that carries data) into the socket marked **USB**, not the one marked UART.
2. File > Open `firmware/base/grappstar_base/grappstar_base.ino`. The `.h` files open as tabs next to it.
3. Tools > Board > esp32 > **ESP32S3 Dev Module**. Tools > **USB CDC On Boot: Enabled**. Tools > Port: the one that appeared
   (`/dev/cu.usbmodem...`). Change nothing else.
4. Click the arrow (Upload). You should see `Hard resetting via RTS pin`. No port, or an error: hold the BOOT button, tap RST,
   let go of BOOT, upload again, then tap RST once.

**C. First look, USB only.** Two short jumper wires stand in for the contacts: pin **21 to GND** (carriage at the front) and pin
**41 to GND** (dart in the launcher). Pull the USB cable while you put them on.

| Do | You should see | If not |
|---|---|---|
| Tools > Serial Monitor, line ending "Newline", tap RST | a line with `"evt":"BOOT"`, `"fw":"base-3.0.8"`, `"phase":"REST"`, then lines starting `{"tel":` running by ten times a second | nothing at all: wrong socket, or "USB CDC On Boot" was not Enabled. `"phase":"COCKED"`: the wire on pin 21 is off; the base takes that for a drawn launcher, on purpose |
| type `{"id":1,"cmd":"ping"}`, Enter | `{"id":1,"ok":true,"fw":"base-3.0.8",...}` between the other lines (untick Autoscroll to read) | line ending is not "Newline". `BAD_JSON`: a typing mistake, use straight quotes |
| look at `"sw"` | `{"H":1,"S":1}`: both contacts closed | |
| pull the wire off pin 21, put it back | `H` goes away and comes back | wrong pin: count again from the print on the board |
| the same with pin 41 | `S` goes and comes back | the same |
| touch a wire from GND to pin 40 | `I` appears while it touches | the same |

`vbat` and `amps` show nonsense on a bare board (about 9 and 8 were seen): those two pins hang in the air until the resistors of
WIRING.md are fitted. Send no motor command to a board without those resistors.

**D. Next:** wire it (WIRING.md, all with the battery unplugged), then BENCH_TEST.md: first power, which way the motor turns, stop,
and the fault checks, with what you should see at each step. The numbers of your own motor come after that (CALIBRATION.md).

#### Flashing again later

Battery unplugged, USB cable from the board to the Mac, Upload. The wiring can stay on. Your bench settings stay in the board.
From a terminal: `arduino-cli compile -u -p <port> --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc firmware/base/grappstar_base`.

#### What it does

| Motor | What turns | Jobs |
|---|---|---|
| FORWARD (`dir` 1) | the big gear, through a one-way bearing | draw the launcher (`cock`), let it go (`fire`), back to rest |
| BACKWARD (`dir` -1) | the line drum, through a screw collar; a second one-way bearing holds the big gear | wind line in: between the draw steps, the tow, bringing the dart home |

A shot: `cock` draws the carriage in 24 small steps and winds the loose line in after each one (about a minute), then
`READY`. `arm` gives a six-digit token that lives 3 seconds, `fire` with that token winds the line tight once more and lets go:
the shot comes about 10 s after the command. After the landing: a gentle wind-in while the dart drills (`creep`), `tow` to
pull the rover, `stop`, and `retrieve` to bring the dart home into the launcher.

There is no way to let a drawn launcher down again: only a shot empties it. Treat it as loaded from the moment you send `cock`.

There is no force sensor. The pull on the line is worked out from the motor current, so it has to be calibrated once with a
luggage scale (CALIBRATION.md). The operator page warns until that is done and refuses a tow.

#### Commands by hand

In the Serial Monitor, one line each. The `id` is any whole number; the answer carries the same one.

```
{"id":2,"cmd":"status"}
{"id":3,"cmd":"jog","dir":-1,"ms":500}
{"id":4,"cmd":"stop"}
{"id":5,"cmd":"set","key":"springs","val":1}
{"id":6,"cmd":"clear"}
```

`"ok":false` with an `"err"` means refused, nothing moved. A `FAULT` line says why the base stopped; fix the cause, then `clear`.
Everything is in PROTOCOL.md. On the Jetson the same goes through `python3 -m grappstar base console` (stop the service first:
`sudo systemctl stop grappstar`).

#### Safety in short

- No shot without all of these: dart seen in the launcher when the draw began, line wound in, a fresh token, the `fire` command.
- Any doubt about the launcher counts as "drawn". After a power cut nothing moves by itself.
- The motor stops when: the current is too high, the shaft stands still, a contact does not come when it must, the battery sags,
  the Jetson has been silent for 2.5 s, or the board itself hangs.
- The yellow plug (XT60) in the motor's battery wire, the one with the 3 m string, is the real emergency switch: pull it and the motor is dead while the computers
  stay on. It is the only plug you may pull with the battery in.
- The pull is limited: 50 N at most, less when the dart is close (PROTOCOL.md section 2).

Left out here, you do not need it to build (firmware/base/README.md has it): Files; When base/spec/params.py changes; Tests on the computer.


## 8.2 Dart: XIAO ESP32S3

One library is needed here: Adafruit BNO08x. After the first upload by USB you can upload over WiFi (port "kedge"). On a bare XIAO the `z`
scan finds nothing: 0x40 and 0x4a only appear once the two sensors are wired.


*From `firmware/dart/README.md`:*

### KEDGE dart firmware v5.3 (dart v37, also runs v35 and v36)

This is the program for the small computer in the dart (a Seeed XIAO ESP32S3, the thumbnail-sized board with the USB-C
socket). After landing it turns the dart onto its belly if needed, drills it in, holds, lets go again when asked, records
the flight, and takes commands over WiFi.

#### First flash and first look (one page, about 30 minutes)

**The rule: the power loop plug (the ON switch in the dart's tail) is OUT whenever the USB cable is in.** Never both.

**A. Once, on the Mac**

0. The files, if you have none yet (Terminal, about 280 MB, wait for `DONE`):
   `curl -fsSL https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s mac`
1. Install Arduino IDE 2 (arduino.cc).
2. File > Preferences (Mac: Settings) > Additional boards manager URLs, paste:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager: search `esp32`, install **esp32 by Espressif Systems** (3.3.x). 4.0.0, what Install gives on 29 December
   2026, builds too. Big: about 2 GB to fetch and 7 GB on the disk (seen on Linux).
4. Tools > Manage Libraries: install **Adafruit BNO08x** and say yes to its extra libraries.

**B. Flash**

1. Plug OUT. USB-C cable (one that carries data) from the Mac to the XIAO.
2. File > Open `firmware/dart/kedge_dart/kedge_dart.ino` (in your `GrappStar` folder). A second tab, `kedge_logic.h`, opens with it.
3. Tools > Board > esp32 > **XIAO_ESP32S3**. Tools > Port: the one that appeared (`/dev/cu.usbmodem...`). Change nothing
   else.
4. Click the arrow (Upload). The first build takes a while (39 seconds on a 4 core Linux machine; a Mac was not timed). You should see: `Done uploading` or `Hard resetting via RTS pin`.
   No port, or an error: hold the tiny **B** button on the XIAO, tap **R**, let go of B, upload again, then tap R once.

**C. First sign of life, still on USB.** A bare board is enough.

Tools > Serial Monitor, 115200 baud, "No line ending", tap R. Then type `h`, Enter.
**Good:** `KEDGE v5.3 (v37) ready. 1/! pods down/up  2/@ leg out/back  3/# drills in/out`

| Then | Bare board (nothing soldered) | Wired dart |
|---|---|---|
| on start, or after tapping R (may scroll past) | `INA219 not found: ...` and `BNO085 not found: ...`; later `I2C bus stuck: recovered ...` again and again. **All three are right** | neither "not found" line |
| `z`, Enter | `0 device(s). Expect 0x40 (INA219) and 0x4a or 0x4b (BNO085).` | `I2C device at 0x40` (current sensor) and `0x4a` or `0x4b` (tilt sensor) |
| `b`, Enter (tilt) | nothing to read | roll, pitch and about `1.00 g` when still |
| `4`, Enter | `refused: no foot on this dart` | the same |

Nothing can move on USB alone: the motors get power only from the battery side. A wired dart that does not answer like
the right column: USB out, loop plug out, check wires 25 to 32.

**Red text? The five likeliest, word for word**

| You read | Cure |
|---|---|
| `fatal error: Adafruit_BNO08x.h: No such file or directory` | A, step 4 |
| `fatal error: kedge_logic.h: No such file or directory` | open the `.ino` inside its folder `kedge_dart`, with both files in it |
| `#error "Set Tools > USB CDC On Boot: Enabled. ...` | wrong board: B, step 3. USB CDC On Boot must say Enabled |
| `A fatal error occurred: Could not open /dev/..., the port is busy or doesn't exist.` | close the Serial Monitor, plug in again, pick the port again |
| `A fatal error occurred: Failed to connect to ESP32-S3: No serial data received.` | hold **B**, tap **R**, let go of B, upload, then tap R once |

Empty Serial Monitor and no red text: the port, 115200, then `h` again.
These messages were made on Linux with arduino-cli and esp32 4.0.0. Upload, port and Serial Monitor were **not** tried: that needs the board.

**D. First look on its own power** (wired and meter-checked, WIRING.md; run sheet step 4.11: the lid and all covers are still off)

1. Pull the USB cable. Video antenna clicked on. Hands away from the motors. Put the power loop plug in, a finger on its white socket.
   You should see: nothing moves, nothing gets warm in 30 seconds. Anything hot or smelling: plug out at once.
2. On the phone or Mac join WiFi `KEDGE`, password `grappstar` ("no internet" is normal). Open `http://192.168.4.1`.
   You should see: `IDLE`, `INA219 ok`, `BNO085 ok`, a rail of 7.4 to 8.4 V, `battery ok`.
3. Hold a button on the page: that motor runs (keep a finger on top of the deploy motor, the lid is not on yet). Let go: it stops at
   once. The big STOP button stops everything.
4. Go on with BENCH_TEST.md, step 1. It says which way every motor must turn and which numbers to write down.

The board gets hot after a while with its WiFi on: 50 to 60 C on its silver lid in a warm room, too hot to keep a finger on for long. That is normal; pull the plug when you are not using it.

#### Is this board too hot?

Both small boards side by side on the table, nothing connected, not lying on metal, each with its antenna clicked on.

| Do | Good | Not good |
|---|---|---|
| Not plugged in. Meter on ohms: 3V3 to GND, then 5V to GND, on both boards | both boards about the same | much lower than on the other board: a short. Look under it with a torch for solder or metal |
| Plug it in. A finger on the silver lid for the first minute | warm at most | too hot to touch within one minute: this board is broken, use the other |
| Same sketch on both, 15 minutes each, standing free in the air | both get equally hot | one gets much hotter: use the other |
| Meter on volts, plugged in: 5V to GND, 3V3 to GND | 4.75 to 5.25 V, and 3.2 to 3.4 V | 5V higher: another cable or socket. 3V3 wrong: this board is broken |

#### What is new in 5.3 (29 December 2026)

Found by checking the program on a computer. None of it was tried on a real dart.

- **Lying on its back, it no longer believes "upright"** when the tilt sensor sends only half of its data, or when it still slides.
- **STOP gets through faster.** One forgotten browser window could hold it up for 5 seconds, now 1 second. It also no longer stops a running anchor.
- **AUTO works again after you made the motors slower with `-`.** Before, it stopped with "wire open" although no wire was open.
- **A stuck leg can be cleared by hand:** hold `@` until the leg stops. Before, only pulling the plug helped. So look at the leg: the dart now believes you.
- **A weak leg motor** ends in "cannot turn over", no longer in a leg fault that stays.
- **RELEASE after switching on also folds the leg.** It may have been out when the power went. The leg motor runs for about 2 seconds.
- **The page no longer shows old advice** ("press AUTO") when the dart is armed, or "restarted in flight" when it did not.

#### Flashing again later over WiFi

USB unplugged, power loop plug in, Mac on WiFi `KEDGE`. Tools > Port > network port `kedge`, Upload. All motors stop and
the dart disarms when the upload starts.

#### Driving it

- Web page: join `KEDGE`, open `http://192.168.4.1`. Hold a button or key to run, release to stop.
- Serial Monitor: type a key and press Enter, each press runs 1.5 s.
- Page buttons `video on` / `video off` (optional switch, WIRING.md); third status line: battery, orientation, video.
- Keys: `1`/`!` pods down/up, `2`/`@` righting leg out (over the nose)/back (fold), `3`/`#` drills in/out (`4`/`$`
  refused: no foot), space or `s` STOP,
  `a` auto-anchor, `r` release, `A` arm/disarm (auto-anchor on landing), `+`/`-` speed, `i` current, `b` attitude,
  `p` status, `f` flight log summary, `z` I2C scan, `h` help.
- Jetson: see `API.md`.

#### Safety built in

- All motors are off from the first lines of `setup()`. If the chip resets, the DRV8833 inputs fall low and the
  motors coast.
- Every manual run has a deadman (350 ms on WiFi, 1.5 s per Serial key) and a total hold cap (8 s, 2 s without the
  INA219). A motor driven into an end stop stops on stall.
- WiFi client gone: manual motors stop at once. An anchor or release that was started over WiFi stops after 3 s without a word (below).
  The anchor on landing and one started over USB carry on (they have their own limits).
- Over-current trip 2000 mA, low rail (under 5.6 V while driving), sequence time limits, jam detection in release.
- All safety runs in its own task every 5 ms with a 2 s watchdog; a stuck web client or Serial port cannot block it.
- After a brownout or watchdog reset the dart boots with motors off and reports `FAULT` until `/stop`, `/auto`, `/release` or `/arm`.
- INA219 missing: manual keys only (on timers), auto and release refused. BNO085 missing: no arming, no flight log.
- A stuck I2C bus is recovered (9 clocks and a Wire restart). If the web loop hangs for 30 s while nothing moves, the
  dart is not armed or in flight, and no OTA upload runs, it restarts itself.
- `/auto` refuses when the battery is critical (6.6 V at rest; `/release` always runs; arming with auto needs 7.0 V). In soil the pods are
  milled down in pulses (up to 150 s; loam about 90 s). Released drills that stick are rocked before `DRILL_JAM`.
- A dart on its side or back is righted first (one motor at a time, drills off, 6 moves at most, then fault
  `NOT_UPRIGHT`); the leg's far stop in air is normal; the pods never deploy with the leg out.
- The deploy guard stops the pods when the drill pair reaches 67 % of its stall (`depth_limited`): the main safeguard
  that the drills can still be backed out in firmer loam.
- v4.5: the drills are at full speed before their tips touch the ground, they run on until the tail is back down, and an
  anchor with the tail still up says so (`tail_up`).
- v4.6: a pod that slipped on its motor in a hard landing (it hangs a little low) no longer spoils the count. `/auto`
  waits up to 4 s for a silent tilt sensor before it decides.
- **Power on with the leg and the pods folded** (drive them to stall toward fold with `@` and `!` before loading the
  dart). The firmware counts their travel from power-on to tell a jam from the fold stop.

A step that was started over WiFi stops when the dart has heard nothing for 3 seconds (motors off, leg and arms stay as
they are), says in which step when the link is back, and goes on only at AUTO or RELEASE. So keep the page open meanwhile.

#### Leg out in front (v5.0, a switch, off)

With the switch on, the leg swings out in front after the arms, presses the nose up, and the drills turn up to 90 s with
about twice the push (calculated). **It is off as delivered.** Turn it on only after both say yes:

1. The 10 minute table test in `kedge/round11/LEG_HOLD.md` (does the leg's worm creep back while the drills shake it?).
2. The kitchen scale test in `docs/next_version/drill_bite/TABLE_CHECK.md`.

Then set `#define KEDGE_LEG_FRONT 1` in `kedge_dart/kedge_logic.h`, run `test/run_tests.sh`, and load. The dart's page then
says `drills: LEG OUT IN FRONT first`. Rope stays loose while it drills. After a long try the drill motors rest 10 minutes;
on the plain (not black) dart do at most three tries in a row, then wait half an hour. The program does not count the three.
Details and the simulated grounds: `docs/test_runs/LEG_OUT_SWITCH.md`.

#### Tuning

The current limits and travel times in `kedge_logic.h` (`struct Tuning`) are guesses from motor data and older bench
numbers at 8 V. Measure the real ones with BENCH_TEST.md steps 3 to 5 and 9 and write them in at step 10. Then run the PC
tests, `tools/sync_kedge_fw.sh`, and upload.

Left out here, you do not need it to build (firmware/dart/README.md has it): Files; For arduino-cli users; PC tests; Simulator (Linux, optional).


# 9. Jetson setup

The Jetson already runs JetPack 6.2 (Ubuntu 22.04, Python 3.10) from the SD card with WiFi and SSH. Keep numpy
below 2 and do not pip install opencv-python (both broke things in August).


*From `jetson/README.md`:*

## GrappStar rover software (Jetson)

The program of the rover's own small computer: it looks through the cameras, aims the launcher, runs the whole mission and shows the operator a web page.

**State, December 2026:** installed and tried on the real Jetson with its webcam and with bare boards. A whole mission ran only against simulated machines. **Where to begin:** without a Jetson with the simulator, with one with section 9.1.

This folder is the software that runs on the rover's Jetson Orin Nano. It talks to the base station (USB serial),
the KEDGE dart (WiFi), and two cameras, and it serves the operator page in a web browser.

Run everything from this folder (`jetson/`) with `python3 -m grappstar <command>`.
Every command has `--help`, for example `python3 -m grappstar serve --help`. If this README and `--help`
disagree, `--help` is right (and please fix this README).

Marked **NOT VERIFIED** below: things nobody has checked on the real hardware yet.

**Checked on the real Jetson (11 Dec 2026, JetPack 6.2 L4T R36.4.7, Python 3.10, numpy 1.26):** install,
`check_env` (no problems), `selftest` ALL PASS, fast tests (15 min), operator page in sim from a laptop to DONE, the desk window with the real Kiyo X, Kiyo X
intrinsics (`calib/intrinsics.json`). Found there:

- An old `pip install opencv-python` in `~/.local` hides NVIDIA's OpenCV (no GStreamer). Fix:
  `python3 -m pip uninstall opencv-python`; `check_env` must then show OpenCV 4.8.0 with GStreamer YES.
- Firefox on JetPack 6.2 is a snap and does not start. On the Jetson's own screen use `python3 -m grappstar desk`
  (a desktop window, no browser); phones and laptops still use the web page.
- Kiyo X USB ID is 1532:0e06 (the rule now has it). 1280x720 MJPG gives about 50 fps in room light, 1080p 30.
- The lens calibration (`calib/intrinsics.json`) is used from 12 Dec on; before that the app ignored it until
  `calibrate mount` was done. Ranges stay marked rough until the camera is mounted and `calibrate mount` is run.
- Base board (12 Dec, bare ESP32-S3 on USB, the older firmware base-2.0.0): ping, status, STOP and restart
  work; 10 min of ping + status, about 22,000 commands, 0 errors, ping median 1.8 ms, max 8.1 ms. Not tested: motors,
  switches, battery sense, unplugging USB while the app runs.
- Dart board (12 Dec, bare XIAO on USB, the older firmware v4.4): boots, KEDGE WiFi, status (127 reads, 0 errors) and stop.
  It was reported very hot after about 40 min. Warm is normal with the WiFi on; if you cannot keep a finger on it, unplug
  it and look for a short before powering it again (firmware/dart/README.md).
- Joining KEDGE on the built-in WiFi takes the Jetson off the home network, and it did not rejoin by itself afterwards
  (about 20 min offline). Plug in Ethernet before a dart test.
- Capture dongle (13 Dec, no receiver): USB 534d:0021, YUYV 720x480 at 30 fps, 30 s with 0 failed reads, black frames.
  Fixed names installed: /dev/grappstar-base and /dev/grappstar-dartcam work. The first base command right after
  plugging in can come back BAD_JSON (board still booting); retry.
- The calibration board can be a laptop screen: show a 10 x 7 square board full screen, measure a square
  (it was 21 mm on the laptop used) and pass it as `--square`.

### Command summary

| Command | What it does |
|---|---|
| `python3 -m grappstar desk` | desktop window on the Jetson's monitor: both cameras, STOP (Esc), mission, prompts, target, base, dart, log. Starts the server itself and stops it (and the cameras) when the window closes. `desk --sim` for the simulator |
| `python3 -m grappstar serve` | operator page at `http://<jetson>:8080`. Options: `--sim`, `--port 8080`, `--base /dev/grappstar-base`, `--dart 192.168.4.1`, `--rover-cam /dev/grappstar-rovercam`, `--dart-cam /dev/grappstar-dartcam`, `--fourcc YUYV` or `MJPG` |
| `python3 -m grappstar cameras` | list cameras and the formats they offer |
| `python3 -m grappstar base status` / `ping` / `monitor` | talk to the base. `monitor` prints telemetry live (Ctrl+C stops). Only one program can hold the base port at a time (serve, monitor, console, cmd): a second one says "port busy" |
| `python3 -m grappstar base cock` / `fire` / `tow --max-n 40` / `reel` / `retrieve` | one base action. The command stays until the action has ended (the base stops its motor when nobody talks to it), Ctrl+C stops it. `fire` asks you to type FIRE. `base stop` lets a held tow go |
| `python3 -m grappstar base cmd '<json>'` | send one raw command, e.g. `'{"cmd": "status"}'` |
| `python3 -m grappstar base console` | one connection that prints telemetry (twice a second) and every event, and sends what you type: a word (`stop`, `estop`, `status`), a word with `key=value` pairs (`reel duty=0.3 max_n=20 until=stop`) or a JSON line. `quit` ends. Use it for calibration (watch the tension, type `stop`) |
| `python3 -m grappstar dart status` | one dart status reading |
| `python3 -m grappstar dart key <c> --hold <s>` | hold a dart motor key for s seconds |
| `python3 -m grappstar dart auto` / `release` / `flightlog` | auto anchor, release sequence, download the flight log |
| `python3 -m grappstar mockbase --pty` | fake base for testing; prints a pty path to use as `--base` |
| `python3 -m grappstar calibrate intrinsics` / `mount` | rover camera calibration (step 7) |
| `python3 -m grappstar.vision.calibrate dart --images ...` | dart camera (fisheye) calibration (step 7b) |
| `python3 -m grappstar replay <logdir>` | re-run the vision on a recorded mission |
| `python3 -m grappstar learn extract` / `latency` / `flight` / `terrain` | re-learn the vision numbers on your own footage (section 9.12) |
| `python3 -m grappstar selftest` | run checks that need no hardware |


### 9.0 What you need

- Jetson Orin Nano Super with JetPack 6.2 on its SD card (already done in August: hostname `GrappStar`).
- Internet for the Jetson during install (home WiFi or Ethernet).
- A way to type on it: monitor and keyboard, or SSH from the Mac: `ssh <your user>@GrappStar.local`
  (or its IP address: `hostname -I` on the Jetson shows it).
- For later steps: the base station (ESP32-S3 DevKitC-1) and a USB cable, the Razer Kiyo X, the RC832 receiver and
  the DIGITNOW USB capture dongle, the KEDGE dart, a phone or laptop for the operator page.
- A printed checkerboard for step 7.

Two things learned in August that this kit works around:

- snap is broken on JetPack 6.2. Use `apt` for everything, never `snap`.
- numpy must stay below 2. pip once upgraded it to 2.x and broke system packages. The install keeps it at 1.x.

### 9.1 Get the code

Only the webcam demo, and never used Linux? One page is enough: `docs/build/JETSON_FIRST.pdf`.

On the Jetson:

```bash
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
cd ~/GrappStar/jetson
```

- The first line gets only what the Jetson needs, about 10 MB (the whole project is more than 6 GB). Wait for the word DONE.
- After a break: the same line again, it goes on where it stopped. To update later: the same line again.

### 9.2 Install

```bash
cd ~/GrappStar/jetson
bash setup/install.sh
```

It asks for your password (sudo). What it does, in order:

1. apt installs `python3-numpy python3-serial python3-pytest python3-pip v4l-utils network-manager`.
2. OpenCV: JetPack normally already has OpenCV for Python (NVIDIA's build, with GStreamer). If `import cv2` already
   works the script leaves it alone. Only if it is missing does it run `apt install python3-opencv`.
   Why not `pip install opencv-python`? The pip version has no GStreamer, carries its own JPEG and video libraries
   (August's JPEG mismatch was exactly this kind of clash), and can drag numpy up to 2.x.
3. `pip install --user -r requirements.txt` for anything apt did not provide. The file pins `numpy>=1.21,<2`.
4. Adds you to the groups `dialout` (serial ports) and `video` (cameras).
5. Installs `setup/99-grappstar.rules` so the devices get fixed names:
   `/dev/grappstar-base`, `/dev/grappstar-base-uart`, `/dev/grappstar-rovercam`, `/dev/grappstar-dartcam`.
   `/dev/grappstar-base` needs the base's USB serial number: step 4 sets it. Until then that name is missing.
6. Runs `setup/check_env.py` and prints a report.

Then **log out and back in** (or `sudo reboot`) so the new groups work.

Check any time with:

```bash
python3 setup/check_env.py
```

Look for: numpy 1.x, cv2 with `V4L2 YES` (and `GStreamer YES` on the Jetson), pyserial, groups dialout and video yes.

Optional: start the operator page automatically at boot (do this after step 3 works):

```bash
bash setup/install.sh --service
systemctl status grappstar          # should say "active (running)"
journalctl -u grappstar -f          # live log, Ctrl+C to leave
```

The service runs `python3 -m grappstar serve --port 8080` as your user from this folder, and restarts it if it
crashes. While the service runs, do not also start `serve` by hand (both want port 8080). Stop it with
`sudo systemctl stop grappstar`, remove it from boot with `sudo systemctl disable --now grappstar`.

Optional: onnxruntime-gpu for a GPU terrain model. Not needed to run anything. See the note at the bottom of
`requirements.txt` (Jetson AI Lab wheel, NOT VERIFIED).

Optional: maximum performance mode (already set in August): `sudo nvpmodel -q` shows the mode. `jtop` shows load.

### 9.3 Test with no hardware

Nothing needs to be plugged in for this step. It also works on a PC.

```bash
cd ~/GrappStar/jetson
python3 -m pytest                  # all tests; ends with "N passed"
python3 -m grappstar selftest      # quick checks, prints PASS or FAIL per check
python3 -m grappstar serve --sim   # operator page with a simulated base, dart and cameras
```

With `serve --sim` running, open the page:

- on the Jetson itself: `http://localhost:8080`
- from the Mac or phone on the same network: `http://GrappStar.local:8080` or `http://<jetson IP>:8080`
  (find the IP with `hostname -I`).

You should see both camera views moving (simulated) and base and dart status updating. Ctrl+C in the terminal
stops the server. Step 8 walks through a whole simulated mission.

Test the real base client against a fake base (two terminals):

```bash
python3 -m grappstar mockbase --pty           # terminal 1: prints a path like /dev/pts/5
python3 -m grappstar base ping --base /dev/pts/5    # terminal 2, using the path it printed
```


### 9.4 Plug in the base

**Battery unplugged.** For this step the base runs from USB only: the Jetson's USB powers the DevKitC. Do not connect
the big battery or the motor yet (if you are following the build guide, they are already wired: battery
unplugged, just check the USB port). Any time you change wiring, unplug the battery first.

Why this step matters: the base (ESP32-S3 DevKitC) and the dart (XIAO ESP32S3) show up on USB with the same ID,
303a:1001. To tell them apart, the Jetson remembers the base's own USB serial number (each board has a different
one, it looks like `F4:12:FA:12:34:56`). Then `/dev/grappstar-base` only ever points at the base.

1. Battery unplugged. Unplug the dart's USB cable from the Jetson if it is plugged in. Only the base may be plugged
   in by USB for this step.
2. Plug a USB cable from the Jetson into the DevKitC port marked **USB** (the ESP32-S3 native port), not the one
   marked UART or COM. Check it is seen:

   ```bash
   lsusb                              # expect a line with 303a:1001 (Espressif)
   ls /dev/ttyACM*                    # expect /dev/ttyACM0
   ```

3. Save the base's serial number:

   ```bash
   bash setup/install.sh --no-apt
   ```

   It prints `ESP32-S3 board on /dev/ttyACM0, serial ...` and asks "Is only the base plugged in?". Answer `y`.
   It writes the serial into the installed rule and prints `base serial ...`.
   If it says more than one board is plugged in, unplug the dart and run it again.
   By hand instead: `udevadm info -q property -n /dev/ttyACM0 | grep ID_SERIAL_SHORT`, then
   `bash setup/install.sh --no-apt --base-serial <that value>`. Running install.sh again later keeps the saved
   serial. New base board? Run it again with `--base-serial <new value>`.
4. Unplug the base's USB cable and plug it back in. Check the name appeared:

   ```bash
   ls -l /dev/grappstar-base
   ```

   `/dev/grappstar-base -> ttyACM0` means it worked. If you used the UART port instead you get
   `/dev/grappstar-base-uart`; move the cable to the USB port.
5. Talk to it:

   ```bash
   sudo systemctl stop grappstar       # only if you installed the service: it holds the port and the cameras
   python3 -m grappstar base ping      # expect a reply with "ok": true
   python3 -m grappstar base status
   python3 -m grappstar base monitor   # telemetry lines about 10 per second, Ctrl+C stops
   ```

6. Only after this works, and following the base build guide: battery unplugged, wire the power side, then
   connect the battery last.

Now the dart may be plugged into the Jetson by USB too: it never gets the base's name. As a second guard, the
software only treats a port as the base once a valid base reply (a C1 JSON line) arrives, so it never sends base
commands to the dart.

The base firmware must use the native USB CDC (Arduino IDE: "USB CDC On Boot: Enabled", "USB Mode: Hardware CDC and
JTAG"). The base talks JSON lines (contract C1, `firmware/base/PROTOCOL.md`).

### 9.5 Cameras

**Battery unplugged** before connecting the RC832 receiver's power. Always screw the antennas onto the RC832 and onto
the dart's Caddx Ant VTX before powering them: a VTX powered without an antenna can burn out.

1. Plug in the Kiyo X and the DIGITNOW capture dongle (USB). Connect the RC832 video out (yellow) to the dongle's
   video in. Battery unplugged while you wire the RC832 power; power it as its label says (NOT VERIFIED which
   supply on the rover).
2. If the boot service is installed, stop it first (it holds the cameras): `sudo systemctl stop grappstar`.
   List the cameras:

   ```bash
   python3 -m grappstar cameras
   ls -l /dev/grappstar-rovercam /dev/grappstar-dartcam
   ```

   If a name is missing, run `lsusb`, find the camera's `ID vvvv:pppp`, and fix the line in
   `setup/99-grappstar.rules` (both IDs verified: Kiyo X 1532:0e06, dongle 534d:0021). Then rerun
   `bash setup/install.sh --no-apt` and replug.
3. See exactly which formats each camera offers:

   ```bash
   v4l2-ctl -d /dev/grappstar-rovercam --list-formats-ext
   v4l2-ctl -d /dev/grappstar-dartcam --list-formats-ext
   ```

   Look for `YUYV` and `MJPG` and the sizes listed under each.
4. Pick the format. The software always asks for a format explicitly, because on JetPack the default path through
   NVIDIA's JPEG library failed in August (Cheese crashed). Default is YUYV:

   ```bash
   python3 -m grappstar serve --fourcc YUYV     # safe, works at lower resolutions
   python3 -m grappstar serve --fourcc MJPG     # needed for 1920x1080 on the Kiyo X
   ```

   If the picture is black or you see JPEG errors with one, try the other.
5. Dart video: power the dart (its VTX transmits). On the RC832, press the button to step through channels until
   the picture is clean. The RC832 must be on the same band and channel as the Caddx Ant VTX (the VTX shows its
   channel with its LED or button; see its manual). Snow means wrong channel, no antenna, or too far.
6. Start `serve` and check both views on the page. The dart view is analog: some snow and dropouts are normal,
   and the software marks bad frames and skips them for vision.
7. The dart camera is a fisheye: calibrate it once (section 9.7b). The analysis works on the interlaced frames as
   they come (`--deinterlace none`, the default; it was tested that way). Its video reaches the Jetson a little late
   (the capture delay, 0.06 s assumed): measure it after the first shots (section 9.12, step 1).

### 9.6 Dart WiFi (and how the operator connects)

The dart is a WiFi access point: name **KEDGE**, password **grappstar**, address **192.168.4.1**. The Jetson must
join it to control the dart. At the same time the operator's phone or laptop must reach the Jetson's page.

#### The plan

- The Jetson's built-in WiFi joins KEDGE. Always.
- The operator connects in one of three ways. **Start with A** (nothing extra to buy). Move to B or C for real
  missions if A is slow or drops.

| Option | Operator connects to | Page address | Good | Bad |
|---|---|---|---|---|
| A | KEDGE too | `http://<Jetson KEDGE IP>:8080` | nothing extra, simplest | all video goes through the dart's small ESP32 radio, which also carries the dart's own commands. NOT VERIFIED how well it copes |
| B | Jetson hotspot GRAPPSTAR-ROVER on a USB WiFi adapter | `http://10.42.0.1:8080` | separate radio for video | needs a USB WiFi adapter with Linux AP mode support |
| C | travel router plugged into the Jetson's Ethernet | Jetson's address on the router | most reliable | one more box to power |

The ESP32 access point allows only a few clients at once (4 by default), so with option A keep it to the Jetson and
one operator device.

#### Join KEDGE from the Jetson

Do the install (step 2) first: once the built-in WiFi is on KEDGE, the Jetson has no internet through it.

Power the dart, then on the Jetson:

```bash
nmcli device                                  # find the WiFi interface, usually wlP1p1s0
nmcli device wifi list                        # KEDGE should be listed
sudo nmcli device wifi connect KEDGE password grappstar ifname wlP1p1s0 name kedge
# KEDGE has no internet: never use it as the default route
# keep retrying when the dart is off, and prefer it over home WiFi
sudo nmcli connection modify kedge ipv4.never-default yes ipv6.method ignore \
    connection.autoconnect yes connection.autoconnect-priority 10 connection.autoconnect-retries 0
ping -c 3 192.168.4.1
python3 -m grappstar dart status
```

Replace `wlP1p1s0` if `nmcli device` shows a different name. Back to home WiFi for updates:
`nmcli connection up <home wifi name>` (list names with `nmcli connection show`).
Note: with priority 10, the Jetson picks KEDGE whenever the dart is on.

Dart commands:

```bash
python3 -m grappstar dart status            # phase, battery, motors
python3 -m grappstar dart key 2 --hold 1.0  # hold "leg out" (the righting leg) for 1 s
python3 -m grappstar dart auto              # auto anchor sequence (righting first if the dart is not belly down)
python3 -m grappstar dart release           # release sequence
python3 -m grappstar dart flightlog         # download the last flight log
```

Dart keys (firmware v5.3): `1` pods down, `!` pods up, `2` righting leg out (over the nose), `@` leg back (fold), `3` drills in,
`#` drills out. Quote the symbols in the shell, e.g. `dart key '!' --hold 1.0`. `4` and `$` do nothing: `no foot on this dart`.

#### Tell the Jetson how the IMU sits in the dart

The dart's flight log is in the BNO085 chip's own axes. The bench test in `firmware/dart/BENCH_TEST.md` (step 7)
finds how the chip sits in the hull. Write it as three entries: which chip axis points along the nose (body x),
which points left (body y) and which points up when the dart lies level (body z), with a minus sign where the chip
axis points the other way. Examples: `x,y,z` (chip matches the dart), `y,-x,z` (chip turned 90 degrees). Put it in
`settings.json` (below) as `"imu_axes": "y,-x,z"`, or pass `--imu-axes y,-x,z` to `serve`. A mirrored entry (for
example `y,x,z`) is refused: one sign is wrong.

#### Settings file

Copy `settings.example.json` to `settings.json` in this folder and edit it once. `serve` (and the boot service)
read it, so you do not have to type options. Options typed on the command line still win. Keys: `base`, `dart`,
`rover_cam`, `dart_cam`, `fourcc`, `rover_fourcc`, `rover_size`, `dart_size`, `tow_limit`, `tip_pull_n` (tipping test, section 9.9; 0 = not tested), `range_m` (measured landing distance,
0 = computed), `no_drag_in` (true switches the gentle wind-in off), `imu_axes`, `deck_height`, `dart_cam_calib` (section 9.7b), `dart_hfov_deg` (lens guess without a calibration, default 135),
`dart_aspect` (`4:3` or `16:9`), `dart_video_latency_s` (capture delay, section 9.12, default 0.06).
A value that cannot be right (a word instead of a number, a mirrored `imu_axes`, a height in cm) is not used: its default counts,
and the page says so in a yellow bar.

#### Quick switch: `setup/field.sh` (option A, no sudo)

```bash
bash setup/field.sh field    # dart on first: joins KEDGE, checks the dart answers, prints the phone address
bash setup/field.sh home     # back to the home WiFi (remembers which one; retries for about 3 min)
bash setup/field.sh status   # which network, and the page address
```

Its connection `grappstar-kedge` never starts by itself, so at home the Jetson does not jump to the dart when the
dart is switched on (the `kedge` connection below, priority 10, does). The desk window also shows the phone address
at the bottom right.

#### Option A: the operator joins KEDGE too

1. On the Jetson, find its KEDGE address:

   ```bash
   ip -4 addr show wlP1p1s0         # look for "inet 192.168.4.x"
   ```

2. Phone or laptop: join WiFi KEDGE (password grappstar). It will say "no internet": choose to stay connected
   (Android asks; turn off "switch to mobile data" if it keeps leaving).
3. Open `http://192.168.4.x:8080` (the x from step 1). `http://GrappStar.local:8080` may also work (mDNS works on
   iPhone and Mac, not on every Android).

#### Option B: hotspot on a USB WiFi adapter

1. Plug in the USB WiFi adapter. `bash setup/hotspot.sh list` shows it (a name like `wlx...`).
2. Start the hotspot (it also starts at every boot from now on):

   ```bash
   bash setup/hotspot.sh up                 # picks the USB WiFi adapter
   bash setup/hotspot.sh up wlx00c0ca123456 # or name it
   ```

   It only ever uses a USB adapter. It refuses the built-in WiFi and the interface the `kedge` connection uses,
   and says "No USB WiFi adapter found" if none is plugged in.

   This runs `nmcli device wifi hotspot ifname <adapter> con-name grappstar-hotspot ssid GRAPPSTAR-ROVER
   password grappstar`.
3. Operator: join **GRAPPSTAR-ROVER** (password grappstar), open `http://10.42.0.1:8080`.
4. Stop it: `bash setup/hotspot.sh down`. Status: `bash setup/hotspot.sh status`.

Do not run the hotspot on the built-in WiFi: that radio is on KEDGE.

#### Option C: travel router on Ethernet

1. Set up the travel router as a normal WiFi router (its own WiFi name and password, DHCP on). Plug a cable from
   one of its LAN ports to the Jetson's Ethernet port.
2. On the Jetson:

   ```bash
   nmcli device                                    # find the Ethernet name, usually eth0 or enP8p1s0
   sudo nmcli connection add type ethernet ifname eth0 con-name rover-lan ipv4.method auto \
       connection.autoconnect yes
   ip -4 addr show eth0                            # the Jetson's address on the router
   ```

   Replace `eth0` with the name `nmcli device` showed.

3. Operator: join the router's WiFi and open `http://<that address>:8080`. In the router's admin page you can
   reserve that address so it never changes.

### 9.7 Calibrate the rover camera

The rover aims the base at things it sees, so it must know how its camera maps pixels to angles (intrinsics) and
how the camera sits on the rover (mount: height and tilt).

You need: the rover camera plugged in (`/dev/grappstar-rovercam`, step 5) and a printed checkerboard.
Run every command from this folder (`jetson/`). Files go into `calib/`. Every command has `--help`.

#### Print the checkerboard

- **9 by 6 inner corners** (that is 10 by 7 squares), **25 mm squares**. A generator such as calib.io
  ("Checkerboard", 10 columns, 7 rows of squares, 25 mm) or OpenCV's `pattern.png` works.
- Print at 100 percent ("actual size", no "fit to page"). Measure a square with calipers.
- `--square` is in **metres**: 25 mm is `--square 0.025`. If you measured 25.3 mm, type `--square 0.0253`
  (not 25.3: that would be 1000 times too big).
- Tape it flat on something stiff (cardboard, a clipboard). A bent board gives bad results.

#### Intrinsics

1. Stop the operator page if it is running (it holds the camera): `sudo systemctl stop grappstar`.
2. Take 20 pictures of the board:

   ```bash
   python3 -m grappstar snap --n 20
   ```

   Before each picture, hold the board in a new place: near and far, left, right, top, bottom corners, and
   tilted. Keep it still, avoid glare, then press Enter. The pictures are saved as `calib/images/snap_00.png`
   to `snap_19.png`.
3. Work out the intrinsics from them:

   ```bash
   python3 -m grappstar calibrate intrinsics --images calib/images/*.png --square 0.025
   ```

4. It prints the result and saves `calib/intrinsics.json`. Check `rms` (the error in pixels): under 0.5 is good,
   over 1 means take the pictures again. `n_used` is how many pictures it could use.

#### Mount

1. Fix the camera in its final position on the rover. If it moves later, redo this part.
2. Rover on flat ground. Lay the board flat on the ground in front of it, all of it in view.
3. Take one picture, then work out the mount:

   ```bash
   python3 -m grappstar snap --n 1 --out calib/ground
   python3 -m grappstar calibrate mount --image calib/ground/snap_00.png --square 0.025
   ```

   It uses `calib/intrinsics.json` from the step above automatically (it prints "using intrinsics"). If it
   prints a WARNING about an uncalibrated camera instead, do the Intrinsics part first.
4. It saves camera height, pitch and roll to `calib/rovercam.json`. Check the height against a tape measure.
5. Check: put an orange object at a distance you measured with a tape (for example 5.0 m) from the ground point
   under the front of the rail, click it on the page, and compare the range the page shows
   (it adds the camera offset by itself). Within about 5 percent is good.

### 9.7b Calibrate the dart camera (fisheye)

The Caddx Ant in the dart nose is a fisheye: it bends straight lines, and the 720x480 capture squeezes a 4:3
picture, so its pixels are not square. The software turns every dart frame into a plain 100 degree view before it
looks for the horizon, the landing ground or the aerial map. For that it must know the lens. Until you calibrate it
uses a guess (an even fisheye with a 135 degree horizontal view, from the "165 degree" on the box). The guess is
fine for the landing verdict, but the aerial map and the horizon near the picture edges get better with a measured
lens. It takes about 10 minutes and you do it once.

You need: the same printed checkerboard as in section 9.7 (9 by 6 inner corners, 25 mm squares, taped flat on
cardboard), the dart powered with its VTX on, the RC832 on the right channel, and the dart view working on the
page (section 9.5). Good, even light (daylight indoors, no sun glare on the board).

1. Stop the page if it runs: `sudo systemctl stop grappstar`.
2. Take 60 pictures, one per second, while you move the board in front of the dart nose:

   ```bash
   python3 -m grappstar snap --dev /dev/grappstar-dartcam --fourcc YUYV --size 720x480 --fps 30 --n 60 --interval 1 --out calib/dartboard
   ```

   During that minute hold the board 15 to 40 cm from the nose and move it slowly through the whole picture:
   centre, then each of the four corners and each edge (the corners matter most: that is where the fisheye bends),
   near and far, and tilted up to about 45 degrees. Hold still for a moment at each place. Some pictures will have
   snow; that is fine.
3. Work out the lens:

   ```bash
   python3 -m grappstar.vision.calibrate dart --images calib/dartboard/*.png --square 0.025
   ```

   It prints the horizontal field of view and the error in pixels (`rms`). Under 1 px is good. If it says the
   board reached less than 60 percent of the picture, record again and go further into the corners. It saves
   `calib/dartcam.json`.
4. Put it in `settings.json` (it is already the default path): `"dart_cam_calib": "calib/dartcam.json"`. The page
   writes "dart lens: calibrated" in the system log at start (`runs/system.jsonl`).

Tested on synthetic pictures (`tests/test_lens.py`): 24 noisy board pictures through a 145 degree fisheye give the
field of view back within 0.1 degree and every pixel's direction within half a degree.

If you change the camera's picture shape in its menu (4:3 or 16:9), calibrate again (or set `"dart_aspect"`).

### 9.8 Operator page tour and a full dry mission in sim

Start the simulator and open the page (step 3):

```bash
python3 -m grappstar serve --sim
```

What is on the page (layout may differ a little from this list):

- **Camera views**: rover camera and dart camera, live. Tap (or click) the rover view to mark a target, or press
  **Auto target**.
- **Base** telemetry: state, launcher (REST or LOADED, or NOT KNOWN SAFE when the link is down), how far it is drawn, line out, pull on
  the line (worked out from the motor current), current, battery, contacts, fault.
- **Dart** telemetry: link, phase (IDLE, ARMED, FLIGHT, LANDED, ANCHORING, ANCHORED, RELEASING, FAULT), battery, warnings.
- **Mission**: current step, history, **Preflight**, **Start mission**, **Abort**, and the **prompt** card.
  The mission stops and asks you before each big move. The confirmations, in order: **Base may move**, **Rover in
  place**, **Cock**, **Fire** then **FIRE NOW** (two presses), and the landing verdict (**Anchor** or **Retrieve and
  reshoot**). After "Base may move" the base is LIVE: it also moves between prompts.
- **LAUNCHER LOADED** (red line at the top): the launcher is drawn or being drawn. Hands off the rail. It cannot be let down
  again: only a shot into a clear area, line tied to the dart, empties it.
- **Recover dart**: when a mission was aborted while the dart is still out or the launcher was left drawn. It releases the dart if
  needed, offers the shot into a clear area for a drawn launcher, and reels the dart home. Keep clear of the line.
- **Target and settings**: distance and direction of the target. The rail is fixed at 34 degrees, so the dart always lands at about the
  same distance (computed: 4.8 m with three springs, 3.5 m with two, 1.7 m with one; the base tells the page how many are set). The page
  tells you how far to turn and drive the rover so that the target sits there. A typed distance is measured from the ground under the
  front of the rail; a tapped target gets the camera offset by itself. After the first shots measure the real landing distance with
  a tape and enter it under **Landing distance m, measured**: from then on that number counts.
- **Tow limit** at the dart: 4 kg (40 N) at most, the same as the hand pull. More (50 N) only after the drills are proven:
  `serve --drills-proven "DAY KG"`, off as delivered.
- **Tipping pull, measured**: the pull that just lifts the rover's rear wheels (tipping test, section 9.9). The line never pulls with more
  than two thirds of it. While it is 0 (not tested), 15 N is the most, and the page says that the tipping test is missing.
- **Wind the line in gently while the dart drills in** (on by default): while the dart reports that it is drilling, the base takes in the
  loose line and then a centimetre at a time, so that the drills are pressed into the ground a little. Switched off, the dart
  anchors without it.
- **Landing zone**, **Mosaic**, **Flight**: the verdict (GO, NO_GO or UNSURE with reasons), the aerial map from the dart video, the
  flight analysis.
- **Manual**: **Cock**, **Retrieve**, **Clear fault**, **Recover dart**, record on or off; hold-to-run jogs of the motor
  (back = wind line in, stops by itself at 10 N; forward = only as far as the first tooth); the dart keys (1 ! pods, 2 @ righting
  leg, 3 # drills).
- **STOP** and **ESTOP** (both: motor off now). Always visible at the top (on a phone one big STOP button). Keyboard: **Esc**
  is STOP from anywhere on the page (Space too, when you are not typing). Holding STOP for 1 s is ESTOP. Know where they
  are before you press anything else. A STOP is sent again until the launcher has confirmed it. If the page says **STOP IS NOT
  CONFIRMED** or **NO LINK TO THE ROVER**, do not wait: pull the yellow plug by its string (stop rule, section 9.9).
- **The line under STOP** always says what happens now and what to do next. White: nothing moves. Yellow: something moves, or a
  question is open. Red: the launcher is loaded, or nobody knows. The button to press next has a yellow ring.
- Set the phone to never lock its screen: a locked phone has no STOP button. Page and phone need no internet.
- **The phone goes away in the middle** (locked, no WiFi, battery, another app in front): a choice under **Target and settings**, and the page says it before the
  mission starts. **Stop at once** is set: every motor stops (a locked phone: at once, a lost WiFi: within 3 seconds), the gearbox holds the line, and the mission asks
  Retry or Abort. Only an answer moves something again. It counts for the page that pressed the last button: another open page that nobody watches does not keep the
  motor running. **Finish the step, then wait** is the old way: only with a second phone or the window on the Jetson's monitor open, and somebody at it.
- **What stopping costs.** A WiFi gap of 3 seconds ends a pull that was going well; Retry goes on from there. While the launcher is being drawn it stays half drawn: treat it
  as loaded. A dart stopped in the middle of its anchoring holds badly. The run back to rest after a shot is not stopped: it ends by itself in the safe state.
- **On a slope the rover then hangs on the line.** Stopping does not let go: the motor is off and the gearbox holds (firmware/base/PROTOCOL.md; not tried on a real slope).
  Calculated, without friction: a 5 kg rover on 20 degrees pulls with 17 N, a 15 kg rover with 50 N. The line holds only as well as the dart does, so nobody stands below the
  rover or beside the tight line. Block the wheels first, then go to the page. Release and Retrieve let the line go loose: never before the wheels are blocked.
- **STOP on a bad line**: `jetson/STOP_TABLE.md` shows what still moved, and for how long, with late, doubled and lost messages.
- **The power goes off in the middle:** the launcher stops by itself, and so does the page. Look at the launcher first, from 2 m: it counts as loaded. When the Jetson is on again,
  type the line that fetches the programs once more (`scripts/get.sh jetson`, it repairs files that were half written), then start the page as always. After a shot that nobody
  saw it stays locked until somebody has looked. Films and logs are on the disk up to about 5 seconds before the cut, and a film that was cut off can be played.
- A film you started with **Record** ends by itself when less than 0.5 GB is free on the disk.

Security note: the page needs no setup. The server puts a fresh session token into the page each time it
starts, and every button press must carry it, so another web site cannot press buttons for you. After a server
restart the page reloads itself to get the new token. Anyone on the same WiFi can still open the page, so for a
password add `--token SOMEPASSWORD` to `serve` and open `http://<jetson>:8080/?token=SOMEPASSWORD` once on each
phone or laptop (it remembers it). This is plain HTTP, not encryption. STOP and ESTOP always work from the page,
with or without a token.

The mission steps, in order (the page highlights the current one; `base/spec/D51.md` section 6):

| Step | What happens | You do |
|---|---|---|
| PREFLIGHT | links, faults, dart seated, battery, videos, a target set | fix what it lists, then Retry; then confirm "Base may move" |
| AIM | the rail is fixed at 34 degrees; the page says how far to turn the rover and how far to drive it so the target is at the landing range | turn and place the rover, press Rover in place |
| COCK | the base draws the launcher in 24 small steps and winds the loose line in after each one, about a minute | confirm Cock |
| ARM | the dart's landing detector is armed (it only records; you decide on anchoring) | |
| FIRE | two confirmations; the base winds the line tight once more, and about 10 seconds later the dart flies | look at the line from 2 m away (closer only with the red safety bar in, in the window just in front of the yoke). Bar out, everyone behind the launcher: Fire, then FIRE NOW |
| FLIGHT | waits for the dart to say LANDED (or the dart video to go still) | |
| LANDING_ZONE | landing report, map, verdict; the base is told how much line is out | Anchor, or Retrieve and reshoot |
| ANCHOR | the dart rights itself if it is not belly down (righting leg from its back, pods from a flank), then the pods go down with the drills turning while the base winds the line in gently. Then the dart says whether it is in the ground (dart program 4.9) | first answer "The winch pulls the rope now. Is everybody 3 m away from the rope, to the side and behind the launcher?" **Pull** starts it, **Wait** keeps everything still and asks again, no answer is no yes. From then on nobody goes to the dart. **In the ground:** nothing to do. **NOT SURE** (with the reason): Release and reshoot (best), or Pull gently, at most 5 N until the next shot. A dart with an older program counts as not sure. **NOT in the ground:** Release and reshoot, or Use a hand anchor (the dart comes home and the mission ends). If it cannot right itself (NOT_UPRIGHT), Release and reshoot or Force anchor from the camera picture |
| CHECK | a test pull (15 N, or 5 N when not sure) that counts only if the pull was really felt and the line stands still. At 12 N or less the base winds in gently instead of towing, because a low tow limit is reached by the motor's own start | the same question again: **Pull** or **Wait**. If it fails: Release and reshoot, or Retry (the dart lets go, anchors again and is checked again). After two failures the page says that the ground is probably too hard |
| TOW | wind in up to the tow limit and hold; with the dart close the base lowers the limit, because the line then pushes the carriage back (how much it allows: `firmware/base/PROTOCOL.md`, "Close-tow cap"). So the page must know how many springs are really fitted. Never more than two thirds of the tipping pull, 15 N without the tipping test | Start pulling, then turn the wheels slowly while the line winds in, not faster than the line (about 5 cm each second). At each hold: Take up slack or Rover free. One person watches only the rear wheels. They lift: STOP |
| RELEASE | base stops (the gearbox holds the line), then the dart unscrews and folds (about 12 s, in firm ground up to 3 minutes) | if it is not sure that its arms are up (`pods_time_limit`), the next step asks you to go and look |
| RETRIEVE | the base reels the dart home at full speed down to 1.5 m, then slowly until it seats tail first in the carriage | if the dart did not say that its arms are folded: walk to it, lift it out and lay it down free, then it comes home with 5 N at most. Before every pull home the same question: **Pull** or **Wait** |
| DONE | mission over; the log folder is shown. A mission that never held the rover ends as ABORTED, not DONE | |

A NO GO verdict comes before the anchor: the dart is not anchored, so it comes straight home by RETRIEVE, and the
next shot starts at AIM.

If you abort after COCK and before FIRE, the launcher stays drawn and the red **LAUNCHER LOADED** line shows. Yellow plug out, then the red safety bar in, before anyone goes near. Press
**Recover dart** and fire into a clear area with the tether on, or Start a new mission.

Dry mission in sim, step by step:

1. Set the target first: tap it on the rover view, or press **Auto target**. Check the range and the advice.
2. Press **Preflight**. Everything should go green (base link, dart link, cameras, target). If it lists a
   problem, fix it and press Preflight again.
3. Press **Start mission**. Answer each prompt: Base may move, Rover in place, Cock, Fire, then FIRE NOW.
4. Watch the dart view: the simulated flight, impact and landing.
5. Read the landing verdict and look at the map. Press Anchor (or Retrieve and reshoot).
6. Follow the prompts through anchoring, the check pull, the tow, release and the retrieve.
7. Try **STOP** (or press Esc) and **ESTOP** in the middle of a second run and check the mission stops and says
   why. If the dart is still out or the launcher is loaded, press **Recover dart**.
8. Replay the recorded mission's vision:

   ```bash
   python3 -m grappstar replay <logdir>
   ```

   where `<logdir>` is the mission log folder (its path is printed in the terminal and shown on the page when
   the mission ends).

### 9.9 First real mission checklist

Before the first real launch:

- [ ] Steps 3 to 8 all worked. `python3 -m pytest` passes on the Jetson.
- [ ] Clear area: nobody in front of the launcher or anywhere along the flight path or the line. Check behind the
      target too. Everyone knows the shout for stop.
- [ ] Line tied to the dart tail and running straight from the drum through the hole in the carriage, laid so it cannot snag on the
      rover, feet or wires.
- [ ] Tipping test done (`docs/rover/MOUNTING_SHEET.pdf`, box 4): the rope pulls about 55 cm above the ground, and a light rover
      tips onto its nose before 40 N. No program notices that: the pull falls while the rover tips. Enter the lowest scale reading (not
      two thirds of it; scale in kg: times 10) on the page under "Tipping pull N", and in `settings.json` as `tip_pull_n` so that it is
      still there after a restart. The line then never pulls with more than two thirds of it, and with 15 N at most as long as it is 0.
      The commands `base tow` and `base reel` do not know this number.
- [ ] One person watches the rear wheels during every pull. They lift: STOP. The line stays tight then: hold the rover and roll it forward
      by hand until it stands again.
- [ ] Tow limit set, and you know what it is. The rule: 80 % of the dart's hand-pull holding force (TEST_PLAN B3) or two
      thirds of the tipping pull, whichever is lower; firmware cap 50 N at the dart, and lower with the dart close (the base caps it by the line out). Set it in two
      places: the base (`python3 -m grappstar base cmd '{"cmd": "set", "key": "limit_n", "val": 40}'`) and the Jetson
      (`settings.json` key `tow_limit`, or `serve --tow-limit <N>`, or the page's "Tow limit N at the dart" field).
      The default 40 N is only a start.
- [ ] Know the stop rule (the same in every GrappStar document):
      1. ESTOP or the page's STOP button.
      2. Pull the yellow plug in the motor's battery wire by its string (motor off, the Jetson stays up).
      3. The main battery.
      Cutting power FREEZES a drawn launcher and a taut line; it does not release them. Treat both as live. A drawn launcher is emptied only by a shot.
- [ ] The base is live from the "Base may move" confirmation until DONE.
- [ ] Battery charged (3S full is 12.6 V), 20 A fuse fitted. Battery unplugged while you check any wiring.
- [ ] Antennas on the VTX and RC832 before power. Dart view clean on the page.
- [ ] Dart status OK (`python3 -m grappstar dart status`), base ping OK, preflight all green.
- [ ] Recording on, so you can replay it.
- [ ] Number of springs set on the base (`base cmd '{"cmd": "set", "key": "springs", "val": 2}'`): the page shows it with the
      computed distance.
- [ ] HARD PREREQUISITE before any tow: the pull calibrated with the luggage scale (firmware/base/CALIBRATION.md section 4). There is no
      force sensor, the limit is worked out from the motor current. The mission refuses the TOW step until the base says it is
      calibrated (`get tension_cal`).
- [ ] The line looked at once in the drawn launcher: straight, no loops.
- [ ] The landing distance is fixed by the launcher: place the rover for it, do not expect it to reach a far target.

### 9.10 Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| No `/dev/grappstar-base` | base serial not saved yet, rules not installed, cable in the UART port, charge-only cable, or a different USB ID | `ls /dev/ttyACM* /dev/ttyUSB*`, `lsusb` (expect 303a:1001). Use the DevKitC port marked USB and a data cable. With only the base plugged in, rerun `bash setup/install.sh --no-apt`, answer `y`, and replug (step 4). If lsusb shows another ID, edit `setup/99-grappstar.rules` |
| Only `/dev/grappstar-base-uart` | cable in the UART/COM port | move it to the port marked USB |
| "The dart probably flew", base fault `SWITCH_DISAGREE` after a STOP | a STOP less than about 0.2 s before the shot can come too late | go and look, from 2 m away first, and treat the launcher as loaded until you see it empty. Then **Recover dart** and answer what you saw. Is the dart still in it: press nothing, take the emergency card, box 4 |
| The console says `LOCKED` and "NO SHOT SEEN" | a `fire` was sent and the launcher never said `RESET` with ok. The sled may hang on the tight line, about 20 cm back; after `clear` and `cock` the launcher would even say READY | keep away, look from 2 m, from behind. Then type what you saw: `i looked, the sled is at the front`, or `the line is hard`, or `i looked, the sled is on the gear, the line is soft` and after that `i looked from 2 m, the red bar is in`. Only these two together let the console empty a loaded launcher. No red bar in: it stays locked, do not touch it, treat it as loaded, `docs/safety/EMERGENCY_CARD.pdf`. `stop` and `status` always work. In a terminal: `python3 -m grappstar base looked "i looked, the sled is at the front"`. The lock is the file `jetson/shot_not_seen.json`: never delete it by hand. The operator page has the same lock and the same file |
| A typed command is "not a command" or "not complete" | a typing mistake: nothing was sent | the answer shows the right spelling. `cal seated`, `set springs 1`, `get free_a`, all others `name=value`, like `jog dir=-1 ms=500` |
| The operator page refuses every move after a shot | the same lock: `fire` was sent and nobody saw the shot end. A STOP during the shot locks as well | look from 2 m, from behind. Press **Recover dart**. "I looked: the sled is at the front" is asked twice, then it goes on. "Dart is still in it" ends with the emergency card, box 4: the page never offers another shot. The line gives way and the motor works: close the page's program and use the console, it asks for the typed sentence |
| "GO AND LOOK AT THE LAUNCHER" | the launcher does not know whether its spring is drawn: a stuck contact at the front, no shot seen, or the two motor wires swapped | look from 2 m away first, treat it as loaded. Then **Recover dart** and answer what you see. **Clear fault** does not help here, on purpose |
| "The small lever says that the dart is home, but the line counts as out" | the lever behind the dart sticks, or the dart slid home by itself and the line count is wrong | look and answer. Is the dart outside: free the lever by hand, then **Retry** |
| "The motor stands still, but the launcher reads that it draws current" (`CURRENT_SENSOR`) | a loose wire at the current board, or its zero was never set | yellow plug out, look at the wires. Then firmware/base/BENCH_TEST.md part 1, step 4 |
| `/dev/ttyUSB0` appears then vanishes (CH340) | brltty grabs it | `bash setup/install.sh --remove-brltty` |
| `Permission denied` on the serial port or camera | not in groups dialout or video yet | `groups` should list both. If not, `bash setup/install.sh --no-apt`, then log out and in (or reboot) |
| Base motion stops after 2.5 s with `HOST` "host silent" | nobody talks to the base any more: the program was closed or hangs | normal. Use `base console`, `serve` or the single commands, not a script that sends one line and exits |
| Base ping times out | wrong firmware USB mode, or another program has the port | check the firmware is built with "USB CDC On Boot: Enabled". Stop the service (`sudo systemctl stop grappstar`) or other `serve` before using `base` commands |
| Camera black, or JPEG errors like "Corrupt JPEG data" | format mismatch with NVIDIA's JPEG library (seen in August) | set the format explicitly: `--fourcc YUYV`, or `--fourcc MJPG` if YUYV does not offer the size. Check sizes with `v4l2-ctl --list-formats-ext` |
| Camera "busy" or will not open | another program has it (Cheese, a second `serve`, the service, calibrate) | close it. `sudo fuser /dev/video*` shows who holds it |
| Dart view is snow | RC832 channel does not match the VTX, antenna missing, dart off or too far | step the RC832 channel, check both antennas, move closer |
| Dart view stuck or blue screen | RC832 has no signal, dongle not getting video | check the yellow video cable and RC832 power |
| Dart unreachable (`dart status` fails, no ping to 192.168.4.1) | Jetson not on KEDGE, dart off, or out of range | `nmcli device` (is the WiFi on `kedge`?), `nmcli connection up kedge`, power the dart, move closer |
| Page unreachable from the phone | phone on a different network, wrong address, or serve not running | phone must be on KEDGE (A), GRAPPSTAR-ROVER (B) or the router (C). Find the address with `hostname -I`. On the Jetson, `curl -I http://localhost:8080` checks serve is up. `systemctl status grappstar` if using the service |
| Phone keeps leaving KEDGE | it wants internet | tell it to stay connected; turn off mobile data switching; or use option B |
| `numpy.core.multiarray failed to import`, "compiled using NumPy 1.x cannot be run in NumPy 2" | numpy 2 got installed by pip | `python3 -m pip install --user 'numpy>=1.21,<2'`, then `python3 setup/check_env.py` |
| Two OpenCVs (`cv2` version or GStreamer NO in check_env on the Jetson) | `pip install opencv-python` was run | `python3 -m pip uninstall opencv-python opencv-python-headless`, keep the apt one |
| A program wants `snap install` | snap is broken on JetPack 6.2 | use apt (or the project's apt or pip instructions) instead |
| Port 8080 already in use | the service is running, or an old `serve` | `sudo systemctl stop grappstar`, or close the other terminal. Or use `--port 8081` |

Left out here, you do not need it to build (jetson/README.md has it): File map; Re-learn on your own footage; How well the dart vision works (synthetic tests).


# 10. Calibration (base)

Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set limit_n 40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in. On the rover, where CALIBRATION.md says "battery unplugged" only so
you can touch a contact while reading `sw`, pull the fused motor plug instead (lead #2: motor dead, ESP32 and Jetson
still powered).

Sections 1 to 3 are done on the bench with the bare motor, right after the bench test part 1 (section 11.1). **Section 3b comes in the
assembled base, before the first draw**: five minutes that teach it the friction and the cam. The pull on the line
(section 4) needs a luggage scale and a bungee cord or strong rubber bands, and must be done before the first tow. The limit of the draw (section 5) and the look at the shot
(section 6) go with the first draws and shots (BENCH_TEST part 2, C). The values stay in the ESP32. Until the pull is calibrated the base uses a guess
from the physics model and the operator page refuses to tow.


*From `firmware/base/CALIBRATION.md`:*

## Base station calibration

Firmware `base-3.0.8`. Teach the base its real motor and springs. Do BENCH_TEST.md part 1 first. Sections 1 to 3 are done with the bare
motor, the rest in the assembled base. In this order, because each one uses the ones before.

- Commands go into the Arduino Serial Monitor (line ending "Newline"), or on the Jetson into `python3 -m grappstar base console`
  (after `sudo systemctl stop grappstar`). Short ones like `set free_a 2.5` work only in that console; the Serial Monitor needs the long
  line `{"id":1,"cmd":"set","key":"free_a","val":2.5}`.
- Whatever you `set` or `cal` here stays in the board, also after a new upload (`line_m` too, until the next shot). Read a value
  with `{"id":1,"cmd":"get","key":"free_a"}`. `{"id":1,"cmd":"cal","what":"factory"}` puts all of it back.
- After a `FAULT`: read `why`, fix the cause, `{"id":1,"cmd":"clear"}`.
- Battery unplugged before you move any wire, plug or the meter leads.

### 1. Current zero

Battery in, motor standing still for a second: `{"id":1,"cmd":"cal","what":"current"}`. `amps` reads 0. `OUT_OF_RANGE` means more than
5 A at rest: the wiring at pin 1 is wrong (WIRING.md section 4).

### 2. Current scale (multimeter with a 10 A socket)

The driver board's current output differs a lot from board to board, so compare it once with the meter. Only with the bare motor or a
loose line, never against a stop: a stalled motor would blow the meter's fuse.

1. Battery unplugged. Meter on 10 A DC, red lead in the 10 A socket, in the MOTOR wire: M+ screw, meter, red motor wire.
2. Battery in. `{"id":2,"cmd":"jog","dir":-1,"ms":1500}`, and read the meter and `amps` at the same moment (film both). The bare motor
   stops after 100 degrees (BENCH_TEST.md step 7): touch the pin 40 wire to GND, `clear`, again.
3. New value = old value x meter / shown. Example: meter 1.8 A, shown 1.5 A, old value 12.5: 15.0.
   `{"id":3,"cmd":"set","key":"amps_per_volt","val":15.0}`
4. Once more: both agree within 0.1 A. Battery unplugged, meter out, motor wire back on its screw.

### 3. Motor numbers for the design

The three weights and the turns in 30 seconds from the motor test (`base/stages/2_motor`) go into `base/spec/params.py`. Send them; after
they are in, `python3 firmware/base/tools/gen_params.py` and a new upload. The firmware then knows the real speed, strength and
current limits, and the warning "motor not measured" is gone.

### 3b. Friction and cam of the assembled base (before the first draw)

Gears, bearings and the drum rub, so the motor in the finished base draws more than the bare one. The base must know how much, because
it feels a tight line and the springs by the current above that. In the same run it learns how fast the shaft really turns and how
wide the printed bumps really press the `SW_INDEX` lever. No springs needed. Carriage at the front, no dart.

1. Two metres of line loose on the ground, nothing tied to its end, nobody near the drum. Battery in.
2. `{"id":1,"cmd":"set","key":"line_m","val":6}` (only so that the pull limit does not end the run early).
3. `{"id":2,"cmd":"reel","duty":1.0,"max_n":50}`. The line comes in, 9 cm a second: you have about 20 seconds. Count to three,
   `{"id":3,"cmd":"cal","what":"free"}`, count to three again, `{"id":4,"cmd":"stop"}`. Stop before the end of the line reaches the launcher.
4. `{"id":5,"cmd":"get","key":"free_a"}`: 1.5 to 2.5 is fine. Over 3: something rubs. Look for it before you go on (BENCH_TEST.md,
   "When something binds", steps 3 and 4).
5. Pull the line out again (BENCH_TEST.md, end of part 2) and set `line_m` back to 0.

If the reel ends by itself with `LIMIT`, it rubs a lot: look for it. Nothing found: `set free_a 2.5` and once more from step 3.

All of it counts at once and stays in the board. Do it again after every change of gears, bearings or drum, and whenever a draw stops with
"line stays loose", "SW_INDEX edge overdue" or "spring felt, SW_HOME still closed (or cal free)" although nothing is caught.

### 4. The pull on the line (before the first tow)

There is no force sensor. The base works out the pull from the motor current:

```
pull at the dart = k_n_per_a x (27 / radius of the line on the drum in mm) x (amps - free_a) + tension_offset_n
```

The operator page refuses a tow until this is calibrated. You need: a luggage scale; a solid post (a tree, a fence post) about 5 m in front of
the launcher; **something springy** that gives 5 to 15 cm when you pull it with 2.5 kg (a bungee cord, or strong rubber bands side by side:
try it by hand first); **no springs:** strong cord tied tight from the front spring pins to the pins on the fork, where the springs would sit (as in `docs/rover/MOUNTING_SHEET.pdf`, step 4), it
holds the carriage at the front and nothing is loaded; launcher empty; a towel to lay over the line; safety glasses. Without the springy part the line
goes tight with a jerk, and the numbers come out wrong. Do it with the launcher on its board and a heavy crate on it. Already on the rover?
Then one person holds the rover from behind: 25 N at the rope can tip a small rover onto its nose.

1. **Free current.** Section 3b once more, now that everything has run in.
2. Free the drum: `set require_seated false`, `{"id":4,"cmd":"jog","dir":1,"ms":800}`, one time each time the drum has to be freed, never twice in a row.
   Look at the carriage after every jog: it must stand at the front against the soft bumpers. It has moved: no more jog, the launcher counts as
   loaded, BENCH_TEST.md "When something binds". **`stop` and yellow plug out before a hand goes to the line or the drum.** Pull about 5 m of line out. In a row: line, scale, springy part, post. Leave the line about 30 cm loose. Measure from the front of the launcher to the scale, for
   example 4.8 m: `{"id":5,"cmd":"set","key":"line_m","val":4.8}`.
3. Towel over the line, 3 m to the side of it, nobody in line with it on either end: if something lets go, scale and rubber fly. Yellow plug in. First a gentle one: `{"id":6,"cmd":"tow","max_n":10}`, wait for `LIMIT`. The scale should show about
   1 kg. Over 2 kg the motor is much stronger than planned: `stop`, and send the numbers before you go on.
4. Now the pull that counts. `stop`, free the drum, yellow plug out, pull the line 30 cm loose again (hold it: it lets go with a jerk), set `line_m` again, then
   `{"id":7,"cmd":"tow","max_n":25}`. At `LIMIT` write down its `tension_n` and what the scale shows. The gearbox holds the line, so there is time.
5. Step 4 three times, always from a loose line. Each time work out: scale in kg x 9.81 / `tension_n`. Take the middle one of the three.
6. New value = old value x that number. Example: the scale shows 2.31 kg, `tension_n` 25.4: 2.31 x 9.81 / 25.4 = 0.89, and 16.6 x 0.89 = 14.8. `stop`, then
   `{"id":8,"cmd":"set","key":"k_n_per_a","val":14.8}` (your number, not this one).
7. Check, again from a loose line: `{"id":9,"cmd":"tow","max_n":20}`. The scale should show 1.6 to 2.4 kg. If not: steps 4 to 6 once more.
8. `stop`, free the drum, yellow plug out, untie the scale, `set require_seated true`. **Take the cord off.** Two people look and say "cord off".

`tension_offset_n` stays as it is.

### 5. Current limit of the draw

After the first good draw with ALL the springs you will use: `{"id":1,"cmd":"status"}` shows `peak_a`, the highest current of that draw. Set
the limit to 1.35 times that number, but not under 4 and not over 8: `{"id":2,"cmd":"set","key":"cock_trip_a","val":7}`. So a jam stops the
motor early. With one spring more, put it back to 8 first.

### 6. The draw and the shot

- `COCKED` shows `cock_deg` about 411 (394 with one spring). Look at the carriage: drawn back about 23 cm, the rack still well in the big gear's teeth. The real
  position may be up to 70 degrees less than the count (with one spring or rubber bands up to 90), never more. If it looks too close to letting go, lower the stop:
  `{"id":1,"cmd":"set","key":"cock_stop_deg","val":395}`.
- `READY` should say `"taut":true` when a dart is tied on. False: the line was still loose, look at it, then `cock` once more.
- `FIRED` shows `cock_deg` between about 430 and 500. Write down a few.

### A contact that says the wrong thing

`SW_HOME` open at the start means "drawn", whatever you see. Look at the carriage. Is it really at the front? Then the contact does not
touch: battery unplugged, clean or bend it, start again. `{"id":1,"cmd":"cal","what":"rest","force":true}` declares the launcher empty by your
own eyes. **Never guess here:** done on a drawn launcher, the next `cock` can fire it.


# 11. Bench tests

## 11.1 Base

Part 1 runs on the table with the bare motor, as soon as the electronics are wired. Part 2 is for the assembled base (base stage 5, order of
work step 7). Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set limit_n 40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in. In a table a long command stands on two or three lines: type it as ONE line, without a blank.


*From `firmware/base/BENCH_TEST.md`:*

### Base station bench test

Firmware `base-3.0.8`. First do the page "First flash and first look" in README.md, then wire the box (WIRING.md, with its meter
checks). This page is in two parts: **Part 1** the electronics with the bare motor, before the launcher is built; **Part 2** the
assembled base, from rubber bands to three springs. The geometry and the safety distances for Part 2 are in
`docs/build/TEST_PLAN.md`.

**Rules for all of it**

- Battery unplugged whenever a wire or plug moves. The one exception is the yellow plug (XT60) in the motor's battery wire, outside the box:
  it is the emergency switch, pull it at any time (from the second part on with a string of 3 m).
- The motor does not stop for a finger. Nothing near a turning shaft, no hand on it, sleeves and hair tied back.
- Keep `{"id":9,"cmd":"stop"}` ready to paste. In a hurry any line with the word stop in it stops the motor, also a bare `stop`.

Commands go into the Arduino Serial Monitor (line ending "Newline"), one line each. On the Jetson: `sudo systemctl stop grappstar`,
then `python3 -m grappstar base console`, where `jog dir=-1 ms=500`, `cal seated`, `set springs 1` or a bare `stop` is enough. The Serial Monitor
does not know these short ones: there `cal seated` is `{"id":1,"cmd":"cal","what":"seated"}`.

#### Part 1: electronics and bare motor

Set-up, battery unplugged: the motor on its board as in stage 2 of the base build (`base/stages/2_motor`, without the arm) or
clamped to the bench. Three wires with a bare end stand in for the contacts: pin **21 to GND** and pin **41 to GND** joined all the
time (carriage at the front, dart in place), a wire on pin **40** loose, to touch to GND by hand.

| Step | Do | You should see | If not |
|---|---|---|---|
| 1 | USB in, battery still out | telemetry with `"state":"IDLE"`, `"phase":"REST"`, `"sw":{"H":1,"S":1}`, `vbat` about 0, `amps` about 0 | `amps` of several A: the two resistors at pin 1 are missing or loose (WIRING.md section 4) |
| 2 | `{"id":1,"cmd":"jog","dir":-1,"ms":500}` | refused: `"err":"NO_POWER"` | answered `ok`: the battery divider at pin 2 is wrong |
| 3 | hands off, battery in, last | nothing moves; `vbat` within 0.3 V of the meter at the battery plug | moves, smells, gets hot: battery out at once |
| 4 | `{"id":2,"cmd":"cal","what":"current"}` | `ok`, and `amps` 0 | `OUT_OF_RANGE`: over 5 A at rest, wiring of pin 1. `CURRENT_SENSOR` at a later command: this step was left out, or the reading has moved by more than 0.5 A since |
| 5 | the jog of step 2 again | the shaft turns for half a second, **counter-clockwise when you look at its end** (this is BACKWARD, it winds line in); `wiper_deg` goes DOWN by about 30; `amps` about 1.5 to 3 while it turns | clockwise: battery out, swap the two motor wires at M+ and M-, again. No movement: meter between M+ and M- during a jog. Fault `CURRENT_SENSOR`: motor wire open, or the wire to pin 1 |
| 6 | the same with `"dir":1` | the shaft turns clockwise (FORWARD), a little less far; `wiper_deg` goes UP | |
| 7 | step 5 three or four times more | the base stops with `FAULT`, `ANGLE_SENSOR`, "SW_INDEX edge overdue". **That is right:** it has turned 100 degrees and no bump has pressed the contact on pin 40 | it never stops: battery out, report it |
| 8 | touch the pin 40 wire to GND once, then `{"id":3,"cmd":"clear"}`, then step 5 | it runs again (every touch is good for another 100 degrees) | `I` must show in `sw` while you touch |
| 9 | `{"id":4,"cmd":"jog","dir":-1,"ms":1500}` and at once `{"id":9,"cmd":"stop"}` | stops at once, `ABORTED`, `"why":"stop"` | battery out, report it |
| 9b | a strip of tape on the shaft as a flag. Phone on slow motion (240 pictures a second), film step 9 | from the moment the flag slows down until it stands still: at most 36 pictures (0.15 s). Write the number down | more: **no springs with this motor yet**, tell whoever looks after the program. It counts on a motor that stops quickly; in the simulation one that needs 0.2 s could draw too far |
| 10 | the long jog again, and while it runs press the RST button on the board | the motor stops at once, stays off, and the board starts again with a `BOOT` line | the two 10 k resistors at R_EN and L_EN are missing: battery out |
| 10b | only once, with the bare motor: in the sketch take the two slashes off the line `// #define HANG_TEST 1`, flash, long jog. The program hangs on purpose after one second | the motor stops within about a second, then `HELLO` with `"reset":"WATCHDOG"` (or `"PANIC"`). **Put the slashes back and flash again** | it runs on for longer: battery out, and tell whoever looks after the program |
| 10c | motor stopped for a second. Meter (volts): R_EN to GND, then L_EN to GND, at the driver. Then once more during a long jog | about 0 V at rest, about 3.3 V while it runs. So a stuck wire alone cannot start the motor | battery out, report it |
| 11 | battery out. Take one motor wire off its screw. Battery in, long jog | `FAULT` `CURRENT_SENSOR`, "motor on but no current" within half a second | battery out, report it |
| 12 | battery out, motor wire back on | | |

After every fault: `clear`. Write down: the `amps` of step 5, which way `dir` -1 turned, and how warm the driver board got.

**Now CALIBRATION.md sections 1 and 2. Not optional: before any spring.** Until the current scale is set with a meter in the motor's wire, the driver's own
measurement can be far off (its maker allows 3 to 14 thousand to one where the sketch assumes 8.5), so the 8 A limit of a draw could act anywhere between about 3 and 13 A.

#### Part 2: the assembled base

Do them in this order. Before every `cock`: safety glasses on, the free zone clear (20 x 10 m, 15 m only in front of a solid end, see the test day card; only the person at
the crank beside the launcher, behind a board), and the dart or the dummy lies in the launcher, tied to the line. Only with the rubber bands of part B the launcher stays empty. **From the moment you
send `cock` the launcher counts as loaded, and only a shot empties it.**

**The red safety bar**, for every draw with springs:

- It goes from the left straight through both walls of the rail, in front of the drawn yoke (the cross piece that the gear pulls back). The rail
  has two windows for it: **use the window just in front of the yoke, never one behind it.**
- The base stops a draw a little early on purpose, so that it never lets go by itself: with two or three springs it is mostly the rear window
  (yoke 209 mm back or more), with one spring the front window (169 mm or more).
- **No window is free in front of the yoke: nobody goes near.** Do not force the bar, do not turn the crank for it. Look from the side, 2 m away
  and behind the front end, or with the zoom of a phone.
- **`stop`, yellow plug out, then the bar in, only then anyone goes near a drawn launcher**, also just to look at the line. Whoever puts it in stands on the left, behind the front
  end, and touches nothing else.
- **Bar out before `fire`**, then everybody behind the launcher.
- **Nobody in front, also not with the bar in:** it stops the carriage, not the dart.

##### A. No springs, no line

| Step | Do | You should see | If not |
|---|---|---|---|
| 1 | Press each green lever by hand (battery out, USB in) | right lever on the rail: `H`; left lever: `S`; lever on the gear stand: `I`. With the carriage at the front `H` is on by itself | bend or clean the contact; the screws must part again by themselves |
| 2 | nothing: this was test 1 of part B of the second building sheet (`HOW_TO_BUILD_2_motor_side.pdf`), with the hand crank, before the two bits of filament went into the small gear. **Now the motor holds the gears: crank off, and it stays off** | | |
| 3 | Carriage at the front (`H` on). Pull the USB cable and plug it in again | `"phase":"REST"` | `COCKED`: `H` is not closed |
| 4 | battery in, `{"id":1,"cmd":"set","key":"require_seated","val":false}`, `{"id":2,"cmd":"jog","dir":-1,"ms":300}`, then **once** `{"id":3,"cmd":"jog","dir":1,"ms":500}`. Watch the gear with the six bumps next to the motor | the first moves its top edge a tooth to the rear, the second about two teeth **to the front of the launcher**. That is FORWARD. The six sided end on the left does not turn yet: there is play first | the other way round: battery out, swap the two motor wires at M+ and M- |
| 5 | `{"id":4,"cmd":"set","key":"line_m","val":6}`, then `{"id":5,"cmd":"reel","duty":0.5,"max_n":50}`, count to three, `{"id":6,"cmd":"stop"}` | after about a tenth of a turn the drum turns and would wind line; `I` comes and goes; the big gear under the rail stands still | the big gear turns back: its one-way bearing sits the wrong way round. The drum stands still: "The drum does not wind" in section 13 of the build guide (`docs/build/GrappStar_Build_Guide.pdf`) |

Then teach it the friction and the cam: **CALIBRATION.md section 3b** (five minutes, two metres of loose line on the drum). Without that a stiff mechanism
feels like a tight line, and the first draw may stop with "line stays loose" or "spring felt, SW_HOME still closed (or cal free)".

##### B. Rubber bands instead of springs, no dart, no line

Two strong rubber bands from the anchors to the carriage, just enough to pull it to the front by themselves.

1. `{"id":1,"cmd":"set","key":"springs","val":0}`. The base then counts the angle and does not wait to feel a spring. (The setting
   stays in the board. Forget it and step 3 is refused: `SPRINGS_NEED_DART`.)
2. `{"id":2,"cmd":"set","key":"require_seated","val":false}`: the launcher may be empty. Only rubber bands allow that. (It goes back to true at every restart.)
3. `{"id":3,"cmd":"cock"}`. About 24 small steps forward and back, about 80 seconds without a line; `step` counts. At the end `COCKED` and `READY`
   (`"taut":false`, there is no line).
4. `{"id":4,"cmd":"arm"}` gives a `token`. Within 3 seconds: `{"id":5,"cmd":"fire","token":123456}` with your number (type it all but
   the number beforehand). After about 20 seconds, in a stiff mechanism up to two minutes, the carriage flies to the front: `FIRED`, then
   `RESET`. Hands stay away all that time.
   **With rubber bands or one spring believe your eyes, not the word `RESET`.** The carriage has flown but no `FIRED` comes within two seconds: send
   `stop` at once. The bands are too weak to press the right-hand lever, or its wire is loose, and the motor would draw again.
5. Do it five times. Look at the gear teeth and the rack after each.
6. Test the stop: `cock`, and in the middle `stop`. It stops; `cock` again carries on to `READY`. Then fire it empty.
7. Test the power cut: in the middle of a `cock` pull the yellow plug AND the USB cable. Nothing may move. USB in, yellow plug in: `BOOT` with
   `"phase":"COCKED"`, `"cock_known":false`. `cock` (it now only winds line), `cal seated`, `arm`, `fire`: it takes up to two minutes
   and empties the launcher.
8. Part B is over: `{"id":6,"cmd":"set","key":"require_seated","val":true}`. From now on nothing flies without a dart.

##### C. One spring, then two, then three

**Never shoot an empty launcher with springs on.** A dart takes the energy of the springs away with it. Without one, the rubber bumpers at the
front have to stop the carriage alone: 530 to 750 N with two springs, 870 N with three, and they are made for 559 N. Something breaks. The base
refuses it (`cock` and `arm` answer `NOT_SEATED`, or `SPRINGS_NEED_DART` when `require_seated` is off), but only if it knows about the
springs and the left lever is not stuck. So look yourself, every time: the dart or the dummy lies in the launcher, tied to the line.

For each: battery out, launcher empty, carriage at the front, fit the spring, battery in, and tell the base:
`{"id":1,"cmd":"set","key":"springs","val":1}`, later 2, then 3. The dummy first, the real dart when the dummy flies well.

For every shot:

1. The left lever: `S` is off in `sw` while the launcher is empty. Dart or dummy in, tied to the line: `S` comes on. `S` always on: the lever is
   stuck, bend it free before anything else.
2. `cock`, wait for `READY`.
3. Look at the line, from 2 m away, or with the zoom of a phone. Closer only with `stop`, yellow plug out and the **red safety bar in**: from the drum to the dart it must lie straight, not in
   loops. A loop at the shot can catch the dart.
4. **Red safety bar out**, if it was in. Everybody behind the launcher, nobody in front. Only then the plug in again, if it was out.
5. `arm`, `fire` with the number. After the shot wait for `RESET` before anyone goes near.

| Springs | draw | highest `amps` in the draw (`peak_a` in `status`) | shot after `fire` | how far, base on the floor |
|---|---|---|---|---|
| 1 | about 60 s | about 3 | about 20 s, up to two minutes | 1.6 m |
| 2 | about 60 s | about 4 | about 11 s | 3.4 m |
| 3 | about 60 s | about 5 | about 11 s | 4.7 m |

**After 5 shots with springs the motor rests 30 minutes,** yellow plug out, in the shade (calculated, not measured).

These numbers come from the simulation with a guessed motor: write your own beside them. Stop and send them if `peak_a` is
over 7 with three springs, if the motor gets too hot to touch, or if anything creaks. A `FAULT` `OVERCURRENT` "wiper over 8.0 A"
in a draw means something binds or the springs are stronger than planned: do not raise the limit.

##### D. Winding in

| Step | Do | You should see |
|---|---|---|
| 1 | after a shot: `{"id":1,"cmd":"set","key":"line_m","val":5}` (your distance along the ground) | `ok` |
| 2 | `{"id":2,"cmd":"creep","slack_m":0.5}` | the line comes in for a second and a half, then the base stops by itself: `CREEP`, `"why":"host silent"`. That is right: only the Jetson, which asks again all the time, keeps it going |
| 3 | `{"id":3,"cmd":"retrieve"}`, walk beside the dart and keep it on its belly | it comes in, slows down for the last 1.5 m, slides into the launcher: `SEATED` |
| 4 | the pull: CALIBRATION.md section 4, before the first tow | |

To pull line out by hand the drum must be free. It is free after a shot. After winding it is locked: `set require_seated false`, then
`{"id":4,"cmd":"jog","dir":1,"ms":800}` frees it. **Once, never a second time:** the first tooth would take the carriage. After it the carriage
must still stand at the front against the soft bumpers. It has moved: no more jog, the launcher counts as loaded, go on with
"When something binds". The drum is still stiff: yellow plug out, a little more grease on the coarse screw and on the ring at its end.
Then `set require_seated true` again.

#### When something binds

A draw stops with `STALL` or `OVERCURRENT`, or the 20 A fuse blows. **The launcher is loaded, also half drawn: hands off the hand crank and
the gears.** Near the end of a draw a small turn of the crank lets the carriage go. If anyone has to go near: `stop`, yellow plug out, then the red safety bar in
first, into the window just in front of the yoke. No window is free in front of it: hands off the rail and the springs.

1. Bar out, area clear, dart or dummy in the launcher and tied to the line. `clear`, `cock`. It carries on: `arm`, `fire`, now it is empty.
   (`arm` answers `NOT_SEATED` after a restart: look from 2 m away that the dart is in and tied on, then `cal seated`.)
2. It stops at the same place again: battery out, and empty it by hand as the second building sheet says
   (`base/print_sets/HOW_TO_BUILD_2_motor_side.pdf`, "It is drawn and the motor does not run any more").
3. Only now look for the cause: carriage at the front, battery out, springs off, and the two bits of filament out of the small gear, or
   the motor holds everything. Hand crank on the left end: counter-clockwise turns the launcher, clockwise the winch. Feel for the
   tight spot.
4. Two new bits of plain 1.75 mm filament, **40 mm long**, straight through the small gear. It has three pairs of holes: use the two pairs nearest
   the teeth. Melt one end of each to a head, leave the other end sticking out about 4 mm. Shorter ones disappear inside the gear (it is 33.6 mm
   thick there), and pliers could not get them out again: with a dead motor that is the only way to empty a drawn launcher. Crank off, battery
   in. Do not raise the current limit, never fit a bigger fuse.


## 11.2 Dart

The dart bench tests are in section 6 (`firmware/dart/BENCH_TEST.md` and the dart's order of work, steps 7 and 9).

# 12. First tests, bench to field


*From `docs/build/TEST_PLAN.md`:*

## First tests, from the table to the garden

Every single part has its own test sheet: the base stages in `base/stages` (0 to 5), the dart in its fit test sheet, its run sheet and
`firmware/dart/BENCH_TEST.md`. This page says in which order they come and what follows when both machines work: the tests of both together.

Do them in order. When one fails, stop there, write down what happened, send a photo or a film, and do not try the next one.

**For every test:** battery unplugged before you touch a wire or a gear. From the first spring on: safety glasses for everybody, nobody in front, nobody
within 5 m beside the flight path, an adult with you, the two cards `docs/safety/TEST_DAY_CARD_HAND.pdf` (or `TEST_DAY_CARD_MOTOR.pdf`) and `EMERGENCY_CARD.pdf` printed. The real dart is never shot without
the rope tied on; only the dummy shots with the hand crank (A6) fly without it.

### A. Each machine alone

| Step | What | Sheet | Go on when |
|---|---|---|---|
| A1 | Dart: do the parts fit | `KEDGE_v37_after_the_print.pdf` (the small fit test was skipped) | the dry build goes together, the right-angle motor hangs on its shaft |
| A2 | Base: do the parts fit | `base/stages/1_fit_test` | the table is filled in |
| A3 | Base: how strong is the motor | `base/stages/2_motor` | the scale shows 2.2 kg or more for three springs, 1.5 kg or more for two |
| A4 | Base: the winch by hand | `base/stages/3_winch_by_hand` | the drum couples in and out thirty times without a miss, and is free again after each of ten lifts |
| A5 | Dart: built and wired, all motors turn the right way | run sheet (first power at its step 4.11, before the lid and the covers go on), then `firmware/dart/BENCH_TEST.md` steps 0 to 7 | every step passed |
| A6 | Base: the launcher by hand: first without springs, then with the strong black parts and one spring, then two or three, dummy dart | `base/stages/4_launcher` | five shots each in the range of the table, nothing cracked |
| A7 | Base: with motor and electronics, dummy dart | `base/stages/5_all_together`, `firmware/base/BENCH_TEST.md` | all six tests passed |
| A8 | Base: how hard it pulls | `firmware/base/CALIBRATION.md` section 4 | scale and screen agree within 3 N |

A1, A5 and part B belong to the dart, the others to the base. Neither waits for the other.

### B. The dart in the garden, by hand

| Step | What | Sheet | Go on when |
|---|---|---|---|
| B1 | One drill in your hand | `testkit/protocols/T1_drill_bite.pdf`, part A | past 2 cm and still going within 40 s, at 150 g in soft soil |
| B2 | It turns itself upright and drills in | `BENCH_TEST.md` step 9 | upright from its back and both sides, `ANCHORED`, comes out again after `RELEASE` |
| B3 | How hard can you pull | `kedge/DART_PULLTEST.md` test 2 | you know the lowest pull that moved it, for each soil |

Write the lowest number of B3 here: ____ N. The base's limit is 80 % of it, never over 40 N for the first pulls. On the rover a second limit comes on top: the tipping test (part E).

### C. Both together, on the ground

The base on its board on the grass with a heavy crate on it, not on the rover yet. Dart batteries charged. **Every time you change the springs, tell
the base how many are in** (`set springs 1`, 2 or 3): with the wrong number it can stop half way, or let go by itself.

Every shot the same way: dart in, tied to the rope (never an empty launcher with springs on, the bumpers would break); draw; look
from 2 m away that the rope lies straight (closer only with the **red safety bar in**, in the window just in front of the sled's cross piece); **red safety bar out**; everybody
behind the launcher; fire. Nobody in front, also not with the bar in: it stops the sled, not the dart.

| Step | Do | Good when |
|---|---|---|
| C1 | Dart with its plug OUT (no power), one spring, on the rope, over soft grass. Film from the side. 3 shots | flies nose first, the rope runs out without loops, about 1.6 m, nothing broken: look at nose, leg, arms, tail cover, rope |
| C2 | The same with two springs, 3 shots | about 3.4 m, nothing broken. This is the normal shot. The third spring for more distance and for a strong pull (the program allows 27 N at 2 m with two springs, 41 N with three) |
| C3 | Dart with power, only recording (`arm`, log only), two springs, 2 shots | after the landing it says `LANDED`, the flight log can be loaded. All motors still turn (keys 1, 2, 3 and back). Arms and leg fully folded again |
| C4 | Dart with power, `arm` with auto, two springs. The base winds gently while the dart drills (`creep`, or by hand 200 to 300 g on the rope) | turns upright by itself, drills in, `ANCHORED`. Try it 5 times and count |
| C5 | Pull: `tow` 15 N, then 25 N, then your limit from B3. Stand beside the rope, never in line with it | the dart holds, the base stops at the limit |
| C6 | `RELEASE`, then `retrieve`. Walk beside it the first times and keep it on its belly | drills out, comes home tail first, slides in, `SEATED` |
| C7 | C4 to C6 in one go, three times | nobody touches anything between the shot and `SEATED` |

C6 has never been tried on a real machine: the last 30 cm into the launcher are the most likely to go wrong. If it gets stuck, `stop`, battery out,
lay it in by hand and send a film.

### D. With the Jetson

1. First without any machine: `cd jetson && python3 -m grappstar serve --sim`, open http://localhost:8080 and run a whole mission on the screen.
2. Then base and dart connected, on the ground as in C, from the web page: C4 to C7 again.

### E. On the rover

The sheet for this part is `docs/rover/MOUNTING_SHEET.pdf` (where the launcher goes, how it is fixed, the balance point).

1. The rover screws first, the electronics box after: 4 of the 11 holes are under it. The LiPo strapped down. Wheels blocked. One shot with one spring, plug out: does the rover stay where it is?
2. Two springs, as C2.
3. **Tipping test, before the winch ever pulls.** The rope leaves the launcher about 55 cm above the ground, so a light rover falls onto its nose before the rope reaches full pull (calculated: a 5 kg rover at about 27 N), and the program does not notice it. Pull the rope by hand with the luggage scale until the rear wheels just lift: ____ N. **The limit is two thirds of that, or 80 % of B3, whichever is lower.**
4. Wheels free, on grass: anchor, `tow` with 10 N, 15 N, then up to your limit. First with the wheels only rolling, then the same spot with the wheels turning slowly, not faster than the rope comes in: how much less pull does it need? Nobody knows that number yet, write it down. One person watches only the rear wheels, with a finger on STOP. Does the rover roll toward the dart?
5. The whole mission from the web page.

**Passed** when the rover pulls itself 1 m toward the dart, the dart lets go, and comes home.

### Write down for every shot

| Date | Springs | Distance (m) | Dart ok? | Upright by itself? | `ANCHORED` after (s) | Pull that moved it (N) | What went wrong |
|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |


## How far it should fly

Compare your test results with these (`base/physics/d51.py`). They are worked out from `base/spec/params.py`: when your measured spring and
motor numbers are in there and the physics has run again, they change too.


| Springs | on the floor, without the line (stage 4) | on the floor, tied to the line (stage 5) | on the rover, tied to the line | speed, m/s | highest point |
|---|---|---|---|---|---|
| 1 | 1.8 m | 1.6 m | 1.7 m | 3.8 | 0.7 m |
| 2 | 3.9 m | 3.4 m | 3.5 m | 6.0 | 1.0 m |
| 3 | 5.4 m | 4.7 m | 4.8 m | 7.2 | 1.2 m |


The three columns differ on purpose: the line brakes the dart a little, and on the rover it starts higher up. Measured from under the main shaft to the place where it lands
first, on level ground, rail at 34 degrees. No machine has shot yet: these are sums, write your own numbers beside them.

## How hard the winch may pull while the dart is close

A pull on a dart that lies close and low pushes the sled back off its place. So the program lowers the limit by itself, but only when it knows how many springs are
really fitted (`set springs 1`, 2 or 3). It allows at most:


| The dart lies in front of the launcher | three springs | two springs | one spring |
|---|---|---|---|
| not known | 11 N | 7 N | 4 N |
| 0.5 m | 19 N | 13 N | 6 N |
| 1 m | 28 N | 19 N | 9 N |
| 2 m | 41 N | 27 N | 14 N |
| 3 m | 48 N | 32 N | 16 N |
| 4 m | 50 N | 35 N | 17 N |
| 5 m | 50 N | 37 N | 18 N |


Loads, currents and strength of every part, for whoever wants to check the sums: `base/out/d51/physics/RANGE_NOTE.md`.

# 13. Troubleshooting

First move for any problem: send `stop` (or `estop`, the same thing). If anything still moves, pull the fused motor plug (lead #2;
section 2, Stopping). Then read `fault` in telemetry and `why` in `status`. All fault texts and refusals:
`firmware/base/PROTOCOL.md` sections 2 and 6.

## Base

| Symptom | Likely cause | Fix |
|---|---|---|
| No reply from the base on the Jetson | charge-only USB cable; cable in the socket marked UART; wrong serial device | data cable in the socket marked USB. On the Jetson `ls -l /dev/grappstar-base` must show a link to ttyACM0 (section 9.4) |
| Everything refused with `NO_POWER` | battery out, fuse blown, or the divider at pin 2 | meter at B+ and B-, then `vbat` in telemetry |
| Everything refused with `CURRENT_SENSOR` | `amps` shows over 2.5 A while the motor stands: the wire or the resistors at pin 1 | WIRING.md section 4, then `cal current` |
| ESP32 restarts when the motor starts | ground or USB power dip | the GND wire between ESP32 and BTS7960; short USB cable; look for `BROWNOUT` |
| Motor does nothing, no fault or `CURRENT_SENSOR` "motor on but no current" | R_EN / L_EN not wired, a motor wire off, 20 A fuse blown | battery unplugged, check the fuse, the two enable wires, M+ and M- |
| Motor turns one way only | RPWM or LPWM loose | push the jumper back on |
| Motor turns the wrong way (FORWARD winds line) | motor wires swapped | battery unplugged, swap the two wires at M+ and M- |
| 20 A fuse blows | stall into a hard stop, or a short in the motor wires | the launcher counts as loaded: hands off the crank. `firmware/base/BENCH_TEST.md`, "When something binds". Never fit a bigger fuse |
| Motor runs but nothing turns, after a jam | the filament pins broke: they are the fuse of the machine | battery unplugged. Carriage not at the front: it is loaded and nothing but the one-way bearing holds it. Empty it by hand first (section 5, "It is drawn and the motor does not run any more"). Then find the jam, push the pieces out with new plain filament, 1.75 mm. Two new bits, 40 mm long, so that pliers can always pull them out again; the gear has three pairs of holes, use the two pairs nearest the teeth. Never a metal pin |
| `STALL` or `OVERCURRENT` in a draw | something binds, or springs stronger than planned | the launcher is loaded: **hands off the hand crank**, a small turn can let it go. `firmware/base/BENCH_TEST.md`, "When something binds". Do not raise the limit |
| "no spring felt" in a draw | `springs` not set for what is fitted (rubber bands 0, one spring 1), a broken pin, a loose wire at pin 1; or a motor that is new to the board (its speed is not known yet) | look, `set springs 1` (your number), `clear`, `cock`. All in order? `clear` and `cock` again, up to three times |
| "line stays loose: cal free, or line caught" | the base winds and winds but the loose line does not get less: friction it has not been taught, or a loop caught somewhere | battery unplugged, look at the line from the drum to the dart. Free? CALIBRATION.md section 3b, `clear`, `cock` |
| "spring felt, SW_HOME still closed (or cal free)" | the motor works hard but the right lever says the carriage has not moved: friction it has not been taught, or that contact is stuck closed | look at the carriage. It has moved: bend the lever free. It has not: CALIBRATION.md section 3b |
| After `fire` no shot is seen: "no release seen", "fire cycle took too long", or "wiper over 5.0 A" | the shot went and the front lever did not tell it; or it is still drawn; or **the sled hangs on the tight line**, about 20 cm back, because the winch's collar is jammed | **No `clear`, no `cock`: after them the program can say READY while the sled hangs there.** Everybody back, nobody in front, yellow plug out. Look from 2 m, from behind. Is the line between drum and rail hard like a guitar string? Then no button, no filament, no crank: one adult, glasses on, behind the board, cuts the line between drum and rail from behind with side cutters. **It shoots at that moment.** Line soft and the dart still in: it is drawn, `clear`, `cock`, `cal seated`, `arm`, `fire`. Sled at the front: `cal rest`, `clear`. The console asks what you saw before it lets you go on |
| `ANGLE_SENSOR` | the lever on the gear stand does not follow the bumps of the main gear | battery unplugged, USB in: press the lever, `I` must come and go with it, else bend or clean the contact. It does: battery in, `clear`, and step A5 of `firmware/base/BENCH_TEST.md` part 2: `I` must come and go while the winch turns |
| `SWITCH_DISAGREE` | `SW_HOME` (right lever) does not agree with the count | look at the carriage. Really at the front: `cal rest`, `clear`. Drawn: repair the contact, `clear` |
| `cock` refused `NOT_SEATED` | the dart does not press the left lever | push the dart right home, look for `S` in `sw`. Only with rubber bands instead of springs may the launcher stay empty: `set springs 0` and `set require_seated false` |
| `cock` or `arm` refused `SPRINGS_NEED_DART` | no dart in the launcher, `require_seated` switched off, but springs are set. An empty shot would break the bumpers at the front | dart or dummy in, tied to the line. Rubber bands: `set springs 0` |
| `arm` refused `NOT_SEATED` | the base did not see the dart at the start of this draw (a restart, or the dart was taken out), or the left lever is stuck closed | look from 2 m away: dart in and tied on? `cal seated`, `arm`. Bend a stuck lever free after the shot |
| `arm` refused `NOT_READY` | the draw was stopped half way | send `cock` again, it carries on |
| `LIMIT` with "carriage pushed off its stop" in a tow | the dart is close: the line turns over the front of the launcher and pushes the carriage back | tow with a lower `max_n`, or drive the rover closer first |
| The shot comes only after half a minute | after a power cut or with one spring the base looks for the release step by step | normal |
| The drum does not wind | the collar does not screw in | launcher empty, battery out, the two bits of filament out of the small gear, hand crank clockwise: the collar must walk into the drum's teeth within a fifth to a quarter of a turn of the crank. If not: the rubbing finger on the collar has no grip, or the coarse thread is stiff |
| Loose loops at the drum after a shot | the drum's rubbing finger has no grip | set it again; the line should pull off the free drum with about the weight of 50 g |
| The launcher is drawn and must be emptied | there is no way back, only a shot | line tied on, area clear: `cock`, look at the dart from 2 m away, `cal seated`, red safety bar out if it was in, `arm`, `fire`. If it cannot fire: the steps in section 5, "It is drawn and the motor does not run any more". Never let the carriage go by hand |

## Rover and video

| Symptom | Likely cause | Fix |
|---|---|---|
| Jetson turns off under load | Battery low, or voltage dip | Charge the LiPo; check the barrel plug is tight; check `vbat` |
| No dart video | VTX and RC832 on different channels; RC832 not powered | Set the RC832 to the VTX channel (scan button); check its LED and the RCA lead |
| Dart video is snow | Range, antenna off, bad channel | Antenna on both ends; try another channel |
| Kiyo X shows nothing or errors | JPEG library mismatch on JetPack | The software forces YUYV or MJPEG (jetson/README.md); unplug and replug |

## Dart

| Symptom | Likely cause | Fix |
|---|---|---|
| Serial Monitor blank | Wrong port, monitor not at 115200, or the board needs a reset | Check Tools > Port, 115200 baud, press the XIAO reset button once (the sketch will not even compile with USB CDC On Boot disabled) |
| No KEDGE WiFi | XIAO not powered or crashed | Loop plug in? 5 V at the XIAO? Press reset |
| Warning `tail_up` after the anchor | the drills are not all the way in, so the tail still stands up | release, choose softer ground, anchor again; no pull on the line |
| A motor turns the wrong way | Leads reversed | Loop plug out, swap that motor's two wires at its driver (section 6: "Drill direction check", and the table of keys in the dart bench tests); if just one drill is wrong, swap only that drill's two wires |
| Current trip during anchoring | Stall on a stone, or the trip set too low | Measure the stall currents again (firmware/dart/BENCH_TEST.md) and set them in `kedge_logic.h` |
| A pod hangs a little low although it is folded | its printed coupler slipped on the motor shaft in a hard landing | hold `!` until the pods stop; still low: print `coupler_L` / `coupler_R` again (they are in `round11_black_1_leg_and_small_pieces_PPA-CF`). It can still anchor like that |
| INA219 or BNO085 not found | I2C wiring | `z` key scans; SDA and SCL must not be swapped |

# 14. Measure list


*From `docs/build/MEASURE_LIST.md`:*

## What to measure or read

Everything that is still a guess and that only you can measure, in the order in which you meet it. The page `base/spec/ASSUMPTIONS.md` says what was guessed
instead and what happens if a guess is wrong. Write the numbers into `MEASURE_RESULTS.pdf` or just send them.

Photo rule: for a caliper reading, take a photo with the caliper on the part and the number visible.

### A. Wiper motor

| Item | How | Used for |
|---|---|---|
| A1 Photos of the open gearbox with the measuring card, three depths | `base/stages/0_measuring_card` | the printed cover and the disc on the white wheel |
| A2 Strength when it is held still | `base/stages/2_motor`, test 2: kilograms on the kitchen scale, three times | two or three springs, size of the small gear |
| A3 Turns in 30 seconds, both ways | `base/stages/2_motor`, test 1 | how long a draw takes |
| A4 Does it hold with the battery off | `base/stages/2_motor`, test 3: how far the end of the arm moves by hand | the whole base relies on it |
| A5 Current while it runs free | `firmware/base/CALIBRATION.md` section 2, note the meter's number too | the program's limits |

### B. Launch springs

| Item | How | Used for |
|---|---|---|
| B1 How many you have | count | how far it can shoot |
| B2 Strength | safety glasses on. Length from hook to hook without a load, then with 1, 2 and 3 kg of water bottles hung on ONE spring. Not more than 3.5 kg. Each spring once | speed and distance |
| B3 Thickness of the wire and of the spring | caliper | the pins the springs sit on |

### C. Is it in the box (nothing has to be bought)

| Item | What it is | Used for |
|---|---|---|
| C1 M3 x 8 screws | count them: 57 for the base (60 if the old screws of the wiper motor's cover are gone), 5 for the dart, 11 to fix the launcher on the rover (73 in all) | everything |
| C2 Two one-way bearings CSK20PP | steel rings, 47 mm outside, 20 mm hole | base, stages 1 and 4 |
| C3 M3 brass inserts | count them: 19 for the base, 7 again in its strong parts, 7 for the dart, 5 again in its strong frame (1 for the base's small fit test, 6 for the dart's, if you print them). Pull them out of the plain parts if they run short. How wide and how long is one? | everything |
| C7 Resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k; a 1 uF capacitor | small parts with coloured rings, meter each on ohms | base electronics |
| C8 Fuse holder for a wire, with a 1 A fuse | | video receiver on the rover |
| C9 Round power plug 5.5 x 2.5 mm with two wires | the same size as the plug of the Jetson's own supply | Jetson on the battery |
| C10 Yellow video cable | | video receiver to the USB stick |
| C11 USB cable that carries data for each board | the Mac shows a port when it is plugged in | flashing |

### D. Labels to read

| Item | Where | Why |
|---|---|---|
| D1 Voltage the video receiver (RC832) accepts | sticker on the receiver | it gets 9.9 to 12.6 V from the battery |
| D2 Voltage the Jetson accepts | sticker on its own supply, and the page of the maker | the same |
| D3 Voltage the dart's video transmitter accepts | its data sheet or shop page | it gets 5 V |
| D4 Marking on the INA219 board (dart) | the biggest resistor must say R100 | the program counts with it |
| D5 Resistor on the motor driver board (BTS7960) | meter, battery out: `docs/build/ELECTRONICS_BUILD.md` step B4 | current scale |

### E. Rover

| Item | How | Used for |
|---|---|---|
| E1 Free flat place | tape measure: 24 cm long, 28 cm wide, 8 cm more behind it, nothing high in the 18 cm in front | the base's deck |
| E2 Height of that place over the ground | tape measure | distance of the shot, where the camera looks |
| E3 Weight of the rover | bathroom scale | does the pull move it |

### G. On the bench and in the garden

| Item | How | Used for |
|---|---|---|
| G1 Current scale of the base | `firmware/base/CALIBRATION.md` section 2 | everything that is worked out from the current |
| G2 Battery voltage on the screen against the meter | `firmware/base/BENCH_TEST.md` part 1, step 3 | the program's battery limits |
| G3 Friction and cam of the assembled base | `firmware/base/CALIBRATION.md` section 3b | the count of the draw |
| G4 Highest current and time of a draw, with one, two and three springs | `firmware/base/BENCH_TEST.md` part 2, C | the limit of the draw |
| G5 Loose line at the shot and after the landing | look, and a tape measure | the gentle wind-in while the dart drills |
| G6 Distance of the shots, for each number of springs | tape measure, three shots each | the shot table of the Jetson |
| G9 Pull on the line | luggage scale and a bungee cord or strong rubber bands: `firmware/base/CALIBRATION.md` section 4 | the tow limit. Without it the Jetson refuses to tow |
| G10 The dart's motors: currents and times | `firmware/dart/BENCH_TEST.md` steps 3 to 5, 7 and 9 | the program of the dart |
| G11 Do the pods hold when they are pushed | `firmware/dart/BENCH_TEST.md` step 3b | landings |
| G12 How hard the dart holds in your soil | `kedge/DART_PULLTEST.md` test 2 | the tow limit: 80 % of the lowest pull that moved it |
| G13 Delay of the dart's video | `jetson/README.md` section 12, step 1 | landing spot from the video |

### When you have numbers

Send them, or ask a Claude Code session in the repository to enter them. By hand:

1. Motor photos and springs: `base/spec/params.py`, then `bash base/run_all.sh d51`, then `python3 firmware/base/tools/gen_params.py`, and flash the base again.
2. The base's own calibration (G1 to G4, G9) stays in the board. Nothing to enter.
3. The dart's numbers (G10): `struct Tuning` in `firmware/dart/kedge_dart/kedge_logic.h`, BENCH_TEST.md step 10.
4. The Jetson's numbers (G6, G13): `jetson/README.md` sections 6 and 12.


## Numbers still assumed in params.py right now


params.py version: `1.5.0`.

| params.py name | State | Who fixes it |
|---|---|---|
| WIPER | assumed, not measured yet | MEASURE_LIST |
| SPRING | assumed, not measured yet | MEASURE_LIST |
| MOTOR | assumed, not measured yet | MEASURE_LIST |
| MOTOR_GUESS | assumed, not measured yet | MEASURE_LIST |


# 15. Sources

This guide is built by `docs/build/make_guide.py` from the files below. A "NOT YET" row is a section that still
shows a placeholder; re-run the script after it lands.


| Source | Written by | In the repo |
|---|---|---|
| `base/spec/BASE_SPEC.md` | coordinator | yes |
| `base/spec/D51.md` | coordinator (how the base works) | yes |
| `base/spec/ASSUMPTIONS.md` | cad (what the base assumes) | yes |
| `base/stages/plates.json` | cad (test stages of the base, base/tools/stages.py) | yes |
| `base/out/d51/BOM.md` | cad (parts list of the base) | yes |
| `base/out/d51/physics/d51_physics.json` | physics (D51) | yes |
| `kedge/pack_v38/KEDGE_round10_run_sheet.pdf` | dart v37 pack | yes |
| `firmware/base/WIRING.md` | fw-base | yes |
| `firmware/base/README.md` | fw-base | yes |
| `firmware/base/CALIBRATION.md` | fw-base | yes |
| `firmware/base/BENCH_TEST.md` | fw-base | yes |
| `firmware/base/PROTOCOL.md` | fw-base | yes |
| `firmware/dart/WIRING.md` | fw-dart | yes |
| `firmware/dart/README.md` | fw-dart | yes |
| `firmware/dart/API.md` | fw-dart | yes |
| `firmware/dart/BENCH_TEST.md` | fw-dart | yes |
| `jetson/README.md` | jetson | yes |


Print separately: the sheets of the base's stages (`base/stages`, one PDF in each folder, the same text as section 5), the dart's run sheet
(`kedge/pack_v38/KEDGE_round10_run_sheet.pdf`) and the electronics guide `docs/build/ELECTRONICS_BUILD.pdf`.

Printable one-pagers next to this guide: `docs/build/START_HERE.md`, `Wiring_Cheat_Sheet_Base.pdf`,
`Wiring_Cheat_Sheet_Dart.pdf`, `Commands_Cheat_Sheet.pdf`, `MEASURE_RESULTS.pdf` (fill-in).

Other documents in the repo: `kedge/V37_PROGRESS.md` (dart design, loads and checks),
`base/spec/D51.md`, `base/spec/BASE_SPEC.md` and `base/spec/DECISIONS.md` (base design and the decisions behind it), `firmware/base/PROTOCOL.md` (base serial protocol), `firmware/dart/API.md`
(dart HTTP API), `jetson/INTERFACES.md` (Jetson software).

# 16. Glossary

| Word | Meaning here |
|---|---|
| 3S, 2S | Battery cells in series: 3S LiPo = 3 cells, 9.9 to 12.6 V in use; 2S 18350 = the dart's 2 cells, 7.4 to 8.4 V before use (under 7.4 V: charge first; all numbers in the electronics guide, section 4.1) |
| AF | Across flats: the spanner size of a nut or hex (M3 nut 5.5 AF) |
| AWG | Wire size: smaller number = thicker wire. 14 AWG for the wiper, 22 to 28 AWG for signals |
| Backlash | The small free play between two gears in mesh |
| Backstop | The one-way bearing in the big gear: that gear can only turn forward, so a drawn sled stays drawn while the drum winds |
| BASE_SPEC, params.py | The base design description and the file with every shared number (`base/spec/`) |
| BTS7960 | The big motor driver board that runs the wiper motor in both directions |
| Cock | Draw the launch springs. A drawn launcher cannot be let down again, only shot |
| Collar | The winch's coupling: a ring on a coarse screw. A soft finger rubs on it, so motor backward walks it into the drum's teeth, forward walks it out |
| CSK20PP, one-way bearing | A steel ring that turns freely one way and grips the other way |
| Deadman | A move that stops by itself unless the same command is sent again in time (the `jog` command) |
| Decision D51, D53 ... | Numbered design decisions in `base/spec/DECISIONS.md`; the higher number wins |
| Drum | Winds the rope, behind the rail; free (only lightly braked) when the collar is out |
| estop | Emergency stop command: motor off |
| Fuse filament | Two bits of plain 1.75 mm PLA filament, 40 mm long, through the small gear on the motor: they break before a gear or shaft does |
| Fuse | Thin link that melts and cuts the power if the current is far too high |
| Heat-set insert | Brass M3 thread pressed into a printed hole with a hot soldering iron |
| Hole compensation | Bambu Studio setting that makes printed holes slightly bigger or smaller |
| IS | The BTS7960's current-sense output, read by the ESP32 to know the wiper current |
| Jam nut | A second nut tightened against the first so a screw cannot turn |
| JSON line | One command or reply as text in curly brackets, for example `{"cmd":"ping"}` |
| Module (m1.5, m2) | Gear tooth size: pitch diameter = module x number of teeth |
| N20 | Small 12 mm motor with gearbox (the dart's four motors) |
| Play (lost motion) | The 36 degrees the main shaft turns before the launcher moves: in that time the winch lets go of the drum |
| Pods, righting leg | The dart's two arms with the drills; the leg that turns it upright |
| PPA-CF | Strong carbon-filled nylon filament, for loaded gears and keyed shafts |
| Printed contact | A switch made of a green printed lever and two M3 screw heads that touch |
| pty | A pretend serial port on the Jetson, used by the fake base for tests |
| Pull-down / pull-up | A resistor that holds a pin low (or high) when nothing else drives it |
| Self-cutting | An M3 screw that cuts its own thread into a 2.6 mm hole in plastic |
| Sled, yoke | The strip with teeth that the springs pull along the rail, and the wide fork on it that pushes the dart |
| SW_INDEX | The contact lever at the main gear's six bumps: the program counts them to know the angle |
| Take-up | The short backward run after each of the 24 steps of a draw: winds in the slack, so the rope never hangs in loops |
| Telemetry | The status line the base sends 10 times a second (`tel`) |
| Tether, line, rope | The braided Dyneema line between base and dart |
| VTX | The dart's video transmitter (5.8 GHz). Never power it without its antenna |
| White wheel | The nylon gear in the open wiper motor. It is the only thing of the motor that turns now |
| XT60 | The yellow battery plug used on the LiPo and its leads |
