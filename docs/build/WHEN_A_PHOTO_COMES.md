# When a photo of a filled page comes

For the AI session that gets it. The student only sends the photo. You read, ask once, type, run one command, and tell. **How long, how many questions: [ANSWERS.md](answers/ANSWERS.md), "How to answer": three short lines, 45 words, one question mark.** This page says what goes into them. **A photo of a print, on the plate or in the hand, has no numbers: go to 10.**

**Nothing on the photo can be read?** Unreadable is not empty. Name the page you recognise, ask for two new photos (top half, bottom half, at the window, no flash, phone still), and nothing else.

**A page from last week, or older?** It counts like a new one. The day of the test goes into `--day`, not today; no day on it: that is the question. Then the next step comes from today: `python3 scripts/after_a_test.py --state`, ONE STEP TODAY. A test that the plan does not have yet, or an older print of the page: take the numbers all the same, ask for a photo of the page, no result from loose numbers.

**A film comes, without a word?** Page 4 and TODAY ask for it. Say in one line what you see, ask for the push (150 g or 1 kg), then for the mm on page 4 and a photo of that page. The number they write counts. Yours from the film is only a second witness, say it after theirs. Films of pulls: `testkit/film_reader` or a person without the form, not you in the chat.

**1. Which page?** Title and page number say it. The pages: `docs/build/thin/THIN_FOLDER.pdf`, the motor: `docs/build/one_motor/ONE_MOTOR.pdf`.

| Page | Table | Outside this it cannot be |
|---|---|---|
| 4, drill by hand | `drill` | 0 to 103 mm, 0 to 3.5 kg, whole mm |
| 6, the drill again | `drill_again`, only these lines, the first visit stays. After "too dry to say": `drill_watered` | the same |
| the nail, long sheet How_hard_is_the_ground (out of the plan since 24 December, page 6 has no boxes for it any more) | the program of the sheet: `docs/next_version/soil_hardness/predict.py`, table like `nail_readings_example.csv` there. It needs scipy. **The table wants the weight of scale and board in grams (`own_g`). The program judges the whole dart, all the way in: do not answer the single drill with it. For the drill the sum on the sheet counts, and the drill decides, the rod says why** | 0 to 4.5 kg |
| "The first hour", the small red screw, front and back | `small_screw`. The ground on the page must be settled, not dug: a dug bed or sand is another test, then say so and do not send it through the door | 0 to 11 cm, 0 to 3 kg and "3+", turning 0 to 500 g |
| 8, garden form | `garden`, day two `garden_two` | 0 to 15 kg |
| 9, does the small scoop bite | `drops` | Y, N or empty. A line that ends at 8 Y or at 3 N is finished |
| "Wheel test 1", the small cart in salt | `salt` | 5 to 650 g |
| 12, sand morning: L first, six T, L last, one S (wooden stick) | `sand`. An older print with three pulls in a round: `sand_old` | locked, free 0 to 15 kg, turned and stick 0 to 6 |
| "Sand test, morning 1", 8 pulls and the stick | `sand_long`. An older print, 18 pulls: `sand_long_old` | cart 0 to 15 kg, turned 0 to 6 |
| "Only one hour in the garden", the thick stick, slips 81 to 87 | `onehour` | 0 to 15 kg |
| Second sand morning, the scoop | `scoop_morning` | scoop 0 to 7 kg, cart 0 to 15 |
| One motor, step 0 | `motor` | 10 to 400 mA |
| "How well does the webcam see?" (EYE_TEST) | `eye`, see 8 | -5 to 60 cm, light 0 to 255 |
| "Slip, live" (SLIP_EVENING) | the program's own table, see 8 | slip about -100 to 150 % |

**2. Good enough?** Can you read the small print beside the boxes ("out limit broke", the slip numbers), and tell a written 1 from a 4, a 3 from a 9? No, or more than 3 boxes in 10 would get a "?": ask at once for a new photo, not box by box. **Blur is the worst:** 19 of 22 wrong readings of the second trial came from two blurred photos. A shadow, a fold or a wet spot under which you can still read is no reason. The message: *"Too blurred for me. Paper flat at the window, no flash, phone straight above, your hand's shadow off it. One photo of the whole page, one close one of only the table. Tap on the numbers, wait till they are sharp."*

