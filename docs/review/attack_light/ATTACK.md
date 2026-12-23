# Attack on the light launcher, round 2 (drawing only)

24 December 2026. `docs/next_version/light_launcher/round2/` as in `dart-v1` (fe033a26). **Nothing is printed or thrown.** MEASURED = by me in the STL files with my own programs (`evidence/`, results in `evidence/out/`). CALCULATED and GUESSED as marked. I did not use their `check.py`.

**In short.** It can be printed, and the tools reach the screws. **The hooks do not work as drawn: they do not snap in, and nothing keeps them shut.** A small ramp and a rubber band cure that. **The dangerous moment can be avoided altogether:** put the scoop on the sled *before* drawing, then the red bar goes into the front holes once and never moves.

## A. Hurts somebody

**A1. MUST. The hooks lie shut only by a hair.** Their weight closes them with 0.34 N mm (MEASURED from the shape, 27 degree rail). The cord is tied 33 mm above the pin and runs to the rear: **0.01 N of pull, the weight of a metre of cord, holds the hook open.** The sled then looks caught and is not. It shoots when the hand lets go of the T handle.
*Repair:* one rubber band round both hooks in front of their pins and under the rail. Cords slack. Rule: before the hand lets go, look at both noses, then let the sled forward slowly.

**A2. MUST. The empty drawn sled, held only by the hooks.** Steps 1 and 2 of `ROUND2.md` make this moment, and it is the worst one: without a scoop the sled leaves at 10.7 m/s (their number). The bar cannot wait in the rear holes, there it stands inside the scoop (about 2,000 mm3 in the way, MEASURED).
*Repair, only a new order:*
1. Sled at the front. **Scoop on, line laid.** Zone empty from now on.
2. Draw sled and scoop together. The way back is free for both sizes, 81 and 53 g without coins (MEASURED). The scoop leans back on the pusher by itself.
3. Both hooks in. The other hand puts the **red bar into the front holes** while the first still holds the T handle. Then let go.

The hand holds until the bar is in. No bar is moved, no empty shot is possible, and the rear holes can go.

**A3. MUST. Before the shot somebody must take the bar out and then walk to the rear.** `ROUND2.md` does not say who, when, or that only the hooks hold during that time. No order avoids this one.
*Repair:* a third holder from what is there: a loop of the 1 mm line from the hole in the pusher to the rear foot, tied with a slip knot, its end 3 m long to the rear. Last steps: loop on, bar out from the side, walk back, everybody clear, pull the slip knot, then hook 1, then hook 2. The cord of the T handle must be out before (it flies along otherwise, no text says so).

**A4. SHOULD. The pin screw of a hook can unscrew itself.** The drawing means it to rest in two holders. It is 8 mm long and ends at y 17; the inner holder begins at y 11 (MEASURED). So it stands out from one side, sits only 3 mm deep in the insert, and turns in its hole with every use. Strength is fine (steel 180 MPa). In 100 uses it can work loose and the hook falls off sideways.
*Repair:* one printed pin, 6 mm thick, lying in print, through all four holders and both hooks, a screw as a stop at one end. Until then: look at both screws before every draw.

**A5. SHOULD. If the line catches, the scoop comes back** with up to 2.4 J, and the people stand behind, where the cords end. *Repair:* cords 3 m, glasses, a board.

## B. Does not work

**B1. MUST. The hooks do not snap in, they stop the sled.** The nose has an upright front face (x 11.5 from z 1.2 to 11, MEASURED). Coming back, the sled runs against it **11 mm before its place**, 4 mm *under* the pin, and pushes the hook down. Somebody has to hold both hooks 7 degrees up while another pulls with 34 N and a third holds the rover.
*Repair:* a ramp under the front of the nose, from x 8.3 / z 0.8 to x 11.6 / z 5.2. It takes 54 mm3 off. I cut it into the STL file and tried it: the sled lifts the hook smoothly by 6.75 degrees (room: 14), it falls in at the end, still stops the sled after 0.75 mm, 4 MPa of 40. It also lifts with rubbing up to 0.5. New print: two hooks, 14 g.

**B2. MUST for a throw. The blow is bigger than 380 N, and the two screws at the rear foot fail first.** I worked out the ring from its shape. CALCULATED, stiffness of the soft plastic GUESSED:

