# GrappStar: a thrown anchor that screws itself into the ground

Engineering report. A design study of a small rover recovery system, before field tests. State of 24 December 2026.

> **Read this first.** No complete system has been built. No shot has ever been fired. No drill of the dart has been in soil. So every number for distance, turning upright and holding force in this report comes from a calculation or a simulation. Section 10 lists the few things that were built and measured. Most of the drawings, sums and texts were made by an AI tool under the direction of one student (section 14). Where it says "we read" or "we calculated", the AI tool did the reading or the sum. This is a draft: two gaps marked [GAP] wait for the student's photos and own words.

> **What changed on 29 December 2026.** A newer sum (the study where_it_helps) for rovers of 5 to 10 kg in dry sand says that a light anchor, which is not built, could get about 14 to 17 more of 100 out, after stopping early and backing out, and only with the wheels turning slowly. For the machines that are drawn the answer stays no. The drill numbers now say what they rest on: how hard the first 5 cm are. All calculated from guesses, nothing tested.

<!-- contents -->

## Summary

**The answer today: most likely, build none of our machines.** For a rover of 3 kg we put all our guesses into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is a scoop that a person lays out by hand before the crossing, and in 10 a small screw that is also set before. Nothing thrown is among them: neither the dart nor the scoop. These are guesses, not measured chances. An "imagined place" is one draw of all the guessed numbers at once. "Worth building" means that it would pass our own strict test marks: in about half of the 58 the scoop or the screw might still have held, by the same sum. By our sums good wheels help more than any of the machines (section 8).

**What we wanted.** A stuck small rover should throw an anchor on a line and wind itself out. The anchor, a dart of 160 mm, should turn itself upright, screw two drills into the ground, and later unscrew itself and come home.

**What we calculated.**

| Question | The sums say | What speaks against it |
|---|---|---|
| How far does it fly? | 1.7, 3.5 and 4.8 m with 1, 2 and 3 springs | the springs were never weighed |
| Does it turn upright? | on smooth ground, level or sloping by up to 15 degrees, in soil that lets the drills in: after 1409 or 1410 of 1410 simulated landings (one landing on a slope hangs on the last digits) | in the same simulation only 45 of 60 on bumps of 20 mm and 42 of 90 in furrows |
| Do the drills get in? | In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested. | nobody has tried one drill yet |
| How hard in settled, moist garden soil? | **2 or 10 N** (newtons; 10 N is about the weight of a litre of water) at the depth the drills reach, by two sums (two separate calculations) [S52] | about 38 N, 20 to 60 N is likely, only if something presses them in all the way |
| How hard in dry sand? | about 6 N, 3 to 14 N is likely, calculated, only if the drills get in | a plough of the same mass was **measured** at 75 N by others |
| Does the rover stay on its wheels? | a 5 kg rover with our launcher on top would tip onto its nose at 27 N | the line would leave 55 cm above the ground |
| Do our guesses fit pulls that others measured? | for our test sticks in dry sand yes | settled soil hardly tested, firm lawn and damp sand do not fit, the dart was not compared (section 7.5) |

**Where further runs of the AI tool found mistakes.** Our springs were counted too strong. Our holding force was an input, not a result. Our number for the pull that a stuck rover needs was too low by half, by our newer sums. Section 6 tells the rest, because it is the most useful part of the report.

**What it means.** As drawn, the present machine would weigh about 6 kg empty, about 6.6 kg with battery and dart, and pull from too high up. By our own sums it probably cannot free a small rover from sand. It is a test bench for the idea, not a rescue tool. A plain tent stake 23 cm long, upright in loam, took a sideways (lever) load of 243 N in a test by others, but only 54 N along its own axis; the article does not say how deep it stood [R28]. The sideways load is more than our sums give for any anchor we have drawn.

**What comes first.** Not more design. One drill of the dart turned into the garden by hand, 20 minutes. The small screw the same way, and pulled, one hour. Printed sticks and a screw pulled out of the garden on two mornings. A stuck cart of 5 kg in dry sand on two more, then the scoop and ribs on the wheels. These tests decide which machine is worth building, or that none is. More than 200 guesses for them were written down before the first test.

## 1. What we wanted

Wheels need the ground to push against. In loose sand or on a wet bank they only dig a hole. The Mars rover Opportunity was stuck in a small dune in 2005 for more than five weeks [R12]. Spirit drove into a hidden crater full of soft sand in 2009 and never got out [R13] [R14]. On Earth a driver walks out with a ground anchor and a winch line. A robot often has nobody there to do that.

The student's goals:

| Goal | What it led to |
|---|---|
| Only one motor on the rover side | the direction of the motor picks the job |
| The dart must work however it lands | a leg that turns it upright |
| The pull must never rest on a small motor | arms that press on printed stops |
| The dart must come back and be used again | drills that unscrew, a tail that slides into the launcher |
| Printed on one hobby printer, from parts already in hand | plain screws of one size, no bought gears, a fuse made of printer filament |

**Does anybody need it?** Too late, after most of the design was done, we read 25 public reports of robots that got stuck [S36]. Five were never recovered. But 9 were caught on hard things such as rails and pipes, 5 were in mud, and **only 3 in loose soil**. Those three weigh 40, 104 and 470 kg, too heavy for our anchor. Nobody in these reports asks for a thrown anchor. These are collections, not counts of how often things happen. Mars, the Moon, dunes and sand tests are left out of this list on purpose; they stand in another one [S34]. So it says: around us robots mostly get stuck on other ground than the loose sand that our anchor was drawn for, and there it holds least.

**Not getting stuck is better.** A rover that compares the way its wheels turned with the way it really moved can stop in time. But it must be quick: by our sums a small rover in loose sand can no longer back out after a tenth of a turn of its wheels, or after several. Which of the two depends on how hard its motor pushes [S46]. A program that warns from the camera picture alone exists. It works in made-up clips [S48]. **On real recordings by others it was bad:** a big robot in snow and forest dug itself in. With the real pictures the warning came in time in 1 of 8 cases when the wheel speed was known, and in 0 of 8 with the webcam alone. Half of the dig-ins took under 2.6 seconds [S55]. So the speed of the wheels must be measured. A thrown anchor is a last resort, where nobody can walk.

## 2. What others did

This section rests on web searches in English, not on a professional patent search. A specialist may know more.

**The closest work is the Resettable Land Anchor Launcher of 2025** [R1]. A spring launcher on a rover of half a metre throws a 250 g plough on a line. A winch winds the springs, pulls the rover and brings the plough home. It was built and tested. The hold of 75 N below was measured apart from the throw, by dragging the plough through beach sand. With the anchor the rover climbed a 17 degree slope of artificial Moon soil, without it 15 degrees.

| | The 2025 launcher [R1] | This project |
|---|---|---|
| State | **built and measured** | drawn and calculated |
| Anchor | plough, no motor, no battery | two drills, 4 small motors, battery, electronics |
| Mass of launcher and winch | 543 g | about 6 kg empty (6.6 kg with battery and dart) |
| Hold in dry sand | 75 N on average, 58 to 90 N (read off its figure 9) | about 6 N, 3 to 14 N |
| How that number was made | five level pulls: dragged 60 cm to bury it, then the highest force in up to 60 cm more | calculated pull at which the dart **starts** to move |

