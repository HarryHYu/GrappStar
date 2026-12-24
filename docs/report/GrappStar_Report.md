# GrappStar: a thrown anchor that screws itself into the ground

Engineering report. A design study of a small rover recovery system, before field tests. State of 24 December 2026.

> **Read this first.** No complete system has been built. No shot has been fired with the present design. No drill of the dart has been in soil. So every number for distance, turning upright and holding force in this report comes from a calculation or a simulation. Section 10 lists the few things that were built and measured. Most of the drawings, sums and texts were made by an AI tool under the direction of one student (section 14). This is a draft: two gaps marked [GAP] wait for the student's photos and own words.

@@toc

## Summary

**The answer today: most likely, build none of our machines.** For a rover of 3 kg we put all our guesses into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is a scoop, half of them only laid out by hand, and in 10 a small screw that is set before the crossing. The thrown dart is not among them. These are guesses, not measured chances. Good wheels help more than any of the machines (section 8).

**What we wanted.** A small rover that is stuck in soft ground throws an anchor on a line and winds itself out. The anchor is a dart of 160 mm. It should land, turn itself upright and screw two drills into the ground. Afterwards it unscrews itself, and the winch brings it home.

**What we calculated.**

| Question | The sums say | What speaks against it |
|---|---|---|
| How far does it fly? | 1.7, 3.5 and 4.8 m with 1, 2 and 3 springs | the springs were never weighed |
| Does it turn upright? | on smooth ground, level or sloping by up to 15 degrees: after 1409 of 1410 simulated landings | in the same simulation only 45 of 60 on bumps of 20 mm and 42 of 90 in furrows |
| Do the drills get in? | mostly not in settled garden soil: 15 to 24 of 100 soils by two sums, more in a dug bed and in sand | nobody has tried one drill yet |
| How hard in settled, moist garden soil? | about 38 N, 20 to 60 N is likely, but only if the drills get in all the way | at the depth they really reach only 2 or 10 N, by two sums [S52] |
| How hard in dry sand? | about 6 N, 3 to 14 N is likely, calculated, only if the drills get in | a plough of the same mass was **measured** at 75 N by others |
| Does the rover stay on its wheels? | a 5 kg rover tips onto its nose at 27 N | the line leaves 55 cm above the ground |

**Where our own reviewers proved us wrong.** Our springs were counted too strong. Our holding force was an input, not a result. "Turns upright in all landings" was true only on flat ground. Our test rule was unfair to the rival. The pull that a stuck rover needs was too low by half. Section 6 tells all of this, because it is the most useful part of the report.

**What it means.** The present machine weighs about 6 kg and pulls from too high up. By our own sums it cannot free a small rover from sand. It is a test bench for the idea, not a rescue tool. A plain tent stake of 14 g, set by hand, held 243 N in loam in a test by others. That is more than any anchor we have drawn.

**What comes first.** Not more design. One drill of the dart turned into the garden by hand, 20 minutes. The small screw the same way, and pulled, one hour. Then a stuck cart of 5 kg in dry sand on two mornings, with locked, free and turned wheels, and the scoop beside it. These tests decide which machine is worth building, or that none is. More than 200 guesses for them were written down before the first test.

## 1. What we wanted

Wheels need the ground to push against. In loose sand or on a wet bank they only dig a hole. The Mars rover Opportunity was stuck in a small dune in 2005 for more than five weeks [R12]. Spirit drove into a hidden crater full of soft sand in 2009 and never got out [R13] [R14]. On Earth a driver walks out with a ground anchor and a winch line. A robot has nobody who can do that.

These goals came from the student and steered the design:

| Goal | What it led to |
|---|---|
| Only one motor on the rover side | the direction of the motor picks the job |
| The dart must work however it lands | a leg that turns it upright |
| The pull must never rest on a small motor | arms that press on printed stops |
| The dart must come back and be used again | drills that unscrew, a tail that slides into the launcher |
| Printed on one hobby printer, from parts already in hand | plain screws of one size, no bought gears, a fuse made of printer filament |

**Does anybody need it?** We looked only after most of the design was done, and that was too late. We read 25 public reports of robots that got stuck [S36]. Five were never recovered. But 9 were caught on hard things such as rails and pipes, 5 were in mud, and **only 3 in loose soil**. Those three weigh 40, 104 and 470 kg, too heavy for our anchor. Nobody in these reports asks for a thrown anchor. An earlier list of 22 other cases shows the same split: all 8 from space, dunes and sand tests were in loose sand, none of the other 14 [S34]. These are collections, not counts of how often things happen. They say: the problem is real, and our answer fits only loose sand and Moon-like soil.

**Not getting stuck is better.** A Mars rover was once told to drive 10 m and moved 5 cm [S34]. A rover that compares the way its wheels turned with the way it really moved can stop before it digs itself in. That costs nothing and weighs nothing. By our judgement noticing the slip early helps most, before any anchor. But it must be quick: by our sums a small rover in loose sand can no longer back out after a tenth of a turn of its wheels, or after several, depending on how hard its motor pushes [S46]. So it should stop at once. That number is not tested either. A program that warns from the camera picture alone exists. In made-up clips it found 148 of 150 stuck rovers and raised no false alarm in 450 [S48]. **On real recordings by others it was bad:** a big robot in snow and forest dug itself in, and with the real pictures the warning came in time in 1 of 8 cases, and in none of them when it did not know the speed of the wheels. Even with its true speed it was 7 of 18, and half of the dig-ins took under 2.6 seconds [S55]. A thrown anchor is a last resort, for a rover that is already stuck where nobody can walk.

