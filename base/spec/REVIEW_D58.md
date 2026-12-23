# Review of the launcher, design D58

Written 23 December 2026 by an independent reviewer. Nothing of the launcher was printed at that time.

**How to read this.** MUST FIX means: change it before the part is printed. SHOULD FIX means: change it if the part is touched anyway. NICE means: small gain. "Measured" means worked out from the real CAD shapes or by slicing. "Hand calc" means worked out on paper. "Estimate" means experience, not a calculation. Line numbers are those of the files on 23 December, 05:00 UTC.

**Print sets.** The files in `base/print_sets` were packed from the shapes as they are now. They have to be made again after the MUST FIX list. Do not start `1_launcher_by_hand_PLA_2` to `_5` before that. The floor tiles (`frame_deck_1`, `frame_deck_2`) can be printed now, on one condition: when finding 2 moves the gears apart by some tenths of a mm, move the posts on the gear stand and the motor's place on the motor plate, and leave the holes in the floor where they are.

**Rule used.** Nothing that must stay in place is held only by a tight fit. A screw, an insert or a trapped shape holds it.

---

## MUST FIX before printing

### 1. The first tooth of the big gear can land on top of the sled's first tooth
Parts: `launch_bumper_l/_r`, `launch_carriage`, `launch_big_gear`. Code: `cad/parts/launch_d54.py` line 83 (`BUMP_L`) and line 338 (`ear_u`).

- The place where the sled waits is drawn for a bumper nobody presses on. In reality the springs always press the sled into the soft bumpers, so it waits further forward.
- Measured with the real tooth shapes, by how far the sled waits forward of the drawn place:

| Sled forward of the drawn place | What happens |
|---|---|
| -4.4 to +1.6 mm | good, the tooth drops into the gap |
| +1.8 to +3.3 mm | tooth on tooth: jam, shaved teeth or broken fuse pins |
| +3.5 mm and more | the gear turns and never picks up the sled |

- Hand calc for the forward shift: 0.4 to 0.7 mm with one spring, 0.7 to 1.4 with two, 1.0 to 2.1 with three. Soft TPU creeps when the springs stay on. After a day it can be double (estimate).
- So three springs, or two springs left on overnight, leave the good zone.
- The text of `checks()` (line 1147) says that the tolerance of the home place is checked. The code does not do it.

**Fix.** Make the bumper 3 mm longer and leave the ear where it is. `BUMP_L` 60 to 63, and `ear_u = u_c_home + 60` as its own number. Put the 3 mm into the solid foot, so the rings stay as they are. Cost: 3 mm of 241 mm draw. The drawn-back place and the release do not move. Check that the home switch still closes 3 mm further back. Also: take the springs off when the launcher is put away.

### 2. The gears have almost no play. A normal print will bind
Parts: `launch_big_gear`, `launch_drive_gear`, `launch_carriage` (rack), `motor_pinion`, `drum_coupler`, `winch_idler_1/2/3`, `winch_gear`. Code: `cad/lib/fits.py` lines 28 and 29, `cad/parts/launch_gears.py` (default `backlash=0.15`), `cad/parts/launch.py` line 102.

- Measured play at the pitch circle, when every tooth face prints a little fat:

| Gear pair | 0 fat | 0.05 mm fat | 0.08 mm fat |
|---|---|---|---|
| drive gear and big gear | 0.22 mm | 0.02 | binds |
| all others | 0.38 mm | 0.14 | 0.02 |

- 0.05 to 0.1 mm fat is a normal good print. The first layer is fatter still.
- There is a second trap. The launcher's own gears do not use the table in `fits.py`. ASSUMPTIONS.md says one table changes everything. For these gears that is not true.
- No gear pair is in the fit test.

**Fix.**
- `GEAR_BACKLASH` 0.25 to 0.45. `GEAR_CENTER_EXTRA` 0.15 to 0.25.
- Let `launch_gears.py` and `launch.py` use the table too: play 0.15 to 0.40, extra distance 0.1 to 0.2 (big gear to drive gear, and big gear to rack).
- 0.5 mm chamfer at the bed side of every tooth.
- Repeat the first tooth test of finding 1 afterwards.
- Print the drive gear and the big gear first. Roll them together by hand on two pencils before printing the rest.

