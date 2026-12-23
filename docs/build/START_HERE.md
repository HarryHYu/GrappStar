# Start here

State of 23 December 2026. The dart is finished and ready for its test prints. The base is split into six small stages (0 to 5), each with its own
files and its own sheet with pictures. Nothing has to be bought. What every print file looks like: `KEDGE_v37_what_is_in_each_file.pdf` for the dart, `base/stages/WHAT_IS_IN_EACH_FILE.pdf` for the launcher.

## 1. Print these now, in this order

Everything at 0.2 mm layers and 100 % infill. While one prints, do something from section 2.

| | File | Material | Time | What it is for |
|---|---|---|---|---|
| 1 | `1_dart_fit_test_PLA.3mf` | PLA, tree supports, build plate only | 3 h 30 | the dart's fit test: which gaps your printer needs, and whether the motors fit |
| 2 | `measuring_card.3mf` (launcher base, stage 0) | PLA, light colour | 1 h | you lay the open wiper motor in it and take photos, that measures it |
| 3 | `2_dart_drills_PLA.3mf` | PLA, tree supports, 5 mm brim | 1 h 20 | the two drills, for the garden test: does the tip bite? |
| 4 | `1a_fit_test_PLA.3mf` (base, stage 1) | PLA | 4 h 15 | the base's fit test |
| 5 | `1_dart_fit_test_soft_pieces_TPU.3mf` | TPU | 15 min | the soft half of the dart's fit test |
| 6 | `2a_shaft_and_arm.3mf`, `2b_motor_plate.3mf` (base, stage 2) | PLA | 4 h 10, 5 h | the motor test. **Only after the base's fit test (row 4) is good:** they use its gaps. They do not wait for the photos |

Then the dart itself in PLA, two files: `3_dart_test_build_PLA` (9 h 45: every hard part and the small tools, all on one plate) and `3_dart_soft_parts_TPU` (40 min, rubbery). How it goes together, step by step in pictures: `KEDGE_v37_build_in_pictures.pdf`. **If "two notches" was fine in every row of the dart's
fit test, print them straight away.** If not, send your answers first: the files are then made again to fit your printer.

**Printed the dart's fit test before 23 December?** Then print `1_dart_fit_test_socket_piece_only_PLA.3mf` too (one tiny block, a few minutes): the holes for the white plug sockets were too small in the first version. Drills printed before that day are fine too: mark the left one (the thread that goes the unusual way) with a pen, the new ones carry one dimple for left and two for right.

**New on 23 December:** no strong part of the dart depends on a tight fit any more (only the soft nose clicks on, so you can pull it off by hand). The two soft plugs are gone: each hinge cap now has a long finger that keeps the leg's small shaft in, held by the cap's one screw. The battery clamps and the nose bite deeper. Print files from before that day are out of date (the drills are not).

**Settings for the big dart plate.** Tree supports, *on build plate only*, and an 8 mm brim on six parts: the frame, both covers, the leg and the two drills (orange in the picture of the file).
In Bambu Studio: click these six parts with Ctrl (Mac: Cmd) held, then Others, Brim type "Outer brim only", width 8. Do not press "arrange": everything is already in its place.

**Taking the supports off.** Pull sideways, in small pieces, never lever against a thin wall. The frame has supports inside too: along the whole long bay under the two long lips, in the front
well and in the motor's pocket. Scrape the undersides of the two lips smooth with a small flat screwdriver, until a tray slides under them by hand. On the drill arms clean the underside of the
tube and the groove round it (the paperclip runs there). Trim the brim of both covers flush with a sharp knife.

## 2. Do these, in this order

1. **Dart fit test**, sheet `KEDGE_v37_fit_test_sheet.pdf`. Start with letter L: does the right-angle motor (its two metal tabs cut and folded first) drop into the blue tower and hang on its shaft? Fill in the table on its last page.
2. **Wiper motor photos**, sheet `0_measuring_card.pdf`. Two parts of the motor drive (2c, 2d) wait for them.
3. **Springs**, safety glasses on: count them. Measure one from hook to hook, then hang 1, 2 and 3 kg of water bottles on it and measure each time.
4. **Garden test**: one drill motor with its printed drill in your hand, as in `kedge/DART_PULLTEST.md` test 1a (the nut and the insert that hold the drill
   on: run sheet step 4.14, with tools 1 to 3 from the fit test plate).
5. **Base fit test**, sheet `1_fit_test.pdf`.
6. **Count your M3 x 8 screws.** The base needs 57 (3 more if the old screws of the wiper motor's cover are gone), the dart 5. Inserts: 26 for the base (19 if you pull 7 out
   of the PLA test parts again), 7 for the dart, 6 for its fit test: that fits your 40. **Hold one insert to a ruler:** how wide, how long?
