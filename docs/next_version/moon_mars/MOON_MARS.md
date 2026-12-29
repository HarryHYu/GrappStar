# A thrown anchor for a rover on the Moon or Mars: does it make sense?

23 December 2026. **Calculated, not tested.** Nothing of this was built, thrown or pulled. Numbers are marked: MEASURED (by others, with link), CALCULATED (scripts in `src/`), GUESSED.

## The answer first

- **The present dart: no.** On the Moon it would hold about 5 N (2 to 6 N). A 20 kg rover needs 20 N on a soft slope with wheels that turn slowly, and about 32 N dug in to the hubs with wheels that do not turn.
- **The idea behind it, a line and a winch: yes, for small rovers.** The rover gets lighter with gravity. The part of the soil's strength that comes from sticking together (cohesion) does not. So an anchor of the same size helps a heavier rover there than in dry sand on Earth.
- **The right shape is a plough or a deep screw, not two short drills.** A 500 g plough could hold about 90 N on the Moon if it digs as deep as in beach sand, but only 19 to 24 N if it stops half way, and 8 to 12 N on a soft spot. **Nobody knows which.** That is the question worth testing.
- **It is not a new idea.** A university and a NASA centre built a launcher with a plough and tested it in 2025 on simulated Moon soil. Their rover climbed 15 degrees alone and 17 degrees with the anchor [1]. A gain of 2 degrees: useful, not a miracle.
- **A student can test the open question on a kitchen table** with a model 6 times smaller (section 3).

![Rover on a slope with a plough](img/render_slope.jpg)

## 1. The need: what really stopped rovers

| What happened | Real problem | Would an anchor have helped? |
|---|---|---|
| Spirit, Mars, 2009 to 2010: broke through a crust into soft sand and never got out [2] | One of six wheels was dead, a second failed later, winter took the power | **Maybe.** Dug in to the hubs, wheels not turning, its 185 kg [3] need about 690 N (taken as its whole weight there). That is a plough of 3 to 6 kg (calculated), not 0.5 kg |
| Opportunity, Mars, 2005: nearly five weeks in a dune, 192 m of wheel turning [4] | All six wheels dug in | **Cannot be told** ([why](../../report/WHAT_IS_IT_FOR.md)). It got out alone, by patience |
| Opportunity, 2016, slope of 32 degrees: wheels turned for 20 m, rover moved 9 cm, third try, target given up [5] | Too steep for wheels | **The best case.** A few centimetres were missing. But the soil may be too thin for an anchor |
| Curiosity, 2015: too much slip in three of four drives, new route [6] | Sand ripples | **No.** Driving round was cheaper, and it is a very heavy rover |
| Lunokhod 2, Moon, 1973: wheels sank over 20 cm near a crater [7]. It failed after its lid touched a crater wall and soil got onto its radiators [8] | Dust and heat | **No.** An anchor that throws up dust could even do harm |
| Moon car, Apollo 15: spun its wheels in loose soil [7] | Soft spot | Free within a minute: the crew later said they backed out, the Moon handbook says they moved it by hand. It adds: then "a winch and another vehicle come in handy" [7] |

**Where people want to go next is steeper.** The walls of Shackleton crater slope 30.5 degrees on average [9]. The VIPER rover is made for 15 degrees, and 25 to 30 only when it must [10]. Pits and caves are vertical: there you need an anchor you can trust with the whole rover. Axel and DuAxel do that with a second half that stays on top as the anchor [11], and a Moon pit plan uses the lander [12]. **A thrown plough must never carry a hanging rover.**

## 2. The physics

**Soil values used**

| | Cohesion | Friction angle | Density | Gravity |
|---|---|---|---|---|
| Moon, top 15 cm [7] | 0.52 kPa (0.44 to 0.62) | 42 degrees | 1.50 g/cm3 | 1.62 m/s2 |
| Moon, average of the top 30 cm [7] | 0.90 kPa | 46 | 1.58 | |
| Moon, soft spot [7], density guessed low | 0.17 kPa | 35 | 1.40 | |
| Mars, usual, wheel trenches: 0 to 2 kPa, 30 to 37 degrees [13] | 1.0 kPa | 34 | 1.50 (guess) | 3.71 m/s2 |
| Mars, crust under a lander: 5.8 kPa (2 to 15) [14] | 5.8 kPa | 34 (guess) | 1.60 (guess) | |

**Holding force, two methods.** For ploughs: (1) the wedge of soil that must be pushed up, (2) the 75 N that others MEASURED in dry sand with 250 g [1] (average of five level pulls, 58 to 90 N), scaled by size, soil weight and cohesion. For the dart: the full balance of forces with the wedge, against a hand balance with a pile formula. For the screw: two pile formulas.

