# Launcher and rover as one machine

State 23 Dec 2026, base D59. **Every number here is calculated. Nothing has been fired, pulled or driven yet.** The holding force of the dart comes from `kedge/soil/SOIL_CHECK.md`. For the student there is one page: `MOUNTING_SHEET.pdf`.

## 1. The answer in short

| Question | Answer |
|---|---|
| Does the shot throw the rover over? | No, if the balance point is in the right place. A wheel hops 2 to 9 mm, the rover slides back 2 to 6 mm. |
| Does the winch throw it over? | **Yes, it can.** The rope pulls 55 cm above the ground. A 5 kg rover with 30 cm wheel base tips forward at about 27 N. The program's limit is 40 N. |
| Does the program notice? | **No.** The pull falls while the rover tips, so the limit is never reached and the winch goes on. About 5 to 8 seconds from "rear wheels lift" to "on its nose". |
| What gives way first? | Dry sand and a dug bed: the dart. Settled moist soil: rovers under about 9 kg tip first. |
| Can it pull the rover free? | Firm ground: yes. Loose sand with dead wheels: no, it tips before it moves, whatever the weight. Loose sand with slowly turning wheels: on the level, if the dart sits in settled soil and the launcher stands as in 5.4. Up a 10 degree slope only light rovers, and only with the sticks. |
| Is a new printed part needed? | No. |

## 2. What is known about the rover, and what is not

Searched: README, base/spec, docs, knowledge, originals and all 51 pages of `originals/measurements.pdf` (looked at as pictures). `kedge/measurements.pdf` does not exist.

| Thing | Known? | Where |
|---|---|---|
| Battery 3S, 5200 mAh | yes; about 0.34 kg, 13 x 4.3 x 2.5 cm from a shop page | build guide, line 258 |
| Computer, video receiver, cameras | yes | docs/build/SYSTEM_ELECTRICAL.md |
| The rover's drive is not run by the computer; a person drives | yes | jetson/grappstar/rover.py:27-38 |
| Free place 24 x 28 cm, plate 15 cm high | **guess** | base/spec/ASSUMPTIONS.md, part 5 |
| Weight, wheel base, track, wheel size, motors, plate, brake | **nothing at all**. No picture, no list, no size | docs/build/MEASURE_RESULTS.md is empty |

So I calculated a family of rovers: 3, 5, 10, 15 kg, wheel base 20, 30, 40 cm, track 30 cm, plate 15 cm high, their own centre 10 cm high. Where nothing else is said: wheel base 30 cm, deck in the middle.

## 3. Weight and balance of the launcher

From the meshes, with bought parts from shop pages (motor 1.28 kg, not weighed). Zero is the main shaft: x forward, y left, z up. The deck's underside is at z = -173.

| State | kg | x | y | z | above the plate | behind the deck's front edge | right of the rope |
|---|---|---|---|---|---|---|---|
| empty, or reeling | 6.00 | -52 | 58 | -39 | 134 mm | 106 mm | 82 mm |
| dart loaded | 6.25 | -47 | 62 | -31 | 142 mm | 101 mm | 78 mm |
| drawn | 6.25 | -62 | 62 | -41 | 132 mm | 115 mm | 78 mm |
| dart hangs from the nose | 6.25 | -40 | 62 | -32 | 141 mm | 94 mm | 78 mm |

- With light or heavy bought parts: 5.5 to 6.4 kg. The battery is not in it.
- Printed plastic is 3.87 kg of this. The plates that may be printed with 30 % filling save 0.7 kg.
- The rope leaves at the sled's nose: **40 cm above the rover's plate, 18 cm in front of the deck**, 8 cm left of the deck's middle.

## 4. The shot

Own 3-D model: stiff rover, four springy wheels, friction, the sled hitting its soft rings (`recoil.c`). Wheels held still, friction 0.6.

| Rover | 1 spring: hop / back | 2 springs | 3 springs | 3 springs, wheels free to roll: back |
|---|---|---|---|---|
| 3 kg | about 2 / 1.5 mm | 6 / 4 mm | 9 / 6 mm | 46 mm |
| 5 kg | about 2 / 1.5 mm | 4 / 3 mm | 6 / 5 mm | 31 mm |
| 10 kg | about 2 / 1.5 mm | 2 / 2.5 mm | 2.7 / 3.5 mm | 17 mm |
| 15 kg | about 2 / 1.5 mm | 1.8 / 2 mm | 2.3 / 3 mm | 11 mm |