7. If there is time, flash both small boards on the USB cable, no battery: `firmware/dart/README.md` and `firmware/base/README.md`, parts A to C.
   The dart's board got very hot on USB last time: if it gets too hot to touch within a minute with nothing connected, unplug it and use the spare.

**Send back:** the two filled-in tables, the motor photos, the spring lengths, a video of the garden test, the number of screws.

## 3. Not yet

- No PPA-CF for the big parts before the fit tests are worked in. (`1b_fit_test_PPACF` is the first thing to print in it.)
- 2c, 2d and 2e wait for the photos. Stages 3, 4 and 5 come after stage 2.
- No launch springs on anything before stage 4 says so. Nothing is ever fired without the line tied on.
- Battery unplugged before you touch, add or move a wire. On the dart: the plug in the tail out, and never in together with the USB cable.

## 4. What changed that you should know

- **The dart you printed in PLA could not have held its two right-angle motors.** They were drawn turned by a quarter turn, with the shaft 2 mm off. I found
  it by measuring your photos again, and the makers' drawings of this motor say the same. The new frame is built round their true shape, and letter L of the fit test proves it before the long print.
- The drills are held on by a bent paperclip, the rope runs round a printed post in the frame, the nose clicks on, there is no glue. Five screws in the whole dart.
- The launcher's giant gear wheel is gone. Three small gears, held on both sides, carry the turn from the motor to the winch. They turn on three plain posts, so these need vaseline. If you kept older launcher files, throw them away.
- The order of building the dart is new: you switch it on and test the motors while everything is still open. The lid, the covers and the tail go on after that.
- The drills cannot be pushed into the ground by the dart itself, it is too light. A gentle pull on the rope (200 to 300 g) makes the tips dig in, so the
  base winds in slowly while the dart drills.
- The base uses only the white wheel of your wiper motor: a printed cover replaces the steel one, a disc sits on the wheel. One motor does it all: one way
  it draws and fires the springs, the other way it winds the rope.

## 5. The guesses that matter most

I guessed these because nobody has measured them. If one is wrong, only the parts named here are made again.

| Guess | What I used | If it is wrong | How you find out |
|---|---|---|---|
| Shape of the right-angle motors | read from your photos, the makers' drawings agree | the dart's frame and holder | fit test, letter L |
| Size of the wiper motor's gearbox and white wheel | 71.4 mm across, wheel 7 mm deep | parts 2c, 2d, 2e | the photos |
| Strength of the wiper motor | 6 N m | below 3.5: two springs instead of three | stage 2 |
| Number and strength of the springs | 2 or 3, 12.5 N per 10 cm | distance only: about 2, 4.4 or 6 m with 1, 2 or 3 springs | section 2, step 3 |
| The drill tip bites in your soil at 150 g | worked out by hand | only the two drills | garden test |
| Size of the dart's small battery board | 40.8 x 8 x 2.1 mm, from the shop's page | its pocket in the frame | hold a ruler to it |
| Size of the brass inserts | 4 mm wide, 5 mm long | all insert holes (one number each) | hold one to a ruler |
| Where the thread stops on the drill motors | within 2.5 mm of the box | the nut's place | run sheet step 4.14 |
| Plus and minus on the small 5 V board | drawn the usual way | nothing to print: follow the labels on the board | read them |
| Free place on the rover | 24 x 28 cm, flat | the base's bottom plate | tape measure |

All the base's guesses: `base/spec/ASSUMPTIONS.md`. All the dart's: the end of `kedge/V37_PROGRESS.md`.

## 6. Where everything is

| What | Where |
|---|---|
| Dart: print files, fit test sheet, building steps in pictures, run sheet (the same steps with all the details) | `kedge/pack_v37` |
| Base: print files and sheets, one folder for each stage; a picture of every file: `WHAT_IS_IN_EACH_FILE.pdf` | `base/stages` |
| Wiring, with every wire's length and a picture of the pads | `docs/build/ELECTRONICS_BUILD.pdf` |
| Dart in 3D: turn it, take it apart, cut it open | https://claude.ai/artifact/Sqt8tF67veTYfxQjUFTZ5f |
| The whole mission as a film: load, fire, land, dig in, pull, come home | https://claude.ai/artifact/1ViGrPqAX8p8bqLS6EPbs1 |
| How the launcher works, seven small moving models | https://claude.ai/artifact/4FS4cuki8LGmEv3vkZhPgt |
| Garden and pull tests of the dart | `kedge/DART_PULLTEST.md` |
| First power, bench tests | `firmware/dart/BENCH_TEST.md`, `firmware/base/BENCH_TEST.md` |