## 2. What others did

This section rests on web searches in English, not on a professional patent search. A specialist may know more.

**The closest work is the Resettable Land Anchor Launcher of 2025** [R1]. A spring launcher on a rover of half a metre throws a 250 g plough on a line. A winch winds the springs, pulls the rover and brings the plough home. It was built and measured. With the anchor the rover climbed a 17 degree slope of artificial Moon soil, without it 15 degrees.

| | The 2025 launcher [R1] | This project |
|---|---|---|
| State | **built and measured** | drawn and calculated |
| Anchor | plough, no motor, no battery | two drills, 4 small motors, battery, electronics |
| Mass of launcher and winch | 543 g | about 6 kg |
| Hold in dry sand | 75 N on average, 58 to 90 N | about 6 N, 3 to 14 N |
| How that number was made | five level pulls: dragged 60 cm to bury it, then the highest force in up to 60 cm more | calculated pull at which the dart **starts** to move |
| Same number for the other anchor | unknown: the pull at its first movement was not given | unknown: the dart was never dragged |

The two holding forces are therefore not made in the same way. The tests in section 11 count both anchors by one rule. Still, in dry sand the plough is clearly better, simpler and proven.

**Nearly every single idea is older.** A thrown rescue projectile with arms and a line: Germany 1923 [R20]. A rocket thrown anchor that rights itself, so that an armoured vehicle can winch itself out: 1974, expired [R25]. A launched anchor that turns upright and drills in, for bridging rivers: a US application that was abandoned [R2]. Two drills that turn against each other: 1965 [R8]. Hinged spikes that a pull drives deeper: 2022 [R17]. A root-like device that pushes itself into the soil and holds about 120 N upward: 2025 [R4]. Claws for walking robots in loose Moon-like soil were simulated and also tried with a robot arm: 2016 [R27]. Robots have also helped themselves without any anchor in the soil, by inching [R21], by walking on their wheels [R22], and with a line round a tree [R23].

What may be claimed today is narrow: *we combine a thrown, self righting, self drilling anchor with one that unscrews itself and is reeled home for reuse, in a small printed machine. We have not found this combination published, in searches in English only.* This is a claim about a design, not about a machine that works.

**How does a small anchor compare at all?** Figure 1 shows forces that others measured, against the mass of the part in the ground.

![Figure 1. Force held against own mass. Filled: measured by others, in different soils and depths. Hollow: our designs, calculated, never tested. Grey lines: equal force for each kilogram. Table with all sources: docs/report/paper/anchors_table.csv.](fig/fig15_anchors.png "136 mm")

It shows that weight alone does not make an anchor, and that a stake set by hand beats all our drawings. It does **not** show which shape is best, because soil, depth and direction change from point to point. A stake cannot fly, and it needs somebody who pushes it in. That push is what a light thrown thing does not have.

## 3. How it works, step by step

![Figure 2. The three poses of the dart, from its CAD model. In real use pose B happens while the dart lies on its side or back.](fig/fig03_dart_steps.jpg "132 mm")

1. **Draw.** The motor turns forward and pulls a sled back against one to three springs, in 24 small steps.
2. **Fire.** A person gives the order. The big gear comes to a gap without teeth, the sled is free, the springs throw the dart. The line runs off the drum.
3. **Turn upright.** A sensor feels how the dart lies. The leg swings out and pushes it over.
4. **Drill.** Both arms swing down and back. The drills turn opposite ways, so their twist cancels. The winch pulls very gently meanwhile.
5. **Check.** The dart reports its tilt and the current of its drills by radio. The rover gives the line a small test pull.
6. **Tow.** The same motor, turned backward, winds in the line. The program stops at 40 N and never allows more than 50 N.
7. **Come home.** The drills unscrew, the arms fold up, the winch pulls the dart in, tail first.

## 4. The dart

| ![Stop](fig/fig05b_stop.jpg "66 mm") | ![Dart](fig/fig04_dart_exploded.jpg "66 mm") |
|---|---|
| **Figure 3a.** Cut through one drill arm in its working position. The finger on the arm lies on a step in the frame. The tow presses it there. | **Figure 3b.** The dart taken apart. Grey is the frame, red are the arms with their drills, orange are leg and nose. |

**One frame takes the force.** The line is tied round a post in the tail that is part of one single print, the frame, made of nylon with carbon fibre. The covers, the nose and the trays carry nothing. Five equal screws hold the dart together.