**Then read twice.** Turn the picture straight, cut it into strips, enlarge. Write down every box, an empty one as "empty". Then read all again from new, larger cuts, last box first. Say what you see, not what you remember. Compare the two lists, and each number with the other tries in its row and with its tick. Several photos of one page: take each box from the photo that shows it best, a thumb on one is no reason to ask.

**3. The traps of handwriting.**

- **1 and 7.** In our rehearsal the only wrong numbers that slipped through were three 7s read as 1. Compare with a sure 7 and a sure 1 of the same hand (slip numbers, date). None on the page, or it fits neither? Ask, also if one of the two "makes more sense".
- **5 and 6 are the worst pair:** five of the eight wrong numbers that slipped through on 24 December were a 5 read as 6. A quick 5 closes its belly. Look at the top left: a flat roof or a corner = 5, one bent line without a corner = 6. Compare with a sure 5 and a sure 6 of the same hand. Any doubt: ask, and write both ("35 or 36?").
- **A number above a crossed-out one** is small and squeezed: enlarge it alone, three times. **One digit written over another:** always ask, the darker one is not surely the last one. Never let the reader's strip or the neighbours decide it.
- **The comma** hides in the foot of a digit or in the printed line. A trace of it is enough. No trace, and the number is ten times its neighbours: a "?" behind it in the list you read back.
- **Y and N** on page 9: a tick or a cross is neither, ask. A Y, but the scoop lay on its hoop? By the rule of the page that is an N: ask how it lay, type N, put their Y into the note, and tell them.

**4. Ask back, never repair:** two readings that differ; anything under a finger or in a blot; an empty box beside a filled one (all kg boxes of page 4 empty: ask once if they pulled at all, but only when the mm lines are full; no answer to that part: leave them empty, do not ask again); a tick between two rows; a number that cannot be (52 kg for 5,2; 66 kg, perhaps newtons; 0,31 g; 0,096 mA).

A whole line of page 4 empty in ordinary ground? No question: give the table as it is, the program says which lines are missing. **Tell them one, not all:** the flat line first, then the wrong way round, 1 kg last. It may be the same day when they want to go on.

Do not ask about a crossed-out number with a clear new one, "going" without a tick (that is a no), unused lines, a stone without kilos.

**Sums on the page that must fit.** They find a wrong reading, they do not repair it. Page 4 and 6: over 20 mm and no "going", or under 10 mm with it: look again. Page 8: form and strip, slip by slip (both alike proves nothing on a blurred photo: 3.9 was read as 3.3 on both. Form "out", strip "j" or "s": no question, the strip counts, the round is not whole). Page 9: count the Y, compare with "how many Y". Page 11: the middle one is one of the three, D and S and the push fit the printed table. Page 12: T, middle one, and the sum. Does not fit: read both boxes again, then ask. The student may have worked it out wrong: the single pulls count.

**Then read every number back, always, also when you are sure.** No sum finds a 35 read as 36. One line for each row of the page, in its order, a "?" behind each doubtful one: *"I read, 150 g leaning: 35? 24 31. Wrong way: 5 6 4. ... Lay the page beside it. Which one is wrong?"* Only after "all right" the command without `--look`. This message may be longer than three lines.

**All in one short message,** with one picture of the doubtful boxes, cut out and numbered: "I can read all but these three. What did the scale show? You do not know any more? Then say so, that is fine." Never write the number you expect. Hidden on every photo: ask for a new one. No day on the page: ask for it here too.

**The drill page, first box:** the student's own guess goes into the line `# own guess, how many of 3 go in:`. Bed or bucket and its day: the next line, not into the notes of nine tries. Every try with 1 kg under 1 cm, also in loose soil? Ask once: how many dents, turned which way, is the point whole? The answer goes into the line for it, then the program does not ask again.

