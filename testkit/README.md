# Test kit: real numbers in one weekend

**What can I test today?** Open [`today.html`](today.html) on the phone: four taps and it shows one test. **Tapped on GitHub, a `.html` page shows only its code:** ask in the chat to be sent the file and open that, or read the PDF sheet beside it.

Ten small tests, three of them (T0, T7, T9) only with things found at home, to put measured numbers next to the calculated ones of [GrappStar](../README.md), a rover that should pull itself out with a thrown anchor.

- **State:** **nobody has done these tests yet.** Every number of the project is still calculated or guessed.
- **You need:** luggage scale, kitchen scale, bottles, tape measure, phone, bucket, a wooden stick. Nothing has to be bought.
- **Begin without any machine:** [are scale and phone right?](protocols/T0_check_tools.md), then [the stick test](protocols/T9_stick.md).
- **Also here:** sheets to print, and a program that compares your numbers with the predictions.

## What is in here

| File | What for |
|---|---|
| [`protocols/ALL_SHEETS.pdf`](protocols/ALL_SHEETS.pdf) | all ten tests to print, both sides: front what to do, back the table for your pen |
| `protocols/T0...T9` | the same one by one, as PDF and as text |
| S1 to S9 | the small tests. Only in `enter.html` and `analyse.py`. Their paper sheets stand elsewhere, see below |
| `enter.html` | page for the phone, one file, no internet needed. It leads through every try, has the stopwatch, shows at once how your numbers compare with the prediction, and keeps everything |
| [`film_reader/`](film_reader/) | a program that reads the kilos off the film of a pull, and the printed board for it (`FILM_BOARD.pdf`, page 2: how to). By eye stays the rule until 10 real films were compared. Tried only on made-up films: `RESULTS.md` there. By eye on the phone: [`by_eye.html`](film_reader/by_eye.html) picks the moments, you type the numbers |
| [`drive_back/`](drive_back/) | does a dug-in radio toy car drive back out by itself? Ten tries, no scale, a counter for the phone. **A first hint in ten minutes** |
| [`stuck_car/`](stuck_car/) | what pull frees it: backwards in its own track, forwards, wheels blocked. A luggage or kitchen scale |
| [`classroom/`](classroom/) | a small rover with a hand winch, an anchor, a high and a low hole for the rope: nine printed parts, no screws, no glue, one lesson with answers. Not printed yet |
| [`hour/`](hour/hour.html) | ten pulls on the kitchen table, about an hour: does the pull that tips a toy car go down with the string height as the lever rule says? One page for the phone, it says holds, wrong or open only after the last pull |
| [`check_me/`](check_me/README.md) | for a friend or teacher: put in a filled table of drive back, tow test, ten pulls, science fair, classroom or T2; it says which rows to ask about, and how to repeat the test in five lines. A phone page and a program |
| [`car_film/`](car_film/README.md) | film a toy car from the side; a program reads how fast the wheel turns and how fast the car moves, and when the alarm should call. On the phone: [`car_film.html`](car_film/car_film.html). Tried on drawn films only |
| [`fair/`](fair/) | a science fair experiment for one student in two evenings: which small card anchor holds most in salt, 54 pulls, forecast before the first pull, logbook, risk sheet, a program that says holds, wrong or open. Its numbers are calculated and wait in a sheet to open after the forecast |
| [`push_test/`](push_test/) | how hard are the first 5 cm of the ground? One blunt stick, one kitchen scale, 15 minutes. It decides whether the drills can bite there. One page to print, one page for the phone |
| [`tip_test/`](tip_test/) | how high may the rope be before a pulled rover tips up? A toy car, a cardboard mast and a bottle of water on the kitchen table, 15 minutes |
| [`speak/`](speak/speak.html) | speaking helper for the phone: paste a text, it runs next to the camera; cards to learn it by heart; questions with answers |
| [`desk_model/`](desk_model/) | a small model to hold in the hand, 13 printed parts, no spring, no motor. It throws nothing and measures nothing: for talks and for the desk |
| [`templates/`](templates/) | empty CSV tables, if you like a spreadsheet better. `COLUMNS.md` explains every column |
| [`data/`](data/) | here go the real numbers, and nothing else |
| [`analyse.py`](analyse.py) | does the sums, compares with the prediction, fills tables 11.4 and 11.5 of the report, draws figures |
| `tests/` | checks of the program. The numbers in `tests/made_up` are invented. Never use them |

