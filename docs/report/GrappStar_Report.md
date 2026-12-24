# GrappStar: a thrown anchor that screws itself into the ground

Engineering report. A design study of a small rover recovery system, before field tests.

**State: 23 December 2026. Dart v37 (version 37, round 9) and launcher D65 (named after the last design decision that changed a shape).**

> **Read this first.** No complete system has been built. No shot has been fired with the present design. No drill of the dart has been in soil. So every number for distance, turning upright and holding force in this report comes from a calculation or a simulation. Section 10 lists the few things that were built and measured. Where a value is not known, the report says "unknown" or leaves the table cell empty.

> **How to read the brackets.** [S1] to [S34] are files of the project. They are listed in section 16. [R1] to [R26] are outside publications. They are listed in section 17. "Own sum" means a sum worked out in this report from numbers that have a source.

@@toc

## Summary

A small rover gets stuck when its wheels spin on soft ground or on a slope. A winch can pull it out, but only if something holds the other end of the line. In GrappStar a launcher on the rover throws a small dart on a line. The dart is meant to land, turn itself upright and screw two drills into the ground. The rover then pulls itself forward on the line. After that the dart unscrews itself, and the winch brings it back for the next throw.

**The dart** is 160 mm long and weighs 255 g in the drawing [S2]. One printed frame carries the pull of the line from the tail to the drill arms. When the arms are all the way down and the line pulls, they press against printed stops, so no motor has to hold the load.

**The launcher** uses one car wiper motor for everything. Turned one way it draws one to three springs and fires. Turned the other way it winds in the line. Two one-way bearings and a screw collar do the switching [S11].

**What the models predict, not yet measured:**

| Question | Model says | Main reason to doubt it |
|---|---|---|
| How far does it fly? | 1.7, 3.5 and 4.8 m with 1, 2 and 3 springs [S12] | the springs were never weighed |
| Does it turn upright? | on smooth ground, level or sloping by up to 15 degrees: after 1409 of 1410 simulated landings [S35] | not tested with a real dart yet. In the same simulation it fails on one in four landings on bumps of 20 mm, on half of them in furrows, and more and more on slopes of 20 degrees and up |
| How hard can the rover pull in settled, moist garden soil? | about 38 N, the weight of 4 kg [S30], **calculated, only if the drills get in (open question)** | depends on the soil: 20 to 60 N is likely, and only 10 to 28 N in a freshly dug bed |
| How hard in dry sand? | about 6 N, 3 to 14 N is likely [S30], calculated, only if the drills get in (open question) | weak even on paper |
| Does the rover stay on its wheels? | a 5 kg rover with the launcher tips forward at 27 N, before the dart lets go in settled soil [S31] | the rover was never measured |

**The biggest limits.** Whether the drills get into the ground at all is an open question (section 7.4). The launcher weighs about 6 kg, as much as the 38 N could pull up a steep slope. And the line leaves 55 cm above the ground, so it pulls the rover forward over its front wheels. In loose sand with freely rolling wheels that give no push the calculation says that the rover tips before it moves, whatever its weight (section 7.6). The present machine is a test bench for the idea, not yet a rescue tool.

**What is real so far:** a full size plastic test print of the dart before this one (v36), motor tests on a breadboard, link tests of the circuit boards, and early hand experiments. The test print showed clear faults. The present dart answers each of them (section 9) and is printed as a plastic test build, not put together yet [S1].

**Close relatives exist.** In 2025 a university team working with NASA showed a rover that throws an anchor on a line and winches itself along. They measured it in sand [R1]. An older US patent application describes a launched anchor that turns upright and drills in [R2]. A patent of 1974 describes a rocket thrown anchor that rights itself, so that an armoured vehicle can winch itself out [R25]. So the basic idea is not new. This project combines known ideas in a small printed machine.

**The next step is a test, not more design.** Section 11 gives the test plan with empty tables.

## 1. The problem

Wheels need the ground to push against. In loose sand, on a wet bank or on a steep slope the ground gives way, and the wheels only dig a hole. Two rovers on Mars show how costly this can be. Opportunity was stuck in a small dune in 2005, and getting it out took more than five weeks [R12]. Spirit drove into a hidden crater full of sand in 2009. It could not be freed, and NASA called it a fixed station in January 2010 [R13] [R14].

On Earth, a driver walks out with a ground anchor and a winch line. A robot has nobody who can do that. Its anchor must get out, take hold and come back by itself.

How much pull is needed? For a slow vehicle on a slope, the line must carry

```
pull = mass x 9.81 x (sin(slope) + drag x cos(slope))
```

At 30 degrees and a rolling drag of 0.2 this is 0.67 of the weight. So the 38 N that we calculate for garden soil (only if the drills get in, section 7.4) would move about 6 kg up such a slope if the wheels rolled freely and gave no push (own sum). Wheels that are held by their gears need far more, see section 12.1. That is 6 kg **in all**: rover, launcher and everything. The present launcher alone weighs about that much, so today it can only help a rover that needs a small extra pull. A lighter launcher and a stronger hold are the two things that matter most for the next version.

These goals came from the student and steered the design:

| Goal | What it led to |
|---|---|
| Only one motor on the rover side | the direction of the motor picks the job |
| The dart must work however it lands | a leg that turns it upright |
| The pull must never rest on a small motor | arms that press on printed stops |
| The dart must come back and be used again | drills that unscrew, a tail that slides into the launcher |
| The line must run straight, without a pulley | the drum sits behind the rail, in line with the throw |
| Printed on one hobby printer, from parts already in hand | plain screws of one size, no bought gears, a fuse made of printer filament |

## 2. Related work

This section rests on a web search in English [S25], not on a professional patent search. A specialist may know more.

**The Resettable Land Anchor Launcher (2025)** is the closest work [R1]. A spring launcher sits on a rover about half a metre long. It throws a 250 g plough anchor on a line. A winch motor winds up the springs and pulls the rover. A second small motor lets the trigger go. The winch then pulls the anchor back into the launcher. First the team dragged the anchor 60 cm so that it dug itself in. Then it pulled on. The result: 75 N on average (five level pulls, 58 to 90 N; each is the highest force during up to 60 cm of pulling, after a first 60 cm of dragging to bury it), in dry unprepared beach sand (single values read off its figure 9). With the line 30 degrees up it was only about 25 N. The line of our launcher rises about 15 degrees when the dart is 2 m away. With the anchor their rover climbed about 2 m up a 17 degree slope of artificial Moon soil, with three launches in 6 minutes. The wheels turned at the same time. Without the anchor the rover managed 15 degrees. The authors themselves call this only a 2 degree improvement and name an anchor made for loose soil as future work. So the question which anchor holds in which soil is open. It is no praise for our drills: loose soil is where our sums give them least. Their launcher, winch and trigger weigh 543 g together. Ours weighs about 6 kg [S31].

**The Remote Anchoring Module of Tethers Unlimited** was planned for bridging rivers [R2] [S25]. A mortar throws an anchor on a line. The anchor lands, turns itself upright, drills in and reports that it is ready. It is much larger, and it is not made to come back. We found no published test results. The application was abandoned.

**A ground anchor for armoured vehicles** was patented in 1974 [R25]. It can be thrown by a rocket motor from the vehicle. When the line is pulled it rights itself and digs in, and the vehicle winches itself up a river bank. The patent has expired. So a thrown anchor that rights itself, and a vehicle that pulls itself out on it, are more than fifty years old.

**Launched anchors for a telescope in a Moon crater** were studied at NASA's JPL [R3]. A lander would throw anchors with lines onto the crater rim. The team looked at screw anchors too, and chose a plough.

**A root inspired anchor (2025)** pushes a growing tip into the soil [R4]. The device weighs 300 g and holds 120 N on average, pulled upward, with roots 45 cm deep. It is placed on the ground, not thrown.