### 3. The gear axle is held by one bit of filament, and it carries the brake
Part: `launch_gear_stub`. Code: line 667 (`STUB_KEEP_Y`), line 680.

- The axle's square end sits in the left plate. The second one-way bearing on this axle is the brake that holds the drawn sled.
- One 1.75 mm filament stops the axle from walking to the right. If it walks about 8 mm, the square leaves the plate. Then the brake is gone and the drawn sled fires on its own.
- **This is the most dangerous single part.**

**Fix.** Two M3 x 8 through the flange (30 mm radius, 4 mm thick) into the right side plate, at 25.5 mm radius, 180 degrees apart. Clear hole 3.4 in the flange, 2.6 in the plate. Leave out the filament hole.

### 4. The spring pins are held by a melted bit of filament
Parts: `launch_pin_yoke_l/_r`, `launch_pin_gate_l/_r`. Code: line 285 (`KEEP_Y`), line 859, line 879.

- Each pin holds up to 80 N. A pin that comes out lets a stretched spring fly. Eyes are 30 cm away.
- The filament has to be melted next to springs that are already pulled. Nobody can see if the head is good.

**Fix.** One M3 x 8 straight down from the top of the wing, at |y| 71.6, same place as the filament hole now. 2.6 hole in the wing (3.8 mm of plastic above the pin, measured), 3.4 hole in the pin, 5 mm deep. The outer cheek is 6.7 mm wide, so 2 mm of wall stays on each side of the thread. A screwdriver reaches it from above. Fit the pin and the screw before the spring is pulled.

**And do this, it costs nothing.** Tie a loop of the 1 mm line through every spring, from pin to pin, about 300 mm long (longer than the full draw). A broken spring or a lost pin then cannot whip.

### 5. The bumpers were held only by rubber on two pegs
Parts: `launch_bumper_l/_r`, `launch_rail_front`. Code: lines 315 and 316.

- D58: a 6.7 mm hole in TPU on a 7.0 mm peg. If the holes print 0.3 mm larger the grip is zero. This would be the first joint to fail after some shots.
- Without a bumper the sled hits a PLA ear at 8 m/s.
- **While this review was written, a bit of filament through foot and pegs was added to the working copy (`PEG_KEEP`, not committed).** That is good enough for the load: the shot presses the bumper on, and only its own weight pulls it off. Keep that change. Both ends need a melted head.
- The better fix, if the part is touched for finding 1: one tongue 14 x 14 x 9 mm instead of two thin pegs, and one M3 x 8 from outside through the foot into the tongue, head sunk 4 mm. No melting, and no thin peg that can snap between layers.

### 6. The two soft fingers of the winch are held only by a tight fit
Parts: `winch_finger_collar`, `winch_finger_drum`, `winch_frame`. Code: `cad/parts/winch.py` line 333 (`FIN_PEG`), line 406.

- TPU pushed on a printed peg, 0.1 mm tight on each side.
- The collar finger rubs all the time. If it comes off, the winch does not grip any more, or it does not let go. If it does not let go, the drum is locked during a shot and the line stops the dart hard.

**Fix.** One M3 x 8 through each foot into the front wall of the frame. The foot is 9 mm wide, so a 3.4 hole with a 6.5 mm sunk head fits. Keep the peg, it stops the finger from turning.

### 7. The rail can rock on its lugs, and the winch gear rocks with it
Parts: `launch_rail_rear`, `launch_rail_front`, `launch_side_l/_r`, `winch_idler_bar`, `winch_gear`. Code: `launch_d54.py` lines 54 and 55, `winch.py` line 281.

- The square lugs are only 40 mm and 36 mm apart. The winch hangs 230 mm away from them. The three middle gears stand on the deck and do not move with the rail.
- Measured with the real lug shapes:

