# The whole machine on one page

23 December 2026. Dry loose sand, rover sunk to its axles. **Everything is calculated; nothing was built or tested.** My own estimate was fixed (commit 5ad44a3) before I read the light set and light launcher papers.

![system](system_sum/system.png)

**What this page says**

1. **Turn the wheels slowly, or it does not work.** With dead wheels every machine we have or have drawn fails, for every rover size here.
2. **Today's machine cannot free a small rover from sand.** The rope leaves 55 cm up, so a 2 or 3 kg rover tips onto its nose before it comes free. 5 kg is a gamble, and for 10 kg the winch's 40 N are not enough. A better anchor does not change that.
3. **A light machine can, on paper:** 0.7 to 0.85 kg in all, line 12 cm above the sand. Rovers up to 10 kg on the level, up to 3 kg (scoop) or 5 kg (plough) on 15 degrees.
4. **All green boxes rest on one weak number:** turning wheels need a pull of 0.3 times the weight. That is my judgement (0 to 0.8). **The sand test with turning and blocked wheels comes before any new launcher.**

"Yes" means: the anchor holds 1.5 times the need, with a chance of at least 80 % by my ranges, the winch can give the need itself, and the rear wheels stay down at 1.5 times the need. "No" means it already fails without any safety, or by my ranges the chance is under 20 %.

---

## The sums

**Need** = 9.81 x everything that moves x (drag + slope), from `which_ground/PULL_SECOND_OPINION.md`. **Hold:** scoop 55 N (30 to 90, simulated), plough 75 N (58 to 90, measured by its makers). Uphill the anchor is pulled **down** the slope and holds less: at 15 degrees I take 0.65 of it (0.5 to 0.9, GUESSED). Nobody had this in a sum yet.

**How heavy may launcher, winch, battery and anchor be together?** In kg, 1.5 safety, best guesses. In brackets: the bad end of the drag, without extra safety. A minus means: not even with a machine of no weight.

| Rover without launcher | 2 kg | 3 kg | 5 kg | 10 kg |
|---|---|---|---|---|
| Turning, level, scoop | 10.5 (5.0) | 9.5 (4.0) | 7.5 (2.0) | 2.5 (minus) |
| Turning, level, plough | 15 (7.6) | 14 (6.6) | 12 (4.6) | 7 (minus) |
| Turning, 15 degrees, scoop | 2.3 (1.4) | 1.3 (0.4) | minus | minus |
| Turning, 15 degrees, plough | 3.9 (2.7) | 2.9 (1.7) | 0.9 (minus) | minus |
| Dead, level, scoop | 0.4 | minus | minus | minus |
| Dead, level, plough | 1.6 (0.8) | 0.6 (minus) | minus | minus |
| Dead, 15 degrees, both | minus | minus | minus | minus |

**Pull the winch must give** (need x 1.5) with a light set of about 0.65 kg, and **how high the line may leave** above the sand:

| Rover | Turning, level | Turning, 15 degrees | Dead, level |
|---|---|---|---|
| 2 kg | 12 N, 22 cm | 22 N, 12 cm | 59 N, **4 cm** |
| 3 kg | 16 N, 27 cm | 30 N, 14 cm | 75 N, **6 cm** |
| 5 kg | 25 N, 33 cm | 46 N, 17 cm | 106 N, 8 cm |
| 10 kg | 47 N, 44 cm | 87 N, 23 cm | 186 N, 11 cm |

- Height = weight x half the wheelbase / winch pull. Wheelbases of 20, 24, 30 and 40 cm are GUESSED.
- A sunk rover sits half a wheel lower. That helps: a line 12 cm up on firm ground is 6 to 7 cm above the sand then.
- With a **level** line only the height counts, not how far in front of the axles it leaves. The balance point should be midway between the axles or a little behind.
- One dead case could be saved: a 2 kg rover with the plough, a 60 N winch and the line at axle height. Not with what is drawn now.

**Throw** = way the rover must move + drag of the anchor (1.2 m) + 0.5 m rest at the end.