The two forces are not made in the same way. Still, in dry sand the plough is clearly better, simpler and proven.

**Nearly every single idea is older.** A thrown rescue projectile with arms and a line: Germany 1923 [R20]. A rocket thrown anchor that rights itself, so that an armoured vehicle can winch itself out: 1974, expired [R25]. A launched anchor that turns upright and drills in, so that nobody has to walk there: a US application that was abandoned [R2]. Two drills, one inside the other, that turn against each other: 1965 [R8]. Hinged spikes that a pull drives deeper: 2022 [R17]. A root-like device that pushes itself into the soil and holds about 120 N upward: 2025 [R4]. Robots have also helped themselves without any anchor in the soil, by inching [R21], by walking on their wheels [R22], and with a line round a tree [R23].

What may be claimed today is narrow: *we combine a thrown, self righting, self drilling anchor with one that unscrews itself and is reeled home for reuse, in a small machine drawn for a home printer. As far as we know nobody has published this combination, but we searched in English only.* This is a claim about a design, not about a machine that works.

**How does a small anchor compare at all?** Figure 1 shows forces that others measured, against the mass of the part in the ground.

![Figure 1. Force held against own mass. Filled: measured by others, in different soils and depths. Hollow: our designs, calculated, never tested. Grey lines: equal force for each kilogram. Table with all sources: docs/report/paper/anchors_table.csv.](fig/fig15_anchors.png "170 mm")

It shows that weight alone does not make an anchor, and that a stake set by hand beats all our drawings. It does **not** show which shape is best: soil, depth and direction change from point to point. A stake needs somebody who pushes it in. That push is what a light thrown thing does not have.

## 3. How it is drawn to work, step by step (none of it has run)

![Figure 2. The three poses of the dart, from its CAD model. In real use pose B happens while the dart lies on its side or back. In pose C both drills are all the way down, as if in the soil; by our sums they seldom get so far.](fig/fig03_dart_steps.jpg "132 mm")

1. **Draw.** The motor should turn forward and pull a sled (the slider that carries the dart) back against one to three springs, in 24 small steps.
2. **Fire.** A person gives the order. The big gear comes to a gap without teeth, the sled is free, the springs throw the dart. The line runs off the drum.
3. **Turn upright.** The leg should swing out and push it over.
4. **Drill.** Both arms should swing down and back, and the drills turn opposite ways, so that their twist cancels. The program asks the winch for a gentle pull meanwhile, but by our sums the winch cannot hold so gentle a pull steadily.
5. **Check.** The dart should report its tilt and the current of its drills by radio, and the rover give the line a small test pull.
6. **Tow.** The same motor, turned backward, should wind in the line. The program is written to stop at 40 N, and at 50 N at most.
7. **Come home.** The drills should unscrew, the arms fold up, and the winch pull the dart in, tail first.

## 4. The dart

| ![Stop](fig/fig05b_stop.jpg "66 mm") | ![Dart](fig/fig04_dart_exploded.jpg "66 mm") |
|---|---|
| **Figure 3a.** Cut through one drill arm in its working position. The finger on the arm lies on a step in the frame. The tow presses it there. | **Figure 3b.** The dart taken apart. The frame, the two arms with their drills, the leg and the nose, pulled apart. |

**As drawn, one frame takes the force.** The line is tied round a post in the tail that is part of one single print, the frame, made of nylon with carbon fibre. The covers, the nose and the trays carry nothing. Five equal screws hold the dart together.

**The arms rake back like a tent peg.** They swing down by 50 degrees, and the tips point back toward the rover. When the line pulls, the soil should press the arms further open, until each arm meets a hard stop in the frame. At 75 N, a design load above the 50 N the program allows, each stop would take about 198 N. The arm motor should carry nothing then. This works only when the arms are all the way down. If the drills stop early in hard ground, a pull of about 10 N could already be too much for the small motor.

**The drills are printed screws** with a motor inside, 16 mm wide, with a sharp point. They are drawn to reach 46.5 mm deep (the sums use that). In round 11 they are 4 mm longer and reach about 50 mm.

## 5. The launcher

![Figure 4. The launcher with the dart in place, from its CAD model. The two tall side plates carry it. The rail stands at 34 degrees, always.](fig/fig02_launcher.jpg "104 mm")

One car wiper motor is to do everything. Turned forward, a one-way bearing should grip and the big gear draw the sled. Turned backward, that bearing should slip and the winch wind. Without current the motor's worm gear should hold. The gap in the big gear is the trigger. If something jams, two bits of printer filament should break first.

This is a neat answer to "only one motor". It would also cost about 2.9 of the 6 kg [S37]. The line would leave 55 cm above the ground, because the barrel stands on top of the gears. By our sums both cost too much (sections 7.6 and 8).

## 6. Where we were proved wrong

On 23 and 24 December several further runs of the AI tool were told to attack the work. They wrote their own sums first and compared later. **They are the same kind of tool that made the design, so they are not independent.** Even so they found this:

| We said | What is right now | How it was found | What we learned |
|---|---|---|---|
| Three springs store 18.1 J, the dart flies 5.8 m | **14.8 J and 4.8 m** | second sums from the start: our spring law did not fit the maker's own two limits [S38] | check an input against its source before the sum |
| The dart holds 49 N in loam and 17 N in dry sand. Older papers and films may still say so | **38 N and 6 N**, with wide ranges, and only with the drills all the way in | 25 N and 7 N for each drill had been typed into the simulation as inputs. It gave them back [S30] | a simulation cannot find out what you tell it |
| The drills go in | **open.** In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested. (With the leg out in front and the rope loose. With a gentle steady pull on the rope two of the sums give a little more, but the winch cannot pull so gently.) First they said 0 and 50 | real garden soil, measured by others, is 2 to 5 times as hard as we had guessed [S32] [S33]. Then we used turning tests by others [S50] | the first 2 cm decide everything |
| It turns upright in all 170 runs | on slopes of 10 to 15 degrees only 414 of 880, with program 4.7 | a simulation with the dart's real program on slopes and rough ground [S35] | flat ground proves little |
| The drills need 5.5 s | 9 to 15 s, a careful guess | the motor's speed was the one at 12 V, the dart has 7.4 V [S38] | |
| A stuck 10 kg rover needs 56 N | **about 118 N with locked wheels,** about 30 N if they turn slowly | two separate runs of the AI tool found the same mistake: the old number came from one car pulled out with a jerk [S34] | the wheels matter more than the anchor |
| Turning wheels save 40 % | withdrawn | the source says it for tracks and says that it does not hold for wheels | read the sentence after the one you like |
| Our drills are tested against a plough, stop at 60 cm | both up to 120 cm, best pull of each | the rivals began to measure only after 60 cm [R1] [S39] | our rule had nearly decided the result |
| The launcher's program passed all its tests | with one sticking contact 112 of 610 draws ended in a shot nobody had ordered. None in 2,440 after the repair | a second run of the AI tool wrote its own model of the machine [S40] | the same head wrote program and tests |
| A light launcher with a scoop holds 55 N in dry sand | **about 30 N.** 55 N belongs to a bigger scoop that this launcher cannot throw | two sums for the small one give 25 and 38 N, and in some sands it does not dig in at all [S41] | compare the parts that belong together |
| To get the drills in, let them turn longer: number one on our list of free tricks | 0 to 16 more soils in 100, in settled soil 1 and 8. There the steady pull on the line helps more | the same run of the AI tool followed the hole second by second and corrected itself within hours [S49] | a good idea still needs its sum |
| Anchor, winch and launcher fit any small rover | a 5 kg rover tips at 27 N | launcher and rover were put into one sum for the first time [S31] | look at the whole machine early |