| Hold in N, method 1 / 2 | Earth, dry sand | Mars, usual | Moon, usual | Moon, soft spot |
|---|---|---|---|---|
| Present dart | 4 / 9 | 9 / 11 | **5 / 6** | 2 / 3 |
| Plough 500 g, 20 cm deep | 150 / 150 (scaled from the measured 75) | 130 / 200 | **91 / 90** | 36 / 45 |
| Same plough, only 10 cm deep | 25 / 27 | 33 / 60 | **19 / 24** | 8 / 12 |
| Screw, 45 mm thread, 30 cm deep | 128 / 110 | 220 / 60 | **530 / 50** | 52 / 20 |
| **Needed: 20 kg rover. First number: soft 20 degree slope, wheels turn slowly (0.3 of the weight, a guess). Second: dug in to the hubs on the level, wheels locked (1.0)** | 122 to 196 | 46 to 74 | **20 to 32** | 20 to 32 |

![Hold against need](img/hold.png)

**What the wheels do counts most** (corrected on 24 December, before it said "freely rolling wheels" over both numbers). In dry sand on Earth others measured a locked wheel at 0.7 to 0.97 of its weight, one that turns a little too slowly at 0.27 to 0.37, one that rolls along without a motor at about 0.12 to 0.15, and one that turns faster than the line comes in needs nothing ([table](../which_way/WHEELS_MEASURED.md)). All of these stood quite shallow. For a small rover dug in to its axles with locked wheels our own newer sum says 1.3 times the weight (0.8 to 2.3, from guesses, [sources](../../report/HOW_HARD_SOURCES.md)): that would be 42 N (26 to 75) on the Moon in place of 32. Whether these shares hold on the Moon, nobody has measured. The answer does not change: the dart is far too weak, and the plough is enough only if it digs in fully.

What this says:

- **Cohesion does the work.** On the Moon it carries about 74 % of the hold of a 10 cm plate. On a cohesive soil the anchor also loses less on a slope: pulled down 20 degrees it keeps about 95 %, in dry Earth sand 74 % (calculated).
- **Depth pays more than on Earth**, because Moon soil gets firmer quickly. Below 10 to 15 cm it is packed hard. An Apollo drill got stuck in it because the soil from the hole had nowhere to go [7]. So a screw must be a real auger that clears its hole.
- **Pressing in does not work.** A 10 mm rod needs about 67 N to go 10 cm deep (from a published Moon soil rule [15]). A 20 kg rover weighs 32 N there.
- **Weak point:** the 20 cm depth is worked back from the 75 N. Its makers did not state one.
- **Flight tests agree on the direction:** in an aircraft with low gravity, the strength of Moon soil simulant hardly changed, while that of clean sand changed a lot [16].

**Throwing is easy.** The present launcher (7.3 m/s) would throw up to 32 m on the Moon and up to 14 m on Mars, against about 5 m here (best angle, without the drag of the line; a line that brakes all the way takes much more on the Moon, because the flight lasts about five times as long). For 10 m on the Moon 4 m/s and 4 J are enough. The kick pushes a 20 kg rover back at 0.07 m/s, a few millimetres. But without air nothing turns the anchor in flight, so fins are useless. It must work in whatever way it lands: the measured plough rolls upright by its heavy tip [1], and that turning also gets slower with less weight.

**Cold, vacuum, dust.** The Moon's equator goes from 95 to 390 K (minus 178 to plus 117 C) [17]. Gears of metallic glass ran without heating at about minus 173 C [18]. A Mars rover battery was kept between about minus 20 and plus 35 C [19], so ours must stay in the rover's warm box. The dust is glassy and wears lines [12].

## 3. The concept, for a 20 kg rover

![Five steps](img/steps.png)

**Mass (all GUESSED):** plough 0.50 kg, thrower with springs and catch 0.45, winch motor with gears 0.45, drum and 15 m line 0.20, hinge and low roller 0.20, heaters, sensors, wires 0.15, dust covers 0.15. Sum 2.1 kg, **with 25 % reserve 2.6 kg, or 13 % of the rover.** That is a lot: a mission would weigh it against an instrument.

**Energy for one rescue (CALCULATED from guessed efficiencies): about 7 Wh.** Warming the winch motor 4.4, computer and cameras for 15 minutes 2.5, pulling 0.3, throwing 0.003. **Heat costs more than force.** So throw when the parts are warm.

