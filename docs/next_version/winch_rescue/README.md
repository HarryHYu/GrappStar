# The winch alone, turned by hand, pulls a stuck cart

24 December 2026. **Everything is calculated or measured in the drawing. Nothing has been printed, pulled or tried.** Sheet for the test, two sides: [WINCH_RESCUE.pdf](WINCH_RESCUE.pdf). **The winch is a part of the launcher: nothing of it is printed before the police have answered.** **It is for a day of its own now:** on the second [sand morning](../test_days/SAND_DAY_PLAN.pdf) [ribs](../wheels_first/rib_ring/RIB_RING.pdf) took its place (24 December, before any pull). Bring what the sheet lists, the sand plan does not pack it any more. On 24 December, before any pull, two rows went out: locked wheels (the sand test of the same morning asks that) and the screw or scoop as anchor (another day). The old guesses stay below. Sums: `sums.py`, `sums.txt`. Shapes: `parts.py`.

![The winch on a cart](img/cart.jpg)

## Is it worth it?

- **Only for this: no.** Plate 1 takes 10 h 45 (366 g). A string, a stick and a luggage scale show the same about the soil and the anchor.
- **If plate 1 gets printed anyway for the launcher: yes.** Then it costs 1 h 55 and 55 g more (and the test cart), and the winch does something real before any spring or motor exists.
- **It is not a rover that frees itself.** A person turns the crank and holds the cart down. It tests the winch, the low line and the anchor, nothing else.

## What the drawing says

| | |
|---|---|
| Winch: frame 125 g, shaft 71, drum 40, collar 29, round plate 8 | **273 g** |
| New foot 24 g, new short crank 31 g | **328 g** together, without screws and line |
| Without its frame | 148 g, but then nothing holds the shaft: the frame is needed |
| On plate 1 but **not needed**: drive gear 27 g, two keys 1 g, long crank 68 g | 96 g |
| A plate with only the needed parts and the two new ones | about 9 h (GUESSED from the weight), so little is saved |

**The ratchet does not hold, because there is none.** The collar only joins the drum to the shaft when the crank winds. Let go of a tight crank and it spins back, at 3 to 10 m/s (rough). **The pencil is only for a pause, only up to 3 kg.** It meets the winch's wall only when the arm points level to the back (in the shapes it is free for 246 of 360 degrees). Put in elsewhere, the crank first comes back by up to 96 mm of line. It carries a load laid on slowly, but a running crank snaps it (0.1 to 1 J against about 0.004 J, sums in [the attack](../../review/attack_winch_rescue/ATTACK_WINCH_RESCUE.md)).

**Why a short crank.** The long arm (110 mm) needs the drum's axis 13 cm above the ground. On a low cart it is about 10. The new arm is 60 mm.

**Why the winch stands the wrong way round.** Turned round, the line enters at the bottom of the drum and runs straight forward. On the test cart the winch stands 12 mm left of the middle: there the line goes down through a window of the deck and out under its front edge, **47 mm above the ground** (the launcher: 550). It bends by only 14 degrees over a round lip there, with 0.5 to 9 m on the drum. On a plain board it stays 9 to 18 mm above the board.

## Sums

| Pull of the line | Hand on the short crank | on the long one | Weakest part |
|---|---|---|---|
| 25 N | 10 N | 6 N | pencil, factor 5.5 |
| 50 N | 20 N | 11 N | pencil, 2.7 |
| 70 N | 28 N (31 if dry) | 16 N | pencil 2.0, then the collar's teeth 6.0 and the shaft 6.4 |

Friction and the pencil's strength (40 MPa) are GUESSED. One turn brings 14 cm of line. No gear teeth turn in the hand winch, so there is no tooth to break except the six of the collar.

**The hand is the weak point.** The handle turns 14 cm beside the middle. Pulling it **up** with 12 N lifts one side of a 3 kg cart, with 20 N of a 5 kg one. So the other hand must press the cart down. Pull 0 on the sheet, the line tied to the cart itself, shows whether the hand pushes the cart along.

