# The whole machine on one page

23 December 2026, third version. Dry loose sand, rover sunk to its axles. **Everything is calculated or guessed; nothing was built or tested.** What changed, and why, stands at the end.

![system](system_sum/system.png)

**The whole result in one picture, for a judge:** [the map](system_sum/map/README.md). **One machine worth building, or none? The tests that decide it, in order:** [which way](which_way/README.md).

**What this page says**

1. **One number decides, and nobody has measured it: the wheel share.** That is the pull that moves the stuck rover, divided by its weight. My judgement for wheels that turn slowly: 0.3 times the weight. That is judgement (0 to 0.8), no more. **Careful: 0.6,** two numbers of others ([PULL_TO_WEIGHT](../report/PULL_TO_WEIGHT.md)). For blocked wheels: 1.3 (0.5 to 2.3) at 5 kg, more for lighter ones.
2. **With dead wheels every machine we have or have drawn fails,** for every rover size here.
3. **The light launcher as it is drawn now can free 2 and 3 kg on level sand if the wheel share is under about 0.7 and 0.5.** At 5 kg it must be under 0.35: that is hardly more than my guess. **With the careful 0.6 only 2 kg is left.** **On 15 degrees uphill nothing drawn so far works with my 0.3.** Earlier I wrote "yes" there. That was wrong for the scoop that this launcher can throw.
4. **It has little way.** It throws 2.1 m. 0.76 m are left for the rover in the middle case, **0.32 m after a short throw**, and about 0.5 m are needed. The longer launcher (3.6 m) has enough.
5. **Today's machine cannot free a small rover from sand.** The rope leaves 55 cm up, so a light rover tips onto its nose first. For heavier ones the scoop that can be thrown is too weak.
6. **So the wheel test comes before any new launcher:** at the table in one evening, then outside ([WHEEL_TEST.md](wheel_test/WHEEL_TEST.md)).

---

## The table: how large may the wheel share be?

**Measure your number, then look here. Your number is smaller than the one in the box: this machine can do it, in the sums.** No chances any more: the earlier "yes, at least 80 %" came from ranges I had drawn myself. That is no probability of anything real.

| Everything on top, with anchor and battery | level 2 kg | 3 kg | 5 kg | 10 kg | 15 degrees up 2 kg | 3 kg | 5 kg | 10 kg |
|---|---|---|---|---|---|---|---|---|
| today, 6.5 kg | 0.13 | 0.16 | 0.18 | 0.13 | no | no | no | no |
| half way, 3.4 kg | 0.39 | 0.33 | 0.25 | 0.16 | no | no | no | no |
| light, short throw 2.1 m | 0.72 | 0.53 | 0.35 | 0.19 | 0.21 | 0.09 | no | no |
| light, long throw 3.6 m | 0.73 | 0.54 | 0.36 | 0.19 | 0.22 | 0.10 | no | no |

- In every number: the anchor holds 1.5 times the need, the rear wheels stay down at 1.5 times the need, the winch gives the need itself. "no" = not even with wheels that cost nothing.
- **Hold used:** every machine here *throws* its anchor, so every row has the **104 g scoop**. Two sums of two teams give it 38 and 25 N after 120 cm of digging ([NOSE.md](one_scoop/NOSE.md)), and 36 and 25 N after the 66 cm that a 2.1 m throw allows (`system_sum/dig.py`). I take **about 30 N. The whole range is 0 to 55:** in 1 to 4 of 10 simulated sands it holds less than 22 N, in some almost nothing. Then no box here helps. **That is the hold when it digs in. Added on 24 December: after a throw it digs in and holds in only 12 to 17 of 100 cases ([THROWN](scoop_tips/THROWN.md)). So every "yes" for a thrown scoop on this page is worth about 1 in 7.**
- **The 140 g scoop (55 N, 30 to 90) is in no row.** Its nose can break on landing. It is only for a person who lays it down by hand.
- The plough of the rival (75 N, measured by its makers, 250 g) is out of this table: this launcher is not drawn for so heavy a piece.
- **Light machine = 0.84 kg:** 0.76 kg with the 104 g scoop, a motor that is **not there yet** and a guessed driver, plus 0.08 kg of battery. By hand crank 0.69 kg.

