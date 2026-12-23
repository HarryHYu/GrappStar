# Concept 0: the robot sets its own anchor

23 December 2026. **A picture of where the project could go. Nothing is built, bought or measured.** It follows path A of NEXT_VERSION.md. Whether path A or the plough is built is still open.

## 1. The idea in five sentences

A mast at the robot's rear carries a 30 cm screw, and a motor turns the screw into good ground. The winch line runs over a pulley on the sliding carriage, down **through the hollow drive** and to an eye at the screw's ground line. So one line does four jobs: it pushes the screw down, holds it in the drive, pulls the robot back and leads the drive onto the screw again. When the line goes slack, two springs lift the carriage off, and the screw stays in the ground. Two gear motors, one small servo and the robot's own wheels are enough; there is no latch.

<img src="concept/img/set_on_robot.jpg" width="49%" alt="The set on the robot"> <img src="concept/img/cut_open.jpg" width="49%" alt="Cut open">

**Does it work on paper? Yes, with one condition: the robot must drive the last 40 cm back to the screw with its own wheels.** The line can't do that part, because the drive must first go up over the screw. The set weighs **1.6 kg, not 1.2**.

## 2. One whole use

<img src="concept/img/steps.jpg" width="100%" alt="Six steps">

| Step | What moves | Which motor | What can go wrong |
|---|---|---|---|
| 1 Ready | nothing. The locked line (12 N) presses the screw into the cup | none, ratchet | bumps: two soft fingers stop the screw from swinging |
| 2 Turn in, 15 turns, about 26 s | line in, carriage down, screw turns | winch + screw | stone or root: current rises, turn back, try 20 cm further on |
| 3 Let go | cup turns back a little, line loose, springs lift the carriage | screw, winch, servo lifts the pawl | the cup sticks: wiggle it left and right |
| 4 Test pull | robot drives 30 cm, line tight. The pull holds the carriage down, so the line leaves **7 cm** above the ground | winch, up to about 110 N | the screw moves: set it again somewhere else |
| 5 Drive and pay out | line out, at most 8 to 11 cm a second. A falling carriage shows that the line is too tight | winch, wheels | robot too fast, or the line hooks on something |
| Stuck | winch pulls the robot back, 5 to 7 cm a second | winch, wheels turn slowly | motor gets hot: over 54 to 73 N only for a short time, then pause on the ratchet |
| 6 Come back, turn out | see below | wheels, winch, screw | see below |

### The way back, step by step

<img src="concept/img/back.jpg" width="60%" align="right" alt="The way back">

1. About 40 cm before the screw the winch gives slack. The carriage goes up, out of the way.
2. **A.** The robot backs up with its wheels. The open V (11 cm wide) meets the orange neck. The whole mast sits on a side slide (4 cm each way), so the V moves the mast and not the robot.
3. A switch clicks. The robot rolls 1 cm forward and lets its wheels run free.
4. **B.** The winch pulls gently. The carriage slides down, the line leads the cup to the neck, the funnel does the rest.
5. **C.** The screw motor turns the cup slowly to the left. Within half a turn two pins drop between two teeth. The head is a ball, so it also works when it stands crooked.
6. **D.** Turning on to the left lets the screw climb out. The winch gives line in step.
7. The cup fits in two ways, half a turn apart. The slot looked at the robot when it was set, so the program can tell which one it is. It needs that to stop with the slot to the robot next time.

**Tried with the real shapes in code** (`check_return.py`): 3 cm to the side at the height of the fork, robot turned 10 degrees, screw leaning 10 degrees wrong in 8 directions. **24 of 25 cases catch**, one jams on the teeth. At 12.5 degrees only 10 of 16 catch: that is the edge. The code knows shapes only. It knows no friction and no dirt.

**If it can't be caught:** let the rest of the line run off the drum, drive on, and a person turns the screw out later with a hand key. That costs 0.3 kg of simple parts, not a robot.

## 3. Parts and mass

<img src="concept/img/exploded.jpg" width="55%" align="right" alt="All parts">

D = data sheet, C = from the drawing, G = guess.

| Part | g | |
|---|---|---|
| Screw: steel core, printed thread and neck, pins | 311 | C |
| Two 37 mm gear motors 131:1 | 390 | D |
| Encoders on them / pawl servo | 20 / 13 | G / D |
| Carriage: housing, funnel, cup, gears, pulley | 209 | C |
| Its bearings, steel ring, screws | 85 | G |
| Back plate, fork, yoke | 194 | C |
| Two carbon rails / springs, switches | 60 / 60 | C / G |
| Side slide | 78 | C |
| Drum, pawl, bearing, 11 m line | 56 | G |
| Driver board, wires, box | 120 | G |
| **Sum** | **1597** | |

