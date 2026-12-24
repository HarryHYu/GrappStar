# The test sled: try the whole idea without a rover

The rover is not ready. A plain board with the launcher on it can do its job in January. You need a board, a skateboard or wagon, water bottles or bricks, a broom stick, cord, a luggage scale and a phone. **Every number here is calculated or guessed, nothing was tested.** Write your own number over ours. 10 N is about 1 kg on the scale.

**Know this first**

- **The empty sled weighs about 8.7 kg:** launcher with battery 6.4, board 2.2, clamp and cord 0.2. So 10 and 15 kg can be tried. A stuck vehicle of 5 kg cannot, because the launcher alone is heavier. The 5 kg are a box that the winch pulls (step 4).
- **What counts is not the weight but the pull it needs.** 10 kg on a board on grass need about 52 N (36 to 74). The dart holds about 38 N in settled moist soil. So the plain board will most likely NOT come free. On wheels the same 10 kg need about 15 N (8 to 26).
- **Without springs, or with one, the program stops the winch early:** at about 14 N with the dart 2 m away, 16 N at 3 m, 18 N at 4.5 m. So the whole test (step 6) has to be on wheels.

**Rules for every step.** Battery plug out before a hand goes near the machine. Glasses on. When the machine pulls or shoots, everybody stands behind it, and 3 m to the side of the rope: if the dart lets go, it flies back along the rope. On a slope nobody stands below. An adult is there from step 4 on. No spring before step 7.

## Step 1. Put the launcher on the board

![The clamp](img/1_clamp.png)

- Print `sled_clamp_PLA.3mf`: PLA, layers 0.28 mm, 4 walls, 10 % filling, no supports. 2 h 50 min, 114 g. It is 3 bars and 6 wedges.
- Board: 25 to 30 cm wide, about 80 cm long, 18 mm thick. No holes needed. The launcher sits 11 cm from the rear end.
- Lay the 3 bars under the deck and turn 7 of the small screws in from above. No brass inserts. Hand tight.
- Strong cord along both sides of each bar, round the board, knot. The 1 mm rope: 4 turns. Push a wedge between cord and board edge on each side, then tape it.
- Two more cords lengthwise, through the holes in the front and rear bar and round both ends of the board.
- **No springs on?** Tie strong cord from the front pins to the pins on the fork, tight, where the springs would sit. Else the rope pushes the sliding part back. **Take this cord off before anybody draws the launcher.**
- **Test:** lift the launcher at its deck. The board must come up with it. Then pull at the deck with 4 kg on the scale: nothing may move.

Calculated for a rope pull of 80 N: hardest screw 62 N (a screw holds about 300), hardest cord end 67 N. Good for one spring. **For two or three springs use the 11 wood screws of the launcher sheet instead.** Do that too if your board is wider than 32 cm.

## Step 2. How hard is it to move? (by hand, no battery)

![Pulling by hand](img/2_needs.png)

Hook the scale to the board, level. Pull slowly and read it **while the board slides**. 3 times empty, 3 times with 10 kg, 3 times with 15 kg. Weigh board and bottles first. Then the same on the skateboard or wagon. The front edge digs in? Tape a strip of a plastic bottle round it.

Sum: pull = weight in kg x 9.81 x friction. On a slope add weight x 9.81 x sine of the angle (the phone shows the angle, the program does this sum). The table has the rope's slant in it too.

| Pull needed (N), middle and range | 10 kg | 15 kg |
|---|---|---|
| board, short grass, level (friction 0.5, guessed 0.35 to 0.7) | 52 (36 to 74) | 78 (54 to 112) |
| board, dry sand, level (0.55, guessed 0.4 to 0.7) | 58 (41 to 74) | 86 (62 to 112) |
| wheels, short grass, level (0.15, guessed 0.08 to 0.25) | 15 (8 to 26) | 23 (12 to 38) |
| wheels, short grass, 5 degrees up | 24 (17 to 34) | 36 (25 to 52) |
| wheels, short grass, 10 degrees up | 32 (25 to 43) | 49 (38 to 64) |