| | Throw | Speed | Energy, scoop / plough |
|---|---|---|---|
| Only out of its own hole (0.6 m) | 2.3 m | 4.9 m/s | 1.1 / 3.0 J |
| Across a soft patch of 2.5 m (as on Mars, `WHICH_GROUND.md`) | 4.2 m | 6.7 m/s | 2.0 / 5.6 J |

Speed is without the line; add about 30 % energy. With turning wheels the scoop needs less drag, because 17 N is enough: it holds 20 N after 15 to 45 cm. A light launcher throws a 100 g anchor 3.7 m, so about 2.0 m are left for the rover.

## The list for the next version

For rovers up to 5 kg on level sand and up to 3 kg at 15 degrees.

| | Must | From | Today | Half way B | Light launcher + scoop | Light set A |
|---|---|---|---|---|---|---|
| 1 | Wheels turn slowly while the winch pulls, rim about 3 times as fast | pull sum | the program has a step "rover drives" while towing; speed not set | the same | the same | the same |
| 2 | Launcher, winch, battery, anchor **0.8 kg at most** | table above, 3 kg at 15 degrees allows 1.3 | **no**, 6.5 | no, 3.4 | **yes**, 0.68 | yes, 0.59 + battery |
| 3 | Anchor holds **50 N** on level dry sand | 30 N / 0.65 | no, drills 6 N | needs the scoop | open, 55 (30 to 90) | open |
| 4 | It holds 25 N after 45 cm, 50 N after 120 cm | throw sum | does not drag | open | open | open |
| 5 | Winch **30 N for long** | 3 kg at 15 degrees | yes, 40 | yes | yes, 43 | yes, 77 for short |
| 6 | Winch stops at two thirds of the tipping pull | tipping sum | the program can do it, **if** the tipping test by hand was done and typed in | the same | the same | the same |
| 7 | Line leaves **12 cm at most** above the sand | 2 kg at 15 degrees | **no**, 55 | nearly, 15 | yes, 12 | not found |
| 8 | Throws **3.7 m or more** | 1.2 + 0.5 + 2.0 | yes, 4.8 | yes | just, 3.7 | 3 to 5 |
| 9 | Anchor 100 g at most, no more than about 3 J in flight | throw sum | no, 252 g, 6.8 J | with the scoop | yes | nearly, 112 or 148 g |
| 10 | Stops the wheels early, before they dig to the axles | see below | not checked | | | |

Every value in the last three columns is from drawings and sums. None of these machines exists.

**My guess and theirs:** I guessed 0.6 to 0.7 kg for a light set before reading. They say 0.51 kg with reserve plus anchor and battery, together 0.68. The rival's measured set weighs 0.79. So 0.8 kg is a fair limit.

## The judge's question: is something else better?

Extra weight and chances are **my guesses**, for a 5 kg rover in dry sand. They are there to compare, not to quote.

| Instead of an anchor | Extra weight | Chance to get free or not get stuck | When it is better |
|---|---|---|---|
| **Notice it early and stop.** A Mars rover was told to drive 10 m and moved 5 cm | 0 | 70 % of cases avoided | **always first** |
| Do not drive there | 0 | near 100 %, if you can see the soft place | whenever there is another way |
| Set the anchor before crossing | 0.45 kg, no thrower | better than throwing | a known bad place, see the next section |
| Bigger wheels, 20 instead of 12 cm | 0.3 to 0.6 kg | 60 % | when the rover is still being designed. Pressure 2.0 instead of 3.4 kPa |
| Tracks | 0.5 to 1 kg | 70 % | mostly soft ground. Same pressure as the big wheels |
| Move some wheels while the others stand | 0 to 0.5 kg | 60 %. A 400 kg test vehicle freed itself that way | if the wheels can be moved forward and back |
| Boards to drive on | 0.2 kg **and an arm** | 50 % | only if something can put them under the wheels |
| Second rover | 5 kg | 20 % with turning wheels, 0 % with dead ones: it pulls only 5 to 17 N | if it is there anyway |
| **Our light anchor**, if it works as drawn | 0.7 kg | 50 to 60 % | already stuck, nobody near, no arm, wheels still turn |

