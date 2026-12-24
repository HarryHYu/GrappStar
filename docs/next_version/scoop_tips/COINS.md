# Coins on the scoop: 60 g on each side, against the rear bar

24 December 2026. **Everything is calculated. No scoop of ours was printed or pulled.** Only for a scoop that a hand lays down.

**Tape 120 g of coins flat on top of the blade, 60 g on each side of the arm, in stacks of two, right against the bar at the rear edge. The same coins left and right.**

![Where the coins go](coins.png)

![The big orange scoop on a table with coins taped on, beside a kitchen scale, tape and scissors](../../../docs/media/coins_on_the_scoop.jpg)
*Computer picture, not a photograph. The big scoop with its coins on the table. It is not printed yet.*

1. Kitchen scale: two heaps of 60 g **with the same coins in both.** Any coins you have.
2. Stacks of two. The first ones against the rear bar, the others in front of them, close to the arm. Mirror the other side.
3. Tape over them, flat and tight. **No tape and no coin at the two front edges.**
4. The 10 g near the nose and the 5 g on each side of the line end stay.
5. **Lay the scoop straight in line with the cord, and keep your hand low: 2 m away, not more than 15 cm above the ground.** Pulled 10 degrees sideways or 15 degrees upwards it falls under 70 of 100 ([the attack on this page](COINS_ATTACK.md)).
6. **It leans back when you let go.** One finger on top of the line end, never in a loop. With the other hand draw the cord slowly 10 cm, half a metre in front of the scoop. Now it stays down: walk to the end of the cord and pull ([FALL_BACK](../scoop_grains/FALL_BACK.md)).

## Why no new print

- **The scoop has a holder already:** the bar along the rear edge stands 3.9 mm high on top of the blade. The sand pushes the coins backwards, against it. The tape only keeps them down.
- Checked on the drawing: coins of 23 to 32 mm fit, in stacks of two, 60 g on each side, and touch neither arm nor hoop.
- Further forward is no clear gain: in the middle of the blade it falls back a little less (86 / 100 / 56 against 65 / 100 / 46 with all three bad, let go), but nothing stops the coins there. Held, both are about the same.
- Water or sand in a bag: 120 g of water needs about nine times the room of coins and catches the sand. Coins.

## What the sum says

