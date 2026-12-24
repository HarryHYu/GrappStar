# Ribs to screw round your wheel

24 December 2026. **Drawn, sliced and calculated. Nothing was printed or tried.** The page to print is [RIB_RING.pdf](RIB_RING.pdf). Why ribs at all: [RIBS.md](../RIBS.md).

![Four rings from two sides](img/rings.png)

A printed ring in 2 pieces (3 for wheels from 12 cm on). Lips on both sides keep it from walking off, screws M3 x 8 pull it tight. No glue, nothing to buy. The wheel stays as it is.

**The four sizes are examples. Your wheel is not measured yet: measure first, then print.**

| Ready file (PLA, open as project, change nothing) | For a wheel of | Screws, 4 wheels | Print | Weight, 4 wheels |
|---|---|---|---|---|
| `rib_cart_4_wheels_PLA.3mf` | **our test cart**, 9.5 x 1.4 cm (wheels from `cart_2_wheels_PLA.3mf`, **not** plate 04, that holds the 4 cm wheels for the salt tray) | 8 | 4.0 h, 115 g | 120 g |
| `rib_small_4_wheels_PLA.3mf` | 6.5 x 2.6 cm, soft (63.7 to 65.9 mm) | 8 | 5.9 h, 171 g | 178 g |
| `rib_middle_4_wheels_PLA.3mf` | 10 x 4 cm, hard (99.0 to 101.1 mm) | 16 | 9.2 h, 283 g | 294 g |
| `rib_big_2_wheels_PLA.3mf`, **print it twice** | 15 x 5 cm, soft (148.1 to 151.3 mm) | 24 | 2 x 8.8 h, 2 x 287 g | 596 g |

Grams of the print come from the slicer, the weight is the drawn shape. Real Bambu Studio 2.9.2.65: no supports, no warnings.

**Your own size** (6 to 25 cm high, 1 to 8 cm wide):

```bash
pip install numpy scipy trimesh shapely manifold3d pillow
python3 plate.py 120 30 hard
```

It writes a print file for as many wheels as fit on the plate, and says how much room and how many screws you need. Height and width in mm, then `hard` or `soft`. Without Bambu Studio on that computer it says NOT OPENED: then look at the sliced picture yourself before you print.

**Only 4 screws in the house?** Every second one is not enough: a ring has just one screw at each of its two ends. With one of them missing nothing holds that end shut and the ring falls off. The cart itself needs 4 more. The dart's bag alone has 5, so take some from the launcher's bag, and put them back.

## Does it hold? Hand sums

5 kg rover. "Worst" = one single rib stands on a stone, only two wheels carry, and the rover comes down with a bump of 3: 74 N, all of it sideways on the tip. PLA taken as 50 MPa along the layers (a careful guess). The rings print lying down, so the ribs bend along the layers.

| Times how much more it holds, worst case | Cart | Small | Middle | Big |
|---|---|---|---|---|
| A rib | 4.4 | 4.4 | 4.4 | 3.9 |
| The cut rib beside a screw | 2.1 | 3.9 | 2.4 | 2.1 |
| The ring itself, where the tyre gives way or the ground is hollow | **1.5** | 4.6 | 2.5 | 2.5 |