Reality found more. The student printed an earlier dart and found nine things that did not work (section 10). Photos of the real motors showed that both small ones had been drawn a quarter turn wrong.

**Four referees, the same kind of tool, read this report too** [S42]. What only a test can answer stands in `docs/report/WHAT_THE_TESTS_MUST_ANSWER.md`.

### What we got wrong and how we noticed

Three mistakes, from the history of the repository. All three were found and changed on 24 December 2026.

| What we had | How we noticed | What changed |
|---|---|---|
| A thrown scoop would free the rover in about half of the missions, 54 of 100 | a newer sum in 3D: the old table counted a scoop as standing on its nose even when it leaned over by 50 degrees | about 10 of 100 missions (9 to 13), by the new sum [S58] |
| The drills get past 2 cm in settled soil in 0 of 100 places by one sum and 50 by the other | hardness of real garden soil and turning tests, both measured by others, then a third sum made apart | 10 to 30 of 100 places by three sums, with one guess about the surface; 0 to 99 by one sum with other guesses [S32] [S33] [S50] |
| STOP should stop every part of the machine | in pretend missions a STOP that overtook the dart's anchor command left the dart anchoring, in 5 of about 100 | the program now remembers the crossing and stops the dart too: 0 of 234 pretend missions. Nothing was tried on a real launcher or dart |

## 7. What we calculated

All of this is calculated or simulated. Appendix B says what was guessed.

### 7.1 Throw

Each spring gives 4.9 J, three give 14.8 J. About 2.1 J go into friction. The rest moves 492 g: dart, sled, a part of the springs and the drum. That gives 7.2 m/s, and the dart carries 6.7 J.

| Springs | Speed | Distance with line | Time in the air | Highest push on the dart |
|---|---|---|---|---|
| 1 | 3.8 m/s | 1.7 m | 0.57 s | 6 g |
| 2 | 6.0 m/s | 3.5 m | 0.77 s | 15 g |
| 3 | 7.2 m/s | 4.8 m | 0.88 s | 21 g |

![Figure 5. Calculated distance against the angle of the rail. The bars show what happens when the soft finger brakes the drum less (0.25 N) or more (1.5 N) than the assumed 0.5 N.](fig/fig09_range.png "168 mm")

Between the lightest and the hardest brake the distance falls from 5.2 to 3.6 m.

### 7.2 Turning upright

![Figure 6. Simulated landings after which the dart stood upright with both drills at least 25 mm deep, on the same ground with the old and the new dart program. Not tested with a real dart.](fig/fig16_ground.png "170 mm")

Program 4.7 compared its tilt with level ground. On a slope it did not see that the dart stood, pushed on and threw it over again. Program 4.8 looks at how far the dart has turned. Now smooth slopes of up to 15 degrees work in the simulation. Bumps and furrows do not, because one drill hangs over a hollow. 4.8 also makes one mistake more often than 4.7, calling a crooked dart upright: 56 of 580 landings on rough ground, before 2 (the figure shows three of the seven kinds). How the drills bite is a generous guess here, so this says nothing about section 7.3. The line must lie loose: with 2 N of pull it fails. The real count will probably be lower.

### 7.3 Do the drills bite?

This is the largest doubt. Only the weight of the dart pushes a drill, along the drill about 0.2 N, the weight of 20 g. With 1 N on the line it is 0.2 to 0.6 N, with 3 N 1.3 to 1.8 N. **But more than about 1 N at the start is not useful, because the dart then slides away.** On 24 December both sums were corrected with 17 measurements by others of how much turning helps [S50]. Now they say, for 90 seconds with 1 N, later 2 N, on the line:

| Ground | First sum: past 2 cm | all the way in | Second sum: past 2 cm | all the way in |
|---|---|---|---|---|
| lawn | 10 % | 0 % | 6 % | 0 % |
| settled loam | **15 %** | 0 % | **24 %** | 1 % |
| dug bed | 39 % | 21 % | 81 % | 13 % |
| damp sand | 100 % | 69 % | 93 % | 29 % |
| dry sand | 100 % | 46 % | 100 % | 31 % |

Nobody we found has measured a small turning screw in garden soil. **Read the table as an opinion with a sum behind it, not as a chance.** **The 38 N are for drills all the way in. Where they really stop in settled soil, the middle hold is only 2 and 10 N, and 8 and 6 of 100 soils hold 38 N [S52].** One change of the program is worth trying, by our sums: a **steady** pull on the line instead of pulses. 1 N as soon as the arms are down, 2 N only when the drills are 2 cm in [S49].

### 7.4 How hard does the dart hold?

A drill that leans in the ground pushes a wedge of soil up and back. Its weight, its stickiness (cohesion) and its friction give the force. Then the whole dart is balanced: weight, belly, tail, both drills and the line, for 200 random soils of each kind [S30]. In garden soil nearly all of the hold is stickiness: with 28 degrees of friction our sum gives 4 N without any, 26 N with 3 kPa and 61 N with 8. The line is taken as rising by 6 degrees. At 28 degrees, with the rover 1 m away, the hold falls by only 6 %.

![Figure 7. Calculated pull at which the dart starts to move, drills all the way in. At the depth the drills would reach by themselves, the middle hold in settled soil is only 2 or 10 N (section 7.3). The plough was measured by others (R1), as the highest force after 60 cm of dragging, so the two are not made in the same way.](fig/fig11_soil.png "168 mm")

A second set of sums by the same kind of tool gave 35 N instead of 38 and 4.5 instead of 6 [S38]. That checks the sums, not the soil. Harder ground is not always better: by our sums the drills stop part of the way in there. In the simulated tow the dart may also slide 3 to 5 cm once, with a jerk, before it holds [S56].

**Dry or wet?** All numbers above are for *moist* soil, about a day or two after rain. The same two sums for other days [S52]:

| Settled garden soil | All the way in, N | Gets past 2 cm, of 100 | Holds where it stops, N |
|---|---|---|---|
| after long rain | 25 (16 to 35) | 17 / 40 | 2 / 9 |
| **moist, as above** | **38 (26 to 51)** | **14 / 24** | **2 / 5** |
| some dry days | 47 (25 to 73) | 10 / 20 | 2 / 4 |
| dry summer (guessed) | 107 (62 to 169) | 2 / 10 | 2 / 2 |

Wet soil lets the drills in and holds less, dry soil would hold more and does not let them in. So the weather does not save the dart. How the stickiness changes was measured by others on seven ploughed fields, for the first three rows. That the hardness goes with it, and the whole last row, are guesses. **A correction came out of it:** the "10 N" of the second sum hung on only 80 drawn soils. With 800 the middle is about 5 N (between 1 and 48 in 8 of 10 soils). Read every "2 or 10 N" in this report as 2 or 5.

