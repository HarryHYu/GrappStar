# Printable test cart for the sand test

A stand-in for a small rover: four wheels that turn or lock, a deck for water bottles, a known flat belly. **Drawn, sliced and calculated. Not printed, not tested.**

The page to print is [BUILD_SHEET.pdf](BUILD_SHEET.pdf). ![The cart](img/cart.png)

![The cart dug into sand up to its axles, three bottles tied on, a long stick on the wheels](../../../docs/media/sand_cart.jpg)
*Computer picture, not a photograph. The cart as it should stand in the sand, with the sticks that turn its wheels. Nobody has done it yet.*

## Sizes (from the drawing)

| | |
|---|---|
| Length, width over the axles | 291 mm, 219 mm |
| Wheels | 95 mm high, 14 mm wide, smooth, on printed axles 11.6 mm thick, 0.35 mm of play all round (0.3 mm where the axle sits in the deck) |
| Front axle to rear axle | 196 mm |
| Belly | flat, 50 mm above hard ground, 2.5 mm above the axle line. Dug in to the axles it is just free. **The four ears (each 10 mm thick) reach 13.5 mm lower, the eye for the cord 10 mm lower. They do dip into the sand** |
| Hole for the cord | 50 mm above hard ground, in the middle of the front |
| Deck | 232 x 176 mm, top 60 mm above the ground |
| Weight | 0.30 kg (slicer), with load 2, 3 or 5 kg |
| Bought parts | 4 screws M3 x 8. No inserts |

## Print files

Bambu Studio 2.9.2.65, PLA, layers 0.28 mm, 4 walls, 100 % full, no supports, no warnings.

| File | Time | Plastic |
|---|---|---|
| `cart_1_deck_PLA.3mf` | 3.62 h | 136 g |
| `cart_2_wheels_PLA.3mf` | 4.35 h | 165 g |
| **Together** | **7.97 h** | **302 g** |

![Parts](img/parts.png)

## Does it hold? (all calculated)

PLA is taken as 50 MPa along its layers and 25 across them. Both are guesses on the careful side. "Factor" is how many times more it could take.

| Question | Stress | Factor |
|---|---|---|
| Axle, 5 kg with a jerk of 3, only two wheels carry | 4.9 MPa | 10 |
| Spoke, the same | 1.8 MPa | 28 |
| **Wheel rim between two spokes, the same** | 29 MPa | **1.7** |
| Deck, 5 kg with a jerk of 3, along the layers / across | 34 / 15 MPa | **1.5** / 1.7 |
| Locking pin, pull of 70 N held by **one** wheel | 8.1 MPa | 6 |
| Spoke that carries the pin, the same | 8.3 MPa | 6 |
| Eye for the cord, 15 kg on the scale, along the layers / across | 13 / 9 MPa | 3.8 / 2.8 |

The deck and the eye come from `deck_fe.py`, the rest from hand sums in `strength.py`. The deck and the rim are the weakest parts. They are fine for the test, not for dropping the loaded cart.

**Does it tip over?** With a level pull at the eye on hard ground the rear wheels lift at 3.9 kg on the scale (cart of 2 kg), 5.9 kg (3 kg) and 9.8 kg (5 kg). The pull of 70 N, 7.1 kg, is held by the 5 kg cart and **not** by the lighter ones. On hard ground locked wheels should slide before that, at about the weight of the cart. Dug in to the axles, the 5 kg cart should lift only at about 180 N, more than the 15 kg stop. That number rests on a guess of where the sand pushes. A 2 kg cart could lift at about 7 kg. **So stop earlier: 3.5, 5.5 and 9 kg on hard ground (2, 3, 5 kg cart), 6 kg for the 2 kg cart in sand.** Sideways the 5 kg cart falls on a slope of about 38 degrees.

## What is weak

- **Locked is not stiff.** The pins have about 1 mm of play, so a locked wheel moves 2 to 3 mm at its rim before it holds. In a pull of 40 cm this does not matter.
- **Sand gets into the axles.** Shake it out before each pull with free wheels. The play is a guess: if a wheel sticks, sand the axle. (24 December: the axles now have 0.30 mm of play a side in the deck, before 0.15. They would not have gone in.)
- The wheels are narrow and smooth. A real rover wheel is often wider and has ribs, so the cart does not stand for every rover.
- The rounded sides of pins and axles print a little rough. Scrape them if they do not go in.

## With the hand winch

Four holes for M3 x 8 screws are ready in the deck, 63 mm behind the middle, 20 and 40 mm to each side, with 6 mm of plastic under them. The line goes down through the left front window and out under the front edge, over a round lip (4 mm radius, 47 mm above the ground). With the winch 12 mm left of the middle its crank passes all locking pins, checked by the winch's own program. The winch and the bottles do not fit on the deck together: sand bags give about 3 to 3.5 kg, 5 kg with the winch is not solved.

## Files

`cart.py` draws all parts and pushes every pin through its whole way in to find overlaps (292 checks, none). `plate.py` makes and slices the print files, `strength.py` and `deck_fe.py` do the sums, `pictures.py` the pictures, `make_pdf.py` the page.

**What fails first, how it shows, ballast, a fall:** [HANDS.md](HANDS.md). **Six rounds in sand, where the sticks are tied, toy instead:** [SIX_ROUNDS.md](SIX_ROUNDS.md). With the hand winch: [who holds what](../winch_rescue/WINCH_RESCUE.pdf).
