# Launcher and rover as one machine

State 24 Dec 2026, base D59, all sums run again with the weaker springs (three springs: 7.2 m/s), numbers of the launcher from params 1.11.0 (9 m of rope, 27 mm radius when full, 16.6 N per ampere). **The holding forces used here count only if the drills get in (open question).** **Every number here is calculated. Nothing has been fired, pulled or driven yet.** The holding force of the dart comes from `kedge/soil/SOIL_CHECK.md`. For the student there is one page: `MOUNTING_SHEET.pdf`.

## 1. The answer in short

| Question | Answer |
|---|---|
| Does the shot throw the rover over? | No, if the balance point is in the right place. On level ground a wheel hops 1 to 9 mm and the rover slides back 1 to 5 mm. On a 20 degree slope it is more: 13 mm for a 3 kg rover with three springs, 16 mm with the balance point as far back as allowed. |
| Does the winch throw it over? | **Yes, it can.** The rope pulls 55 cm above the ground. A 5 kg rover with 30 cm wheel base tips forward at about 27 N. The program's limit is 40 N. |
| Does the program notice? | **No.** The pull falls while the rover tips, so the limit is never reached and the winch goes on. About 5 to 8 seconds from "rear wheels lift" to "on its nose". |
| What gives way first? | Dry sand and a dug bed: the dart. Settled moist soil: rovers under about 9 kg tip first. |
| Can it pull the rover free? | Firm ground: yes. Loose sand with freely rolling wheels: **no**, it tips before it moves, whatever the weight. Loose sand, level, all wheels turning slowly: probably yes. Loose sand on a slope of 10 degrees: a toss-up, 20 degrees: no. **Wheels sunk to the axles: not without the sticks of 5.4, and with them a toss-up at best, only if the anchor is all the way in.** All of this about turning wheels is an estimate, see 5.3b. |
| Is a new printed part needed? | No. |

## 2. What is known about the rover, and what is not

Searched: README, base/spec, docs, knowledge, originals and all 51 pages of `originals/measurements.pdf` (looked at as pictures).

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
| empty, or reeling | 6.04 | -52 | 59 | -40 | 133 mm | 105 mm | 81 mm |
| dart loaded | 6.29 | -47 | 62 | -32 | 141 mm | 100 mm | 78 mm |
| drawn | 6.29 | -61 | 62 | -42 | 131 mm | 115 mm | 78 mm |
| dart hangs from the nose | 6.29 | -40 | 62 | -33 | 140 mm | 93 mm | 78 mm |

- With light or heavy bought parts: 5.6 to 6.5 kg. The battery is not in it.
- Printed plastic is 3.91 kg of this. The plates that may be printed with 30 % filling save 0.7 kg.
- The rope leaves at the sled's nose: **40 cm above the rover's plate, 18 cm in front of the deck**, 8 cm left of the deck's middle.

## 4. The shot

Own 3-D model: stiff rover, four springy wheels, friction, the sled hitting its soft rings (`recoil.c`). Wheels held still, friction 0.6.

| Rover | 1 spring: hop / back | 2 springs | 3 springs | 3 springs, wheels free to roll: back |
|---|---|---|---|---|
| 3 kg | about 2 / 1 mm | 5 / 3 mm | 9 / 5 mm | 35 mm |
| 5 kg | about 2 / 1 mm | 4 / 3 mm | 6 / 4 mm | 25 mm |
| 10 kg | about 1.5 / 1 mm | 2.2 / 2 mm | 2.9 / 3 mm | 15 mm |
| 15 kg | about 1.5 / 1 mm | 1.9 / 2 mm | 2.1 / 2.6 mm | 10 mm |

**On a 20 degree slope a light rover hops higher.** Three springs, deck in the middle: 3 kg 13 mm nose downhill and 10 mm uphill, 5 kg 6 and 8 mm, 10 kg 3 and 4 mm. With the balance point 12 cm ahead of the rear axle, nose uphill: 3 kg 13 to 16 mm, 5 kg 9 to 12 mm.

