# Attack on the rules of the rescue chain
29 December 2026. MEASURED by others, RATING of a maker, CALC = calculated earlier in this repository, MINE = my judgement. To see what matters I wrote a quick copy of RULES.md (120,000 rovers, one change at a time, `atk/mc2.py`, `atk/m3.py` beside this file). It is **not** your program: trust directions and differences, not single points. Numbers = freed of 100, all ways together.

## The three rules that change the ranking most

| | today | light | arm |
|---|---|---|---|
| Rules as written (with trap 1 below repaired) | 56 | 67 | **71** |
| **1. All slopes go uphill.** Half of them downhill instead | 41 | **63** | 62 |
| **2. Anchor behind is there in 0.9.** 0.5 instead | 56 | **67** | 64 |
| 0.35 instead | 56 | **67** | 61 |
| **3. Blade and tries of the thrown one.** Hold 30 N, sits 0.70, 2.4 m | 56 | 64 | **71** |
| one try only | 56 | 64 | **71** |
| My main changes together (not the alarm depth u), downhill half, anchor behind there in 0.9 / 0.5 / 0.35 | 37 | 49 | **54** / 46 / 43 |
- **1 and 2 lean to the arm, 3 leans to the light launcher.** So today's rules do not lean one way only. The order arm / light turns over on two numbers that nobody knows. **Do not name a winner between them; say "depends on whether the anchor was set".**
- Holds in both input sets: today's machine is last. **"Alarm and backing out give more than any anchor" holds only in set 1** (my copy: +29 alone for 0 g; best anchor alone +24). In your set 2 they give 16, the anchor of the light one 20, of the arm 29. The alarm still comes first per hour and per gram.
## Two traps in the sum itself
1. **A need of 0 N counts as a rescue.** With the alarm the rover stands higher, so x cos b + sin b can fall below 0. `chain.py` already asks for hold > 0, RULES.md does not say so: write it there. Still open: the dart's few N then "free" rovers. Take N at least 0.1 W (MINE). It takes about 1 of 100 from today, but about 10 if half the slopes go downhill.
2. **Weight nearly does nothing in this chain:** 5 kg more on the light set or the arm costs only 1 to 2 of 100, because weight also helps against tipping. A real heavier rover sinks deeper and gets stuck more often; that is not in it. So never write "weight does not matter". **Give the carrying limit of a third as a column of the result,** not a note: 1.67 kg at 5 kg rover. Today breaks it for every rover here (6.26 kg), an arm of 1.5 to 1.9 kg partly at 5 kg.
## RULES2.md, a short look
Set 2 is **fair as a second opinion, and it is honest about being simulated.** Set 1 may well be too kind. Four points, all MINE:
- **The hard test behind knows too much: leans to the arm.** It is made **before** the crossing. Then nobody knows N of a later hole, and the wheels are not dug in, so blocked wheels hold only S at d = 0.3, not S(d). Behind: one fixed load for each rover weight, at most S(0.3) x W and the winch. In front the test after getting stuck is fair, but N must be guessed there too: add an error of about x 0.7 to 1.4.
- **"33 to 2 failed pulls" must not be quoted for this chain.** Your own anchors do not creep; here the hard test changes light 67 -> 67 and arm 68 -> 71, no more.
- **T = F - X was read from a rover pulled by a rope.** Using it for backing out alone is a guess that decides a lot (backs out: 55 in set 1, 27 in set 2). Say so, and run set 2 once with T of set 1. Wheel radius is 75 mm there for all weights, 60 mm x (M/5)^0.29 in the lever: use one.
- **Set 2 has only uphill slopes too.** Its bigger lead of the arm (55 against 47) carries the same leanings as set 1. Do not count it as a second proof.

