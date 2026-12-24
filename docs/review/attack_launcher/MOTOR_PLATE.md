# The plain motor plate beside the warm wiper motor

24 December 2026. CALCULATED, nothing measured. Motor, heat flow and rubbing are GUESSED, so every number has a range from a cool to a warm guess: [`evidence/plate_heat.py`](evidence/plate_heat.py), result in [`out/plate_heat.txt`](evidence/out/plate_heat.txt).

**Answer: the motor is not the plate's problem. The shaft that rubs in the plate's hole is.** The plate never touches metal: 25 mm of black cover lie between, and heat needs the better part of an hour to get through. What I wrote before, that the plate touches the warm motor, was wrong. But in the hole a loaded shaft turns in plain plastic, and that warms the hole's wall in minutes.

## How warm

Pull of 5 kg. First the middle guess, in brackets cool to warm guess.

| | Wall of the hole | Plate where the cover touches, highest in the hour after |
|---|---|---|
| One full pull, 3.5 minutes, air 25 | **51** (48 to 63) | 30 (27 to 36) |
| One full pull, air 35 | **61** (58 to 73) | 40 (37 to 46) |
| 10 minutes, air 25 | **65** (61 to 84) | 39 (31 to 57) |
| 10 minutes, air 35 | **75** (71 to 94) | 49 (41 to 67) |

The rope is 9 m, so 10 minutes means three full pulls without a rest. A normal pull is 2.2 m, about 50 seconds. One mission after the other for hours, with 10 minutes pause: 9 to 19 at the cover, 44 to 54 on a day of 35 degrees.

The maker says for its plain plastic [1]: it bends at 54 degrees under a high load (1.8 MPa) and at 57 under a small one (0.45 MPa), and gets rubbery at 60. Ours carries about 0.8 MPa in the hole.

## What gives way first, and by how much

1. **The hole of the shaft, on the side the gears push to.** Up to 54 degrees it is stiff: nothing to see. At 57 the shaft would sink in by about 0.01 mm. Above 60 nobody can say: a few tenths of a millimetre, and the wall smears. Then the shaft wobbles, the small gear moves away from the big one, and the hole rubs more. It gets worse by itself.
2. **The plate itself.** The motor hangs behind it, about 0.6 N m. Without its two ribs the plate would bend 0.2 mm at 25 degrees and 0.7 mm if all of it were at 54. With the ribs less. It does not break.
3. The three screws hold in the black cover. Only their heads press on the plate.

## Repairs, cheapest first

| Repair | What it brings | State |
|---|---|---|
| **Vaseline in the hole and on the shaft** | the building sheet named every other rubbing place, not this one. Greased against dry: about 15 degrees less after a full pull | in the motor sheet now, part A, step 10 |
| **1 minute of pull, then 3 minutes of rest** | the wall is then 17 warmer than the air (14 to 26) instead of 26 after a full pull | in the motor sheet now, part B |
| **No pulls over 30 degrees in the shade** | 30 + 17 = 47 (44 to 56): under 54 in the middle guess | in the motor sheet now, part B |
| The program counts the rest by itself | nobody has to look at a clock | a sentence to the parent, no change made |
| Next version: a black ring pressed into the hole, 26 mm outside, 8 mm long | about 3 g black (GUESSED). Black plastic does not get soft here. No bought part | a proposal, nothing drawn |

**Not useful:** card or an air gap between cover and plate, since the heat does not come from there. Washers: they do not reach the hole.

**A sentence for the program:** after 60 seconds of winding in under more than 20 N, stop, hold, and wait 180 seconds before the next pull; the page says "rest, the gears cool".

## Look at it, 1 minute, after the first real pull

Yellow plug out. Finger beside the shaft on the front of the plate: warm is fine. Too hot to keep the finger there for 5 seconds: rest half an hour, tell us. Then move the end of the shaft up and down: more play than on the building evening means that the hole has given way: stop.

## What is not in it

Sun on the plate, dirt in the hole, wear, how fast the plastic creeps between 45 and 54 degrees. The rubbing of a black shaft in plain plastic was never measured: 0.12 to 0.25 is the range that the project uses. The hole in the black cover carries half of the load and is black, so it was left out.

[1] Maker's data sheet for plain PLA, opened: [PDF](https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf). Another maker's plastic can differ by some degrees.