Holds, of 100 sands: loosened / with a skin, kind count / with a skin, strict count ([what these are](THROWN.md#laid-by-hand-how-sure-is-that)). "All three bad" = edge 0.4 mm, sand 1.5 times as firm, laid up to 10 degrees off. **Held** = until the cord is tight, **let go** = nobody holds it for 3 seconds. Numbers: [coins_fall.txt](coins_fall.txt), [coins_104g_fall.txt](coins_104g_fall.txt), [coins_edge.txt](coins_edge.txt), [coins_104g.txt](coins_104g.txt). The older [coins_140g.txt](coins_140g.txt) and [coins_uneven.txt](coins_uneven.txt) began to pull 0.2 s after letting go, in the middle of the fall: do not use their rows with edge 0.4 or all three bad. Program: [coins.py](coins.py).

| 140 g scoop | As planned, let go | Edge 0.4 mm, held | Edge 0.4 mm, let go | All three bad, held | All three bad, let go |
|---|---|---|---|---|---|
| No coins on the blade | 100 / 99 / 73 | 100 / 99 / 10 | 90 / 100 / 11 | 39 / 100 / 0 | 18 / 86 / 1 |
| 60 g, middle of the blade | 100 / 99 / 100 | 100 / 99 / 84 | 100 / 100 / 85 | 87 / 100 / 12 | 61 / 100 / 9 |
| 120 g, middle of the blade | 100 / 99 / 100 | 100 / 99 / 100 | 100 / 100 / 100 | 100 / 100 / 63 | 86 / 100 / 56 |
| 80 g against the rear bar | 99 / 99 / 98 | 100 / 99 / 100 | 100 / 99 / 93 | 77 / 100 / 30 | 49 / 97 / 20 |
| **120 g against the rear bar** | 99 / 98 / 100 | 100 / 99 / 100 | 100 / 99 / 97 | 86 / 100 / 71 | 65 / 100 / 46 |
| the same, 62 g left and 58 g right | 99 / 98 / 100 | 100 / 99 / 100 | 100 / 99 / 96 | 85 / 100 / 73 | 70 / 100 / 51 |
| the same, 65 g left and 55 g right | 99 / 98 / 96 | 100 / 98 / 100 | 94 / 99 / 87 | 82 / 100 / 69 | 55 / 100 / 39 |
| the same, 70 g left and 50 g right | 95 / 98 / 75 | 100 / 99 / 100 | 60 / 99 / 50 | 75 / 100 / 63 | 25 / 96 / 19 |
| 40 g more at the nose instead | not run | 100 / 99 / 46 | 100 / 100 / 52 | 100 / 100 / 1 | 78 / 100 / 2 |

- **Uneven coins spoil it only when nobody holds it.** 4 g of difference never matter. 20 g with a blunt edge: 60 / 99 / 50 let go, 100 / 99 / 100 held. With all three bad: 25 / 96 / 19 let go, 75 / 100 / 63 held. The same coins left and right, then it is even by itself.
- **So holding is worth more than anything else here.** It costs nothing: step 6.
- **The pull hardly changes:** 0.94 to 1.0 times as much in the loosened sand. So the guess of 5.5 kg (3 to 7) and the pass mark of 4.3 kg stay.
- **It lies right only while somebody holds it.** Corrected on 24 December: with the coins the balance point is 29 mm behind the nose. Let go, and in about half a second the blade lies nearly flat, line end about 8 cm up. As planned that does no harm (99 / 98 / 100). With all three bad it does: **65 / 100 / 46 let go, 86 / 100 / 71 held until the cord is tight.** Two programs give the same.
- **Strength:** the coins weigh 1.2 N, the pull at 4.3 kg is 42 N. The older sum of the printed shape gives the arm 5.4 MPa at 8 kg, 25 are allowed ([strength.py](../one_scoop/strength.py)). Coins add nothing worth counting.
- **Weight without coins: as today.** With them about 260 g. That is no matter for a hand, but it is too much for the launcher.
- **Not in the sum:** how the sand flows round the coins (5 to 6 mm high), and how well wet tape sticks. What happens when coins come off: [COINS_ATTACK](COINS_ATTACK.md).

## With coins the edge matters much less

| Front edge of the 140 g scoop | 0.25 mm | 0.28 | 0.32, as planned | 0.36 | 0.40 |
|---|---|---|---|---|---|
| No coins, strict count | 100 | 99 | 86 | **40** | **10** |
| **120 g of coins, strict count** | 100 | 100 | 100 | **100** | **100** |

In the two kinder kinds of sand it is 94 to 100 everywhere. **So do not sharpen, take coins.** How to look at the edge: [EDGE](../scoop_edge/EDGE.md).

## The light scoop, 104 g, by the same strict look

| | No coins | 80 g of coins, held | 80 g of coins, let go |
|---|---|---|---|
| As it should be | 63 / 99 / 37 | 100 / 98 / 100 | 99 / 99 / 96 |
| Edge 0.4 mm | 32 / 98 / 0 | 95 / 99 / 100 | 89 / 99 / 95 |
| Sand 1.5 times as firm | 30 / 93 / 0 | 89 / 100 / 100 | 69 / 100 / 85 |
| Up to 10 degrees off | 33 / 96 / 39 | 93 / 99 / 100 | 92 / 99 / 83 |
| More friction | 64 / 100 / 20 | 100 / 100 / 100 | 98 / 100 / 100 |
| All three bad | 3 / 66 / 0 | 39 / 100 / 33 | 28 / 82 / 33 |

(No coins: pulled 0.2 s after letting go.)

**Its "47 to 99" becomes 0 to 100:** with one thing going wrong 93 to 100 by the kind count, 30 to 64 in loosened sand, 0 to 39 by the strict count. Without coins do not lay it by hand and trust it. With 80 g it weighs more than the 140 g one does without: then take the bigger one. (63 and 37 instead of the older 61 and 47: here "holds" also asks for at least an eighth of the pull in loosened sand, so that a scoop that only slides can not count.)