**How much do my guesses matter?** For the light one the anchor sets the limit, not tipping. So the guessed wheelbases (20, 24, 30, 40 cm) change nothing there. They matter for today's machine: it stays far under 0.3. The guessed loss of hold on a slope matters: with 3 kg at 15 degrees the box is 0.0 to 0.2 instead of 0.1. The hold matters most: with 20 instead of 30 N every level number of the light launcher shrinks to two thirds.

**How heavy may everything on top be,** level, hold 30 N with 1.5 in reserve?

| Wheel share | 2 kg rover | 3 kg | 5 kg | 10 kg |
|---|---|---|---|---|
| 0.3 | 4.8 kg | 3.8 | 1.8 | no |
| 0.5 | 2.1 kg | 1.1 | no | no |
| **0.6, careful** | 1.4 kg | 0.4 | no | no |
| 0.7 | 0.9 kg | no | no | no |

## The way: is the throw long enough?

A throw = way the rover must move + digging of the anchor + 0.5 m rest at the end, or better 0.8 m: nearer than that the line gets steep and lifts the scoop. For the light launcher 0.8 m is used.

| | Short launcher, 2.1 m | Its short throw, 1.7 m | Long launcher, 3.6 m |
|---|---|---|---|
| Line that lies out in front of the winch | 1.96 m | 1.52 m | 3.4 m |
| Way left if it holds after 0.4 m | **0.76 m** | **0.32 m** | 2.2 m |
| Way left after 0.66 m, hold about 30 N | 0.50 m | 0.06 m | 2.0 m |
| Way left after 1.2 m, the full hold | none | none | 1.4 m |

- **Only out of its own hole (0.6 m)** is what a rover needs, 0.5 m at the least. So the short one is just enough on a good day. **3.0 m is the throw to aim for,** once the scoop has survived its drop test. Both teams come to it by different ways of counting (`light_launcher/round2/HOW_FAR.md`, `system_sum/how_far_check.py`): it still leaves 0.76 m after a short throw *and* slow digging, 2.4 m leaves 0.26. In my count a 3 kg rover with a wheel share of 0.5 comes free in 54 / 72 / 81 / 81 of 100 cases at 2.1 / 2.4 / 3.0 / 3.6 m, without reserve. The rest fails in sands where the scoop never holds, however far it flies. Earlier today I wrote 3.6 m, then 2.4 m: the first was more than needed, the second took short throws too lightly.
- Earlier this page said: 3.7 m of throw, 2.0 m left. That was the first study of the light launcher, not its drawing.
- Across a soft patch of 2.5 m (as on Mars, `WHICH_GROUND.md`): 4.5 m of throw or more. Nothing light does that.

## What the wheel test will change here

Numbers of the **freely turning** wheels, highest pull divided by weight, middle of 8 rounds. Free wheels should need more than wheels turned slowly by motors, so this is the careful side.

| Free wheels need | Then |
|---|---|
| **under 0.35** | my 0.3 stands. The light launcher is good for 2, 3 and 5 kg on level sand. Draw on |
| **0.35 to 0.5** | good for 2 and 3 kg. 5 kg needs an anchor that holds 50 N, or lighter things on top |
| **0.5 to 0.7** | good for 2 kg only. Test **motor driven** wheels before anything else is drawn |
| **0.7 to 0.8** | nothing drawn so far is enough. Only motor driven wheels could still save it: test them |
| **over 0.8** | stop both ways for sand, the thrown and the set one, unless driven wheels turn out much better |
| Blocked wheels under 0.7 | then dead wheels are not hopeless, and point 2 above falls |
| Blocked divided by free under 1.2 | turning does not help much. Points 1 and 2 were wrong, all numbers here get new ones |

I will put the measured number and its range in place of 0.3, whatever it is.

## The list for the next version

For rovers up to 5 kg on level sand. On slopes only when the wheel test is good.

