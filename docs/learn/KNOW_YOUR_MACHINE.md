# Know your machine

A study guide for the student who builds GrappStar. When you have worked through it, you can explain every part and every number alone, with an empty table in front of you.

![The three things the machine does. A drawing, not to scale.](fig/mission.png "125 mm")

### How to use it

1. Read one part a day. Look at the picture, then at the real or printed piece.
2. Close the guide. Answer the questions under **Say it in one sentence** aloud, in your own words. If you get stuck, read that part again.
3. Work out one of the ten sums a day, on paper, without looking.
4. In the last week do the fifty questions with somebody who knows nothing about the machine.

### Three words that you must never mix up

| Word | Meaning | Example |
|---|---|---|
| measured | somebody held a tool to a real thing and wrote it down | the drill motors take about 700 mA when they are held still |
| calculated | worked out by hand or by a simulation from other numbers | the throw of 4.8 m |
| guessed | nobody knows yet; a sensible number was put in so that the sums can go on | the strength of the wiper motor, 6 N m |

**Nothing has been shot and no drill has been in soil yet.** So nearly every number here is calculated, and some of them stand on guesses. Say that before anybody asks.

**And know our own answer: most likely none of our machines is worth building.** Part 8 says why. This guide explains how the machine is meant to work, not that it does. **"What it does" in this guide always means: what it is drawn to do.**

### Who made what

Most of the drawings, the programs, the simulations and the texts of this project were made by an AI tool, step by step, following the student's goals and decisions. People chose the goals, threw ideas out, printed, built, wired, measured, and found the faults of the first big plastic dart. This guide was written by an AI too. It is for learning only. Do not copy its sentences into a competition entry: an entry has to be your own words, and it has to say honestly how AI was used.

### What is inside

<!-- contents -->

# 1. The mission in one minute

A small rover stands on a steep or soft slope. Its wheels spin and dig themselves in. Pushing harder makes it worse, because the ground under the wheels is what gives way.

The machine on its back is meant to help in another way. It should throw a dart on a thin line up to about 5 m ahead. The dart should turn itself the right way up and turn two drills into the soil. Then the line is tied to the ground, not to the wheels. The winch should wind the line in, and the rover climb along it. Then the drills should turn backward, the dart let go, and the winch fetch it home for the next throw. By our own sums the weak step is the drills: in most garden soil they will not get in (part 7).

Keep two ideas in mind: **the anchor comes back by itself**, and **one single motor draws, shoots and winds**. Do not say that it is the first of its kind (part 8 tells you why).

### The chain of events

If you know this table by heart, you can answer most questions. Each step has to work before the next one can.

| Step | What should happen | How the machine would know that it worked | Size, calculated |
|---|---|---|---|
| 1 Point | the rail cannot turn, so the whole rover is pointed at the target | the rover's camera | rail always at 34 degrees |
| 2 Draw | the motor turns forward in 24 small steps; after each one it turns back a little and winds up loose line | it counts bumps on a gear and watches the current | 9.7 mm a step, about 60 s in all |
| 3 Clear | everybody steps back; the red bar is out only now | people look | 20 m in front and 5 m to each side are empty |
| 4 Fire | a person confirms twice; the line is pulled tight; the big gear turns on to its gap | the contact "sled is home" closes | the push lasts 50 ms |
| 5 Fly | the drum is free, the line runs out behind the dart | video, tilt sensor in the dart | about 1 s |
| 6 Look | the rover computer judges the ground from the dart's video; a person decides | a score from 0 to 100 | GO from 60 on |
| 7 Stand up | the leg swings out and rolls the dart onto its belly | the tilt sensor feels which way is down | mostly 9 s, at worst 18 s |
| 8 Drill | the arms go down while the drills turn; the program asks the winch for a very gentle pull | the current of the drill motors | tips 46.5 mm deep, those of the black dart about 50, if the soil lets them in |
| 9 Test | the winch pulls with 15 N for 2 s | the line must not come in | 15 N is like 1.5 kg on a string |
| 10 Tow | the winch pulls the rover toward the dart | the motor's current shows the pull | 40 N, never over 50 N |
| 11 Let go | the drills turn backward, the arms fold up | drill current, tilt | |
| 12 Come home | the winch pulls the dart in, tail first, fast, then slowly up onto the sled | the contact "dart is in" closes | the whole round about 5 min |

The whole chain has run many times in a simulation with the real programs. **None of it has been done with the real machine.** Step 12, sliding back onto the sled, is the one that nobody has tried with any real part.

### Safety comes before every step

Glasses for everybody, an adult there, nobody in front, nobody within 5 m to the side but the person at the crank, the line tied on, one spring first. A launcher counts as loaded from the start of the draw. An adult asks the police in writing before the first shot, because the law on things that throw with springs is not cleared up yet.

**Say it in one sentence**

- Why does a stuck rover not simply get stronger wheels?
- What is the difference between this and a winch that is hooked to a tree?
- Which three steps can go wrong in a way that ends the mission, and what does the machine do then?
- Why must the test pull come before the tow?

# 2. The dart

![The three poses. In real use the leg pushes against the ground while the dart lies on its side or back.](../report/fig/fig03_dart_steps.jpg "150 mm")

160 mm long, 65 mm wide, 43 mm high when folded, 255 g (from the drawing, not yet on a scale). The newer black dart, round 11, is drawn with 258 g and 67 mm wide. It is designed for a pull of 75 N, half as much again as the program ever allows.

### The frame

**What it does.** The line pulls at the tail, the drills hold near the front. Everything between has to carry that pull. One single print does it: nylon with short carbon fibres. The line goes round a post in the tail that is part of the frame. A curved tunnel leads round the post, so you can thread the line from outside. The covers, the nose and the trays for the boards carry nothing. Five equal screws, no glue.