| Soft plastic in the blow | gives | peak | screw holes at the rear foot | joint of the rail |
|---|---|---|---|---|
| their guess | 11 mm | 380 N | 2.2 | 3.8 |
| 80 MPa (likely) | 10 to 11 mm | 450 to 510 N | 1.6 to 1.9 | 2.8 to 3.2 |
| 200 MPa (stiff) | 7 mm | 660 to 750 N | 1.1 to 1.3 | 1.9 to 2.2 |
| **gives only 5 mm** | 5 mm | **about 1,000 N** | **0.8: breaks** | 1.4 |

So 11 mm is a fair guess, but 5 mm would break it. Too soft is no better: after about 15 mm the ring is flat, and then it gets hard (700 to 1,500 N at 30 MPa).
What moves: the rail slides forward off its rear foot and takes the hooks along. By then the scoop is gone.
*Repair:* four screws instead of two at the rear foot, or better a step on the foot that the rail pushes against. First test: press one printed ring on the kitchen scale. It should give about 1 mm for 0.6 to 1 kg, more slowly pressed than in a blow.

**B3. SHOULD. The line has one wrong way that looks right.** The hole for the line is at the rear of the scoop, the notch far in front. With the 0.7 scoop the straight way goes **through the triangle under its right strut** (at x 38, y -14, z 76, MEASURED). Laid like that it is threaded: the line stays hung round the strut and turns the scoop in the air. It must go outside the strut and outside the widest corner, which passes only 4 mm beside the notch's arm (0.6 scoop: 8 mm, and the straight way is free).
Other places where a loop can hang: the pusher (stands 35 mm up at the place where the sled stops, just when the loop comes past; I GUESS the loop is then about as high), the hook arms with their cords, and in the tray the pawl's tab (12.8 mm high, the wall beside it only 8) and the screw heads in its floor.
*Repair:* sentence "outside the green strut, never through it"; notch 15 mm further out; round the rear of the pusher; wall in the tray 14 mm high. **The one hour test has none of these in it.** Use the real scoop instead of a sock, a 35 mm block for the pusher and two pencils for the hooks. If it catches then, change to the standing spool.

## C. Annoying

| | What | Repair |
|---|---|---|
| C1 | One tray screw (x -24): its head stands 0.75 mm in the rear wall (MEASURED). `check.py` does not look at the tray's screw heads | move the hole 2 mm forward |
| C2 | Soft rings: with the front leg on, no driver reaches their screws, an L key only just (60 degrees). A worn ring means taking the leg off | rings before the leg, say so |
| C3 | Rail halves with brim: 255 mm on a 256 mm bed | turn them by 45 degrees, or brim only on the long sides |
| C4 | Joint of the rail: the screws hold in a wall only 3 mm thick. After three or four times apart the threads are gone (GUESSED) | 2 mm thicker there |
| C5 | A rover on wheels rolls when 34 N pull at it | a chock, or the second hand on the deck |

## Asked, and found good

- **Hooks pushed shut by the load?** Yes, as drawn: 3.0 mm of lever. With 0.4 mm of print error or a worn edge the face can lean 6 degrees less, and in the worst case the lever turns to 2.7 mm *open*. Rubbing (5 mm at 0.2) still holds it. A hook that sits up to 3 mm too high still catches. So a loaded hook does not open by itself. The loaded sled stands at only one place; everywhere else no hook holds.
- **Wear, 100 uses:** 1.4 MPa on the edge, no problem. The pin screw is (A4).
- **Tools:** I tried all kinds of screws in the building order with a 6 mm driver and a normal L key. Only C1 and C2 are bad. At the hook block, the pusher and the rings no two fingers fit beside the screw: stick it on the key.
- **Print:** nothing starts in the air, supports only for drum and pusher as they say, layers lie well against the load in rail, hooks and leg.
- **More than 40 N by hand?** No. Draw 34 N, plus rubbing in the slot (not measured), crank 11 N, cord of a loaded hook 9 to 17 N.
- **Red bar in the front holes** fits both scoops and stands clear of the line.

## Not checked
The real spring in its place, wind and yaw of the scoop, the line in motion (only straight ways and gaps, no simulation), the winch under load, tipping of the rover.
