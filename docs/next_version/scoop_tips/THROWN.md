# A thrown scoop: how often does it end up holding?

24 December 2026. **Everything of ours is CALCULATED. Nothing was thrown.** Same 3D sum as [TIPS](TIPS.md), now from the landing on: thrown 3 to 5 m, comes down at 5 to 6.6 m/s in any pose, then the line pulls it 50 cm from the front. 100 throws for each line and each of three sands ([thrown.txt](thrown.txt), [thrown2.txt](thrown2.txt)).

## If a throw does not work, what is the project then?

Facts and questions. **You decide, not this page.**

1. **Laid down by hand, the scoop holds** in 10 to 100 of 100, we plan with 85 (sum, [how sure](#laid-by-hand-how-sure-is-that)). Is "set it before you drive in" a project you like?
2. **By the rover's own arm:** nobody has drawn one. Can a small rover lay 140 g down straight?
3. **The dart** stands up by itself on smooth ground (simulated), but in dry sand it holds only about 6 N. In which soil is it the best answer?
4. **A plough that rolls upright** exists, made by others. Our own flat V with a heavy nose does best of our shapes, on paper only. What would be new in yours?

## The answer

1. **Thrown is a different thing from laid down.** The light scoop drawn for the launcher (104 g) holds after **12 to 17 of 100 throws**, the 140 g one after 9 to 20.
2. **Of 100 missions** with a 3 kg rover and that launcher **9 to 13** free the rover. Our old number was 54, "about half". Laid down by hand before the crossing: about 76.
3. **Weight helps, but does not cure it:** 35 to 51 with 75 g of coins on the light one.
4. **A flat V with a heavy nose is best:** 68 to 84 (light one, 190 g), so 49 to 66 of 100 missions. **It is not drawn for printing in that size, and nobody has tested one.** The launcher throws it 2.4 m instead of 3.0.
5. **Two blades, so that there is no wrong side: no.** The nose often goes under, but it holds almost nothing.

| Shape | Weight | **Thrown: holds, of 100** | Laid down by hand, up to 5 degrees off straight |
|---|---|---|---|
| **104 g scoop** | 103 g | **12 to 17** | 0 to 100, [touchy](COINS.md) (before: 47 to 99) |
| with 75 g of coins on the blade | 178 g | 35 to 51 | 100 |
| **as a flat V, 75 g at the nose** | 190 g | **68 to 84** | 96 to 100 |
| **140 g scoop** | 140 g | **9 to 20** | **10 to 100, we plan with 85** (before: 86 to 100) |
| with 120 g of coins on the blade | 260 g | 35 to 46 | 100 |
| as a flat V, 40 g at the nose | 194 g | 45 to 54 | 88 to 100 |
| as a flat V, 100 g at the nose | 254 g | 56 to 68 | 92 to 100 |
| Two blades | 161 g | 0 to 9 | not done |

Lowest and highest of three sands, 100 throws in each ([holds.txt](holds.txt), two blades: [thrown.txt](thrown.txt)). **Holds** = the nose is under the sand, and the line carries at least half of what the same scoop without extras carries in the middle when it is set down straight. (The first version of this page, a few hours older, counted a bit more kindly: 14 to 25 for the 140 g scoop.)

## Laid by hand: how sure is that?

*Added on 24 December, before any pull.* The old "86 to 100" was one sum with one set of inputs in three kinds of sand. Now one input at a time was changed ([how_sure.py](how_sure.py), [how_sure.txt](how_sure.txt), 140 g scoop, 100 sands each). **How strictly one counts the push of the sand against the front edge decides nearly everything.** "Kind" (0.4) is the count that fits the measured plough. But nobody told us how thick that plough's edge is, so the strict count can be true too.

| Holds, of 100 | Loosened sand | Skin, kind count | Skin, strict count |
|---|---|---|---|
| As before | 100 | 99 | 86 |
| **1. Edge** 0.4 mm instead of 0.32 (blobs, worn) | 94 | 99 | **10** |
| **2. Sand** 1.5 times as firm | 92 | 100 | **12** |
| **3. Laid** up to 10 degrees off straight, not 5 | 92 | 99 | **53** |
| More friction | 100 | 100 | 50 |
| 10 g less at the nose / pulled at 5 cm/s | 99 / 91 | 99 / 99 | 61 / 73 |
| All of 1, 2 and 3 together | 15 | 95 | 0 |
| **The same with 120 g of coins on the blade** | **78** | **100** | **49** |
| The same with the nose pressed in 3 cm | 59 | 100 | 1 |
| *Outside the rules of our sheet:* old edge of 0.5 mm | 23 | 100 | 0 |
| *Outside:* sand not loosened, twice as firm | 64 | 100 | 0 |

- **So: 91 to 100 by the kind count and in loosened sand, 10 to 100 if the strict count is true,** always with only one input on its bad side. Several at once can bring it to 0. We print the wider range and keep 85 for planning. It is a guess.
- **What helps for sure in this sum:** the sharp print file, a loosened lane, both sides equally high. **Coins on the blade help most when things go wrong.**
- **What can settle it:** row B of the [ten drops](../which_way/DOES_IT_DIG_IN.md) at the kitchen table for the small scoop, then the five pulls on sand morning 2 for the big one.
- **Where the coins go, and how the light scoop does by the same count (0 to 100): [COINS](COINS.md).**

**How the missions are made** ([missions.txt](missions.txt)): holds after the landing x the rover still gets its 60 cm ([HOW_FAR](../light_launcher/round2/HOW_FAR.md)) x line runs free 0.9 x nose stays whole 0.9, both guessed. By hand: digs in 0.85, our careful planning number, x line 0.9.

**The light scoop is touchy even by hand:** it holds in only 63 of 100 when the sand is loosened, in 37 with a hard skin by the strict count, and in fewer if one thing goes wrong ([COINS](COINS.md)). So the 140 g one stays the scoop for the sand morning.

- **How it lies after landing,** today's scoop: about 20 of 100 within 15 degrees of straight, 40 tipped, 23 on edge or steeper, 17 to 23 on its back. In sand it stays the way it stuck, it does not tumble on as on hard ground.
- **On its back it hardly ever comes round** within 50 cm. The hoop does not do its job in soft sand, in this sum.
- **Does it help that the rope trails behind?** No, the same numbers.
- **Why two blades fail:** the lower one pulls down, the upper one touches the sand and pushes up again. It stays shallow. In grams it costs only 21 more.

## The published plough: what did they do?

Only what is [written there](https://aschepelmann.github.io/papers/ICRA2025.pdf):

- A bought nylon plough anchor for kayaks on an aluminium rod, 250 g together. **"Its weighted tip causes it to roll upright from any orientation."** No count is given for that, and no test of it.
- **The 20 of 20 are not 20 throws.** The head was "first horizontally dragged 60 cm with the winch line, which submerged it on every trial (N= 20)". How it lay before is not written.
- They launched it on a slope: about 2 m of climbing with three launches in 6 minutes. How often it failed to grip is not written.
- They also built an anchor without a wrong side. It was only for launch tests, "not optimized for anchoring in sand".

**Our sum for a plough of about that shape** (273 g, shape read off a photo): its nose goes under after 84 to 85 of 100 throws, against 7 to 35 for today's scoop. So the heavy tip does what they say, in most cases. It holds less than half of our straight scoop, but its blade is smaller.

## Could the sand morning test it in 10 minutes?

**Not by throwing.** Three reasons, all from our own pages: the big print breaks when it falls flat on its nose from 1 m ([ONE_SCOOP](../one_scoop/ONE_SCOOP.md)), the safety page says "Nobody catches, throws or drops it by hand" ([THROWN_POINTS](../../safety/THROWN_POINTS.md)), and an adult must ask the authority before any throw with a point.

**It is also not needed.** Rows A and E of the [ten drops](../which_way/DOES_IT_DIG_IN.md) ask the same with the small scoop at the kitchen table: it falls in any pose, without and with coins. That costs the sand morning no minute. So there is no new line on the sand sheet.

## How sure is this?

- The limits of [TIPS](TIPS.md) hold here too. The sum gives about three times too much hold: compare, never read kilos.
- **The landing is the weakest part.** How sand stops a fast thing is put in with one number of others for fast plates. Our sand has no crater and no spray. A bounce off hard sand would give other poses.
- "Holds" is a line I drew at one half. With another line the numbers move. I did not try other lines.
- Older sums counted a good landing in 70 to 85 of 100. They stopped when the scoop stood on nose and line end on hard ground, **also when it leaned over by 50 degrees.** That was too kind.