## Which test first

In this order. The times are guesses, nobody has done the tests yet.

| Test | Question | Time | Possible now? |
|---|---|---|---|
| [drive_back](drive_back/) | Does a dug-in toy car back out by itself? | 10 minutes | **yes, today** |
| [T0](protocols/T0_check_tools.md) | Are scale and phone right? | 1 hour | **yes, today** |
| [T8](protocols/T8_springs.md) | How stiff are the springs? | 1.5 hours | **no, only after a yes from the police** |
| [T7](protocols/T7_soil.md) | What soil is it? | 1 hour a soil, the jar stands 2 days | **yes, today** |
| [T9](protocols/T9_stick.md) | How strong is the soil? A stick and a scale | half an hour a soil | yes, once the plans of cables and pipes are there: it goes 10 cm deep |
| [T1](protocols/T1_drill_bite.md) part A | Does one drill bite? | 45 minutes a soil | when a drill sits on its motor and arm, and the small supply board is set to 8.0 V. Not before both competitions are handed in |
| [T1](protocols/T1_drill_bite.md) part B | Does the whole dart drill in? | 1 hour a soil | when the strong black dart is wired and has passed its bench test. **Never a battery cell in the plastic (PLA) dart** |
| [T2](protocols/T2_pull_out.md) | How hard can you pull? Dart against plough, in dry sand also against the scoop | 2 hours a soil, 3 in dry sand, 1 hour for the films | same, and the printed plough. **PLA only up to 4 kg.** Enough for sand and a dug bed, not for settled soil |
| [T3](protocols/T3_righting.md) | Does it turn upright? | 1.5 hours | same, laid down by hand |
| [T6](protocols/T6_winch.md) part A | What does the winch lift by hand? | half an hour | when the winch of the launcher is built |
| [T6](protocols/T6_winch.md) parts B and C | How fast, and what does the current say? | 2.5 hours | motor side built and bench tested. C needs springs, so also the answer about the law |
| [T4](protocols/T4_distance.md) and [T5](protocols/T5_speed.md) | How far, how fast? | 2 hours, and 1 hour for the films | launcher built, its tests without springs passed, written answer about the law, an adult there. The strong black parts are in: no spring on the plain ones |

**Not possible in PLA:** pulls over 4 kg, so the full number in settled soil, and **every shot, also with one spring**. Both need the strong black parts.

## The small tests

| Test | Question | Paper sheet | What the page says at the end |
|---|---|---|---|
| S1 | Kitchen table: which small anchor digs in? | `docs/next_version/table_test/TABLE_TEST_SHEET.pdf` | for each piece: digs in, digs too little, slides, or too few pulls (under 3) |
| S2 | Does one drill pull itself in, turned by hand? | `docs/next_version/drill_bite/BITE_TEST.pdf` | which door of `docs/report/after_the_drill_test`: YES, HALF or NO, or too few tries |
| S3 | Three small screws by hand: do they hold what your rover needs? | `docs/next_version/set_before/TEST_SHEET.pdf`, part 1 | print the slide, try the long point, or stop. Asks for the weight of the rover first |
| S4 | Does the hand winch pull the stuck cart out? | `docs/next_version/winch_rescue/WINCH_RESCUE.pdf` | it works, it does not, five more pulls, or first cure the hand that pushes the cart |
| S5 | The first hour: how deep does the small screw go, does it hold? | `docs/next_version/set_before/machine/FIRST_HOUR.pdf` | twelve tries in the order of the sheet, then ten more with the push that held, then go on or drop it |
| S6 | How does the scoop land? Ten drops from 1 m | `docs/next_version/one_scoop/TEST_SHEET.pdf`, test 1 | passed, dead, or ten more |
| S7 | Wheel test at the table | `docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf` | in whole rounds: turning helps, does not, or eight more |
| S8 | Ribs on the wheels: does the cart come farther? | `docs/next_version/wheels_first/rib_ring/RIB_RING.pdf`, part 3 | in whole pairs: they help, a good sign, or we were wrong |
| S9 | Does the small scoop bite? | `docs/next_version/which_way/DOES_IT_DIG_IN.pdf` | only line B, laid down by hand, decides: print the big one or not. It ends at 8 bites or at 3 misses. Lines A and C are for fun |

