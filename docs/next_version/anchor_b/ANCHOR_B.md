# The next dart with screws: a fork that sticks in, turns and hammers

23 December 2026, team B. **Nothing here was built, thrown or pulled.** Every number is calculated unless it says measured (by whom) or guessed.

## 1. The answer first

- **The dart loses its arms, its leg, two motors and its camera.** What is left is a stiff fork: two long screws side by side, turning against each other, with a small body on top. **133 g instead of 253 g** (goal was 130).
- **It holds more, if it gets all the way in:** about 56 N in settled loam (today 38), 28 N in a dug bed (17), 27 N in damp sand (14), 17 N in dry sand (6). That is 1.5 to 3 times today, at half the weight.
- **Getting in is the problem, not holding.** A light dart cannot push. The throw drives the points about 30 mm into settled loam, but the threads pull themselves in only from about 85 mm on (60 to 150). A small hammer must close this gap. If the soil is twice as hard as I guess, the fork goes fully in only 5 times in 100 in settled loam.
- **Newer than this page:** measured garden soil is harder than I guessed here, so fewer forks get in: about 5 to 52 % in settled loam, and the holds above change: **dry sand 6 N instead of 17**, dug bed 5 to 50, settled loam 21 to 68. "Today 38" in loam is only true if the drills get in, and that is open. The newer table: `../soil_hardness/HARDNESS.md`, a careful low case.
- **In dry sand a plough is still far better:** 75 N, measured by a university team in 2025.
- **My advice: do not build it yet.** Do the one hour test in section 6 first. It can kill the idea for the price of two printed screws.

<img src="img/1_fork_dart.png" width="760" alt="The fork dart from above with its parts named">

## 2. What limits the dart today

The two drills reach only 46 mm down (round 11: 50 mm). The line pulls above the ground, the soil holds below it, so the dart tips up and the drills lever out a flat wedge of soil. What counts, in this order:

1. **Depth.** One 16 mm screw in settled loam: 60 mm long about 16 N, 130 mm long about 43 N, 170 mm long about 61 N.
2. **Lean.** A thrown dart leans back toward the rover. That is the bad side: about 48 N instead of 61 N at 22 degrees. A steep throw helps.
3. **Width.** A wider thread holds a little more, but the turning force grows with the square of the width.

## 3. The ideas, side by side

Holding force of **one** anchor in N, middle soil, way A / way B (see section 7). Dry sand is the firm kind, in the fork row the mean of loose and firm.

| Idea | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn | Verdict |
|---|---|---|---|---|---|---|
| Short screw, 61 mm, like one of today's | 2 / 2 | 8 / 3 | 9 / 4 | 25 / 10 | 59 / 21 | too shallow |
| One long screw, 170 mm, upright | 16 / 13 | 36 / 19 | 37 / 18 | 94 / 40 | 215 / 82 | good hold, but **the body spins, not the screw** |
| The same, leaning to the rover | 11 / 13 | 21 / 18 | 23 / 17 | 57 / 40 | 125 / 83 | what a thrown one really does |
| The same, leaning away | 20 / 14 | 49 / 20 | 49 / 19 | 137 / 43 | 319 / 90 | best hold, needs swinging arms again: heavy |
| Thin rod with a 35 mm plate low down | 9 / 6 | 16 / 9 | 17 / 10 | 41 / 23 | 87 / 48 | made for pulling up, not sideways |
| **Fork: two screws turning against each other** | **18 / 17** | **34 / 25** | **34 / 23** | **78 / 47** | 87 / 52, half way in | **the winner** |

The fork row is the pair with 95 mm of thread each, at the depth the motor could reach. Going in is a separate question (section 4).

- **Line tied lower on the screw.** A 130 mm screw in loam gains little: 43 N at the top, 51 N at half depth. The two ways disagree: one says much better, the other says worse, because the line then cuts up through the soil and pulls the screw out. Ship anchors gain more from this. Not worth a moving ring in the soil.
- **A cable that goes down with the drill** has the same problem, and it winds itself round the turning thread.
- **The pull turns the screws deeper** (line wound on the screw heads). In loam each line needs about 20 N. The fork has that only when it is already deep, and it still needs a push. Out.
- **Counter rotation** costs one motor and is worth it. The screw needs up to 0.2 N m, but a 1.3 N body can resist only about a tenth of that.
- **Hammering while turning** is the only thing I found that closes the gap at the start.