- **The building sheet's 2, 4 and 6 kg on a loose launcher are right.** With them it hops 2 to 5 mm and slides 4 to 12 mm (friction 0.3). Without weight I get 8, 17 and 26 mm of hop; the sheet's "2 cm and 9 cm" is more careful.
- **The launcher must not go as far back as possible.** With the balance point too close to the rear axle the rover falls over backward in the shot. Tested: 3 springs, nose 20 degrees uphill, plate 15 cm high:

| Balance point ahead of the rear axle | 3 kg | 5 kg | 10 kg |
|---|---|---|---|
| 9 cm | falls back | falls back | stands |
| 10.5 cm | falls back | stands, nose up 4 to 5 degrees | stands |
| **12 cm** | stands | stands | stands |

12 cm holds for wheel bases 25, 30 and 35 cm. The margin is thin for a light rover or a higher plate. A rover with less than 25 cm wheel base can't have 12 cm behind and enough in front: only level ground and one spring.

## 5. The pull

### 5.1 When does it tip?

Pull (N) that lifts the rear wheels. Level ground, straight ahead. The distance of the dart changes this by less than 2 N between 2 and 6 m.

| Rover | wheel base 20 cm | 30 cm | 40 cm | 30 cm, 20 degrees nose uphill | 30 cm, 20 degrees nose downhill |
|---|---|---|---|---|---|
| 3 kg | 14 | 22 | 30 | 32 | 9 |
| 5 kg | 17 | 27 | 37 | 38 | 12 |
| 10 kg | 26 | 40 | 54 | 54 | 22 |
| 15 kg | 34 | 53 | 72 | 69 | 31 |

Check by hand, 5 kg, 30 cm: weight 108 N x 0.142 m = 15.4 N m; rope lever 0.568 m; 27.1 N.

While it tips, the pull it needs gets smaller (5 kg: 27 N at the start, 21 N at 10 degrees, 14 N at 20 degrees). At 35 degrees, after 31 cm of rope, it falls by itself. That is why the limit in the program can't help.

### 5.2 What gives way first?

| | holds (range) | 3 kg | 5 kg | 10 kg | 15 kg |
|---|---|---|---|---|---|
| Settled moist soil | 38 N (20 to 60) | tips | tips | about equal | dart lets go |
| Dug bed | 17 N (10 to 28) | dart lets go | dart lets go | dart lets go | dart lets go |
| Dry sand | 6 N (3 to 14) | dart lets go | dart lets go | dart lets go | dart lets go |

With a 20 cm wheel base also the dug bed is a toss-up for 3 and 5 kg.

### 5.3 Dead wheels and slowly turning wheels

Needed pull (N), dart 4 m away. First number: wheels roll but give no push. Second: **the wheels turn slowly while the winch pulls**, 40 % less (a truck recovery rule; on a small rover it may differ). A star: it tips before it moves.

| Rover | Slope | tips at | firm (0.1) | loose sand (0.3) | half dug in (0.6) |
|---|---|---|---|---|---|
| 3 kg | 0 | 22 | 9 / 5 | 28* / 17 | 58* / 35* |
| 3 kg | 10 | 28 | 25 / 15 | 44* / 26 | 74* / 44* |
| 3 kg | 20 | 32 | 39* / 24 | 58* / 35* | 88* / 53* |
| 5 kg | 0 | 27 | 11 / 7 | 34* / 20 | 71* / 43* |
| 5 kg | 10 | 33 | 30 / 18 | 53* / 32 | 90* / 54* |
| 5 kg | 20 | 38 | 48* / 29 | 71* / 42* | 107* / 64* |
| 10 kg | 0 | 40 | 16 / 10 | 49* / 30 | 103* / 62* |
| 10 kg | 10 | 48 | 44 / 26 | 77* / 46 | 132* / 79* |
| 10 kg | 20 | 54 | 70* / 42 | 103* / 62* | 156* / 94* |
| 15 kg | 0 | 53 | 21 / 13 | 65* / 39 | 136* / 81* |
| 15 kg | 10 | 62 | 57 / 34 | 102* / 61 | 173* / 104* |
| 15 kg | 20 | 69 | 92* / 55 | 135* / 81* | 205* / 123* |

