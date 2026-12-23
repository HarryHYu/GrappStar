# Stage 5: all together

Everything comes together. The motor now does what your hand did in stages 3 and 4: turning one way it draws the launcher and lets it go, turning the other way it winds the line. It never does both, because of the one-way bearings and the collar on the coarse screw. First the parts, then every test again from the harmless one to the full one. **Left, right, front and rear** are meant as you see them when you stand behind the launcher and look the way the dart flies.

> **Rules.** Battery unplugged whenever a hand, a wire or a tool is in the machine. The emergency switch is **the yellow plug in the motor's battery wire, outside the box** (not the fuse inside it): know where it is. Safety glasses from the first spring on. Nobody in front. Free zone 15 x 10 m, on a hard floor with three springs 20 m long; only the person at the crank is beside it, behind a board. From the moment the draw begins the launcher counts as loaded, and only a shot empties it. Red safety bar in before a hand comes near a drawn sled, into the window just in front of the yoke; if it does not go in, nobody goes near. With springs on, no shot without the dart or the dummy **tied to the line**; nobody holds the line or stands on it. An adult is with you for every shot.

![Everything in its place, seen from the right.](right.jpg "128 mm")

## Before you start

- Stages 1 to 4 are passed, and the final parts are in the machine: 2e, 3d and 4h, all in PPA-CF.
- The springs are OFF. The sled is at the front. The hand crank is off.

## You need as well

- 21 screws M3 x 8 and 4 brass inserts M3.
- The motor with its printed cover and shaft, the motor plate and the small gear from stage 2.
- Pieces of 1.75 mm filament, two cable ties, wire, vaseline. The computer board, the motor driver, the small hole board with the resistors, the fuse: how they are wired is in docs/build/ELECTRONICS_BUILD.pdf (with pictures) and firmware/base/WIRING.md (the short one).
- Two strong rubber bands, the springs, the dummy dart and the box with the blanket from stage 4. For the pulling test a luggage scale, a tree or a post, and a bungee cord or more rubber bands.
- Tools: soldering iron, multimeter, the key or screwdriver for the M3 screws, side cutters, pliers, a small file, a lighter, sticky tape, a strap for the Jetson, a thick glove, safety glasses for everybody.

## Print

| File | Material | What is on it | Settings | Time, weight |
|---|---|---|---|---|
| 5a_gear_stand.3mf | PLA | A = the gear stand | 0.2 mm, 100 % infill, no support | 6 h 20 min, 284 g |
| 5b_three_gears.3mf | PLA | A = the small bar for the computer board; B = the contact levers (print them in green if you can) (x3); C = the three equal gears (x3); D = the long bar with a big ring at one end | 0.2 mm, 100 % infill, no support | 5 h 30 min, 197 g |
| 5c_main_gear_lid.3mf | PLA | A = the main gear (two rings of teeth); B = the lid of the electronics box | 0.2 mm, 100 % infill, no support | 7 h 10 min, 290 g |
| 5d_box.3mf | PLA | A = the electronics box | 0.2 mm, 100 % infill, no support | 5 h 30 min, 173 g |
| 5e_main_shaft.3mf | PPA-CF | A = the main shaft (six sided) | 0.2 mm, 100 % infill, no support, brim 5 mm | 1 h 35 min, 42 g |

| ![](5a_gear_stand.jpg "33 mm") | ![](5b_three_gears.jpg "33 mm") | ![](5c_main_gear_lid.jpg "33 mm") | ![](5d_box.jpg "33 mm") | ![](5e_main_shaft.jpg "33 mm") |
|---|---|---|---|---|
| 5a_gear_stand | 5b_three_gears | 5c_main_gear_lid | 5d_box | 5e_main_shaft |

All of this stays at 100 % infill: the gear stand, the gears and the shaft carry the motor's full force, and the box, the lid and the levers have such thin walls that less infill would save only 26 g.

## Gear stand and its three gears

![Seen from the right rear, the motor unit not in yet.](stand.jpg "128 mm")

