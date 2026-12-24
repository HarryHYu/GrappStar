# How hard must one pull to free a stuck rover? A second opinion

23 December 2026. Dry loose sand, wheels sunk to the axles. **Nothing here was tested by us.** My estimate was fixed and committed (563c907) before I opened `WHICH_GROUND.md` and `pull.py`; I knew only their number for 10 kg.

## The answer

**One number is not enough. It depends most on whether the wheels turn.**

| 10 kg, level | Low | Best | High |
|---|---|---|---|
| Wheels dead (they do not turn) | 78 N | **118 N** | 206 N |
| Wheels turning slowly with the pull | 0 N | **30 N** | 80 N |
| `WHICH_GROUND.md`, wheels dead | 29 N | 56 N | 98 N |

- **Their 56 N is too low for dead wheels, by about a factor of 2.** It is a fair middle between dead and turning wheels.
- **Turn the wheels slowly while pulling.** By these sums it cuts the pull to about a quarter. That is worth more than a better anchor, and it costs nothing.
- Weak spot: the number for turning wheels is mostly my judgement.

## What others measured

| Test | Result | What it says |
|---|---|---|
| One **locked** wheel, 17 cm, 24.5 N, dragged through loose silica sand ([Sensors 2020, figure 20](https://www.mdpi.com/1424-8220/20/16/4434/pdf)) | **22 N (19 to 25)**, when it had sunk 33 mm. Read off the figure | **0.9 times its weight**, and that was much shallower than the axle |
| A car bogged on purpose, from their page (I could not open it) | 0.57 times its weight | one jerk with a stretchy rope, mass guessed. Whether its own wheels helped is not known |
| Test vehicle of 400 kg, sunk to its hubs in a very light powder ([push-pull driving](https://ntrs.nasa.gov/citations/20150000897)) | got out **by itself**, by moving some wheels while the others stood | what the wheels do can matter more than the pull |

*Added on 24 December:* two other laboratories needed 0.71 to 0.82 and 0.51 to 0.68 for a locked wheel ([table](../../report/pull_to_weight/README.md)). My low end of 0.8 is too sure, 0.5 is possible. The numbers below stay as they were fixed.

I found **no** measured pull for a small rover sunk to its axles. This is the gap that the first beach test must close.

## How I worked it out

- **Model:** each bit of the rim feels a push from the sand that grows with depth (`own_pull.py`, "resistive force theory"). The wheel may climb out while it is pulled. The strength of the sand is GUESSED on the soft side; published values run from 0.35 (light poppy seeds) to 2 N/cm3 (quartz sand).
- **By hand**, a wall of sand in front of each wheel plus rubbing: 100 to 122 N for 10 kg. The model says 116 N. They agree.
- **Tested on the locked wheel above, the model comes out too low** (8 to 11 N against 22). So for dead wheels the truth is more likely above my best guess than below.
- **For turning wheels the model is no use alone:** it says the rover drives out by itself. A stuck rover has just shown that it does not. So I took 0 to 0.8 times the weight, best 0.3. *Added on 24 December: careful 0.6, two numbers of others, [PULL_TO_WEIGHT](../../report/PULL_TO_WEIGHT.md).*
- Six wheels need up to 1.4 times more to start, about the same once it moves. A wheel 10 cm across instead of 15 cm: 81 N. One of 20 cm: 252 N, because the axle, and so the hole, is deeper.

## Where we agree and where not

| | They | I |
|---|---|---|
| Shape of the sum: weight x (drag + slope) | yes | yes |
| Being dug in costs far more than rolling | yes | yes |
| Dead wheels, share of the weight | 0.57 (0.3 to 1.0) | **1.2 (0.8 to 2.1)** |
| Small rovers cost more for each kg | no, the same share | yes: 1.6 at 2 kg, 1.0 at 30 kg |
| Turning wheels | not given | 0.3 (0 to 0.8) |
| 75 N frees about | 13 kg | dead: about 6 kg; turning: about 25 kg |

## The table to use

**Mass = everything that has to move: rover, launcher and battery.** Our launcher alone is 6.6 kg today. Pull in N, low / **best** / high. The scoop holds about 55 N (30 to 90, simulated, dry sand only). The dart's drills hold about 6 N in dry sand.

| Mass | Wheels | Level | 10 degrees | 20 degrees | 30 degrees | Which anchor of ours? |
|---|---|---|---|---|---|---|
| 2 kg | dead | 18 / **31** / 59 | 21 / **34** / 62 | 24 / **37** / 65 | 26 / **40** / 68 | **scoop**, probably |
| | turning | 0 / **6** / 16 | 3 / **9** / 19 | 7 / **13** / 22 | 10 / **16** / 26 | **scoop**; the drills only by luck, on the level |
| 5 kg | dead | 39 / **64** / 113 | 47 / **71** / 120 | 54 / **79** / 128 | 61 / **86** / 135 | none safely; the scoop is a gamble |
| | turning | 0 / **15** / 39 | 9 / **23** / 48 | 17 / **31** / 56 | 25 / **39** / 64 | **scoop** |
| 10 kg | dead | 78 / **118** / 206 | 94 / **133** / 221 | 109 / **148** / 236 | 123 / **162** / 250 | **none** |
| | turning | 0 / **29** / 78 | 17 / **46** / 96 | 34 / **63** / 112 | 49 / **78** / 128 | **scoop** on the level; a gamble from 10 degrees |
| 30 kg | dead | 235 / **294** / 530 | 281 / **340** / 576 | 326 / **385** / 620 | 368 / **427** / 662 | **none** |
| | turning | 0 / **88** / 235 | 51 / **139** / 287 | 101 / **189** / 336 | 147 / **235** / 383 | **none** |

In short, on level dry sand the scoop should free **about 4 kg with dead wheels, and 7 to 19 kg with turning wheels**. The dart's drills free nothing useful in dry sand.

Two limits that have nothing to do with the sand: the program stops the winch at 40 N (50 at most), so even a good scoop cannot give its 55 N today. And with the rope 55 cm above the ground a 5 kg rover tips onto its nose at about 27 N (common numbers).

## The test that decides, 30 minutes

A sandpit, a box or toy car on four wheels, weighed (3 to 5 kg), a luggage scale. Press the wheels in to the axles, smooth the sand, pull level and slowly, write down the highest number. Ten times with the wheels blocked, ten times while somebody turns them slowly.
- Blocked, pull divided by weight under 0.7: they are right, I am wrong. Over 0.9: I am right.
- Turning under half of blocked: "turn the wheels" becomes the first rule of every rescue.

## How sure

Dead wheels need more than 0.57 times the weight: 80 %. My best guess of 1.2 within a factor of 1.5: 60 %. Turning wheels help a lot: 75 %; that it is 0.3: 40 %.

**Files** in `pull_check/`: `own_pull.py`, `own_pull.txt` (with the note written before reading), `table.py`. Values for dead wheels are my shares of the weight, not raw output of the model.