**An honest answer for the judge:** *"Not getting stuck is better, and bigger wheels or tracks are the better answer if you may still change the rover. A thrown anchor is a last resort for a rover that is already stuck and that nobody can reach. It pays only if it is light, pulls low, and the wheels help. Our present machine is meant to show that the parts work together; by our own sums it is too heavy and pulls too high to free a small rover from sand."*

## Set before the crossing: the missing row

*Added later on 23 December 2026. My guess was committed (5a670e80) before I read path A in NEXT_VERSION.md. All calculated.*

**The idea.** The rover stops on firm ground, turns a small screw in, pulls on it as a test, drives into the doubtful patch and pays out line. If it gets stuck, it winds itself **back**. Nothing is thrown: no springs, no question to the police registry. The way back is known.

**Can the rover push the screw in?** Push before its rear wheels lift, screw 5 cm behind the rear axle: 2 kg **10 N**, 3 kg 14 N, 5 kg **23 N**, 10 kg 46 N. Use two thirds. Midway between the axles it is the whole weight. The thrown dart has 0.2 N, or 1.6 N with a pull on the rope. **So the biggest doubt about the drills, the first 2 cm, mostly goes away.**

**Same table, set of 0.45 kg (GUESSED).** The line leaves at the rear at axle height, so tipping does not count.

| Anchor on the firm side | Wheels | Level | Stuck driving **up** 15 degrees (back is downhill) | Stuck driving **down** (back is uphill) |
|---|---|---|---|---|
| **Screw 10 x 100 mm, settled garden soil,** 61 N (12 to 110) | turning | yes: 2, 3, 5, 10 kg | yes: all | yes: 2, 3, 5. Open: 10 |
| | dead | open: 2, 3, 5. No: 10 | yes: 2. Open: 3, 5. No: 10 | open: 2, 3. No: 5, 10 |
| **Same screw, damp sand,** 23 N (5 to 45) | turning | yes: 2, 3. Open: 5, 10 | yes: 2, 3, 5. Open: 10 | yes: 2. Open: 3, 5. No: 10 |
| | dead | no | no | no |
| **Scoop, dry sand,** 55 N (30 to 90), pulled tight first | turning | yes: all | yes: all | yes: 2, 3, 5. Open: 10 |
| | dead | open: 2, 3. No: 5, 10 | yes: 2. Open: 3, 5. No: 10 | open: 2, 3. No: 5, 10 |
| Screw in dry sand, 4 N | both | almost useless | only downhill with turning wheels | no |

- **Lawn:** it would hold more, but 100 mm needs 0.15 N m to turn in. A spare drill motor stops at 0.087. It gets about half way.
- **The screw:** printed **lying down, in black nylon**. At 61 N it bends with about 22 MPa; an upright PLA print can break at 15.
- **The winch, corrected on 23 December 2026: there is only ONE spare drill motor, not two** (3 in hand, 2 belong to the dart). It pulls 17 N on an empty 5 mm drum, 12 N with 10 m of line on it. Round a roller at the anchor and back to the rover: 31 and **21 N**. Earlier I counted only the empty drum; the 21 N are the right number.
- **What 21 N are good for** (wheels turning): 2 kg everywhere; 3 kg level, and uphill without reserve (19 N needed); 5 kg on the level with little reserve (16 N). **Not 5 kg uphill (30 N), not 10 kg.** The "yes" in the table is for the anchor; the winch sets these limits.
- **The wiper motor as winch** (1.28 kg, set about 1.7 kg, 50 N): 2 and 3 kg everywhere, 5 kg on the level 2.5 times enough and uphill 1.4 times, 10 kg on the level. Heavy, but strong, and its winch is already drawn.
- The doubled line also lets the rover pull its line back after a good crossing. The screw stays behind (20 g).