## 1. Front against behind
| Rule now | Verdict | Why, kind |
|---|---|---|
| Slope always uphill | **half uphill, half downhill; uphill only as second look** | A rover crosses ground both ways. Uphill the front anchor always fights the slope and the one behind is always helped. That is an accident of the first study, where only a front anchor existed. MINE. Downhill: stuck if x cos b - sin b > 0, hold loss for the anchor that stands uphill of the rover |
| Behind: there in 0.9 | **0.9 only for "set every 4 m"; 0.35 (0.1 to 0.6) if a camera or probe chooses; 0.6 if a person presses** | WHEN_TO_SET: the picture sees 2 of 7 changes without green, and soft against firm sand not at all. Picture plus probe sets 0.5 anchors on 20 m instead of 5 and saves almost no rescue. The shares are MINE |
| Price of "every 4 m" | **new row in the result** | 5 anchors and 3 to 4 more minutes on 20 m (CALC). 20 to 35 of 100 such courses need a rescue, so **about 14 to 25 settings for one stuck rover**. The launcher pays only when stuck |
| Anchor behind after a good crossing | **missing, and hard.** Write: carries 5 blades (+1.2 kg) or a person collects | SCREWS.md: "the rover never fetches a screw", going back crosses the bad ground twice. A blade that holds 50 N against the winch does not simply come along; it lets go only with a steep line. With 1 blade the arm protects **one** crossing |
| Arm: no line fault | **x 0.9, as for the others** | Thrown and person have "line free 0.9", the arm has none. Plain mistake in its favour, 1 to 2 of 100. The slack line lies just where the wheels go when backing out; ROPE_FROM_THE_START names wheels as the first thing to fail |
| Backing out with a line behind | **1 of 20 of the arm's free back-outs lost, if it does not wind in along the way** | MINE. The light launcher has no line out at that moment |
| Out = out | **count two things: "free" and "across"** | Alarm, backing out and the anchor behind all end **before** the soft place. Only the front pull goes on. But it goes on into the same sand: **x 0.85 for "stuck again at once"** (0.7 to 1, MINE), costs the light one 1 to 2 |
| Stayed out | **keep apart, but not as a loss** | The rover is safe, only not across. Beside "lost", show it in its own colour |

**Person, row D: keep 0.85.** That person could also lift out 5 to 10 kg or pull by hand. Keep D as a measuring stick, not as a machine.

## 2. Weights

| Rule now | Verdict | Why, kind |
|---|---|---|
| Arm with winch 1.1 kg | **1.2 to 1.6; with one 0.25 to 0.3 kg blade 1.5 to 1.9** | Bought arm: 0.93 kg, 0.5 kg at 0.5 m, 7 to 12.6 V, repeats to 4 mm (RATING [1]). Printed open one: about 0.8 kg, about 0.5 kg (RATING of a seller [2]). Winch about 0.22 kg: printed 137 g + motor 47 + driver 20 + line (CALC, ROUND2). Mount, wires, stronger battery 0.1 to 0.3 (MINE). 1.1 is the bare floor |
| Can it press 0.4 to 0.6 kg? | **yes, just: that is the whole rating of both** | Smaller bought arms have 50 to 250 g of payload at 0.34 to 0.68 m ([3]): too weak. A blade of 0.3 kg uses half of the rating before it presses |
| Not in the rules | **a single lever with one or two strong servos: 0.3 to 0.5 kg, with winch 0.6 to 0.8** | MINE. It only has to lay one blade down behind the rover. Run it as a fourth machine: it is the honest rival of the launcher |
| Launcher with winch 0.55 to 0.9 | **0.7 to 1.0** | Real one: 543 g with winch and release, no battery named (MEASURED [4]). Our **drawn** one: 0.72 kg by hand with the 104 g scoop, so 0.62 bare; motor and driver +0.07, holder, two servos, battery +0.1 to 0.2 (CALC and MINE) |
| Blade that holds 50 N, 0.3 kg | **weight fair, but 50 N and "sits 0.70" are two different blades** | See 3. A plough of 250 g held 75 N in dry sand after 60 cm of dragging (MEASURED [4]), so 0.3 kg is not too light |

## 3. Sitting, tries, pull test
- **B2: change to 0.60 with 47 N and 0.25 kg, or 0.70 with 30 N and 0.19 kg. Never 0.70 with 50 N.** `holds.txt`: the V that sits in 68 to 84 is the 104 g scoop with a 75 g nose; that scoop holds about 30 N (25 to 38). The big one (140 g, about 55 N x 0.85) as a V with 100 g sits in 56 to 68. CALC. "Sits" there already means "at least half of the hold", never tested. Low end 0.35 (MINE).
- **The big blade's nose:** SYSTEM_SUM says the 140 g scoop must never be thrown. So **stays whole 0.8** a throw for the 0.25 kg one (MINE), 0.9 for the small.
- **Way: 4.6 m belongs to the first study** (rubber, 250 g, not drawn). The drawn launcher throws the 190 g V 2.4 m, 1.7 m on a bad day (CALC). Take **3.0 m, and 2.4 as low end.** Small effect: under 1 of 100.
- **Up to 3 throws: not with the drawn launcher.** It is cocked by hand, with red bar and safety cord. A real one did three launches in 6 minutes and resets itself ([4]), but with a round rod, not a wide V. **Each further throw works with 0.6** (sand in the rail, blade comes home turned; MINE). One try only as second look. Same sand: 0.2 of scatter for p is mild; keep.
- **C, arm: 0.75 -> 0.60 (0.3 to 0.85).** By hand 85 is itself a guess from 10 to 100; 10 degrees askew cuts the strict count to 53; pressing the nose in 3 cm alone gave 1 of 100 in the strict bad case, 120 g of coins 49. So **weight on the blade helps, pressing the nose does not surely.** CALC. If the rover moves 0.5 m between tries, retries behind are truly more independent than those thrown.
- **Pull test at 25 N: too weak for 7 and 10 kg.** That mark was made for a 3 kg rover. Take 5 N for each kg of rover, at most 50 (MINE). Let the thrown one also try again if the real pull fails. A test also passes a bad anchor sometimes: 1 in 20 (MINE; SCREWS guesses the other error, 1 in 5).
- **Scatter 0.55:** keep. **Today:** "sits always" is kind on purpose, fine, but then write "at best". One throw, 6 N: it does nothing here anyway.