**The arms rake back like a tent peg.** They swing down by 50 degrees, and the tips point back toward the rover. When the line pulls, the soil tries to open the arms further, and each arm meets a hard stop in the frame. At 75 N each stop takes about 197 N. The arm motor carries nothing then. (In the simulation it carries exactly 0.00 N m. That is no finding: the stops in the model are rigid, so it cannot give anything else.) This works only when the arms are all the way down. If the drills stop early in hard ground, a pull of about 10 N could already be too much for the small motor.

**The drills are printed screws** with a motor inside, 16 mm wide, with a sharp point. They reach 46.5 mm deep. The dart talks to the rover by WiFi, there are no wires in the line.

## 5. The launcher

![Figure 4. The launcher with the dart in place, from its CAD model. Green are the two side plates. The rail stands at 34 degrees, always.](fig/fig02_launcher.jpg "88 mm")

One car wiper motor does everything. Turned forward, a one-way bearing grips and the big gear draws the sled. Turned backward, that bearing slips, a collar on a coarse screw joins the drum, and the winch winds. Without current the motor's worm gear holds. No separate trigger is needed: the gap in the big gear is the trigger. If something jams, two bits of printer filament break first.

This is a neat answer to the goal "only one motor". It is also the reason for the weight. Of the about 6 kg, about 2.9 kg exist only because of the car motor and because one motor does two jobs [S37]. The line leaves 55 cm above the ground, because the barrel stands on top of the gears. Both turned out to be the wrong price (sections 7.6 and 8).

## 6. Where we were proved wrong

On 23 and 24 December several further runs of the AI tool were told to attack the work. They wrote their own sums first and compared later. **They are the same kind of tool that made the design, so they are not independent.** They share its blind spots. Even so they found this:

| We said | What is right now | How it was found | What we learned |
|---|---|---|---|
| Three springs store 18.1 J, the dart flies 5.8 m | **14.8 J and 4.8 m** | second sums from the start: our spring law did not fit the maker's own two limits [S38] | check an input against its source before the sum |
| The dart holds 49 N in loam and 17 N in dry sand | **38 N and 6 N**, with wide ranges | somebody had typed 25 N and 7 N for each drill into the simulation. It gave them back [S30] | a simulation cannot find out what you tell it |
| The drills go in | **open, mostly no in settled soil:** past 2 cm in 15 and 24 of 100 soils by two sums. First they said 0 and 50 | real garden soil, measured by others, is 2 to 5 times as hard as we had guessed [S32] [S33]. Then we used turning tests by others [S50] | the first 2 cm decide everything |
| It turns upright in all 170 runs | on slopes of 10 to 15 degrees only 414 of 880, with program 4.7 | a simulation with the dart's real program on slopes and rough ground [S35] | flat ground proves little |
| The drills need 5.5 s | 9 to 15 s, a careful guess | the motor's speed was the one at 12 V, the dart has 7.4 V [S38] | |
| A stuck 10 kg rover needs 56 N | **about 118 N with locked wheels,** about 30 N if they turn slowly | two teams found the same mistake: the old number came from one car pulled out with a jerk [S34] | the wheels matter more than the anchor |
| Turning wheels save 40 % | withdrawn | the source says it for tracks and says that it does not hold for wheels | read the sentence after the one you like |
| Our drills are tested against a plough, stop at 60 cm | both up to 120 cm, best pull of each | the rivals began to measure only after 60 cm [R1] [S39] | our rule had nearly decided the result |
| The launcher's program passed all its tests | with one sticking contact 112 of 610 draws ended in a shot nobody had ordered. None in 2,440 after the repair | a reviewer wrote a second model of the machine [S40] | the same head wrote program and tests |
| A light launcher with a scoop holds 55 N in dry sand | **about 30 N.** 55 N belongs to a bigger scoop that this launcher cannot throw | two sums for the small one give 25 and 38 N, and in some sands it does not dig in at all [S41] | compare the parts that belong together |
| To get the drills in, let them turn longer: number one on our list of free tricks | at most 2 more soils in 100. The steady pull on the line helps more | the same team followed the hole second by second and corrected itself within hours [S49] | a good idea still needs its sum |
| Anchor, winch and launcher fit any small rover | a 5 kg rover tips at 27 N | launcher and rover were put into one sum for the first time [S31] | look at the whole machine early |

Two faults were found by reality, not by sums. The student printed an earlier dart and found nine things that did not work with real hands and real plastic (section 10). And photos of the real motors showed that both small motors had been drawn a quarter turn wrong. Several checks had missed it.

**A referee read this report too** [S42]. The review is right that such sums must not be called independent, that chances which are judgement must not look like results, and that the "9 to 15 s" and the 38 N could not be worked out again from the text. This version changes that. Only the last step behind the 38 N still needs the program (appendix B). Our answer to every point: `docs/review/peer_review/ANSWER.md`.

## 7. What we calculated

All of this is calculated or simulated. Appendix B says what each model knows and what was guessed, and gives the sums that can be done again by hand.

### 7.1 Throw

Each spring gives 4.9 J, three give 14.8 J. About 2.1 J go into friction. The rest moves 492 g: dart, sled, a part of the springs and the drum. That gives 7.2 m/s, and the dart carries 6.7 J.