### 7.5 How our guesses compare with measured pulls of others

We read 126 pulls of small things out of 12 open sources: sticks, pipes, blades, spikes, augers, root models. 96 of them, from 9 sources, can stand on one scale: force divided by the weight of the soil, the depth squared and the width [S57]. For soil that sticks this scale is rough.

![Figure 8. Level pulls. Small marks: measured by others. Rings on bars: our calculated guesses for the garden pieces. Nothing of ours is measured yet. Open triangles still held when the test stopped.](fig/fig18_pulls.png "150 mm")

- **Dry sand and settled soil:** our best guesses lie inside what others measured. But for level pulls in sticky soil there are only two sources, and neither used garden soil.
- **Firm lawn** (not drawn) lies above everything measured in soil that sticks. **Damp sand** lies far below its only source, a leaning spike with a helper spike.
- **One assumption makes both: how well the soil sticks to itself.** Without it, our thick test stick falls from 2.3 to 0.3 kg in damp sand and from 16.5 to 0.2 kg in lawn, by our sum. Our value for damp sand was a guess, and laboratory sands measured by others were mostly stickier. Seven moist fields were about as sticky as our lawn. Roots are not in the sum.

The sources disagree, so we changed no guess. The dart itself, a plate and small ploughs could not be compared.

### 7.6 Does the rover stay on its wheels?

By our sums the shot does little: a wheel hops about 1 cm at most on level ground, and up to 1.6 cm on a 20 degree slope (3 kg rover, three springs). The pull is not harmless. The line would leave 55 cm above the ground and levers the rover onto its nose. With 30 cm between the axles the rear wheels lift at 22 N (3 kg rover), 27 N (5 kg), 40 N (10 kg) and 53 N (15 kg) [S31]. The program does not notice it, because the pull falls while the rover tips. So today a hand test with a luggage scale has to come before every use, and the limit is two thirds of the tipping pull.

## 8. How much pull does a stuck rover need, and what follows

`need = weight x (drag + slope)`. The drag is the open number. One locked wheel, dragged through dry sand in a laboratory, needed 0.84 to 0.97 times its weight, **measured by others** [R26]. Rover wheels in two other laboratories needed less, 0.5 to 0.8 times [R29] [R30]. A wheel on a gear motor without power is such a locked wheel. For wheels that turn slowly while the winch pulls, here we used 0.3 times the weight (our judgement, 0 to 0.8). The newer study uses 0.43 for a rover of 5 or 10 kg sunk to the axles, and a simulation of sand grains says 0.8 to 0.9 there. **Nobody we found has measured it on a rover that is dug in.**

| Pull in N, rover dug in to the axles, level dry sand | 2 kg | 10 kg |
|---|---|---|
| wheels locked | 31 (18 to 59) | 118 (78 to 206) |
| wheels turning slowly | 6 (0 to 16) | 29 (0 to 78) |

If the two other laboratories fit better, the low ends for locked wheels are 10 and 49 N. The middle is more than for the measured wheels, because wheels dug in to the axles also push a wall of sand (calculated). The launcher's own mass comes on top. So our sums say [S43]:

1. **Turn the wheels slowly, or it does not work.** With locked wheels every machine we have drawn fails in sand.
2. **The present launcher probably cannot free a small rover from sand.** With its 6 kg on top, rovers of 3, 5 and 10 kg tip first, unless turning wheels need less than 0.25 of the weight. A better anchor does not change that.
3. **The next machine must be light and pull low:** at most 0.8 kg for a rover of up to 5 kg, the line 12 cm above the sand or lower.
4. **All of this hangs on the judged 0.3.** The sand test comes first.

![Figure 9. What gets a small rover out of dry, loose sand, by our sums. Only the darkest field rests on a measurement, and that one by others. Dashed fields rest on the judged number for turning wheels.](fig/fig17_map.png "170 mm")

Two next machines are drawn, none is built.

- **A light launcher** [S41] by our sums throws a scoop of 104 g for 3.0 m with one steel spring. It would weigh about 0.8 kg and pull 12 cm above the sand. The scoop should hold about 30 N by our sums, not 55, if it digs in. **Whether so light a blade digs in is open:** by our strictest sum it slides in 77 of 100 dry sands with an edge of 0.5 mm and in 10 with the new one of 0.32 mm. We count 15. On hard ground a simulated scoop also tips onto one edge. **Thrown it is worse:** the same simulation, now in sand, lets it hold after only 12 to 17 of 100 throws. Laid down by hand, by our sums the heavier one should hold in 10 to 100 of 100, we plan with 85. With 120 g of coins taped on the blade, 60 g on each side, and a hand on it until the cord is tight, the same sums give 71 to 100. What decides it: a sharp front edge, how firm the sand is, and whether it is laid straight. Of 100 missions with the launcher about 10 would work, not half as we first wrote. Ten drops of a small one come first [S58]. If it holds, by our sums it frees a rover of 2, 3 or 5 kg on the level only if turning wheels need less than 0.72, 0.53 or 0.35 of the weight, with half as much hold again in reserve. On a slope of 15 degrees it is not enough.
- **A screw that the rover sets before it drives in** throws nothing and can only pull the rover back. The weak point is the depth: by our newest sums a rover of 3 kg gets it only 2 to 4 cm into settled soil [S50].

**The likeliest answer is: none of them.** We put our guesses for a rover of 3 kg into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is the scoop, always laid out by hand, and in 10 the screw [S51]. Until 24 December we counted half of the 32 for a thrown scoop. That was wrong [S58]. "Worth building" means that it would pass the marks of our test sheets. If one guess changes, "none" lies between 40 and 74. The 10 of the screw stand only with the higher of our two sums for the hold in soil. With the lower one the screw has 0 and "none" 63 [S61]. If the scoop holds 30 % less, only 17 of its 32 are left. One day earlier the screw was in front with 41, until measurements by others showed that turning helps it less than we had thought. A person with a rope is better.

**Good wheels may make the anchor needless in sand.** By a sum that fits 18 measurements by others, a rover of 3 kg on ribbed wheels 15 cm high and 5 cm wide would need help in at most about 1 of 100 gentle crossings, on the narrow smooth wheels of our cart in about half of them (42 to 84) [S53]. A printed ring of ribs would bring the narrow wheel to about 8 (8 to 46). It must have many ribs: on a slope of 12 degrees a smooth wheel lost 84 % of its way, with 6 low ribs 75 %, with 24 ribs 34 %, **measured by others** [S59]. Over 15 degrees of loose sand no wheel here is safe.

**On the Moon** none of the garden numbers may be used. The dart would weigh 0.4 N there, and nothing would push its drills in.

## 9. The programs

One program runs in the launcher, one in the dart, one on a small computer on the rover. A person on a web page still gives the order to arm and to fire. All were tested only against simulated machines [S40] [S44]:

| Test | Result |
|---|---|
| Launcher program 3.0.8, logic checks | 616 of 616 |
| The same against a second model of the machine, with sticking contacts, power cuts and swapped wires | no shot nobody ordered in 2,440 draws, before the repair 112 in 610 |
| Dart program 4.8 | more than 400 checks, all pass |
| Rover program | more than 700 tests, all pass |
| Whole missions with all three (launcher 3.0.8, dart 5.0) | 23 of 23 |