**Why this way.** Older darts were a shell of two halves with screws and a back plate. When the first full size one was printed in December, it turned out that the line pulled on a back plate that was only a cap. Others of its faults: the holder of the leg motor nearly fell out, nothing held the nose, there was no room for the wires, the drill tips were blunt, small tabs broke off. The present dart answers each of them. The new line tie took three tries: round the first two bars no hand could thread the line.

**What could go wrong.** The post is 5.8 mm thick and the pull goes across the printed layers, the weak direction. Its safety factor is 1.65 to 2.5, one of the lowest in the dart. So the tie is tested with hanging weights before any throw.

### The drills and their arms

![The drill during the tow. The line pulls to the left. The leaning drill has to push a whole wedge of soil out, and the soil pushes it forward and down.](fig/drill.png "165 mm")

**What they do.** Each drill is a printed screw, 16 mm thick, with its own motor inside. The two turn opposite ways, so that their twists cancel and the dart does not roll over. The arms swing down by about 50 degrees, and the tips point down and **back** toward the rover, like a tent peg.

**Why this way.** The pull tries to open the arms even further. There each arm meets a hard step in the frame, and this step carries the load. At 75 N each step takes about 198 N, because the finger on the arm sits only 14.6 mm from the axle: 198 N x 0.0146 m = 2.9 N m on each side. The small motor that swings the arms then carries nothing.

**What was tried and dropped.** First the drills swept sideways through the soil: that needed about 3.8 N m in moist loam, and the motor can give 0.21. Then thick drills with the motors inside: they might not have come out again. Then slim ones with the tips pointing **forward**: the pull went into the arm motor, 0.9 N m, four times too much. Now the arms are turned round and the load sits on solid plastic.

**What could go wrong.** Only the weight of the dart presses the tips down. By our sums that is about 26 g on each drill, and about 47 g with the long leg out in front, which the program does not do yet. A gentle pull of the line would help a little more, but the winch cannot hold so gentle a pull, and with more than about 1 N at the start the dart slides away. So in most garden soil the drills will not get in (part 7), and on a dry crust the tips will just scratch. Harder soil is not simply better: the drills may stop half way. Then the arms do not reach their steps, and the pull lands on the small motor after all. In that case let go and throw again. A drill that jams on a stone can even look like a drill that is fully in. Only the test pull shows the truth.

### The leg

**What it does.** The dart can land on its belly, its side or its back. The leg lies along its top. It swings out through 178 degrees, pushes against the ground and rolls the dart over. Then it folds back. A worm gear holds it without current.

**Why this way.** Older darts had a kick leg with a third drill in front. They could not get onto their belly alone. The new leg has one job only. In our computer simulation the dart got up after 1409 or 1410 of 1410 landings on smooth ground, level or sloping by up to 15 degrees, on loam and on sand, also from flat on the back. It was not tested with a real dart yet.

**What could go wrong.** The little socket between motor and leg is the part that breaks first (safety factor 0.78 without friction, 1.24 with it). It is meant to break first, because it is quick to print and change. On clods, in furrows and on slopes of 20 degrees and more the simulated dart fails more often, and a line that pulls stops it. Grass and roots are not in the simulation at all.

### The nose

Soft rubber-like plastic. It takes the hit and protects the camera that looks out of its hole. It snaps on with a small bead in a groove, so it needs no screw and comes off quickly.

### The electronics

A small computer board with WiFi, two motor drivers (each can run two motors both ways), a tilt sensor that feels which way is down, a current sensor, a small camera with its own video sender, two lithium cells and a converter that makes 5 V. **No wire runs along the line.** In a bench test the board became very hot after about 40 minutes, and nobody knows why yet.

![The dart taken apart. The covers, the frame and trays, the two arms with their drills, the leg and the soft nose, pulled apart.](../report/fig/fig04_dart_exploded.jpg "84 mm")

**Say it in one sentence**

- Follow the pull with your finger, from the line to the soil. Which parts does it go through, and which does it not touch?
- Why do the tips point back and not forward?
- Why do the drills turn opposite ways?
- What did the first big print show that no simulation had shown?
- Which part of the dart should break first, and why is that good?

# 3. The launcher

![The launcher with the dart in place. The two tall side plates carry everything.](../report/fig/fig02_launcher.jpg "106 mm")

### Springs, rail and sled

**What they do.** One, two or three pull springs hang between the front of the rail and the wide orange fork, the yoke. The yoke sits on a flat strip with teeth, the sled. The dart lies in the half pipe of the yoke. When the sled is pulled back by 241 mm the springs are long; when it is let go, they pull it forward and the yoke pushes the dart. Two soft rubber rings stop the sled, and the dart flies on.

**Why this way.** Springs can be tried one at a time: one for the first shots, three for the full throw. The rail stands at 34 degrees and cannot move. An older launcher could aim up and down, and needed a second motor, 202 printed pieces and about 213 hours of printing. The student threw that out. The price of the fixed angle is small: the best angle would throw less than 10 cm further.

**What could go wrong.** The strength of the springs is a guess until they are weighed. By our sums the rubber rings get about 400 N in one hit, perhaps 510. And there is **no gentle way back**: once the springs are drawn, only a shot empties the launcher, with the motor or with the hand crank.

### The big gear with the missing teeth

![The gap is the trigger. In these pictures the sled is drawn to the right.](fig/gear_gap.png "165 mm")

**What it does.** The big gear pulls the sled back tooth by tooth. In the layer that touches the sled only 27 of 40 teeth are left. When the gap comes round, no tooth holds the sled any more, and it goes.

**Why this way.** There is no separate trigger, no second motor, no hook under load. The shot is simply the end of the draw. That is also why the program stops the draw a little early, at 233 mm by its own count, and waits for a person.

**What could go wrong.** The first tooth has to find its gap on the sled again, or it lands on top of a tooth and jams. So the rubber rings are 3 mm longer than needed and hold the sled firmly in its place.

