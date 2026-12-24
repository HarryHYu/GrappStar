# Where would it be a yes? A small corner

**On Earth the yes corner is small, and our machine of today is not in it.** It weighs 6.6 kg, and in dry sand its dart holds about 6 N. By our guess that is clearly enough for 0.8 kg in all, so not even for the launcher itself. Its rope also leaves so high up that a 5 kg rover would tip over at about 27 N; with two wooden sticks under it, each with a flat shoe on its end, at about 69 N ([LOW_ROPE.md](../rover/LOW_ROPE.md), C, if the shoes do not sink in). The sticks only stop the tipping, the dart does not hold more with them.

**If** some anchor held 40 N on level loose sand, that would clearly be enough only up to 5 kg if the wheels still turn, and up to about 1.4 kg if they are dead. That is **everything that moves**, launcher included. With the reserve of 1.5 that our other sums ask for: 3.4 kg and 0.9 kg.

**"Clearly enough" means only: enough even at the high end of our guess.** If the guess is wrong, the map is wrong.

**M** = measured or reported by others. **C** = calculated by us. **G** = guessed. The map is **C, mostly from G**: we found no measurement of how hard a dug in rover must be pulled. Nothing of ours has been tested.

![Map: which pull is clearly enough for which mass](where_is_it_a_yes/map.png)

*Blue: enough even at the high end of our guess. Striped: inside the guess. Grey: not enough even at the low end. Each step to the right doubles the mass or more, so do not compare lengths. The scale starts at 0.5 kg. On level ground the stripes run on to the right because our low end is 0: a rover that nearly gets out alone. It does **not** mean that 10 N may free 50 kg. A to I are real rovers with a set of 0.8 kg on top (table below). We used the same share of the weight on all three worlds: that is an assumption.*

## (a) How light must launcher, winch and anchor be together?

**This much may everything together weigh** on level loose ground, wheels turning, so that the pull is clearly enough. In brackets: if the middle of our guess is right / if two numbers of others are, 0.6 of the weight ([why](PULL_TO_WEIGHT.md)). Subtract the rover, and what is left is for the set.