1. 4 inserts into the deck: 2 for the gear stand, 2 for the foot of the motor plate (the four 4 mm holes on the right half; the others are 3.4).
2. Gear stand (1) into its place between the low ridges on the deck, 2 screws. **Do this now, you cannot reach it later:** wind the bare end of a thin wire (about 60 cm long) once round one more screw and turn it right down into the small step on the front tower of the stand. The wire must be caught under the head. This is screw A of the third contact lever.
3. Winch gear from stage 3 onto the six sided end of the winch's shaft, its smooth hub pointing outward, away from the launcher, 1 screw from the side through its hub into the shaft.
4. Plenty of vaseline on the three round posts and in the three gears: dry, they eat nearly half of the motor's force. One gear (2) onto each post, teeth between teeth; the three are the same. Then the long bar (3) over the ends of all three posts and round the hub of the winch gear, and 2 screws into the first and the last post. The bar does not want to go on? Never force it. The rear rail with the winch can stand a millimetre too high or too low: loosen the 2 screws of the stand AND the 4 screws that hold the rear rail to the two side plates (2 on each side), put the bar on, then tighten first the rail, then the stand. (Do this now: with the motor in its place you cannot reach the right-hand ones any more.) Turn one gear by hand: all three turn, and the winch gear with them.
5. Feel every pair of gears: hold one, the other must rattle a tiny bit. No rattle or it runs stiffly: file the teeth lightly where they shine. Do not go on with tight gears.

## The contact levers

![The left lever. The right one is the same part, on the other wall.](lever.jpg "104 mm")

1. Take the bare end of a thin wire (about 60 cm long), wind it once round screw A and turn the screw right down into the step on the wall. The wire must be caught under the head.
2. The same with a second wire and screw B, down through the end of the lever, right down.
3. The LEFT lever goes in from ABOVE, from the side the ear is in the way: flat along the wall, down behind the ear, then its foot onto the square lug. Hold it with screw C. Screws A and B now stand a little less than 1 mm apart. Press the lever: they touch. Let go: they part. Nothing to adjust.
4. The RIGHT lever on the other wall has the same three screws, but it goes on straight from the side. Both sit on the OUTSIDE of the front rail, just in front of its two ears with the soft bumpers. When the sled is at the front it presses the RIGHT lever; a dart lying in the half pipe presses the LEFT one.

## The motor unit

![Pulled apart, seen from the left rear.](unit.jpg "160 mm")

1. The motor is still on its plate from stage 2: pull the three bits of filament out, take the test arm off and unscrew the foot from the board.
2. Small gear onto the shaft, its teeth towards the plate, its smooth hub outward. The two bits of filament do NOT go in yet: the small gear must slip on the shaft for test 1.
3. Vaseline on the thick round stub of the motor plate. Main gear (6) onto it, the big ring of teeth towards the plate. Main shaft (7) into its six sided hole, thin end out.
4. Stand the unit on the deck on the right of the launcher and slide it to the left between the two ridges. The main shaft goes into the cup of the launch sleeve, the teeth go between each other. If it stops, turn the three gears a little. Never push hard. Keep a hand on it until the 2 screws through the foot are in: alone it falls over. The main gear and the first of the three must rattle a tiny bit too; if not, loosen, push the motor unit forward, tighten.
5. Third lever (5), before the small computer (the Jetson) goes in: its screw A is in the gear stand already. Put its second wire and screw B in now. Then in from the front, low, 2 cm further back than its place, then up under the main gear and forward onto its lug, screw C from the motor's side. It stands slanted, its point against the main gear from below.

## Test 1: by hand, no battery, no springs

![From the left rear: the crank with its extension goes on the six sided end.](left.jpg "112 mm")

1. Crank with the extension on. Counter-clockwise, seen from the left: the sled goes back as in stage 4, but now all gears turn along, and the drum stands still and free. Nothing may scrape. The third lever clicks 6 times in one turn of the main gear.
2. Turn on until the sled comes free, push it to the front.
3. Clockwise: after a fifth to a quarter of a turn (first the play of the crank, then the collar) the drum begins to turn, and the big gear under the rail stands still.
4. Wind the line onto the drum this way, 9 m (not more: it would climb over the rim), held lightly tight with a glove, the turns side by side. Stick its end to the drum with a bit of tape. (Test 2 needs 2 m of it for a moment; then tape it back.)
5. Turn counter-clockwise by about a fifth of a turn: the drum is free again.