**What comes beside the page.** Garden and sand: what did the scale show with 2 litres of water, and in which letters? A photo of the scale counts as told. A printed "kg" beside the box proves nothing. Put it into the line `# two litres showed:` (2.0 kg, 4.4 lb). The command changes pounds and newtons, you never do. The unit changed in the middle (scale off and on again)? Write the letters behind each number that shows them: `17.2 lb`. Not told: ask, all numbers hang on it. **Not kg? Ask also: are the numbers on the page as the scale showed them, or already changed?** Already changed: write `4.4 lb, already kg`. The weight of the cart: on which scale?

**Pages 8 and 12: the boxes stand in the order of pulling, not piece by piece.** Read the word or letter in each box (THICK, LONG, MIDDLE; L, F, T) and type the kilos in that line. The empty tables of both pages go in the same order as the boxes, with the slip number in the note: compare it. Page 12 has no "out" to circle: "limit" only where the word stands, a pull at the stop number without it: ask, all others out. Page 8 has a strip for the film reader: compare it with the form, two numbers that differ: ask. The strip is empty: take the kilos of the form. "j" or "s" on the strip: stone, "x": other. A round with "void" ticked was done again: its new kilos stand in a row "again".

**Drill, the column wet.** The ground 8 cm deep: dry, moist, soaked (the page says wet) or watered, for each line. Not on the page? Leave it empty; if 1 kg did not get the drill in, the program asks once, then type the same table with the word in it. Both grounds dry is never a door NO: one spot gets water, and the three new tries go into the table `drill_watered`.