| Pull | Earth, dry sand | Mars, loose drift | Moon, soft spot |
|---|---|---|---|
| **If** an anchor held 40 N, where our winch program stops | 5.1 kg (14 / 7) | 13 kg (36 / 18) | 31 kg (82 / 41) |
| Our dart | holds 6 N: 0.8 kg (2.0 / 1.0) | 3 to 4 N: 0.9 kg (2.3 / 1.2) | 2 to 3 N: 1.4 kg (3.8 / 1.9) |
| Plough of the [2025 team](https://aschepelmann.github.io/papers/ICRA2025.pdf), 250 g | 58 to 90 N (M): 7.4 kg (20 / 10) | 30 to 44 N: 10 kg (27 / 13) | 20 to 26 N: 15 kg (40 / 20) |

All C from G, except the M. The kilograms are for the lowest of the holds. [Holds on Mars and Moon](../next_version/moon_mars/MOON_MARS.md): in stickier soil they are higher.

- **What it leaves for the set, clear yes, Earth:** at 40 N a 5 kg rover has 0.1 kg left, 10 and 20 kg rovers have nothing. With the plough of the 2025 team 2.4 kg are left for 5 kg, nothing for 10 and 20 kg. For a 10 kg rover and a set of 0.8 kg an anchor would have to hold 85 N.
- **Sets to compare:** ours today 6.6 kg (C). Half way version about 3.4 kg (C, G). [Light version](../next_version/SYSTEM_SUM.md) 0.84 kg, its 104 g scoop holds about 30 N, but anything from 0 to 55 (C). The 2025 team 0.79 kg (M).
- **So a lighter set alone is not enough.** The hold counts at least as much. The 75 N that the 2025 team names is the highest force in a pull, average of five pulls, after 60 cm of dragging. How hard their winch can pull, we did not find in the paper.
- **Low gravity brings less than the picture seems to show.** The picture keeps the pull the same. In loose ground the anchor gets weaker too: see how little the plough gains from Earth to Mars.

## (b) Which real rovers sit there?

Level loose ground, wheels turning, **with a set of 0.8 kg on top** (C from G). "40 N": if an anchor held that. "Plough": what the 2025 plough holds there, if the winch pulls that hard.

| | Rover | Mass (M) | Wheels (M) | Where it drove, and was it stuck? | 40 N | Plough |
|---|---|---|---|---|---|---|
| A | [Student rover for a dune contest](https://www.colorado.edu/center/spacegrant/media/1243) | 4.7 kg | 6 | **Yes, in tests on sand:** it dug itself into a hole when the motors were too weak (M) | perhaps | yes, but only if its wheels still turn. If its motors stood still: no |
| B | [MoonRaker](https://ewh.ieee.org/conf/icra/2013/workshops/PlanetaryRovers/02-Yoshida/yoshida_abstract.pdf), test rover | 10 kg | 20 cm high | volcanoes in Japan and Hawaii. The source says nothing of being stuck | perhaps | perhaps |
| C | [TerraSentia](https://abe.illinois.edu/node/112), farm robot | 24 pounds (10.9 kg) | not in our source | fields. [It can get stuck in muddy soil](https://ece.illinois.edu/newsroom/7612), so a person walks behind it (M) | mud is not on our map | the same |
| D | [Big Wheel Rover](https://ewh.ieee.org/conf/icra/2011/workshops/SpaceRobotics/abstracts/Abstract_Yoshida.pdf) | about 15 kg | 2, 42 cm high, ribs | climbed 20 degrees of dry sand with little slip (M). The source says nothing of being stuck | perhaps | perhaps |
| E | [Sojourner](https://science.nasa.gov/mission/mars-pathfinder/), Mars 1997 | 10.6 kg | [6](https://nssdc.gsfc.nasa.gov/nmc/spacecraft/display.action?id=MESURPR) | drove on Mars. We found no report of it stuck in sand | just yes | perhaps |
| F | [LEV-2](https://global.jaxa.jp/press/2026/06/20260618-1_e.html), Moon 2024 | 0.228 kg | off centre, to sink less | moved about 0.13 m between two pictures (M) | on paper yes, but the set is heavier than the rover | the same |
| G | [Tenacious](https://www.space.com/ispace-unveils-private-moon-rover-second-mission), for the Moon | about 5 kg | not in our source | never drove there: [the lander crashed](https://en.wikipedia.org/wiki/Hakuto-R_Mission_2), 2025 | yes | yes |
| H | [Rashid-1](https://link.springer.com/article/10.1007/s11214-025-01164-8), for the Moon | 10 kg | 20 cm high, ribs | never drove there: [the lander crashed](https://en.wikipedia.org/wiki/Emirates_Lunar_Mission), 2023 | yes | yes |
| I | [Chandrayaan-3 rover](https://www.isro.gov.in/Chandrayaan3_Details.html), Moon 2023 | 26 kg | [6](https://en.wikipedia.org/wiki/Pragyan_(Chandrayaan-3)) | [drove about 100 m](https://en.wikipedia.org/wiki/Pragyan_(Chandrayaan-3)). We found no report of it stuck | just yes | perhaps |

**"Just yes"** turns into "perhaps" if the high end of our guess is 1.0 times the weight and not 0.8.
**What the table shows:** only A was both reported stuck in sand and light enough for a yes, and only with the anchor of another team. That was a test on Earth. G and H never drove, so they could not get stuck. Nine rovers that we picked are not a survey.
**A tenth, the closest:** the 2025 team's own small rover stopped on a 17 degree slope of sand made like Moon soil, threw its plough and winched itself up (M). It was a slope in a laboratory, not a hole, and alone it managed 15 degrees. They do not give the rover's mass.

## Questions

1. Can you measure the one number that everything here hangs on: pull divided by weight, wheels turning and wheels dead?
2. If the middle of our range is right, much changes. If the high end is right, what is left for the Earth?
3. What would an anchor have to hold, and how would you show it?
4. Who has a rover in the blue part, and has it ever been stuck?

*Sums: [map.py](where_is_it_a_yes/map.py), all numbers: [numbers.txt](where_is_it_a_yes/numbers.txt). The need comes from [WHICH_GROUND.md](../next_version/which_ground/WHICH_GROUND.md). No reserve is included. Not in the map: rope angle, tipping over, a throw that is too short. See also [What is it for?](WHAT_IS_IT_FOR.md)*