## The two bits of filament

The small gear and the motor's shaft have three pairs of small holes. Turn the gear until you can look through all of them. Use the two pairs nearest the teeth: a 40 mm piece of 1.75 filament straight through each, one end melted to a head, the other end left as it is, then one turn of tape round the hub over their ends, so that they cannot shake out. Do NOT cut them shorter: about 4 mm must stand out, so that you can get them out if the motor ever dies while the launcher is drawn. They are the fuse of the whole machine: if anything jams, they break first. **Always plain PLA filament, never a screw or a nail.** With three springs a draw takes up to 70 percent of what they hold, so then put two new ones in every 10 shots. Now the crank only moves by about a tenth of a turn: the motor holds everything. Crank and extension off: they stay off when the motor runs.

## Electronics

![The box from above, lid off, no wires drawn.](box.jpg "112 mm")

1. Fill the box on the table. Computer board into its place, plugs to the outside, the small bar (8) over its end: one end in the slot, 1 screw at the other. The computer board does not go straight down: hold it about 6 mm away from the wall with the opening, lower it, slide its plugs into the opening, then press it down. Motor driver on its two pins, 2 screws in the other two corners. Small hole board down into its two grooves. Fuse with a cable tie.
2. Box onto the deck from the LEFT, about 1 cm behind its place (the winch hangs in the way from behind). Then push it forward: its two tongues go under the two bridges. 1 screw through the tab on its left.
3. Wires as in docs/build/ELECTRONICS_BUILD.pdf, chapter 5, with its meter checks. The contacts: right lever to pin 21, left lever to pin 41, lever for the bumps to pin 40; the second wire of each to GND.
4. Lid in from the left in its two grooves, 1 screw.
5. The Jetson into its rim on the front of the deck, a strap through the two slots. It is not needed for the tests below.

## Tests 2 to 6: with the motor

The commands and what the screen must show are in firmware/base/BENCH_TEST.md. Do them in this order. Go on only when a test is good.

| Test | BENCH_TEST.md | Good when |
|---|---|---|
| 0  Was the motor tested on the table with its electronics? | part 1, and CALIBRATION.md, 1 and 2 | both done. **Not done: no spring goes on.** Before that the current limit could act anywhere between 3 and 13 A |
| 2  Contacts, direction, friction | part 2, A (its step 2 was test 1), then CALIBRATION.md, 3b | every lever shows on the screen when you press it. FORWARD: the top of the main gear moves to the front of the launcher. BACKWARD: the drum winds. If not: battery out, swap the two motor wires |
| 3  Draw and shot with two rubber bands on the spring pins, no line, nothing in the half pipe | part 2, B | 5 times drawn and let go, stop works, pulling the yellow plug stops everything and nothing moves by itself |
| 4  One spring, dummy on the line | part 2, C | flies 1.6 m (1.1 to 2.3), highest current about 3 A, 5 shots |
| 5  Two springs (the normal case), three only for 5 to 10 counted shots | part 2, C | 3.4 m (2.6 to 4.6) with about 4 A; 4.7 m (3.7 to 6.2) with about 5 A; 5 shots each |
| 6  Pulling | CALIBRATION.md, 4 | the scale shows what the screen says; the frame of the winch does not bend |

**Does it stand still?** Now it weighs about 6 kg: with one or two springs it stands by itself. With three springs the rear end hops about 2 cm just after the dart has gone. That does no harm; screwed to a board it stays down.

**Before test 3: a string on the yellow plug.** Tie the half of the yellow plug that comes from the battery to the deck, and a string of 3 m or more to the other half; leave that wire a little loose. Test it with the springs off: motor running, one pull at the string, the motor stops. (If the motor driver itself breaks, it can start the motor and shoot, and the program cannot stop that.) From now on: after every shot and before anybody walks up, pull the string first.

**Nothing flies after `fire`? Nobody moves for 2 minutes.** It can still come. Then stop, pull the string, and look from behind, from 3 m: **the line between drum and yoke is tight like a string? Nobody goes near, see "It is drawn and the motor does not run any more", step 1.** The same when it flew but the screen does not say so: no new command before you have looked.

