# The rules and the numbers of the sum, fixed before the first run

29 December 2026. **Nothing here was measured by us.** M = measured by others, R = rule of thumb of others, P = calculated or judged earlier in this repository, G = guessed now. "a (b to c)" is a middle with 90 of 100 draws between b and c: draw z from the bell curve, value = a x (c/a)^(z/1.645) for z > 0, a x (a/b)^(z/1.645) for z < 0. "b to c" alone: all equally likely.

It builds on the rescue yard (`jetson_smart/smart_rover/sim/yard.py`: rope, hole, slope, tipping, creeping anchor) and on the need shares of `docs/next_version/which_ground/pull.py`. The big sum is the yard's balance without time steps; part of the cases is played again in the yard itself, step by step.

## One case

- **Rover** M: 2, 3, 5, 7, 10, 15, 20, 30, 45, 60 kg. Wheel base L = 0.30 m x (M/5)^(1/3) (P for 5 kg, G for the rest).
- **Ground:** dry sand, moist sand, garden soil (dug or loosened, moist), mud, Moon dust. Gravity g 9.81, on the Moon 1.62 m/s2.
- **Depth** d of the wheels, in wheel radii: 0.3 to 1.5 (G). 1 = in to the axles, over 1 = the belly drags.
- **Slope** b: half of the cases 0 to 2 degrees, the others 2 to 20, uphill towards the anchor (G).
- **Motors dead** in 15 of 100 cases (G; two of the 8 sand cases in WHICH_GROUND.md had dead motors or a dead side).

## Pull needed, as a share of the weight on level ground

**Wheels stand still ("rope only"):** S(d). At d = 0.3: s0 = 0.72 (0.5 to 0.97) (M, three laboratories, one locked wheel). In to the axles s1, table below. Between: s0 + (s1 - s0) x ((d - 0.3)/0.7)^1.5. Over the axles: s1 x (1 + (d - 1)/0.5), so twice at 1.5 (R, army: 1 up to the hub, 2 over it). s0 and s1 of one case use the same z. Never less than s0.

**Wheels turn slowly:** x(d) = D(d) - T. D = drag: d0 = 0.05 to 0.20 at d = 0.3 (M, wheels rolling along), d1 in to the axles, between and above by the same two rules. T = own push of the wheels.

| Ground | s1, wheels still, in to the axles | d1, drag with turning wheels | T, own push |
|---|---|---|---|
| dry sand | 1.3 (0.5 to 2.3) at 5 kg (P) | 0.65 (0.3 to 1.2) (G, so that D - T lies between our 0.3 and the careful 0.6) | 0.09 to 0.35 (M) |
| moist sand | 1.0 (0.5 to 2.0) (G) | 0.50 (0.25 to 1.0) (G) | 0.14 to 0.30 (M: 0.14 to 0.22) |
| garden soil | 0.9 (0.4 to 1.8) (G) | 0.55 (0.25 to 1.1) (G) | 0.15 to 0.40 (G) |
| mud | 1.0 (0.5 to 2.0) (R, army) | 0.80 (0.4 to 1.6) (R: 0.6 with own tracks) | 0.05 to 0.25 (G) |
| Moon dust | as dry sand (P: same share, an assumption) | as dry sand | as dry sand |

Small rovers need more for each kilogram: s1 x (5/M)^0.15 in all grounds (P: 1.6 at 2 kg, 1.0 at 30 kg), d1 in mud also x (5/M)^0.15 (sticking does not shrink with the weight), d1 elsewhere not.

## Who counts as stuck, and the three ways

- **Stuck:** driving on forward does not work: motors dead, or x cos b + sin b > 0. Others are thrown away. Draw until every box of the map has its number of stuck rovers.
- **Wheels only:** the rover drives back out of its own track, downhill: free if the motors live and k x D cos b - T cos b - sin b <= 0, k = 0.5 to 1.0 (G: the track is already pressed).
- **Rope only:** needed pull N = (M + m) g (S cos b + sin b).
- **Rope and slowly turning wheels:** N = (M + m) g (x cos b + sin b), with dead motors as rope only; never more than rope only.
- m = weight of anchor, rope, winch and thrower on the rover.

## The anchors

