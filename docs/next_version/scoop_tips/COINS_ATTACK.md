# What breaks the coins trick?

24 December 2026. **Everything is calculated. No scoop of ours was printed or pulled.** An attack on our own page [COINS](COINS.md): the 140 g scoop with 120 g of coins against the rear bar.

**The cord breaks it, not the coins. Lay the scoop straight in line with the cord, and keep your hand low: 2 m away, not more than 15 cm above the ground.**

Holds, of 100 sands: loosened / with a skin, kind count / with a skin, strict count ([what these are](THROWN.md#laid-by-hand-how-sure-is-that)). Bold = under 70.

| What goes wrong | Edge 0.32 mm, as planned | Edge 0.40 mm | Pull in loosened sand |
|---|---|---|---|
| Nothing | 99 / 98 / 100 | 100 / 99 / 100 | 0.94 |
| One heap 1 cm further out | 99 / 98 / 100 | 87 / 99 / 88 | 0.93 |
| One heap 1 cm forward | 100 / 99 / 100 | 100 / 99 / 100 | 0.95 |
| Both heaps 1 cm forward | 100 / 99 / 100 | 100 / 99 / 100 | 0.96 |
| One stack (18 g) lost after 5 cm | 99 / 97 / 100 | 100 / 99 / 100 | 0.93 |
| One stack missing from the start | 95 / 98 / 99 | **68 / 99 / 48** | 0.85 |
| **One whole heap lost after 5 cm** | **77 / 97 / 63** | **51 / 99 / 18** | 0.69 |
| Wet tape: all coins lost after 5 cm | 99 / 98 / 86 | **100 / 99 / 11** | 0.91 |
| Wet tape: all coins lost after 20 cm | 98 / 96 / 100 | 100 / 98 / 100 | 0.89 |
| Cord 5 degrees sideways | 99 / 97 / 98 | **97 / 99 / 53** | 0.91 |
| **Cord 10 degrees sideways** | **99 / 96 / 53** | **50 / 99 / 27** | 0.84 |
| Cord 5 degrees upwards | 88 / 84 / 100 | 92 / 89 / 100 | 0.78 |
| **Cord 10 degrees upwards** | **69 / 68 / 97** | **72 / 69 / 99** | 0.63 |
| **Cord 15 degrees upwards** | **46 / 45 / 75** | **49 / 47 / 80** | 0.47 |
| Ripples 2 cm high, every 15 cm | 100 / 96 / 99 | 98 / 98 / 95 | 0.93 |
| Ripples 2 cm high, every 30 cm | 100 / 97 / 100 | 100 / 100 / 100 | 0.97 |

Pull: middle value, 1 = the scoop as planned without coins. The other rows are in [coins_attack.txt](coins_attack.txt).

## What it means

1. **Upwards is the worst.** With 2 m of cord, 5 degrees is a hand 18 cm above the ground, 10 degrees 36 cm, 15 degrees 55 cm. A standing person is far over that. Without coins it is no better: 53 / 52 / 73 at 15 degrees. More cord helps: at 4 m the hand may be twice as high.
2. **Sideways is a price of the coins.** At 10 degrees the strict count is 53 with coins and 85 without (57 to the other side). The nose is under in fewer sands. Why, the sum does not tell.
3. **Lopsided is worse than empty.** One heap gone: 63. Both gone: 86, the scoop without coins. So tape **both heaps under one long strip.** If one comes off, lift the scoop and start again.
4. **Not a problem in the sum:** 1 cm of shift, ripples of 2 cm, one stack that goes on the way. On ripples coins even help: 99 instead of 71 in the strict count.

## Where this sum is weak

- **The table began to pull 0.2 s after letting go,** while the scoop was still falling back ([COINS](COINS.md), step 6). Eleven rows were run once more, let go for 3 seconds ([coins_attack_let_go.txt](coins_attack_let_go.txt)). With the edge as planned the same things break it: one heap lost 71 / 97 / 43, cord 10 degrees sideways 99 / 97 / 62, 10 degrees upwards 69 / 68 / 100. **With an edge of 0.40 mm one more does:** one heap 1 cm further out, 74 / 99 / 66. Draw the first 10 cm by hand and it does not fall back.
- **Whether wet tape lets go is not calculated,** only what follows. Try it: tape coins on wet plastic, wipe it over sand, look.
- The lost coins vanish. In truth they may lie in front of the hoop or under the blade.
- Ripples are a smooth wave across the pull, as hard as flat sand. The sand does not flatten under the scoop.
- One thing goes wrong at a time. Two together are worse, and were not run.

Program: [coins_attack.py](coins_attack.py), test: [test_coins.py](test_coins.py).