- **S2 has three tries turned the wrong way,** like the paper sheet, and always goes on to 40 turns. Door YES counts only if the right way gets at least 1 cm deeper: else the hand did it, not the thread. **S3:** push and mark belong together: 0.6 kg and 1.8 kg for a 2 kg rover, 0.9 and 2.5 for 3 kg, 1.5 and 4 for 5 kg. A line without a rover counts as 5 kg, because the older page said 1.5 kg of push. The long point is a second chance, so all 3 have to hold.
- **Only on paper:** the thin rod (How hard is the ground), pulling the drill where it stands, and the five pulls of the big scoop outside a sand morning.
- **When something goes wrong** (cord slips, two numbers, rain, a screw that turns on the spot): one short rule each stands on the page of the test.
- **Your guess comes first.** Before the first try of every kind the page asks what you think. Only then it shows our prediction. The same in T2 and T9.
- A number outside the expected range is asked once. If it is true, press again.
- Dirty or wet hands: the screen stays on during a try where the phone allows it, a double tap does not press the next screen, and Back is also at the bottom for the thumb. **None of this was tried on a real phone.**
- No net in the garden: open the page at home and leave it open. As a file it needs no net at all.
- **Nothing gets lost** when the phone locks, throws the page away, or two pages are open: every key is kept at once, half tries too, and a running clock goes on. A number that was put right on one page is not written over by the other. Tested by killing the page 60 times in a computer browser, **not on a real phone**.
- **Send all results** on the first page: one tap, one text file for reading and for the program. Where a phone cannot send, it saves the file or copies the text.
- The limits between "digs", "digs too little" and "slides" are guesses. They stand in `SMALL` of `analyse.py`, beside the predictions.
- The garden pull test and the sand test with the cart have their own page, `docs/next_version/anchor_tests/results/ENTER_PULLS.html`.

## The predictions, fixed before the first pull

| Ground | The dart should hold (number 1 of T2) | The stick of T9 should hold |
|---|---|---|
| dug bed | 17 N, likely 10 to 28 N (1.7 kg) | 31 N, likely 9 to 55 N |
| settled moist soil | 38 N, likely 20 to 60 N (3.9 kg) | 90 N, likely 21 to 165 N |
| dry sand | 6 N, likely 3 to 14 N (0.6 kg) | 7 N, likely 3 to 16 N |
| damp sand | 14 N, likely 8 to 25 N (1.4 kg) | 33 N, likely 9 to 63 N |
| hard lawn | no single number, 10 to 60 N, the drills may stop half way | 230 N, likely 45 to 420 N (stop at 15 kg) |
| dry hard ground, gravel | no number, the drills may not bite | no number |

