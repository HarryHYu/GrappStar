# In which ground do rovers really get stuck?

24 December 2026. Cases are from pages I opened. **Measured** = by the people in the source. **Calculated / guessed** = mine. Sums: `pull.py`.

> **Corrected on 24 December 2026.** The first version said that a 10 kg rover dug in to its axles in loose sand needs **56 N** (0.57 times its weight). **Withdrawn.** That rested on one car pulled out with a jerk. Two teams found it independently, and I checked it in the paper they named. **Wheels that do not turn: about 118 N (78 to 206). Wheels that turn slowly: about 30 N (0 to 80).** Sections 1, 4 and 5 are changed. The cases and shares are not.

## 1. For the student, in plain words

- **On the Moon, on Mars and on dunes: loose sand.** All 8 such cases here, from a 4.7 kg student rover to a Moon car. That is the ground where a light thrown anchor can work on paper.
- **On Earth away from dunes: mostly not sand.** In my 14 other cases there is none in loose sand. It is snow, wet grass, mud, a hill, a rock, a grate. A light anchor does little or nothing there.
- **So "it does not hold in a lawn" is no loss for a planetary rover. It is a loss for a garden, farm or delivery robot.** Choose the first and say so.
- **The trap may be loose while the ground round it is firm.** This speaks against us, and I had not expected it. Spirit's left wheels sat in soft sand in a small hidden crater, its right wheels on firmer ground [1]. Opportunity's sand ripple was only 2.5 m wide [2]. An anchor thrown 4 to 5 m can fly over the soft place and land where it does not bite.

**Make the anchor for:** dry, loose sand, with a rover of **about 4 kg if its wheels are dead, and perhaps 7 to 19 kg if its wheels turn slowly** while the winch pulls. (19 kg if the middle of our guess is right, 9 kg if two numbers of others are.) Not for lawn, clay, snow or rock.

**First rule of every rescue: turn the wheels slowly while the winch pulls.** About as fast as the line comes in (4 to 8 cm a second at the rim), never fast: spinning wheels dig the rover deeper. If the motors cannot turn, let the wheels roll free if that is possible.
- That it helps against locked wheels: fairly sure, about 85 %. On loose test soil a driving rover pushed itself with 25 to 27 % of its weight (measured [31]), while a locked wheel *cost* 50 to 97 % (measured in three laboratories). And Opportunity came out by its own slowly turning wheels.
- That it cuts the pull to about a quarter: not sure, about 40 %. Nobody we found has measured it on a dug in rover.
- **Against it:** Spirit's wheels turned too, and it never got out.

**The first real test** (a beach or a big sandpit, luggage scale, no launcher, no spring):
1. **What is needed?** Push a rover or a box on wheels with a known weight into loose sand up to its axles. Pull it out slowly, level, at least 40 cm far: 5 times with **locked** and 5 times with **free** wheels. Write down the highest number and the one at the end. The ready sheet is [SAND_DAY.md](SAND_DAY.md).
2. **What does the anchor hold?** Lay it on the same sand, pull it level and slowly for 1.2 m, 10 times. Write the pull at 5, 30, 60 and 120 cm.
3. **The unkind half:** the same 10 pulls on firm ground next to the soft place: damp, trodden sand, and sand with a dry crust.

It works if number 2 beats number 1 by the rule on the sheet: in all 5 rounds, and 1.5 times or more in the middle one. (Here stood "8 of 10 pulls"; the sheet is newer.) If step 3 fails, the anchor needs a place chosen by a camera, not a longer throw.

**A sentence for the judges that is true:** *"Mars rovers have been trapped in loose sand: Opportunity lost almost six weeks in one ripple, and Spirit never got out. Our anchor is meant for that kind of ground. By our sums it does not hold in a firm lawn, and in sand we still have to test it."*

**Do not say:** "rovers mostly get stuck in sand" (true only for the space and dune cases I found), "our anchor would have saved Spirit" (nobody knows what lay 4 m ahead of it), or "it works in any soil".