- **More weight doesn't help against tipping before moving.** Both grow with weight. Only the drag counts. On the level the limit is a drag of 0.25 with dead wheels and about 0.4 with turning wheels.
- **A third case is worse than dead wheels: gears that hold the wheels still.** Then the rover slides (0.6): 71 N for 5 kg. It tips. So never winch with wheels that stand still by themselves.
- Turning the wheels has a price: at 25 N a 5 kg rover has only 4 N left on its rear wheels. If only the rear wheels are driven, they stop helping.

Heaviest whole machine, launcher included, that the dart can move if tipping is prevented (kg, dead / turning wheels):

| Ground at the dart | firm, level | firm, 20 degrees | loose sand, level | loose sand, 20 degrees |
|---|---|---|---|---|
| Settled soil, 38 N | 38 / 63 | 8.7 / 14.5 | 12.3 / 20 | 5.9 / 9.9 |
| Dug bed, 17 N | 17 / 28 | 3.9 / 6.5 | 5.5 / 9.2 | 2.6 / 4.4 |
| Dry sand, 6 N | 6 / 10 | 1.4 / 2.3 | 1.9 / 3.2 | 0.9 / 1.6 |

The launcher alone is 6 kg. In dry sand the winch can't move even the launcher, except on firm, level ground.

### 5.4 What helps

5 kg rover, wheel base 30 cm, battery over the rear wheels.

| Change | tips at | drag it can take, dead / turning wheels |
|---|---|---|
| Launcher in the middle | 29 N | 0.25 / 0.41 |
| Front axle 9 cm ahead of the deck | 35 N | 0.31 / 0.50 |
| The same, plate 10 cm high, not 15 | 39 N | 0.34 / 0.54 |
| The same and 1 kg over the rear wheels | 45 N | 0.36 / 0.57 |
| **Two wooden sticks 20 cm ahead of the front wheels** | **74 N** | **0.61 / 0.96** |
| Launcher 0.7 kg lighter | 27 N | 0.25 / 0.41 (but 2 N less pull needed) |

**With a safety margin** (use only two thirds of the tipping pull), wheels turning slowly, loose sand. "Needs / may pull" in N:

| Rover | Launcher in the middle, level | Front axle 9 cm ahead, level | With sticks, 10 degrees uphill |
|---|---|---|---|
| 3 kg | 17 / 16, just not | 17 / 20, yes | 27 / 30, yes |
| 5 kg | 21 / 19, just not | 21 / 24, yes | 33 / 30, just not |
| 10 kg | 30 / 28, just not | 30 / 30, on the edge | 47 / 30, no |

The 30 N is 80 % of the 38 N the dart holds in settled soil. In a dug bed (14 N allowed) none of these work.

**Don't lead the rope through a low hook on the rover's front.** It looks like the easy answer. The rope would then bend about 109 degrees over the sled's nose and push the sled off its rings at about 13 N (two springs).

### 5.5 Rope to the side

Taut rope round the real meshes, no friction (`rope.py`).

| Rope, from straight ahead | What happens | 5 kg rover tips at (left / right) |
|---|---|---|
| 0 to 30 degrees | stays in the groove of the sled's nose, touches nothing else | 29 / 29 N at 20 degrees |
| 45 degrees | last safe angle, climbs the groove's side | 38 / 38 N |
| 50 degrees | **jumps off the nose** and lies on the sled's side | |
| 60 to 110 degrees | rubs on the sled's side **and the front edge of the rail** | 90 degrees: 30 / 31 N |

- The drum sees little of this: the rope still comes from behind through the hole in the yoke.
- Rule: at most 30 degrees each way. The dart asks for the same (soil study: before the drills hold, about 3 N from the side rolls it).
- Put the **deck's middle** on the rover's middle, not the rope. Test case: 5 kg rover standing across a 20 degree slope, rope 45 degrees downhill. Deck in the middle: tips at 20 N (left) and 22 N (right). Rope in the middle: 33 N and only 9 N. The rope is then 8 cm left of the middle, so the rover will turn a little to the right in a pull.

### 5.6 Loads on the fixing points

The deck as a stiff plate that can press but not pull (`fix.py`). Hardest pull on one screw, N.

