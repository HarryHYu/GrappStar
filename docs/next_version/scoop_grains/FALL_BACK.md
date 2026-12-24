# Set the scoop down and let go: it leans back

24 December 2026. **Everything is CALCULATED. Nothing was printed, set down or pulled.** 140 g scoop with all its coins, about 260 g.

## The answer

- **Yes, it falls back, on hard ground and in loose sand.** With 120 g of coins at the rear bar the balance point lies 29 mm behind the nose (without them 6 mm). After letting go the nose sinks only 0.5 to 2 cm, the blade drops back nearly flat, and the line end stands about **8 cm in the air** (7 to 10). This takes less than a second.
- **If all else is as planned, that does no harm.** The cord pulls the line end down again within the first 10 cm, and the scoop digs in as often as before.
- **If edge, sand and laying are all bad, it does harm:** it holds in 65 instead of 86 of 100 loosened sands.
- **One person can avoid it, with nothing new:** draw the first 10 cm by hand, close to the scoop. Then it lies by itself and does not rise again.

## The sentence for the sheet

> **It falls back when you let go. So keep one finger on the line end, and with the other hand draw the cord slowly 10 cm, half a metre in front of the scoop. Now it stays down: walk to the end of the cord and pull.** Do not press the nose in. These 10 cm belong to the 120.

- **Does it hurt?** The hand on the cord needs about 1.5 kg at the end, seldom over 2.5. The finger only has to hold about 60 g, and it lies on top, never in a loop of the cord and never in front of the nose.
- **Does it spoil the test?** We count the pull between 60 and 120 cm. In the sum the scoop drawn by hand holds as often as one that was held until the cord is tight. Do it the same way in all five rounds.

## The numbers

Holds, of 100 sands: loosened / with a skin, kind count / with a skin, strict count. Same sands and same meaning as in [COINS](../scoop_tips/COINS.md). "All three bad" = edge 0.4 mm, sand 1.5 times as firm, laid up to 10 degrees off. Hand 1 cm above the ground.

| 120 g at the rear bar | As planned | All three bad |
|---|---|---|
| Held until the cord is tight | 99 / 96 / 100 | 86 / 100 / 71 |
| **Let go, falls back, pulled from there** | 99 / 98 / 100 | **65 / 100 / 46** |
| Drawn 5 cm by hand, then let go | 99 / 96 / 100 | 87 / 100 / 59 |
| **Drawn 10 cm by hand, then let go** | 98 / 96 / 100 | **85 / 100 / 75** |
| Drawn 15 cm by hand, then let go | 96 / 96 / 100 | 87 / 100 / 75 |

With the hand 15 cm high the picture is the same ([fall_back.txt](fall_back.txt)). Differences under about 5 mean nothing, there are only 100 sands.

## What else I looked at

- **A heap of sand under the rear bar:** the bar stands 11 cm high in that pose. That needs a big heap, and it would reach under the nose. No.
- **Coins further forward:** in the middle of the blade it still falls back (balance point 19 mm behind the nose, line end 5 cm up). Let go with all three bad it holds in 86 / 100 / 56. That is better than at the bar, but there nothing stops the coins from sliding. So the coins stay at the bar.
- **A helper who holds it** works as well, but then two people are needed.

## The small scoop in salt

It falls back too: balance point 7 mm behind the nose, line end about 3 cm up (5.3 g, no coins). Bitten, of 100 salts, nose 5 mm in ([fall_back_small.txt](fall_back_small.txt)):

| | Held until the thread is tight | Let go for 3 seconds |
|---|---|---|
| Loose salt | **100** | 86 |
| Loose, up to 10 degrees off | **100** | 79 |
| Salt twice as firm | **100** | **35,** there it rolls onto its side |
| The same three with 8 g of coins | 100 | 100 |

So in row B of the [ten drops](../which_way/DOES_IT_DIG_IN.md) the hand could decide between print and do not print, not the scoop. The sheet now says: finger on the line end until the scoop moves. Row A, dropped, stays as it is: there it lies as it falls.

## Not sure

The sum knows only flat sand and an exact pose. It leaves out the finger itself, and a cord that jerks. **It is quick to see for yourself:** set it down, let go, and look whether the line end rises.

Program: [fall_back.py](fall_back.py). It uses the 3D sum of [scoop_tips](../scoop_tips/TIPS.md) and only lets the scoop rest for 3 seconds instead of 0.2 before the pull. That is why the older pages did not see it.