The same tool wrote programs and tests. When the program was told the wrong number of springs, 2 of 300 simulated launchers let go during the draw. So nobody may stand in front, whatever the program says. **No present version has ever run on a real board, and no motor has been moved by one.** The picture program was tried on real recordings of another robot, and mostly warned too late or never (section 1).

## 10. What was really built and measured

**[GAP: photos of the printed v36, the breadboard, the wiper motor and the v37 test build. With date and a ruler in the picture.]**

| What | Result | Source |
|---|---|---|
| Hand experiments, May to June: line round a post, line off a spool, a thrown weighted line | notes in the student's folio | not in the project files, so not checked |
| All five motors of an earlier dart and the current sensor on a breadboard; the wiper motor rebuilt to two wires | ran | the same |
| Current of a worm motor at 8 V | 20 to 27 mA free, about 180 mA stalled | [S23] |
| Current of the pair of drill motors at 8 V | 60 to 70 mA free, about 700 mA stalled | [S23] |
| Rover camera calibrated | error 0.32 pixels, field of view 73 degrees | [S22] |
| Launcher board and rover computer joined by USB, 10 minutes | about 22,000 orders, 0 errors (bare board, older program) | [S22] |
| Dart board over WiFi, 40 s | 127 answers, 0 errors (bare board, older program). The board was very hot after 40 minutes, cause unknown | [S22] |
| **Full size plastic print of dart v36** | parts tried for fit by the student, nine faults found | [S21] |
| Full size plastic print of dart v37 | printed, not put together yet | [S3] |

So two darts are printed in plastic: the parts of one were tried for fit, the other is not put together. Neither has flown or drilled.

**The first real print taught more than all simulations before it.** The leg motor sat loose, small tabs broke off, there was no room for the wires. The next version answers each point. Nothing of the launcher is printed yet.

## 11. What comes first

Our sums have done what they can. More than 200 guesses for these tests are written down with a date, and a program will compare them with what we measure [S54]. The order now, cheapest first:

| | Test | Time | What it decides |
|---|---|---|---|
| **1** | **One printed drill, turned into the garden by hand** with 150 g, 300 g and 1 kg of push [S45] | 20 minutes | if the drills are out. 150 g is more than the dart has: at the start 26 g, or about 50 g with its leg out in front. So a no at 150 g counts, a yes (past 2 cm in 2 of 3) is a first step. Then ten more, and ten flat with 50 g |
| **1b** | **The small screw, turned in by hand**, pressed with 0.9 kg like a rover of 3 kg can, then pulled where it stopped | one hour | if the screw stays in the race: it must hold 2.5 kg in 2 of the first 3 tries, then in 8 of 10 more. A screw that holds in 80 of 100 places still fails this in 39 |
| **2** | **Garden pulls.** A printed thick stick, a long screw and a middle stick as thick as the screw's core, 12 rounds, 36 pulls [S60] | two mornings | if a thread holds more than its core. Undecided after round 12: from half way on eight more rounds, else "no clear difference". By luck alone it says yes or no in at most 5 of 100 |
| **3** | **The wheel test** [S47]. A small cart of 185 g in salt on the kitchen table, dug in, pulled with locked and with free wheels. Then 5 kg in dry sand: morning 1 the wheels, morning 2 the scoop and ribs [S45] | one evening, two mornings | if any light anchor can free a rover from sand. Only the wheels turned by a helper decide that. At the table we expect 0.7 for free wheels and 1.4 for locked ones |
| 4 | Finish the plastic dart, weigh it, let it stand up on a slope of 10 degrees | some days | the simulation of section 7.2 |
| 5 | Weigh the springs and the wiper motor | 1 hour | the two largest guesses in the launcher |
| 6 | Dart against plough against scoop, one rule for all | two days | the main question below |

In the sand a helper also turns the wheels, because a real rover drives them while the winch pulls. A plain tent stake should be pulled beside every anchor, as the honest control.

**Main question 1, fixed before the first pull:** which anchor, dart or plough, reaches the higher pull in settled, moist garden soil, when it may move up to 120 cm? **Main question 2:** the same in loose dry sand, with the scoop as well. Our sums expect the dart to lose there. Both answers are reported, whatever comes out.

**Rules.** Fix the number of tries, or the rule for more, before the start. Draw the order by lot. Always pull in pairs on neighbouring fresh ground. Count every try. **How many?** With ten pulls each and a scatter of 30 % (a guess), a factor of 2 between two anchors is found nearly always, a factor of 1.5 in 77 % of cases, 25 % more in only 30 %. For "does it go in" ten tries are weak: 0 of 10 still allows a true rate of 31 %. So do 15. One garden speaks only for itself.

**A pull limit hides the answer.** The frame in plain plastic (PLA) may be pulled with 4 kg (40 N), and the strong black dart too: that is all our winch ever pulls. At the depth the drills reach by themselves, that is enough in more than 90 of 100 soils. Pressed in all the way, about half of all gardens would show only "at least 39 N". We report it like that: how many of the ten held 39 N, and the middle one only if more than half let go before.

**Stop signs.** If the drill does not go in by hand, the drills are changed or dropped. If the plough clearly holds more in settled garden soil too, the drills go and the launcher idea stays. If turned wheels still need more than half of the weight (rover of 2 or 3 kg) or 0.31 (5 kg), no light anchor of ours is enough in sand [S51], and we say so. All tables to fill in are in appendix C.

## 12. What is untested, and known weak points

**Untested:** everything in sections 7 and 8. Six numbers matter most: if the drills bite, how sticky the soil is, the drag of turning wheels, the strength of the springs, that of the wiper motor (guessed 6 N m, 4.5 to 12), and that of printed parts across their layers. Our shares "of 100" are guesses pushed through a sum. Measurements by others come from other soils, wheels and machines.

**Limits of the idea.** It needs good ground within 5 m. Rock, roots and hard clay are out. The pull limit of 50 N is far below what a 50 kg rover needs. The dart carries motors, a battery and a radio, and each can fail. Once the springs are drawn, only a shot empties the launcher.

| Weak point of the present drawings | What our sums say, nothing tested |
|---|---|
| Line post in the tail | factor 1.65 to 2.5 at 75 N. The allowed stress of the printed nylon is taken from data sheets with a cut for the layers. Our rope test will pull 80 N, not 150 as planned: that could start a crack. **Only the program keeps the pull under 50 N.** By our guess of the motor the winch could reach 150 N and more, until the filament fuse breaks |
| Small socket between leg motor and leg | should give first at the hardest push, factor 0.78 without friction. Made to be replaced |
| Leg on its back | needs up to 0.14 of the motor's 0.21 N m. On a 15 degree slope a motor 30 % weaker fails |
| Earth on the arm stops | 1 mm leaves an arm 4 degrees short. The stops must be brushed after every throw |
| Sled that hangs on the line after a jammed shot | no button brings it down safely. The emergency card says what to do |

## 13. Safety

By our sums three drawn springs hold 14.8 J, and the dart flies with about 6.7 J. (The safety papers use a careful 8.5 J on purpose.) That can take out an eye. The sled would hit its bumpers with about 400 N, perhaps more than 500. That can break a finger.

