# The version after this one: 2 kg and 150 N for a 17 kg robot

> **Corrected on 23 December 2026, after [SYSTEM_SUM.md](SYSTEM_SUM.md).** Both papers are about different robots, and both goals stay:
>
> | Robot without the set | Set weighs at most | Anchor holds | Line leaves at most | Paper |
> |---|---|---|---|---|
> | **2 to 5 kg** (first one to build for) | **0.8 kg** | **50 N** on level dry sand | 12 cm | SYSTEM_SUM.md |
> | 17 kg | 2 kg | 150 N | 12 cm | this one |
>
> **Added 23 December 2026, third version of SYSTEM_SUM.md:** for 2 to 5 kg the light launcher as drawn throws 2.1 m and leaves 0.76 m of way (0.32 m after a short throw). Its 104 g scoop holds about 30 N (0 to 55), not 50. (24 December: and after a throw it holds in only 12 to 17 of 100 cases.) So it is for 2 and 3 kg on level sand, if turning wheels need less than about 0.7 and 0.5 of the weight. **Uphill nothing light works in the sums.** The wheel test comes first: [wheel_test/WHEEL_TEST.md](wheel_test/WHEEL_TEST.md).
>
> Three things here were wrong or are out of date, and are marked where they stand: the drag of dead wheels (section 2), the points as a way to choose (section 5) and the order of the tests (section 7). Where the two papers differ about need, **SYSTEM_SUM.md is right**.

23 December 2026. **Everything here is calculated or guessed. Nothing was built, thrown or pulled.** Numbers that other people really measured are marked "measured". CHECK.md says what was checked twice and what is only a guess.

## 1. The answer first

- **A 2 kg set that holds about 150 N looks possible on paper, but not in every soil, and not by making the present dart a bit better.** Three things must change: the anchor goes about 6 times deeper, the line leaves the robot near the ground, and one big motor becomes two small ones.
- **The choice is open.** Corrected on 24 December 2026: the first version of this study gave the screw a clear lead. It counted 1.24 kg for it. Its drawing then came to 1.6 kg. On paper the two paths below are level. The tests in section 7 decide. (Three teams have drawn anchors since then, the joint one is `one_scoop`.)
- **Path A: stop throwing the strong anchor. The robot sets it.** A screw, 30 cm long, is turned in by a motor on the robot, while the robot still stands on good ground. It pulls on it as a test, drives on and pays out line. If it gets stuck, it winds itself back. Weight about <<f1(KG['c6'])>> kg. Best estimates: <<b_('c6','loam')>> N in settled garden soil, <<b_('c6','damp')>> N in damp sand, <<b_('c6','bed')>> N in a dug bed, <<b_('c6','dry')>> N in dry sand. The ranges are wide (section 4).
- **Its weak side, plainly:** it only helps a robot that set it before. A robot that is already stuck needs step two, the same screw on a short rail (about <<f1(KG['c7'])>> kg).
- **Path B: throw a plough.** No motor, no battery in it. 0.5 kg, light thrower, <<f1(KG['c2'])>> kg in all. In dry sand it is the best thing we know. In garden soil nobody knows.
- **The points: <<i(M['c6'][0])>> for the screw, <<i(M['c2'][0])>> for the plough.** With only the one screw that is drawn it is <<i(one_screw)>>. If the plough only skates in settled soil it gets <<i(skates)>>. If saving a robot that is already stuck counts double, the plough leads. A gap this small says nothing.
- **Both paths need the same low winch.** So nothing is lost by starting there.
- **Added 23 December 2026: which first?** **Changed on 24 December: nobody can say yet, and most likely no machine.** On the 23rd this line said "path A in a small version, the screw set before the crossing". Today's sums for a 3 kg rover, of 100 imagined places: no machine 58, a scoop laid out by hand 32, the small screw 10. The small rover cannot press the screw deep enough into settled soil. Two cheap tests decide: the small screw by hand (the first hour), and the sand day with turning wheels. Page: `which_way/`.
- **Added 24 December 2026: today's drill is in no ground the best for its weight.** We worked out what it holds at the depth it really reaches ([HOLD_THERE](drill_bite/hold_there/HOLD_THERE.md)). Settled soil 2 to 5 N, dug bed 2 to 18, damp sand 14, dry sand 5 to 8. For each 100 g a plain steel peg, pushed in 10 cm by a person, holds 6 to over 100 times as much in soil and damp sand. In dry sand the scoop leads. Among things a robot can throw and leave alone, the dart is about level with the scoop in damp sand and a dug bed, and nowhere clearly ahead. All calculated. What speaks for the drill is that it lets go again and that nobody has measured one: that is a reason for the experiment, not for the machine.
- The present machine is the wrong road to 150 N. It is still the right thing to finish as a test bench. Section 6 says why.

