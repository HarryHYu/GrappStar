# Start here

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

## 1. Print these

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

## 2. Do these, in this order (the days stand in your plan after the drill test)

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

## 3. Not yet

- No strong plastic (PPA-CF) for the big parts before the plain ones fit. The first black print is one small piece of 44 minutes, after drying the roll for 12 hours: [the page about the black plastic](../next_version/faster_print/BLACK_PLASTIC.pdf). The strong black dart waits for your three photos and for round 11.
- The file "after motor photos" waits for the photos.
- No springs before the launcher has passed its tests without them, and before the answer to the letter. Nothing is ever fired without the line tied on, except the dummy in BOOK_3.
- An adult is there for the ten minute brake test and for every shot. The two test day cards (by hand, with the motor), the emergency card and the risk form in [`docs/safety`](../safety) are one page each: print them.
- No pull with the winch on the rover before the tipping test ([`docs/rover/MOUNTING_SHEET.pdf`](../rover/MOUNTING_SHEET.pdf)): the rope would pull high up, and by our sums a light rover falls onto its nose.
- Battery unplugged before you touch, add or move a wire. On the dart: the plug in the tail out, and never in together with the USB cable.
- No battery cell goes into the dart before every tick of steps 1 to 4 is on [`CHECK_BEFORE_POWER.pdf`](../review/attack_wiring/CHECK_BEFORE_POWER.pdf). The plug in the tail must never go into the wide white socket beside it.

## 4. What changed that you should know

- **The dart you printed in PLA could not have held its two right-angle motors.** They were drawn turned by a quarter turn, with the shaft 2 mm off. I found
  it by measuring your photos again, and the makers' drawings of this motor say the same. The new frame is built round their true shape, and the plastic test build shows whether it is right.
- The drills are held on by a bent paperclip, the rope runs round a printed post in the frame, the nose clicks on, there is no glue. Five screws in the whole dart.
- The launcher's giant gear wheel is gone. Three small gears, held on both sides, are to carry the turn from the motor to the winch. They turn on three plain posts, so these need vaseline. If you kept older launcher files, throw them away.
- The order of building the dart is new: you switch it on and test the motors while everything is still open. The lid, the covers and the tail go on after that.
- By our sums the dart is too light to push its drills into the ground. A gentle pull on the rope (200 to 300 g) should help the tips a little, so the
  program winds in slowly while the dart drills. By our newest sums the winch cannot hold so gentle a pull, and whether the drills get in hangs on the first 5 cm of soil. Nothing is tested.
- The base uses only the white wheel of your wiper motor: a printed cover replaces the steel one, a disc sits on the wheel. One motor is to do it all: one way
  it draws and fires the springs, the other way it winds the rope.

## 5. The guesses that matter most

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

## 6. Where everything is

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