| | Must | From | Today | Light launcher, as drawn (round 2) |
|---|---|---|---|---|
| 1 | Wheels turn slowly while the winch pulls, rim about 3 times as fast | pull sum | the program has a step "rover drives" while towing; speed not set | the same |
| 2 | Launcher, winch, battery, anchor **0.8 kg at most** | table above: 3 kg at a share of 0.5 allows 1.1 | **no**, 6.5 | nearly: 0.76 + battery 0.08. **One motor is missing** |
| 3 | Anchor holds **50 N** on level dry sand | 5 kg at a share of 0.55 | no, drills 6 N | **no**: about 30 (0 to 55) with 104 g. The 140 g one gives 55 (30 to 90) but must never be thrown |
| 4 | It holds 25 N after 40 cm | the way that is left | does not drag | open: 30 in one sum, 23 in the other |
| 5 | Winch **30 N for long** | 3 kg at 15 degrees | yes, 40 | by hand crank yes. By the spare drill motor no: 7 to 14 |
| 6 | Winch stops at two thirds of the tipping pull | tipping sum | the program can do it, **if** the tipping test by hand was done and typed in | the same |
| 7 | Line leaves **12 cm at most** above the sand | 2 kg on a slope | **no**, 55 | yes, 12, if the deck is 8 cm high at most |
| 8 | Throws **3.0 m**, 2.4 m even when it falls short | 0.6 way + 0.66 + 0.8 + 0.2 = 2.3, and 20 % in hand | yes, 4.8 | **no**, 2.1 (1.7 to 2.5). The long one yes, 3.6 (2.8 to 4.2) |
| 9 | Anchor 100 g at most, no more than about 3 J in flight | throw sum | no, 253 g, 6.8 J | yes, 104 g, 1.3 J |
| 10 | Stops the wheels early, before they dig to the axles | see below | not checked | not checked |

None of these machines exists in this form.

## The judge's question: is something else better?

Extra weight and chances are **my guesses**, for a 5 kg rover in dry sand. They are there to compare, not to quote.

| Instead of an anchor | Extra weight | Chance to get free or not get stuck | When it is better |
|---|---|---|---|
| **Notice it early and stop.** A Mars rover was told to drive 10 m and moved 5 cm | 0 | 70 % of cases avoided | **always first** |
| Do not drive there | 0 | near 100 %, if you can see the soft place | whenever there is another way |
| Set the anchor before crossing | 0.45 kg, no thrower | perhaps better than throwing | a known bad place, see the next section |
| Bigger wheels, 20 instead of 12 cm | 0.3 to 0.6 kg | 60 % | when the rover is still being designed. Pressure 2.0 instead of 3.4 kPa |
| Tracks | 0.5 to 1 kg | 70 % | mostly soft ground. Same pressure as the big wheels |
| Move some wheels while the others stand | 0 to 0.5 kg | 60 %. A 400 kg test vehicle freed itself that way | if the wheels can be moved forward and back |
| Boards to drive on | 0.2 kg **and an arm** | 50 % | only if something can put them under the wheels |
| Second rover | 5 kg | 20 % with turning wheels, 0 % with dead ones: it pulls only 5 to 17 N | if it is there anyway |
| **Our light anchor**, if it works as drawn | 0.84 kg | 35 % on level sand, 0 % on a slope | already stuck, nobody near, no arm, wheels still turn |

**An honest answer for the judge:** *"Not getting stuck is better, and bigger wheels or tracks are the better answer if you may still change the rover. A thrown anchor is a last resort for a rover that is already stuck and that nobody can reach. It pays only if it is light, pulls low, and the wheels help. Our present machine is meant to show that the parts work together; by our own sums it is too heavy and pulls too high to free a small rover from sand."*

## Set before the crossing: the missing row

> **Corrected on 24 December: the depths below are too kind.** Turning helps a screw into soil less than we thought (measured by others, `drill_bite/turning/TURNING.md`). In settled soil the screw of a 2 / 3 / 5 kg rover stops after about 18 / 26 / 36 mm with the short point and 26 / 36 / 52 with the long one, and holds 2.5 kg in 0 / 1 / 8 and 3 / 7 / 26 of 100 imagined places. **So "set before" is no longer the first choice for a small rover:** see [which way](which_way/README.md). The hand test still decides, pressed only as hard as the rover can.