| Holds, in THIS ground | m, kg | From |
|---|---|---|
| 6 N | 0.4 to 0.8 | our dart in dry sand (P) |
| 40 N | 0.8 to 1.5 | light scoop set 0.84 kg (P) |
| 75 N | 0.8 to 2.0 | plough set of a university team 0.79 kg (M) |
| 200 N | 1.5 to 4 | G |
| 1000 N | 4 to 10 | G |

- **The size is the hold in the ground of the map row.** It is not the same piece of metal in all rows: a 250 g plough that holds 75 N in dry sand holds 20 to 26 N on the Moon (P).
- True hold = size x exp(0.4 z) (P). **It sits at all** in 85 of 100 cases (P: laid by a person; thrown today 12 to 17 of 100). If not, 0.1 of the size.
- The winch pulls at most 1.25 x the size.
- The rope leaves low, 0.15 to 0.5 of the wheel base above the ground (G). It tips at (M + m) g (0.5 L cos b + 0.35 L sin b)/height; the pull may reach two thirds of that. Second look: rope 0.55 m up, as our launcher of today.
- **A rover carries at most half of its own weight.** More: this anchor is no help. Second look: a third, and no limit.
- Free by rope if the smallest of hold, winch and tipping limit is at least N.

## The question

Of 100 stuck rovers: how many does the anchor free (rope and slowly turning wheels, or rope only, whichever this case allows) that "wheels only" does not free? Map: weight across, ground up. At least 1000 stuck rovers in each of the 50 boxes, all five anchors and three ways on the same rovers.

## Changed after the first run

1. **Tipping on a slope: plus, not minus.** The first version said 0.5 L cos b - 0.35 L sin b. The writer of the second program saw that the rope tips the rover over its uphill wheels, so the slope holds it back. The project's own tipping sum says the same (`jetson_smart/smart_rover/pull.py`: 27 N on the level, 39 N at 20 degrees). It lifts the means by 0 to 2 of 100.
2. **After the attack on the inputs ([ATTACK.md](ATTACK.md), sources there), all in both programs:**

| Input | First | Now | Why |
|---|---|---|---|
| Set of 1000 N | 4 to 10 kg | **5 to 12, in mud 6 to 14** | a scoop anchor held 137 to 164 N per kg in soft mud (M) |
| Set of 200 N and 75 N in mud | 1.5 to 4, 0.8 to 2.0 kg | **2 to 5, 1.0 to 2.5** | the same |
| Rover carries | half of its weight | **a third**, half as second look | makers rate the WHOLE load at 0.40 to 0.77; something must be left for the real job |
| Anchor sits | 85 of 100 everywhere | **85 in dry sand, 70 elsewhere** | 20 of 20 in dry sand (M), elsewhere nothing found |
| Scatter of the hold | exp(0.4 z) | **exp(0.55 z)** | repeated pulls of 12 anchors (M) |
| Own push T | moist 0.14 to 0.30, garden 0.15 to 0.40, mud 0.05 to 0.25 | **0.14 to 0.45, 0.10 to 0.40, 0 to 0.40** | wheels measured by others |
| Backing out k | 0.5 to 1.0 | **0.6 to 1.1** | second pass 0.85, not dug in (M) |
| Lever of tipping | height of the rope | **+ 0.6 x d x wheel radius**, radius 0.06 m x (M/5)^0.29 | the sand holds the wheels under the surface |
| Hold uphill | the same as on the level | **x (1 - tan b / tan 35 deg)** | soil that already leans down holds less (G). Added by me because the one real machine, a 75 N set, brought its rover only from 15 to 17 degrees before the ground at the anchor gave way |

Not in the sum: small anchors need 0.6 to 3 m of dragging until they hold (M). With 4 to 5 m of rope that is enough once, not twice. The wheels get one try backwards and the anchor one try forwards.

## Corrected on 29 December 2026: tipping was counted too hard

When the wheels dig in by d x R, the whole rover sinks with them, and so does the place where the rope leaves it. The sum had left it at its old height above the sand. Now: height that makes it tip = (height of the rope on hard ground - d x R, never under 0) + 0.6 x d x R. Found by the writer of the sum while making the rule for the rope ([rope_rule](rope_rule/ROPE_RULE.md)). Both programs had the mistake, because both follow this page. Old and new values: [RESULT.md](RESULT.md).