**What it cannot do**
- Help a rover that is stuck and has not set it. Bring it across: it only brings it back.
- Decide for itself. The rover must set it whenever the ground **ahead** looks doubtful, and stop when the wheels turn but it does not move on. Too late means sunk to the axles, and that is what the table counts.
- Go far. A doubled line of 20 m gives a crossing of 10 m, and the drum then pulls only about half (9 mm radius instead of 5). **5 m of crossing is a fair first goal.** A corner or stone can catch the line.
- Work where all ground is dry sand, unless the scoop does.

## Which one first?

*Corrected on 23 December 2026: one spare drill motor, not two.*

**Still "set before", but not "clearly" any more: 70 % sure (was 75).** The main reasons do not need a second motor: nothing flies, nothing waits for a letter, the rover's weight pushes the screw in, and the anchor is **tested by its own pull before the rover takes a risk**. The thrown one still needs a motor and tubes that must be bought. What gets worse is the winch.

| Way with one spare motor | Good | Bad | Use it |
|---|---|---|---|
| **Screw by motor, line by hand crank** | works at once, shows the anchor and the pull | a person does the work | **first test, week 1 and 2** |
| **Wiper motor as winch**, spare motor for the screw | strong, already drawn, both halves separate | 1.28 kg, all from the present launcher | **week 3**, and for 5 kg |
| **One motor for both.** Motor on top, drum below it, a six-sided end that sits on the screw. Turning "in" drives the screw while a printed pawl lets the drum slip. The rover lifts the shaft off the screw. Turning "back" winds the line, and on the way home it also turns the screw out | light, 0.45 kg, line leaves low | 21 N only. Line runs out only while the motor turns, at 4 to 5 cm a second. The pawl, and finding the screw again, are new and untried | the goal, **after** the first two work. For 2 and 3 kg |
| Rover's own wheels do the pulling | no winch | a stuck rover's wheels are just what does not work | no |

The two motors of the dart may be borrowed for a test on the table, not for the machine.

Week 1: screw by hand and stick test in the garden, box on wheels in sand. Week 2: spare motor and slide for the screw, line by hand crank. Week 3: wiper winch on the board, five rescues with a 3 kg box. (GUESSED plan. That it all works within three weeks: 50 %.)

**It is a different story, and less exciting:** a rover that goes carefully, not one that is saved. Say so. The thrown anchor stays the dream for version three.

**I would change my mind if**
1. turning wheels need more than 0.8 times the weight in the sand test: then neither works in sand;
2. the screw holds under 25 N in the garden, or does not go in with 15 N of push;
3. rover drivers say "we never know beforehand" (test 5 in NEXT_VERSION.md);
4. the scoop holds 50 N in 8 of 10 pulls **and** the letter is answered with yes: then the thrown one is worth its three weeks.

## What to do next

The same order stands in NEXT_VERSION.md, section 7.

1. **Sand test:** box of 3 to 5 kg, wheels blocked and then turning (`which_ground/SAND_DAY.md`). If turning wheels still need more than 0.8 times the weight, stop both ways for sand.
2. **Stick and small screw** in the garden: does the screw go in with 15 N of push, does it hold 25 N or more?
3. **Scoop:** does it hold 50 N within 1.2 m?
4. **Talk to rover drivers:** would they set an anchor beforehand?
5. Then the set-before machine. The light launcher only if tests 1 and 3 are good and the letter is answered. No more work into making today's launcher a little lighter.

**For a 17 kg robot** the goal is 2 kg and 150 N, see NEXT_VERSION.md. This page is about 2 to 10 kg.

## How sure

Tipping rules out today's machine: 85 % (plain levers, wheelbase guessed). Dead wheels are hopeless for a light thrown anchor: 80 %. The green boxes on the level: 60 %. On 15 degrees: 45 %, because of the guessed loss on the slope. Set before the crossing as the first thing to build: 70 % (one spare motor); its green boxes in garden soil: 65 %.

**Files** in `system_sum/`: `system.py` (before reading), `compare.py` (after, with tipping and winch), `one_motor.py` (one spare motor), `set_before.py` (first guess with a thicker screw in `set_before_first_guess.txt`; the spare motor could not turn that one), `picture.py`, results in the `.txt` files.