## 2. The cases

"Stuck" cases are numbered. A dash means: not in the source.

| | Who, mass | Ground | Slope | How it got free | Source |
|---|---|---|---|---|---|
| | **Loose sand or regolith** | | | | |
| 1 | Mars rover Spirit 2009, 174 kg | soft sulfate sand under a hard crust, in a hidden small crater | about 10° | months of tests and drives, **never freed** | [1] [3] [4] [5] |
| 2 | Mars rover Opportunity 2005, 174 kg | soft ripple 0.3 m high, 2.5 m wide; wheels over 10 cm deep | - | own wheels, over 5 weeks. Told to drive 10 m, it moved 5 cm | [2] [6] |
| 3 | Opportunity 2006 | "unexpectedly deep and very fine-grained ripple" | - | own wheels, free by day 9 | [7] |
| 4 | Lunokhod 2, 1973 | sank to the wheel hubs in loose rock, several times | - | drove on | [8] |
| 5 | Apollo 15 car, 1971 | soft loose soil, wheels spun | - | **backed out within a minute; one report says moved by hand** | [9] |
| 6 | Wheeled test rover, White Sands dunes | loose gypsum sand | route under 15° | with a soil map it avoided the place | [10] |
| 7 | Student rover, 4.7 kg | sand-like test surface: wheels dug a hole | - | not said: stronger motors were wanted, but there was no money and no time | [11] |
| 8 | Student rover, Great Sand Dunes | stuck in sand, one side's motors dead | - | new motor and batteries | [12] |
| | **Soft wet soil** | | | | |
| 9 | Farm robot, Italy 2019 | field too muddy after heavy rain | - | not said | [13] |
| 10 | Delivery robot, Berkeley | mud in a plant bed | - | **lifted by a student** | [14] |
| | **Firm ground: slope, grass, obstacle** | | | | |
| 11 | Grass cutting robot, 2.9 kg | wheels buried in grass | up to 45° | spikes on the wheels | [15] |
| 12, 13 | Two robot cars, desert race 2004 | embankment | steep | out of the race | [16] |
| 14 | Robot car, same race | a rock | - | out | [16] |
| 15 | Robot car, same race | steep hill | steep | out | [16] |
| 16 | Delivery robot, Pittsburgh | wheel in a grate | - | by a person | [17] |
| 17 | Delivery robot, Los Angeles | a planter | - | - | [18] |
| | **Snow** | | | | |
| 18 | Forest robot on tracks, Canada | fresh snow up to the belly, **62 partial stops** | mostly uphill | rocking back and forth | [19] |
| 19 | Same kind of robot, earlier study | 0.7 m of snow, belly on the snow | - | - | [20] |
| 20 | Polar robot Yeti, 81 kg | a basin of soft snow | - | - | [20] [21] |
| 21 | Polar robot, 90 kg | soft snow, now and then | - | - | [22] |
| 22 | Delivery robots, Madison | snow | - | **pushed by students** | [23] |

**Near misses and other facts, not counted**
- Curiosity 2014: up to nearly 80 % slip in Hidden Valley sand, turned back. The writer stresses that it was never in danger of getting stuck [24].
- **Against "mud always traps":** a wheeled Husky robot survived several field trials on mud ponds of an oil sands mine [25].
- **Against us, probably the biggest group of all:** robot lawn mowers. A large maker's help page for "wheels turn, mower does not move" names wet grass and too steep a slope as its first two causes [26]. Another maker adds sticky mud [27]. No numbers of cases.
- Cars and tractors as a comparison: one farm writer says tractors sink in wet spots that look like the rest of the field [28]. Two cars, bogged on purpose in sand, were pulled out with 1605 and 1975 kg on a load cell, **measured** [29].
- Student contests: the big desert contest in Utah allows 50 kg a set-up and 70 kg in all, and promises natural ground "from flat to steep slopes with loose soil". **That speaks for us.** Exact slopes are not given. A repair stop in a run costs 20 % [30].

