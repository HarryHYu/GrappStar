# Which wheel for a small rover?

**On paper, in sand, yes: ribbed wheels 5 cm wide make the anchor nearly unnecessary,** already at 9.5 cm height. A rover of 2 to 5 kg needs help in 0 to 3 of 100 crossings of dry or damp sand, with 15 cm high ones in fewer still. **In a loose garden bed: no,** 2 to 28 of 100. Nothing was built or tried by us. 24 December 2026.

**Corrected the same day.** My first version said 89 of 100 for the narrow smooth wheel of our printed cart. Another team attacked the sum, found a wrong weight and eight more measured wheels ([WHEELS_FIRST.md](../docs/next_version/wheels_first/WHEELS_FIRST.md)). Now: **about half** (42 to 84).

![Measured wheels and our rule](pictures/8_which_wheel.png)

## What it says

1. **Ribs first.** On the narrow wheel 3 mm ribs bring it from 53 to about 10 of 100. More width without ribs only to 21.
2. **Then width, then height.** 15 cm high wheels are for steeper sand. No wheel here climbs a dune: about 17 degrees, a dune has 32 to 35.
3. **Ribs dig faster, and win all the same.** Measured on one wheel at 60 % slip: with ribs, slipping dug it in about twice as much (28 mm deep in all, smooth 17), but it pushed up to 1.8 times as hard. Backing out works less often, but is needed much less often.

## Help needed in 100 crossings, rovers of 2 / 3 / 5 kg, four wheels

| Wheel, height x width | Dry sand | Damp sand | Loose garden bed (guessed) |
|---|---|---|---|
| 9.5 x 1.4 cm, smooth (our printed cart) | 42 / 53 / 64 | 8 / 12 / 19 | 66 / 72 / 78 |
| 9.5 x 1.4 cm, low ribs (3 mm) | 6 / 10 / 19 | 0 / 1 / 2 | 35 / 43 / 52 |
| 9.5 x 5 cm, smooth | 11 / 21 / 33 | 1 / 2 / 5 | 41 / 51 / 60 |
| **9.5 x 5 cm, low ribs (3 mm)** | **0 / 1 / 3** | **0 / 0 / 0** | 11 / 18 / 28 |
| 9.5 x 5 cm, high ribs (1 cm) | 0 / 0 / 1 | 0 / 0 / 0 | 9 / 14 / 22 |
| 15 x 5 cm, low ribs (5 mm) | 0 / 0 / 0 | 0 / 0 / 0 | 2 / 4 / 10 |
| 15 x 5 cm, high ribs (1.5 cm) | 0 / 0 / 0 | 0 / 0 / 0 | 2 / 4 / 9 |

"Help" = the warning stops the rover and it does not come back out alone. **How steep and how soft a crossing is, I guessed,** and that the warning always comes: on real data it often does not (`REAL_SLIP.md`). 3 kg, dry, from top to bottom: sand a third worse 82, 40, 53, 7, 5, 0, 0. Steeper ground (10 in place of 6 degrees) 52, 18, 24, 5, 2, 1, 0.

**3 kg in dry sand, in detail** (push = share of the weight before it slips away)

| Wheel | Push | Turns from first slip to stuck | Stop and back works |
|---|---|---|---|
| 9.5 x 1.4 cm, smooth / low ribs | none / 0.13 | at once / 0.2 | 24 / 18 of 100 |
| 9.5 x 5 cm, smooth / low ribs | 0.08 / 0.23 | 0.2 / 0.4 | 45 / 49 of 100 |
| 15 x 5 cm, low / high ribs, on steeper ground | 0.31 / 0.37 | 0.4 / 0.5 | 88 / 91 of 100 |

## Against what others measured

- **The rule:** push = 0.09 smooth, 0.25 low ribs, 0.31 high ribs, minus 0.08 times the natural logarithm of the load. Load = weight on the wheel, divided by width x height x height and the weight of sand. 18 measured wheels lie within 0.06: [Harbin](https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0376.pdf), Tohoku [ribs](https://www.jstage.jst.go.jp/article/jsmermd/2012/0/2012__1A2-L06_1/_article/-char/en), [sizes](https://k-nagatani.org/pdf/2010-iSAIRAS-STO-online.pdf) and [four in line](https://ewh.ieee.org/conf/icra/2010/workshops/PlanetaryRovers/05-Yoshida-Traction/Yoshida-Traction.pdf), [smooth wheel](https://carleton.ca/mdl/wp-content/uploads/Irani_Dynamic-Wheel-Soil-Model-for-Lightweight-Mobile.pdf).
- **Weak:** no smooth wheel was measured that is loaded like our narrow one. The four in line run in one rut, their height and ribs are read from a photo.
- **My turns are probably too few.** A mini rover of others needed about 3.5 turns to stop. `DIG_IN.md` decides that.
- Damp sand = a sticky moon soil in their test. **Loose garden bed: no measurement found.**

**Not in these sums:** a hidden hole, a crust, a stone, mud, wet grass, a dead motor, the belly on the ground. **There an anchor or a person is still needed.** And the big wheel needs a motor that can turn it: about 0.3 N m each for 3 kg, 0.5 for 5 kg.

## The cheap check

Four 4 cm wheels from the wheel test's print, on the kitchen table: `WHEEL_CHECK.pdf`. It decides about **ribs**, not about height. Cheapest thing to print afterwards: a ribbed ring for the wheels you have ([RIBS.md](../docs/next_version/wheels_first/RIBS.md)). What a big wheel would cost: `BIG_WHEEL.md`.

Again: `python3 -m smart_rover.sim.which_wheel`, results in `results/which_wheel.json`.