## 4. How it goes in

<img src="img/2_how_it_goes_in.png" width="780" alt="Three steps: landing, turning and hammering, pulling">

**Landing.** Thrown at 60 degrees with 8 m/s it flies 5.3 m, 2.7 m high, and arrives 67 to 76 degrees steep, point first (own flight sum with the tail ring). So it does not have to stand up. If the ground is too hard, it falls over. Then the winch brings it home and you throw again. There is no second trick.

**The hammer needs no extra mass.** Motors, battery and boards (59 g) sit in a body that slides 8 mm on the rods. Ramps on the screws lift it against two springs, then it drops, 3 times a turn, 0.04 J each. About half of that reaches the rods. The blow lands on two posts, not on the ramps.

| | Lands how deep | Motor needs, two ways (N m) | Fully in without hammer | with hammer | **Hold with hammer: best (range)** |
|---|---|---|---|---|---|
| Dry sand | 131 mm | 0.02 / 0.06 | 67 % | 97 % | **17 N** (13 to 25) |
| Damp sand | 56 mm | 0.06 / 0.12 | 7 % | 72 % | **27 N** (4 to 45) |
| Dug bed | 66 mm | 0.07 / 0.09 | 52 % | 100 % | **28 N** (18 to 51) |
| Settled loam | 32 mm | 0.16 / 0.21 | 0 % | 70 % | **56 N** (34 to 106) |
| Firm lawn | 23 mm | 0.33 / 0.47, too much | 0 % | 0 %, stops at about 59 mm | **48 N** (26 to 80) |

Percent = share of 60 random soils that reach the depth the motor allows. **The soil hardness behind this is guessed.** With twice the hardness the hammer column becomes 33, 3, 57, 5 and 0 %.

<img src="img/3_hold.png" width="640" alt="Holding force of the fork with and without hammer against today's dart">