## 2. What the job asks for

> **Corrected on 23 December 2026.** The old text said "dead wheels". Its numbers are for wheels that still **roll freely**; the table below now says so. Wheels on gear motors without power are **locked**, and that costs much more. One locked wheel in loose sand, **measured** by others: 0.9 times its weight at only 33 mm depth. So use these shares of the weight on dry loose sand, sunk to the axles, low / best / high (`which_ground/PULL_SECOND_OPINION.md`):
>
> | Robot + set | Locked | Turning slowly |
> |---|---|---|
> | share of the weight | 1.6 at 2 kg, 1.3 at 5 kg, 1.2 at 10 kg, about 1.1 at 19 kg; range 0.8 to 2 (3 at 2 kg) | 0.3 (0 to 0.8), mostly judgement |
> | 17 + 2 kg, level | 149 / **201** / 363 N | 0 / **56** / 149 N |
> | 17 + 2 kg, 15 degrees | 193 / **245** / 407 N | 48 / **104** / 197 N |
>
> **Is 150 N still the right goal for 17 kg? Yes, but for another reason:** 104 N for turning wheels on 15 degrees, times 1.5 for safety, is 156 N. Locked wheels in sand are out of reach. The old table stays below for firm slopes and freely rolling wheels.

Pull needed in N, for the robot plus a 2 kg set:

| | 30 degree slope, firm (drag 0.2) | loose sand, level (0.3) | loose sand, 15 degrees | half dug in, level (0.6) | sunk to the axles (1.0) |
|---|---|---|---|---|---|
| 17 kg, freely rolling wheels | <<i(O['need_17_slope30'])>> | <<i(O['need_17_sand_level'])>> | <<i(O['need_17_sand15'])>> | <<i(O['need_17_half_level'])>> | <<i(O['need_17_hub_level'])>> |
| 17 kg, wheels turning slowly | no estimate | <<tw(17,'sand_level')>> | <<tw(17,'sand15')>> | <<tw(17,'half_level')>> | no estimate |
| 20 kg, freely rolling wheels | <<i(O['need_20_slope30'])>> | <<i(O['need_20_sand_level'])>> | <<i(O['need_20_sand15'])>> | <<i(O['need_20_half_level'])>> | <<i(O['need_20_hub_level'])>> |
| 20 kg, wheels turning slowly | no estimate | <<tw(20,'sand_level')>> | <<tw(20,'sand15')>> | <<tw(20,'half_level')>> | no estimate |

**Turning wheels: an estimate, to be measured** (test 4). On loose sand they about carry their own drag and give no real push [3]. 0 N means that the robot drives out alone, so a robot that is really stuck sits near the high end. That is why the goal stays at the value for freely rolling wheels: **150 N**. It covers all cases in the table but the last. **Locked wheels are not in the table:** on level dry sand one needs 0.5 to 0.97 times its weight ([three laboratories](../report/pull_to_weight/pull_to_weight.csv)), about 93 to 181 N for 17 kg and the set, and that is with the wheel sunk only a few cm. Sunk to the axles: more, see the box above. So the wheels must roll or turn slowly. A robot sunk to its axles needs more, or somebody has to dig. Three facts then sort the ideas:

**Fact 1: depth pays.** Tent pegs, levered out by others: 15 cm long held 83 N, 23 cm long held 243 N in the same loamy ground (**measured**, by a hiking magazine [1]). One and a half times as long, three times as strong. Our drills reach 4.6 cm.

**Fact 2: a thrown thing can only push with its own weight.** The dart weighs <<f1(O['push_have'][0])>> N, a 0.5 kg anchor <<f1(O['push_have'][1])>> N. To press a 10 mm rod into a lawn takes about <<i(O['push_core'][1])>> to <<i(O['push_core'][2])>> N. A 17 kg robot can press with about <<i(O['push_rear'])>> N at its rear end before its rear wheels lift.

<img src="img/height.png" width="330" align="right" alt="Why the line must leave low">

**Fact 3: the line must leave low.** If it leaves high, the robot turns over its front wheels before the pull is big enough. Largest pull before the rear wheels lift, 30 cm wheel base, level ground:

| Line leaves at | 5 kg robot | 10 kg | 17 kg |
|---|---|---|---|
| 55 cm (today, 6 kg set) | <<i(O['tip_now'][0])>> N | <<i(O['tip_now'][1])>> N | <<i(O['tip_now'][3])>> N |
| 27 cm (short barrel left up) | <<i(O['tip_27'][0])>> | <<i(O['tip_27'][1])>> | <<i(O['tip_27'][2])>> |
| **12 cm** | <<i(O['tip_12'][0])>> | <<i(O['tip_12'][1])>> | <<i(O['tip_12'][2])>> |
| 10 cm | <<i(O['tip_10'][0])>> | <<i(O['tip_10'][1])>> | <<i(O['tip_10'][2])>> |