## 4. Alarm
- **72 -> 60 (35 to 90), costs 3 to 5 of 100 in every machine.** 13 of 18 alone allows 47 to 90. The rule was chosen after seeing these 18, the robot was 1.6 m long in snow, mud and a quarry, and the camera was replaced by satellite speed. MEASURED, does not carry over.
- "In time" there means **before 85 % of the way was lost for half a second, middle 0.8 s ahead**. It does not mean "can still back out". So the depth test after it is right and no double count.
- **u 0 to 0.6 -> 0.2 to 1.0** (MINE): 0.8 s at slip digs on, and wheels need time to stop. The simulation gave 9 s, the real robot 0.8. It is a big one: it alone costs 13 (today), 10 (light), 7 (arm) of 100. Keep 0 to 0.6 as the kind look, and call this number blind.
- **Write the price beside it:** 17 + 4.5 calls an hour in the real recordings. It helps all machines alike, so it hardly changes the order, but it decides how much is left for an anchor. Your chain must also give the 49 -> 78 of 100 (new soils 42 -> 55) of the alarm study roughly; say how far off it is.

## 5. Hours for one student (work hours; printer hours apart)
All work hours are MINE, plus or minus half. Printer hours: R = repository, G = guess. `hours.json` has alarm 6, backing out 1, test 5: that is typing the code, not making it work on a real rover in sand.

| | Build | Program | Test | **Work** | Printer | What is left |
|---|---|---|---|---|---|---|
| Alarm | 2 | 6 | 10 | **18** (10 to 30) | 0 to 2 G | code is there, never on a rover; needs wheel speed and camera |
| Backing out | 0 | 5 | 6 | **11** (6 to 20) | 0 | `backout.py` exists with pretended motors |
| Turn wheels while pulling | 1 | 5 | 6 | **12** (6 to 20) | 0 | winch and wheel speed must fit |
| Pull test and re-try program | 2 | 10 | 10 | **22** (12 to 40) | 1 G | needs a measured pull (current or scale). Re-try needs a self-cocking launcher |
| Low rope on today's launcher | 6 | 2 | 5 | **13** (8 to 25) | 3 to 6 G | drawing and a strength check too. Today's launcher itself: 143 h of printing (R, HALF_WAY), 82 to 105 for the PLA parts alone (R, FASTER) |
| Heavy nosed blade | 6 | 0 | 8 | **14** (8 to 25) | 4 to 5 each: 104 g scoop 3.7, 140 g 4.4 (R); plan 3 pieces | not drawn for printing |
| Light launcher, by hand | 20 | 0 | 15 | **35** (25 to 60) | 23 + 1.5 (R) | drawn |
| Light launcher, by motor, cocks itself | 45 | 15 | 30 | **90** (60 to 150) | 35 G, with failed prints 50 | holder, servos, driver, home-coming of a V: not drawn |
| Arm, bought, with winch | 15 | 25 | 20 | **60** (40 to 100) | 10 G; winch 5.5 (R) | plus the price of the arm |
| Arm, printed | 30 | 30 | 25 | **85** (55 to 140) | 25 G | |
| Single lever with winch | 20 | 8 | 15 | **43** (30 to 70) | 11.3 for the drawn "set before" machine (R), about 12 G | |

**The launcher has a wait that no hour shows:** no spring before a written yes from the police registry (own rule). Arm and lever have none. Write it in the machine table.

## Keep as it is
Dry sand only, backing out k 0.6 to 1.1, tipping at two thirds, lever with 0.6 of the depth, 80 N short limit for the winch (gear data allow 78 to 85 N short, about 40 for long: **not** for a slow pull of a minute; 40 costs under 1 of 100), same rovers for all.

## Sources (opened today)
[1] [RoArm-M2](https://docs.waveshare.com/RoArm-M2-GA) [2] [SO-101](https://www.roboticscenter.ai/hardware/so-101/specs) [3] [small arms](https://docs.trossenrobotics.com/interbotix_xsarms_docs/specifications.html) [4] [launcher paper](https://aschepelmann.github.io/papers/ICRA2025.pdf). No tested small arm that sets an anchor was looked for or found.