- **Does it slip on the wheel?** Turned by hand each screw pulls about 100 N (guessed). Then the ring grips with 190 N or more. A wheel needs 5 N, in the worst case 29. **Plastic gives way slowly:** a quarter of the grip is still enough. So tighten the screws again before each sand day. All loose: the ring slips round, but the lips hold it on.
- **Checked by the program:** 216 sizes, all closed, no piece cuts into another, the way for the tool is free. Thinnest part 1.2 mm (the cart ring's lip).

## What it costs

| | Cart | Small | Middle | Big |
|---|---|---|---|---|
| Added to a 3 kg rover | 4 % | 6 % | 10 % | **20 %** |
| The motor must turn harder for the same push | 16 % | 22 % | 15 % | 12 % |
| Free room needed all round the wheel | 7.5 mm | 7.5 mm | 7.5 mm | 9.5 mm |
| Free room on the side to the rover / outside | 1.5 / 3.4 mm | 2 / 6 mm | 2 / 4 mm | 2 / 6 mm |
| Hard floor: hop from rib to rib | 0.5 mm | 0.4 mm | 0.5 mm | 0.9 mm |

- **Hard floor:** 9 to 19 knocks a second at 0.2 m/s. Loud, bad for a camera, and PLA slips on tiles. **The ring is for sand. Take it off at home.**
- **Turning on the spot:** the ribs lie along the way a wheel is pushed sideways, so they hardly dig themselves. But the ring's side stands 7 mm deeper in the sand: about 1 N a wheel in place of 0.3, beside 4 N of rubbing. **Calculated for level dry sand. In grass ribs can catch, nobody has a number.** Drive wide curves.
- **It digs faster once it slips.** Stop early.
- **Not in a closed car in summer:** PLA bends there.

## What do the ribs bring?

CALCULATED with the rule in `RIBS.md`: 3 kg rover, loose dry sand, gentle slopes. Help needed in 100 crossings, lowest and highest of four fits in brackets.

| | Smooth | With the ring |
|---|---|---|
| Cart 9.5 x 1.4 cm (the ring is 1.9 cm wide) | 53 (53 to 84) | **5** (5 to 27) |
| Small 6.5 x 2.6 cm | 59 (59 to 90) | **10** (10 to 56) |
| Middle 10 x 4 cm | 23 (19 to 29) | **1** (1 to 2) |
| Big 15 x 5 cm | 4 (2 to 4) | **0** |

The big wheel gains little and carries 600 g more. **If you have 15 cm wheels, try them without a ring first.**

## Without a printer, in about 20 minutes

Cart wheel, 3 kg, dry sand. CALCULATED with the same rule (`no_printer.py`). The heights, the 20 minutes and every "more likely" are GUESSED. **The rule knows only the height of the ribs, not how many there are.** So these are the best cases.

| | Stands up | Help needed in 100 | Share of the push that the printed ribs add | Ribs it should have / has | How it fails |
|---|---|---|---|---|---|
| Smooth | 0 | 53 (53 to 84) | 0 | | |
| **Cord 4 mm, wound round the rim** through the holes | 3 mm | 10 (10 to 54) | **79 %, more likely half** | 41 / 24 | turns slide together, cord rubs through |
| Matches under strong tape, also on a wheel without holes | 2 mm | 20 (20 to 67) | 55 %, more likely a third | 61 / 24 | tape comes off a dusty wheel |
| Cable ties round the rim | 1.3 mm | 32 (32 to 76) | 36 %, more likely little | 93 / 24 | far too low, the heads break off and stay in the sand |
| Printed ring | 5 mm | 5 (5 to 26) | 100 % | 25 / 24 | |

- **Cord first.** It is the only one that may give half. It needs a wheel with holes or spokes.
- **Never only a few:** measured by others, 6 low ribs brought little, 24 a lot (`RIBS.md`).
- Cord wound *along* the rim, like on a reel, gives no ribs. Sticks tied across are higher, but we see no way to hold 24 of them in 20 minutes.

## Try it with our cart

The page has a test: the cart drives itself with the sticks of morning 1, smooth against ribs. **Decided on 24 December: it comes on the second sand morning, after the scoop, in place of the winch.** Three pairs are a hint (all three alike by luck: 1 in 4, either way). Five pairs give an answer (1 in 16), but take about 1 hour 45 (a guess).

**Weak points of this test:** the helper's hands push the cart a little, with both kinds of wheel. The rule comes from wheels that carry on turning, here they turn a third of a turn. And the ring makes the wheel higher and wider too, so the test shows "ring against no ring", not only ribs.

## Files

`rib_ring.py` draws, `plate.py` makes and slices the print files, `check.py` does the sums ([check.txt](check.txt)), `draw.py` the pictures, `make_page.py` the page. `stl/`: one piece of each size. `no_printer.py`: cord, ties, matches. This ring replaces the glued one in the folder above (`ribs_ring_95mm_PLA.stl`).