**Rule for every new idea:** with one third in reserve, a full 150 N on a 17 kg robot needs the line at **<<i(100*O['h_150'])>> cm or lower**. An idea that cannot do that is out. Lighter robots tip earlier, but they also need less: a 5 kg robot with the set needs <<i(need(7,30,.2))>> N on the slope.

## 3. Eight ideas

Ideas 1 to 5 fly. They share one light thrower: the winch pulls the anchor back into the barrel and stretches the springs with the same line. So the rack, the big gears and the one-way bearings go. A university and NASA team built that in 2025 [2]. The barrel tilts up only for the shot. For the pull it lies flat, 12 cm above the ground. (Other way: a low roller on the front, and the thrower holds only a loose loop of line. Then a person must load it again.)

### 1. The dart with long drills

<img src="img/c1.png" width="330" align="right" alt="Idea 1">

It is thrown like today and turns upright with a leg. One stronger motor turns both drills, one left, one right. The drills are 15 cm long with a steel core and reach 13 cm down. The winch pulls, the drills hold like two leaning tent pegs. Then they turn back and the winch brings it home.

- **Kills it:** it weighs 0.5 kg and still has only <<f1(O['push_have'][1])>> N to push. Printed drill cores would see about <<i(O['c1_bend'][0])>> MPa, close to breaking, so they must be steel. Three motors, battery and radio stay in the part you may lose. In a dug bed and in sand it misses 150 N by far.
- **Weekend test:** print two long drills. Turn them by hand through a board, 60 degrees, 5 cm apart, 13 cm deep. Pull the board with the luggage scale. Under 60 N in settled soil: dead.

### 2. A thrown plough without a motor (path B)

<img src="img/c2.png" width="330" align="right" alt="Idea 2">

The thrower throws a 0.5 kg plough 4 m far. Its heavy point rolls it the right way up. The winch pulls, and the plough digs itself in over 0.6 to 1 m. The harder it is pulled along the ground, the deeper it goes. When the robot stands above it, the line pulls up and it comes out.

- **What speaks for it:** a 250 g plough, **measured**: 75 N on average (five level pulls, 58 to 90 N; each is the highest force during up to 60 cm of pulling, after a first 60 cm of dragging to bury it), in dry unprepared beach sand [2]. At a line angle of 30 degrees it was only about 25 N, so the line has to leave low. Double weight should give about 150 N there.
- **Kills it:** in firm ground or grass it may just skate along the top. Our loam range starts at 0 for that reason.
- **Weekend test:** test 3 in section 7.

### 3. Two light ploughs

<img src="img/c3.png" width="330" align="right" alt="Idea 3">

Two 250 g ploughs fly together from two barrels. One line runs through a ring to both, so both get the same pull. In sticky soil two small ones can hold a little more than one big one. In sand there is no gain. If one slips, the line runs through the ring, and the good one holds no more than the bad one.

- **Kills it:** both must dig in, not one. If one does it 8 times in 10, two do it only 6 times in 10. Putting two anchors and three lines back into two barrels alone is a puzzle.
- **Weekend test:** two ploughs on one line through a key ring, 10 pulls. Under 1.3 times the single 500 g plough: dead.

### 4. A plough that screws its point in

<img src="img/c4.png" width="330" align="right" alt="Idea 4">

A 300 g plough gets a small screw at its point, turned by one of the present drill motors. The screw pulls the point through the grass. After that the plough does the holding, not the screw. To let go, the screw turns back. It needs a motor, a battery and a radio again.

- **Kills it:** it is only useful if the plain plough skates **and** the small screw bites where the plough does not. That is a narrow gap for 150 g of extra weight.
- **Weekend test:** tape a present drill with its motor to a printed plough. Lay it on a lawn with only its own weight, pull at 0.5 kg. 10 tries with the motor, 10 without. No clear difference: dead.

### 5. One big screw, turned by the robot's line

<img src="img/c5.png" width="330" align="right" alt="Idea 5">

One line loop runs from the winch round a wheel on the screw and back. The winch turns the wheel, the wheel turns the screw. So the anchor needs no motor and no battery. Legs should stop it from turning along. It sounds clever, and the sums kill it.

- **Kills it:** the screw needs about 2 N m, that is <<i(O['c5_force'])>> N on an 8 cm wheel. The loose anchor slides away at about <<f1(O['c5_have'])>> N. With gears instead, <<i(O['c5_line_m'])>> m of line would have to run through for one hole (energy = force x distance). **Out.**
- **Weekend test:** a jar lid on a printed drill, string round it, pull. It falls over in ten minutes.

