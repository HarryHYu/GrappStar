# What gets a small stuck robot out of sand?

<!-- DECIDE (any): the line under the title says nothing was tried. What was tried, on which day, in how many gardens and sandboxes? -->
*A project about an anchor that a robot can throw, and about finding out where our own sums were wrong. December 2026. Two darts were printed in plastic, the parts of one were tried for fit, the other was not put together, neither has flown or drilled. Nothing has been tried in soil or sand yet. The pictures are made by a computer. An AI tool (Claude) made most drawings, the sums and this text. No expert has checked them.*

> **What changed on 29 December 2026.** A newer sum (the study where_it_helps) for rovers of 5 to 10 kg in dry sand says that a light anchor, which is not built, could get about 14 to 17 more of 100 out, after stopping early and backing out, and only with the wheels turning slowly. For the machines that are drawn the answer stays no. The drill numbers now say what they rest on: how hard the first 5 cm are. All calculated from guesses, nothing tested.

Sand is a trap for wheels. A car driver who is stuck gets out, hammers something into the ground, hooks a rope to it and winds the car free. A robot often has nobody there to do that. In 2009 the Mars robot Spirit broke into soft sand and never left it. Its twin Opportunity needed more than five weeks to climb out of one small dune.

<!-- DECIDE (any): is today's answer still "probably not"? Which of your numbers speaks for it, which against it? -->
So here is the question: **can a small robot carry its own anchor, throw it, and pull itself out?** Our answer today: **by our own sums, probably not.** Good wheels, stopping early and a person with a rope come first, and for a small rover the best machine may be none. We have not tested this yet. Here is how a project about an anchor came to argue against its own idea.

## What we drew

![The launcher on a robot, a moment after a calculated shot. The dart is the small thing up and to the right, on its thin line. A computer picture, not a photo: nothing has been fired.](pic_shot.jpg "full")

The anchor looks like a small torpedo, 16 centimetres long, about as long as a pencil. We call it the dart. Springs are to throw it, with a thin line running out behind it. It should land, push itself upright with a leg, and swing down two arms. On each arm sits a drill. The drills should turn into the ground, the line go tight, and a motor wind the robot toward the dart. Then the drills should turn backward, and the line bring the dart home.

![The dart, folded as it flies. The ribbed screws along its sides are the drills. A computer picture.](pic_dart.jpg "right")

All of it is made to come out of a hobby 3D printer. A first plastic dart was really printed, and its parts were tried for fit. It showed nine faults that no computer had seen: a motor sat loose, small tabs broke off, there was no room for the wires. The next version is printed too and not put together. Neither has flown or drilled. The launcher is only a drawing.

Is it a good idea? On paper it looked like one. Then we began to check, and our own sums took it apart, piece by piece.

@@STUDENT Why did I want to build this? What was my first idea, and what did I build with my own hands? (5 to 8 sentences)

## Three times we were wrong

*Forces here are in newtons (N). Ten newtons is about the weight of a litre of water in your hand.*

**1. The number that came out was the number we had put in.** For weeks a computer model said that the dart holds 49 N in garden soil. That sounded good, and it stood in many of our texts. Then somebody asked where the 49 came from. We opened the model and searched. There it was: a line that said that each drill can hold 25 N. Two drills make 50 N, a little less because the body drags on the ground. The model had not found out anything. It had only given back what was typed into it. Worked out again from the soil itself, it should be about 38 N in settled garden soil, and only about 6 N in dry sand (ranges: 20 to 60, and 3 to 14). 6 N is the weight of three big apples, for an anchor that was meant for sand. But that is with the drills all the way in. In garden soil, at the depth they reach by themselves, it is only 2 or 10 N.

**2. Our rule broke the maker's limit.** The maker of our springs gives two limits: pull no further than 302 millimetres, and no harder than 38.4 N. Our own rule for the spring gave 44.8 N at 302 millimetres. So our rule was wrong. We had never put the one number into the other. With the right rule the three springs should store 14.8 joules, not 18.1, and the dart should fly 4.8 metres, not 5.8. One line of school maths took a metre away from us.