1. **No spring before an adult has asked the responsible police office in writing and has the answer.** In some places such a device can count as a weapon, whatever it is for.
2. The launcher counts as loaded from the moment the draw begins, for at most 10 minutes, never in the hot sun.
3. Nobody stands in front, ever. The free zone is 20 m long and 10 m wide.
4. Safety glasses for everybody from the first spring on. An adult is there.
5. The first shots use one spring and a blunt dummy, by hand crank, and only when the loaded parts are the strong ones. **Never let go of the crank while a spring is drawn.**
6. The line stays tied on for every shot. One exception is the plastic dummy in the first shots with the hand crank.
7. Hands stay clear of the drills and of a line under tension. Only the 1 mm line of the project is used for pulls: 3 m of nylon cord at 15 kg would store more energy than the dart carries.
8. The small garden tests have their own card. Ask about cables before digging.

The full rules are in `docs/safety`: hazard analysis, risk form and one page cards. They count, not this list.

## 14. How AI tools were used

**Most of the drawings, the programs, the simulations, the checks and much of the text of this report were made with an AI tool, Claude, under the direction of the student.** The student gave the goals, judged the results, made the decisions, and did the building and the testing by hand.

| Work | Who |
|---|---|
| Goals, rules, choice between designs | the student |
| CAD models, programs, simulations, sums | the AI tool, after the student's instructions |
| Printing, putting together, wiring, breadboard tests, measuring | the student |
| Finding the faults of the printed dart; seeing that a gear was too big and the drills too blunt | the student |
| Reviews | further runs of the same kind of AI tool |
| This report | drafted by the AI tool from the project files; to be checked and corrected by the student |

- "Second sum" in this report always means a sum by the same kind of tool, with the same blind spots.
- An AI tool can state a wrong number with great confidence, see section 6. One real test counts more than any table.

**What stays, whatever the tests say.** This project began with a thrown anchor and has come to argue against it, while the launcher is still only a drawing.