*My guess was committed (5a670e80) before I read path A in NEXT_VERSION.md. All calculated.*

**The idea.** The rover stops on firm ground, turns a small screw in, pulls on it as a test, drives into the doubtful patch and pays out line. If it gets stuck, it winds itself **back**. Nothing is thrown: no springs, no question to the police registry. The way back is known.

**Can the rover push the screw in?** Push before its rear wheels lift, screw 5 cm behind the rear axle: 2 kg **10 N**, 3 kg 14 N, 5 kg **23 N**, 10 kg 46 N. Use two thirds. Midway between the axles it is the whole weight. The thrown dart has 0.2 N, or 1.6 N with a pull on the rope. **So the biggest doubt about the drills, the first 2 cm, mostly goes away.**

**The same kind of table: how large may the wheel share be?** With a set of 0.45 kg (GUESSED), winch 21 N, 1.5 in reserve on the anchor. The line leaves at the rear at axle height, so tipping does not count. Rover of 2 / 3 / 5 kg:

| The screw holds | Level | Stuck driving **up** 15 degrees (back is downhill) | Stuck driving **down** (back is uphill) |
|---|---|---|---|
| 7 N, the lowest sum | 0.19 / 0.14 / 0.09 | 0.45 / 0.40 / 0.35 | no / no / no |
| 15 N, the harsh sum | 0.42 / 0.30 / 0.19 | 0.67 / 0.55 / 0.45 | 0.01 / no / no |
| **25 N, the pass mark of the hand test** | **0.69 / 0.49 / 0.31** | 0.95 / 0.75 / 0.57 | 0.19 / 0.06 / no |
| 52 N and more: now the winch is the limit | 0.87 / 0.62 / 0.39 | 1.13 / 0.88 / 0.65 | 0.61 / 0.36 / 0.13 |

- **24 December: checked with 44 cases (66 pulls) measured by others ([hold_checked](set_before/hold_checked/README.md)).** Our high formula fits (1.1 times), the low one gives a quarter. **But a test found later fits the low one,** and then this screw holds too little everywhere ([both ends](anchor_tests/LOW_END.md)). All the way in, settled soil holds about 82 N (42 to 181), more than the plastic may bear. **Open is only how deep the screw gets.** The rows with 7 and 15 N now stand for a screw that stopped early, or for dry crumbly ground.
- **So still no box says "yes".** The hand test picks the row, the wheel test the number.
- Screw in dry sand, 4 N: almost useless. The 140 g scoop, **laid down by a person** and pulled tight first: about 55 N (30 to 90), so the last row.
- With dead wheels: no, everywhere on the level.

- **How deep does it get?** Kit as it is, middle depth and share all the way in; the kit's way of counting / mine:

| Push | Settled soil | Dug bed | Damp sand |
|---|---|---|---|
| 10 N | 56 / 72 mm, 17 / 25 % | all, 77 / 83 % | all, 83 / 85 % |
| 15.8 N | 72 / 77 mm, 20 / 25 % | all, 85 / 87 % | all, 85 / 87 % |
| 23 N | 73 / 80 mm, 22 / 27 % | all, 85 / 87 % | all, 85 / 87 % |

- **The kit is right: in settled soil it goes all the way in only about 1 time in 4 or 5.** But that is not the question. **Hard soil that stops the screw also holds it harder.** At the reached depth the middle hold is 52 to 95 N, and 7 to 16 N are needed on the level.
- **The harsh sum** says hard soil is *not* stickier and the top 15 mm hold nothing. Then settled soil holds only 7 to 30 N, dug bed and damp sand about 15 N.
- **With 15.8 N of push or more the turning force stops it, not the push.** So more push alone does little in settled soil.
- **Lawn:** needs 0.16 N m, twice what the motor may give.
- **Cures, cheapest first** (settled soil, 2 / 3 / 5 kg rover, middle depth by the two sums):