| Case | all 11 | the 7 you can reach | 4 corners | 4 round the launcher's feet |
|---|---|---|---|---|
| Rope 50 N straight | 22 | 36 | 37 | 56 |
| Rope 50 N, 45 degrees | 25 | 30 | 37 | 58 |
| Rope 50 N, 90 degrees | 22 | 23 | 27 | 76 |
| Winch stalls until the soft pins break, 139 N | 71 | 118 | 124 | 193 |
| Sled hits its rings, 1 spring | 76 | 137 | 154 | 215 |
| Sled hits its rings, 3 springs, 560 N | **149** | 271 | 304 | 427 |

The "sled hits" rows treat a short blow as a steady force, so they are on the safe side. Sideways load per screw stays under 25 N in every 50 N pull with 7 or 11 screws. The shot is the hard case for the screws, not the winch.

**The screws that are there fit.** Each hole has a 5 mm deep pocket. The head of an M3 x 8 sinks in, 3 mm of deck stay under it, **5 mm come out below**.

| Plate of the rover | How | Holds, own estimate |
|---|---|---|
| Plastic, 5 mm or more | hole 2.5 mm, M3 x 8, all 11 | about 300 N each |
| Wood, 18 mm or more | wood screws of the test board, all 11 | about 500 N each |
| Metal up to 2 mm | hole 3.4 mm, M3 x 8, plain nut below. A lock nut is too tall. **It isn't sure that nuts are there** | the head in the plastic decides, about 600 N |
| Everything else | launcher stays on its wooden board, cut to 28 x 32 cm; tied at 4 corners with the 1 mm rope, 4 turns each; wood blocks front and rear | over 1000 N each corner |

**Four of the 11 holes are under the electronics box** (measured in the meshes, `reach.py`). They must be screwed in before the box goes on.

## 6. Motor, battery, heat

With the motor values the project assumes (6 N m and 12 A standing, 1.5 A and 45 turns a minute free). A motor from a shop list gives 0 to 40 % more. My tow currents agree with the corrected winch sum of today (50 N: 4.8 A).

| Step | Time | Energy | Highest current |
|---|---|---|---|
| Draw 1 / 2 / 3 springs | 49 s | 0.15 / 0.16 / 0.19 Wh | 2.8 / 4.1 / 5.4 A |
| Gentle wind-in | 40 s | 0.08 Wh | |
| Pull 2.2 m at 15 / 27 / 40 N | 41 / 45 / 49 s | 0.31 / 0.44 / 0.60 Wh | 2.4 / 3.1 / 3.8 A |
| Bring the dart home | 124 s | 0.27 Wh | |
| **One mission, motor only** | **about 4.5 min** | **1.1 Wh, 100 mAh** | |

- **Day:** battery 57.7 Wh, 46 Wh usable. The computer and radio take about 19 W and empty it in **2.4 hours** without any mission. One mission every 10 minutes: 11 missions. The motor is only a quarter of that. The rover's own wheels are not counted: unknown.
- **Stall:** 9 to 11 A. The 20 A fuse **never** blows at that. The program's stall check (300 ms, base_logic.h:317) is the only thing that acts in time. Without it the winding goes from 40 to 155 degrees in 24 to 55 s.
- **Heat:** one mission warms the motor by about 8 to 11 K. Without a pause it ends about 60 K above the air, with 10 minutes pause 22 to 27 K. The plate it sits on is PLA and softens at 55 to 60 degrees. So: 10 minutes between missions, shade, stop when the motor is too hot to touch. Good to about half, because the motor isn't known.

## 7. From where can it be pulled free?

| | 1 spring | 2 springs | 3 springs |
|---|---|---|---|
| Throw on the level | 2.0 m | 4.4 m | 5.9 m |
| Throw 10 / 20 degrees uphill | 1.7 / 1.4 m | 3.8 / 3.2 m | 5.2 / 4.4 m |
| Way it can be pulled with 15 N | 0.6 m | 3.8 m | 5.4 m |
| Way with 27 N | 0 | 3.2 m | 4.8 m |
| Way with 40 N | 0 | 2.2 m | 3.7 m |

The way ends early because the program lowers the pull when the dart is close (the rope would push the sled back). With one spring that leaves 20 N at 2 m. So one spring is for tests, not for pulling.