**Calculated, never tested. The hold counts only if the drills get into the ground, and the first 2 cm are the open question. In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested. With that guess, in freshly dug beds it is 31 to 71 of 100, in damp sands 86 to 100, by two sums. All with the leg out in front and the rope loose. The program does not swing the leg out yet: with it as it is, 2 to 8 of 100 settled soils. The 38 N are for drills about 5 cm deep. Where they really stop, even with a gentle pull while drilling, only 6 to 8 of 100 settled soils hold that much, 14 to 42 if the top 2 cm are firm. (Corrected on 24 December with turning tests by others.) A test of 20 minutes by hand decides it.** (`docs/next_version/soil_hardness/HARDNESS.md` and `docs/review/attack_dart/SOIL_SECOND_OPINION.md`.) So T1 comes before T2. In T2 a dart that does not get in counts as 0, also in the main question.

These results would prove the sums wrong: a dug bed over 35 N, settled soil under 20 N, dry sand 16 N or more. `analyse.py` says so by itself. A wrong prediction is a good result too. Do not change the prediction afterwards.

The stick column was made wider on 24 December 2026, before anybody pulled anything. Two formulas for a stick differ by four times. Tests by others on about 20 concrete posts of the same proportions fit the higher one, but a garden is not their ground. Steel tines of others, 15 cm deep, fit the lower one (docs/next_version/anchor_tests/LOW_END.md).

**What the stick can tell:** which soil is stronger, how much a day or rain changes, and whether your ground is far from what we assumed. **What it cannot tell:** the number for the dart. The dart may hold a quarter of the stick or one and a half times the stick, and that is wider than the dart's own column above. After 5 or more pulls with both in the same soil you have your own ratio. Use that one.

**T1 part B: 15 tries with a slack rope and 15 with a gentle pull,** changed from 10 on 24 December 2026, before the first try. With 10 each a difference of 30 against 85 of 100 is missed nearly half of the time (`docs/review/peer_review/REVIEW.md`, point 8).

## Two numbers for every pull of T2

A plough holds little at first and most after a long drag. The dart holds most in the first centimetres. A single number at one point of the way would be unfair to one of them. So every film gives two numbers:

- **Number 1:** the highest pull before the anchor had moved 5 cm.
- **Number 2:** the highest pull until it had moved 120 cm, came out, or reached your limit.

**Why 120 cm (changed on 24 December 2026, before the first pull).** The 2025 team first dragged its plough 60 cm so that it dug itself in. Only then did it measure, over up to 60 cm more. Our first rule stopped at 60 cm, and its main question counted only the first 5 cm. A plough could not win that. Their number is the highest force of each pull, not a mean over the way, and so is ours. We take the highest of the whole 120 cm for both anchors, so one rule fits both. For the plough that is never less than the highest between 60 and 120 cm, which is what they measured. Now each anchor gets its best pull, and number 1 stands beside it: a rover pays for a long drag with rope and with its place.

The anchor to compare with is the printed plough in `docs/next_version/tests` (three parts: body, lid, arm). Plastic and screws are about 190 g by calculation, so 65 to 70 g of coins go into its point. Weigh it. It may differ from the dart by 5 g at most. The weekend test in that folder fills the same plough to 500 g. Empty it before T2: here it has to weigh the same as the dart. That test also finds the best hole for its arm. Not done yet? Take 25, and never change it during T2. It is our own plough, not the published one.

`analyse.py` compares dart and plough once for each number:

- It uses a rank test (Mann-Whitney). The test only asks which pull is higher. So a pull that ended at the limit needs no guess.
- All pulls that ended at the limit share the top place. If the two limits were different, the lower one counts for both.
- All tries without a pull (never went in, arms not down) count as 0 and share the last place.
- A difference counts as clear when p is under 0.05. p is the chance to see a difference like this by luck alone.
- **Main question 1, chosen before the first pull: number 2 in settled moist soil, dart against plough, with the strong dart.** The plastic dart stops at 4 kg, that is where the best guess lies, so it can only give a first look.
- **Main question 2, added on 24 December 2026, before the first pull: number 2 in loose dry sand** (above the tide line or in a sandpit, it runs through the fingers), **dart against plough and dart against scoop.** Same rule: the highest force over 0 to 120 cm. We say "the dart's drills hold most" only if they beat both.
- Everything else is a side result.
- "No clear difference" does not mean that both are equally good. And a winner in one soil says nothing about another soil.

