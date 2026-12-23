# Attack on the light launcher, round 2 (drawing only)

24 December 2026. Newest state: `helper/light-launcher` 99026be1, the **short** one (draw 163 mm, about 5 m/s); numbers for the long one in brackets. **Nothing is printed or thrown.** An earlier edition of this page attacked the drawing before that (fe033a26): the hooks, their block, sled, pusher, red bar, rear foot and winch are **the same files to the byte**, so those points stand. The points about the notch are gone with the notch.

MEASURED = by me in the STL files with my own programs (`evidence/`, results in `evidence/out/`). CALCULATED and GUESSED as marked. I did not use their `check.py`.

**In short.** The short one is clearly the better choice: the blow and the line are much less of a problem. **But the hooks still do not work as drawn: they do not snap in, and nothing keeps them shut.** A small ramp and a rubber band cure that. **The dangerous moment can be avoided altogether:** put the scoop on the sled *before* drawing, then the red bar goes into the front holes once and never moves.

## A. Hurts somebody

**A1. MUST. The hooks lie shut only by a hair.** Their weight closes them with 0.34 N mm (MEASURED from the shape, 27 degree rail). The cord is tied 33 mm above the pin and runs to the rear: **0.01 N of pull, the weight of a metre of cord, holds the hook open.** The sled then looks caught and is not. It shoots when the hand lets go of the T handle.
*Repair:* one rubber band round both hooks in front of their pins and under the rail. Cords slack. Rule: before the hand lets go, look at both noses, then let the sled forward slowly.

**A2. MUST. The empty drawn sled, held only by the hooks.** Steps 1 and 2 of `ROUND2.md` make this moment, and it is the worst one: without a scoop the sled leaves at 7.5 m/s instead of 5 (long: 10.3). The bar cannot wait in the rear holes, there it stands inside the scoop (about 2,500 mm3 in the way, MEASURED).
*Repair, only a new order:*
1. Sled at the front. **Scoop on.** Zone empty from now on.
2. Draw sled and scoop together. The way back is free for both sizes (MEASURED). The scoop leans back on the pusher by itself.
3. Both hooks in. The other hand puts the **red bar into the front holes** while the first still holds the T handle. Then let go, then lay the line.

The hand holds until the bar is in. No bar is moved, no empty shot is possible, and the rear holes can go.

**A3. MUST. Before the shot somebody must take the bar out and then walk to the rear.** `ROUND2.md` does not say who, when, or that only the hooks hold during that time. No order avoids this one.
*Repair:* a third holder from what is there: a loop of the 1 mm line from the hole in the pusher to the rear foot, tied with a slip knot, its end 3 m long to the rear. Last steps: loop on, bar out from the side, walk back, everybody clear, pull the slip knot, then hook 1, then hook 2. The cord of the T handle must be out before (it flies along otherwise, no text says so).

**A4. SHOULD. The pin screw of a hook can unscrew itself.** The drawing means it to rest in two holders. It is 8 mm long and ends at y 17; the inner holder begins at y 11 (MEASURED). So it stands out from one side, sits only 3 mm deep in the insert, and turns in its hole with every use. In 100 uses it can work loose and the hook falls off sideways. Strength is no problem.
*Repair:* one printed pin, 6 mm thick, lying in print, through all four holders and both hooks, a screw as a stop at one end. Until then: look at both screws before every draw.

**A5. SHOULD. If the line catches, the scoop comes back** with up to 1.2 J (2.4), and the people stand behind, where the cords end. *Repair:* cords 3 m, glasses, a board.

## B. Does not work

**B1. MUST. The hooks do not snap in, they stop the sled.** The nose has an upright front face (x 11.5 from z 1.2 to 11, MEASURED). Coming back, the sled runs against it **11 mm before its place**, 4 mm *under* the pin, and pushes the hook down. Somebody has to hold both hooks 7 degrees up while another pulls with 25 N and a third holds the rover.
*Repair:* a ramp under the front of the nose, from x 8.3 / z 0.8 to x 11.6 / z 5.2. It takes 54 mm3 off. I cut it into the STL file and tried it: the sled lifts the hook smoothly by 6.75 degrees (room: 14), it falls in at the end, still stops the sled after 0.75 mm, 3 MPa of 40. It also lifts with rubbing up to 0.5. New print: two hooks, 14 g.