| Cure | Reaches | Costs |
|---|---|---|
| **Run the motor at 12 V, stop at 0.13 N m.** It is made for 12 V; 0.087 belongs to about 8 V. The winch then gives 31 instead of 21 N too | 39 to 94 / 67 to 98 / 97 to 100 mm | nothing. The motor gets warmer: short runs |
| **Long thin point as well:** full core only after 80 instead of 48 mm | 77 to 100 / 91 to 100 / 100 mm. The middle hold is then over 50 N in both sums | one new print, 1 hour. In black nylon, or pull at most 3 kg in PLA |
| Hand crank, 0.5 N m | all the way for 3 and 5 kg | a person. Right for the first test |
| Rover stands over the screw, whole weight | 5 kg: 81 mm, with 12 V all | a hole through the rover |
| N20 worm motor, 0.14 N m at 8 V, holds by itself, about 30 s for one screw | like the 12 V cure | he has 2, **both belong to the dart** |
| Two shorter screws | not better: by the kit's numbers two at 5 cm hold 4.4 kg, one at 10 cm holds 6 | twice the parts |

- **The screw prints lying down,** as in the kit. PLA only up to 5 kg of pull, black nylon for more.
- **The winch: there is only ONE spare drill motor, not two** (3 in hand, 2 belong to the dart). It pulls 17 N on an empty 5 mm drum, 12 N with 10 m of line on it. Round a roller at the anchor and back to the rover: 31 and **21 N**.
- **What 21 N are good for** (wheels turning): 2 kg everywhere; 3 kg level, and uphill without reserve (19 N needed); 5 kg on the level with little reserve (16 N). **Not 5 kg uphill (30 N), not 10 kg.** All this with a wheel share of 0.3. With the careful 0.6 only 2 kg on the level is left with reserve (14 N needed), 3 kg just so (20 N).
- **The wiper motor as winch** (1.28 kg, set about 1.7 kg, 50 N): 2 and 3 kg everywhere, 5 kg on the level 2.5 times enough and uphill 1.4 times, 10 kg on the level. Heavy, but strong, and its winch is already drawn.
- The doubled line also lets the rover pull its line back after a good crossing. The screw stays behind (20 g).

**What it cannot do**
- Help a rover that is stuck and has not set it. Bring it across: it only brings it back.
- Decide for itself. The rover must set it whenever the ground **ahead** looks doubtful, and stop when the wheels turn but it does not move on. Too late means sunk to the axles, and that is what the table counts.
- Go far. A doubled line of 20 m gives a crossing of 10 m, and the drum then pulls only about half (9 mm radius instead of 5). **5 m of crossing is a fair first goal.** A corner or stone can catch the line.
- Work where all ground is dry sand, unless the scoop does.

## Which one first?

**Neither yet. First the hand test of the small screw, before any machine is drawn or built** (and before that the sand test, see "What to do next"). It takes 20 minutes and one hour of printing (`set_before/`, plate 1). The sums for this screw differ between 7 and 95 N in the same soil. No more sums will settle that.

**The hand test, with one change:** do not only write down "all the way in". Turn until it stops at 1.5 kg of push, note the depth, **and pull it at that depth.** First 3 screws by hand in settled soil, as the sheet `set_before/TEST_SHEET.pdf` says (2 of 3 hold 2.5 kg: go on). Then, with the motor, ten in settled soil and five in a dug bed.
- **At least 2.5 kg in 8 of 10: build "set before".** With a wheel share of 0.3 that is 1.5 times the need of 5 kg on the level. At the careful 0.6 it is that of 2 kg.
- Under 1 kg in half of them: drop the small screw.
- Between: long thin point and 12 V, then once more.

**If it passes, pressed only with what your rover can give, "set before" is the one to build first: 65 % sure** (my judgement, no calculation; it was 75 and 70 before). Nothing flies, nothing waits for a letter, and the anchor is **tested by its own pull before the rover takes a risk**. That last point now matters more than before: a screw that stopped at 5 cm shows at once whether it holds. The thrown one still needs bought parts, and its scoop has not held anything either.

