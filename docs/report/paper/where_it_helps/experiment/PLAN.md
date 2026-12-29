# The experiment that could prove our paper wrong

**A plan. Nothing here has been done yet.** All numbers about chances come from [sizes.txt](sizes.txt) and [worse.txt](worse.txt): the experiment played 1500 times for each case in the computer, with our own guesses inside.

## 1. The question

The [paper](../note/paper.pdf) says two things: a **low line** frees a dug-in rover where a high one tips it over, and the wheels must **turn** during the pull. Both come from sums. A toy car in sand can test both.

| Case | Line above the floor the wheels stand on | Wheels | Tries | We expect (2 kg car) |
|---|---|---|---|---|
| low, turning | 5 cm, just over the sand | roll freely | 15 | comes free at 1.3 to 3.1 kg |
| low, taped | 5 cm | taped, cannot turn | 15 | comes free at 3.0 to 6.4 kg, or tips near 7 kg |
| middle, turning | 18 cm | roll freely | 8 | in between: tips at about 1.4 kg |
| high, turning | 40 cm | roll freely | 10 | tips at about 0.6 kg |

The heights are shares of the distance between the axles (22 cm): 0.23, 0.8 and 1.8. The last one is our launcher, 55 cm up on a rover with 30 cm between the axles. There is no taped car with a high line: it would only tip and teach us nothing new.

## 2. Things needed

- A toy car or a board with four wheels: **2 kg** with sand bags, axles 22 cm apart, wheels 9 cm across. Its belly must stay clear of the sand, and **no part of it may stick out in front of the front wheels**: a long nose carries the car (section 10). Another size is fine: change `common.py` first and run `sizes.py`, `worse.py` and `order.py` again.
- A stiff **mast of 45 cm that always stays on the car**, with three hooks. So weight and balance are the same in every case. A mast that bends lowers the line.
- A hand winch, or a line wound round a stick, on a post. Three marks on the post, so that **the line is level** each time. At 5 cm, draw a finger-deep groove for the line.
- A luggage scale that **keeps the highest value**, between line and winch. Check it with water bottles of 0.5, 1, 2 and 5 kg before and after.
- Dry sand, 1 m × 60 cm, at least 20 cm deep. Garden fork, board, depth stick, tape, a phone on a stand that films from the side.

*Instead of a winch:* a bucket over a smooth bar, water poured in slowly. The bar rubs, so measure the pull on the car's side. The bucket hangs only 3 cm over the ground, so that nothing falls far. The winch is better: it stops when you stop.

## 3. One try (about 5 minutes)

1. **Loosen** the sand with the fork, 15 cm deep, over the whole place. Draw the board across it once. Do not press.
2. **Make the hole:** set the car down and press it straight in until the depth stick shows that the sand reaches the axles (4.6 cm, 0.5 cm more or less). If it is outside, start again. A spinning wheel makes a truer hole but a less equal one; do that later as a series of its own.
3. Hook the line as the **list drawn beforehand** says. Do not look at earlier results.
4. Wind slowly, about 1 cm per second, without a jerk.
5. **Watch** for the first of these:
   - **free:** the car has moved 5 cm forward with all wheels on the sand (a stick in the sand shows it);
   - **the two wheels far from the winch hang a finger above the sand:** note `rear_lift` = yes and **go on pulling**. It goes over: **tips**. It is dragged 15 cm forward without going over: **free**;
   - **stop:** 12 kg on the scale, or something slips, bends or breaks.
6. **New tape for every taped try**, so that no single tape job hits a whole case.
7. Write down the highest pull (mostly the first jerk), the result and how far it moved. Read the film for the pull after 5 cm too (`pull_5cm_g`): climbing out may need much more at the start than later. **Every try goes into the table**, the bad ones too, with the reason. Each bad one is repeated once, at the end, on a new line.

Safety: glasses on, nobody stands in the line of the pull, no stretchy rope, wind only as far as needed.

## 4. How many tries, and in which order

We let every single try spread by 30 % (the needed pull and the tipping pull each) and the whole day by 10 %.

| Chance that the test sees it | Height of the line | Turning against taped |
|---|---|---|
| Inputs of set 1 / 2 / 3, plan above (48 tries) | 100 / 100 / 100 % | 100 / 100 / 95 % |
| Afternoon version (26 tries) | 100 / 100 / 100 % | 100 / 97 / **68 %** |
| Paper wrong and nothing ever tips: the test says so, plan / afternoon | 100 / 100 % | 94 / 71 % |
| Paper wrong, and 1 try in 10 tips by accident with any line: the test says so | 70 / 61 % | |
| Paper wrong, but the test says "holds" | 0 % | 3 % |

- **The wheels decide the number, not the height.** For the height 5 tries would be enough to agree with us. But with fewer than 8 the test could **never** say that we are wrong. Exactly 8 is a knife edge: one lost try, and it cannot say so any more. So the high line gets 10.
- If tries spread by 50 % and not 30 %, the wheel question needs more than this plan (10 tries: 38 to 92 %). Measure the spread in practice tries that do not count.
- **No topping up.** Whoever adds tries after an "open" and tests again finds "something" sooner or later. The number is fixed before the day.
- **What more tries do not repair:** if something hits one whole case (one tape job, one wet corner), the test sees an effect that is not there. With a shift of 15 % of that kind, the test falsely says "holds" for the wheels in 12 of 100 afternoons and in **18 of 100** full plans, not in 3. More tries make this worse. That is why the order is mixed, the sand is loosened and the tape changed before every try.

**Order:** `order.py` mixes the cases inside each round and writes the list before the day: [table_empty.csv](table_empty.csv). So sand that dries, or hands that get better, hit all cases alike.