**Motor (to buy):** two small gear motors, 380:1, about 10 g each. The [maker's table](https://www.pololu.com/product/994) gives 0.54 N m at stall with 6 V and at most 0.25 N m for the gears. On one 3.7 V cell I work out 0.33 N m at stall. The program stops at 0.18 N m. Today's drill motors stall at 0.13 to 0.18 N m, too weak for loam.

**Coming out:** turn backwards, the winch keeps the line just tight. The hammer's fingers must then flex past the steep side of the ramps. **I have not designed that.**

## 5. Weight, strength, launcher

| Part | g | | Part | g | |
|---|---|---|---|---|---|
| Two steel rods, 4 mm | 42.4 | C | Battery, one 300 mAh cell | 9 | G |
| Two printed threads | 10.6 | C | Computer, motor board, tilt chip, aerial | 7.5 | G |
| Two gears with ramps | 7.4 | C | Wires, solder, switch | 4 | G |
| Two couplers | 2.8 | C | Springs, collars, pins, knot, glue | 5 | G |
| Cross plate with posts | 4.8 | C | Screws | 1.2 | G |
| Body and tail ring | 18 | C | **Sum** | **132.5** | |
| Two motors | 20 | shop | | | |

C = from the drawing, G = guessed. Saved against today: two motors, two big cells, frame, arms, leg, camera and its radio.

- **Strength at 80 N pull (40 N a rod):** 270 MPa in the steel rod. Buy hard drill rod or spring wire (above about 500 MPa, from memory), not soft rod. Gear teeth 15 MPa, printed thread under 1 MPa. The pull goes into the cross plate and never into a motor.
- **Collisions:** all 15 bodies tested against each other in 20 positions of a hammer stroke: none touch.
- **Not drawn:** springs, collars, wires, the split of the body for assembly, the tail hook that lets the line go.

**Launcher.** 4.2 J in the dart, about 7.9 J in the springs (today 14.8): two of today's springs. With a small winch motor (105 g), drum and line (130), electronics (110), rails (92), sled (45), springs (95), ends and trigger (130) and tilt hinge (120) it weighs **about 0.83 kg, or 0.99 kg with a 20 % reserve. With the dart 1.0 to 1.1 kg.** Mostly guessed. The 2025 plough set weighs 0.79 kg. On a 30 degree slope with freely rolling wheels 56 N moves about 8 kg, launcher included. The barrel must be new: the tail ring is 88 mm wide.

## 6. The one hour test

**You need:** `stl/test_screw_right.stl` and `test_screw_left.stl` (PLA, solid, standing), a luggage scale, a 60 g weight, a ruler. Write your guess down first.

1. **Does it feed?** Push one screw 30 mm into settled soil. Let go, so that only about 65 g rests on it. Turn it 10 turns by hand without pushing. Then again from 60, 90 and 120 mm. I predict: no at 30, yes from somewhere near 90.
2. **Does tapping help?** Same at 30 mm, but drop the 60 g weight on it from 7 cm, three times a turn. I predict: in after 25 to 60 taps.
3. **Does it hold?** Both screws fully in, 30 mm apart, leaning 20 degrees toward you. Tie the line round both at the ground and pull level. **Stop at 1.5 kg, plastic breaks at about 2** (corrected before any pull, it was 4 kg). Only with a 4 mm steel rod inside each screw: 4 kg. Use the redrawn screws and page 4 of [the garden test](../anchor_tests/GARDEN_PULL_TEST.md).

The test screw has a thicker core than the real one (8 mm, not 6), so it feeds worse. A yes counts. After a no, repeat with `thread_right.stl` on a 4 mm steel rod.

**The idea is dead if** the thin screw still does not feed from 120 mm in garden soil, **or** 100 taps do not bring it from 30 to 90 mm, **or** the pair holds under 25 N fully in, in settled soil.

## 7. Against my own winner: why it will most likely fail

1. **It does not get in.** Stones, roots, a dry crust, or simply harder soil than I guessed. A Mars probe's hammering mole is known for the same trouble: too little grip against its own recoil (from memory). My sum stops for this reason in 28 of 100 damp sands.
2. **It falls over before it holds.** In settled loam it stands only 1.6 times as firmly as it must, in the worst tenth 1.1 times. **More than about 0.6 N on the line throws it over.** Wind, a bumpy landing or a dragging line can be enough.
3. **It is a thrown spike.** The US [ban on lawn darts](https://www.govinfo.gov/content/pkg/CFR-2022-title16-vol2/pdf/CFR-2022-title16-vol2-part1306.pdf) (they can go through a child's skull) describes a metal shaft about 6 mm thick in front, about 30 cm long, 113 to 227 g, made to land point first. The fork is 27 cm, 133 g, two 4 mm points: nearly the same thing. An adult must ask the authority before any throw. They may say no, and then the idea is over. This is no legal advice.

**Three rules for this fork** (reasons in `docs/safety/THROWN_POINTS.md`):

- **No bare points in flight, except in a throw that tests digging.** All other throws wear a soft cap of at least 40 mm. The fork cannot hide its points, that is its weak side. A cap does not make it safe for people: only an empty zone does.
- **The least energy that does the job: start with one spring.** That gives about 2.9 J, 6.6 m/s and 3.8 m, and the points land 27 mm deep in settled loam instead of 32. The loss is small.
- **Point first or not at all:** 10 of 10 good throws with a capped or blunt dummy of the same weight, before the first bare point.

Also open: the ramps and sliding couplers in dirt, and whether the turning screw loosens the soil more than I assumed.

**How sure are the numbers?** Way A is the project's soil wedge with a balance of forces. Way B is my own program: the screw turns about a point, with the pressure rule of Broms. They differ by up to 1.7 times for the fork, and the best estimate lies between them. My check of way B against Broms' own sand formula gives 5.1 N against 6.5 N, so it is a little careful. In [model tests by others](https://www.osti.gov/biblio/404477) a rod with plates held more sideways than a plain rod, but I count the thread as a full 16 mm wide post, which may be too kind. That turning lowers the push is measured in sand, but [the gain varies a lot](https://arxiv.org/html/2503.07886v2). For loam I guessed 20 to 60 % less.

**Files.** `sums/`: `hold.py` (ideas), `size.py` (sweep), `start.py` (going in), `fork.py` (final numbers), `flight.py`, `cad.py` (drawing, weight, collisions), `extra.py` (strength, standing, launcher), `pictures.py`. Each runs in under a minute with numpy, scipy, trimesh, manifold3d, shapely, matplotlib; the `.txt` files are the last output. `stl/`: all printed parts, two test screws, and `whole_dart.stl` only to look at.
