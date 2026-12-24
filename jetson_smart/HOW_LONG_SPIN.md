# How long may a driver spin before going back stops working?

24 December 2026. Counted in open recordings of one robot of 1.6 m, on tyres and on tracks, mostly in snow. **We tested nothing ourselves.**

**The answer: the recordings give no safe number.** Going back worked after 3 turns of a tyre, and it failed for good after less than one. **What a driver can remember: do not count. Stop at the first slip, one try straight back.**

![Every place where the robot lost its grip](pictures/9_spin_back.png)

*Each mark is the first try back at one place. Below the dashed line: failed.*

## What was counted

Going forward, the robot had lost at least half of its way for half a second or more, then the driver went back. 62 times, at 30 places.

| Metres the rim had run for nothing | Places | First try back failed | True share of failures could be up to |
|---|---|---|---|
| under 1 | 8 | 0 | 31 % |
| 1 to 2 | 7 | 2 | 66 % |
| 2 to 4 | 4 | 1 | 75 % |
| over 4 (the longest 20 m, on tracks) | 7 | 0 | 35 % |
| **all** | **26** | **3** | **27 %** |

Four more places were too short to tell.

- **Longer spinning did not fail more often.** Middle spin where it worked: 1.7 m, where it failed: 1.4 m. That difference can well be luck.
- **The one that never got out** (15 April 2025, old spring snow, tyres): the rim had run only **1.3 m for nothing, 0.7 turns in 3 seconds.** Back: 0.7 m won, 5.3 m of rim. Forward and back again: nothing. The recording ends there.
- **At the other two places** the first try failed, and going to and fro got it out within a minute. So a second try can help.
- **My older count missed the worst case.** I had said: 18 dig-ins, 17 times back, 15 times more than half a metre. It asked for 85 % lost *before* the driver goes back, and this robot was never that far. In the two "short" ones of the 17 the driver only stopped early, they did not fail.

## What 26 places can carry

A range, no law. **The drivers were good and quick:** they went back about 1 second after the robot stood. So nobody tried long spinning on purpose, and the ground differs from place to place. Other limits in the count (a third or 70 % of the way lost, a quarter or half of it won back) give 2 to 5 failures of 23 to 29.

**To find the number one must spin on purpose,** a tenth of a turn to ten turns, in one kind of sand. If the truth were 1.5 turns (simulated, a guess): 20 tries would say 0.8 to 3.2, 80 tries 1.1 to 2.4.

## And a small rover in dry sand?

| By our two sums, motor pushes with 0.3 of the weight | Turns until going back fails |
|---|---|
| Wheel 8 to 15 cm, with ribs | 0.1 to 0.2 (0.02 to 0.9). The other sum: at once |
| The same, smooth | 1.0 to 1.4 (0.1 to 6). The other sum: at once |

**So "it can be too late before one full turn" stays right** on the sheet [WHEELS_IN_SAND](../docs/next_version/wheels_first/one_page/WHEELS_IN_SAND.pdf). The big robot shows that it can happen (0.7 turns), in snow, not in sand. Nobody we found has measured it for a small rover: [TURN_TEST](../docs/next_version/who_gets_stuck/point_of_no_return/TURN_TEST.pdf) is made for that.

## Sources

- Recordings: [FoMo](https://registry.opendata.aws/fomo-norlab/), Boxan et al. 2026, Norlab, Université Laval, [paper](https://arxiv.org/abs/2603.08433), CC BY 4.0. 51 of 60 drives, 45 km.
- Our sums: [POINT_OF_NO_RETURN](../docs/next_version/who_gets_stuck/point_of_no_return/POINT_OF_NO_RETURN.md), `src/dig.py`.
- **More recordings?** Two short searches: none found with slip, going back and a free licence. Named but not opened: a beach robot data set (TAIL) and one with sand basins on Zenodo, which programs may not search.
- Again: `tools/spin_back.py FOLDER`, folder from `tools/fetch_slip.py`. All cases in `results/spin_back.json`.