**Sand, the lines above the table.** Four of them can turn the answer round: 2 litres, cart and load, dry down to, the helper's push. One is empty: ask the same evening, the program gives no answer before that. Asked, and nobody knows: write `not measured`, then the numbers count with that remark. Page 11 (dry run) on the photo? Type its D and S, the middle ones, into `# dry run D and S kg:`. The program works out the push itself. Without them the push of the page counts as it stands. Helper's push empty: ask, never put 0.7 there; forgotten: write `not measured`. The page says "0.7" and "guess" beside it: write `0.7 guess`, the program then says so. Damp below 5 cm: write 5 at "dry and loose down to", also if the page says loose to 20. Damp above 18 cm: the whole morning is done anew, do not ask for missing rounds, push or weight. A pull over the stop: ask what happened, then "sure" in its note. A forgotten pull: number and end stay empty. A round not whole: ask if they can go again; no: the line `# ended: dry sand` (in the garden the name of that ground). The pulls stay, but there is no answer, with one exception: exactly 5 of the 6 cart rounds count when the morning was over (10 o'clock, rain, something broke). Ask for the reason. "It looks clear already" is none, then no line. A sentence like "stick 2 wobbled": the pull stays in, the words go into its note, in quotes: `"slip 2, wobbled"`. Slip 2 or the middle stick? Ask. Names of films: note of the first pull. Order, own guess, last rain: a line with # at the top, never ask.

**Page 12, a turned pull marked "slow" and pulled once more:** the second number goes into the line, into its note `first try too slow: 2.1`. **The same page twice?** Several photos of one page are one table. Ask when you are not sure that it is another morning: day two in the garden has the rounds 7 to 12. A round done again: three more lines, the same number, the word "again" in the note, also when it comes a day later. Something that counts for the whole morning ("letters of round 4 unknown"): a line `# note: ...` above the table, it reaches the facts page and the logbook page.

**5. Type and run.** A fresh computer first needs `python3 -m pip install numpy scipy matplotlib pillow`, else the command stops. Points, not commas. An open box stays empty, "asked" goes into the note until the answer is in. A number nobody knows stays empty for good.

    python3 scripts/after_a_test.py --empty drill > typed.csv              then fill it in
    python3 scripts/after_a_test.py --look typed.csv --day 2027-01-03      writes nothing. Does it fit the photo?
    python3 scripts/after_a_test.py typed.csv --pdf --day 2027-01-03       the day of the test, not of the photo

The last line only when every answer is in. A test that is not finished may be given too, the longer table takes its place later (`--replace` only when a number changes). A note with a comma stands in quotes. Nothing to ask? Run it at once. Two days on one page: give the first, write the second into the notes (page 4: into its line). The next visit: fill in the same table further and give it again. Wheel sizes and load go into a note. The photo stays out of the project: it may show a face or a name.

**6. Tell the student.** The command begins with three lines for the student. Send them as they are when the test is finished; not finished: only what is missing, in your three lines. With the picture "Is it normal?" once the garden has its 12 rounds, at least 8 of them whole, not before. After a garden morning a block "TWO MINUTES, TWO PEOPLE" follows, the kilos by slip number to read against the strip: send it too, no program can find two swapped slips. After the drill and the ten drops a block "TONIGHT, ABOUT 10 MINUTES" follows: send that too. Add one of its questions. A PDF that could not be made changes nothing in the facts. Say which numbers were left out. Still open boxes? No result yet, also if `--look` shows one. Too few rounds or tries? Say only how many are missing. The command says "LOOK TWICE" at a number? Pass that on too: ask what the film shows, never call the number wrong, never take it out. The student wrote "wait with the result until I write ready" (evening page after the sand)? Ask your questions, but hold the result back until then. After the sand: the block "Numbers for the letter" is ready to copy. A line that begins with NOT READY does not go into the letter: say why, the reason stands in it. A stop number on the motor page counts only after a GO. A no is a result: say it as calmly as a yes.

**7. What changes.** The command writes the page FACTS.html and says where it lies (what they may use now with the word **measured**, what not yet, the picture, the logbook line, the plan) and a table in the report. By hand: the line it names under "FOR THE CHAT", if there is one: read it first, change it only if this test makes it untrue. The drill changes the plan: name that one page, YES, HALF or NO, and from now on that way through the calendar. The first sand morning says if the scoop morning stays, a damp one leaves it open. When they can go again is for the calendar page. "Done" on the morning page lives in the student's phone, only they can tap it. The command also writes LOGBOOK_FACTS.html, one page of facts for each test. Send it the day after, never fill its boxes, not even as an example: a judge wants the student's own words. Then save to git and say so.

**8. The webcam page (EYE_TEST), another way.** The Jetson has written every push into a table already. So first ask: "Type `python3 ~/GrappStar/jetson_smart/start.py ruler --read` and send me what it says, also the last lines." The photo is only the second witness: compare a few numbers. Different? Ask. The table is gone: read the photo as in 2 to 4 and type it in:

    python3 scripts/after_a_test.py --empty eye > typed.csv       fill in came_cm, word, light, day, then go on as in 5

- **A photo of `start.py result`** (WEBCAM EVENING at the top) holds everything in one: sentences, every push and run, practice (does not count), notes. Read the numbers behind "all of round 1". The notes say which push was not 30 cm: name it beside the result, never drop it.
- **"Slip, live" goes the same way:** `slip --read`, and the table that the program wrote (folder eye_test, slip_...csv). From the photo type only the ruler: a new last column `ruler_cm`. Without the table there is no result, the paper does not hold the slip.
- **S or 5?** An S behind the number in rounds 2 and 3 means "thought STUCK": write STUCK into `word`, never a digit. In a hurried hand both look the same, so **count:** the program always gives **one** digit behind the point. 34.15 is 34.1 and S. Only one sign behind the point and it looks like S or 5 (25.5): always ask, "and did it say STUCK?"
- **3 and 8, 4 and 6, 8 and 9** cost more questions in our trial than 1 and 7. No help from the other pushes here either.
- **1 and 7** decide here: 27.1 or 21.7? The other pushes of the round do **not** help, a push may be far off. Compare with the printed small push numbers? No, with sure digits of the same hand.
- **"light"** is the fourth blank of round 4, a whole number, no centimetres. It goes into `light` of the pushes of round 4.
- **A plain 0 is a result in every round,** not an empty box. No point where one is expected (315): ask, do not put it in.
- The small printed 1 to 5 before each line is the number of the push, not a digit.
- Numbers around 32 to 37 are what we expected, 27 too: no reason to doubt. Do not say "too high".
- "Is the cross still on it?" has no mark, or no: ask once, and write it into your answer. Not on it: rounds before it may be off, say that, leave out nothing.
- Rounds 6 to 8 empty: fine, they are for another day. An empty box in rounds 1 to 5: ask "did you push?".
- Boxes still open in round 1: the program says "not finished" and holds everything back. Send no result then. `day` needs the year.
- Lens height and the answer about the cross have no place in the table: write them into your answer.
- More than three boxes to ask? Do not send a long list: ask for a new photo, straight from above, or once more for `ruler --read`.
- **Tried with three invented photos** (`docs/build/photos/make_eye_photos.py`), one fresh reader: 75 pushes, no wrong number typed, 10 asked, 3 of them had to be asked. This list was made better afterwards and not tried again.

- **Round 1 is finished? Now send him one more page,** not sooner: `docs/build/EYE_MEANS.pdf` (what his numbers are good for: tell him his row). **The one next step is its part 2:** 15 minutes, alone, the books still on the table: `start.py slip --hand`, push to line 2, hands off. STUCK in 3 of 3: then send `docs/build/SLIP_EVENING.pdf` (two people, 2 hours, good for the film). Less than 3 of 3: look at his table first (folder eye_test, slip_...csv, round 4). Row C: not this, first more light and the coin again.

**9. "Slip, live" (SLIP_EVENING)** works the same way: first ask for `start.py slip --read`. Only the column "Ruler, cm" stands nowhere but on the paper: add a column `ruler_cm` to his table, then `python3 jetson_smart/smart_rover/slip_read.py FILE`. The ruler numbers must be read as in 2 to 4.

**10. A photo of the printed plate or of the pieces.** Nothing to type, no command. The page behind it: `docs/next_version/faster_print/good_piece/GOOD_PIECE.pdf` (what is normal, where to press). Look in this order and stop at the first fault that costs a new print:

1. **Which file, and is it over?** Three upright pieces, 10 cm high, thick end on the plate: 01a. A red screw lying and a key: 02. A thin white frame with holes, one side open: 03. Lower than that: the print is not over or it stopped, nothing of 01a is whole then. Still printing or hot: nobody reaches in.
2. **Is every piece there, upright and straight?** One lies or is missing: the others may be good, print only that one.
3. **A step sideways,** in all pieces at the same height. Print again, never pull a piece with a step.
4. **A line, gap or white line AROUND a piece,** first about in the middle: there the pull bends it most. Drawn lines are no fault: one ring just beside the groove on both sticks, a second one near the point of the thick stick. One line that runs ALONG the piece is normal.
5. **The hole in the head,** near the plate: open, light behind it? It is for the screwdriver, the cord lies in the groove. The hole has a pointed end, that is drawn.
6. **The long screw:** does the thread run on without a gap, is the point there? Only the tip gone: file it sharp and write it down.
7. **02:** does the slot of the key look open, is the thin tip of the screw there? **03:** corners flat, holes open.
8. **Leave it:** hairs, a rough underside, the thin rim, a foot that is a little bent, a blob on the tip.

**One question at most, the first that fits:** a place looks doubtful: "One more photo of this place, from the side, with a lamp from the side?" Not sure which file: "Which file is it?" Else, for 01a and 02: "What did Bambu Studio say, how many grams?" (01a 110, 02 21 is right, 01a about 40 or 02 about 11 is nearly hollow). They do not know: no second question, the pot of water on the page answers it.

**Then three lines:** what you see, what to do, the question. **A photo never proves a piece good.** It does not show the back, a hollow inside, or layers that hold badly. So never "it is good", but "I see no fault. Now press each piece, ten seconds, as on the page." Send the page. The three to look for on the evening before the garden: a line around, the hole in the head closed, nearly hollow. No photo of a real print has come yet, this list is not tried.

**Never:** repair a number, or leave one out because it looks odd. Write why something happened, what the student felt or learned, or one sentence of a competition text. Say "it works" or "the first". Put a name, a face or an address into the project.

*Rehearsed on 24 December 2026 with invented photos only, never a real one: [photos/README.md](photos/README.md).*