### The one-way bearings

A one-way bearing turns freely one way and locks the other way, like the back wheel of a bicycle. There are two. The first joins the motor's shaft to the gears of the draw, but only when it turns forward. The second sits in the big gear and stops it from turning back. So the springs cannot pull the sled forward again when the motor stops or turns back.

### The winch drum that clutches itself

![Drawn simply: in the real one the teeth of collar and drum stand side by side round the circle.](fig/collar.png "160 mm")

**What it does.** The drum sits loose on its shaft. Beside it sits a collar on a coarse screw thread, and a soft finger rubs on the collar. When the shaft starts to turn, the finger holds the collar back for a moment, so it screws itself along the thread: one way into the teeth of the drum, the other way out of them. In: the drum winds. Out: the drum is free and the line can fly out.

**Why this way.** Early plans had a reel like a fishing reel, then a drum that a second motor had to shift. The student wanted a plain drum and a line that leaves it straight, without a pulley. The collar needs no motor and no wire. It moves in or out within 29 degrees, and the sled only starts to move after 36 degrees. So the drum is always free before the shot can happen.

**What could go wrong.** If the finger is too weak, the collar does not walk. If the line is loose at the shot, the drum is jerked: 27 N on the line in place of 7 N. That is why the machine winds after each small step and once more just before it fires. A loose loop can climb over the rim, so only 9 m of line go on.

### The red safety bar

![The red bar goes through both walls of the rail, in front of the drawn yoke.](fig/bar.jpg "82 mm")

It goes through a window in both walls of the rail, just in front of the drawn yoke. With the bar in, the sled cannot come forward. There are two windows, because the machine stops earlier with one spring. It fits only in the last part of the draw (from 169 mm on), and **it stops the sled, not the dart**. So nobody stands in front, bar or not.

**Say it in one sentence**

- What is the trigger of this launcher?
- What would happen if the second one-way bearing were missing?
- How does the collar know which way to walk?
- Why is the line made tight just before the shot?
- What does the red bar not protect you from?
- Why did the student throw out the launcher with 202 printed pieces?

# 4. One motor, two directions

![The strongly drawn boxes do the work, the pale ones do nothing. The direction of the motor alone decides.](fig/two_ways.png "138 mm")

**What it does.** The motor is a 12 V wiper motor from a car. Gears with 16 and 44 teeth make it slower and stronger. They turn the main shaft, a six sided bar. Two things sit on it.

- **Forward:** the one-way bearing grips, the big gear draws the sled, the gap fires it. At the same time the collar has walked out, so the drum is free.
- **Backward:** the one-way bearing slips and the sled feels nothing. The collar walks in and the drum winds: it tows the rover or fetches the dart.
- **Off:** the motor has a worm gear. A worm can turn its wheel, but the wheel cannot turn the worm. So the springs stay drawn and the line stays tight without any current.

**Why this way.** One motor means one motor driver, one set of cables, less weight. A wiper motor is cheap, strong and slow, and its worm holds for free. The two jobs never happen at the same time, so they can share.

**What was tried and dropped.** A launcher with a separate winch needed two motors. A later one had a drum that a second small motor shifted between the jobs. Then came the idea to let the direction choose.

| ![Motor](../report/fig/fig06_motor.jpg "56 mm") | ![Launcher from behind](../report/fig/fig07_launcher_rear.jpg "56 mm") |
|---|---|
| Cut through the motor unit. The old output shaft does not turn any more, the white nylon wheel inside does. So the power is taken from this wheel. The loose ring forgives a mistake of 1.5 mm. | From behind. Three equal gears carry the turning from the main gear back to the drum. In an older drawing one wheel of 195 mm did this, and it looked likely to wobble. An odd number of gears keeps the direction. |

**The fuse.** Two bits of 1.75 mm printer filament hold the small gear on the motor's shaft. They should break at about 10 N m on the main shaft, 2.6 times what the draw needs. If something jams, a bit of filament breaks and not the machine.

**What could go wrong.** Nobody has measured how strong this motor is. The first test is simple: an arm on the shaft and a bottle of water. If it is too weak, use two springs, then other gears.

**Say it in one sentence**

- How can the same motor shoot and wind without shooting by accident while it winds?
- What does the machine do when the battery dies in the middle of a tow?
- Why is there a weak part in the drive on purpose?
- Why three gears in a row and not two?

# 5. The computers and the radio

![Three computers. The shaded boxes think, dashed lines are radio.](fig/talk.png "168 mm")

**What they do.** Three computers share the work, and each one keeps itself safe.

- **The launcher board** runs the big motor. It counts the turns with bumps on a gear, feels three contacts (sled is home, dart is in, one bump) and measures the motor's current. If the current is too high, it stops: 8 A in the draw, 6.5 A in the tow.
- **The dart board** runs four small motors. It feels which way is down, turns the dart up, drills, and stops when a drill jams or the battery is low. It makes its own WiFi.
- **The rover computer** (a Jetson, small but fast) looks at the pictures, runs through the steps of part 1 and shows a web page to the person. It gives orders, but it does not run the motors itself.

**Why this way.** A small board does one thing and does it at once, many times a second. A big computer can see and plan, but it may be busy or restart. If it hangs, the small boards still know their limits. Video goes over a separate radio, because it needs a lot of room and must not block the orders. A cable along the line was left out: it would tangle and tear.

**What was tested.** For real: launcher board and rover computer talked for 10 minutes, about 22,000 orders, 0 mistakes. The dart's board answered 127 times over WiFi, 0 mistakes. Both were bare boards on a table with older programs. The launcher's program has never turned the real motor. On a PC, against a model of the machine: the launcher's program passes 616 of 616 checks, and 23 of 23 whole missions came to a safe end, with power cuts, a jammed drill, a lost WiFi link and an anchor that slips. Even so, a review of an earlier version found ways to an unwanted shot: it happened in 112 of 610 nasty test runs. They are closed now, 0 of 2,440 such runs with the new version. Remember this story: many passed tests do not mean that nothing is wrong.