**What it means:** your number replaces the table. For step 6 the sled may need **12 N (1.2 kg) at most**. It needs more? Take weight off, use bigger wheels, or shorter and firmer grass.

## Step 3. Does it tip onto its nose? (by hand, no battery)

![Tipping](img/3_tips.png)

On a hard floor. Board on two broom sticks, 30 cm apart, one 3 cm ahead of the deck, one 3 cm behind it. Tape them to the board. A brick in front of each end of the front stick. No weight on the board. The drum must hold the rope: with the motor fitted, wind in a little, then plug out. Without the motor, turn the crank until the drum takes the rope, then tie the crank to the deck.

Hook the scale into the rope, 3 m or more ahead, near the ground. Pull slowly until the rear stick gets loose. 3 times. The front end of the board touches the floor after about 3 degrees, so nothing falls.

**Sum:** 8.7 kg x 9.81 x 10 cm (balance point to front stick) shared by about 48 cm (height of the rope) = **18 N, 1.8 kg**. With 2 kg tied over the rear stick: 30 N.

**What it means:** 1.5 to 2.2 kg: our tipping sum is right, and the same sum can be trusted for the rover. Lower: the launcher sits too far forward. The highest pull allowed later is **two thirds of the lowest number**. The board flat on the ground only tips at about 108 N. On wheels do this test again: about 31 N if the balance point is in the middle between the wheels.

## Step 4. How hard and how fast is the winch? (hand crank first, then motor)

![The winch](img/4_winch.png)

Hammer two pegs in front of the board so that it cannot move. Rope to the scale, scale to a box 4 m away. Two marks of tape on the rope, 1 m apart. Film scale and marks.

1. **By hand crank, no battery.** Box that needs 0.5, 1, 1.5 kg. Never over 2 kg. Never let go of the crank: it spins back.
2. **Motor, crank off.** Tell the program that 0 springs are fitted. First teach it the pull (test sheet T6, part C, only up to 15 N; the cords at the pins stand in for the springs). Then a box that needs about 0.5, 1 and 1.5 kg, 3 times each. The 5 kg box: about 26 N on grass by our guess, so put it on wheels (about 8 N) or on something slippery.

**What it means:** 14 to 22 seconds for 1 metre: as calculated. More than 30 seconds, or it stops before 1.5 kg: weak battery or something rubs. The scale shows twice what the screen says: stop, teach it again.

## Step 5. How hard before the anchor slips? (motor, no springs)

![The anchor](img/5_anchor.png)

Sled with weight to 15 kg or more, against the two pegs. Put the dart on the ground **by hand**, 3 to 4 m ahead, tail to the launcher. Let it stand up and drill in. **Both arms fully down on their stops? If not: no pull.** Our two calculations do not agree whether today's drills get into settled soil at all. If they do not, take damp sand or a freshly dug bed. Lay a ruler beside it and film it. Let the winch pull 5, 10, then 15 N, and wait 10 seconds each time.

It still holds? Then plug out, hook the scale into the rope near the launcher (the rope behind it hangs loose) and go on **by hand with the scale**, as in test sheet T2, up to 4 kg. 5 tries, each in fresh ground.

| Ground | best guess | range |
|---|---|---|
| settled moist soil | 38 N | 20 to 60 |
| dug bed | 17 N | 10 to 28 |
| damp sand | 14 N | 8 to 25 |
| dry sand | 6 N | 3 to 14 |

**What it means:** it slips when it has moved 5 cm. The **worst** of the 5 tries counts, not the best. Under 20 N in settled soil: our sums are wrong. That is a result too, write it down.

## Step 6. All together: does it come free? (motor, no springs)

![All together](img/6_whole.png)