**Why a second main question.** We collected 22 cases of stuck robots and rovers (`docs/next_version/which_ground/WHICH_GROUND.md`). All 8 from space, dunes and sand tests sat in loose sand or loose Moon soil. None of the 14 others did. The machine is meant for the first kind, so it has to be tested there. Question 1 is unchanged, and **both answers are reported, whatever comes out.** So nobody can say that we moved the goal. These are cases we found, not a count of what happens.

**What we expect in dry sand, written down before the first pull: the dart loses.** Our sums give it 0.6 kg (0.3 to 1.4), and only if the drills get in. They give the one scoop 5.5 kg (3 to 7, where it has to stop) between 60 and 120 cm. **Beside the plastic dart all of them stop at 4 kg, the plough at 3, so most scoop pulls should end at the stop.** That still answers the question if the dart holds less than 3 kg. The published plough of 250 g held 7.6 kg there on average, measured by its makers. For our own plough there is no sum. The scoop is pulled as it is, about 140 g with its coins, not filled up to the mass of the dart. So if it wins, it wins with less weight. If it loses, that is no proof against a bigger one. *Changed on 24 December 2026, before any pull: the one scoop instead of the light scoop. It is the piece that is printed anyway, and its arm is stronger.*

The sand has to be loose and dry, at least 18 cm deep, in a free lane for each pull. The program compares the dart with each of the others. It does not compare plough and scoop.

Files from the old sheet have one number only. The program still reads them. That number counts as number 2, and as number 1 too if the anchor never moved more than 5 cm.

## A weekend without the dart (possible now)

1. **Friday evening:** jars for two or three soils (T7), scale and phone (T0).
2. **Saturday:** T9 and the rest of T7 in every soil you have. A drill on its motor, and the supply board set to 8.0 V? Then T1 part A beside it.
3. **Sunday:** T9 once more in the same soils, that shows how much a day changes. Read the jars. Type in, run the program.

Then you have measured soils, and you know which one is strongest. Put these files into the project before the first pull with the dart. The date then shows that the prediction came first.

## A weekend with the dart (wired and bench tested)

1. **Friday evening:** jars, T0, charge both batteries, print the sheets, weigh the dart and fill the plough to the same mass.
2. **Saturday, soil 1, the dug bed:** T7, 5 stick pulls, T1 part B, T2, 5 stick pulls. Every dart that is well drilled in after T1 can be pulled for T2 at once, that saves an hour. After it T3 on the same bed.
3. **Sunday, soil 2, sand:** the same without T3. Dry the soil in the oven, read the jars, type in, run the program.

Too much for one weekend? Leave out the side rows of T2 first, then T3. Never do the dart one weekend and the plough the next. Never leave out T0, T7 and T9: without them nobody can repeat your pulls.

## Safety that counts for every test

- **Both arms of the dart fully down on their stops before anybody pulls harder than half a kilo.** Else the pull lands on the small gear of the arm motor.
- The scoop: the same limit as the dart, and never over 7 kg.
- PLA dart: never over 4 kg. Strong dart: never over 4 kg too, with its drills in the ground: the drill's sleeve is thin. The plough in sand: never over 3 kg.
- **First the hang test with one spare arm (10 minutes, testkit/hang_test). Until a black arm has held 6 litres: stop at 2.5 kg with the black dart, 2 kg with the plastic one. Calculated, nothing broken yet.**
- Never stand in line with a rope that is pulled. In T2 the cord goes round a stake and you pull from the side. Glasses for springs and sticks.
- No spring on the launcher before the written answer about the law and an adult beside you.

## Type the numbers in

