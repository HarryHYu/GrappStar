# Can a student really build the launcher with two hands?

**Short answer: almost.** Every part has a free way to its place and all 19 brass inserts can be reached with the iron. Of 57 screws, one cannot be turned with a normal L key and one only if it goes in earlier than the sheet says. At four places the sheet needs a third hand or the wrong order. One small cut in one part and a few sentences cure all of it.

Run it again (1 minute, 2 the first time): in `base/`, `GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.build_check`. Today it ends with 8 faults, rows 1, 2 and 4 to 6 and 8 below. It follows the steps as the sheets say them now: **when a sheet changes, change `steps()` in `base/tools/build_check.py` too.** Part 7 of its output tries the cures of rows 1, 2, 4, 5 and 8.

Key: long arm 60 mm, short arm 20 mm. Line numbers are those of today. The 3D page (`base/tools/build3d_steps.py`) has its own words and needs the same changes.

**The faults, worst first:**

| | Where | What happens | Smallest change |
|---|---|---|---|
| **MUST 1** | Sheet 4, step 8: the winch (frame with the drum) onto the rear of the rail, the **right** one of the 2 screws | The screw sits deep between a wall, the floor and the thick ring with six teeth. The L key turns only 10 degrees either way round, 60 are needed. A key with a long arm of 80 mm or more, or a straight one, works. | `base/cad/parts/winch.py`, new line after 395: `c.append(box(u1 - 1.0, u1 + 20.0, -48.7, -20.0, FR_W0 - 1, FR_FLOOR + 1))`. A notch of 21 x 29 mm in the rear edge of the frame's floor. Then the key turns 110 degrees. The part still prints without support. **Its strength has not been calculated**: run the pull load once. Frame already printed? Saw the notch, or use the longer key. |
| **MUST 2** | Sheet 5, "The motor unit", last step: the third contact lever, its screw A (the one in the gear stand) | With the motor in place the main gear and the motor plate are in the way: 40 degrees at most. Before the motor goes in, the key turns all the way round. | `base/tools/stages.py:833`, add: "Now also wind the bare end of a wire round one screw and turn it down into the small step on the stand's front tower: this is screw A of the third contact lever, you cannot reach it later." Line 851: "put its **second** wire and screw B in first". |
| **MUST 3** | 3D building page, last step (seen while reading) | It calls the 20 A fuse the emergency switch. Sheet 5 says the opposite: the yellow plug outside the box, *not* the fuse. | `base/tools/build3d_steps.py:294`: "The yellow plug in the motor's battery wire, outside the box, is the emergency switch: know where it is." |
| **SHOULD 4** | Sheet 4, steps 3 to 5: right side plate, two rails, two gears | Three loose parts have to be turned over together. Then one plate with the rails on it falls over (its weight is 18 to 22 mm outside its one foot): one hand for that, one for the gear, one for the axle. | Use the **big deck tile alone as a stand** (55 mm of margin, 38 with the gears). `stages.py:637-638`: "Slide the foot of the right side plate under the bridge of the big deck tile (without the small tile), 1 screw: now it stands. Hold the rear rail with its square lugs in the square holes, 2 screws from the right; then the front rail the same way." Line 641: "Bring it up a little behind its place, then push it forward into the teeth of the big gear." Line 643, at the end: "Take the foot's screw out again and lift the launcher off the tile; it now stands on two feet." *Depends on the bridges and the side plates.* |
| **SHOULD 5** | Sheet 4, step 7: the two soft bumpers | The sheet pushes the sled all the way to the front and then wants the bumpers on. They do not fit: the sled has to be at least 12 mm back. Without the winch it slides out at the open rear end while both hands are busy. | `stages.py:645-646`: put the sentence about the bumpers **before** "Slide it into the rail". After "all the way to the front" add: "A strip of strong tape from the yoke to one of the ears holds it there until the winch is on." Same order in `build3d_steps.py:208` and `210`. *Depends on the yoke's arms.* |
| **SHOULD 6** | Sheet 4, step 8: the two loose square blocks | Their pockets in the rail look down to the rear: both blocks fall out, and the sled too, while you bring the winch. | `stages.py:647`, start: "The two square blocks (14) into the pockets of the **winch**, not of the rail, with a dab of vaseline. Hold the winch with these pockets looking up and push it onto the rail's rear end". |
| **SHOULD 7** | Sheet 5, "The contact levers": the **left** one | The sheet says "in the same way" as the right one. From the side the ear is in the way after a few millimetres. There is only one way: from above, flat along the wall (1.5 mm of room). | `stages.py:842`, start: "The left lever goes in from ABOVE: flat along the wall, down behind the ear, then its foot onto the square lug." The 3D page shows a way through the ear: `build3d_steps.py:277`, first path `(0, 55, 20)` to `r(0, 1.35, 60), r(0, 1.35, 0)`. |
| **NICE 8** | Sheet 4, step 7: the wide fork (yoke) onto the sled, the front screw on the right | A sharp edge of the sled stands about 0.3 mm into the hole for the screw's head. The head scrapes past it or sits crooked. | `base/cad/parts/launch_d54.py:777`: add `, extra=3.0` before the last bracket of `bolt(...)`. Takes 7 mm3 away. |
| **NICE 9** | Three kinds of deep holes: the old screws of the motor's cover, the soft finger beside the collar, the winch's right screw | No finger gets there. | Sheets 2, 3 and 4: "Stick the screw on the key with a dab of vaseline." |
| **NICE 10** | Sheet 2: motor plate onto the cover | The cover's three screws also fit turned by a third. "Pointing away to the side" does not say which side. You notice only on sheet 5. | `stages.py:331`: "foot down; when you look at the end of the shaft, the long can points to the **right**". |
| **NICE 11** | 3D page, brass inserts | Both front inserts go into the big deck tile there. One belongs into the small tile. | `build3d_steps.py:189`: "**1** into each deck tile, just behind its low step". |
| **NICE 12** | Sheet 5, the end | No sheet says how to change a worn part. | Add the table "Taking apart". |