Other rovers use a second machine as the anchor: one half of JPL's DuAxel stays behind while the other half drives down a slope [R6], and another team used two rovers, one as the hook [R7]. An older robot shoots a hook and pulls itself along the line, but it grips objects, not soil [R5]. Single parts of our design are old too: two drills that turn against each other to cancel their twist [R8], screw feet with motors on drones [R9], and screw anchors for car winches [R10].

**Closer to our arms than any of these** are spikes on a hinge, tried in sand in 2022 [R17]. Pulled one way they drive themselves in, pushed the other way they come out. That is the idea of our raked drills. Anchors that a vehicle's own winch buries were patented in 1969 [R18], and one that nobody has to hold while it digs in, in 1995 [R19]. A thrown projectile with a line whose arms swing out was patented in Germany in 1923 [R20]. It was made for ships and shores.

**Other ways out need no anchor in the soil at all.** A NASA team measured that a rover which stretches and shortens like an inchworm pulls about 37 % of its weight, against 27 % when it rolls [R21]. For a 50 kg rover that is 49 N more, over the 38 N we expect from our dart. The ExoMars rover walks on its wheels out of loose sand [R22]. And a small walking robot has carried a line round a tree, so that a stuck rover eleven times its weight could winch itself free outdoors [R23].

| | The 2025 launcher [R1] | This project |
|---|---|---|
| Anchor | plough, digs in when pulled | two drills that turn opposite ways |
| Turns upright | a heavy tip rolls it over | a leg with a motor pushes it over |
| Lets go | the winch pulls it out | the drills turn backward |
| Motors on the rover side | winch motor and a small trigger motor | one |
| Parts inside the anchor | none, it is passive | 4 small motors, battery, electronics |
| Mass of launcher and winch | 543 g | about 6 kg, **calculated** |
| Hold in dry sand | 75 N on average (58 to 90; highest force of each pull, after 60 cm of dragging), **measured** | about 6 N, 3 to 14 N likely, **calculated** |
| Tested in soil | **yes** | **no** |

A plough is simpler, has no battery and already works. In dry sand it looks clearly better than our dart. The drills have to show by test what they add in firmer soil. This is the main open question of the project.

What can be claimed today is narrow:

> Launched tethered anchors for rovers have been shown before [R1], and a self righting, self drilling launched anchor was described by Tethers Unlimited [R2]. We combine the two ideas in a small, 3D printed system in which the anchor screws itself in, screws itself out again, and is reeled home for reuse. To our knowledge this combination has not been published [S25].

Until there are measurements, this is a claim about a design, not about a machine that works.

## 3. How it works, step by step

![Figure 1. The parts of the system and how they talk to each other. Solid lines are inside one machine. Dashed lines go between rover and dart. Drawn from the files S11, S17 and S18.](fig/fig01_system.png "165 mm")

![Figure 2. The three poses of the dart v37, from its CAD model. In real use pose B happens while the dart lies on its side or back: the leg pushes against the ground and rolls it over.](fig/fig03_dart_steps.jpg "160 mm")

1. **Draw.** The motor turns forward. A gear pulls the sled back tooth by tooth against the springs. After every small step the motor turns back a little and winds up the line that has gone slack. There are 24 steps of 9.7 mm. By the first estimate they take about 46 s together. With the present program they take about 60 s in the simulation [S11].
2. **Fire.** A person gives the order. The motor makes the line tight once more, then turns forward until the big gear reaches its gap without teeth. The sled is free and the springs throw the dart. The drum turns freely and lets the line out.
3. **Land and turn upright.** A sensor in the dart feels how it lies. The leg swings out and pushes it over until it is belly down.
4. **Drill.** One motor swings both drill arms down and back. The drills turn opposite ways, so their twist cancels. The winch pulls very gently meanwhile, because the tips bite better that way (section 7.4).
5. **Check.** The dart reports its tilt and the current of its drills by radio. The rover gives the line a small test pull.
6. **Tow.** The winch pulls the rover toward the dart. The program stops the pull at 40 N, and never allows more than 50 N. Nearer than 2 m it must stay under 40 N [S11].
7. **Let go.** The drills turn backward and the arms fold up.
8. **Come home.** The winch pulls the dart in, tail first. At the end it slides over the nose of the sled into the launcher. Nobody has tried this last step with real parts [S11].

## 4. The dart

![Figure 3. The dart taken apart. Grey is the frame with its caps and the two trays for boards and battery. Red are the two drill arms with their drills. The long orange part is the leg, the short one is the soft nose. The pale blue parts are covers that slide on.](fig/fig04_dart_exploded.jpg "108 mm")

### 4.1 One frame takes the force

The line pulls at the tail and the drills hold near the front. Everything between them has to carry the pull. In early versions this path went through a shell of two halves, screws and a back plate. Now it goes through one single print, the frame, made of nylon with carbon fibre (PPA-CF).

The line is tied round a post that is part of the frame, 5.8 mm thick, inside the tail. A curved tunnel leads round it, so the line can be threaded from outside. The dart is designed for a pull of 75 N, half as much again as the program allows. At 75 N the hand calculation gives the post a safety factor between 1.65 and 2.5, depending on how stiffly its ends are held [S4]. This is one of the lowest factors in the dart, so the tie gets its own pull test before the first throw.

The covers, the nose and the trays carry nothing. There is no glue. Five equal screws hold the dart together, all reached from outside [S3].

### 4.2 Arms that rake back like a tent peg

A tent peg stands with its head leaning away from the tent, so the rope pushes it deeper instead of pulling it out. The drills work the same way. The arms turn on an axle near the front. They swing down by about 50 degrees, and the tips point down and back, toward the rover [S3]. When the line pulls the dart backward, the soil pushes the tips forward. That tries to open the arms further, and there each arm meets a hard stop in the frame.

| ![Stop](fig/fig05b_stop.jpg "82 mm") | ![Line](fig/fig05c_tie.jpg "82 mm") |
|---|---|
| **Figure 4a.** Cut through one drill arm in its working position. The finger on the arm lies on a step in the frame. The tow presses it there. | **Figure 4b.** Cut through the tail, seen from above. The line goes round a printed post that is part of the frame. |

At a pull of 75 N each stop takes about 197 N, because the finger is only 14.7 mm away from the axle. The contact face has a safety factor of 13. The root of the finger is the weaker place, with 28.9 MPa and a factor of 2.8 [S4].

The motor that swings the arms has a worm gear and can drive about 0.21 N m. In the simulated tows it carried 0.00 N m, in every run. The two stops together took about 4.7 N m [S7]. This is the point of the whole layout. It works only when the arms are all the way down. If the drills stop early in hard ground, the arms hang half way, and a pull of about 10 N could already be too much for the gear of this motor [S30]. In an older version the tips pointed forward, and there the tow loaded this motor with about 0.9 N m, four times what it can drive [S23].

### 4.3 Drills, leg and electronics

**Drills.** Each drill is a printed screw with its motor inside. The tip is a sharp point, and the thread starts 1.2 mm behind it [S21]. The motor turns 100 times a minute at 12 V, but the dart's two cells give it 7.4 V, so about 60 times. With a pitch of 12 mm a drill then needs about 9 to 15 s to go in, if the soil lets it (own sum). The tips reach 46.5 mm deep [S3]. A bit of paperclip wire locks each drill on its arm, so that it cannot screw itself off [S21].

**Leg.** The dart can land on its belly, its side or its back. A long leg lies along its top and swings through 178 degrees [S3]. On its way it pushes against the ground and rolls the dart over. Then it folds back. A worm motor holds it when the power is off.

**Electronics.** A XIAO ESP32S3 board runs the dart. It has two double motor drivers for the four small motors, a tilt sensor, a current sensor, a small camera with its own video sender, and two lithium cells [S23]. There are no wires in the line. The dart talks to the rover by WiFi.

## 5. The launcher

![Figure 5. The launcher with the dart in place, from its CAD model. Green are the two side plates. The rail stands at 34 degrees, always.](fig/fig02_launcher.jpg "112 mm")

### 5.1 One motor, and its direction picks the job

