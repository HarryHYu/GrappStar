# From the form to a picture

You come in with a filled form. **Nothing here has been measured yet. The example picture shows invented numbers.**

1. Open **ENTER_PULLS.html** on the phone. It is one file and needs no internet. If the page does nothing on an iPhone, the Files app only shows a preview: open it on a laptop instead.
2. Choose the soil and the pieces of your rounds. The page starts with settled soil and thick stick, long screw, middle stick. Only two pieces today? Tap the third away.
3. Type the kg, press the return key. The page goes to the next piece and the next round by itself. "Out" is set already, tap **limit**, **stone** or **broke** if it was that. After stone or broke it goes on with a new round. The order of typing does not matter.
   **Soil of this morning, once a day:** tap that button under the note of the first pull and fill in three boxes: jar label, five rod numbers, weight of a litre. They go into the note.
4. It stops impossible numbers. It asks once about strange ones, for example 40 instead of 4.0.
5. After round 12 the page says in a box under the picture what is next: finished, stop, or 8 more rounds. It shows the two small sums behind it. For the 8 more type 41 as the round, the page goes on to 48 by itself.
   Only one hour, only the thick stick (page ONE_HOUR)? Tap **Only one hour**: pulls 81 to 87, a test of its own.
   Rounds 13 to 15: tap **straight up**. They get their own table.
6. **Send all results** (or **Save all results as a file**) when you are done: one tap, one text file with everything. Send it to yourself. At the top the page says how many pulls are kept, and how many have not left the phone yet. Every key is kept at once: the phone may lock, the browser may throw the page away, the page may be open twice. A pull that was typed only half waits for you. Still, a phone can be lost.
7. Something typed wrong? **Change** it: the old number stays visible beside it and in the note. **Remove** is only for a line typed by mistake.

**The short sand test, two mornings:** tap **sand test**, then the morning. Morning 1, rounds 1 to 6: cart turned, and locked as the first pull (round 1) and the last one (round 6, or the round in which you stop). The wooden stick at the end has its own box beside the weight of the cart. Were free wheels pulled all the same? Choose **cart free** under Piece, the page calls them round 1, 2 and 3. Older tables with free wheels in every round are still read. Morning 2, rounds 7 to 11: one scoop and the locked cart. (These numbers come out of SAND_DAY.md.) Morning 1 follows the printed order of page 12, the page offers the right piece by itself. Pulled another one? Tap it. Morning 2 has its printed order too. For the locked and the free cart type the highest kg and the kg at the end, for the scoop the highest from 60 to 120 cm. **Cart turned** has only one number, the highest on the scale. **Cart half speed** is for another day, choose it under Piece: it has the highest up to 4 cm and the highest up to 10 cm, and the second is never lower than the first. For both you stop at 6 kg because the helper is near. Type the helper's push from the dry run once: it is saved in a line above the table. Left empty, the program takes our guess, 0.7 kg. **Save the sand table** gives `sand_short.csv` for the program `sand_short.py` in `which_ground`. It never mixes with the garden table, and this page works out nothing from it.

Try **Practise with invented numbers** first. Your own numbers are not touched.

![Example with invented numbers](example_INVENTED_slide.png)

## What you see

- **Grey band:** the prediction, made before any pull. **Dots:** one for each pull. **Open triangle:** you stopped at the limit. **Black line:** the middle pull.
- **Three sentences:** what was seen, how sure, what it does not show. Use all three together.
- **The answer comes after 12 rounds, not earlier. At least 8 of them whole.** All in the same ground. Before that: no middle line, no picture, only how many rounds are pulled. Fewer than 8 whole: a third morning.
- **Do not stop early because it looks clear.** The answer counts after round 12, and once more after round 48 if you needed it. That is why the range for the long screw against the two sticks is a 97 % range.
- The ratio is worked out round by round. So it is not exactly one middle divided by the other.
- A round in which one piece reached its stop number is not in the ratio. The page says how many there were. Look at them by hand.

The **two scoops** have their own plates and sheets. Like a plough each needs two numbers: the first 5 cm, and 60 to 120 cm. Stop the light scoop at 5 kg, the one scoop at 7 kg. **The scoops are anchors for dry sand only.** In garden soil their team expects them to skate (simulated with published hardness values, not measured in this garden). A scoop digs in or it skates over the ground. If the dots fall into two groups, say both and do not use the middle.

## From the saved table to the finished result, one command

**After a real test: `python3 scripts/after_a_test.py FILE`,** from the top folder of the project. It takes the file with the name the phone gave it, says five plain sentences for each test, keeps the file and writes the report table, the plan and lines for your logbook. `--undo` takes it back. [What it does](../../../../scripts/AFTER_A_TEST.md).

Only the garden result, without keeping anything:

`python3 ../first_numbers/from_phone.py my_pulls.csv` says in plain words what it left out, and makes the table, the figure and the sentences you may write. Open the RESULT.html it names. You may give it several files at once, in any order and with the names the phone gave them: the pulls straight up, and the one text file of all other tests (the button **Send all results** of `testkit/enter.html`). For the small tests it says one sentence each, what it means and what you do next: `../first_numbers/README.md`. The sentences for each kind of garden, and the ones never to write: `../first_numbers/SENTENCES.pdf`.

## On a laptop

`python3 results.py my_pulls.csv --up my_pulls_up.csv` makes the same picture in three sizes (slide, A4, phone) and the same sentences. Another pair: `--pair "long screw/wide screw"`. The full report: `python3 ../analyse.py my_pulls.csv`.

## For whoever changes it

`page.html`, `app.js` (screens) and `core.js` (sums, words, picture) become one file with `python3 build.py`. `results.py` uses `../analyse.py` unchanged. The list of pieces and all predictions are copied from there. After any change there or here: `python3 build.py`, then `python3 test_results.py`. It compares page and python on 411 invented tables, word for word, and plays the student on a phone. `node kill_test.js` kills the page 60 times, opens it twice and looks at it in the sun.