| | Holes as drawn (0.2 a side) | Holes 0.3 mm larger |
|---|---|---|
| Rear rail turns | 0.54 degrees each way | 0.97 degrees |
| Winch drum moves | 2.2 mm each way | 3.9 mm |
| Distance of the winch gear to the last middle gear | 1.0 mm each way | 1.8 mm |
| Muzzle moves | 1.9 mm each way | 3.4 mm |

- The gears bind when they are 0.5 mm too close.
- One screw a side has to stop this by friction. Hand calc: it holds about 0.75 N m. The tow asks for 1 to 1.7 N m. The shot asks for about 3 N m on the front rail, and then the other way round.
- Sheet 5 sets the distance once. The rail moves later.

**Fix, both parts.**
- a) Lugs further apart. Rear rail at u -42 and +24. Front rail at u 45 and 106. Two screws a side on the rear rail too, between the lugs. This alone cuts the rock by a third.
- b) Make the bar on the middle gears one hole longer, so that it also goes round the hub of the winch gear (30.5 mm hole on the 30 mm hub). Then the bar sets the distance and not the rail. The bar gets about 190 mm long and fits the bed. The hub may need 5 mm more length. The hub's keeper must not stick out there: use the sunk screw of finding 8.

---

## SHOULD FIX

### 8. Winch gear and middle gear bar: screws instead of filament
Parts: `winch_gear` (one filament at y 31), `winch_idler_bar` (two filaments).
- If the bar comes off, the posts bend and the gears jump. The winch stops working. Not dangerous.
- **Fix.** Gear: one M3 x 8 from the side through the hub into the shaft, head sunk 3 mm. Bar: 3.4 holes over the first and the last post, M3 x 8 into the post ends (2.6 hole, 8 deep).

### 9. The crank extension and the sleeve can slide off in stage 4
Parts: `crank_extension`, `launch_sleeve`.
- The extension sits on 12 mm of hex by friction only. The hand pushes about 77 mm outside of it. In stage 4 nothing stops the sleeve from sliding out to the right. In stage 5 the main shaft traps it.
- If it slides off while the springs are half drawn, the brake still holds. The hand slips.
- **Fix.** One M3 x 8 through the wall of the extension into a flat of the hex. Better: one crank with a long hub, so the extension is not needed at all.

### 10. The dart may catch on the edge of the half pipe when it comes back
Part: `launch_carriage_yoke` (front edge at s 125), `launch_carriage` (sled).
- The dart comes over the sled's nose (top at w 61.1) and drops behind it to w 57.2. The bottom of the half pipe is at w 63.6. In the lowest pose the flat tail meets the edge about 2 mm too low (measured, coarse search). The rounded edge of the tail helps. The line pulls up by only 3 to 4 degrees.
- D51.md says that this step was never tried.
- **Fix.** A small ramp on the sled in front of the half pipe, 24 mm wide, from w 57.2 at s 145 to w 63 at s 127. And a 1 mm chamfer on the inner front edge of the half pipe. **Test it by hand in stage 4** by pulling the dart in with the line.

### 11. Side plate screws in plain plastic get opened and closed
Parts: `launch_rail_rear`, `launch_rail_front`.
- The left plate comes off to swap the PLA set for the black set. If the 2.6 mm holes print at 2.9 the thread holds almost nothing.
- **Fix.** Use brass inserts in the rails at these places (4.0 hole, 6 deep). The base needs 16 inserts, or 23 when none is used again. The dart and its fit test need 13. So 4 to 11 are left. Put them on the left side first.

### 12. The sled is long, thin and has little side play
Part: `launch_carriage`. 264 mm long, stands on an edge 6.8 mm wide, 43 mm high, 0.5 mm play a side.
- PPA-CF bends when it cools. A bow of 0.5 mm already rubs.
- **Fix.** `SLED_Y` 21.5 to 21.2. Brim 8 mm. Let it cool on the bed. Slide it through both rails before anything else is mounted.
- The 0.5 mm play up and down is enough. A 1 mm step at the rail joint costs about 10 to 15 N of drag (hand calc). It does not lock.