| Motor | At the launcher | At the winch | Result |
|---|---|---|---|
| Forward | a one-way bearing grips, the big gear pulls the sled back | a collar screws itself out of the drum's teeth, the drum is free | draw, then fire |
| Backward | that bearing slips; a second one stops the big gear from turning back | the collar screws itself in, the drum winds | tow, reel in |
| Off | worm gear and second bearing hold the springs | worm gear holds the drum | holds without current |

Between the two jobs there are 36 degrees of free play. The collar needs 29 degrees to move in or out. So the drum is always free before the sled moves [S11].

The motor is a 12 V car wiper motor with its own worm gear. On the motor in hand the old output shaft no longer turns, but the white nylon wheel inside does. So the machine takes its power straight from that wheel [S14]. A loose ring with claws between wheel and new shaft forgives about 1.5 mm of error.

![Figure 6. Cut through the motor unit, from the building sheets. The white wheel is the part of the old motor that still turns.](fig/fig06_motor.jpg "84 mm")

### 5.2 Why the gears have the size they have

**From the motor to the main shaft: 16 to 44 teeth.** Three springs at full draw pull with 103 N. The big gear takes this at a radius of 50 mm, which is 5.1 N m. The gear that drives it has 26 teeth and the big gear 40, so the main shaft needs 3.3 N m, or 3.9 N m with friction [S12]. A wiper motor of this size gives perhaps 4.5 to 12 N m at its white wheel [S14]. That would be tight. The step from 16 to 44 teeth brings the need down to 2.0 N m, or 2.3 with dry gears. This is 33 % of a guessed 6 N m [S11] [S12].

**From the main shaft to the winch: three equal gears of 26 teeth.** The drum sits 24 cm behind the main shaft. Before, one large wheel with 76 teeth bridged this gap. It was 195 mm across and could wobble by about 2 mm at the rim. Now three solid gears, each 70 mm across, turn on posts that are held at both ends. An odd number of gears keeps the drum's direction. The price is friction: the winch pulls about 9 % less for the same current [S14].

**The big gear has a gap.** Only 27 of its 40 teeth reach the sled. When the gap comes round, the sled is free. No separate trigger is needed [S11].

**The fuse is made of printer filament.** Two pieces of 1.75 mm filament hold the small gear on its shaft. They should break at about 10 N m on the main shaft, 2.6 times what the draw needs [S12]. If something jams, they go first.

### 5.3 The winch

The line runs straight from the top of the drum to the dart, without a pulley or a bend. The drum has room for 12 m of 1 mm line, but gets only 9 m, so that a loose loop cannot climb over its rim [S11]. When the shot starts, the line is already tight. So the drum speeds up together with the dart, and the line pulls with 7.1 N at most. With slack in the line the drum would be jerked, and the peak would be about 27 N [S12].

![Figure 7. The launcher from behind. The line runs straight from the drum through the yoke to the tail of the dart. Three equal gears bring the turning from the main gear to the winch gear.](fig/fig07_launcher_rear.jpg "96 mm")

The winch winds 5 to 7 cm of line per second without load [S12]. So 6 m take about one and a half to two minutes (own sum). The current of the motor tells the program how hard the line pulls: about 16.6 N per ampere with 9 m on the drum, minus an offset [S12]. A pull of 50 N needs about 4.5 A. This number rests on a guessed motor and has to be calibrated with a luggage scale.

![Figure 8. The winch taken apart, from the building sheets. The orange collar runs on the coarse screw of the shaft and joins or frees the drum. The hand crank is for the first tests. The numbers belong to the building sheets.](fig/fig08_winch.jpg "122 mm")

### 5.4 What holds it together

Two flat side plates carry the rail and the axles. The rail's square lugs sit in square holes, so shape takes the load and the screws only keep the parts in place. Every part that must stay is held by a screw: a tight fit alone does not count. All screws are the same size. The weakest teeth of the winch have a safety factor of about 2.1 at a pull of 75 N [S12]. The weakest of the parts that take the shot has 2.4 [S11]. A review of the version before found several places that needed a better hold (section 12.2).

## 6. Size, mass, screws and print time

All values that still change are in this one table. Both columns are the versions of 23 December.