**3. It always stood up, because the ground was always flat.** All of this happened only inside a computer. There the dart got up after 170 of 170 landings. Then a second model gave it slopes, bumps and furrows. On slopes like a steep garden path it got up only after 414 of 880 landings. The reason was almost funny. The dart lay perfectly well on the slope, but its program thought: "I am crooked", pushed on, and threw itself over again. The program was changed. Now it is 639 or 640 of 640 on slopes of the same steepness: one landing hangs on the last digits. But on rough, bumpy ground one of four landings still fails.

Who found the mistakes? Mostly further runs of the same AI tool that had made the drawings and the sums, told to attack them. That works surprisingly well. It is still not the same as a stranger who checks you, and it is not the same as a garden.

@@STUDENT Which of these mistakes surprised me most, and what do I do differently now? Where did I not believe the AI tool, and who was right? (5 to 8 sentences)

## Who gets stuck at all?

We read 25 public reports. Only 3 of those robots were in loose soil. Most hung on pipes, rails and rubble, sat in mud, or were on snow or under water. Our anchor would have helped none of the 25, in our own judgement. Even the three in loose soil were too heavy for it: 40 kilograms and more.

## What others measured, and what we guess

Only the black marks are measured, by other people. The white ones are our guesses.

<!-- DECIDE (cart): the chart shows guesses. Where do your cart numbers lie against them, and will you add them as marks of their own? -->
![Needed: our test cart of 5 kilograms, sunk to its axles in level dry sand. Black marks: measured by others. White marks: our own guesses and sums, never tested. The bars show how far each number may be off. The light scoop here is not the heavier one of the table below.](fig_short.png "full")