All printed parts fit a 256 mm printer. Printed parts count as 55 % full, gears, cup and screw as 80 to 100 %. With 20 % reserve it is 1.9 kg. The study guessed 300 g for mast, slide, socket and foot. Drawn, they are about twice that.

## 4. Calculated and guessed

<img src="concept/img/pull.jpg" width="49%" alt="The pull"> <img src="concept/img/setting.jpg" width="49%" alt="Setting the screw">

| Calculated (`calc.py`) | Result |
|---|---|
| Hardest push on the screw, 17 kg robot | 76 N. Then the **rear** wheels lift (the study says front; that is a slip) |
| Turning force on the screw, gear 1.5 : 1 | 3.6 N m for a short time. Needed: 1.5 to 2.3 in loam, 2.0 to 3.3 in firm loam (study) |
| Pull that tips the robot, level ground | 334 N at 7 cm line height, 198 N at 12 cm |
| Mast | top moves 1.4 mm when pushing, twists 0.4 degrees |
| Winch | 150 N on the empty drum: 2.1 N m, 4.5 cm a second, 2.7 A. **Full drum: at most 136 N.** 10 m of line fit in 5 layers |
| Hold, 30 mm screw, middle of two textbook ways | dry sand 73, damp sand 109, dug bed 95, settled loam 221 N |
| Why the neck has a slot | pulled at its top, the screw would hold about 30 % less |
| Why it leans 15 degrees | upright holds about 15 % less |
| Things that hit each other | none, in 465 checked positions and 820 pairs of parts, line included |

So 150 N is reached only in settled loam. For sand and beds the study's wide screw (45 mm) is meant; it fits through the fork.

**Guessed:** robot (block, wheel base 30 cm, wheels 15 cm), all soil values, friction of the line on the steel ring (0.12), stiffness of the carbon rails, springs of 10 N each, length of the motor shaft. The motor's 2.5 N m is a short time limit, not a duty for minutes.

## 5. The five biggest doubts

| | Doubt | Cheapest test |
|---|---|---|
| 1 | **The screw turns but does not climb out.** The springs can lift it with only 5 N more than its weight. The thread must do the work, in loose sand perhaps in vain | printed screw, turn it out by hand without pulling, 10 times in each soil. Over 2 cm lost per 15 turns: a third motor for the carriage is needed (about 250 g) |
| 2 | **Dirt and friction.** Mud in the funnel, a jam on the teeth | print neck, fork, funnel and cup, push them together by hand, 20 times clean, 20 times with wet soil. Under 16 of 20: bigger gaps |
| 3 | **It does not go in.** Push and turning force are textbook values | test 2 of the study: printed screw, lever, water bottles |
| 4 | **The line.** It rubs over a ring, a slot and two pulleys and gets 15 turns of twist | 10 kg bucket on the line, over a steel ring, 200 times up and down. Look for fluff |
| 5 | **The last 40 cm.** Can a person or a camera steer to 3 cm? Do the wheels still work? | stick in the lawn, back up to it 20 times by remote control, measure the miss |

Of these five the test for doubt 1 comes first. (For the project as a whole the order stands in NEXT_VERSION.md, section 7.) If it fails, this design needs another motor or a person with a hand key.

## 6. Tried and thrown away

- **A twist lock between motor and screw.** It opens when you turn left, and left is also the way out of the ground.
- **A third motor for the carriage.** Pushes and lifts better, but about 250 g more. It is plan B for doubt 1.
- **Line tied beside the screw.** It winds round it, and the drive comes home 2 to 3 cm off.
- **Line at the top of the neck.** Easy to catch, but it holds about 30 % less.
- **Upright screw.** Simpler, but weaker.
- **A cylinder as head, a tight fork, three pins that fit only one way.** With these the first drawing jammed in the code as soon as the screw leaned 10 degrees.
- **A folding mast.** One more motor. The mast now stands 60 cm high all the time. That is ugly under branches.

**Files** in `concept/`: `parts/` (drawings, sums, checks, pictures as Python), `stl/`, `img/`, `set_v0.glb`, `collisions.txt`, `return.txt`. Start with `parts/build.py`. Motor values: [37 mm gear motor](https://www.pololu.com/product/1107/specs), [servo](https://components101.com/motors/mg90s-metal-gear-servo-motor).