Tie the whole board on a skateboard or wagon. The balance point belongs in the middle between the wheels. Pull it by hand first (step 2, on this ground): 12 N at most, and less than two thirds of the tipping pull, and less than 80 % of the worst anchor try. Dart 3 to 4 m ahead, by hand. Tape on the ground at a wheel. Let the winch pull until it has moved 1 metre, or for 1 minute. 5 times with 10 kg. 5 times with 15 kg only if it still needs 12 N or less (by our guess it will need 23).

**Slope:** only after 5 good runs on the level, 10 kg, 1 to 3 degrees. Each degree adds about 1.7 N, and 12 N stays the limit. A loose second cord from the board to a tree or peg above it catches the sled if the dart lets go.

| What you see | What it means |
|---|---|
| it rolls 1 m, the dart stays | it works, for this pull and this ground |
| the dart comes along | anchor too weak: less weight, or better ground |
| rear wheels lift | stop at once. Weight to the rear, back to step 3 |
| nothing moves, winch stops | it needs more than the program allows. No fault |

A sled that is really stuck (plain board on grass, 52 N) is more than this machine can do in January. Say so in every report.

## Step 7. One spring, the whole chain

![One spring](img/7_spring.png)

**Only when the police registry has answered in writing and allows it, with an adult and the test day card (with the motor).** Board flat on the ground, not on wheels. The cord at the pins is off. The launcher has passed its own tests on the launcher sheet, with the strong black parts in. The program knows: 1 spring. Free zone 20 x 10 m (15 m only in front of a solid end, see the test day card). **Everybody behind the machine.**

1. Five shots with the dummy. Calculated: about 1.6 m far, the board hops less than 1 mm.
2. **After each shot nobody goes near yet.** STOP, yellow plug out with the string, look from 3 m behind. Sled at the front: go, and look at bars, cords and wedges. **Not at the front: it is still loaded.** No button, no hand. Emergency card, box 4: the adult, finger on the line, then the red bar.
3. Five shots with the dart on soft ground. Does it land, stand up, drill in?
4. Then a pull of at most 10 N. The dart is only about 1.6 m away, so the program allows about 12 N. This shows the chain works, not how strong it is.

**Stop** if the board hops over 5 mm, a wedge falls out, or a bar shows a white line or crack.

## The order, from harmless to full

| Step | Springs | Battery | Hardest pull | Go on when |
|---|---|---|---|---|
| 1 clamp | none | out | 4 kg | nothing moves |
| 2 by hand | none | out | what it needs | 3 numbers close together |
| 3 tipping | none | out | about 2 kg | lowest number written down |
| 4a crank | none | out | 2 kg | 3 clean pulls |
| 4b motor | none | in | 1.5 kg | the scale agrees with the screen |
| 5 anchor | none | in, then out | 1.5 kg motor, 4 kg by hand | 5 tries |
| 6 together | none | in | 1.5 kg | 5 runs on the level |
| 7 one spring, **start only with the police letter** | one | in | 1 kg | 5 clean shots |

## Measuring and the form

- **Scale:** check it with a full 1 litre bottle (1 kg and the bottle). Film its number, do not trust your memory. Read the highest number for the anchor, the steady one for a sliding board.
- **Phone:** on a stool, from the side, ruler or tape marks in the picture. Time between two marks: play the film slowly and read the clock of the film.
- **Form:** print `FORM.pdf`, 3 pages for one day: steps 2, then 3 and 4, then 5 and 6. Every try gets a line, also the bad ones. A line you leave out needs a reason.
- **Computer:** type the lines into a copy of `template.csv`, then `python3 testkit/sled/sled.py my_day.csv`. You get one picture and one sentence that says if the sled should come free, and what gives way first.

**What we do not know:** all frictions here are guesses. The launcher's motor, its weight and the holding of the dart were never measured. The strength of the screws in the bars is an estimate, that is why step 1 has a pull test.