| Plastic or part today | What replaces it (general engineering knowledge if no link) |
|---|---|
| PLA, PETG, carbon filled nylon frame | aluminium or titanium. Plastics get brittle, give off gas and creep when hot |
| Soft rubber-like bumpers | crushable metal honeycomb or a flat metal spring |
| Steel springs | titanium or stainless springs, tested cold. Ordinary spring steel can get brittle |
| Dyneema line | aramid or Vectran type line with a cover. Dyneema creeps when hot |
| Greased gear motors | dry lubricant or metallic glass gears [18], sealed against dust, brushless motor |
| Battery, radio, four motors in the dart | nothing. The plough has none. That is its best point |

**What fails first (my order):** 1. The plough skates or stops half way. 2. It lands behind a stone or on rock. 3. Dust in the drum and the catch. 4. The line tangles or wears. 5. The motor is too cold. 6. A second throw is needed and the rover has turned.

![Plough in the ground, cut open](img/render_cut.jpg)

**What a student can test**

1. **The small model (my first choice).** If the soil has the same density and stickiness, a model 9.81 / 1.62 = **6 times smaller** behaves on Earth like the big one on the Moon. Forces are 37 times smaller, the mass 222 times. A 500 g plough becomes 2.3 g and 17 mm wide (the printed one weighs only 0.7 g). It must hold about 2.2 N if it digs in fully (the dish has no firmer layer below, so 78 N on the Moon and not 90), 0.6 N if it stops half way. **The kit is ready: `table_test/`.** Its first choice of powder is fine sand made a little damp, then flour (table in `table_test/TABLE_TEST.md`; an older version named crushed basalt, which has to be bought). The kit shows how to find the right one with a small column. Dry clean sand is **wrong** here, it has no stickiness. For Mars the model is 2.6 times smaller.
2. **Does it dig?** 10 pulls each in loose and in packed dust. Note depth and force. **Stop rule:** if it digs in fewer than 7 of 10 pulls, drop the thrown plough and take the screw that the rover sets first.
3. **Cohesion or not?** The same plough in dry sand and in the damp sand or flour of point 1.
4. **Light rover:** a rig with a counterweight that takes 5/6 of the weight of a rover. Warning: it makes the rover light but not the soil, so results look too good [20].
5. **Cold:** line, spring and motor in dry ice (minus 78 C), only with an adult, gloves and fresh air. None of these needs a vacuum.

The picture of the model is in JUDGE_SUMMARY.md.

## 4. Fair comparison (my judgement, facts linked)

| | Good | Bad | Best when |
|---|---|---|---|
| **Careful driving**, slip check, stop early | no extra mass, used every day [6] | some places are never reached | **always first** |
| **Inching** (wheels pushed and pulled) | 30 to 40 % more thrust than rolling and it freed a nearly stuck rover, MEASURED [21]. Only two extra motors | needs a chassis that moves | soft level ground. **Better than ours there** |
| **Screw legs or active legs** | a test rover with active legs did 35 degrees on loose soil [22]. For screw legs I found no slope test | complex | a new rover from the start |
| **Tether from a lander or DuAxel** | carries the full weight, brings power and data [11] | must start at the top edge, big | cliffs, pits, caves. **Ours must not be used there** |
| **Second rover** | can also look and carry | two missions' cost | large teams of robots |
| **Screw set by our rover before the risk** | hold is tested first, goes deep | only brings it back | going **down** into a crater and back up |
| **Thrown anchor** | works when already stuck, reaches uphill, repeats | may not dig in, needs loose soil, 13 % of the mass | a **small rover, soft slope of 15 to 25 degrees, no lander near, the last few metres** |

So: careful driving first, inching second, an anchor third. Of the two anchors I would take the screw for planned trips into a crater, and the plough only for rescue.

## 5. Calls and challenges in 2027 (pages opened on 23 December 2026)