- **The building sheet's 2, 4 and 6 kg on a loose launcher are right.** With them it hops 2 to 4 mm and slides 6 to 9 mm (friction 0.3). Without weight I get 9, 15 and 24 mm of hop; the sheet's "2 cm and 7 cm" is more careful.
- **The launcher must not go as far back as possible.** With the balance point too close to the rear axle the rover falls over backward in the shot. Tested: 3 springs, nose 20 degrees uphill, plate 15 cm high:

| Balance point ahead of the rear axle | 3 kg | 5 kg | 10 kg |
|---|---|---|---|
| 9 cm | falls back | falls back | stands |
| 10.5 cm | falls back | stands, nose up 2.5 to 3 degrees | stands |
| **12 cm** | stands | stands | stands |

12 cm holds for wheel bases 25, 30 and 35 cm. The margin is thin for a light rover or a higher plate. A rover with less than 25 cm wheel base can't have 12 cm behind and enough in front: only level ground and one spring.

## 5. The pull

### 5.1 When does it tip?

Pull (N) that lifts the rear wheels. Level ground, straight ahead. The distance of the dart changes this by less than 2 N between 2 and 6 m.

| Rover | wheel base 20 cm | 30 cm | 40 cm | 30 cm, 20 degrees nose uphill | 30 cm, 20 degrees nose downhill |
|---|---|---|---|---|---|
| 3 kg | 14 | 22 | 30 | 32 | 9 |
| 5 kg | 17 | 27 | 37 | 39 | 12 |
| 10 kg | 26 | 40 | 55 | 54 | 22 |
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

### 5.3 Freely rolling wheels

Needed pull (N), dart 4 m away, the wheels roll but give no push. A star: it tips before it moves. The drag is the part of the weight in brackets.

| Rover | Slope | tips at | firm (0.1) | loose sand (0.3) | half dug in (0.6) |
|---|---|---|---|---|---|
| 3 kg | 0 | 22 | 9 | 28* | 58* |
| 3 kg | 10 | 28 | 25 | 44* | 74* |
| 3 kg | 20 | 32 | 40* | 58* | 88* |
| 5 kg | 0 | 27 | 11 | 34* | 71* |
| 5 kg | 10 | 33 | 30 | 53* | 91* |
| 5 kg | 20 | 39 | 48* | 71* | 108* |
| 10 kg | 0 | 40 | 16 | 50* | 104* |
| 10 kg | 10 | 48 | 44 | 78* | 132* |
| 10 kg | 20 | 54 | 70* | 103* | 156* |
| 15 kg | 0 | 53 | 21 | 65* | 136* |
| 15 kg | 10 | 62 | 57 | 102* | 173* |
| 15 kg | 20 | 69 | 92* | 135* | 205* |