| Springs | Speed | Distance with line | Time in the air | Highest push on the dart |
|---|---|---|---|---|
| 1 | 3.8 m/s | 1.7 m | 0.57 s | 6 g |
| 2 | 6.0 m/s | 3.5 m | 0.77 s | 15 g |
| 3 | 7.2 m/s | 4.8 m | 0.88 s | 21 g |

![Figure 5. Calculated distance against the angle of the rail. The bars show what happens when the soft finger brakes the drum less (0.25 N) or more (1.5 N) than the assumed 0.5 N.](fig/fig09_range.png "118 mm")

The brake on the drum matters most: between the lightest and the hardest one the distance falls from 5.2 to 3.6 m. Without a line the dart would tumble, the gentle pull at its tail keeps the nose forward. Other springs that still fit the maker's limits give 4.4 to 5.2 m.

### 7.2 Turning upright

![Figure 6. Simulated landings after which the dart stood upright with both drills at least 25 mm deep, on the same ground with the old and the new dart program. Not tested with a real dart.](fig/fig16_ground.png "128 mm")

Program 4.7 compared its tilt with level ground. On a slope the arms had already turned the dart upright, but the program did not see it, pushed on and threw the dart over again. Program 4.8 looks at how far the dart has turned. Now smooth slopes of up to 15 degrees work in the simulation. Bumps and furrows do not, because one drill hangs over a hollow. There 4.8 also takes a crooked dart for upright more often: 56 of 580 landings on rough ground, before 2. The line must lie loose: with 2 N of pull it fails. The real count will probably be lower.

### 7.3 Do the drills bite?

This is the largest doubt. Only the weight of the dart pushes a drill, and along the drill that is about 0.2 N, the weight of 20 g. A gentle pull of 3 N on the line raises it to 1.3 to 1.8 N. Both sums agree on this push. **More than about 1 N at the start is not useful, because the dart then slides away.** On 24 December both sums were corrected with 17 measurements by others of how much turning helps [S50]. Now they say, for 90 seconds with 1 N, later 2 N, on the line:

| Ground | First sum: past 2 cm | all the way in | Second sum: past 2 cm | all the way in |
|---|---|---|---|---|
| lawn | 10 % | 0 % | 6 % | 0 % |
| settled loam | **15 %** | 0 % | **24 %** | 1 % |
| dug bed | 39 % | 21 % | 81 % | 13 % |
| damp sand | 100 % | 69 % | 93 % | 29 % |
| dry sand | 100 % | 46 % | 100 % | 31 % |

Before that they said 0 and 50 % for settled loam. A turning cone kept 10 to 50 % of its push in those tests. Nobody we found has measured a small turning screw in garden soil. If loam behaves like stiff clay, 62 to 72 of 100 pass 2 cm. **Read the table as an opinion with a sum behind it, not as a chance.** Every holding force in this report is true only if the drills get in, **and the 38 N are for drills about 5 cm deep. In settled soil only 1 and 8 of 100 get that deep, by the two sums. Where they really stop, the middle hold is only 2 and 10 N, and 8 and 6 of 100 soils hold 38 N. If the top 2 cm are firm and not loose, 14 and 42 of 100 [S52].** One change of the program is worth trying, by our sums: a **steady** pull on the line instead of pulses. 1 N as soon as the arms are down, 2 N only when the drills are 2 cm in. Earlier, 2 N can drag the dart away [S49]. Turning longer helps little.

### 7.4 How hard does the dart hold?

A drill that leans in the ground pushes a wedge of soil up and back. Its weight, stickiness and friction give the force. Then the whole dart is balanced: weight, belly, tail, both drills and the line. This was done for 200 random soils of each kind [S30].

![Figure 7. Calculated pull at which the dart starts to move. The plough was measured by others (R1), as the highest force after 60 cm of dragging, so the two are not made in the same way.](fig/fig11_soil.png "112 mm")

A second set of sums by the same kind of tool gave 35 N instead of 38, 16 instead of 17, 14 instead of 14 and 4.5 instead of 6 [S38]. That checks the sums, not the soil. We trust them to a factor of about 1.5 in loam and 2 in sand. Harder ground is not always better: there the drills stop part of the way in.

### 7.5 Where the old 49 N came from

For a long time this project said "about 49 N in loam and 17 N in dry sand". Those two numbers were inputs of the simulation, not results (section 6). Older papers and films may still show them. They are withdrawn.

### 7.6 Does the rover stay on its wheels?

The shot does little: a wheel hops less than 1 cm. The pull is not harmless. The line leaves 55 cm above the ground and levers the rover onto its nose. With 30 cm between the axles the rear wheels lift at 22 N (3 kg rover), 27 N (5 kg), 40 N (10 kg) and 53 N (15 kg) [S31]. The program does not notice it, because the pull falls while the rover tips. So today a hand test with a luggage scale has to come before every use, and the limit is two thirds of the tipping pull.

## 8. How much pull does a stuck rover need, and what follows

`need = weight x (drag + slope)`. The drag is the open number. One locked wheel, dragged through dry sand in a laboratory, needed 0.84 to 0.97 times its weight, **measured by others** [R26]. A wheel on a gear motor without power is such a locked wheel. For wheels that turn slowly while the winch pulls we use 0.3 times the weight. **That number is our judgement (0 to 0.8). Nobody we found has measured it on a rover that is dug in.**