### 13. Only 9 m of line on the drum
Part: `winch_drum`. 12 m fills the drum to radius 29.0. The rim is 31.5. That leaves 2.5 mm. After the dart lands the drum throws about 1 m of loose line, and it can climb over the rim.
- **Fix.** Wind 9 m. Then 4.5 mm of rim is left. Hand calc of what is needed: about 7 m along the flight path for a 6 m shot, 1 m that the drum throws on, 0.5 m inside the launcher. For a longer shot (42 degrees, 6.6 m) keep 10 m. No print is needed.

### 14. One big plate with tall parts is a risk
- `1_launcher_by_hand_PLA_5_of_5` has the 224 mm tall front rail, the thin standing sled, the yoke, the winch frame and more. It runs 22.7 hours with 704 g. One loose part can ruin all of it.
- **Fix.** Print the front rail on its own with a wide brim. Do not put the sled next to it. Few plates are nice, but a failed 23 hour plate costs more than one plate change.

### 15. The red bar has no catch
Part: `safety_bar`. It is a plain bar that sits in the window by its own weight. A knock can push it out.
- **Fix.** A step of 3 mm on the lower face, so that the bar drops behind the far wall. Then it only comes out when it is lifted.

---

## NICE

16. `winch_frame`: the front wall is only 0.7 mm under the sled's tail when the sled is drawn. Make the wall 1 mm lower (top at w 51.4).
17. `motor_pinion` fuse pins: one end has no head. If one shakes out, the tow stops but the brake holds the sled. One turn of tape round the hub keeps them in.
18. `launch_sw_home`: the sled hits this lever at 8 m/s. Print one spare.
19. The bumpers may move 27.5 mm with soft TPU. The model checks 24 mm. There is room up to 50 mm (measured, nothing touches), so this is fine. Only the text needs a change.
20. Text left over: note D55a still says 76 teeth. The spring note in `params.py` says the third spring is on the left. D56f has the right place.

---

## What fails first

**Holes 0.3 mm larger.** First the bumpers and the fingers fall off (5, 6). Then screws in plain 2.6 mm holes strip (11). Then the rail rocks and the winch gears bind or jump (7).

**Holes 0.3 mm smaller.** The gears bind (2). Filament no longer goes into the 2.1 mm holes. The square lugs need a file. The one-way bearing needs a press, and must not be hammered in.

**Plates bent by 0.5 mm.** The side plates are pulled flat by the rail. The sled is the part that suffers (12). The gears on the deck stay parallel enough.

**100 shots.** First the bumpers, then the filament heads at the pins and the axle, then the side plate screws. The rail, yoke, sled and gears have enough strength.

## Every part without a screw or a trapped shape

| Part | Held by | If it comes loose | Finding |
|---|---|---|---|
| gear axle | 1 filament | **dangerous**, brake gone | 3 |
| spring pins | 1 filament each | **dangerous**, spring flies | 4 |
| bumpers | tight fit, now 1 filament | **dangerous**, sled breaks the ear | 5 |
| winch fingers | tight fit | winch dead or line locked | 6 |
| winch gear | 1 filament | winch stops | 8 |
| middle gear bar | 2 filaments | gears jump | 8 |
| crank extension, sleeve | friction | hand slips, brake holds | 9 |
| red bar | its weight | safety lost | 15 |
| fuse pins | 1 head | tow stops, brake holds | 17 |
| dart in the half pipe | its weight | falls out, nothing breaks | none needed |
| perf board, Jetson strap, cable tie | grooves, strap | nothing | none needed |

**Screws.** The base needs 40 now. The fixes add 17 to 20 (axle 2, pins 4, fingers 2, rear rail 2, gear 1, bar 2, extension 1, spare; bumpers 2 if the better fix is used). So about 60. **Somebody has to count the M3 x 8 screws.** If there are too few, do 3, 4 and 6 first.

---

## Safety with three springs