**What could go wrong.** WiFi behind a hill or in wet grass. A tired battery that sags when the motor starts. A drawn launcher after a power cut: the program remembers "drawn" and never moves by itself, and a person has to look before it goes on.

**The power.** One rover battery: three cells, 11.1 V, 5.2 Ah. A 20 A fuse for the big motor, 10 A for the computer. The plug of the motor's wire is the emergency switch. Pulling it stops the motor, but **the springs stay drawn**.

**Say it in one sentence**

- Why are there three computers and not one?
- Who stops the motor when it pulls too hard: a person, the big computer or the small board?
- What still works when the WiFi is gone?
- What is the difference between "the program was tested" and "the machine was tested"?

# 6. The camera, and how it decides

![From the picture to the order. The computer advises, a person decides.](fig/decide.png "160 mm")

**What it does.** The camera in the nose films the flight and the landing. The program throws away blurred and broken pictures, cuts out the middle of the sharp ones and measures simple things: colour, brightness, how rough it looks, how many edges there are. It compares them with examples of six kinds of ground and gives each kind points: hard ground 90, loose soil 65, plants 55, sand 25, rock 15, water 0. A steep place loses points. 60 and more is GO, 40 to 59 is UNSURE, less is NO GO. A picture that is too dark is always NO GO.

**Why this way.** The rover camera cannot see the ground from close by. The dart is there anyway, so it looks where it lands. The program is no big neural network: it uses a few measurements that you can print out and check. And it does not give orders. **A person looks at the pictures and decides**, and a person gives the order to fire.

The test that counts comes after the picture: the winch pulls with 15 N for 2 s. If the line comes in, the anchor does not hold, whatever the picture said. In the tow the program watches the same thing.

**What could go wrong.** The examples it learned from were drawn by a computer, not filmed. On such made up pictures it was right about 9 times out of 10, and it never said GO on sand, rock or water (0 of 24). Real grass, shadow and mud will be harder. A picture also cannot see how hard the soil is 5 cm down. And the points are a choice, not a law: the soil sums of part 7 say that very hard ground may stop the drills half way, so its 90 points are open to doubt.

**Say it in one sentence**

- What does the program measure in a picture?
- Why does a human have the last word?
- Which mistake is worse: GO on bad ground or NO GO on good ground?
- Why is a pull test a better proof than a picture?
- Where did the training pictures come from, and why must you say so?

# 7. The ten numbers, worked out by hand

Take paper. All values come from the project's files. Each sum ends with what the simulation says and why the two differ. Use g = 9.81 m/s². The file sums.py beside this guide works every sum out again.

### 1. Energy in the springs

One spring pulls with 4 N at the very start (it is wound tight in the factory) and with 114 N more for every metre: **F = 4 N + 114 N/m x stretch**. That comes from the maker's list. Until the springs are weighed both numbers are guesses. At rest a spring is stretched by 24 mm, when drawn by 265 mm.

| ![Energy](fig/energy.png "62 mm") | ![Slope](fig/slope.png "60 mm") |
|---|---|
| Sum 1: the work is the area under the line. | Sum 4: the weight split into two parts. |

1. Force at rest: 4 + 114 x 0.024 = 6.7 N. Force when drawn: 4 + 114 x 0.265 = 34.2 N.
2. The force grows evenly, so take the middle: (6.7 + 34.2) / 2 = 20.5 N.
3. Work = mean force x way = 20.5 N x 0.241 m = 4.9 J for one spring, **14.8 J for three**.
4. The same with the school formula: opening force part 4 x 0.241 = 0.96 J, plus ½ x 114 x (0.265² - 0.024²) = 3.97 J, together 4.93 J.

**Trap:** ½ k x² alone gives 4.00 J. That is wrong here, because this spring does not start at zero force. **Simulation: 14.78 J.** The same, because it uses the same two guesses.

**A mistake that taught us something.** Until 23 December 2026 the project used 7 N and 125 N/m. The maker also says: at most 302 mm and 38.4 N. Put 302 mm into the old rule: 7 + 125 x 0.302 = 44.8 N. That does not fit. With 4 and 114 it does: 38.4 N. Every throw in the project got shorter by a sixth that day, before anything was built. **Always check two of your own numbers against each other.**

### 2. Speed of the dart

The springs do not push the dart alone. They also move the sled, the drum and part of themselves.

1. Moving mass: dart 0.255 + sled 0.152 + a third of the springs 0.053 + drum 0.032 = 0.492 kg.
2. Friction and weight on the rail eat about 2.15 J. Left: 14.8 - 2.15 = 12.65 J.
3. ½ m v² = 12.65 J, so v = √(2 x 12.65 / 0.492) = **7.17 m/s**, about 26 km/h.
4. In the dart itself: ½ x 0.255 x 7.24² = 6.7 J. That is only 45 % of the 14.8 J.

**Simulation: 7.24 m/s.** It follows the force and the friction in tiny steps, we took the friction as one lump. Without any friction it would be 7.8 m/s. The start is hard: 103 N on 0.492 kg is 21 g, twenty-one times the weight.

### 3. How far it flies

![Sum 3. The dart starts 0.47 m above the ground.](fig/throw.png "102 mm")

1. Speed forward: 7.24 x cos 34° = 6.00 m/s. Speed upward: 7.24 x sin 34° = 4.05 m/s.
2. It starts 0.47 m above the ground. Time in the air: (4.05 + √(4.05² + 2 x 9.81 x 0.47)) / 9.81 = 0.93 s.
3. Distance without a line: 6.00 x 0.93 = 5.57 m.
4. The line brakes. A soft finger on the drum gives about 0.46 N. Slowing: 0.46 / 0.255 = 1.80 m/s². In 0.93 s that costs ½ x 1.80 x 0.93² = 0.78 m.
5. Distance with the line: 5.57 - 0.78 = **4.8 m**.