### 6. Set the anchor first, then drive (path A)

<img src="img/c6.png" width="330" align="right" alt="Idea 6">

A screw hangs on a small mast at the robot's rear, with the winch line tied to a ring under its head. The line runs through a roller near the ground, so winding in **pulls the screw down** with up to about <<i(round(O['push_rear'],-1))>> N, and a motor turns it in, about <<i(O['screw_time'])>> s for 30 cm. Then the winch pulls about <<r2(O['test_pull'])>> N as a test (with more the robot itself slides), so the hold is shown **before** the risk. The motor lets go of the screw, and the robot drives on and pays out up to 15 m of line. On the way back the line leads the robot onto the screw, and it turns the screw out.

- **More use:** the robot can go down a slope on the line and pull itself up again.
- **Kills it:** it brings the robot back, not forward, and only if it was set before. Stones, roots, hard dry ground stop the screw. In a firm lawn the motor stops at about <<i(O['stops_c12'][0]/10)>> cm (that should still hold). The line can catch on things.
- **Weekend test:** tests 1 and 2 in section 7.

### 7. The step anchor: for a robot that is already stuck

<img src="img/c7.png" width="330" align="right" alt="Idea 7">

The same screw, motor and winch sit on a small sledge on a 70 cm rail. The sledge goes to the front and turns the screw in just ahead of the wheels. The winch pulls the robot 45 cm forward, and the rail slides over the sledge. The screw comes out, the sledge goes to the front again, next step. One step takes about a minute, one metre takes 2 to 3 steps.

- **Kills it:** the soil 40 cm ahead is as soft as the soil the robot sits in. A rail in front is in the way and must fold. Between two steps on a steep slope nothing holds the robot.
- **Weekend test:** a box of 17 kg in a dug bed, a stick 30 cm deep 40 cm in front of it, pull the two together with the scale between. If the soil between breaks up before the box moves in more than 3 of 10: dead.

### 8. A small carrier drives the anchor out

<img src="img/c8.png" width="330" align="right" alt="Idea 8">

A 1 kg car with four wheels leaves the robot and drags the line 5 m away. It is light, so it sinks in less. It turns two drills 12 cm deep, driven by one motor. The robot pulls itself to it. Then the drills turn back and the car drives home or is pulled home.

- **Kills it:** it is a second robot, with about 7 motors. In loose sand it climbs only about <<i(O['c8_climb'])>> degrees. If it gets stuck, there are two stuck robots.
- **Weekend test:** pull or drive a 1 kg toy car with 5 m of line over the same soft ground, uphill too. If it digs in, dead.

**And a throw without steel springs?** Not worth it. The three springs weigh <<i(3*O['spring_g'])>> g, only <<i(O['spring_share'])>> % of a light set. A flywheel would need 200 g at <<i(round(O['flywheel_rpm'],-2))>> turns a minute plus a clutch. A twisted cord would need only about 10 g on paper, but it creeps, and a stretchy cord comes close to the "elastic band" words of the weapons law. A straight throw from the motor would need about <<i(round(O['motor_direct_W'],-1))>> W; the small motor gives <<i(O['motor_W'])>>.

## 4. The numbers side by side

**Hold in N: best estimate, in brackets the likely range. They count only if the anchor gets into the ground. For the drills of today that is an open question.** Two textbook formulas, 80 random soils for each kind of ground. For deep screws the two formulas differ by up to 3 times, so the ranges are wide.

| | Dry sand | Damp sand | Dug bed | Settled loam |
|---|---|---|---|---|
| Today | <<hs('now','dry')>> | <<hs('now','damp')>> | <<hs('now','bed')>> | <<hs('now','loam')>> |
| 1 long drills | <<hs('c1','dry')>> | <<hs('c1','damp')>> | <<hs('c1','bed')>> | <<hs('c1','loam')>> |
| 2 plough 500 g | <<hs('c2','dry')>> | <<hs('c2','damp')>> | <<hs('c2','bed')>> | <<hs('c2','loam')>> |
| 3 two ploughs | <<hs('c3','dry')>> | <<hs('c3','damp')>> | <<hs('c3','bed')>> | <<hs('c3','loam')>> |
| 4 plough with screw point | <<hs('c4','dry')>> | <<hs('c4','damp')>> | <<hs('c4','bed')>> | <<hs('c4','loam')>> |
| 5 line turned screw | does not get in | does not get in | does not get in | does not get in |
| 6 anchor first, 30 cm | <<hs('c6','dry')>> | <<hs('c6','damp')>> | <<hs('c6','bed')>> | <<hs('c6','loam')>> |
| 7 step anchor | <<hs('c7','dry')>> | <<hs('c7','damp')>> | <<hs('c7','bed')>> | <<hs('c7','loam')>> |
| 8 carrier, 12 cm | <<hs('c8','dry')>> | <<hs('c8','damp')>> | <<hs('c8','bed')>> | <<hs('c8','loam')>> |

