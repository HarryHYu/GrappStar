# Is the grain simulation right? Partly

29 December 2026. **Simulated, not measured, unless a line says "measured by others".** Nothing of ours was pulled or built for this page.

**The answer: good enough to compare two shapes, not good enough to promise a force.**
- **Heap of dry sand:** 30 to 33 degrees simulated (4 runs), 32 to 33 measured. **Passes.**
- **Buried plate pulled up:** 9 of 10 runs can be compared. 8 lie within 16 % of the measured pull (1 % to 16 % off), one, medium sand at 2 widths deep, is **33 % too high. That one does not pass.** The second plate size was not tuned again: 9 % low and 11 % high.
- **Plate dragged sideways:** 21 % too high in the first centimetre, **about 1.8 times too high after 4 cm** (1 run). **Does not pass.** So do not trust the size of a dragging force.
- **Cone pushed in and small screw anchor: not proved.** The cone run went wrong (no contact with the sand until the end), the screw was never run. Two of the four cases that were asked for are missing.

![Simulated divided by measured](fig_ratio.png)

![Plate pulled up](fig_plate.png)

| Case | Packing | Simulated | Measured by others |
|---|---|---|---|
| Heap, angle from its height | poured loose | 30.1, 32.1, 32.6; finer grains 30.9 | 32 to 33 degrees [1] |
| Plate, 1 width deep | loose | 2.8; finer grains 2.6 | 2.5 [2] |
| | dense | 3.5; finer grains 3.3 | 3.8 [2] |
| Plate, 2 widths deep | loose | 3.2; second size 3.5 | 3.8 [2] |
| | medium | **6.9** | 5.2 [2] |
| | dense | 8.4; second size 9.2 | 8.3 [2] |
| Upright plate dragged, first 1 cm | dense | 32 N | about 26.5 N, read off a graph [3] |
| The same after 4 to 5 cm | dense | **42 to 46 N** | up to about 25 N, read off a small graph [3] |

Plate: pull divided by the weight of the sand column above it. All runs with their settings: [results.csv](results.csv). Settings: [SETTINGS.md](SETTINGS.md).

**Why the dragged plate may be too high (GUESSED):** the measured test used round glass beads, our settings stand for sand. Our grains were 6 mm at a plate 39 mm wide, so only 6 or 7 across. And the depth in the paper is only given as 7.5 to 9.5 cm, we took 8.5.

## A flat blade dragged in dry sand, general results

Same settings, coarse grains, a stiff arm in front, level pull. No sizes here.

| | What we would tell somebody who builds a sand blade today | Behind it |
|---|---|---|
| **Sure** (in the simulation) | A blade held at a fixed depth holds more the deeper it is, and more in dense than in loose sand | 6 runs, 3 depths |
| **Sure** (in the simulation) | Lying on the sand, it digs in badly. In no run did it get as deep as planned, in dense sand it stayed on top | 6 runs: 3 loose, 3 dense. Only 2 went the full metre |
| **Likely** | Dug in by hand and then pulled, it does not dive. It rises to about two thirds of that depth | 3 runs, 2 packings, 2 angles, only loose sand |
| **Likely** | More weight just behind the front edge helps in loose sand, but not enough | 2 runs compared |
| **Only a hint** | **The arm carries the blade like a ski.** With an arm that does not feel the sand the same blade dived to twice the depth and was still going down | 1 run, loose. Two older runs without any arm, with the angle held, dived too |
| **Only a hint** | Weight at the arm's end stops the blade from falling on its back, but does not help it dig in | 2 runs |
| **Do not know** | The true force in newtons (see the dragged plate above), moist soil, a thin edge, rolling sideways, stones, real grain sizes | 0 runs |

**"Sure" means only: it came out the same in every run. It was never seen in real sand.**

**The cheapest real test: why does a dug-in blade rise?** Dry sand, one blade, a ruler, a cord. Bury the front edge to a mark, pull level for 30 cm, stop, measure the depth of the front edge with the ruler. Three times each:

| Explanation | A: normal arm | B: thin arm on edge, like a knife | C: normal arm, but a narrow groove dug for it first |
|---|---|---|---|
| 1. The arm rides on the sand | rises | goes down | goes down |
| 2. The cord pulls from too high up | rises | rises | rises. Then the depth changes only when the cord is led lower |
| 3. The front edge is too thick and is pushed up | rises | rises | rises. Then only a thinner edge changes it |

If B and C go down, it is the arm. In the simulation only number 1 was tried, once. The edge alone can not be the reason there, because the run without arm contact had the same edge.

## What we may say, and what not

- **We may say:** "We rebuilt published tests with simulated grains. For a buried plate, 8 of 9 runs came within 16 % of the measurement, and the heap fits. A plate dragged sideways came out too strong."
- **We may say:** "In our simulation a dragged blade had more trouble getting in than holding."
- **We may not say:** that a blade holds a certain number of newtons, that the simulation is proved for drills, screws or moist soil, or that anything here was tested.

## What the method can not do

- The grains are 3 to 10 mm, real sand is under 1 mm. Finer grains at the plate changed the pull by 7 to 8 %. The blade was **not** repeated with finer grains.
- The friction angle in the squeeze test is 4 to 8 degrees lower than in the real sand of [2].
- The peak pull comes late, after 8 mm. Do not use the way, only the force.
- The settings were chosen by looking at the plate at 2 widths deep, loose and very dense. So the loose case there is not an independent proof. The rest was run afterwards or not used for choosing.
- One run for each case, except where the table shows more. So there is no real spread, only single numbers.
- Moist soil was only checked in a squeeze test, never on a tool.

## Sources

1. Kamegaya and Nishioka 2024, Toyoura sand, lifted tube: [paper](https://www.press-in.org/en/publication/freefile/247/505)
2. Fadl 1981, plates 76.2 mm in dry sand: [thesis](https://theses.gla.ac.uk/40946/1/1981FadlPhD.pdf)
3. Gravish, Umbanhowar and Goldman 2014, steel plate 39 mm wide in glass beads, fig. 3: [paper](https://crablab.gatech.edu/pages/publications/pdf/PhysRevE.89.042202.pdf)

Programs: `grains.py`, `tools.py`, `heap.py`, `element.py`. The program of the blade is not here.