Open `enter.html` on the phone or on a laptop. Choose a test, press the big button at the bottom, and do what it says: one try after the other, one question a screen.

- **Dart against plough:** the page draws the order by lot, in small groups with two of each. It keeps that order. It shows only the next one, so nobody can pick. Every try gets its own spot.
- **After every try** you see all your numbers beside the prediction, how many are still missing, and one plain sentence. The sums are the same as in `analyse.py`. A test holds one against the other.
- **Nothing can be deleted.** A spoiled try gets a reason, stays in the list and is not counted. The page writes down if it was marked before or after the number was seen. **Every answer is worked out with and without the spoiled tries. If they disagree, page and program say "open".** A typing mistake can be put right. The old number stays beside the new one, with day and time.
- **Results** is one sheet with everything measured so far: photograph it, or copy it as text for the logbook. The check code belongs to exactly these numbers. Write it into the logbook. `analyse.py` works it out again and says so if somebody changed the file.
- **Paste it into a chat** if you like. Both the page and `analyse.py` find the numbers again, also with words round them. For `analyse.py` save the chat text as a .txt file in `data/`.
- **Copy** gives everything as one text (JSON) or one test as a table (CSV). Do that every evening and put it into `data/`. Two phones? Put both texts into `data/`, or read one into the other.
- **Practice** has its own numbers. They stay up to three hours if the phone throws the page away. They cannot be copied, and they are gone when you end it.

The numbers stay in that browser. If the page cannot keep them, it says so at the top: then copy before you close it. On an iPhone a page opened from the Files app may show up but not work. Then use a laptop, or open the page from a website.

## Do the sums

Once, from the top folder of the project (Python 3.12 or 3.13):

```
(cd kedge && python3 -m venv .venv)
kedge/.venv/bin/python -m pip install -r testkit/requirements.txt
```

```
python3 testkit/analyse.py                     tables, needs numpy
kedge/.venv/bin/python testkit/analyse.py      tables and figures
```

It writes `testkit/results/RESULTS.md`. Read "Look at these" first: there it names every line that it could not use.

## What makes it good enough to publish

- Every try is written down, also the bad ones. A try left out has a reason.
- The number of tries was fixed before. Nobody stops early because it looks good.
- A coin, or the draw of the phone page, decides which anchor comes next.
- The prediction was there before the first pull.
- Raw files, films and soil sheets are kept and shown.
- The text says what was not tested: other soils, slopes, rain, roots.

## For whoever changes the kit

Words: `protocols/*.md` above the mark. Columns: `schema.json`. Paper tables: `tools/make_sheets.py`. Phone page: `tools/enter_page.html` (frame and look), `enter_words.js` (steps and questions), `enter_sums.js` (the sums of `analyse.py`), `enter_app.js` (screens). `make_sheets.py` puts them into one file. Changed a sum in `analyse.py`? Change it in `enter_sums.js` too. The test finds every difference. Then:

```
kedge/.venv/bin/python testkit/tools/make_sheets.py
# the .js tests need Node 20 or newer and, once: npm install playwright && npx playwright install chromium
cd testkit && ../kedge/.venv/bin/python -m pytest -q tests
node testkit/tests/enter_sums_test.js          the sums of the page against analyse.py
node testkit/tests/enter_app_test.js           two whole T2 and T9 as on a phone, and in a locked frame
node testkit/tests/enter_page_test.js          all other steps, wrong numbers, files
node testkit/tests/kill_test.js                kills the page at 60 random presses, two pages, clock, sending, contrast and size of buttons
node testkit/tests/small_tests_test.js         the small tests S1 to S9: every verdict, the phone locked, the way through a chat
node testkit/tests/lose_test.js                 can a morning get lost? Both phone pages: tab closed, no net, site data gone, store full or refused, in a frame, a new page online, two phones
```

The predictions stand in `MODEL` at the top of `analyse.py`. A test checks that the sheets say the same.