## 3. Shares, and why not to trust them

| Ground | All 22 cases | Space, dunes, sand tests (8) | Everywhere else (14) |
|---|---|---|---|
| Loose sand or regolith | 8 = 36 % | 8 | **0** |
| Soft wet soil | 2 = 9 % | 0 | 2 |
| Firm ground, slope, obstacle | 7 = 32 % | 0 | 7 |
| Snow | 5 = 23 % | 0 | 5 |

**These are shares of what I found, not of what happens.** Space rovers are written about for years, a farm robot in mud gets one line. I searched for sand and for snow by name. Three delivery robots stand for thousands. One line can hide 62 stops. If I count each event, snow leads by far. **The split between "space and dunes" and "elsewhere" is the only result I would lean on.** Wet clay by name: no case found, so its danger is open, not small.

## 4. What pull is needed

**P = m x g x (R x cos b + sin b)**, with m = mass, g = 9.81, b = slope, R = drag as a share of the weight. Line along the slope. In N; in brackets low to high R. The launcher's mass comes on top. On Mars the same rover weighs about 0.38 of this.

| Ground | R used | 2 kg | 10 kg | 30 kg | 60 kg |
|---|---|---|---|---|---|
| **Loose sand, dug in, level, wheels DEAD** | 1.6 to 1.0, small rovers more (0.8 to 3) | 31 (18 to 59) | **118 (78 to 206)** | 294 (235 to 530) | 589 (471 to 1059) |
| **Same, wheels TURNING slowly** | 0.3 (0 to 0.8) | 6 (0 to 16) | **29 (0 to 78)** | 88 (0 to 235) | 177 (0 to 471) |
| 15° uphill, DEAD | as above | 35 (23 to 62) | 139 (101 to 224) | 360 (304 to 588) | 721 (607 to 1176) |
| 15° uphill, TURNING | as above | 11 (5 to 20) | 54 (25 to 101) | 161 (76 to 304) | 323 (152 to 607) |
| *Withdrawn 24 Dec: level, "wheels dead"* | *0.57 (0.3 to 1.0)* | *11 (6 to 20)* | *56 (29 to 98)* | *168 (88 to 294)* | *336 (177 to 589)* |
| Wet soft soil, down to the axles | 1.0 (0.5 to 2.0) | 20 (10 to 39) | 98 (49 to 196) | 294 (147 to 589) | 589 (294 to 1177) |
| Firm wet grass, 20° uphill, wheels roll | 0.1 (0.05 to 0.2) | 9 (8 to 10) | 43 (38 to 52) | 128 (114 to 156) | 257 (229 to 312) |
| Same, wheels dead | 0.5 (0.3 to 0.8) | 16 (12 to 21) | 80 (61 to 107) | 239 (184 to 322) | 478 (367 to 644) |
| Snow, belly on it | 0.4 (0.21 to 0.8) | 8 (4 to 16) | 39 (21 to 78) | 118 (62 to 235) | 235 (124 to 471) |