**Simulation: 4.79 m** with three springs, 3.5 m with two, 1.7 m with one. It brakes along the whole path, we only took it off the distance. The brake is the biggest doubt: half of it gives 5.2 m, three times as much 3.6 m.

### 4. Force on a slope

Weight pulls straight down. Split it: **m g sin** pulls down the slope, **m g cos** presses into it. Wheels that roll freely eat about 0.2 of the pressing force. (Locked wheels eat 0.5 to 0.97 of it in dry sand, [measured by three laboratories](https://link.springer.com/article/10.1186/s40648-020-00183-0).) Take the launcher alone, 6 kg, on 30 degrees:

1. Weight: 6 x 9.81 = 58.9 N.
2. Down the slope: 58.9 x sin 30° = 29.4 N. Into the slope: 58.9 x cos 30° = 51.0 N.
3. Rolling: 0.2 x 51.0 = 10.2 N.
4. The line must pull 29.4 + 10.2 = **39.6 N**. Short form: 0.673 x weight.

Turn it round: the 38 N of sum 7 move 38 / (0.673 x 9.81) = 5.8 kg. That is rover **and** launcher together, and the launcher alone weighs about that much. A 50 kg rover needs 330 N. So today the machine can only help a rover whose own wheels still push. How much slowly turning wheels help is not known. ([An army rule](https://archive.org/details/Fm430.31RECOVERYANDBATTLEDAMAGEASSESSMENTANDREPAIR2006) says 40 % less pull, but only for vehicles on tracks.) That is a good thing to measure: the same slope, wheels rolling freely, then turning slowly.

### 5. Torque of the motor in the draw

Torque is force x lever arm. A gear with fewer teeth that drives one with more teeth turns more often and has to push less.

![Sums 5 and 6: the way of the torque, from the load back to the motor.](fig/torque.png "126 mm")

1. Three springs pull with 3 x 34.2 = 103 N. The big gear has a radius of 50 mm: 103 x 0.050 = 5.1 N m.
2. It is driven by 26 teeth on 40: 5.1 x 26 / 40 = 3.3 N m.
3. About 15 % is lost in the teeth: 3.3 / 0.85 = **3.9 N m** at the main shaft.
4. From 44 teeth to the motor's 16: 3.9 x 16 / 44 = 1.4 N m at the white wheel.

**Simulation: 3.9 N m at the main shaft, 1.98 N m at the white wheel.** The last number is bigger than ours, because small plastic gears under load rub a lot: the pair gives only 1.98 times the motor's torque, not 44 / 16 = 2.75. It is 33 % of the 6 N m that we guess for the motor. The motor is not measured.

A check of the way: each tooth moves the sled by 7.85 mm, so 27 teeth make 212 mm. The missing 29 mm come from the first tooth, which grips early, and the last, which lets go late.

### 6. Pull at the drum

1. The line should pull with 50 N. Over the edges it rubs, so the drum must pull with 50 x 1.09 = 54.5 N.
2. The full drum has a radius of 27 mm: 54.5 x 0.027 = 1.47 N m at the drum.
3. The drum turns 1.5 times when the main shaft turns once (30 teeth drive 20). **Faster means weaker**, so the main shaft must push 1.5 times harder: 1.47 x 1.5 = 2.21 N m.
4. Five gears and the drum rub: only 65 % arrives. 2.21 / 0.65 = **3.4 N m** at the main shaft. At the white wheel 3.4 / 1.98 = 1.72 N m, 29 % of the guess.

With sum 9 this takes 1.5 + 3.4 / 1.13 = 4.5 A. **The rule in the program** says nearly the same: 16.6 N of pull for each ampere above 1.5 A, less 1.5 N, so 4.6 A for 50 N.

**Trap:** until December 2026 the project's own table gave 0.82 N m and 2.9 A for this pull. Line 3 was done the wrong way round there, divided by 1.5. Check with energy: the drum turns 1.5 times for one turn of the shaft, so the shaft has to push 1.5 times as hard. The filament fuse would let go at about 149 N of line pull.

### 7. How well the drills hold

The most important number, and the least certain. The simple school picture: a drill in the soil is a short leaning post. It holds as long as the soil in front of it can press back. **Force = pressure of the soil x area.** Take settled, moist garden soil (loam):

1. Length in the soil: 46.5 mm deep, leaning at 49.75°: 46.5 / sin 49.75° = 61 mm. Area seen from the front: 0.016 m x 0.061 m = 9.8 cm², that is 0.00098 m².
2. Loam sticks to itself. We take a stickiness of 5 kPa. Soil in front of a post gives way at a factor times the stickiness. The factor is 3 at the surface and grows to 9 deep down; half way down (23 mm) our 16 mm drill it is 3 + 0.5 x 23 / 16 = 3.72. So 3.72 x 5 = 18.6 kPa.
3. The weight of the soil helps a little: 3 x Kp x 18 kN/m³ x 0.023 m = 3.5 kPa. Kp = 2.8 is a number for soil that slides at 28°.
4. One drill: (18.6 + 3.5) kPa x 0.00098 m² = 22 N. Two drills: 43 N. The points are thin, so take 85 %: 37 N.
5. The drill leans, so this force has two parts. Forward: 37 x sin 49.75° = 28 N. Down: 37 x cos 49.75° = 24 N.
6. The down part and the weight of the dart press the belly on the ground, and it rubs with about half of that: 0.5 x (24 + 2.5) = 13 N.
7. Together: 28 + 13 = **41 N**.

| Ground | Stickiness, weight, slides at | School sum | Better sum | Likely |
|---|---|---|---|---|
| settled moist garden soil | 5 kPa, 18 kN/m³, 28° | 41 N | **38 N** | 20 to 60 N |
| freshly dug garden bed | 2 kPa, 12.5 kN/m³, 28° | 19 N | **17 N** | 10 to 28 N |
| dry sand | 0 kPa, 16 kN/m³, 32° | 8 N | **6 N** | 3 to 14 N |

**True only if the drills get in.** In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested. That is with the leg out in front and the rope loose. Where the drills really stop, only 6 to 8 of 100 such soils hold 38 N (14 to 42 if the top 2 cm are firm); a twenty minute test by hand decides. **The better sum** does two things more. It looks at the whole wedge of soil that the leaning drill has to push up and out. And it balances the whole dart. The line pulls 18 mm above the ground, the drills hold about 25 mm below it: 38 N x 0.043 m = 1.6 N m tip the **nose up**. When the nose rises, the drills come out a little and hold less. In this sum that ends the hold in every soil, not a broken part. A second sum says that the soil gives way first. The last column comes from 200 made up soils of each kind, and is a little wider still, because the formulas are not exact.

**The simulation is no help here, and this is the best lesson of the project.** Older papers say 49 N in loam and 17 N in dry sand "from the simulation". But the simulation had been **told** that one drill holds 25 N in loam and 7 N in sand. Two drills and a rubbing belly, and out come 49 and 17. Nobody found a source for the 25 and the 7. A simulation gives back what you put in. Only a pull test with a luggage scale can settle this number.

### 8. How long the batteries last

**Dart.** Board, video, camera and sensors take 0.43 A at 5 V (from data sheets).

1. Power: 5 x 0.43 = 2.1 W. The converter wastes 15 %: 2.1 / 0.85 = 2.5 W from the cells.
2. The cells give about 7.4 V: 2.5 / 7.4 = 0.34 A.
3. Use 90 % of 0.7 Ah: 0.63 Ah. Time: 0.63 / 0.34 = 1.85, **a bit under 2 hours**.

**Rover.** 11.1 V x 5.2 Ah = 58 Wh, of which you should use 80 %: 46 Wh. The rover computer may take up to about 25 W: 46 / 25 = 1.84, also a bit under 2 hours. On average it takes about 19 W: 2.4 hours. One draw takes 0.9 Wh at the very most. So the computer empties the battery, not the shots. Nothing of this is measured.

### 9. Current of the motor

The current of such a motor grows evenly with the torque. We guess 1.5 A when it runs free and 12 A when it is held still at 6 N m.

1. Between free and held still are 10.5 A. At the main shaft the motor can then hold 1.98 x 6 = 11.9 N m. So each ampere gives 11.9 / 10.5 = 1.13 N m.
2. The draw needs 3.9 N m: 3.92 / 1.13 = 3.5 A.
3. Add the free current: 1.5 + 3.5 = **5.0 A**.

**Simulation: 4.97 A** with three springs, 3.8 A with two, 2.7 A with one. This number has a job: the program stops the draw at 8 A, the filament fuse breaks at about 10.5 A, the wire fuse is 20 A. First the program, then the plastic, last the wire.

### 10. Mass

1. Dart: printed 81.7 + 15.5 + 6.9 + 17.0 = 121 g. Motors, boards, cells, screws, wires 134 g. Together **255 g**.
2. Launcher: printed 3.0 + 0.86 + 0.05 = 3.9 kg. Motor 1.28 kg (not weighed), bearings 0.24 kg, small parts 0.6 kg: **about 6 kg**. With battery (0.34 kg) and dart **about 6.6 kg**.

This comes from the drawing (volume x density), not from a scale. [A university launcher of 2025](https://doi.org/10.1109/ICRA55743.2025.11128100) weighs 0.543 kg; ours is about 11 times heavier. And look at sum 4: on 30 degrees it needs 40 N for itself, more than the 38 N we expect in good garden soil. So a next machine would have to be light: at most 0.8 kg for a rover of up to 5 kg, with the line 12 cm above the sand or lower.

# 8. Honest limits

Judges trust people who know what their machine cannot do. Learn this part best.

### What has never been tested

- No shot has been fired. No drill has turned in soil. Nothing of the present launcher is printed.
- The springs are not weighed. The wiper motor's strength is not measured.
- Nobody has pulled a dart home onto a sled.
- No simulation had real grass, roots, stones, wind or mud.

### What is real

Early experiments with ropes and small reels by hand. Small prints of dart and launcher. The motors and the current sensor of an older dart on a breadboard. The wiper motor, changed to two wires, running on its driver. The first full size plastic dart, its parts tried for fit, with a list of its faults. The second one, printed, not put together yet. The rover camera, calibrated. The radio and the cable, tested with bare boards.

### A simulation gives back what you put in

![How the old 49 N came about. Nothing about the soil was found out here.](fig/echo.png "118 mm")

The 49 N stood in the project's papers like a result. It was a guess that had gone round in a circle. A new sum that did not use the simulation gave 38 N, and 17 N for a dug bed (if the drills get in). So ask of every number: **was this put in, or did it come out?** The simulation of the tow did show something: the dart does not roll over and its arm motor carries nothing. It showed nothing about the strength of soil.

### Most likely, none of them

We put all our guesses for a stuck rover of 3 kg into one sum. In **58 of 100** imagined places no machine of ours is worth building. In 32 it is a scoop that a person lays down by hand before the crossing, in 10 a small screw that is also set before (in none, if the lower of our two sums for soil is right). **Nothing thrown is among them.** The same scoop thrown would free the rover in only 9 to 13 of 100 missions. Broad wheels with ribs help more than any of the machines. These are guesses, not measured chances. What could turn it round: how hard a dug in rover is to pull while its wheels turn slowly. We judge 0.3 of its weight (0 to 0.8). If it needs as much as with locked wheels, the 58 become 98.

Two more rules for honest answers. **No answer before all rounds that were planned are done:** 12 in the garden, 6 with the cart in sand, 5 with the scoop. **The same sum on another computer proves the sum, not the machine.**

### What is weak

| Weak point | Number | What you should be able to say about it |
|---|---|---|
| Dry sand | about 6 N, likely 3 to 14 N | Which ground is this machine for, and which not? |
| Its own weight | about 6 kg, needs 40 N on 30 degrees | How much pull does it use up for itself? What could be lighter? |
| Small pull | the program allows 50 N at most | Why is it a demonstrator and not yet a rescue machine? |
| Hard ground | the drills stop half way or do not bite | How would the machine notice, and what does it do then? |
| Many parts that can fail | motors, cells and a radio are thrown | What do you gain in return? |
| No way back | drawn springs can only be shot off | What are the safety rules for this? |

What helps, by the same sums: turn the wheels slowly while winching (how much it helps must be measured), swing the arms down to 60 degrees in place of 50 (about 20 % more hold), and above all depth. Drills twice as deep would hold 2 to 3 times as much, but they need a stronger motor.

### Others were there before

In 2025 [a university team working with NASA](https://doi.org/10.1109/ICRA55743.2025.11128100) showed a small rover with a spring launcher, a plough anchor of 250 g on a line and a winch. It pulls itself up and can throw again. They **measured** 75 N on average in dry beach sand (five pulls, 58 to 90 N, the highest force of each, after 60 cm of dragging; the plough was not thrown for this). We only calculate 3 to 14 N there. In dry sand theirs is far better, and their launcher weighs 0.543 kg. An older project in the US had an anchor that is thrown, stands up and drills itself in. A patent of 1974 has a rocket thrown anchor that rights itself, for armoured vehicles. And a German patent of 1986 (DE 36 17 566) has the whole chain: throw, stand up, screw in, winch. So never say "first" or "nobody has done this". Name the patent of 1986 and the work of 2025 before a judge does.

What a web search did not show in one machine: an anchor that screws itself in, is checked with a test pull, screws itself out and is wound home, with one motor for drawing, shooting and winding. A search is not a proof. **Read before a judge asks:** [AGAINST.md](AGAINST.md), the strongest argument against this machine.

### How to talk about it

- Say **"in our model"** or **"designed for"**. Do not say "it holds" or "it flies".
- Give the number, then the doubt, then the test that will settle it.
- When you do not know: say so, and say how you would find out.
- An old paper of the project promised 1000 N, over 20 times too much. Say what you learned.
- When asked about the AI: tell what it did, what you decided against it, and what you found with your own hands. Have one example ready with a date.


# 9. Questions, answers and words

### Fifty questions

Say each answer aloud before you look it up. The numbers of the answers are the same.

**Level 1: know the parts**

1. What does the machine do for a stuck rover?
2. How many motors does the launcher have? How many does the dart have?
3. At what angle does the rail stand?
4. How far should three springs throw?
5. What is the line made of, and how thick is it?
6. How many drills does the dart have, and which way do they turn?
7. What is the long leg for?
8. What does the red bar stop?
9. Which part is the trigger?
10. What is the soft nose for?
11. How does the dart talk to the rover?
12. What does the big gear do?
13. What does the motor do when it turns backward?
14. How heavy is the dart? How heavy is the launcher?
15. What is the highest pull that the program allows?
16. What are the two bits of filament for?
17. Who decides if the dart may drill?
18. Where does the line hold on to the dart?
19. What is the test pull, and how strong is it?
20. Which kinds of ground are bad for this anchor?

**Level 2: understand why**

21. Why do the drill tips point back toward the rover?
22. Why do the two drills turn opposite ways?
23. Why does the collar walk in and out by itself?
24. Why does the line have to be tight before the shot?
25. Why can the launcher not turn up and down?
26. Why do the springs stay drawn without current?
27. What would happen without the second one-way bearing?
28. Why is ½ k x² alone the wrong sum for these springs?
29. Why does only about half of the energy end up in the dart?
30. Why does the dart fly less far than the simple throw sum says?
31. Why does loam hold better than dry sand?
32. Why does the winch pull a little while the drills go in?
33. Why must the pull stay under 40 N when the dart is nearer than 2 m?
34. Why three equal gears in place of one big wheel?
35. Why is the frame one single print?
36. Why is video sent on a different radio?
37. Why does the draw go in 24 small steps?
38. What did the first full size print teach?

**Level 3: defend it**

39. How does the program know how hard the line pulls, without a scale?
40. An older paper of yours says 49 N "from the simulation". Where did this number really come from?
41. How sure are you about 38 N, and what limits the hold in your sum?
42. A launcher of 6 kg on a slope of 30 degrees: what does that mean for you?
43. How is your work different from the 2025 launcher, and where is theirs better?
44. What pull does a 50 kg rover need on 30 degrees, and can you give it?
45. The camera program is right 9 times out of 10. What is the catch?
46. What happens when the power goes off with the springs drawn?
47. Your motor may be weaker than you guess. How do you find out, and what then?
48. The program passed 616 of 616 checks. Is it free of mistakes?
49. Which test would you do first, and what result would make you change the design?
50. What did the AI tool do, and what did you do?

### Five tasks: explain it to a ten year old

1. Explain with a tent peg and a string why the drills lean back. Let the child pull.
2. Explain the big gear with a paper wheel that has teeth on one side only.
3. Explain the one-way bearing with the back wheel of a bicycle.
4. Explain torque with a door: push near the hinge, then at the handle.
5. Explain why "the computer says 5 metres" is not the same as "we measured 5 metres".

You have passed when the child can explain it back to you.

### Answers

Short on purpose. Yours should be longer and in your own words.

**Level 1**

1. It should throw an anchor ahead, the anchor should hold in the soil, and the winch should pull the rover to it.
2. The launcher one, the dart four: arms, leg, two drills.
3. 34 degrees, always.
4. About 5 m, calculated.
5. Braided plastic fibre (Dyneema), 1 mm.
6. Two. They turn opposite ways.
7. It rolls the dart onto its belly.
8. The sled. Not the dart.
9. The gap in the big gear.
10. It takes the hit and protects the camera.
11. By WiFi. The video has its own radio.
12. It pulls the sled back, then lets it go at the gap.
13. It winds the line: towing or fetching the dart.
14. 255 g, the black one 258 g. About 6 kg. All from drawings.
15. 50 N, like 5 kg on a string.
16. They are the fuse of the drive and break first.
17. A person, after the program's advice.
18. Round a post in the tail that is part of the frame.
19. 15 N for 2 s, before the tow.
20. Dry sand (too loose), a dry crust, gravel and rock (the drills do not get in).

**Level 2**

21. The pull then presses each arm onto a hard step, and the soil pushes the drill down, not out.
22. Their twists cancel, so the dart does not roll.
23. A soft finger holds it back while the threaded shaft turns in it.
24. A loose line would jerk the drum: about 27 N in place of 7 N.
25. Fewer parts. The best angle would only win less than 10 cm.
26. The motor's worm gear cannot be driven from behind, and a one-way bearing locks the big gear.
27. The springs would turn the big gear back while the motor winds.
28. These springs start with 4 N, not with zero.
29. The sled, the springs and the drum move too, and friction takes some.
30. The line rubs and brakes, about 0.46 N.
31. Loam sticks together. Dry sand only has its weight.
32. A gentle pull should press the tips into the soil. Too much makes them skate, and by our sums the winch cannot hold so gentle a pull.
33. The line then bends steeply over the front and would push the sled off its place.
34. The big wheel looked likely to wobble in the drawing. Three small ones on firm posts should not; an odd number keeps the direction.
35. The pull never has to cross a screw, a joint or glue.
36. It needs much room and must not block the orders.
37. After each step the loose line is wound up, and the program can check.
38. Loose holders, tight joints, no way for the line, no room for wires, blunt tips, thin tabs.

**Level 3**

39. From the motor's current: about 16.6 N for each ampere above 1.5 A. It has to be set with a luggage scale first.
40. It was put in: 25 N for each drill, two drills, a bit of rubbing. The simulation gave it back. A sum about the soil itself gives 38 N, likely 20 to 60 N, if the drills get in at all.
41. Not very. The drills may not even get in. If they do: a factor of 1.5 up or down. Our sums disagree about what gives way first: in one the nose tips up, in another the soil breaks. A film of the pull decides.
42. It needs about 40 N only for itself, more than we expect to hold. It must get lighter, or the wheels must help.
43. Theirs is measured, lighter and far better in dry sand. Ours screws itself in and out, needs one motor for all, and is meant for soil that sticks together.
44. About 330 N. No, that is more than six times what the program allows.
45. It learned from pictures made by a computer, and it was tested on the same kind.
46. The springs stay drawn. The program remembers it, moves nothing, and a person looks first. Only a shot empties it.
47. An arm on the shaft and a bottle of water. Then two springs, or other gears.
48. No. The version before passed its checks too, and a review still found several ways to an unwanted shot. Checks only find what somebody thought of.
49. Yours. A good one: pull a stick, then a drill, out of real soil with a luggage scale. Write your guess down before you pull.
50. Yours. Be exact, use dates, do not make either part bigger.

### Glossary

| Word | Plain meaning |
|---|---|
| anchor | something that holds fast in the ground; here the dart with its drills |
| ampere (A) | how much electric current flows |
| battery capacity (Ah) | how many hours it can give one ampere |
| bead and groove | a small ridge that snaps into a slot, like the lid of a box |
| bearing | a ring that lets a shaft turn easily |
| breadboard | a board for trying circuits without soldering |
| calibrate | compare with something known and set the zero and the scale |
| carbon fibre nylon (PPA-CF) | strong, stiff printing plastic with short carbon fibres |
| centre of gravity | the point where you could balance a thing on a finger |
| cohesion | how strongly soil sticks to itself; dry sand has none |
| collar | a thick ring on a shaft |
| contact | a small switch that tells "it is here" |
| converter | makes 5 V out of the battery's higher voltage |
| current sensor | measures amperes; shows how hard a motor works |
| drum | the spool that the line winds onto |
| efficiency | the part that arrives; 0.65 means 35 % is lost |
| energy (J) | stored work; 1 J lifts 100 g by one metre |
| filament | the plastic string that a printer melts |
| firmware | the program inside a small board |
| friction | what holds two surfaces back when they slide |
| gear ratio | teeth of one gear against teeth of the other |
| inertia | things resist being sped up or slowed down |
| input | a number that you put into a sum or a simulation |
| insert | a brass nut melted into plastic |
| Jetson | the small, fast computer on the rover |
| kPa | pressure; 1 kPa is 1000 N on a square metre |
| lever arm | distance from the turning point to the line of the force |
| loam | normal garden soil: sand, silt and clay mixed |
| motor driver | a switch for big currents that a small board can control |
| newton (N) | force; 10 N is about the weight of 1 kg |
| one-way bearing | turns one way, locks the other |
| pitch | the way a screw goes in one turn; ours 12 mm |
| plough anchor | an anchor that digs in like a plough when it is pulled |
| pull test | pull until it moves and read the scale |
| safety factor | what a part can carry, divided by what it gets |
| simulation | the machine worked out in a computer, only as good as what was put in |
| sled | the sliding strip with teeth that carries the yoke |
| tilt sensor | feels which way is down and how fast it turns |
| torque (N m) | turning force: force x lever arm |
| TPU | rubber-like printing plastic |
| worm gear | a screw that drives a wheel; the wheel cannot drive the screw |
| yoke | the wide fork that the springs pull and that pushes the dart |