- **More weight doesn't help against tipping before moving.** Both grow with weight. Only the drag counts. On the level the limit is a drag of 0.25.
- **Gears that hold the wheels still are much worse.** *Corrected on 24 December 2026, it was 0.6 and 71 N.* One locked wheel in dry sand on level ground needed 0.84 to 0.97 times its weight ([measured by others, 2020](https://link.springer.com/article/10.1186/s40648-020-00183-0)), in two other laboratories 0.5 to 0.8 ([list](../report/pull_to_weight/pull_to_weight.csv)). For the 5 kg rover with the launcher that is about 62 to 122 N (calculated), and we guess more if it is dug in. It tips either way. A worm gear motor without power is a locked wheel, a motor that can be turned by hand rolls. So never winch with wheels that stand still by themselves.

Heaviest whole machine, launcher included, that the dart can move with freely rolling wheels if tipping is prevented (kg):

| Ground at the dart | firm, level | firm, 20 degrees | loose sand, level | loose sand, 20 degrees |
|---|---|---|---|---|
| Settled soil, 38 N | 38 | 8.7 | 12.3 | 5.9 |
| Dug bed, 17 N | 17 | 3.9 | 5.5 | 2.6 |
| Dry sand, 6 N | 6 | 1.4 | 1.9 | 0.9 |

The launcher alone is 6 kg. In dry sand the winch can't move even the launcher, except on firm, level ground.

### 5.3b Wheels that turn slowly while the winch pulls

**An estimate. Only a test can decide it.** There is no rule to copy: the army manual FM 4-30.31 gives its reduction for tracks only and says it does "not apply to wheeled vehicles due to lack of traction" (paragraph 2-19, 2-30 and the note after 2-33). It adds only that power on the wheels "may reduce resistance".

A slowly slipping wheel pushes with its thrust and loses its rolling drag. What is left is its net push, as a part of the load on it (`sums/wheels.py`):

| Loose sand, slip about 0.2 to 0.4 | Net push |
|---|---|
| Own formula (Bekker, Janosi), small smooth wheel, 22 to 52 N on it: thrust 0.11 to 0.26, drag 0.24 to 0.43 | -0.25 to -0.05 |
| Measured by others: rover wheel with 35 N on three sands ([arXiv 2202.08495](https://arxiv.org/abs/2202.08495), figure 11, read off the plot): 1.5 to 5.5 N | +0.04 to +0.16 |
| **Used here** (the middle is my choice between the two lines above, not a result) | **0, range -0.25 to +0.15** |
| Stuck, sunk to the axles: the number of the [report](../report/GrappStar_Report.md), section 8 | **-0.3, range -0.8 to 0** |

In words: **slowly turning wheels about carry their own drag. They don't push the rover up a slope.** Needed pull in N, middle value and range. "May pull" is the smaller of two thirds of the tipping pull and 30 N (80 % of what the dart holds in settled soil).

| Rover | Level: needs | may pull, launcher in the middle / 9 cm back / with sticks | 10 degrees uphill: needs | may pull, middle / 9 cm back / sticks | Sunk to the axles, level: needs |
|---|---|---|---|---|---|
| 3 kg | 0 (0 to 23) | 16 / 20 / 30 | 15 (2 to 39) | 20 / 24 / 30 | 28 (0 to 75) |
| 5 kg | 0 (0 to 28) | 19 / 24 / 30 | 19 (3 to 47) | 23 / 28 / 30 | 34 (0 to 91) |
| 10 kg | 0 (0 to 41) | 28 / 30 / 30 | 27 (4 to 69) | 30 / 30 / 30 | 49 (0 to 130) |

- **Level, loose, not dug in: probably yes**, also without sticks. But 0 N means that the rover drives out by itself. One that is really stuck sits in the upper half of the range. There the sticks are needed: 5 kg needs up to 28 N and may pull 19 N without them, 30 N with them.
- **10 degrees: a toss-up.** Without the sticks it can also tip. **20 degrees: no** (5 kg needs 37 N, range 21 to 65).
- **Sunk to the axles: not without the sticks, and with them a toss-up at best.** With the sticks the program may pull 30 N. A 3 kg rover then needs 28 N, a 5 kg one 34, and it can be nothing or three times as much. And 30 N only hold if the drills are all the way in, which should be rare: where they really stop they hold a few newtons ([HOLD_THERE](../next_version/drill_bite/hold_there/HOLD_THERE.md)). Dig the wheels free by hand first.
- > **One number since 24 December, not two.** Here stood 0.4 of the weight (0.25 to 0.5) for wheels "half dug in", and 0.3 (0 to 0.8) in the report for wheels sunk to the axles. That was the same thing guessed twice, and the deeper case came out easier. The 0.4 was a drag of 0.6 less a push of 0.2, and that 0.6 rested on [one car pulled out with a jerk](../next_version/which_ground/WHICH_GROUND.md), withdrawn since. So 0.3 with its wide range counts here too. It is a guess. The careful number is 0.6.
- **If only the rear wheels are driven they give nothing.** The rope lifts the load off them: a 5 kg rover has 51 N on the rear axle at rest, 4 N at a pull of 25 N, none at 27 N. It is then the same as freely rolling wheels.
- A wheel that spins fast pushes a little more (measured 0.22 to 0.28 at slip 0.8), but it digs itself in and makes the rope loose.
- **Test that decides it:** rover on the real ground, hand scale level at the height of the plate. Pull it slowly with freely rolling wheels, then with slowly turning wheels. The difference is what the wheels are worth.

### 5.4 What helps

5 kg rover, wheel base 30 cm, battery over the rear wheels, freely rolling wheels.

| Change | tips at | drag it can take on the level |
|---|---|---|
| Launcher in the middle | 29 N | 0.25 |
| Front axle 9 cm ahead of the deck | 35 N | 0.31 |
| The same, plate 10 cm high, not 15 | 39 N | 0.34 |
| The same and 1 kg over the rear wheels | 45 N | 0.35 |
| **Two wooden sticks 20 cm ahead of the front wheels** | **74 N** | **0.61** |
| Launcher 0.7 kg lighter | 27 N | 0.25 (but 2 N less pull needed) |

**Don't lead the rope through a low hook on the rover's front while it still runs over the sled's nose.** The rope then bends about 109 degrees over the nose and pushes the sled off its rings at about 13 N (two springs).

### 5.4b Could the rope leave the nose and run low along the deck?

![The rope's way today and the idea](low_eye.svg)

**No, not as a hook that is hung in by hand after the throw.** The way itself exists (`sums/low_eye.py`, measured in the meshes). From the drum the rope would go down, then through a gap 12 mm high and about 3.5 cm wide between the lid of the electronics box and the end of the rail, then free between the two side plates to the front of the deck. The motor isn't in the way. An eye 5.5 cm above the rover's plate would bring the pull down from 55 to 21 cm above the ground. A 5 kg rover would then tip at about 76 N, not 27 N, and the sled would not be pushed at all. But the rope can't get there. It runs through the hole in the yoke, and that hole is a closed ring. The drum is on one end and the dart on the other. You would have to untie the dart after every throw. A slot in the ring isn't a small change: the ring sits in the middle of the beam that carries the springs. The rope would also bend about 50 degrees over the rear edge of the electronics box and press on it with 0.8 to 0.9 times the pull, so a second smooth guide would be needed there. The two wooden sticks give the same (74 N) with nothing printed. All ways side by side, and why each stick needs a flat shoe: [LOW_ROPE.md](LOW_ROPE.md).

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
| Winch stalls until the soft pins break, 149 N | 77 | 127 | 134 | 208 |
| Sled hits its rings, 1 spring | 76 | 137 | 154 | 215 |
| Sled hits its rings, 3 springs, 560 N (new estimate: about 500) | **149** | 271 | 304 | 427 |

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

The table counts with a drum radius of 25 mm (rope partly out). With the motor values the project assumes (6 N m and 12 A standing, 1.5 A and 45 turns a minute free). A motor from a shop list gives 0 to 40 % more. A 50 N pull with a full drum takes about 4.5 A.

| Step | Time | Energy | Highest current |
|---|---|---|---|
| Draw 1 / 2 / 3 springs | 49 s | 0.14 / 0.16 / 0.18 Wh | 2.6 / 3.7 / 4.8 A |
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
| Throw on the level | 1.7 m | 3.5 m | 4.8 m |
| Throw 10 / 20 degrees uphill | 1.4 / 1.1 m | 3.0 / 2.5 m | 4.2 / 3.5 m |
| Way it can be pulled with 15 N | 0 | 2.6 m | 4.2 m |
| Way with 27 N | 0 | 1.3 m | 3.6 m |
| Way with 40 N | 0 | 0 | 2.6 m |

The way ends early because the program lowers the pull when the dart is close (the rope would push the sled back). With one spring that leaves 14 N at 2 m, with two 27 N, with three 41 N. So one spring is for tests, two for a light pull, and **a real rescue needs three**. (New on 23 December: the springs are weaker than first thought, and the program now counts them one by one.)

**Height of the rope over level ground, dart 4.1 m from the nose:** 49 cm at 0.5 m, 42 cm at 1 m, 29 cm at 2 m, 16 cm at 3 m.

- **Ground lip:** the rope touches the edge only if the ground ahead is more than about 55 cm higher than the ground under the rover. If it does touch, it doesn't saw: the piece between edge and dart stands still while the winch winds.
- **Stones or a hump** must be lower than the heights above. Close to the dart nothing may stand.
- **Angle at the dart:** the rope pulls up by 15 degrees at 2 m, 10 at 3 m, 7 at 4 m. The soil study counted with 3 to 8. So start pulls with the dart 3 m away or more.
- **Own wheel:** a tight rope never touches it. A loose one does. About 1 m of rope is loose after a 3-spring shot, and it lies 4 cm from the inside of the left front wheel (track 30 cm, wheel 5 cm wide). First wind in, then drive.
- **Wheel speed:** the winch winds 4.5 to 5.4 cm/s. The wheels should turn 6 to 8 cm/s at the rim: 11 to 15 turns a minute for a 10 cm wheel. Faster gives loose rope and digs.

## 8. Findings for the project

Already corrected in the repository: the pull limit rule and the tipping test (jetson/README.md, TEST_PLAN.md), the two rover rows in ASSUMPTIONS.md, "rover screws first, box after" in TEST_PLAN.md, the pull at 25 N on a rover (CALIBRATION.md, part 4). Still open:

| | Where | What is wrong | Smallest fix |
|---|---|---|---|
| SHOULD | build guide lines 279, 296, 297 | No word that 4 of 11 rover holes are under the electronics box | One sentence: rover screws first, box after |
| SHOULD | jetson/grappstar/rover.py:31 | The page says "drive" only when the line already holds and the motor is off. Wheels and winch never work together | Tell the operator before each pull: "Turn the wheels slowly while the line winds in" |
| NICE | kedge/DART_PULLTEST.md:93, kedge/dart_anchor.py:35 | 40 cm rope height is from an old launcher; now 55 cm | Hold the scale at 55 cm |
| NICE | stage 5 sheet, line 103 | "weighs 5 kg" | about 6 kg |

## 9. What I could not check

- Everything about the rover, see part 2. The motor: weight, current, strength, heat are guesses.
- The drag numbers (0.1, 0.3, 0.6) are for car tyres. What turning wheels give is an estimate with a wide range, see 5.3b.
- The two deck tiles are treated as one stiff plate. The launcher's feet and bridges tie them together; I did not calculate that joint again.
- The holding force of screws in the rover's plate is my estimate. Pull one with the scale.
- Wet or sandy rope, wind, a rover that sinks on one side.

## 10. Files

| File | What |
|---|---|
| MOUNTING_SHEET.pdf, .html | the page for the student; `python3 sums/sheet.py` makes both |
| low_eye.svg | the sketch in 5.4b |
| sums/drawing_side.svg, drawing_top.svg | the two drawings of the sheet, to scale |
| sums/model.py, a_export.py | weight and balance from the meshes |
| sums/recoil.c, recoil_run.py, recoil_back.py, rule12.py | the shot |
| sums/pull.py, who_first.py, better.py, tipover.py | tipping and pulling |
| sums/wheels.py, maypull.py | slowly turning wheels, and the "may pull" columns |
| sums/low_eye.py, cutplane.py, low_eye_sketch.py | the low way for the rope |
| sums/rope.py, fix.py, reach.py, holes.py | rope to the side, screws, reach of the screwdriver |
| sums/power.py, mission.py | motor, battery, distances |
| sums/*.json | the results |

To run the sums again (not needed for the sheet): first `a_export.py` with the CAD Python and `GRAPPSTAR_BUILD=D51`. It writes the meshes (`parts.npz`, not stored here) in about 3 minutes. For the shot also `gcc -O2 -o recoil recoil.c -lm`.