**B2. SHOULD. The line "past the right side of the red bar" lies on nothing there.** Rail and bar are both exactly 52 mm wide (MEASURED): beside the bar there is **0 mm** of rail. A slack line slips over the edge. I ran the team's own chain model with more layings and with the real leg (theirs still contains the arm of the old notch):

| Way (short one, SIMULATED, no rubbing) | hangs on something |
|---|---|
| over the top, right of the bar, as they mean it | 0 of 35 |
| straight over the top | 0 of 14 |
| **slipped off the edge beside the bar** | **5 of 20**, on ring, stop and leg |

*Repair, free:* lead the line **straight over the top of the bar**, with no slack between the scoop's highest place and the rail's end, all loose line in the tray. There is room, also when the bar is lifted out: see `evidence/out/line_path.txt` (about 18 mm with the 104 g scoop, 6 mm with the 69 g one; the small one is tight, so one hand holds the line up). Two things in the tray can still hold a loop: the pawl's tab (12.8 mm high, the wall beside it only 8) and the screw heads in its floor. Wall 14 mm high.
*The one hour test:* use the real scoop instead of a sock and put a 35 mm block on the strip for the pusher.

**B3. The blow: holds on the short one, not surely on the long one.** I worked out the soft ring from its shape. CALCULATED, stiffness of the soft plastic GUESSED; factor = screw holes at the rear foot, the weakest place:

| Soft plastic in the blow | short: gives, peak, factor | long: gives, peak, factor |
|---|---|---|
| their guess, 11 mm | 216 N, 3.9 | 408 N, 2.1 |
| 80 MPa (likely) | 8 mm, 330 N, **2.5** | 10 mm, 480 N, 1.8 |
| 200 MPa (stiff) | 5 mm, 490 N, **1.7** | 7 mm, 700 N, 1.2 |
| gives only 5 mm | 475 N, **1.8** | about 900 N, **0.9: breaks** |
| empty sled, 80 MPa | 475 N, 1.8 | 750 N, 1.1 |

So their question is answered for the short one: also with 5 mm it holds. For the long one: four screws instead of two at the rear foot, or a step the rail pushes against. If it breaks, the rail slides forward off its rear foot; the scoop is gone by then. First test: press one printed ring on the kitchen scale. It should give about 1 mm for 0.6 to 1 kg.

## C. Annoying

| | What | Repair |
|---|---|---|
| C1 | One tray screw (x -24): its head stands 0.75 mm in the rear wall (MEASURED). `check.py` does not look at the tray's screw heads | move the hole 2 mm forward |
| C2 | New groove for the keel in the front rail: printed top side down it is a roof 21 mm wide over 2 mm of air, and only 1.4 mm of rail are left there. It will sag a little into the groove (GUESSED 0.2 to 0.5 mm) | feel it with a finger, scrape it; or slope its two sides |
| C3 | Rear rail half with brim: 255 mm on a 256 mm bed | turn it by 45 degrees, or brim only on the long sides |
| C4 | Joint of the rail: the screws hold in a wall only 3 mm thick. After three or four times apart the threads are gone (GUESSED) | 2 mm thicker there |
| C5 | A rover on wheels rolls when 25 N pull at it | a chock, or the second hand on the deck |

## Asked, and found good

- **Hooks pushed shut by the load?** Yes, as drawn: 3.0 mm of lever. With 0.4 mm of print error or a worn edge the face can lean 6 degrees less, and in the worst case the lever turns to 2.7 mm *open*. Rubbing (5 mm at 0.2) still holds it. A hook that sits up to 3 mm too high still catches. So a loaded hook does not open by itself. The drawn sled stands at only one place; everywhere else no hook holds.
- **Wear, 100 uses:** 1 MPa on the edge, no problem. The pin screw is (A4).
- **Tools:** I tried the screws in the building order with a 6 mm driver and a normal L key. Only C1 is bad. At the hook block, the pusher and the rings no two fingers fit beside the screw: stick it on the key.
- **Print:** nothing starts in the air, supports only for drum and pusher as they say, layers lie well against the load in rail, hooks and leg.
- **More than 40 N by hand?** No. Draw 25 N (34), plus rubbing in the slot (not measured), crank 11 N, cord of a loaded hook 6 to 12 N.

## Not checked
The real spring in its place, wind and yaw of the scoop, knots and rubbing of the line, the line pinched between sled and ring, the winch under load, tipping of the rover, the landing.
