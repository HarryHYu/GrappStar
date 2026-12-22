# Stage 2: the motor

This stage joins your wiper motor to the printed parts through the white wheel, and measures how strong the motor is. No springs and no launcher yet. The printed cover takes the place of the steel cover. Under it a disc sits on the white wheel and turns with it; a loose ring passes the turning on to the shaft, so nothing jams when the wheel does not sit exactly in the middle.

![All the parts in the order they go on. The numbers are used in the steps; the letters below only show where each part lies on its plate.](explode.jpg "128 mm")

## Print

| File | Material | What is on it | Settings | Time, weight |
|---|---|---|---|---|
| 2a_shaft_and_arm.3mf | PLA | A = the drill guide; B = the small gear; C = the loose ring between disc and shaft; D = the shaft with the flat round foot; E = thin ring 0.4 mm; F = thin ring 0.8 mm; G = the test arm | 0.2 mm, 100 % infill, no support | 4 h, 146 g |
| 2b_motor_plate.3mf | PLA | A = the motor plate | 0.2 mm, 100 % infill, no support | 5 h 5 min, 226 g |
| 2c_check_sheet.3mf | PLA | A = the check sheet | 0.2 mm, 100 % infill, no support | 15 min, 5 g |
| 2d_cover_and_disc.3mf | PLA | A = the new cover; B = the drive disc | 0.2 mm, 100 % infill, no support | 3 h 5 min, 116 g |
| 2e_final_set.3mf | PPA-CF | A = the new cover; B = the drive disc; C = the small gear; D = the loose ring between disc and shaft; E = the shaft with the flat round foot | 0.2 mm, 100 % infill, no support | 6 h 50 min, 178 g |

2c, 2d and 2e are still drawn from guesses. Wait with them until the photos of stage 0 have been worked in; 2a and 2b do not depend on the photos and can be printed now.

Print 2a to 2d in PLA first. If everything fits and the test is passed, print 2e (the same parts in PPA-CF) and swap them in. 2e: dry the filament first (70 C for 8 hours, or what the bag says).

| ![](2a_shaft_and_arm.jpg "56 mm") | ![](2b_motor_plate.jpg "56 mm") | ![](2c_check_sheet.jpg "56 mm") |
|---|---|---|
| 2a_shaft_and_arm | 2b_motor_plate | 2c_check_sheet |

| ![](2d_cover_and_disc.jpg "56 mm") | ![](2e_final_set.jpg "56 mm") |
|---|---|
| 2d_cover_and_disc | 2e_final_set |

## You need as well

- 3 screws M3 x 8 (4 more if the disc is screwed on as well) and 3 brass inserts M3.
- The small screws that held the steel cover.
- A few short pieces of PLA filament (1.75 mm), cut 37 mm long.
- A wooden board about 40 x 20 cm (a shelf, a chopping board) and 4 wood screws 3 mm thick; or two screw clamps that hold the foot of the plate on the edge of a table.
- A kitchen scale, some books, the 12 V battery with its fuse, vaseline or the old grease.
- Tools: soldering iron, the key or screwdriver for the M3 screws, a screwdriver for the wood screws, side cutters; perhaps a drill with a 2.5 mm bit.

## Put it together

1. **Check sheet first.** Lay the thin sheet on the open gearbox, the word UP on top, its small notch at the long can. All screw holes must line up and the white wheel must be free inside the big hole. If not, stop and send a photo from straight above.
2. Melt the 3 inserts into the front face of the new cover (1), the face without the big round hollow. Iron at about 220 C for PLA, 280 C for PPA-CF. They sit flush with the face.
3. Grease the teeth of the white wheel and the worm again.
4. Put the drive disc (2) on the white wheel. The pin in the middle of the wheel goes into the middle hole, the second pin of the wheel goes into the slot beside it. The disc must lie flat on the wheel.
5. If the second pin is loose, or if you want to be sure: push the drill guide into one of the four screw holes of the disc and drill 6 mm deep with a 2.5 mm drill (tape round the drill as a mark). Screw in an M3 x 8. Do the other three the same way. Clean out all the chips.
6. Lay the loose ring (3) on the disc: the two blocks of the disc go into its two slots. Then the shaft (4), its two slots over the two blocks of the ring. A little vaseline on all the faces that slide.
7. Slide the new cover over the shaft down onto the gearbox and put the old cover screws back. Turn the shaft by hand while you tighten them: it must stay as easy as before.
8. Pull the shaft up and push it down. It should move between 0.3 and 1.2 mm. More: take the cover off and put a thin ring on the shaft (0.4 or 0.8 mm). None at all: write that down, the cover then has to be a little thicker.
9. Slide the motor plate (5) over the shaft onto the cover, flat side to the cover, foot down with the long can pointing away to the side. 3 screws M3 x 8. (A plate from the older file has 6 holes: it is just as good, use every second one.)
10. Screw the foot of the plate onto the board with the 4 wood screws, about in the middle of the board.

![Cut through the middle: the wheel (white) turns the disc (blue), the ring (yellow) and the shaft (dark).](section.jpg "96 mm")

> **Safety.** This motor does not stop for a finger. While the battery is connected nobody touches the shaft, the arm or the wheel, sleeves and hair tied back. Connect the battery last and take it off before you touch anything. Always through the fuse.

## Test 1: does it turn

1. Nothing on the shaft yet. Hands away. Connect the battery for five seconds.
2. The shaft turns evenly, no clicking, no scraping, and the cover does not get warm. Swap the two wires: it turns the other way.
3. Put a piece of tape on the shaft as a flag and count the turns in 30 seconds.

## Test 2: how strong is it

![The arm is level when it touches the scale.](test.jpg "96 mm")

1. Test 1 showed which way the shaft turns with which wires. Choose the wires so that the arm will turn DOWN onto the scale on the side shown in the picture (the other way it bumps into the thick pin of the plate).
2. Slide the test arm onto the shaft and push THREE pieces of filament through the holes of its round part and the shaft.
3. Touch the battery for a blink, again and again, until the arm points to the scale's side and is about level.
4. Build up books and the kitchen scale on the board until the scale is just under the end of the arm. A few centimetres above or below level make no difference.
5. Set the scale to zero. Hands away. Connect the battery for ONE to TWO seconds, read the scale, disconnect. The motor stops against the scale; more than two seconds makes it hot.
6. Do this three times with a minute between. Write down the highest number each time.

| The scale shows | What it means |
|---|---|
| 2.6 kg or more, or the three pieces of filament snap | Strong enough for three springs with plenty to spare. |
| 1.8 to 2.6 kg | Good for two springs. For three, the small gear has to be changed first (send the number). |
| less than 1.8 kg | Send the number. The small gear gets fewer teeth: slower, but stronger. |

The filament is the fuse of the whole machine: if something jams, it snaps before a gear or the motor breaks. Push the old pieces out with a new one. In normal use there are two pieces, not three.

## Test 3: does it hold

With the battery off, press on the end of the arm by hand. It must not turn, only move a few millimetres. That is the worm in the motor holding. The whole machine relies on this.

## Send back

- The three numbers from the scale, and whether filament snapped.
- Turns in 30 seconds, both directions.
- How far the end of the arm moves by hand with the battery off.
- Which joints were too tight or too loose, and a photo of it all.