**Before test 4:** same place, same free space (15 m long, 10 m wide) and same box with the blanket as in stage 4. Take the tape off the line, lead its end forward through the hole in the yoke and tie it to the dummy: through the hole in the flat end, a thick knot in the window; pull hard at it once. Before every shot the line must lie straight from the drum to the dummy, no loops. (The line keeps the dart straight in the air, so the real dart never flies without it.)

**A look before every shot:** the spring pins, flat plate tight and every screw in. The LEFT contact lever stands free as long as the half pipe is empty (stuck closed, the base believes a dart is there and shoots empty). **The drum must run free. Test it before the first draw of a day and after every pull:** sled at the front, dart in, then `{"id":4,"cmd":"jog","dir":1,"ms":800}` once. Not longer and not twice, or the gear takes the sled. STOP, yellow plug out. Now pull 10 cm of line off the drum by hand: it must run off easily. It does not: **no shot.** Grease the coarse screw and the ring at its end. **And before you wind in:** no loop of line hangs over the rim of the drum. If one does, yellow plug out, lay it back by hand.

Stop and send a photo when: the two bits of filament break (they should not, but see the 10 shots above), the current goes over 7 A, the motor gets too hot to touch, a gear jumps a tooth, or anything turns white or cracks. When the dummy flies well every time, use the real dart, first with one spring.

## It is drawn and the motor does not run any more

It happens: empty battery, broken wire, a fault. The sled stays where it is, the one-way bearing holds it.

1. **Look first, touch nothing.** Glasses on, two people, nobody in front, yellow plug out. **Is the line between the drum and the yoke stretched tight like a string? Then the sled hangs on it. Nobody touches the filament, the gears, the crank or the line.** Everybody out, keep the place closed, ask for help in the chat.
2. Red bar in from the left, into the window just in front of the yoke. No window is free there: no hand goes near. Everybody out, ask for help in the chat.
3. Try to find the fault. If the motor runs again: bar out, everybody away, shoot as usual.
4. If not: **cut the line.** The bar is in. From behind, touch the line between drum and rail with one finger. It gives way easily: cut it there with side cutters. (Else the winch turns along with the shot and can throw the crank round while your hand is on it.) It does not give way: stop, go back to step 1.
5. Take the tape off and the two bits of filament out of the small gear: push the plain end in with the pliers, the head comes out on the other side, grip it there and pull. No room on that side: cut the head off and pull the plain end. It may click once.
6. Extension and crank onto the six sided end on the left. Something must lie in the half pipe: dart or dummy. **It now flies without a line:** the whole free zone is empty, 20 m long.
7. Everybody behind the launcher. Bar out. (The yoke leans on the bar? Push the crank first until it comes off, keep pushing, then the bar out.) Handle to the front, push it down to its lowest point, bring it up at the front, push again, as in stage 4: it shoots. Then a new line, before the motor shoots again.

## Taking apart

Everything comes apart in the reverse order of the steps. These five wear out first, and you can change each of them without taking the rest apart. **Before you start: sled at the front, nothing drawn, battery unplugged.** Glasses on when a spring comes off.

| Part | How |
|---|---|
| A spring | 1 screw from above at each end, pull both pins out to the side. |
| A soft bumper | Springs off. Push the sled back by a hand's width. 1 screw from outside, pull the bumper to the rear and off. |
| A contact lever | Left: screw C out, then up and out. Right: first the springs on that side off, screw C out, off to the side. Third: first the Jetson out, screw C out, then the way it came. |
| The two bits of filament | Tape off, push the plain end in, pull at the head. The new ones do not go in? Something is in front of the hole: springs off, let the motor turn for a moment, unplug it, try again. |
| The line | Its knot sits inside the drum. Springs off. Take out the screw in the hub of the winch gear, then the screw of the round bearing plate, and that plate. Pull the winch's shaft out to the left and turn the collar with your other hand meanwhile. Lift the drum out. New line and knot as when you built the winch, vaseline on the screw, everything back in the same way. |

## Send back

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