- The idea is old: a [German patent of 1986](https://patents.google.com/patent/DE3617566A1/en) already has a thrown anchor that legs stand up, a screw driven in and a winch [R31].
- In 2025 a university team working with NASA built a robot that throws a small plough [R1]. Dragged, not thrown, it held **75 N** on average (58 to 90) in dry sand. Our sums give our dart less.
- A plain tent stake of 14 grams (shop value), upright, took a sideways (lever) load of **108 N** in sandy soil and 243 N in loam, but only 37 and 54 N along its own axis (one article, means of 6 pulls, depth not stated [R28]). By our sums nothing we have drawn holds as much as the sideways load. But a person must push it in.
- We put our guesses for sticks and screws beside 96 pulls that others measured. In dry sand and settled soil ours lie inside theirs; in lawn and damp sand they do not. Why: how well does soil stick to itself?
- Others measured that a wheel which is locked and dragged through dry sand needs 0.84 to 0.97 of its weight as pull [R26] (a second reading of ours: 0.78 to 1.07, not checked). Two others: 0.5 to 0.8 [R29, R30]. Sunk in, we guess as much or more.

<!-- DECIDE (cart): you have now measured turned wheels on a dug-in cart, with a helper and not a motor. What does "May" become? -->
The last number changed our view. By our sums a robot whose wheels are locked is very hard to free with anything we have drawn. If the wheels roll freely, it may need about two thirds as much, and if something turns them slowly while the rope pulls, less than half. **May**, because we found nobody who measured it on a robot that is dug in.

## So what gets it out?

By everything we know today, in this order:

<!-- DECIDE (scoop): your scoop was laid down and pulled by hand. What did it hold, and what does that not tell? -->
1. **Good wheels.** By our sums a robot of 3 kilograms on ribbed wheels, 15 centimetres high and 5 wide, needs help in at most about 1 of 100 crossings of dry sand. On narrow, smooth wheels it needs help in about half of them. Ribs do much of it, but it takes many: tests by others show that 6 bring little and 24 a lot.
2. **Stop early.** By our sums it can be too late after a tenth of a turn of its wheels, or after a few. We tried our camera warning on other people's films: it came in time in 1 of 8 cases at best.
3. **A person,** wherever a person can walk. 
4. **Slowly turning wheels and a light pull together.** The pull: a scoop, a small shovel that should dig in. Laid straight by hand, by our sums it then digs in and holds in 10 to 100 of 100 sands; we plan with 85 (71 to 100 with 120 g of coins taped on the blade and a hand on it until the cord is tight). Thrown, by our sums, it holds only about 1 time in 7. When it digs in, it should hold about 30 N. Nobody has tested that yet.
5. **A small screw, set before the crossing.** The robot sets it in firm ground, drives on, and should wind itself back if stuck. By our sums a robot of 3 kilograms gets it only 2 to 4 centimetres deep.
6. **Not our present machine.** As drawn it would weigh about 6 kilograms empty, 6.6 with battery and dart, and its line would pull so high up that a small robot would tip over.

**So the likeliest answer is: build none of them.** We put all our guesses for a robot of 3 kilograms into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is the scoop, in 10 the screw (a "place" is one draw of all our guesses; "worth building": it would pass our test marks). Both must be set before it gets stuck. These are guesses: if the scoop holds 30 percent less, only 17 of its 32 are left. By the lower of our two sums for soil the screw has 0. For heavier robots it looks worse.

**Do it again yourself:** sh scripts/run_all_checks.sh in the project folder runs the sums again. It cannot show they are true.

## What will be measured in January

<!-- DECIDE (any): which boxes are filled, which stay empty and why (rain, too few rounds, no answer yet)? -->
No more drawing until these boxes are full. Our guess stands beside each box, with its range, written down and dated before the test. Pulls are read in kilograms on a luggage scale: 1 kilogram is about 10 N. If turned wheels still need half the weight of the cart, we will say that no light anchor of ours saves a small robot from that sand. If the heavier scoop holds less than 4.3 kilograms, scoops are out. If the screw does not hold 2.5 kilograms where it stops, the screw is out. All of these would be results.

![The cart for the sand, a computer picture. Its wheels can be locked with pins.](pic_cart.jpg "right")

| Test | Our guess | Measured | Date |
|---|---|---|---|
| **One drill of the dart, turned into the garden by hand,** pushed with 150 grams. Does it pull itself in? | 0 to 3 of 3 tries | ____ of ____ | |
| **The small screw, turned in by hand,** pushed like a 3 kilogram robot can, 0.9 kilograms. What does it hold then? How deep? | 2 to 4 cm | ____ cm ____ kg | |
| **A printed stick, 2.5 cm thick, 8 cm deep in garden soil.** Pull it out sideways, middle of 12 tries | 6.1 kilograms | ____ kg | |
| **A cart of 5 kilograms, sunk in dry sand.** Pull with locked wheels | 4.3 kilograms (42 N) | ____ kg | |
| The same cart, wheels free | 2.8 kilograms | ____ kg | |
| The same cart, a helper turns the wheels | 1.7 kilograms | ____ kg | |
| **A heavier scoop, 140 grams, laid out by hand** in the same sand | 5.5 kilograms | ____ kg | |

Our ranges, in kilograms: stick 1.5 to 11; cart locked 2.5 to 11.5, free 1.3 to 5.5, turned 0.7 to 4.2; scoop 3 to 7. Screw: by our sums 1 in 10 holds 2.5 kg.

<!-- DECIDE (any): what is the one thing now? Say it only as far as your numbers carry it. -->
**If you remember one thing:** we wanted to build an anchor that frees a robot. Our own sums now say: good wheels first, stop early, and most likely no anchor.

@@STUDENT What did the tests show, and what will I do next? (after January; with photos)

*A student set the goals, decided, printed and built. An AI tool (Claude) made most drawings, sums and this text; the student must check it. Sources (R1 to R31) and nine more mistakes: long report.*