| What | Dates | A school student in Australia? |
|---|---|---|
| [NASA rover challenge, HERC](https://www.nasa.gov/herc) | final 22 to 24 April 2027. **Proposals closed 17 September 2026** | **Yes**, any international high school, ages 14 to 19, with a remote controlled class. Next chance: the call for 2028, probably August 2027 (guess) |
| [Space Settlement Design Competition](https://spaceset.org/) | entry for the world round by [15 January 2027](https://www.bilimsenligi.com/issdc-2027-registration-deadline-world-finals.html), US$50 (third party page, ask the organiser) | **Yes**, any high school in the world. A paper design, no hardware |
| [Australian Rover Challenge](https://adelaide.edu.au/about/events/2027/australian-rover-challenge/) | 18 to 21 March 2027, Roseworthy. Registration closed | University teams. Good place to **meet rover teams** |
| [University Rover Challenge](https://urc.marssociety.org/home/team-info) | 2 to 5 June 2027. Registration closed | University teams, at least three Australian ones are on the 2027 list |
| [Alpine Rover Challenge](https://alpinerover.ch/) | 2 to 6 June 2027, Davos. **Closes 31 December 2026** | Student and research teams. Page does not settle school teams: ask |
| [Moon Base Challenge](https://www.nasa.gov/news-release/nasa-announces-1-million-to-students-for-moon-base-challenge/) | register by 25 January 2027. Has a "surface mobility" class | **No**, teams at US schools only |
| [Lunabotics](https://www.nasa.gov/learning-resources/lunabotics-challenge/) | 24 to 27 May 2027 | **No**, US institutions only |
| [Moon Camp](https://mooncampchallenge.org/) | to July 2027, up to 19 years | Probably **no** (ESA countries and Canada, read only in a search result) |
| [ESA open ideas](https://www.esa.int/Enabling_Support/Preparing_for_the_Future/Discovery_and_Preparation/OSIP_Open_Discovery_Ideas_Channel_all_you_need_to_know) | always open | Any nationality, but the host company or institute must be in a member or cooperating state |

**Open problem that fits:** in NASA's ranked list of 2024, "Robotic Mobility for Robust, Repeatable Access To and Through Extreme Terrain" is number 75 of nearly 200 [23]. So it is wanted, but not at the top. Australia's own rover, planned for 2030, will have [test models in 2027](https://spaceanddefense.io/new-roo-ver-model-unveiled-ahead-of-australias-planned-2030-moon-mission/).

## 6. What I could not check

Whether a plough digs in on the Moon. How the soil is in shadowed craters, where nobody has measured it. The abrasion of the line. The values for Mars [13] come from the summary of the paper in search results; the paper itself was closed to me. The formulas for the screw differ by a factor of 10 on the Moon, so its number means little. All masses are guesses.

**Run the sums:** `cd src; python hold.py; python flight.py; python figures.py` (numpy, scipy, matplotlib). Pictures: `python scene.py slope` and `python scene.py cut` (pip bpy).

## Sources

[1] [Launched plough, 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf). [2] [Spirit stays](https://www.jpl.nasa.gov/news/nasas-mars-rover-spirit-starts-a-new-chapter). [3] [Spirit, facts](https://science.nasa.gov/mission/mer-spirit/). [4] [Opportunity in the dune](https://news.cornell.edu/stories/2005/06/lucky-spirit-and-even-luckier-opportunity-continue-their-odyssey-drama-and-discovery). [5] [Steepest slope](https://www.jpl.nasa.gov/news/rover-takes-on-steepest-slope-ever-tried-on-mars). [6] [Curiosity, new route](https://www.jpl.nasa.gov/news/nasas-curiosity-rover-adjusts-route-up-martian-mountain). [7] [Lunar Sourcebook, chapter 9](https://www.lpi.usra.edu/publications/books/lunar_sourcebook/pdf/Chapter09.pdf), tables 9.12 and 9.14, trafficability part. [8] [Lunokhod 2](https://www.lroc.asu.edu/images/699). [9] [Shackleton crater](https://ntrs.nasa.gov/api/citations/20120013758/downloads/20120013758.pdf), table 1. [10] [VIPER](https://science.nasa.gov/mission/viper/lunar-operations/). [11] [DuAxel](https://www.jpl.nasa.gov/news/this-transforming-rover-can-explore-the-toughest-terrain). [12] [Tether for a Moon pit](https://ntrs.nasa.gov/citations/20210012162). [13] [Mars wheel trenches, entry only](https://earthref.org/ERR/132524). [14] [Soil under InSight](https://pmc.ncbi.nlm.nih.gov/articles/PMC9734249). [15] [Moon soil rule, 2023](https://ntrs.nasa.gov/api/citations/20220018853/downloads/LPSC%202023%20Abstract_Connolly_Carrier_v2.pdf). [16] [Low gravity flights](https://www.jstage.jst.go.jp/article/sandf/49/1/49_1_115/_article). [17] [Moon facts](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html). [18] [Cold gear motors](https://www.nasa.gov/directorates/stmd/nasa-integrates-gear-motors-for-robotic-arm-on-future-lunar-missions). [19] [Mars battery](https://www.nasa.gov/wp-content/uploads/2024/01/battery-system-design-testing-and-operation-for-the-mars-perseverance-rover-and-ingenuity-helicopter.pdf). [20] [Light rovers on Earth look too good](https://ntrs.nasa.gov/api/citations/20250001809/downloads/main-20250215.pdf). [21] [Inching](https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf). [22] [ERNEST](https://www.jpl.nasa.gov/site/research/media/posters/2024/R22016p.pdf). [23] [NASA list 2024](https://www.nasa.gov/wp-content/uploads/2024/07/civil-space-shortfall-ranking-july-2024.pdf).