**Height of the rope over level ground, dart 4.1 m from the nose:** 49 cm at 0.5 m, 42 cm at 1 m, 29 cm at 2 m, 16 cm at 3 m.

- **Ground lip:** the rope touches the edge only if the ground ahead is more than about 55 cm higher than the ground under the rover. If it does touch, it doesn't saw: the piece between edge and dart stands still while the winch winds.
- **Stones or a hump** must be lower than the heights above. Close to the dart nothing may stand.
- **Angle at the dart:** the rope pulls up by 15 degrees at 2 m, 10 at 3 m, 7 at 4 m. The soil study counted with 3 to 8. So start pulls with the dart 3 m away or more.
- **Own wheel:** a tight rope never touches it. A loose one does. About 1 m of rope is loose after a 3-spring shot, and it lies 4 cm from the inside of the left front wheel (track 30 cm, wheel 5 cm wide). First wind in, then drive.
- **Wheel speed:** the winch winds 4.5 to 5.4 cm/s. The wheels should turn 6 to 8 cm/s at the rim: 11 to 15 turns a minute for a 10 cm wheel. Faster gives loose rope and digs.

## 8. Findings for the project

| | Where | What is wrong | Smallest fix |
|---|---|---|---|
| **MUST** | jetson/grappstar/mission.py:141 and 1231, firmware base_logic.h:1099-1133, jetson/README.md:620, docs/build/TEST_PLAN.md:35 | Limit 40 N is above the tipping pull of a rover under 10 kg, and nothing notices tipping | No code. Add to the limit rule: "and never more than two thirds of the pull that lifts the rover's rear wheels". Add the tipping test as step 0 of part E |
| **MUST** | base/spec/ASSUMPTIONS.md:84 | Says "does it tip the rover: no ... 20 cm above the deck". It is 39 cm above the deck, 55 cm over the ground, and it can tip | Correct the row |
| **MUST** | build guide lines 279, 296, 297; TEST_PLAN part E step 1 | No word that 4 of 11 rover holes are under the electronics box | One sentence: rover screws first, box after |
| SHOULD | jetson/grappstar/rover.py:31, mission.py:1217-1240 | The page says "drive" only when the line already holds and the motor is off. Wheels and winch never work together, so the 40 % is lost | Tell the operator before each pull: "Turn the wheels slowly while the line winds in" |
| SHOULD | base/spec/ASSUMPTIONS.md:81 | Asks for longer bolts "through 8 mm of deck". The pockets make M3 x 8 long enough | Use the table in 5.6 |
| SHOULD | firmware/base/CALIBRATION.md, part 4 | The 25 N pull can tip a small rover (17 to 27 N) | Do it on the board, or with somebody holding the rover |
| NICE | kedge/DART_PULLTEST.md:93, kedge/dart_anchor.py:35 | 40 cm rope height is from an old launcher; now 55 cm | Hold the scale at 55 cm |
| NICE | stage 5 sheet, line 103 | "weighs 5 kg" | about 6 kg |
| NICE | base/out/d51/physics/d51_physics.json, RANGE_NOTE.md:20 | Still show the old tow current (2.94 A); the program behind them is corrected | Run the physics again |

## 9. What I could not check

- Everything about the rover, see part 2. The motor: weight, current, strength, heat are guesses.
- The drag numbers (0.1, 0.3, 0.6) are for car tyres. The 40 % is for trucks.
- The two deck tiles are treated as one stiff plate. The launcher's feet and bridges tie them together; I did not calculate that joint again.
- The holding force of screws in the rover's plate is my estimate. Pull one with the scale.
- Wet or sandy rope, wind, a rover that sinks on one side.

## 10. Files

| File | What |
|---|---|
| MOUNTING_SHEET.pdf, .png, .html | the page for the student |
| drawing_side.svg, drawing_top.svg | its two drawings, to scale |
| model.py, a_export.py | weight and balance from the meshes |
| recoil.c, recoil_run.py, rule12.py | the shot |
| pull.py, who_first.py, better.py, tipover.py | tipping and pulling |
| rope.py, fix.py, reach.py, holes.py | rope to the side, screws, reach of the screwdriver |
| power.py, mission.py | motor, battery, distances |
| *.json | the results |