## 5. What would prove the paper wrong

These rules are fixed now, before any try, and stand in `common.py`:

- **Low line.** *Holds* if low frees more often than high and chance would do that in fewer than 1 of 40 cases (Fisher). ***Wrong*** if the difference is surely under 35 points of 100.
- **Turning wheels.** *Holds* if taped needs more pull, by the same limit. ***Wrong*** if taped surely needs less than 1.5 times the pull. "Holds" only means *more pull*, not *1.5 times*; so always give the ratio with its range. If more than 1 in 5 of these tries tipped, we may not say "wrong", because their true pull was never reached. For set 3 the paper itself expects only 1.5 times, so here even a true paper gets "wrong" in about 2 of 100 experiments.
- **Lever rule.** *Wrong* if the measured tipping pull is over 1.5 times, or under two thirds of, weight × distance to the balance point / height.
- Everything else is **open**, and we write "open".

If the low line is wrong, the title of the paper goes. If the lever rule is wrong, all our sums on tipping go.

## 6. The smallest honest version: one afternoon

Three cases: low turning 8, low taped 8, high turning 10 tries. **26 tries, a bit over 2 hours** at a guessed 5 minutes, plus an hour to set up and 3 practice tries that do not count. List: [table_afternoon.csv](table_afternoon.csv).

**Afterwards one may say:** "With our 2 kg car in our sand, sunk to the axles, the low line freed it in _ of 8 tries and the high line in _ of 10."

**One may not say:** that a real rover would be saved; "of 100 rovers"; anything about another planet, slopes, wet sand, an anchor (the post cannot slip), or heights in between. And "open" for the wheels does not mean that wheels do not matter: with set 3 that happens in about 3 of 10 afternoons.

## 7. What it cannot test

- The car's wheels only **roll**. In the paper they also push a little, so the paper's needed pull is lower. This is the harder test for us.
- 2 kg is not 5 to 10 kg. Set 2 is stretched down to 2 kg by us.
- Pressed-in holes are not dug-in holes. One bed on one day is one sample: a second day with other sand is worth more than 20 more tries.

## 8. After the day

`python read.py my_table.csv` gives the three answers and the figure. Fill in per try: weight, distance from the front axle (winch side) to the balance point, axles, wheel radius, hole, highest pull and pull after 5 cm in grams, `free` / `tips` / `stop`, cm moved.
`try_it.py` checked the reading program with **invented** data, once with the paper right and once wrong: it gave the right answers. That says nothing about sand. Invented tables get INVENTED DATA across the figure and are deleted at once.

## 9. Is the calculation right?

A second program, [second_program.py](second_program.py), was written by a separate helper from the rules alone, without seeing the first. It works out the height question exactly and the wheel question with other random numbers. [compare.txt](compare.txt): in 74 cells the largest difference is **2.4 points**, none is over 5. Both use the same assumptions, so this checks our arithmetic, not the sand.

The helper also attacked the plan, and it changed: 10 high tries and not 8, a stricter range for small numbers, the limit on tipped tries for both groups, new tape each time, no topping up. One weakness stays: if all low tries come free, then even **one** accidental tip in the 10 high tries turns "wrong" into "open".

## 10. Two forecasts in one table

Both are **calculated, nothing is measured**. The second comes from a separate simulation of this car (`testkit/drive_back/FORECAST.md`): a physics program with a made-up law for the sand force, 40 runs per case. Its author had seen our sums before, but did not change the sand law. Pull as a share of the weight; times 2 gives kg on the scale.

| Line | Wheels | In the plan? | Our sums, sets 1 / 2 / 3 | Simulation | Do they agree? |
|---|---|---|---|---|---|
| low, 5 cm | turning | yes | 0.67 / 1.57 / 1.00, free | 0.75, free | yes |
| low | taped | yes | 1.49 / 3.22 / 1.49, free; set 2 tips in 44 of 100 | 2.43, free; tips in 2 of 40 | yes |
| low | driven slowly | no | 0.43 / 1.00 / 0.68, free | 0.51, free | yes |
| middle, 18 cm | turning | yes | tips at 0.70; free in 54 / 3 / 20 of 100 | 0.75, free in 40 of 40 | **no:** a close call, tipping at about 0.78 there |
| middle | taped | no | tips at 0.70 | 0.78, tips | yes |
| high, 40 cm | turning | yes | tips at 0.29 | 0.31, tips | yes |
| high | driven slowly | no | tips at 0.29; set 1 comes free in 18 of 100 | 0.34, tips | yes |

- With the pulls of the simulation and our spread of 30 %, both versions of the plan (48 and 26 tries) would see both effects in more than 99 of 100 played experiments.
- That the tipping pulls agree means little: both use the same lever. **The middle line is where the two differ,** so these 8 tries tell us most about which sums are better.
- **Where does the car tip?** Our lever rule fits wheels that stand still. Turning wheels should tip the car over its axle: then it tips at 0.85 (middle) and 0.31 (high), not 0.70 and 0.29. The simulation gives about 0.78 and 0.31. So the middle line tests this too. `read.py` keeps the old rule; the factor of 1.5 leaves room for both.
- **A long nose saves the high line.** In the same simulation (`testkit/drive_back/NOSE.md`) the toy went over with a nose of up to 10 cm in front of the front axle. From 15 cm on it leaned on its nose and was dragged out at 0.5 to 0.7. So our claim is only for short noses, and lifted rear wheels alone do not count as "tips".
- In the simulation **fast spinning** wheels drive the car out alone, with any line. Its author trusts this least: real sand would crumble and the car would more likely dig in. It is in neither version of the plan.
- One hour only? [HOUR.md](HOUR.md): ten pulls on a table.
