# What can go wrong with the next prints

One page. For the files in [Print_these_next.zip](../Print_these_next.zip). (04, cart and scoops for salt, left the zip on 24 December: its rows stay true for whoever printed it.) Nothing here has been printed yet. Times and grams come from slicing in the real Bambu Studio. "Hold" is CALCULATED: the push from the side, at the top of a piece, that loads the edge of its foot (with rim) with 0.1 MPa. That limit is GUESSED, so hold only compares pieces with each other. All numbers: [risks.json](risks.json), made by `risks.py`.

## 1. Pieces that can fall over, and what changed

| File | Weakest piece | Rim before, now | Hold before, now |
|---|---|---|---|
| 01a | middle stick, 10 cm high | 5, **8 mm** | 1.9, **3.5 N** |
| 01b | thin stick, 9 cm high | 5, **8 mm** | 1.6, **3.1 N** |
| 04 | the three scoops, foot 5 to 7 mm wide | 4, **8 mm** | 1.2, **4.2 N** |
| 05 | rod, 10 cm high | 5, **8 mm** | 2.0, **3.6 N** |
| 06 | small key, dummy battery | none, **5 mm** | 1.1, **5.8 N** |
| 07 | two small soft bridges | 3, **5 mm** | 1.9, **4.7 N** |

Only the rim changed: no shape, no place, still as solid as before. All six files together take 5 minutes more. Not changed: 02, 03, 08 to 14. Their standing pieces already hold 3 N or more. The two clamps in 08 and the four axles in 13b have only 2.2 N, but they are low (3 and 15 mm).

**Can snap when the rim is cut:** the scoops in 04 and the small sharp scoop 13c (thinnest place 7 to 13 mm²). Hold the foot, cut in small bits, do not twist.

The wider rims are only in the zip. The single files of the garden plate, the cart and the drill guide in their own folders still have the narrow rim.

## 2. First layer, plate and roll

- **Most sensitive to a dirty plate:** 07 (the bridges stand on 31 mm² each), then 01a and 01b. Wash the plate with dish soap before these.
- **Plate type** is inside all 19 files: textured PEI, bed 55 °C for PLA. Another plate on the printer? Choose it in the program before slicing.
- **Roll:** every file uses one plastic, and it is fixed to nozzle 1. In the program's printer file nozzle 1 is the direct one, and that is the **left** head ([Bambu Lab](https://blog.bambulab.com/two-extruders-one-purpose-what-is-x2d-direct-drive-extrusion-and-auxiliary-extrusion/)). No file can take a second roll by itself. But a file only knows "PLA", "TPU" or "PPA-CF", not which roll lies where. So the wrong **colour** is possible (03 wants white), and so is a wrong label in the AMS.
- **Not found out:** what exactly the printer's screen asks. Bambu's help pages refuse to be read by a program, so nothing is quoted from them.

## 3. A hot day, room at 30 to 38 °C

- PLA files heat the bed to 55 °C, and the program lists 45 °C as the point where PLA gets soft. For that case Bambu Studio itself says: "it's highly recommended to open the front door and/or remove the upper glass to avoid cloggings."
- The X2D cools its chamber with room air when it prints PLA. [TechRadar](https://www.techradar.com/pro/bambu-lab-x2d-3d-printer-review) writes that the door can then stay closed. The sliced files ask for 30 to 40 °C in the chamber. Room air of 35 °C can hardly do that (our conclusion, not tested).
- So page 1 now says: over 30 degrees, front door open, top glass off. Black PPA-CF is the exception: both closed.
- **Jams first (GUESSED):** 11b, because it runs longest (6 h 37). Started at 7 it runs into the hottest hours, so its card now says: a day under 30 degrees. **Warps first (GUESSED):** 03, a thin flat card 20 cm wide. Lay it on the table and look at the corners.

## 4. Time lost when a print fails at the end

| File | Lost | Split again? |
|---|---|---|
| 11b | 6 h 37 | No. Frame and crank both end in the last minutes, but they stand very firmly (40 N). |
| 11a | 4 h 22 | No. All but the shaft are whole after 2 h 53. |
| 09 | 3 h 55 | No. The fingers are whole after 1 h 52. The bumpers are low and wide. |
| 04 | 3 h 25 | No. If a scoop falls, skip it: the cart goes on. |
| 01b, 01a | 2 h 58, 2 h 52 | No. One piece alone takes 1 h to 1 h 20, so three single prints take longer. 01a is printed twice anyway. |
| 13d, 13b, 13e, 13a | 4 h 25, 4 h 21, 3 h 56, 3 h 37 | No. The big scoop is one piece. The others are low and stand firmly. |
| all others | under 2 h | No. Print it again. |

A split costs one more start, one more first layer and one more visit to the printer. The first layer is where most of these prints would fail (GUESSED), so more starts would not make them safer.