| Way with one spare motor | Good | Bad | Use it |
|---|---|---|---|
| **Screw by motor, line by hand crank** | works at once, shows the anchor and the pull | a person does the work | **first test, week 1 and 2** |
| **Wiper motor as winch**, spare motor for the screw | strong, already drawn, both halves separate | 1.28 kg, all from the present launcher | **week 3**, and for 5 kg |
| **One motor for both.** Motor on top, drum below it, a six-sided end that sits on the screw. Turning "in" drives the screw while a printed pawl lets the drum slip. The rover lifts the shaft off the screw. Turning "back" winds the line, and on the way home it also turns the screw out | light, 0.45 kg, line leaves low | 21 N only. Line runs out only while the motor turns, at 4 to 5 cm a second. The pawl, and finding the screw again, are new and untried | the goal, **after** the first two work. For 2 and 3 kg |
| Rover's own wheels do the pulling | no winch | a stuck rover's wheels are just what does not work | no |

The two motors of the dart may be borrowed for a test on the table, not for the machine.

Week 1: screw by hand and stick test in the garden, box on wheels in sand. Week 2: spare motor and slide for the screw, line by hand crank. Week 3: wiper winch on the board, five rescues with a 3 kg box. (GUESSED plan. That it all works within three weeks: 40 %.)

**It is a different story, and less exciting:** a rover that goes carefully, not one that is saved. Say so. The thrown anchor stays the dream for version three.

**I would change my mind if**
1. turning wheels need more than 0.8 times the weight in the sand test: then neither works in sand;
2. the screw holds under 25 N **at the depth it reaches** in the garden with 15 N of push;
3. rover drivers say "we never know beforehand" (test 5 in NEXT_VERSION.md);
4. the scoop holds 50 N in 8 of 10 pulls **and** the letter is answered with yes: then the thrown one is worth its three weeks.

## What to do next

The same order stands in NEXT_VERSION.md, section 7.

1. **Wheel test,** blocked and then turning ([WHEEL_TEST.md](wheel_test/WHEEL_TEST.md)): one evening at the table, then the sand test outside with 5 kg. If turning wheels still need more than 0.8 times the weight, stop both ways for sand.
2. **Stick and small screw** in the garden (kit in `set_before/`): push 15 N, then pull at the depth it reached. Does it hold 25 N or more?
3. **Scoop:** does it hold 50 N within 1.2 m?
4. **Talk to rover drivers:** would they set an anchor beforehand?
5. Then the set-before machine. The light launcher only if tests 1 and 3 are good and the letter is answered. No more work into making today's launcher a little lighter.

**For a 17 kg robot** the goal is 2 kg and 150 N, see NEXT_VERSION.md. This page is about 2 to 10 kg.

## How sure

These are my judgements, no calculated chances. Tipping rules out today's machine: 85 % (plain levers, wheelbase guessed). Dead wheels are hopeless for a light thrown anchor: 80 %. Turning wheels need less than half of blocked ones: 60 %. The light launcher frees 3 kg on level sand as it is drawn: **about 10 %** (24 December, by the newer landing sum; before I said 35). Set before the crossing as the first machine, if the hand test is good: 65 %.

## What changed, and what that says

| Version, all 23 December 2026 | Change |
|---|---|
| 1 | First table with "yes", "open", "no" |
| 1b to 1d | Set before the crossing added. Two spare motors became one. Screw all the way in became depth really reached |
| **3, this one** | Throw 3.7 m became 2.1 m, way 2.0 m became 0.76 m (0.32). A thrown scoop holds about 30 N (0 to 55), not 55: the 140 g piece must never be thrown. That also takes "yes" from the half way machine. 15 degrees went from "yes" to no. The chances are gone, the boxes show a limit |

**Every correction made the machine look worse.** Expect that from the next one too. A critical review ([REVIEW.md](../review/peer_review/REVIEW.md), points 16 to 18) asked for this version. What it cannot mend by writing: the wheel share, the hold of the scoop and of the screw are still not measured.

**Files** in `system_sum/`: `limits.py` (the tables of this version), `compare.py` (the older yes / open / no way of counting, now with the right scoop: "yes" only for 2 and 3 kg, level, light launcher), `dig.py` (hold after so many cm), `picture.py`, `reached.py` and `reached_harsh.py` (depth of the screw), `one_motor.py` (one spare motor). Kept from earlier versions, with their old numbers: `system.py`, `set_before.py`, `set_before_first_guess.txt` and their `.txt` files.