- One spring stores 6.0 J, three store 18.1 J (hand calc, agrees with the model). The dart leaves with about 8.5 J at 8.2 m/s. That can put out an eye.
- The sled hits the bumpers at 8 m/s with about 560 N. A finger there breaks.
- **Treat the third spring as optional.** Two springs already give about 7 m/s. Start with one. Go to two after 20 good shots. Use three only in the black parts and only if the range is needed.
- PLA parts: one spring at most. The new print sets say so too. Keep that sentence. (Since 24 December stricter: no spring at all, D64.)
- Before 169 mm of draw the red bar fits in no window. In that part only the one-way bearing holds. Keep the crank in the hand until the bar is in.
- If the brake slips in stage 4 the crank kicks back. Hold it with the thumb on the same side as the fingers.
- Test the brake once without the dart: one spring, bar in, crank off, 10 minutes. The sled must not creep more than 1 mm.
- Glasses for everybody. An adult is there. Springs off at the end of the day.

---

## Less print time

Total now: 155 hours on 24 plates (`stages/plates.json`). "Sliced" means sliced again with the project's own settings.

| Change | Saves | Basis |
|---|---|---|
| Black set only for sled, yoke, sleeve, 4 pins and gear axle. Gears and rings stay PLA for good (tooth stress 11 MPa) | 7 h, about 130 g PPA-CF | sliced: 19.2 to 12.1 h |
| Or do not print this set in PLA at all, straight to black | 17 h in all and one plate | sliced, gears estimated |
| 30 % cubic infill and 4 walls for floor tiles, side plates, rails and winch frame. **Keep 100 % at the ears and the spring gate of the front rail** | 10 to 13 h, about 0.7 kg | one side plate sliced: 4.7 to 3.4 h, 213 to 124 g. Others estimated |
| No electronics box. Boards on a flat plate or in a food box, with cable ties | 6.7 h, 228 g | sliced |
| Dummy dart hollow with 3 walls, filled to the brim with table salt (about 250 g, weigh it). Hole closed with tape | 3.7 h | sliced: 5.3 to 1.6 h |
| Winch: only shaft, collar and gear in black. Drum and bearing plate stay PLA | 1.9 h | sliced: 6.6 to 4.8 h |

- Together about 155 to **125 hours** when the moving set is tried in PLA first, or about **115 hours** when it goes straight to black.
- I would try it in PLA first. None of these fits has been printed yet.
- **Cut first:** the electronics box. It has nothing to do with the shot and can come last.
- **Do not cut:** the gear axle in PPA-CF, the walls of the front rail, the bumpers.

---

## Checked and found good. No need to do it again

- **Release.** The gap in the big gear is 117 degrees. The gear turns about 4 degrees during the 60 ms of the shot. The teeth are far away when the sled passes.
- **Sled on the bumpers.** One spring on one side makes the sled hit at most 0.44 mm out of square. The bumpers move 20 mm. Fine.
- **Room behind the bumpers.** Up to 50 mm further the yoke, sled, side plates and gate pins do not touch (measured).
- **Line.** It runs almost straight from the drum through the yoke to the dart. No sharp edge. No reason for a knot in flight, with 9 m on the drum.
- **Energy and force.** 40 N per spring at full draw, 120 N for three. 6 N m at the big gear, 4.6 N m at the main shaft with friction.
- **Teeth.** 11 MPa in PLA. Allowed: 15 for many times, 40 once.
- **Fuse pins.** They shear at a plausible load, about 1.7 N m each.
- **Brake bearing seat.** 14 to 19 MPa on a rib that is only 1.0 to 1.3 mm deep in the bearing's slot. It holds on paper. It is safety critical, so do the 10 minute test.
- **Yoke, ears, gate.** The load runs along the layers. Yoke arm 11 MPa. Rail wall about 1 MPa across the layers.
- **Bed.** Every part fits. No part needs support. The bridges are short.
- **Order of assembly.** The sheets can be done in their order. Tools reach the screws. The build order check agrees (`out/d51/build_order.json`). The crank passes 44 mm above the deck.
- **Trapped by shape, good as they are.** Rings, square winch blocks, bearings in their seats, main gear, main shaft, sled in the rail.

## Not checked

- The range of the dart, the flight and the electronics.
- Real friction of the one-way bearings and real TPU stiffness. Both need the first prints.
- The slice of all plates at 30 % infill. Only one side plate was sliced.
- The new shapes proposed here. They need the normal collision check after they are drawn.