| Item | Dart v37 | Launcher D65 | Source |
|---|---|---|---|
| Size | 160 mm long, 64.7 mm wide, 43 mm high when folded | floor plate 239 x 279 mm | [S3] [S11] |
| Mass, from the drawing | 255 g: 121 g printed, 134 g bought parts and wires | about 6 kg with the motor, without a battery (calculated, 5.5 to 6.4 kg); moving sled 152 g, drum 41 g | [S2] [S11] [S31] |
| Mass, weighed | | | none yet |
| Balance point, folded | 82 mm behind the nose tip, 1.4 mm above the axis | | [S2] |
| Screws M3 x 8 | 5 | 57 (60 if the motor's old cover screws are gone) | [S10] [S11] |
| Brass inserts M3 | 7 | 20 (27 if those of the trial parts are not used again) | [S10] [S11] |
| Other small parts | 2 nuts M3, 4 paperclips | 2 bits of 1.75 mm filament (the fuse), 2 one-way bearings, 1 to 3 springs | [S10] [S11] |
| Print time | 10.2 h for the real dart; 9.7 h for the plastic test build | 156 h in 24 small files, trial parts included; the clean set of 15 plates takes 142 h | [S10] [S15] |
| Plastic | 141 g for the real dart: 100 g PPA-CF, 19 g PLA, 16 g PETG, 7 g TPU, with supports | clean set of 15 plates: 4.3 kg PLA, 0.58 kg PPA-CF, 0.05 kg TPU | [S10] [S15] |
| Shop price of the parts | together about A$956 used, A$1,211 to buy in whole packs | | no labour, no postage [S29] |

## 7. The models, and what they cannot tell

A model is only as good as its inputs, so they come first.

| Model | What it includes | What was guessed or left out |
|---|---|---|
| Throw [S12] | spring force, friction of the sled, mass of sled and dart, the drum that has to spin up, gravity, air drag, drag and weight of the line | spring strength from a data sheet; friction 0.30; how hard the soft finger brakes the drum; wind |
| Flight attitude [S6] | air forces on slices of the real shape, pull of the line, small pushes at the start | tumbling in three directions at once; gusts |
| Turning upright [S35] and tow [S7] | rigid bodies, motor limits, the dart's real program 4.8 inside the simulation, slopes, bumps, stones, furrows (tow: flat ground only) | grass, roots, sticky clay, soil that gives way under the body |
| Drill entry [S5] | balance of forces by hand, dart lying still | the soil itself: whether a tip bites is not calculated |
| Holding force [S8] [S9] | in the simulation a fixed largest force per drill; in an older sum a theory for piles pushed sideways [R11] | real soil; layers; roots; water; damage done by drilling |
| Strength [S4] [S11] [S12] | hand formulas at the most loaded places | print faults, ageing, heat, repeated load |

The main guessed inputs are listed in [S13]. The most important ones are the motor's strength (6 N m at the white wheel, range 4.5 to 12) and the springs.

### 7.1 Energy and speed

Each spring is stretched from 24 to 265 mm. A spring follows F = 4.0 N + 0.114 N for each mm, from the maker's two limits (38.4 N at 302 mm). So the force rises from 6.7 to 34.2 N [S11] [S12]. An earlier version of this report used a stronger spring (7.0 N and 0.125). An independent second calculation found that this did not fit the maker's own limits, and every distance fell by about a sixth. The mean force times the way gives the energy:

```
(6.7 + 34.2) / 2 x 0.241 m = 4.9 J per spring
```

Three springs store 14.8 J, and about 2.1 J go into friction. The rest moves 492 g: dart, sled, a part of the springs and the turning drum. The speed is then the square root of 2 x 12.64 / 0.492, which is 7.17 m/s. The full model gives 7.24 m/s [S12]. They agree because they use the same inputs. This checks the sums, not the springs.

| Springs | Energy | Speed | Distance with line | Time in the air | Highest point | Highest push on the dart |
|---|---|---|---|---|---|---|
| 1 | 4.9 J | 3.8 m/s | 1.7 m | 0.57 s | 0.69 m | 6 g |
| 2 | 9.9 J | 6.0 m/s | 3.5 m | 0.77 s | 1.01 m | 15 g |
| 3 | 14.8 J | 7.2 m/s | 4.8 m | 0.88 s | 1.25 m | 21 g |

All values are from [S12], for a launcher on the rover and level ground. From the floor they are about 10 cm shorter. The springs were never weighed: other values that still fit the maker's limit give 4.4 to 5.2 m with three springs.

![Figure 9. Calculated distance against the angle of the rail. The bars show what happens when the soft finger brakes the drum less (0.25 N) or more (1.5 N) than the assumed 0.5 N. Data: S12.](fig/fig09_range.png "128 mm")

The angle of the rail matters little between 30 and 42 degrees, so a fixed rail at 34 degrees costs almost nothing. The brake on the drum matters a lot. With three springs the distance falls from 5.2 to 3.6 m between the lightest and the hardest brake [S12]. But with a very light brake the drum throws loose line after the landing.

### 7.2 Flight

The balance point of the dart lies behind the centre of the air forces, so without a line it would tumble. The older v35 did this in the model [S6]. The line cures it: it pulls gently at the tail and keeps the nose forward. In the model the present dart flies nose first with one, two and three springs, with the rail at 34 degrees. The worst case is one spring and very little pull from the line. There the nose swings 44.4 degrees off the path, just inside the limit of 45 degrees that was set. One case fails: one spring on a rover that stands 13 degrees nose up [S6].

### 7.3 Turning upright

![Figure 10. How long the simulated dart needs to turn upright, against the way it lies after landing. Calculated. The marks for sand lie on marks for loam, because the same landings were used. Data: the random landings in S7.](fig/fig10_righting.png "128 mm")

The first simulation knew only flat, clean ground. The dart ended upright with its drills in the ground in all 170 runs, which are 125 different landings [S7]. The random landings on loam took 8.8 s in the median and 17.1 s at most [S7]. Landings on the back take longest.

On 23 December a second simulation asked the harder question: what about slopes and rough ground? It has the real program of the dart inside [S35]. The answer for dart program 4.7 was bad: on slopes of 10 to 15 degrees it got up only after 414 of 880 landings. The arms had already turned the dart upright, but the program compared its tilt with level ground, did not see it, and pushed on until the dart fell over again. Program 4.8 looks at how far the dart has turned instead. In the same simulation it got up like this:

| Ground | Program 4.7 | Program 4.8 |
|---|---|---|
| smooth, level or up to 5 degrees | 740 of 740 | 360 of 360 |
| smooth, 7 and 8 degrees | 618 of 800 | 410 of 410 |
| smooth, 10, 12 and 15 degrees | 414 of 880 | 639 of 640 |
| smooth, 20 degrees | 161 of 350 | 207 of 240 |
| smooth, 25 degrees | 83 of 260 | 135 of 210 |
| bumps of 20 mm | 34 of 60 | 45 of 60 |
| clods of 40 mm | 12 of 40 | 16 of 40 |
| one stone of 20 to 60 mm | 80 of 90 | 84 of 90 |
| furrows, 40 to 100 mm deep | 28 of 90 | 42 of 90 |
| a wall close behind the tail | 8 of 40 | 8 of 40 |

*Simulated, not tested with a real dart yet.*

"Got up" means upright, both drills at least 25 mm deep, and moved by less than 1 m. The line must lie loose. On steep slopes the dart mostly fails because it slides or rolls away. In furrows and on clods it often lies upright, but one drill stays too shallow. There 4.8 also takes a crooked dart for upright more often than 4.7 did (more than 20 degrees off the average ground: 56 of 580 landings on rough ground, before 2). On smooth ground up to 15 degrees that never happened with 4.8 (before: 45 of 2420). All this is calculated and was not tested with a real dart yet. The real count will probably be lower.

### 7.4 Do the drills bite?

This is the largest doubt in the dart. The arms swing round a hinge, so the arm motor cannot push a drill along its own length. Only the weight of the dart does that, and it gives about 0.2 N per drill. That is the weight of 20 g. A gentle pull on the line helps, because the tips point back: 2 N on the line gives about 1.3 N per drill, and 3 N about 1.8 N. With more than about 5 N the tips start to skate [S5].

So the winch pulls gently while the dart drills. The dart should creep back by about 11 cm while the arms finish their swing [S5]. Whether 1 to 2 N are enough to start a printed drill in real soil is unknown. A test with one drill in the hand can answer this in 20 minutes, so it comes first.

**Calculated, never tested. The hold counts only if the drills get into the ground, and the first 2 cm are the open question: two independent sums give anything from 0 to 50 % for ordinary garden soil with a gentle pull, more in a freshly dug bed or damp sand. A test of 20 minutes by hand decides it.** The two sums [S32] [S33], with 300 g on the line:

| Ground | First sum: both drills get in | Second sum: one drill gets past the first 20 mm |
|---|---|---|
| lawn | 0 % | 30 % (0 to 60) |
| settled loam | 0 % | 50 % (5 to 85) |
| dug bed | 0 to 35 % | 85 % (40 to 100) |
| damp sand | 42 to 93 % | 95 % (60 to 100) |
| dry sand | 38 to 80 % | nearly all |

Both agree on how hard the drills are pressed down. Both agree that with a slack line they mostly fail in loam and lawn. They differ on how much the turning helps, and nobody has published a number for loam. The second column is a judgement from several runs. **Every holding force in this report is true only if the drills get in.**

### 7.5 How hard can the rover pull?

For a long time this project said "about 49 N in loam and 17 N in dry sand". **Those two numbers were not results.** In the simulation, soil is one number: the largest sideways force that one drill can take. Somebody had typed in 25 N for moist loam and 7 N for dry sand [S8], and no source for them could be found. Two drills then give 50 N or 14 N, and the friction of the belly adds or takes a little. The simulation gave back what was put in. It is still useful, because it shows that the dart does not flip, slide off or break its arms before the soil gives way. It does not show how strong the soil is.

So the hold was calculated again from the soil itself, without using anything from the simulation [S30]. A drill that leans in the ground pushes a wedge of soil up and back. How much force that takes follows from the stickiness, the friction and the weight of the soil. Then the whole dart is balanced: its weight, belly, tail, both drills and the rope. The largest rope pull that the soil can still carry is the answer. This was done for 200 random soils of each kind.

![Figure 11. Calculated pull at which the dart starts to move, for four kinds of ground. Nothing here was tested. Data: S30; the measurement of the plough is from R1.](fig/fig11_soil.png "128 mm")

Three things follow:

1. **In settled garden soil about 38 N, somewhere between 20 and 60, if the drills get in.** That is an open question (section 7.4). In a freshly dug bed less than half of that. In dry sand almost nothing.
2. **Our calculations disagree about what gives way first.** The rope pulls above the ground, the drills hold below it, and this pair wants to lift the nose. In the soil calculation the nose tips up in every soil [S30]. In the second, separate calculation the soil itself gives way first in all but a hard lawn (`docs/review/second_sums.md`). A third one finds the two so close that it cannot say (`docs/review/attack_claims/sums.py`). The film of a pull will show it. The holding force comes out about the same in all three.
3. **Harder ground is not always better.** The program stops the drills before they get stuck, so that they can come out again. In firm soil they then stop part of the way in, and a dart that is half drilled in can hold less than one in softer soil.

The formulas agree with published calculations for a similar blade within about a third, but they are too low by a factor of 1.5 or more for a leaning spike in dry sand [S30]. Trust them to a factor of about 1.5 in loam and 2 in sand. Only a pull test can settle this.

### 7.6 Does the rover stay on its wheels?

In the calculation the shot does little. With the wheels held still a wheel hops less than 1 cm and the rover slides back less than 1 cm, if the balance point lies near the middle between the axles. With wheels that roll freely it goes back 1 to 5 cm [S31].

The pull is not harmless. The line leaves the launcher about 55 cm above the ground. The rover pushes against the front wheels, so a high line levers it onto its nose. With 30 cm between the axles the sums give:

| Rover without launcher | Pull at which the rear wheels lift |
|---|---|
| 3 kg | 22 N |
| 5 kg | 27 N |
| 10 kg | 40 N |
| 15 kg | 53 N |

So in settled soil a rover under about 9 kg tips before the dart lets go, and the program does not notice it: the pull falls while the rover tips. Three things help. A hand test with a luggage scale before the winch ever pulls gives the real tipping pull, and the limit is set to two thirds of it. For a 5 kg rover with the battery over the rear wheels, two wooden sticks that reach 20 cm ahead of the front wheels raise the tipping pull from 29 N to 74 N. And the next version should let the line pull from low down [S31].

### 7.7 The Moon

None of these numbers may be used for the Moon. Garden soil has a stickiness of 3 to 8 kPa, Moon soil 0.1 to 1 kPa by the values found on the Moon [R24]. The dart would weigh only 0.4 N there, so nothing would push the drills in. An Earth prototype can test the idea, but it cannot show that it works in space.

## 8. The programs, and how they were tested

Three programs work together. One runs on the board in the launcher and moves the motor. One runs in the dart. The third runs on a Jetson computer on the rover, reads the pictures and leads through the mission. A person on a web page still gives the order to arm and to fire.

Some rules are built in. After a power cut a drawn launcher starts again as "drawn" and moves nothing by itself. The motor stops when its current goes too high. The rover refuses to tow when the pull was never calibrated [S20].

The programs were tested against simulated machines: another program plays the motor, the springs, the line and the contacts, with friction and errors.

| Test | Result | Source |
|---|---|---|
| Launcher program 3.0.8 (the present one), logic checks | 616 of 616 passed, also with a lighter and a heavier motor in the model | [S17] |
| The same program against a second model of the machine, written by an independent reviewer: sticking contacts, power cuts, swapped wires | shots that nobody ordered: 112 in 610 draws with version 3.0.6, none in 2,440 with 3.0.8 | [S17] |
| Launcher program 3.0.3 (an older one), random orders, broken contacts and power cuts: 497 simulated hours, 7,600 shots | one shot with 15 mm of loose line, where the test allows 11.5 mm; nothing else | [S17] |
| Dart program 4.8, four test sets | 416 of 416, 19 of 19, 10 of 10, 13 of 13 | [S18] |
| Program on the Jetson | 467 of 467 fast tests, 19 of 19 slow tests | [S19] |
| Whole missions with all three programs (with launcher program 3.0.8 and dart program 4.7, 23 December) | 23 of 23, in one run | [S20] |
| Launcher drawings: do moving parts touch? | none in 37,036 positions of 94 parts, after two repairs (a contact lever cut into the rail, a wire loop of the dart rubbed on the sled) | [S28] [S14] |
| Dart drawings: do moving parts touch? | none with the drills standing still, in steps of 1 degree, and every part can be slid into place. **With the drills turning, the thread touches a rear corner of the body in 9 of 18 positions.** A slope has to be filed there | [S3] |

The 23 missions include power cuts, a jammed drill, a lost WiFi link, a line that catches, and a dart that drags at 20 N. They found real faults that were then repaired. One example: with a very short line, a test pull of 15 N peaked near 40 N, because the line went tight at full speed. One weakness stays: on a line shorter than about 3 m the real pull can be up to 18 N above the limit [S20].

The independent review of the launcher's program found eleven weak places. The worst: a front contact that sticks for some seconds could lead to a shot in the middle of a draw. All eleven are closed in version 3.0.8. Such a review was done once, by the same kind of tool, so more faults may be left.

One finding is a warning. When the program was told the wrong number of springs, 145 of 300 simulated launchers stopped with a fault, and 2 let go during the draw [S17]. So nobody may stand in front, whatever the program says.

The picture program was tested only on artificial pictures. With the flight log of the dart, its distance was wrong by 1.2 % in the median. It never said "good ground" for sand, rock or water in 24 tries [S19]. How it does on real video is unknown.

**The largest gap:** the present versions of the launcher and dart programs have never run on a real board, and no motor has been moved by them [S17] [S18].

## 9. How the design changed, and why

### 9.1 The dart

![Figure 12. OLD dart versions, for history only. None of these is the present design. Same camera for all.](fig/fig12_old_darts.jpg "126 mm")

| Old version | What was new | What was wrong with it |
|---|---|---|
| v26 to v31, November | a kick leg that planted a third drill ahead of the nose, two drills at the sides | it could not lie on its belly by itself; the drills swept sideways through the soil, which the arm motor could not do [S9] |
| v32 | motors inside hollow drills | the drills were so thick that they might not have unscrewed again [S26] |
| v33 | slim, pointed drills | still no way to turn upright |
| v34 | the righting leg; one motor fewer | the tips pointed forward, so the tow pulled the arms off their stops and against their motor: about 0.9 N m on a motor that drives 0.21 [S23] |
| v35 | the arms turned round, tips back like a tent peg | the shell of two halves carried the load; the stops were short |
| v36, December | one frame for all forces, longer stops | printed for real; see the next table |

The turn from v34 to v35 was the most important step. The simulated hold went down a little, from 55 to about 49 N [S26] (the same set-in soil number both times, so only the difference counts). But the load moved from a small gear to a solid piece of plastic.

**The first full size print.** In December the student printed v36 in PLA, put it together, and noted what felt wrong [S21]. This was the most useful test of the project so far. It showed what the simulations had not.

| Found on the printed v36 | What v37 does about it |
|---|---|
| The leg motor's holder sat loose and nearly fell out | the space round it is filled, one screw holds it |
| The trays for the boards were shaky, a click held them | they slide under lips into a wedge; the tail cover locks them |
| Joints were too tight for a real printer | one table of gaps for all joints, and a small fit test to print first |
| Hard to take apart | no glue, five screws, all from outside |
| The line pulled on a back plate that was only a cap | the line goes round a post in the frame |
| Nothing held the nose | a bead snaps into a groove |
| No room for the wires | channels for them; all 47 wires that run through the dart were checked together in the drawing (number 48 is the diode's own leg) |
| Small tabs broke when the supports came off | no thin tabs on parts that are handled |
| Drill tips blunt, thread started too high | sharp tip, thread down to 1.2 mm from the point |

One more fault came out later, when photographs of the real motors were measured. Both worm motors had been drawn turned by 90 degrees, with the shaft 2 mm off. They would not have fitted the printed frame. Nobody had tried them in it [S3].

The new line tie took three tries. The line could not be threaded round the first two bars. The third, a post with a curved tunnel, works in the drawing [S21]. The lesson: ask "can a hand do this?" as early as "is it strong enough?".

### 9.2 The launcher

| ![Old](fig/fig13a_old_station.jpg "82 mm") | ![Old](fig/fig13b_old_d50.jpg "82 mm") |
|---|---|
| **Figure 13a.** OLD: the station of 3 November. | **Figure 13b.** OLD: launcher D50, a picture made by a computer, not a photo. |

| Old version | Idea | Why it was left |
|---|---|---|
| Plan of September | a cocked spring launcher and a separate winch | needed a second motor [S27] |
| Station of 3 November | one motor, a reel like a fishing reel, fixed angle | no aim, not the winch the student wanted, needed bought parts [S26] |
| D50, early November | aims up and down; a drum with a second small motor switches between jobs | 202 printed pieces and about 213 hours of printing [S27] |
| D51, December | no aim, fixed rail; the motor's direction picks the job; fishing reel again | a plain drum needs fewer parts and lets the line leave straight |
| D52 | drum in line with the rail, with the screw collar | the real motor's old output no longer turns |
| D53 to D55 | driven from the white wheel; two flat side plates; one kind of screw | 85 screws of six lengths became 40 equal ones |
| D56, D57 | second window for the safety bar; three equal gears instead of one large wheel | gear stand leaned, and nearly touched the winch |
| D58 | stiffer gear stand; friction counted honestly | important parts hung on bits of filament; gears with too little play |
| D59 | a screw on every part that must stay, more play in the gears, better rest for the sled | not printed |
| D65, now | after stress sums with finite elements and a check with an L key: stronger side plates, bridges and yoke, room to turn every screw | not printed yet |

The big step was D51. The student asked for fewer parts and only two jobs: fire it and reel it in [S14]. This threw away most of D50.

## 10. What was really built and measured

There are no photographs of the printed parts in the repository. So this section rests on written notes.

**[GAP: photos of the printed v36, the breadboard, the wiper motor and the v37 test build. With date and a ruler in the picture.]**

| What | Result | Source |
|---|---|---|
| Early hand experiments, May to June: line wrapped round a post, line off the end of a spool, a hand thrown weighted line | notes in the student's project folio | [S1]; the folio is not in the repository, so this could not be checked |
| Small reels printed and turned by hand, a dart at 55 % size, a launcher at 30 % size, a hand test launcher of 21 pieces | built | the same |
| All five motors of an earlier dart and the current sensor on a breadboard | ran | the same |
| Wiper motor rebuilt to two wires, on its driver | ran | the same |
| Current of a worm motor at 8 V | 20 to 27 mA free, about 180 mA stalled | [S23] |
| Current of the pair of drill motors at 8 V | 60 to 70 mA free, about 700 mA stalled | [S23] |
| Rover camera calibrated | error 0.32 pixels, field of view 73 degrees | [S22], 11 December |
| Launcher board and Jetson joined by USB for 10 minutes | about 22,000 orders, 0 errors, 1.8 ms for an answer in the middle | [S22], 12 December, bare board, older program 2.0.0 |
| Dart board over WiFi for 40 s | 127 answers, 0 errors, 28 ms in the middle, 346 ms at worst | [S22], 12 December, bare board, older program 4.4 |
| Video receiver | 897 pictures in 30 s without a failed read; no camera was connected | [S22], 13 December |
| Full size test print of dart v36 in PLA | put together, faults listed in section 9.1 | [S21] |
| Test print of dart v37 in PLA | started on 23 December, without the small fit test before it | [S3] |

One warning came out of the link tests: the dart board was reported very hot after about 40 minutes. The cause is unknown [S22]. Nothing of the launcher is printed yet [S28].

## 11. Test plan

The tables follow the plan for a paper [S24], with the present numbers of the model. "Model says" was filled in before the tests. The tables 11.4 and 11.5 stay empty until something is measured.

### 11.1 The six that matter most

1. **Throw:** speed and distance, 10 shots per number of springs.
2. **Upright:** 30 landings from real throws or drops.
3. **Bite:** do the drills go in, 10 tries per soil, with a slack line and with a gentle pull.
4. **Hold:** the pull at which the dart starts to move, 10 fresh spots in each of 2 soils.
5. **Compare:** the same pull test with a plough of the **same mass**, in the same soils on the same day. Each anchor counts with its best pull over 120 cm.
6. **Whole cycle:** 20 full cycles in a row, with every failure written down.

Test 5 makes it science. Without it nobody can say what the drills are good for.

### 11.2 Rules and sums

- Fix the number of tries before the start. Do not stop early because it looks good.
- Mix the order of the anchors with a coin. Use a fresh spot, at least half a metre from the last one.
- Count every try. If one is left out, say which and why.
- If something breaks and the design changes, start the count again.
- Give mean, standard deviation and a 95 % interval. Show every point in the plot.
- **Main question 1:** which anchor, dart or plough, reaches the higher pull in settled, moist garden soil, when it may move up to 120 cm? This rule was changed on 24 December 2026, before the first pull. Before, the test stopped at 60 cm and counted only the first 5 cm. The team of 2025 dragged its plough 60 cm before it began to measure [R1], so the old rule was unfair to the plough.
- **Main question 2, added on 24 December 2026, before the first pull:** the same rule in loose dry sand, for the dart, the plough and a light scoop. The reason: in 22 cases of stuck rovers and robots that we collected, all 8 from space, dunes and sand tests sat in loose sand or loose Moon soil. Question 1 stays as it was, and both answers are reported, whatever comes out. Our sums expect the dart to lose in dry sand.
- Compare the two anchors with a rank test (Mann-Whitney), chosen before the test. Do not tune the model on the same data that test it.

So ten good tries out of ten do not mean "it always works". The true rate can still be anything from 69 to 100 %. With 20 of 20 it is 83 to 100 %, with 30 of 30 it is 88 to 100 %, and with 27 of 30 it is 74 to 98 % [S24].

### 11.3 What is measured and how

| No. | What | How | Repeats | Model says |
|---|---|---|---|---|
| 0 | Mass of the dart as flown | kitchen scale | 3 | 255 g |
| 1a | Spring force against stretch | hang known weights, 6 points | 3 springs, 3 runs each | 9.9 J for 2 springs |
| 1b | Speed, 1 spring | phone at 240 pictures a second, ruler in the picture | 10 | 3.8 m/s |
| 1c | Speed, 2 springs | same | 10 | 6.0 m/s |
| 1d | Speed, 3 springs | same | 10 | 7.2 m/s |
| 1e | Distance, 1 spring | tape, to the landing point, line on | 10 | 1.6 to 1.7 m |
| 1f | Distance, 2 springs | same | 10 | 3.4 to 3.5 m |
| 1g | Distance, 3 springs | same | 10 | 4.7 to 4.8 m |
| 1h | Lands nose first? | video from the side | all shots | yes |
| 2a | Turns upright, loam | from real landings | 30 | after 1409 of 1410 landings on smooth ground up to 15 degrees |
| 2b | Turns upright, sand | same | 30 | see 2a |
| 2c | Time to turn upright | video | same shots | median 8.8 s, at most 17.8 s |
| 3a | Drills go in, slack line, loam | depth with a ruler, seconds | 10 | may skate |
| 3b | Drills go in, 200 to 300 g pull, loam | same | 10 | two sums: 0 and 50 % in settled loam, more in a dug bed |
| 3c | 3a and 3b in sand | same | 10 and 10 | unknown |
| 4a | Pull at the first slip, settled moist loam | luggage scale, about 5 N more each second, fresh spot each time | 10 | 38 N, likely 20 to 60 N, only if the drills get in, an open question (dug bed: 17 N, 10 to 28 N, the same) |
| 4b | Pull at the first slip, dry sand | same | 10 | 6 N, likely 3 to 14 N |
| 5a | Printed plough of the same mass, loam | same way, same day, mixed order, dragged up to 120 cm | 10 | no model |
| 5b | Printed plough of the same mass, sand | same | 10 | about 75 N in [R1], with another plough |
| 6 | Unscrews and comes free | after each pull | all | should work |
| 7 | Tow: time and distance | rover on soil, wheels rolling freely, then turning slowly | 5 each | limit 40 to 50 N |
| 8 | Steepest slope with and without the anchor | tilted board with soil, or a bank | 5 each | no model |
| 9 | Line force from the motor current | against the scale, 6 loads | 5 each | 16.6 N per ampere |
| 10 | Whole cycle without a hand on it | full mission | 20 in a row | 23 of 23 in software |
| 11 | Damage | look at every printed part | after 20 cycles | unknown |

### 11.4 Results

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

**Stop at 4 kg on the scale (about 39 N) when the frame is PLA, and at 8 kg with the real frame** [S5]. If the arms are not all the way down, stop at 0.5 kg [S5]. So the test build can only show "at least 39 N", if it does not slip before.

### 11.5 The soil, every time

| No. | Day and spot | Soil name | Wet mass (g) | Dry mass (g) | Water (%) | Volume (mL) | Density (g/mL) | Simple strength | Weather |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | |
| 2 | | | | | | | | | |
| 3 | | | | | | | | | |
| 4 | | | | | | | | | |

Water in percent is the lost mass divided by the dry mass, times 100. The dry mass is weighed after an oven at about 105 °C. For the simple strength, drop the same steel rod from the same height five times and measure how deep it goes. Without these columns nobody can repeat the test. An old study of anchors for the Moon warned that its dense test soil held more than real soil would [R15].

## 12. Limits and known weak points

### 12.1 Limits of the idea

- **It needs good ground within about 5 m,** and a clear way for the line.
- **Dry sand is a weak point.** Our calculation gives only 3 to 14 N. A plough of about the same mass was measured at about 75 N [R1]. A light plough holds best when the winch stops near the highest force [R16]. That helps a plough, probably not a screw [S30].
- **Hard ground.** By our sums the drills cannot enter firm clay [S9]. Rock and roots were not looked at.
- **It pulls from high up.** A light rover tips forward before the line reaches full pull (section 7.6).
- **It is small.** The program limits the pull to 50 N. A 50 kg rover on a 30 degree slope with freely rolling wheels would need about 330 N [S26].
- **Locked wheels need far more.** All our sums with a drag of 0.2 take wheels that roll freely. One locked wheel, pulled through dry sand on level ground in a laboratory, needed 0.84 to 0.97 times its weight (measured by others [R26], read off their figures [S34]). A wheel motor with a worm gear and no power is a locked wheel. A motor that can be turned by hand lets the wheel roll. So the rule is: turn the wheels slowly while the winch pulls, about as fast as the line comes in, never fast. That this helps against locked wheels is fairly sure, about 85 % by our own judgement. How much it helps is open, nobody we found has measured it on a rover that is dug in.
- **The dart is active.** It has motors, a battery and a radio, and each can fail.
- **There is no way back.** Once the springs are drawn, only a shot empties the launcher.

### 12.2 Known weak points of the present drawings

| Weak point | What is known | Source |
|---|---|---|
| Drill entry | only 1 to 2 N of push per drill; never tried | [S5] |
| Small socket between leg motor and leg | gives first at the hardest push; its factor is 0.78 without friction and 1.24 with it; made to be replaced | [S3] |
| Sockets between the arm motor and the arms | a middle landing in the simulation brings 0.9 N m, the hardest 2.6. Both sockets together hold 0.9 to 2.0. So the hardest landings can turn an arm on its shaft | [S3] [S7] |
| Line post in the tail | factor 1.65 to 2.5, across the layers of the print | [S4] |
| One spring on a rover that points up | the dart may land sideways | [S6] |
| Hot dart board | cause unknown | [S22] |
| Arms that stop half way in hard ground | the pull then lands on the small arm motor; pull no harder than 0.5 kg | [S30] [S5] |

A second AI review looked at launcher D58 before printing [S16]. It found seven things that had to change, although the computer had found no collision in 38,449 positions. D59 answers them [S14]:

| Found in D58 | Changed in D59 |
|---|---|
| The fixed axle of the big gear hung on one bit of filament. It carries the bearing that holds the drawn springs. If it walks out, the sled fires by itself | two screws through its flange |
| The pins that hold the springs hung on bits of filament too | one screw each, and a safety loop of line through every spring |
| With three springs the soft bumpers give way by 1 to 2 mm. Then the first tooth of the big gear can land on top of a tooth of the sled, and jam | longer bumpers; the first tooth now finds its gap when the sled rests anywhere from 4.5 mm behind to 2 mm ahead of its place |
| The gears had so little play that a normal print would bind | almost twice the play in every pair |
| The rail could rock on its lugs, and the last winch gear with it | lugs further apart; a bar holds all winch gears at their distance |
| The tail of the dart could hit the edge of the sled on its way home | a ramp |

The last checks then found two small touches: a contact lever cut into the rail, and a wire loop of the dart rubbed on the sled. The lever is now shorter, and the edge of the sled has a cut corner.

All of this is a calculation or a drawing. "No collision" does not mean "ready to print", and "ready to print" does not mean "works".

## 13. Safety

Three drawn springs hold 15 J, and the dart flies with about 6.7 J at 7.2 m/s [S12] (own sum). That can take out an eye. The sled hits its bumpers with about 400 N, perhaps 510 [S11]. That can break a finger.

1. The launcher counts as loaded from the moment the draw begins. It stays drawn for at most 10 minutes, and not in the sun [S14].
2. Nobody stands in front, ever, also not when the red bar is in. The free zone is 20 m long and 10 m wide, on every ground. 15 m is enough only if a solid end closes it over the whole width: a brick wall, an earth bank or a closed wooden fence, at least 2 m high, with no window and nobody behind it. Only the person at the crank is beside the launcher, with a board between them and the springs [S14].
3. Safety glasses for everybody from the first spring on. An adult is there.
4. The first shots use one spring and a dummy, turned by hand, with no motor and no electronics, and only once the loaded parts are the strong PPA-CF ones.
5. The red bar fits only in the last part of the draw, from 169 mm on. Before that nobody reaches in.
6. The line stays tied on for every shot. One exception: the plastic dummy in the first shots with the hand crank.
7. Without power: yellow plug and battery out, then the bar in, take out the two filament pins, then empty the launcher forward with the crank [S11].
8. The yellow plug in the motor's battery wire, outside the box, is the emergency switch: it is pulled out by a string 3 m long [S14]. The 20 A fuse in the same wire does not blow when the motor is stuck [S31].
9. Hands stay clear of the drills and of a line under tension.
10. Lithium cells are charged on something that cannot burn, with somebody in the room.

![Figure 14. The red bar goes through both walls of the rail, just in front of the drawn yoke. It holds the sled, not the dart. The number belongs to the building sheets.](fig/fig14_bar.jpg "100 mm")

**The law.** In some places a device that throws something with a spring can count as a weapon, whatever it is for. The team has not settled this. An adult should ask the responsible police office in writing before the first shot with springs [S26].

## 14. How AI tools were used

This has to be said plainly. **Most of the drawings, the programs, the simulations, the checks and much of the text of this report were made with an AI tool, Claude, under the direction of the student.** The student gave the goals, judged the results, made the decisions, and did the building and the testing by hand.

| Work | Who |
|---|---|
| Goals, rules, choice between designs | the student |
| CAD models, written as program code | the AI tool, after the student's instructions |
| Programs for the launcher, the dart and the rover computer | the AI tool |
| Simulations, calculations and their checks | the AI tool |
| Printing, putting together, wiring, breadboard tests, measuring | the student |
| Finding the faults of the printed v36 | the student; the changes in the drawing were then made by the AI tool |
| Reviews of the drawings | mostly further runs of the AI tool |
| This report | drafted by the AI tool from the project files; to be checked and corrected by the student |

What this means for the reader:

- Reviews by the same kind of tool share the same blind spots. The two motors drawn turned by 90 degrees passed several checks. Only photographs of the real motors showed the fault.
- A result such as "616 of 616" shows that the program does what its tests ask. The same tool wrote both.
- An AI tool can state a wrong number with great confidence. So nearly every number here names its source, and real tests count more than any table in this report.

**[GAP: in the student's own words. Which ideas were mine? Which decisions did I make, and why? What did I build with my own hands, and what went wrong? What can I explain without help? Where did I disagree with the tool, and who was right?]**

## 15. What comes next

1. Hold one drill in the hand and try it in garden soil. If it does not bite at a gentle push, change the tip first.
2. Finish the plastic test build of the dart. Weigh it, and check every fit.
3. Measure the springs and the wiper motor. This removes the two largest guesses in the launcher.
4. Print the launcher in stages: launcher by hand crank with one spring, then the winch, then the motor.
5. Do the six tests of section 11.1.

There is a stop sign too. If the plough clearly holds more in settled, moist garden soil (best pull of each, dragged up to 120 cm, ten pulls each), the drills should go and the launcher should stay.

For an open hardware paper, the measurements, the real mass and a choice of licence are missing. No licence has been chosen yet [S26].

## 16. Where the numbers come from

Paths start at the top of the project folder. **S1, S24, S25, S26 and S29 are private notes of the team and are not in the public copy**, so a reader cannot check them. What they say about other people's work can be checked in section 17. The shop prices cannot: they are the team's own list.

| Mark | File | What it was used for |
|---|---|---|
| S1 | `docs/competitions/FACTS.md` | what may be said, early experiments, headline numbers |
| S2 | `kedge/out37/mass_props.json` | mass and balance of the dart |
| S3 | `kedge/V37_PROGRESS.md`, `kedge/V37_LAUNCH_INTERFACE.md` | dart v37: sizes, rounds of change, checks |
| S4 | `kedge/phys37/calc37.json` | strength of the dart |
| S5 | `kedge/phys37/entry37.json`, `kedge/DART_PULLTEST.md` | drill entry, pull test, limits on the scale |
| S6 | `kedge/phys37/flight37.json`, `kedge/phys35/flight35.json` | flight attitude, now and in v35 |
| S7 | `kedge/sim_righting/v37_check/v37_righting_tow.json` | turning upright and tow |
| S8 | `kedge/sim_righting/index.html` | the simulation itself, with its soil values |
| S9 | `kedge/DART_PHYSICS31.md` | soil stickiness, limits of drilling (dart v31) |
| S10 | `kedge/pack_v37/slices.json`, `kedge/pack_v37/hardware.json` | dart: print time, plastic, screws |
| S11 | `base/spec/D51.md` | how the launcher works, loads, limits, safety |
| S12 | `base/out/d51/physics/d51_physics.json`, `RANGE_NOTE.md` in the same folder | speed, distance, motor load, winch |
| S13 | `base/spec/ASSUMPTIONS.md` | every guessed number of the launcher |
| S14 | `base/spec/DECISIONS.md` | launcher decisions D51 to D60 and their reasons |
| S15 | `base/stages/plates.json` | launcher: print time and plastic |
| S16 | `base/spec/REVIEW_D58.md` | review of 23 December |
| S17 | `firmware/base/REPORT.md` | tests of the launcher program |
| S18 | `firmware/dart/REPORT.md` | tests of the dart program |
| S19 | `jetson/REPORT.md`, `jetson/README.md` section 13 | tests of the rover program and the picture program |
| S20 | `systest/REPORT.md` | whole missions |
| S21 | `kedge/V36_TEST_NOTES.md` | findings on the printed v36 |
| S22 | `docs/LOG.md` | dates, link tests, print start |
| S23 | `kedge/CLAUDE.md` | parts list of the dart, measured currents |
| S24 | `docs/competitions/PUBLISHING.md` section 6 | test plan |
| S25 | `docs/competitions/PRIOR_ART.md` | related work, Moon soil |
| S26 | `docs/competitions/NEXT_STEPS.md`; for old versions `kedge/DART_PHYSICS32.md`, `kedge/V35_PROGRESS.md` and `knowledge/SYSTEM_PLAN_2026-11-03.md` | next steps, law; history |
| S27 | `docs/README_sep2026.md`; `README.md` on the branch `archive/d50-final` | launcher history |
| S28 | `base/spec/BASE_PROGRESS.md` | results of the launcher's checks |
| S29 | `docs/competitions/COST_SHEET.md` | shop prices of 23 December |
| S30 | `kedge/soil/SOIL_CHECK.md` | soil calculation of 23 December, with its scripts |
| S31 | `docs/rover/ROVER_FIT.md` | launcher on the rover: balance, shot, tipping |
| S32 | `docs/next_version/soil_hardness/HARDNESS.md` | how hard the ground is, and if the drills get in |
| S33 | `docs/review/attack_dart/SOIL_SECOND_OPINION.md` | the same question, a second independent sum |
| S34 | `docs/next_version/which_ground/WHICH_GROUND.md` | in which ground rovers get stuck, and the pull that locked and turning wheels need |
| S35 | `kedge/sim_righting/ground_check/REPORT.md` | turning upright on slopes and rough ground, with the dart's real program |

## 17. References

- [R1] "Resettable Land Anchor Launcher", IEEE International Conference on Robotics and Automation (ICRA) 2025, pages 13443 to 13449. https://doi.org/10.1109/ICRA55743.2025.11128100
- [R2] Tethers Unlimited, launchable tethered remote anchoring module, US patent application 2017/0121927 A1. https://patents.google.com/patent/US20170121927A1/en
- [R3] Lunar Crater Radio Telescope, NIAC phase 2 report. https://arxiv.org/pdf/2612.11828
- [R4] Root inspired anchor, 2025. https://arxiv.org/abs/2511.10901 (abstract and introduction read)
- [R5] Tethered Detachable Hook for the "Spiderman" robot, 2009. https://doi.org/10.1007/978-3-642-13408-1_3 (abstract read)
- [R6] JPL, Axel and DuAxel. https://www.jpl.nasa.gov/news/this-transforming-rover-can-explore-the-toughest-terrain
- [R7] DLR, winch experiment with two rovers, 2022. https://elib.dlr.de/204330/1/20240517_paper_winch_experiment_ELIB_copyright.pdf (introduction read)
- [R8] US patent 3,181,631, two drills that turn against each other, 1965. https://patents.google.com/patent/US3181631 (abstract read)
- [R9] US patent 11,713,117 B2, drone legs with motor driven screws. https://patents.google.com/patent/US11713117B2/en
- [R10] US patent 6,375,110 B1, vehicle winch with a screw anchor. https://patents.google.com/patent/US6375110B1/en
- [R11] Lateral resistance of piles in cohesive soils, 1964. Used through `kedge/dart_anchor.py`; the original paper was not read for this report.
- [R12] JPL, looking back at Purgatory Dune. https://www.jpl.nasa.gov/images/pia07999-looking-back-at-purgatory-dune
- [R13] The Planetary Society, rover update, May 2011. https://www.planetary.org/articles/05-26-mer-update
- [R14] The Planetary Society, Spirit becomes a fixed station, 2010. https://www.planetary.org/articles/2320
- [R15] NASA student study of anchors for the Moon and Mars, 1990s. https://ntrs.nasa.gov/citations/19950006277 (read in part)
- [R16] A controller that pulls a light plough and stops near the highest force, 2025. https://edg.berkeley.edu/wp-content/uploads/2025/05/ICRA25_4494_FI-1.pdf (first page read)
- [R17] Traction of interlocking spikes on a granular material, 2022. https://arxiv.org/pdf/2205.00840 (read in part)
- [R18] US patent 3,425,174, ground anchor for a vehicle winch, 1969. https://patents.google.com/patent/US3425174A/en (read in part)
- [R19] US patent 5,437,128, ground anchor that stands at the right angle by itself, 1995. https://patents.google.com/patent/US5437128A/en (read in part)
- [R20] German patent 385832, rescue projectile with anchor, 1923. https://patents.google.com/patent/DE385832C/en (translation read in part)
- [R21] Push-pull locomotion for vehicle extrication, 2015. https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf (abstract and section 2 read)
- [R22] ESA, rover escapes from sand trap, 2021. https://www.esa.int/media/rover-escapes-from-sand-trap
- [R23] The robustness of tether friction in non-idealized terrains, 2022. https://arxiv.org/pdf/2208.10646 (abstract and field test read)
- [R24] Apollo soil mechanics, NASA report of 1974. https://ntrs.nasa.gov/api/citations/19740019219/downloads/19740019219.pdf (part on stickiness read)
- [R25] US patent 3,828,497, ground anchors, rocket thrown and self righting, 1974, expired. https://patents.google.com/patent/US3828497A/en (read in part)
- [R26] Resistance of a locked wheel pulled through dry sand, 2020. https://link.springer.com/article/10.1186/s40648-020-00183-0 (abstract and tests read)

The links come from [S25]. On 23 December all but R5, R8 and R11 were opened again, R17 to R26 on 24 December. Names of authors are left out; a paper has to add them.
