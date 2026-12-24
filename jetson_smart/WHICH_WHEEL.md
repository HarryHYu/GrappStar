# Which wheel for a small rover?

**On paper, in sand, yes: a wheel 15 cm high and 5 cm wide with ribs makes the anchor nearly unnecessary.** For a rover of 2 to 5 kg it needs help in at most about 1 of 100 crossings. **In a loose garden bed: no,** still 1 to 20 of 100. Nothing was built or tried by us. 24 December 2026.

![Measured wheels and our rule](pictures/8_which_wheel.png)

## Three things nobody here had written down

1. **Height and width count more than ribs.** Our printed cart's narrow wheel is loaded about 9 times as hard as the 15 x 5 cm one. By our rule it can't even drive on the level in loose dry sand with 3 kg.
2. **Ribs dig faster, and win all the same.** Measured on one wheel at 60 % slip: with ribs, slipping dug it in about twice as much (28 mm deep in all, smooth 17), but it pushed up to 1.8 times as hard. Backing out works less often, but is needed much less often.
3. **So my "80 of 100 smooth, 14 with ribs" is only half the story.** That was the chance to back out once the rover *is* slipping.

## Help needed in 100 crossings, rovers of 2 / 3 / 5 kg, four wheels

| Wheel, height x width | Dry sand | Damp sand | Loose garden bed (guessed) |
|---|---|---|---|
| 9.5 x 1.4 cm, smooth (our printed cart) | 73 / 89 / 97 | 26 / 47 / 73 | 82 / 91 / 97 |
| 9.5 x 1.4 cm, low ribs (3 mm) | 48 / 74 / 94 | 9 / 23 / 51 | 70 / 83 / 93 |
| 9.5 x 5 cm, smooth | 8 / 23 / 53 | 1 / 3 / 12 | 36 / 53 / 72 |
| 9.5 x 5 cm, low ribs (3 mm) | 1 / 6 / 25 | 0 / 1 / 3 | 21 / 36 / 56 |
| 9.5 x 5 cm, high ribs (1 cm) | 0 / 1 / 6 | 0 / 0 / 0 | 9 / 19 / 37 |
| **15 x 5 cm, low ribs (5 mm)** | **0 / 0 / 1** | **0 / 0 / 0** | 4 / 8 / 20 |
| **15 x 5 cm, high ribs (1.5 cm)** | **0 / 0 / 0** | **0 / 0 / 0** | 1 / 3 / 9 |

"Help" = the warning stops the rover and it does not come back out alone. **How steep and how soft a crossing is, I guessed.** If the sand is a third worse than I think, 3 kg, dry: 98, 95, 56, 29, 8, 2, 0. On steeper ground (10 in place of 6 degrees): 84, 77, 26, 13, 3, 1, 0. **The order stays.**

**3 kg in dry sand, in detail** (push = share of the weight before it slips away)

| Wheel | Push | Turns from first slip to stuck | Stop and back works |
|---|---|---|---|
| 9.5 x 1.4 cm, smooth / low ribs | none / none | at once | 7 / 2 of 100 |
| 9.5 x 5 cm, smooth / low / high ribs | 0.07 / 0.16 / 0.27 | 0.2 / 0.2 / 0.3 | 43 / 25 / 27 of 100 |
| 15 x 5 cm, low / high ribs, on steeper ground | 0.28 / 0.39 | 0.4 / 0.6 | 82 / 93 of 100 |

## Against what others measured

- **The rule fits:** push = 0.39 smooth, 0.48 low ribs, 0.59 high ribs, minus 0.30 times the root of the load. All ten measured wheels lie within 0.03: [same wheel with 0, 10 and 15 mm ribs](https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0376.pdf), [a 4 kg rover with 0, 5 and 15 mm ribs](https://www.jstage.jst.go.jp/article/jsmermd/2012/0/2012__1A2-L06_1/_article/-char/en), [other heights and widths](https://ewh.ieee.org/conf/icra/2010/workshops/PlanetaryRovers/05-Yoshida-Traction/Yoshida-Traction.pdf) (weight not given, I took 4 kg).
- **Where our older sums disagree:** sum 1 fits for the narrow wheel but is too dark for the wide one, sum 2 is too kind for the narrow one. Sum 2 lets ribs dig 7 times as fast as a smooth wheel, one laboratory measured 2 times.
- **My turns are probably too few.** A mini rover of others needed about 3.5 turns to stop, I get under 1. `DIG_IN.md` decides that.
- Damp sand = a sticky moon soil in their test. **Loose garden bed: no measurement found.** Narrow wheels lie outside of all measurements (dashed).

**Not in these sums:** a hidden hole, a crust, a stone, mud, wet grass, a dead motor, the belly on the ground. **There an anchor or a person is still needed.** And the big wheel needs a motor that can turn it: about 0.3 N m each for 3 kg, 0.5 for 5 kg.

## The cheap check, no new print

`docs/next_version/wheel_test/table_plate_common_PLA.3mf` already holds four 4 cm wheels with small ribs. With the ruler, motor and tin of `DIG_IN.md`, always 47 g on the wheel: which is the heaviest cup, salt included, that it still pulls to the end?

| | Smooth tape round it | As printed | 12 matches glued across, 2 mm | **Two printed wheels side by side** |
|---|---|---|---|---|
| Our guess, cup in g | 2 | 6 | 10 | **12** |

**The page for it, with form and pass rule: `WHEEL_CHECK.pdf`.** What a big wheel would weigh and cost: `BIG_WHEEL.md`. The narrow wheels are `docs/next_version/test_cart/cart_2_wheels_PLA.3mf`: with 3 kg that cart should be hard to pull in loose sand even with free wheels.

Again: `python3 -m smart_rover.sim.which_wheel`, results in `results/which_wheel.json`.