| Pull in N, rover dug in to the axles, level dry sand | 2 kg | 10 kg |
|---|---|---|
| wheels locked | 31 (18 to 59) | 118 (78 to 206) |
| wheels turning slowly | 6 (0 to 16) | 29 (0 to 78) |

The launcher's own mass comes on top. This gives four conclusions [S43]:

1. **Turn the wheels slowly, or it does not work.** With locked wheels every machine we have or have drawn fails in sand.
2. **The present launcher cannot free a small rover from sand.** A rover of 2 or 3 kg tips before it comes free, and one of 10 kg needs more than the winch gives. A better anchor does not change that.
3. **The next machine must be light and pull low:** at most 0.8 kg for a rover of up to 5 kg, the line 12 cm above the sand or lower.
4. **All of this hangs on the judged 0.3.** The sand test comes before any new launcher.

![Figure 8. What gets a small rover out of dry, loose sand, by our sums. Only the darkest field rests on a measurement, and that one by others. Dashed fields rest on the judged number for turning wheels.](fig/fig17_map.png "120 mm")

Two next machines are drawn, none is built.

- **A light launcher** [S41] throws a scoop of 104 g for 3.0 m with one steel spring. It weighs about 0.8 kg and pulls 12 cm above the sand. The scoop holds about 30 N by our sums, not 55, and in 1 to 4 of 10 simulated sands it slips. With that it frees a rover of 2, 3 or 5 kg on the level only if turning wheels need less than 0.72, 0.53 or 0.35 of the weight. At 5 kg that is hardly more than our guess of 0.3. On a slope of 15 degrees it is not enough.
- **A screw that the rover sets before it drives in** throws nothing. It is lighter, and its own pull tests it before the rover takes a risk. It helps only a rover that has set it, and it can only pull it back. The weak point is the depth: by our newest sums a rover of 3 kg gets it only 2 to 4 cm into settled soil [S50].

**The likeliest answer is: none of them.** We put our guesses for a rover of 3 kg into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is the scoop, half of them only laid out by hand, and in 10 the screw [S51]. That counts only places where the rover is already stuck. With good wheels it seldom gets there: roughly, of 100 crossings one of our machines would be the answer in about 18 on narrow smooth wheels, in under 1 on ribbed ones 5 cm wide [S53]. One day earlier the screw was in front with 41. Then we found measurements by others which show that turning helps a screw into soil less than we had thought. A person with a rope is better wherever a person can stand. And good wheels may make the anchor needless in sand: by a sum that fits 18 measurements by others, a rover of 3 kg on ribbed wheels 15 cm high and 5 cm wide would need help in at most about 1 of 100 crossings, on the narrow smooth wheels of our cart in about half of them (42 to 84) [S53]. All this speaks against the idea this project began with, so it belongs into this report.

**On the Moon** none of the garden numbers may be used. The dart would weigh 0.4 N there, and nothing would push its drills in.

## 9. The programs

One program runs in the launcher, one in the dart, one on a small computer on the rover. A person on a web page still gives the order to arm and to fire. All were tested only against simulated machines [S40] [S44]:

| Test | Result |
|---|---|
| Launcher program 3.0.8, logic checks | 616 of 616 |
| The same against a second model of the machine, with sticking contacts, power cuts and swapped wires | no shot nobody ordered in 2,440 draws, before the repair 112 in 610 |
| Dart program 4.8 | 416 of 416 |
| Rover program | 579 of 579 fast tests, 29 of 29 slow ones |
| Whole missions with all three (launcher 3.0.8, dart 4.7) | 23 of 23 |

"616 of 616" shows that the program does what its tests ask. The same tool wrote both. When the program was told the wrong number of springs, 2 of 300 simulated launchers let go during the draw. So nobody may stand in front, whatever the program says. **No present version has ever run on a real board, and no motor has been moved by one.** How the picture program does on real video is unknown.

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
| **Full size plastic print of dart v36** | put together by the student, nine faults found | [S21] |
| Full size plastic print of dart v37 | printed, not put together yet | [S3] |

**The first real print taught more than all simulations before it.** The leg motor sat loose. Trays shook. Joints were too tight for a real printer. The line pulled on a cap instead of the frame. Small tabs broke off. The drill tips were blunt. There was no room for the wires. The next version answers each point: more play, screws instead of clicks, the line tied to the frame, sharp points. The lesson is to ask "can a hand do this?" as early as "is it strong enough?". Nothing of the launcher is printed yet.

## 11. What comes first

Our sums have done what they can. More than 200 guesses for these tests are written down with a date, and a program will compare them with what we measure [S54]. The order now, cheapest first:

| | Test | Time | What it decides |
|---|---|---|---|
| **1** | **One printed drill, turned into the garden by hand** with 150 g, 300 g and 1 kg of push [S45] | 20 minutes | if the dart is worth finishing as it is. Past 2 cm and still going in at least 2 of 3 tries at 150 g: go on. Then 10 tries more |
| **1b** | **The small screw, turned in by hand**, pressed with 0.9 kg like a rover of 3 kg can, then pulled where it stopped | one hour | if the screw stays in the race: it must hold 2.5 kg in 2 of the first 3 tries, then in 8 of 10 more |
| **2** | **The wheel test** [S47]. A small cart of 185 g in a box of salt on the kitchen table, dug in to the axles, pulled out with locked and with free wheels, eight rounds. Then the same outside with 5 kg in dry sand, and the scoop beside it | one evening, then one morning | if any light anchor can free a rover from sand. We expect that free wheels need about half as much: 0.7 instead of 1.4 times the weight at the table |
| 3 | Finish the plastic dart, weigh it, let it stand up on a slope of 10 degrees | some days | the simulation of section 7.2 |
| 4 | Weigh the springs and the wiper motor | 1 hour | the two largest guesses in the launcher |
| 5 | Dart against plough against scoop, one rule for all | two days | the main question below |

On the kitchen table the wheels are locked or free, not driven. In the sand a helper also turns them, because a real rover drives its wheels while the winch pulls. A plain tent stake should be pulled beside every anchor, as the honest control.

**Main question 1, fixed before the first pull:** which anchor, dart or plough, reaches the higher pull in settled, moist garden soil, when it may move up to 120 cm? **Main question 2:** the same in loose dry sand, with the scoop as well. Our sums expect the dart to lose there. Both answers are reported, whatever comes out.

