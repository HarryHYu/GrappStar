# One morning: does the thread help?

**Question:** pulled level, does a printed screw hold more than a plain stick of the same outside width and depth? **24 pulls level, 6 straight up.** You and one helper, 3 to 4 hours (a guess). **Two short mornings are fine:** rounds 1 to 6, then 7 to 15. Never split a round. Nothing was tested before.

**The evening before.** Print the plate of the garden pull test (folder `docs/next_version/anchor_tests`, `GARDEN_PULL_TEST_plate_PLA.3mf`): 4.0 hours, 132 g. You need only the **thick stick** and the **long screw** today (alone: 1.2 hours, 44 g). Same settings for both. Is the ground dry 8 cm down? Water it two evenings before, 30 litres a square metre, and write "watered" on the form. Throw a die six times, type `python3 one_morning.py draw` and your six numbers, and copy "who goes first" into the form.

**Choose the ground:** one patch of 3 by 3 m, moist, not dug for months, the thumb goes in with a good push. No pipes or cables below. Hang 2 litres of water on the scale: it should show about 2.0 kg.

1. **One round = stick and screw, one after the other, 40 cm apart.** New ground for every pull, 40 cm from every old hole and footprint.
2. Hammer the stick in, wood on top, upright, down to its ring. Turn the screw in clockwise with a screwdriver through its head, until a pencil just fits under the head. Never turn it back.
3. Cord in the groove, scale flat on the board. Pull **level**, 1 cm every 2 seconds. The helper films scale and a slip with the pull number, not the piece.
4. **Stop at 15 kg,** or when it comes out. Write "out", "limit", "stone" or "broke" at once. Stone or broke: do the whole round again at the end.
5. The number is the **highest one in the first 5 cm of way.** Best: somebody at home who did not watch reads the films.
6. Rounds 13 to 15: cord through the hole in the head, pull **straight up**. The screw must clearly win here. If not, it sat badly in the ground and the other pulls do not count for much.

**Safety:** glasses for both. Nobody in line with the cord, nobody leans over the piece. Cord never round the hand. White or cracked plastic: stop. Fill the holes.

| Round | First | Stick, kg | Screw, kg | Ended (stick / screw) | Round | First | Stick, kg | Screw, kg | Ended (stick / screw) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | 9 | | | | |
| 2 | | | | | 10 | | | | |
| 3 | | | | | 11 | | | | |
| 4 | | | | | 12 | | | | |
| 5 | | | | | **13 up** | | | | |
| 6 | | | | | **14 up** | | | | |
| 7 | | | | | **15 up** | | | | |
| 8 | | | | | again: ___ | | | | |

Date, time: ____________ Weather, days since rain: ____________ Soil name: ____________ Dice: __ __ __ __ __ __ Signed before the first pull: ____________

**The one sentence:** "On ____ morning(s) in one garden, a printed screw pulled level held ____ times as much as a plain stick of the same outside width and depth (95 % range ____ to ____, ____ rounds)."

<!-- behind the sheet -->

## What this can show, and what not

Calculated by `one_morning.py plan` (invented experiments, and a formula as a second way: same numbers). The scatter of one pull is not known. We assume 28 %: that is what pairs of one timber and one steel road post of others give by our sum; they are not repeated pulls of one post.

| Scatter of one pull | The 95 % range, 12 rounds | Sees a screw that holds 1.5 times as much | Sees one that holds 1.25 times | Sees 0.82 times |
|---|---|---|---|---|
| 20 % | result divided and multiplied by 1.20 | 99 % | 65 % | 55 % |
| **28 %** | **by 1.29** | **88 %** | **41 %** | **34 %** |
| 35 % | by 1.37 | 71 % | 29 % | 24 % |

- So with a result of 1.00 you would write "0.78 to 1.29". **That rules out "the screw holds half as much again". It does not prove that both are the same.** Never write "no difference". Write "no clear difference" and the range.
- It cannot tell 1.00 (the outside width counts) from 0.82 (only the core counts). That takes a third stick as thick as the core. It is on the plate (middle stick): pull it in rounds 1 to 12 too, as the garden guide says, and note it on the garden form. Decide before the first pull if you take it. It makes 12 pulls more, drawn by lot into the same rounds. The one sentence stays the screw against the thick stick. Even then 12 rounds find a difference that small only in about 1 of 3 tries (1 of 2 if your pulls scatter little).
- It says nothing about other soils, other days, other sizes, or the dart.
- Fewer than 12 rounds? With 8 the range is 1.38. With 6 it is 1.52 ([plan LESS](../after_the_drill_test/LESS.md)). Decide the number **before** you start. Do not stop because it looks good.