**[GAP: in the student's own words. Which ideas were mine? Which decisions did I make, and why? What did I build with my own hands, and what went wrong? What can I explain without help? Where did I disagree with the tool, and who was right?]**

@@pagebreak

## Appendix A. Size, mass, print time, and how the design changed

| Item | Dart | Launcher | Source |
|---|---|---|---|
| Size | 160 mm long, 64.7 mm wide, 43 mm high when folded | floor plate 239 x 279 mm | [S3] [S11] |
| Mass, from the drawing | 258 g (round 11); 255 g for the version that was printed in plastic and used in the throw sums | about 6 kg with the motor, without a battery (5.6 to 6.5 kg) | [S2] [S31] |
| Mass, weighed | none yet | none yet | |
| Screws M3 x 8, brass inserts | 5 and 7 | 57 and 20 | [S10] [S11] |
| Print time | about 10 h | about 143 h | [S10] [S15] |
| Plastic | about 140 g with supports | about 5.1 kg | [S10] [S15] |
| Shop price of all parts together | about A$956 used, no labour, no postage. Our own list, no open source | | [S29] |

| Version | What was new | Why it was left |
|---|---|---|
| Dart v26 to v31, November | a kick leg planted a third drill | could not lie on its belly by itself, drills swept sideways through the soil |
| Dart v32 to v34 | motors inside the drills, slim points, the righting leg | tips pointed forward, so the tow pulled the arms off their stops |
| Dart v35 | arms turned round, like a tent peg | the shell of two halves carried the load |
| Dart v36, December | one frame for all forces | printed for real, nine faults |
| Launcher D50 | aims up and down | 202 printed pieces (197 different parts), 213 hours of printing |
| Launcher D51 to D59, December | fixed rail, the motor's direction picks the job | important parts hung on bits of filament, gears bound |
| Launcher D65, now, with small changes up to D69 | stronger plates after stress sums, room for every screw | too heavy, pulls too high (section 8) |

![Figure A1. OLD dart versions, for history only. None of these is the present design.](fig/fig12_old_darts.jpg "150 mm")

## Appendix B. The models, and sums to do again

| Model | What it includes | What was guessed or left out |
|---|---|---|
| Throw [S12] | spring force, friction, sled, drum that spins up, gravity, air, drag and weight of the line | spring from a data sheet; friction 0.30; brake on the drum; wind |
| Turning upright [S35] | rigid bodies, motor limits, the dart's real program, slopes, bumps, stones, furrows | grass, roots, sticky clay; soil that gives way under the body |
| Drill entry [S5] [S32] [S33] [S50] | balance of forces by hand, hardness of soil measured by others | how much turning helps in loam |
| Holding force [S30] | wedge of soil, balance of the whole dart | real soil, layers, water, damage done by drilling |
| Strength [S4] [S12] | hand formulas and some finite element sums | print faults, ageing, heat, repeated load |

**Energy of one spring.** F = 4.0 N + 0.114 N for each mm, from 24 to 265 mm: (6.7 + 34.2) / 2 x 0.241 m = 4.9 J.

**Speed with three springs.** 14.78 J - 2.15 J of losses = 12.63 J. They move 0.492 kg: root of (2 x 12.63 / 0.492) = 7.17 m/s. The full model gives 7.24.

**Distance, with the line.** Without line and air the dart flies 5.5 m in 0.92 s. The brake on the drum pulls at the line with 0.46 N: 0.46 / 0.255 = 1.8 m/s for each second. 5.5 - 1.8 x 0.92 x 0.92 / 2 = 4.7 m. The full model gives 4.8.

**Time to drill in.** The drill is 61 mm long in the soil, one turn is 12 mm, so 5.1 turns. At 7.4 V the free motor makes about 60 turns a minute: 5.1 s if every turn bites and nothing slows it. We write 9 to 15 s. That means that only 34 to 57 % of each turn counts. **This share is a guess,** no test stands behind it.

**Force on an arm stop.** At 75 N each arm carries a moment of 2.89 N m. The finger sits 14.6 mm from the axle: 2.89 / 0.0146 = 198 N.

**Pull for each ampere.** The winch motor is taken as 6 N m and 12 A when held, 1.5 A when free. Both are guesses for a wiper motor of this size. With gears, friction and a full drum this gives 16.6 N for each ampere above 1.5 A, 50 N at 4.5 A. A luggage scale must replace this number before the first tow.

**Wedge of soil in front of one drill** (McKyes and Ali 1977. The paper is closed to us. Its equations are printed in an open thesis, https://theses.hal.science/tel-00563690v1/file/ABO_ALKHEER.pdf, pages 15 and 16, and ours are the same):

```
H = (W + C) / (cot(a + d) + cot(b + f))        largest level force of one drill
W = g z r/2 (w + 2s/3)                         weight of the wedge
C = c z (1 + cot b cot(b + f)) (w + s)         stickiness on its base
r = z (cot a + cot b)    s = z root(cot2 b + 2 cot a cot b)
```

z depth 46 mm, w width 16 mm, a lean 50 degrees, d friction on the drill (0 to 0.67 f), b the slip angle that gives the smallest H, c stickiness 3 to 8 kPa, f friction angle 27 to 33 degrees, g soil weight. The drills stand 46 mm apart, and where one shared wedge is weaker than two, it counts. The nose then tips up before both drills reach H, because the line pulls 18 mm above the ground and the drills hold below it. That last step needs the program: `kedge/soil/dart_hold.py`. For c 5 kPa and f 28 degrees it gives 30 to 42 N for the whole dart. Checked against six forces that others worked out with the paper's method (Chi and Kushwaha 1989): the paper's way gives four of them within 1 %, one within 7 %, and misses one, a flat and deep blade, by 40 %. Our program differed from the paper in one point: it looked for b only up to b + f = 89 degrees. For a smooth drill that is up to a third too much, for the 200 random soils it changes nothing: 38.5 N stays 38.5 N (`kedge/soil/wedge_check.txt`).

### Do it again yourself

One command runs the calculations behind these numbers again and the tests of the programs: `sh scripts/run_all_checks.sh`. `REPRODUCE.md`, at the top of the project, says what you need and how long it takes. It shows that the sums are what we say they are, not that they are true.

## Appendix C. Tables for the tests

The numbers 0 to 11 are those of the test kit (`testkit`). "Model says" was filled in before the tests.

| No. | What | How | Repeats | Model says |
|---|---|---|---|---|
| 0 | Mass of the dart as flown | kitchen scale | 3 | 255 to 258 g |
| 1a | Spring force against stretch | hang known weights, 6 points | 3 springs, 3 runs each | 9.9 J for 2 springs |
| 1b to 1d | Speed with 1, 2, 3 springs | phone at 240 pictures a second, ruler in the picture | 10 each | 3.8, 6.0, 7.2 m/s |
| 1e to 1g | Distance with 1, 2, 3 springs | tape, line on | 10 each | 1.7, 3.5, 4.8 m; from the floor about 0.1 m less |
| 1h | Lands nose first? | video from the side | all shots | yes |
| 2a, 2b | Turns upright, loam and sand | from real landings, also on a slope of 10 degrees | 30 | nearly always on smooth ground |
| 2c | Time to turn upright | video | same shots | median 8.8 s, simulation only |
| 3a | Drills go in, slack line, loam | depth with a ruler, seconds | 15 | may skate |
| 3b | Drills go in, 300 g pull, loam | same, also with 100 g, then 200 g | 15 | with 100, then 200 g past 2 cm: 15 and 24 % (a pull the winch cannot hold so gently; without one 9 and 21 %). With 300 g it may slide |
| 3c | 3a and 3b in sand | same | 15 and 15 | mostly yes |
| 4a | Pull in the first 5 cm and highest up to 120 cm, settled moist loam | luggage scale, fresh spot each time, **write down the depth** | 10 | first 5 cm: 2 or 10 N at the depth reached; 38 N, likely 20 to 60 N, all the way in |
| 4b | The same, dry sand | same, plastic frame is enough | 10 | 6 N, likely 3 to 14 N |
| 5a, 5b | Printed plough of the same mass, loam and sand | same day, in pairs with the dart, up to 120 cm | 10 | no model; about 75 N in sand in [R1] |
| 6 | Unscrews and comes free | after each pull | all | should work |
| 7 | Tow: time and distance | rover on soil, wheels rolling freely, then turning slowly | 5 each | limit 40 to 50 N |
| 8 | Steepest slope with and without the anchor | a bank | 5 each | no model |
| 9 | Line force from the motor current | against the scale, 6 loads | 5 each | 16.6 N per ampere |
| 10 | Whole cycle without a hand on it | full mission | 20 in a row | 23 of 23 in software |
| 11 | Damage | look at every printed part | after 20 cycles | unknown |

**Results (table 11.4 of the test kit)**

| No. | Mean or count | Standard deviation | 95 % interval | Failures | Date, video |
|---|---|---|---|---|---|
| 0 | | | | | |
| 1a | | | | | |
| 1b | | | | | |
| 1c | | | | | |
| 1d | | | | | |
| 1e | | | | | |
| 1f | | | | | |
| 1g | | | | | |
| 1h | | | | | |
| 2a | | | | | |
| 2b | | | | | |
| 2c | | | | | |
| 3a | | | | | |
| 3b | | | | | |
| 3c | | | | | |
| 4a | | | | | |
| 4b | | | | | |
| 5a | | | | | |
| 5b | | | | | |
| 6 | | | | | |
| 7 | | | | | |
| 8 | | | | | |
| 9 | | | | | |
| 10 | | | | | |
| 11 | | | | | |

**The soil, every time (table 11.5 of the test kit)**

| No. | Day and spot | Soil name | Wet mass (g) | Dry mass (g) | Water (%) | Volume (mL) | Density (g/mL) | Simple strength | Weather |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | |
| 2 | | | | | | | | | |
| 3 | | | | | | | | | |
| 4 | | | | | | | | | |

Water in percent is the lost mass divided by the dry mass, times 100. For the simple strength, drop the same steel rod from the same height five times and measure how deep it goes. Without these columns nobody can repeat the test.

## Appendix D. Where the numbers come from

Paths start at the top of the project folder. S34, S50, S53 and S57 name every measurement by others with its link. S29 is a private note of the team and is not in the public copy, so a reader cannot check it. The program that builds this report compares the main numbers in the text with these files and stops if one differs.

| Mark | File | Used for |
|---|---|---|
| S2 | `kedge/out39/mass_props.json`, `kedge/out37/mass_props.json` | mass of the dart, round 11 and the printed version |
| S3 | `kedge/V37_PROGRESS.md`, `kedge/V37_LAUNCH_INTERFACE.md` | dart v37: sizes, rounds of change, checks |
| S4 | `kedge/phys37/calc37.json` | strength of the dart |
| S5 | `kedge/phys37/entry37.json`, `kedge/DART_PULLTEST.md` | drill entry, pull test, limits on the scale |
| S10 | `kedge/pack_v37/slices.json`, `kedge/pack_v37/hardware.json` | dart: print time, plastic, screws |
| S11 | `base/spec/D51.md` | how the launcher works, loads, limits, safety |
| S12 | `base/out/d51/physics/d51_physics.json`, `RANGE_NOTE.md` in the same folder | speed, distance, motor load, winch |
| S15 | `base/print_sets/sets.json` | launcher: print time and plastic |
| S21 | `kedge/V36_TEST_NOTES.md` | findings on the printed v36 |
| S22 | `docs/LOG.md` | dates, link tests, print start |
| S23 | `kedge/CLAUDE.md` | parts list of the dart, measured currents |
| S29 | `docs/competitions/COST_SHEET.md` | shop prices of 23 December |
| S30 | `kedge/soil/SOIL_CHECK.md` | soil calculation of 23 December, with its scripts |
| S31 | `docs/rover/ROVER_FIT.md` | launcher on the rover: balance, shot, tipping |
| S32 | `docs/next_version/soil_hardness/HARDNESS.md` | how hard the ground is, and if the drills get in |
| S33 | `docs/review/attack_dart/SOIL_SECOND_OPINION.md` | do the drills get in: second sum by the same kind of tool |
| S34 | `docs/next_version/which_ground/WHICH_GROUND.md` | in which ground rovers get stuck, and the pull that locked and turning wheels need |
| S35 | `kedge/sim_righting/ground_check/REPORT.md` | turning upright on slopes and rough ground, with the dart's real program |
| S36 | `docs/next_version/who_gets_stuck/CASES.md` | 25 public cases of stuck robots |
| S37 | `docs/next_version/light_launcher/LIGHT_LAUNCHER.md`, section 2 | where the 6 kg are |
| S38 | `docs/review/second_sums.md` | the physics done again: springs, drills, holding |
| S39 | `docs/review/attack_claims/ATTACK_CLAIMS.md` | 174 claims checked, 33 corrected |
| S40 | `docs/review/firmware_base.md`, `firmware/base/REPORT.md` | review and tests of the launcher program |
| S41 | `docs/next_version/one_scoop/NOSE.md`, `docs/next_version/light_launcher/round2/ROUND2.md` and `HOW_FAR.md` | the small scoop and the light launcher |
| S42 | `docs/review/peer_review/REVIEW.md`, `docs/report/WHAT_THE_TESTS_MUST_ANSWER.md` | referee reports |
| S43 | `docs/next_version/SYSTEM_SUM.md`, `docs/next_version/which_ground/PULL_SECOND_OPINION.md` | the whole machine on one page, with the map of figure 9; the pull that is needed |
| S44 | `firmware/dart/REPORT.md`, `jetson/REPORT.md`, `systest/REPORT.md` | tests of the other programs and of whole missions |
| S45 | `docs/next_version/which_ground/SAND_DAY.md`, `docs/next_version/drill_bite/BITE_TEST.md` | the first two tests |
| S46 | `POINT_OF_NO_RETURN.md` in `docs/next_version/who_gets_stuck/point_of_no_return` | after how many turns a rover cannot back out |
| S47 | `docs/next_version/wheel_test/WHEEL_TEST.md` | the wheel test |
| S48 | `jetson_smart/WEBCAM_ALONE.md` | early warning with the camera alone, simulated |
| S49 | `docs/next_version/drill_bite/timeline/LIFE_OF_THE_HOLE.md`, `docs/next_version/drill_bite/tricks/THREE_TRICKS.md` | the drill hole second by second, tricks for the drills |
| S50 | `docs/next_version/drill_bite/turning/TURNING.md` | how much turning helps, measured by others; the corrected depths |
| S52 | `docs/next_version/drill_bite/hold_there/HOLD_THERE.md` | the hold at the depth really reached, beside a peg, the small screw and the scoop |
| S53 | `docs/next_version/wheels_first/WHEELS_FIRST.md` | which wheel needs help in sand, by a sum, and the attack on it |
| S54 | `docs/report/predictions/README.md` | all guesses before the first test, and the program that judges them |
| S55 | `jetson_smart/REAL_SLIP.md` | the early warning on 45 km of real recordings by others |
| S51 | `docs/next_version/which_way/README.md` | which machine is worth building, by our guesses |
| S56 | `docs/test_runs/2026-12-24_dart_round11.md` | the newest dart, one slide before it holds, rope test |
| S57 | `docs/report/is_it_normal/README.md`, `TWO_OUTLIERS.md` | 126 pulls by others beside our guesses |
| S58 | `docs/next_version/which_way/DOES_IT_DIG_IN.md`, `docs/next_version/scoop_edge/EDGE.md`, `docs/next_version/scoop_drop/THROWN_BY_HAND.md`, `docs/next_version/scoop_tips/THROWN.md` | does the light scoop dig in, laid and thrown |
| S59 | `docs/next_version/wheels_first/RIBS.md` | ribs for wheels |
| S60 | `docs/next_version/anchor_tests/GARDEN_PULL_TEST.md` | the garden pulls |
| S61 | `docs/next_version/anchor_tests/LOW_END.md` | our two sums for the hold in soil, and which decisions stand with both |

## Appendix E. References

- [R1] A. Kainth and others, "Resettable Land Anchor Launcher for Unmanned Rover Rescue and Slope Climbing", IEEE International Conference on Robotics and Automation (ICRA) 2025, pages 13443 to 13449. https://doi.org/10.1109/ICRA55743.2025.11128100 (read in full in the authors' free copy, https://aschepelmann.github.io/papers/ICRA2025.pdf)
- [R2] R. Hoyt, Tethers Unlimited, launchable tethered remote anchoring module, US patent application 2017/0121927 A1. https://patents.google.com/patent/US20170121927A1/en (summary, description and status read)
- [R4] D. Kerimoglu and others, Terradynamics and design of tip-extending robotic anchors, 2025. https://arxiv.org/abs/2511.10901 (abstract and introduction read)
- [R8] I. P. Nielsen, US patent 3,181,631, counter-rotating earth drill, 1965. https://patents.google.com/patent/US3181631 (read in part)
- [R12] NASA, looking back at Purgatory Dune, 2005. https://science.nasa.gov/photojournal/looking-back-at-purgatory-dune
- [R13] The Planetary Society, rover update, May 2011. https://www.planetary.org/articles/05-26-mer-update
- [R14] The Planetary Society, Spirit becomes a fixed station, 2010. https://www.planetary.org/articles/2320
- [R17] V. Nannen and D. Bover, Traction of interlocking spikes on a granular material, 2022. https://arxiv.org/pdf/2205.00840 (read in part)
- [R20] German patent 385832, rescue projectile with anchor, 1923. https://patents.google.com/patent/DE385832C/en (translation read in part)
- [R21] Push-pull locomotion for vehicle extrication, NASA report, 2015. https://ntrs.nasa.gov/citations/20150000897 (abstract and the parts on inching read)
- [R22] ESA, rover escapes from sand trap, 2021. https://www.esa.int/media/rover-escapes-from-sand-trap
- [R23] J. J. Page and others, The robustness of tether friction in non-idealized terrains, 2022. https://arxiv.org/pdf/2208.10646 (abstract and field test read)
- [R25] W. A. Vinycomb, US patent 3,828,497, ground anchors, rocket thrown and self righting, 1974, expired. https://patents.google.com/patent/US3828497A/en (read in part)
- [R26] D. Fujiwara and others, resistance of a locked wheel pulled through dry sand, ROBOMECH Journal 7, 38, 2020. https://link.springer.com/article/10.1186/s40648-020-00183-0 (the two numbers were read off its figures 15 to 17 on 23 December; the site is closed to programs, so a person should look again)
- [R28] R. Jordan, how tent stakes hold in soil, web article, 2024, mean of 6 pulls. https://backpackinglight.com/how-do-tent-stakes-interact-with-soils-to-create-holding-power/ (read again on 29 Dec 2026: 243 and 108 N are the sideways, lever, loads; along the axis 54 and 37 N; depth not stated)
- [R29] L. Ding and others, slip and skid of planetary rover wheels, IROS 2013, figure 5: 0.71 to 0.82, read off. https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0376.pdf
- [R30] Z. Jia and others, planetary rover with a faulty drive wheel, Aerospace 11, 838, 2024, section 2.3: 0.51 to 0.68. https://www.mdpi.com/2226-4310/11/10/838 (read on 24 December in the morning; closed to programs since)

The AI tool opened all links between 22 and 24 December 2026; no person has gone through them yet. On 24 December the tool held every sentence that names one of them, and every source of S32, S34, S50, S53 and S57 that a program may open, against its source again: `docs/report/REFERENCES_CHECKED.md`. A name stands here only where we read it on the page or in the register of papers.