**Where R comes from**
- **Sand, dead wheels:** one **locked** wheel, 17 cm high and 4 cm wide, dragged slowly through dry silica sand: 7, 11, 15 and 24 N under 0.8, 1.3, 1.7 and 2.5 kg. That is **0.84 to 0.97 times its weight (measured** [33], read off its figures by me). It had sunk only 2 to 4.5 cm. **Two other laboratories needed less: 0.71 to 0.82 and 0.51 to 0.68** ([table](../../report/pull_to_weight/README.md)). So the low end of every line "wheels DEAD" above may be 0.5 of the weight and not 0.8: 10 kg from about 50 N, not 78 ([sum](locked_from_half.txt)). **Dug in to the axles needs more.** How much more is calculated: [PULL_SECOND_OPINION.md](PULL_SECOND_OPINION.md). I took its numbers. For 60 kg I used the share of 30 kg, a guess.
- **The sentence to use:** "With wheels that do not turn, a small rover in dry sand needs roughly 0.5 to 1.2 times its weight. One wheel alone was measured at 0.5 to 0.97 in three laboratories. A whole small rover: nobody, as far as we found." Dug in to the axles it can be more, that is why the table goes higher: our sums say up to about 2, never measured.
- **Why not simply 0.9:** that was one wheel in fresh sand. Four wheels run in two tracks, and nobody we found has measured the second locked wheel in the track of the first. A whole NASA rover of 400 kg that held itself with two standing wheels pulled 33 to 37 % of its weight (**measured** [34]). Add 2.5 % for rolling its other axle and divide by the half of the weight that stood on the standing wheels: **0.71 to 0.79 of their load (calculated,** I redid the sum). Two weak spots: the half is assumed, and those wheels were still holding, not dragged along, and not dug in. So it is more a lower end.
- **Sand, turning wheels:** mostly judgement, from the same page. No measurement on a dug in rover. **Careful: 0.6.** Two numbers of others lie above our middle: 0.57 (a car pulled out with a jerk while its driver drove) and 0.6 (an army rule, for tracks in mud, not for wheels). Single wheels in laboratories lie at our middle or under it. All of them: [PULL_TO_WEIGHT.md](../../report/PULL_TO_WEIGHT.md).
- **The old 0.57:** one car bogged on purpose, 1605 kg of pull for about 2840 kg [29]. A jerk with a stretchy rope, the weight an estimate, and its driver **drove forward** at that moment (the [same magazine in 2025](https://unsealed4x4.com.au/the-science-of-sand-driving-in-your-4wd/)). So it is a number for a car **with** its own drive. *Corrected on 24 December: here stood that nobody says so.* My mistake was to call it "wheels dead".
- For scale: a cart rolling freely on a loose test soil needed only 0.05 (**measured**) [31]. Being dug in is what costs.
- Snow 0.21: polar robot driving in soft snow (**measured**) [21]. Wet soil: a rule of thumb for trucks, no measurement [32]. All other values are guessed. **Wet soil and snow may have the same mistake in them:** nobody has checked them for locked wheels.

**What a pull can free in level loose sand, dug in to the axles:**

| Pull | Wheels dead | Wheels turning slowly | Careful, at 0.6 of the weight |
|---|---|---|---|
| 40 N, today's limit in the program | 3 kg (1 to 5) | 14 kg (5 or more) | 7 kg |
| **55 N, our scoop** (30 to 90 N, simulated) | **4 kg (2 to 7)** | **19 kg (7 or more)** | **9 kg** |
| 75 N, the rival plough (measured by its makers in dry beach sand after 60 cm of dragging) | 6 kg (3 to 10) | 26 kg (10 or more) | 13 kg |
| 150 N | 13 kg (7 to 19) | 51 kg (19 or more) | 25 kg |

*Withdrawn on 24 December: 7, 13 and 27 kg for 40, 75 and 150 N.* The mass is everything that moves, launcher included. **A 60 kg rover with dead wheels is out of reach** for any anchor in our plans.

On wet grass the need is smaller (43 N for 10 kg if the wheels roll, 80 N if they are dead), but our sums give a light scoop only about 4 to 6 N in a firm lawn. On that ground the anchor fails, not the winch.

## 5. What this changes

1. The story: "for loose sand, for small rovers whose wheels still turn", not "for the garden".
2. The test ground: beach or sandpit before lawn.
3. **The winch and the wheels must work together.** By our sums that helps more than a better anchor. The program does not do it yet.
4. Two new questions for the anchor teams: does it go through a **crust**, and does it bite on **firm sand beside the trap**?
5. In 3 of the 22 cases a person simply freed the machine by hand (4 if the Apollo 15 car was moved by hand after all). An anchor is worth its weight only where nobody can walk to the rover.

**Not opened, so not used:** two JPL news pages (they refuse programs) and the army recovery manual (link dead). Their facts are taken from other pages.

## Sources (all opened when this page was written; [6] and [33] are closed to programs since)

[1] [Spirit press briefing](https://www.planetary.org/articles/2204) [2] [Purgatory Dune](https://science.nasa.gov/photojournal/looking-back-at-purgatory-dune) [3] [Spirit test bed](https://www.space.com/6966-robot-spins-wheels-save-stuck-rover-mars.html) [4] [Spirit stays](https://www.scientificamerican.com/article/spirit-rover-stationary/) [5] [mass of the Mars rovers](https://crobots.engineering.dartmouth.edu/papers/Crobots_Frontiers.pdf) [6] [radio report](https://www.npr.org/2005/06/06/4682788/mars-rover-is-freed-from-red-planet-trap) [7] [Jammerbugt](https://science.nasa.gov/photojournal/peering-at-pesky-jammerbugt) [8] [Lunokhod](https://oasi.org.uk/Misc/Lunokhod.php) [9] [Moon car performance](https://nasa.gov/wp-content/uploads/static/history/alsj/WOTM/WOTM-LRVPerformance.html) [10] [scout and rover, 2026](https://arxiv.org/pdf/2602.18688) [11] [dunes contest A](https://www.colorado.edu/center/spacegrant/media/1243) [12] [dunes contest B](https://www.colorado.edu/center/spacegrant/media/452) [13] [farm robot](https://pantheon.ing.uniroma3.it/news/276-july-the-ground-robot-is-on-the-field.html) [14] [rescued by humans](https://www.warehouseautomation.ca/news-notes-1/2021/2/1/who-comes-to-the-rescue-of-stranded-robots-humans-6ywas) [15] [grass robot](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9823410/fullTextXML) [16] [desert race](https://en.wikipedia.org/wiki/DARPA_Grand_Challenge_(2004)) [17] [sidewalk robots](https://www.cmu.edu/news/stories/archives/2024/june/robots-could-clear-snow-assist-at-crosswalks-monitor-sidewalks-for-traffic) [18] [incident 519](https://incidentdatabase.ai/cite/519) [19] [one year in a forest](https://arxiv.org/pdf/2608.27628) [20] [subarctic forest](https://arxiv.org/pdf/2111.13981) [21] [polar robots](https://sundowner.colorado.edu/seefeldt/ptc-2005_2016/2013_pdf/PTC_2013_Lever.pdf) [22] [detecting it early](https://par.nsf.gov/servlets/purl/10387711) [23] [campus snow](https://www.dailycardinal.com/article/2023/03/starship-food-delivery-robots-persevere-through-winter) [24] [Hidden Valley](https://planetary.org/articles/08221405-curiosity-update-sols-697-726) [25] [Husky on mud ponds](https://clearpathrobotics.com/blog/2014/10/alberta-tailings-husky/) [26] [mower help page](https://www.husqvarna.com/au/support/no-drive-automower-error-message-ka-01452/) [27] [mower maker 2](https://navimow.com/blogs/navimow-academy/why-does-my-robot-lawn-mower-keep-getting-stuck) [28] [stuck tractors](https://www.farmcollector.com/farm-life/stuck-tractors-zmcz19novzhur/) [29] [load cell test](https://unsealed4x4.com.au/the-recovery-special/) [30] [contest questions](https://sites.google.com/a/marssociety.org/urc/home/requirements-guidelines/qa) [31] [push-pull driving](https://ntrs.nasa.gov/citations/20150000897) [32] [recovery forces](https://www.4wdingaustralia.com/4x4/4wd-recoveries-guide-to-forces-and-sizing-recovery-gear/) [33] [one locked wheel in dry sand, 2020](https://link.springer.com/article/10.1186/s40648-020-00183-0) [34] [push-pull rover, NASA report](https://ntrs.nasa.gov/citations/20150000897), the same tests as [31]