- Ideas 6 and 7 need two screws to choose from: thread 30 mm for firm soil, 45 mm for loose soil and sand. You take one along. The screw leans 15 degrees away from the pull. **No idea has a best estimate of 150 N in all four soils.** Idea 6 comes near in three. In dry sand its <<r2(H['c6']['dry'][1])>> N is just enough for a 17 kg robot with freely rolling wheels on a 15 degree slope (<<i(O['need_17_sand15'])>> N), and not enough once it is half dug in (<<i(O['need_17_half_level'])>> N).
- Ploughs: the sand value is the measured one, scaled up. The bed and loam values assume that the plough gets half to all of its sand depth. That is a guess.

**Weight, part by part, in g.** D = data sheet, C = worked out from size, G = my guess. The robot's own battery is used.

| Part | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|------------------------------------|-----|-----|-----|-----|-----|-----|-----|-----|
| Winch: gear motor 37 mm (D) | 195 | 195 | 195 | 195 | 195 | 195 | 195 | 195 |
| Winch: drum, plates, ratchet 110, line, roller, screws 70 (G) | 180 | 180 | 180 | 180 | 180 | 180 | 180 | 180 |
| Computer board, driver, wires, box (G) | 120 | 120 | 120 | 120 | 120 | 120 | 120 | 120 |
| Thrower: rails <<THROW[0][1]>> (C), springs <<THROW[2][1]>> (C), sled 60, ends and trigger 175, tilt hinge 190 (G) | <<grp(THROW)>> | <<grp(THROW)>> | <<grp(THROW)>> | <<grp(THROW)>> | <<grp(THROW)>> | | | |
| Second barrel, or second winch side (G) | | | 150 | | 80 | | | |
| Anchor that flies or drives (G) | 500 | 500 | 500 | 450 | 500 | | | 1000 |
| Screw motor (D) | | | | | | 195 | 195 | |
| Screw: 10 mm steel rod, printed thread (C) | | | | | | <<MAST[1][1]>> | <<MAST[1][1]>> | |
| Mast, slide, socket, foot: as drawn in CONCEPT.md, not the 300 first guessed (C) | | | | | | <<MAST[2][1]>> | <<MAST[2][1]>> | |
| Rail (C), rollers, hinge, return line; or garage (G) | | | | | | | <<grp(RAIL)>> | 120 |
| **Sum, kg** | **<<f2(KG['c1'])>>** | **<<f2(KG['c2'])>>** | **<<f2(KG['c3'])>>** | **<<f2(KG['c4'])>>** | **<<f2(KG['c5'])>>** | **<<f2(KG['c6'])>>** | **<<f2(KG['c7'])>>** | **<<f2(KG['c8'])>>** |
| **With 20 % reserve, kg** | <<f1(1.2*KG['c1'])>> | <<f1(1.2*KG['c2'])>> | <<f1(1.2*KG['c3'])>> | <<f1(1.2*KG['c4'])>> | <<f1(1.2*KG['c5'])>> | <<f1(1.2*KG['c6'])>> | <<f1(1.2*KG['c7'])>> | <<f1(1.2*KG['c8'])>> |

**Energy, turning force, effort**

| | Energy | Turning force needed | Motors | Printed parts (guess) |
|---|---------------|---------------------|---|----|
| Today | 15 J in the springs, 6.8 J in the dart | 0.05 to 0.14 N m each drill | 5 | <<PARTS['now'][0]>> |
| 1 | <<i(O['throw_500g'][1])>> J springs, <<i(O['throw_500g'][0])>> J in the air for 4 m | <<f2(O['c1_torque'][0])>> to <<f2(O['c1_torque'][3])>> N m each drill | 6 | 45 |
| 2, 3 | the same | none | 3 | 18, 22 |
| 4 | <<i(O['throw_450g'][1])>> J springs, <<i(O['throw_450g'][0])>> J in the air | small screw, <<to(O['torque_c4'],f2)>> N m | 4 | 28 |
| 5 | <<i(round(O['screw_energy'],-1))>> J for one hole, all through the line | about 2 N m | 4 | 24 |
| 6, 7 | <<i(round(O['screw_energy'],-1))>> J for one hole. Nothing flies | <<to(O['torque_30x300_c5'])>> N m in loam, <<to(O['torque_30x300_c8'])>> in firm loam; wide screw <<to(O['torque_wide_dry'][:1]+[O['torque_wide_damp'][1]])>> in sand | 3, 4 | 16, 26 |
| 8 | about <<i(round(O['c8_hole_J'],-1))>> J for two holes | <<f1(O['c8_torque'][0])>> to <<f1(O['c8_torque'][3])>> N m each drill | 7 | 40 |

