# Will an anchor free my rover? The page for a phone

24 December 2026. [WILL_AN_ANCHOR_HELP.html](WILL_AN_ANCHOR_HELP.html), one file, works without internet. **Everything is calculated or guessed, nothing was measured by us.**

**What it says for most rovers: no machine needed.** If somebody can walk to it, a hand is enough: up to 10 kg with the wheels sunk to their middle, up to 5 kg with the belly on the ground. Without a hand something clearly passes only up to 2 kg, wheels sunk to their middle: the scoop in dry sand, a wooden stick in settled soil and lawn (wheels 10 x 5 cm, smooth). For 3 kg only the scoop, in dry sand, with big ribbed wheels (15 x 5 cm or more). Over that nothing we tried on the page. **The thrown dart is never green for a rover that has sunk** (1,200 settings tried, 4 wheels).

**Again after a change:** `python make_page.py`. No number is typed in the page: `numbers_from.py` reads each from its place and stops when the sentence is gone. `test_page.py` compares the page with the sources at 30 places, and the pull with 200,000 places of `tree.py`.

| Number | From |
|---|---|
| Pull, wheels sunk to the middle | [RULES](../RULES.md) step 1, drag as in `tree.py`. Range = 10 to 90 of 100. The push of the wheels: the rule of the [wheel calculator](../../wheels_first/one_page/SOURCES.md) |
| "Careful" pull | 0.6 of the weight, two numbers of others: [PULL_TO_WEIGHT](../../../report/PULL_TO_WEIGHT.md). It is only said, the colours use the whole range, and 0.6 lies inside |
| Pull, belly on the ground | "wheels dead" of `which_ground/pull.py`. **That the belly counts like dead wheels is our own step, nobody has a sum for it** |
| Pull, only slipping | rolling share 0.05 to 0.2 of `dig.py`, less the wheels' push |
| Other ground than dry sand | **no number for the pull.** The one of dry sand stands in, the page says so |
| Pull by hand, 15 kg | the stop on [SMALL_TESTS_CARD](../../../safety/SMALL_TESTS_CARD.md). It is a safety stop, not what a person can do |
| Ribs | lowest: measured by others on the same wheel (0.09 of the weight). Rest: the wheel rule |
| Scoop, 140 g | list of guesses; damp sand and bed: [scoop_checked](../../scoop_checked/README.md) |
| Small screw | list of guesses, `places.npz`, [KIT](../../set_before/KIT.md), [hold_checked](../../set_before/hold_checked/README.md). Lawn: no sum |
| Stick, dart | list of guesses. Dart: widest range of three sums. **Whether the thrown dart lands well and drills in is not in it** |
| Winch 2.1 kg, 0.45 kg on the rover | `tree.py`. Scoop, screw and stick count only up to this pull |
| No machine, of 100 | `one_rule.json`. Only for 2, 3, 5, 10, 20 kg |

**Weak:** the ranges are not all equally sure (some 10 to 90 of 100, some one person's judgement). Green asks that the lowest hold beats the highest need, so it is rare. Green is no promise.

**One fresh reader** (a language program playing a builder with a 5 kg rover): understood the advice, had to work out the bars. Found that the page judged the anchors without the winch: repaired. Also changed: the ways are sorted by who can walk to the rover, what to do right now, how to read the bars, plainer words. The new version was not read by anybody fresh.
