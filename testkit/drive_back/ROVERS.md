# Real rovers have noses: which of them would a high line tip over?

29 December 2026. **The tipping answers are a computer simulation; nothing is built or tested.** MuJoCo moves the car; the sand is our own force law (not grains). Code: [sim/gen.py](sim/gen.py), [sim/real.py](sim/real.py). Follows [NOSE.md](NOSE.md).

## The rule, for a ruler

**A rover does not tip over forward if the line leaves it no higher than 1.8 times its reach: the distance from the balance point forward to the front axle, or to the tip of a nose whose underside is no higher above the ground than half of what it sticks out past the axle.**

![The four lengths](rule.svg)

For wheels that can roll, a level line, and height measured with the rover standing on a hard floor. **With locked wheels the pull is far higher and the rule does not hold** (in [FORECAST.md](FORECAST.md) a taped car goes over already at a middle line). Pulling from behind, the same rule is measured backwards, to the rear axle or a tail.

**How often it is wrong.** 200 rovers drawn by chance (line height, nose length and height, wheel size, balance point, hole depth), each simulated once:

| | disagree | rule says "over", simulation not (careful side) | rule says "safe", simulation goes over (risky side) |
|---|---|---|---|
| the 200 used to find "1.8" and "half" | 11 | 10 | 1 |
| **200 new ones** | **12** | **10** | **2** |

So about 6 in 100.

## Six rovers

Shares of the axle distance are what counts, so mass does not enter. **\*** = not published where we looked: our assumption. The nose is (length − axle distance) ÷ 2, as if the rover were the same at both ends: the most that can stick out, and nothing says it reaches that low.

| Rover | axle distance cm | nose cm | nose above ground cm | wheel cm | Sources |
|---|---|---|---|---|---|
| Clearpath Husky A200, 50 kg | 51.2 | 23.9 | 13 | 33\* | [1] length 99, axles, clearance |
| Traxxas TRX-4 Defender toy car, 3.4 kg | 32.4 | 13.1 | 8 | 11.5\* | [2] length 58.6, axles, clearance |
| Sojourner (Mars, 1997), 11.5 kg | 55\* | 6.5\* | 17 | 13 | [3] length 68, clearance; [4] wheels |
| JPL Open Source Rover | 45\* | 8\* | 12\* | 15\* | [5]; a length of 61 for the first version is from press reports |
| farm-ng Amiga, farm robot | 122 | 25\* | 61 | 40\* | [6] 48 inch axle distance; [7] clearance |
| Student rover (USU SOPHIA, about 50 kg), arm folded / arm down ahead | 80\* | 5\* / 45\* | 30\* / 1\* | 25\* | [8] size 112 × 120 × 118 |

A delivery robot (Starship, [9]) publishes its size but neither axle distance nor clearance, so we do not give a verdict for it.

**Line at 55, 30, 18, 8 cm**, pressed into sand to the axles (the hardest case), 5 fillings each. "safe" = 0 of 5 go over; "OVER" = 5 of 5.

| Rover | 55 cm | 30 cm | 18 cm | 8 cm | the rule at 55 / 30 |
|---|---|---|---|---|---|
| Husky | safe | safe | safe | safe | over / safe |
| TRX-4 toy car | **OVER** | safe | safe | safe | over / over |
| Sojourner | **OVER** | 3 of 5 | safe | safe | over / safe |
| Open Source Rover | **OVER** | 1 of 5 | safe | safe | over / safe |
| Farm robot | safe | safe | safe | safe | safe / safe |
| Student rover, arm folded | 2 of 5 | safe | safe | safe | safe / safe |
| Student rover, arm down | safe | safe | safe | safe | safe / safe |

(The rule says "safe" for all at 18 and 8 cm.) Rows with small wheels sunk to the axles are where the rule is closest to being wrong: the pull is highest there.

## The same nose, pulled from behind

Backing out the way it came, with the line at the back: **a nose in front does nothing.** It lifts off. The car of NOSE.md, line at 40 cm, 40 runs: without a nose over in 40 (at 0.31 of its weight) both ways; with a 30 cm nose over in 0 pulled forward, over in 40 (at 0.31) pulled from behind. What counts then is what sticks out **behind** the rear axle.

## For the paper (two sentences and the table above)

> In a simulation, a rover whose wheels can roll did not tip over forward when the line left it no higher than 1.8 times the distance from its balance point to the front axle, or to the tip of a nose low enough to reach the ground (underside no higher than half of what it sticks out past the axle); on 200 drawn rovers not used to find these numbers, rule and simulation disagreed 12 times, 10 of them on the careful side. Of six rover outlines, partly assumed from open sources, a line at 55 cm took three over every time and lines at 18 or 8 cm took none over.

## Trust least

Half the outlines are assumptions (\*). The nose has no weight and does not bend. The balance point is taken in the middle. A sensor bar, a bumper or an arm can sit much higher or lower than the "clearance" a maker states.

## Sources

Opened and read: 1 to 5. **6 to 9, and the press length for the Open Source Rover, are taken from a web search's summary; we did not open those pages.** Check them before they go into a paper.

1. <https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/husky/a200/user_manual_husky>
2. <https://traxxas.com/trx-4-land-rover-defender-82256-4>
3. Wilcox and Nguyen, "Sojourner on Mars", <https://www-robotics.jpl.nasa.gov/media/documents/ICESpaper.pdf>
4. <https://pds.nasa.gov/data/mpfr-m-apxs-2-edr-v1.0/mprv_0001/document/insthost.htm>
5. <https://open-source-rover.readthedocs.io/> and <https://github.com/nasa-jpl/open-source-rover>
6. <https://amiga.farm-ng.com/docs/hardware/mechanics>
7. <https://farm-ng.com/for-developers>
8. <https://engineering.usu.edu/mae/students/senior-projects/fall2024-spring2025/projects/usu-mars-rover-2025-sophia>
9. <https://wevolver.com/specs/starship-technologies-starship-robot>

**Pulled to the side:** this rule is wrong there; see [SIDE.md](SIDE.md).