- **Screw motor:** <<f1(MOT['stall'])>> N m when held, <<f1(MOT['short'])>> N m allowed for a short time. Enough for loam, not for every firm lawn.
- **Winch:** 150 N on a 26 mm drum is <<f1(O['winch_torque'])>> N m, <<i(O['winch_share'])>> % of the stall. It winds <<i(O['winch_mm_s']/10)>> cm a second at <<f1(O['winch_amp'])>> A. The maker allows only <<f1(MOT['cont'])>> N m for long, so pull for a minute, then pause. We assume that the present 1 mm line holds about 600 N, less at a knot. Nobody has pulled it.
- **Screw core:** 200 N bends it with <<i(O['bend_200N'])>> N m. That is <<i(O['stress_rod10'])>> MPa in a 10 mm steel rod, fine. A printed 14 mm core would see <<i(O['stress_pla14'])>> MPa and break.

## 5. The decision

> **Note of 23 December 2026.** The points were counted for a 17 kg robot. The team itself says that a gap of 77 to 73 says nothing. **Do not choose by them.** What decides now is what can be tried first with the parts at hand: SYSTEM_SUM.md.

Points 0 to 5. **Weights and why:** hold 25, because without hold nothing matters. Proof 20, because sums were wrong before in this project (49 N became 38). Helps when already stuck 15: that is the dream. Simple 15: today's set has 52 printed parts in the launcher alone. Weight 10: most are under 2 kg, so it separates little. Law and safety 10. Comes back alone 5. "Hold" and "weight" points come from the tables, the others are my judgement.

| | Hold 25 | Proof 20 | Stuck 15 | Simple 15 | Weight 10 | Law 10 | Back 5 | **Sum of 100** | Line leaves at | Tips at, 5 / 10 / 17 kg | Low enough? |
|----|---|---|---|---|---|---|---|---|------|--------|-------|
| Today | <<f1(M['now'][1]['hold'])>> | 1 | 5 | 1 | 0 | 1 | 4 | <<i(M['now'][0])>> | 55 cm | <<i(O['tip_now'][0])>> / <<i(O['tip_now'][1])>> / <<i(O['tip_now'][3])>> N | **no, out** |
| 1 | <<f1(M['c1'][1]['hold'])>> | 1 | 5 | 1 | <<f1(M['c1'][1]['weight'])>> | 1 | 4 | <<i(M['c1'][0])>> | 12 cm, barrel flat | <<sl(O['tip_12'])>> | yes |
| **2** | <<f1(M['c2'][1]['hold'])>> | 3 | 5 | 4 | <<f1(M['c2'][1]['weight'])>> | 1 | 3 | **<<i(M['c2'][0])>>** | 12 cm, barrel flat | <<sl(O['tip_12'])>> | yes |
| 3 | <<f1(M['c3'][1]['hold'])>> | 2 | 5 | 3 | <<f1(M['c3'][1]['weight'])>> | 1 | 1 | <<i(M['c3'][0])>> | 12 cm, barrel flat | <<sl(O['tip_12'])>> | yes |
| 4 | <<f1(M['c4'][1]['hold'])>> | 1 | 5 | 2 | <<f1(M['c4'][1]['weight'])>> | 1 | 2 | <<i(M['c4'][0])>> | 12 cm, barrel flat | <<sl(O['tip_12'])>> | yes |
| 5 | 0 | 0 | 1 | 2 | <<f1(M['c5'][1]['weight'])>> | 1 | 1 | <<i(M['c5'][0])>> | 12 cm | <<sl(O['tip_12'])>> | yes, but **out**: never holds |
| **6** | <<f1(M['c6'][1]['hold'])>> | 4 | 2 | 4 | <<f1(M['c6'][1]['weight'])>> | 5 | 4 | **<<i(M['c6'][0])>>** | 10 cm | <<sl(O['tip_10'])>> | yes |
| 7 | <<f1(M['c7'][1]['hold'])>> | 3 | 4 | 2 | <<f1(M['c7'][1]['weight'])>> | 5 | 5 | <<i(M['c7'][0])>> | 10 cm, anchor very near | <<sl(O['tip_near'])>> | just |
| 8 | <<f1(M['c8'][1]['hold'])>> | 2 | 3 | 1 | <<f1(M['c8'][1]['weight'])>> | 4 | 4 | <<i(M['c8'][0])>> | 10 cm | <<sl(O['tip_10'])>> | yes |