**Stop at 5 kg (49 N)** on the scale for a cart of 3 kg: on hard ground it tips at about 61 N (6.2 kg), and a pull by hand jumps by more than half a kilo. The 70 N in the table are for the winch, not for this cart. With 3.5 kg in all it tips at 72 N, but keep the stop at 5 kg.

**Tipping.** Weight in the middle, line 47 mm high: the rear wheels lift at 61 N (3 kg). With the line 70 mm high it would be 41 N, from the launcher's height 5 N.

**Need against anchor,** in N. Need from [SAND_DAY](../which_ground/SAND_DAY.md) (dry sand, the numbers for free wheels are a judgement).

| | 3 kg | 5 kg |
|---|---|---|
| Wheels free, dug in | 15 (6 to 29) | 25 (10 to 49) |
| Wheels locked | 34 (24 to 68) | 56 (39 to 113) |

> **Changed on 24 December, before any pull: the cart sinks only 2.5 cm, not to its axles.** Dug in to the axles (4.75 cm) the crank's handle dips 20 mm into the sand, measured in the shapes, and the line runs in the sand's surface. A board under the winch does not help: the line then cuts into the winch's floor. New guess for 3 kg at 2.5 cm: wheels free 1 kg (0.3 to 2), locked 2.7 (2 to 4.5). Locked comes from a [measured wheel that had sunk 2 to 4.5 cm](../which_ground/WHICH_GROUND.md), free is a judgement. The table above stays for a cart dug in to the axles.

| Anchor set by hand | Dry sand | Dug bed | Settled soil | From |
|---|---|---|---|---|
| Stick 2 cm, 20 cm deep | 24 (10 to 65), before 34 | 85 (26 to 155) | 250 (57 to 460) | `kedge/soil/SOIL_CHECK.md` |
| Printed screw, 10 cm deep | 4 | 6 or 22 | 13 or 61 (two formulas) | [KIT](../set_before/KIT.md) |
| Scoop for a 5 kg rover, after 60 to 120 cm | 38 or 48 (two sums) | a gamble | no | [SMALLEST](../one_scoop/SMALLEST.md) |

> **Changed on 24 December, before any pull:** the stick in dry sand holds less than we wrote, 24 N and not 34 ([why](../../../kedge/soil/SOIL_CHECK.md)). For this test it is still enough: a cart sunk only 2.5 cm needs about 1 kg. In dry sand the scoop should hold more, but only after it has slipped up to 1.2 m.

**So:** the stick first, it is the best of the three in every soil but dry sand, and the quickest there too. A 3 kg cart with free wheels should come out in every soil. Locked wheels: a toss-up, the middle guess (34 N) is under the stop, the high one (68 N) is not. The scoop needs up to 1.2 m of its own way before it holds, so start it 2 m away.

## The two new parts

`winch_rescue_PLA.3mf`: 1 h 55, 55 g, 100 % infill, no supports, no warning in Bambu Studio 2.9.2.

![The pencil stops the crank](img/pencil.jpg)

- **Foot:** 2 screws M3 x 8 through the winch's front wall, 4 into the deck of the test cart (63 mm behind its middle, 20 and 40 mm to both sides). On a wooden board: 3 mm wood screws.
- **Crank:** 1 screw M3 x 8 from the side, as with the long one. Hole for the pencil 8.5 mm.
- **Checked in the shapes** of the real test cart (`docs/next_version/test_cart/cart.py`): nothing overlaps, the crank passes wheels, axles and locking pins by 15.7 mm all the way round, the line touches nothing before the front edge. `parts.py` checks this again each time it runs; it needs the cart's folder beside this one.
- **Only up to about 4 kg.** Bottles do not fit beside the winch. Three bags of sand do, about 3 to 3.5 kg (volume times 1.6, GUESSED). 5 kg is not solved.
- The cart has a round lip (radius 4 mm) where the line slides under its front edge.

## Not known

The need with free wheels, the soil, the friction, how the line lies when nobody guides it, whether the soft fingers are needed (the finger on the collar does their work here), and whether a wet sandy line wears the drum.

**What fails first, how it shows, play and a fall from the table:** [HANDS.md](HANDS.md).