**Rules.** Fix the number of tries before the start. Draw the order by lot. Always pull in pairs on neighbouring fresh ground. Count every try. **How many?** With ten pulls each and a scatter of 30 %, a factor of 2 between two anchors is found nearly always, a factor of 1.5 in 77 % of cases, 25 % more in only 30 %. For "does it go in" ten tries are weak: 0 of 10 still allows a true rate of 31 % (exact interval; the test kit uses Wilson's, which gives 28 %). Telling 30 % from 85 % takes about 15 tries each, so do 15.

**A pull limit hides the answer.** The frame in plain plastic (PLA) may be pulled with 4 kg, about 39 N. Our own best guess for settled soil is 38 N. So about half of all gardens would end at the stop and show only "at least 39 N". The holding test in settled soil therefore waits for the real frame with its limit of 8 kg. In a dug bed and in sand the plastic one is enough.

**Stop signs.** If the drill does not go in by hand, the drills are changed or dropped. If the plough clearly holds more in settled garden soil too, the drills go and the launcher idea stays. If wheels that turn still need more than 0.7 times the weight, nothing we have drawn is enough in sand, and we say so. All tables to fill in are in appendix C.

## 12. What is untested, and known weak points

**Untested:** everything in sections 7 and 8. The five numbers that matter most: if the drills bite, the drag of turning wheels, the strength of the springs, the strength of the wiper motor (guessed 6 N m, 4.5 to 12), and the strength of printed parts across their layers.

**Limits of the idea.** It needs good ground within 5 m, and a trap in sand often has firm ground round it, where the drills or a scoop may not bite. Rock, roots and hard clay are out. The pull limit of 50 N is far below what a 50 kg rover needs. The dart carries motors, a battery and a radio, and each can fail. Once the springs are drawn, only a shot empties the launcher.

| Weak point of the present drawings | What is known |
|---|---|
| Line post in the tail | factor 1.65 to 2.5 at 75 N. The allowed stress of the printed nylon is taken from data sheets with a cut for the layers, not from our own test |
| Small socket between leg motor and leg | gives first at the hardest push, factor 0.78 without friction. Made to be replaced |
| Leg on its back | needs up to 0.14 of the motor's 0.21 N m. On a 15 degree slope a motor 30 % weaker fails |
| Drills turning | the thread touches a rear corner of the body. A slope has to be filed there |
| Earth on the arm stops | 1 mm leaves an arm 4 degrees short. The stops must be brushed after every throw |
| Sled that hangs on the line after a jammed shot | no button brings it down safely. The emergency card says what to do |

"No collision" does not mean "ready to print", and "ready to print" does not mean "works".

## 13. Safety

Three drawn springs hold 14.8 J, and the dart flies with about 6.7 J. (The safety papers use a careful 8.5 J on purpose.) That can take out an eye. The sled hits its bumpers with about 400 N, perhaps more than 500. That can break a finger.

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

This has to be said plainly. **Most of the drawings, the programs, the simulations, the checks and much of the text of this report were made with an AI tool, Claude, under the direction of the student.** The student gave the goals, judged the results, made the decisions, and did the building and the testing by hand.

| Work | Who |
|---|---|
| Goals, rules, choice between designs | the student |
| CAD models, programs, simulations, sums | the AI tool, after the student's instructions |
| Printing, putting together, wiring, breadboard tests, measuring | the student |
| Finding the faults of the printed dart; seeing that a gear was too big and the drills too blunt | the student |
| Reviews | further runs of the same kind of AI tool |
| This report | drafted by the AI tool from the project files; to be checked and corrected by the student |

- Reviews by the same kind of tool share its blind spots. In this report "second sum" always means that, never an independent check.
- An AI tool can state a wrong number with great confidence. Section 6 is the proof. So nearly every number here names its source, and one real test counts more than any table.

**What stays, whatever the tests say.** This project began with a thrown anchor and has come to argue against it. That was found with sums, before the launcher was built. The tests now have to show if the sums are right.

**[GAP: in the student's own words. Which ideas were mine? Which decisions did I make, and why? What did I build with my own hands, and what went wrong? What can I explain without help? Where did I disagree with the tool, and who was right?]**

@@pagebreak

## Appendix A. Size, mass, print time, and how the design changed

| Item | Dart | Launcher | Source |
|---|---|---|---|
| Size | 160 mm long, 64.7 mm wide, 43 mm high when folded | floor plate 239 x 279 mm | [S3] [S11] |
| Mass, from the drawing | 252 g (round 10); 255 g for the version that was printed in plastic and used in the throw sums | about 6 kg with the motor, without a battery (5.5 to 6.4 kg) | [S2] [S31] |
| Mass, weighed | none yet | none yet | |
| Screws M3 x 8, brass inserts | 5 and 7 | 57 and 20 | [S10] [S11] |
| Print time | about 10 h | about 142 h | [S10] [S15] |
| Plastic | about 140 g with supports | about 4.9 kg | [S10] [S15] |
| Shop price of all parts together | about A$956 used, no labour, no postage. The team's own list, no open source | | [S29] |

| Version | What was new | Why it was left |
|---|---|---|
| Dart v26 to v31, November | a kick leg planted a third drill | could not lie on its belly by itself, drills swept sideways through the soil |
| Dart v32 to v34 | motors inside the drills, slim points, the righting leg | tips pointed forward, so the tow pulled the arms off their stops |
| Dart v35 | arms turned round, like a tent peg | the shell of two halves carried the load |
| Dart v36, December | one frame for all forces | printed for real, nine faults |
| Launcher of 3 November | one motor, fishing reel | no aim, bought parts |
| Launcher D50 | aims up and down | 202 printed pieces (197 different parts), 213 hours of printing |
| Launcher D51 to D59, December | fixed rail, the motor's direction picks the job | important parts hung on bits of filament, gears bound |
| Launcher D65, now | stronger plates after stress sums, room for every screw | too heavy, pulls too high (section 8) |

![Figure A1. OLD dart versions, for history only. None of these is the present design.](fig/fig12_old_darts.jpg "82 mm")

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

**Distance, with the line.** Without line and air the dart flies 5.5 m in 0.92 s. The brake on the drum pulls at the line with 0.46 N. On 255 g that is 0.46 / 0.255 = 1.8 m/s for each second. In 0.92 s it loses 1.8 x 0.92 x 0.92 / 2 = 0.8 m. 5.5 - 0.8 = 4.7 m. The full model gives 4.8. So the missing metre is the drum.

**Time to drill in.** The drill is 61 mm long in the soil, one turn is 12 mm, so 5.1 turns. At 7.4 V the free motor makes about 60 turns a minute: 5.1 s if every turn bites and nothing slows it. We write 9 to 15 s. That means that only 34 to 57 % of each turn counts. **This share is a guess,** no test stands behind it.

**Force on an arm stop.** At 75 N each arm carries a moment of 2.89 N m. The finger sits 14.7 mm from the axle: 2.89 / 0.0147 = 197 N.

**Pull for each ampere.** The winch motor is taken as 6 N m and 12 A when held, 1.5 A when free. Both are guesses for a wiper motor of this size. With gears, friction and a full drum this gives 16.6 N for each ampere, 50 N at 4.5 A. A luggage scale must replace this number before the first tow.

**Wedge of soil in front of one drill** (after McKyes and Ali 1977, written from memory by the tool and compared with published curves):

```
H = (W + C) / (cot(a + d) + cot(b + f))        largest level force of one drill
W = g z r/2 (w + 2s/3)                         weight of the wedge
C = c z (1 + cot b cot(b + f)) (w + s)         stickiness on its base
r = z (cot a + cot b)    s = z root(cot2 b + 2 cot a cot b)
```

z depth 46 mm, w width 16 mm, a lean 50 degrees, d friction on the drill, b the slip angle that gives the smallest H, c stickiness 3 to 8 kPa, f friction angle 27 to 33 degrees, g soil weight. The nose then tips up before both drills reach H, because the line pulls 18 mm above the ground and the drills hold below it. That last step needs the program: `kedge/soil/dart_hold.py`. For c 5 kPa and f 28 degrees it gives 30 to 41 N.

## Appendix C. Tables for the tests

The numbers 0 to 11 are those of the test kit (`testkit`). "Model says" was filled in before the tests.

| No. | What | How | Repeats | Model says |
|---|---|---|---|---|
| 0 | Mass of the dart as flown | kitchen scale | 3 | 252 to 255 g |
| 1a | Spring force against stretch | hang known weights, 6 points | 3 springs, 3 runs each | 9.9 J for 2 springs |
| 1b to 1d | Speed with 1, 2, 3 springs | phone at 240 pictures a second, ruler in the picture | 10 each | 3.8, 6.0, 7.2 m/s |
| 1e to 1g | Distance with 1, 2, 3 springs | tape, line on | 10 each | 1.7, 3.5, 4.8 m; from the floor about 0.1 m less |
| 1h | Lands nose first? | video from the side | all shots | yes |
| 2a, 2b | Turns upright, loam and sand | from real landings, also on a slope of 10 degrees | 30 | nearly always on smooth ground |
| 2c | Time to turn upright | video | same shots | median 8.8 s, simulation only |
| 3a | Drills go in, slack line, loam | depth with a ruler, seconds | 15 | may skate |
| 3b | Drills go in, 300 g pull, loam | same | 15 | past 2 cm, 1 to 2 N: 15 and 24 % |
| 3c | 3a and 3b in sand | same | 15 and 15 | mostly yes |
| 4a | Pull at the first slip, settled moist loam | luggage scale, fresh spot each time, **real frame only** | 10 | 38 N, likely 20 to 60 N (dug bed 17 N) |
| 4b | Pull at the first slip, dry sand | same, plastic frame is enough | 10 | 6 N, likely 3 to 14 N |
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

Paths start at the top of the project folder. S29 is a private note of the team and is not in the public copy, so a reader cannot check it. The program that builds this report compares the main numbers in the text with these files and stops if one differs.

| Mark | File | Used for |
|---|---|---|
| S2 | `kedge/out38/mass_props.json`, `kedge/out37/mass_props.json` | mass of the dart, round 10 and the printed version |
| S3 | `kedge/V37_PROGRESS.md`, `kedge/V37_LAUNCH_INTERFACE.md` | dart v37: sizes, rounds of change, checks |
| S4 | `kedge/phys37/calc37.json` | strength of the dart |
| S5 | `kedge/phys37/entry37.json`, `kedge/DART_PULLTEST.md` | drill entry, pull test, limits on the scale |
| S10 | `kedge/pack_v37/slices.json`, `kedge/pack_v37/hardware.json` | dart: print time, plastic, screws |
| S11 | `base/spec/D51.md` | how the launcher works, loads, limits, safety |
| S12 | `base/out/d51/physics/d51_physics.json`, `RANGE_NOTE.md` in the same folder | speed, distance, motor load, winch |
| S15 | `base/stages/plates.json` | launcher: print time and plastic |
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
| S42 | `docs/review/peer_review/REVIEW.md` | referee report |
| S43 | `docs/next_version/SYSTEM_SUM.md`, `docs/next_version/which_ground/PULL_SECOND_OPINION.md` | the whole machine on one page, with the map of figure 8; the pull that is needed |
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

## Appendix E. References

- [R1] "Resettable Land Anchor Launcher", IEEE International Conference on Robotics and Automation (ICRA) 2025, pages 13443 to 13449. https://doi.org/10.1109/ICRA55743.2025.11128100
- [R2] Tethers Unlimited, launchable tethered remote anchoring module, US patent application 2017/0121927 A1. https://patents.google.com/patent/US20170121927A1/en
- [R4] Root inspired anchor, 2025. https://arxiv.org/abs/2511.10901 (abstract and introduction read)
- [R8] US patent 3,181,631, two drills that turn against each other, 1965. https://patents.google.com/patent/US3181631 (abstract read)
- [R12] JPL, looking back at Purgatory Dune. https://www.jpl.nasa.gov/images/pia07999-looking-back-at-purgatory-dune
- [R13] The Planetary Society, rover update, May 2011. https://www.planetary.org/articles/05-26-mer-update
- [R14] The Planetary Society, Spirit becomes a fixed station, 2010. https://www.planetary.org/articles/2320
- [R17] Traction of interlocking spikes on a granular material, 2022. https://arxiv.org/pdf/2205.00840 (read in part)
- [R20] German patent 385832, rescue projectile with anchor, 1923. https://patents.google.com/patent/DE385832C/en (translation read in part)
- [R21] Push-pull locomotion for vehicle extrication, 2015. https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf (abstract and section 2 read)
- [R22] ESA, rover escapes from sand trap, 2021. https://www.esa.int/media/rover-escapes-from-sand-trap
- [R23] The robustness of tether friction in non-idealized terrains, 2022. https://arxiv.org/pdf/2208.10646 (abstract and field test read)
- [R25] US patent 3,828,497, ground anchors, rocket thrown and self righting, 1974, expired. https://patents.google.com/patent/US3828497A/en (read in part)
- [R26] Resistance of a locked wheel pulled through dry sand, 2020. https://link.springer.com/article/10.1186/s40648-020-00183-0 (abstract and tests read)
- [R27] Simulation of soft regolith dynamic anchors for celestial exploration, IEEE conference paper of 2016. http://larochelle.sdsmt.edu/publications/2015-2019/Simulation%20of%20Soft%20Regolith%20Dynamic%20Anchors%20for%20Celestial%20Exploration.pdf (abstract and introduction read)

The numbers have gaps because this version cites fewer works than the one before. All links were opened on 23 or 24 December 2026, R8 earlier. Names of authors are left out; a paper has to add them.