If the barrel of ideas 1 to 4 stays up during the pull (27 cm), a 10 kg robot tips at <<i(O['tip_27'][1])>> N and a 17 kg robot at <<i(O['tip_27'][2])>> N. **Then all four are out.** The tilt hinge is not a luxury.

**How firm is the result?** If "already stuck" counts 30 instead of 15, the plough leads with <<i(total('c2',dict(W,stuck=30))[0])>> to <<i(total('c6',dict(W,stuck=30))[0])>>. If the law question counts nothing, it leads with <<i(total('c2',dict(W,law=0))[0])>> to <<i(total('c6',dict(W,law=0))[0])>>. If proof counts only half, idea 6 stays ahead, <<i(total('c6',dict(W,proof=10))[0])>> to <<i(total('c2',dict(W,proof=10))[0])>>.

What the robot's own wheels give is not known, so I also tried other goals than 150 N. For 75, 100 and 200 N idea 6 stays first (<<RANKG[75][3:5]>>, <<RANKG[100][3:5]>>, <<RANKG[200][3:5]>> points). Idea 2 is second each time. So the open question about the wheels does not change the order, but the gap is always too small to decide anything.

**Recommendation.** **The choice between idea 6 (path A, later with the rail of idea 7) and idea 2 (path B) is open.** What speaks for the screw beyond the points: nothing flies, so the open question to the firearms registry does not hold it up (this is no legal advice). Most of the hold is tested before it is needed. And it can be tested in January with a stick and a screw. **Idea 2** wins if the plough digs into garden soil, or if the people who drive robots say "we never know beforehand".

## 6. Where the present design is the wrong direction

1. **One motor for everything.** It looked like less weight. It is the reason for most of it: the wiper motor weighs about 1.28 kg, and 3.91 kg of printed parts guide its force. Two small motors do winding and turning with <<i(1000*O['two_motors_kg'])>> g. Saving motors on the robot was the wrong thing to save.
2. **A clever dart.** Four motors, battery, radio and camera fly out to put 4.6 cm of drill into the soil. The clever part sits where every gram costs a throw, and where it can be lost.
3. **A high line.** It leaves 55 cm up. A 5 kg robot tips at <<i(O['tip_now'][0])>> N, below the hold in garden soil. A lighter launcher does not cure that. Hanging the rope into a low hook after the throw does not work on this one either [3].
4. **Throwing and holding hard do not fit well together.** What flies must be light. What goes deep must be pushed. A plough is the one way round this, because the pull itself drives it in.

With 38 N everything together may weigh <<f1(O['total_on_slope_38N'])>> kg on the 30 degree slope. So a launcher that is 1 or 2 kg lighter is nicer to test, but it does not make it a rescue set.

**Where it was right:** one line for everything. Letting go by turning back. The pull goes into printed stops, never into a small motor. The line leads the anchor home into its seat. The program watches the motor current and stops. And the habit to ask "what if".

| From the present set | Path A (6, 7) | Path B (2) |
|------------|------|---|
| Line on a drum, pull limited by motor current, watchdog, operator page | yes | yes |
| Line leads the anchor into a funnel and a seat switch | yes, it finds the screw | yes |
| Test pull before the real pull | yes, now before the risk | yes |
| Thread shape, lock wire, torque stop at two thirds, turning back | yes, longer, steel core | no |
| Springs, throw sums, soft front stops | no | yes |
| Soil sums, luggage scale tests, what was learned about printing | yes | yes |
| Wiper motor, big gears, rack, one-way bearings, side plates | no | no |
| Four dart motors, righting leg, dart battery, radio, camera | no | no |

## 7. The road, with stop rules

> **Order changed on 23 December 2026, the same in both papers.** First **test 4, in dry sand, with a box or cart of 3 to 5 kg**, wheels blocked and then free to roll (`which_ground/SAND_DAY.md`; wheels that a motor turns slowly come after that, no sheet yet): it decides whether any of this works. Second **test 1**, the stick, and the small screw beside it. Third **test 3**, with the scoop of `one_scoop` first. Fourth **test 5**, the talks. **Test 2**, the 25 cm screw, only if a 17 kg robot is really the goal. Tests 6 to 8 after that. The numbers in the table keep their old places.

Write the prediction down first. Test at the same spot on the same day. Glasses on, nobody in line with the rope.