Calculated before the test, in settled soil: both pieces about 6 kg (stick 1.5 to 11 kg, screw 1.1 to 11 kg), ratio 1.0 (0.6 to 1.1). From `prediction.json` of the garden pull test. The plastic of the screw reaches its careful value of 15 MPa at 163 N, a little over the 15 kg stop.

## If the pulls go into a competition paper

These rules decide whether a reader can trust the result. The rules of the competition itself come on top. We have not read them for this page: check them, above all what they say about AI.

| Rule | Must | Why, or what to write if you did not keep it |
|---|---|---|
| Question, 12 rounds and the sums are fixed and signed before the first pull | **yes** | Without it, it is only a try. Say "found afterwards" |
| The die decides who goes first in each round | **yes** | Without it, drying soil or tired arms could make the result |
| New ground for every pull, 40 cm from every hole | **yes** | |
| Every pull is written down. Left out only for "stone" or "broke", written before the film is read, whole round again | **yes** | Say how many, and why |
| Show the range and the number of rounds beside the result, and all 24 pulls as a table or figure | **yes** | A ratio alone says nothing |
| Films kept | **yes** | A judge may ask |
| Somebody who did not watch reads the films, without the list of who went first | very good | Else write: "The reader knew which piece was pulled" |
| Scale checked with a known weight, before and after | very good | Else write it under limits |
| Strips, dug and undug halves, two sizes | **no** | That is the big plan. Write: "one patch, one or two days, one size" |

Write also: the person who pulls always sees the piece. Nobody can hide a screw from the hand that turns it in.

**Never** in such a paper: "proves", "the same", "in soil" without "in one garden", or a number for the dart.

## One set of pieces, one form

We use what the team of the garden pull test made: their plate, their way of pulling, their table with its seven columns, nothing added. Pull number 1 to 30 goes on the slip in the film. **The thin stick and the dart's drill come afterwards, if there is time,** in new rounds. Then stop **both** at 5 kg (drill with the nail inside). Their marks are 8 and 5 kg, and with two different stops the drill could only lose. They are a second result, not part of the one sentence.

## Do these pulls count later?

- **In the garden pull test: yes, fully.** Same pieces, same way of pulling, same table. They are rounds 1 to 12 of its pair "long screw / thick stick". Its program and ours give the same result from the same table (tried with invented numbers). They do not count for its main question, long screw against wide screw. If you go on in the afternoon, pull the other pieces in new rounds.
- **In the big plan of the paper: no.** It uses other sizes, and you will already know this result. They have two other uses. The 12 stick pulls **replace the trial day**: their scatter shows if the method is good enough. And the morning goes into the paper as its own first test, with its own range. If the big plan then finds the same, that is stronger than one bigger pile of numbers.
- The six pulls straight up stay in their own table. Do not put them into the table of the garden test.

## Sums

`python3 one_morning.py draw 3 5 1 6 2 2` makes two empty tables, `morning_level.csv` and `morning_up.csv`, in the order of pulling. Fill in soil, `kg_first_5cm`, `kg_60_to_120cm` (0, it is long out by then) and `end`. Then `python3 one_morning.py sum morning_level.csv results morning_up.csv`.

**Quicker, on the phone:** `docs/next_version/anchor_tests/results/ENTER_PULLS.html` takes the form, makes the picture and the sentences, and saves the same table. A round in which one piece reached 15 kg is counted and named, but it is not in the ratio.

By hand, for all complete rounds without a limit: x = ln(screw / stick). Mean m, standard deviation s. Range: from e^(m - 2.201 s / 3.464) to e^(m + 2.201 s / 3.464) for 12 rounds. Do this once with a calculator. It is your own check of the program.

## Before a competition

Ask first whether a test with AI help in the plan is allowed, and say what the AI did (TEACHER.md). The sentence above is yours only if you pulled, read and calculated it yourself.