## Holding: where one hand is busy

One hand holds and the other works for: drum and ring side by side while the shaft goes in, the winch, each soft bumper, each contact lever, and the motor unit until its 2 screws are in (alone on its foot it falls towards the motor). Everything else stays by itself.

## Can it go in the wrong way round?

30 mistakes were tried. **Stopped by shape:** either gear with its bearing to the wrong side, either rail turned round, the two loose rings swapped or turned, the wide fork turned on the sled, the sled with its teeth up, the drum turned, drum and collar swapped, soft finger upside down, round bearing plate turned, winch gear turned (the long bar then does not go on), long bar turned, main gear, main shaft, loose ring of the motor.

**Not stopped:**

- One-way bearing the other way up, in either gear: only the grip test in sheet 4, step 2 tells. **Never skip it**: one of them holds the drawn springs.
- Ring with six teeth, teeth away from the drum: sheet 3, test 1, the drum never turns along.
- Motor cover turned by a third: nothing tells until sheet 5, see row 10.
- You see it at once: sled tail first in the rail, winch upside down, small gear with its smooth side to the plate, spring pin turned by half a turn, left contact lever pointing forward (holes or screws do not line up).

Bumpers, soft fingers, pins, levers and the three equal gears are the same print each: nothing to mix up.

## Taking apart

The reverse order works, because every way was tested backwards. The five things that break first can be changed in the finished machine:

| Part | How |
|---|---|
| Spring | Sled at the front. 1 screw from above at each end, pins out to the side. Nothing else. |
| Soft bumper | Springs off, sled pushed back, 1 screw from outside, pull the bumper to the rear and out. |
| Contact levers | Left: 1 screw, up and out. Right: the springs on that side off first. Third one: Jetson out first, then 1 screw. |
| Fuse pins (filament) | Go in at 97 % of the angles where the motor can stop. Bad angle: let the motor turn a moment, springs off. |
| Line | Its knot sits inside the drum, so the shaft must come out. The winch, gears and box stay. Springs off. Take out the screw in the winch gear's hub and the one in the round bearing plate, take the plate off, pull the shaft out to the left and turn the ring with six teeth by hand meanwhile. Drum up and out. The hub's screw can be reached at all 24 angles tried. |

## `tools/build_order.py`

Its geometry is right and its moves are free, so the new check builds on it. But its "OK" says less than it seems. It looks for a **straight** driver (the screw of row 1 has 110 mm free for that; the remark at line 25 that the L key fits too is wrong). 21 of the 57 screws are not in it. And it follows another order than sheet 5: the electronics box before the gear stand.

## What was not checked

- Everything is the drawing: exact sizes, no warping. Ways were tested every 0.5 to 2 mm (the shaft on its screw every 2 degrees), the key every 10 degrees.
- **Your motor**: its shape is still a guess, so everything around the cover must be run again after the photos.
- Hooking the springs, wires, wood screws. For these the sheets need more than key and iron: pliers and side cutters (springs, filament), a screwdriver for the motor's own screws, a file for tight gears, a multimeter, and a drill if the white wheel has no second pin.
- **Today's last changes** to the bridges, side plates and yoke: rows 4 and 5 depend on them, and so do the two foot screws (the key now turns 190 to 200 degrees there). Run the check again afterwards.