| Nr | Test | Needs | I predict | Go on if | Stop or change if |
|---|--------------------------------|----------|--------------------|---------------|-------------------|
| 1 | **The stick.** Round stick, 20 mm thick, upright, 5, 10 and 15 cm deep. Pull level at the ground with the luggage scale, 3 times each, new spot each time. Stop at 20 kg | 1 hour, a broom handle | settled soil <<r2(PEG[50,'loam'][1])>>, <<r2(PEG[100,'loam'][1])>>, <<r2(PEG[150,'loam'][1])>> N. Dug bed <<r2(PEG[50,'bed'][1])>>, <<r2(PEG[100,'bed'][1])>>, <<r2(PEG[150,'bed'][1])>> N | 15 cm holds at least 4 times as much as 5 cm | under 30 N at 15 cm in settled soil: depth does not pay here, drop 1, 6, 7 |
| 2 | **The screw.** Print a 25 cm screw, 30 mm thread, 16 mm core. Turn it in with the printed handle and the scale (1 kg on it = 1 N m); print file and sheet: `tests/WEEKEND_TEST.md`. Hang water bottles on it as push | 1 day, printer | <<to(O['torque_test_screw'])>> N m, 1 to 3 kg of push (a guess). Do not pull on it with over 7 kg, plastic breaks | in to 20 cm in 8 of 10 with under 2.5 N m and under 5 kg push | over 8 kg push or 4 N m: thinner screw. Again: drop 6 and 7 |
| 3 | **Plough against the rest.** Printed plough 10 cm wide, filled to 500 g, line low, dragged 1.2 m: 60 cm to dig in, 60 cm to hold. 10 pulls in the garden, 10 in dry sand. Same day: stick and present drills | 1 weekend | dry sand <<hs('c2','dry')>> N. Dug bed <<hs('c2','bed')>>. Settled soil 0 to <<r2(H['c2']['loam'][2])>>: nobody knows | | digs in 8 of 10 **and** holds over 100 N in the garden: **path B it is.** Skates in 5 of 10: only for sand |
| 4 | **What does a stuck robot need?** 17 kg of water bottles on a cart with wheels, dug in to the axles. Pull from 12 cm and from 55 cm | half a day | <<r2(need(17,0,.6))>> to <<r2(need(17,0,1.0))>> N, and from 55 cm it tips at about <<i(17*g*HB/.55)>> N. Then again with slowly turning wheels: the difference is what the wheels are worth | under 150 N | far more: set the goal new before building |
| 5 | **Five talks** with robot drivers: "Would you set an anchor before you drive in?" | a week | | 3 of 5 say yes | fewer: idea 7 or 2 first |
| 6 | **The low winch.** Gear motor, drum, ratchet, roller at 10 cm | buy 1 motor (price not checked) | <<i(grp(WINCH))>> g, 150 N, <<i(O['winch_mm_s']/10)>> cm a second | 150 N ten times, under 500 g | motor over 60 C or ratchet slips: a worm gear motor, about 150 g heavier |
| 7 | **Mast and screw on a board** with 17 kg on it | second motor | | set, test pull, let go, find again: 8 of 10 | under 5 of 10 after three rounds: path B |
| 8 | **Real robot or cart,** five rescues from 10 m | an adult, a field | | 4 of 5 | then the rail of idea 7, not before |

- Tests 1 to 4 cost nothing, throw nothing and fit before the January deadlines. They give the project **measured** numbers of its own. That is worth more than a new drawing.
- Test 1 also decides between the two formulas. The high one says <<r2(PEG[100,'loam'][3])>> N for the 10 cm stick in settled soil, the low one <<r2(PEG[100,'loam'][4])>> N. My values for ideas 1, 6 and 7 lie in the middle between the two. Near the high one: their loam values go up, at most <<f1(O['formula_gap_narrow'])>> times. Near the low one: they shrink by the same factor, to about <<i(round(H['c6']['loam'][1]/O['formula_gap_narrow'],-1))>> N for idea 6. Twenty short concrete posts that others **measured** in five soils held 0.8 to 1.4 times the high formula and about three times the low one (`kedge/soil/SOIL_CHECK.md`, section 7). So my loam values are more likely too low than too high. That is a good sign, not a proof for a thin screw.
- **Finish the present dart and launcher as a test bench.** They can still show the throw, the homing and the pull limit. But put no more months into making them stronger.
- **Stop everything** if tests 1 and 3 both fail in garden soil. Then say so and publish the data. A clear "no" with 40 pulls behind it is a good result.

**Sources of the measured values:** [1] [tent pegs](https://backpackinglight.com/how-do-tent-stakes-interact-with-soils-to-create-holding-power/), taken from the project's soil check. [2] [launched plough, ICRA 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf). Motor: [37 mm gear motor 131:1](https://www.pololu.com/product/1107/specs). [3] Tipping and turning wheels: the project's rover study, docs/rover/ROVER_FIT.md, parts 5.3b and 5.4b.
