# The map: what gets a small rover out of dry sand?

![Map](map.png)

To print: [map.pdf](map.pdf), one A4 page. **Nothing of ours has been tested in sand.** Numbers: `fields.py` writes `fields.json`, `map.py` draws it.

**Corrected on 24 December:** "throw a scoop" is strong enough on paper, but [it holds after only 12 to 17 of 100 throws](../../scoop_tips/THROWN.md).

## How a field gets its words

The simplest thing that works, in this order: drive back, throw a scoop, helper rover. "Works" = pull or hold is 1.5 times the need, with best guesses.

| Row | Need, share of the weight | What gives it | Colour, and why |
|---|---|---|---|
| Not yet stuck, level | 0 | own wheels: 0.25 to 0.27, [measured by others](https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf) on a much bigger rover | measured |
| Not yet stuck, 15 degrees | 0.26 | the same wheels: just equal | calculated once |
| Begins to slip, level | 0.05 to 0.2 (guess) | the wheels give more than the whole range | calculated once |
| Begins to slip, 15 degrees | 0.12 more than the wheels give (guess) | scoop, 2 to 10 kg | guess |
| Dug in, wheels turn | **0.3 (0 to 0.8), judgement** | scoop bears 0.72 / 0.53 / 0.35 at 2 / 3 / 5 kg, level | guess |
| Dug in, wheels dead | 1.6 at 2 kg, 1.3 at 5, 1.1 at 20 | nothing of ours, by far | calculated twice: a model and a sum by hand agree, and one locked wheel measured by others fits |

- **The weakest number gives the colour.** The hold of the scoop was calculated by two teams (38 and 25 N), but the wheel share is a judgement, so the field is a guess.
- **"Calculated twice" for dead wheels:** both ways are by the same author. An earlier sum by another team gave only half the need. It was corrected after the measured wheel was found. Even with half the need nothing of ours would do it with 1.5 in reserve, except perhaps at 2 kg.
- **Helper rover:** stands on firm level ground, grip 0.5 of its weight (0.35 to 0.7, guess). With all ranges together "as heavy as the stuck one" can be anything from 0 to 2.3 times, "3 to 5 times" from 1 to 9 times.
- **1 kg:** no scoop, because the light launcher weighs 0.84 kg and needs a deck 36 cm long.
- **Person with a rope:** 15 kg on the scale at most. That covers 6 kg on the level and 5 kg at 15 degrees with dead wheels, high end of the need.

## What is not on the map, and why

- **Today's dart:** its drills hold about 6 N in dry sand. With 6.5 kg on top that would need wheels that cost almost nothing (0.05).
- **Set a screw first:** a 10 cm screw holds about 4 N in dry sand. Its place is firm garden soil at the edge, and that is another map.
- **The way back downhill:** easier than level. A rover that got stuck driving up should go back down.
- **Throw and way:** the map is about force. The light launcher throws 2.1 m and leaves 0.76 m of way, 0.32 m after a short throw.

## The test that would change it most

The [wheel test](../../wheel_test/WHEEL_TEST.md). If freely turning wheels need under 0.35 of the weight, "throw a scoop" stays from 2 to 5 kg and gets a real colour. From 0.35 to 0.5 it shrinks to 2 and 3 kg, up to 0.7 to 2 kg. Above that it is gone from the level row.

**Short versions,** level sand only, from 2 kg up: `what_works.png` (film, 1920 x 1080) and `map-ways.webp` (website, readable on a phone). `small.py` makes both. Since 24 December both say under "Throw a scoop" that it holds after only 12 to 17 of 100 throws (the 104 g scoop of the light launcher; the 140 g one: 9 to 20, but it is too fragile to be thrown). The website does not show `map-ways.webp` any more.
