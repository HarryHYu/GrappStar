# When a photo of a filled page comes

For the AI session that gets it. The student only sends the photo. You read, ask once, type, run one command, and tell.

**1. Which page?** Title and page number say it. The pages: `docs/build/thin/THIN_FOLDER.pdf`, the motor: `docs/build/one_motor/ONE_MOTOR.pdf`.

| Page | Table | Outside this it cannot be |
|---|---|---|
| 4, drill by hand | `drill` | 0 to 110 mm, 0 to 3 kg |
| 8, garden form | `garden` | 0 to 15 kg |
| 9, does the small scoop bite | `drops` | Y, N or empty. A line that ends at 8 Y or at 3 N is finished |
| "Wheel test 1", the small cart in salt | `salt` | 5 to 650 g |
| 12, sand morning, locked and free | `sand` | 0 to 15 kg |
| "Sand test, morning 1", 18 pulls, with turned wheels | `sand_long` | cart 0 to 15 kg, turned 0 to 6 |
| Second sand morning, the scoop | `scoop_morning` | scoop 0 to 7 kg, cart 0 to 15 |
| One motor, step 0 | `motor` | 10 to 400 mA |
| "How well does the webcam see?" | `eye`, better the table from the folder eye_test | -100 to 200 cm |

**2. Read twice.** Turn the picture straight, cut it into strips, enlarge. Write down every box, an empty one as "empty". Then read all again from new, larger cuts, last box first. Say what you see, not what you remember. Compare the two lists, and each number with the other tries in its row and with its tick. Several photos of one page: take each box from the photo that shows it best, a thumb on one is no reason to ask.

**3. The traps of handwriting.**

- **1 and 7.** In our rehearsal the only wrong numbers that slipped through were three 7s read as 1. Compare with a sure 7 and a sure 1 of the same hand (slip numbers, date). None on the page, or it fits neither? Ask, also if one of the two "makes more sense".
- **The comma** hides in the foot of a digit or in the printed line. A trace of it is enough. No trace, and the number is ten times its neighbours: ask.
- **Y and N** on page 9: a tick or a cross is neither, ask. A Y, but the scoop lay on its hoop? By the rule of the page that is an N: ask how it lay, type N, put their Y into the note, and tell them.

**4. Ask back, never repair:** two readings that differ; anything under a finger or in a blot; an empty box beside a filled one (all kg boxes of page 4 empty: ask once if they pulled at all); a tick between two rows; a number that cannot be (52 kg for 5,2; 66 kg, perhaps newtons; 0,31 g; 0,096 mA).

Do not ask about a crossed-out number with a clear new one, "going" without a tick (that is a no), unused lines, a stone without kilos.

**All in one short message,** with one picture of the doubtful boxes, cut out and numbered: "I can read all but these three. What did the scale show? You do not know any more? Then say so, that is fine." Never write the number you expect. Hidden on every photo: ask for a new one. No day on the page: ask for it here too.

**What comes beside the page.** Garden and sand: what did the scale show with 2 litres of water, and in which letters? A photo of the scale counts as told. A printed "kg" beside the box proves nothing. Put it into the line `# two litres showed:` (2.0 kg, 4.4 lb). The command changes pounds and newtons, you never do. Not told: ask, all numbers hang on it. **Not kg? Ask also: are the numbers on the page as the scale showed them, or already changed?** Already changed: write `4.4 lb, already kg`. The weight of the cart: on which scale?

**Sand, the lines above the table.** Helper's push empty: ask, never put 0.7 there; forgotten: write `not measured`. Damp below 5 cm: write 5 at "dry and loose down to", also if the page says loose to 20. Damp above 18 cm: the whole morning is done anew, do not ask for missing rounds. A pull over the stop: ask what happened, then "sure" in its note. A forgotten pull: number and end stay empty. A round not whole: ask if they can go again; no: the line `# no more rounds`. A sentence like "stick 2 wobbled": the pull stays in, the words go into its note, in quotes: `"slip 2, wobbled"`. Slip 2 or the middle stick? Ask. Names of films: note of the first pull. Order, own guess, last rain: a line with # at the top, never ask.

**5. Type and run.** Points, not commas. An open box stays empty, "asked" goes into the note until the answer is in. A number nobody knows stays empty for good.

    python3 scripts/after_a_test.py --empty drill > typed.csv              then fill it in
    python3 scripts/after_a_test.py --look typed.csv --day 2027-01-03      writes nothing. Does it fit the photo?
    python3 scripts/after_a_test.py typed.csv --pdf --day 2027-01-03       the day of the test, not of the photo

The last line only when every answer is in. A test that is not finished may be given too, the longer table takes its place later (`--replace` only when a number changes). A note with a comma stands in quotes. Nothing to ask? Run it at once. Two days on one page: give the first, write the second into the notes. The next visit: fill in the same table further and give it again. Wheel sizes and load go into a note. The photo stays out of the project: it may show a face or a name.

**6. Tell the student.** The command begins with three lines for the student. Send them as they are, with the picture "Is it normal?" after a garden morning. Add one of its questions. A PDF that could not be made changes nothing in the facts. Say which numbers were left out. Still open boxes? No result yet, also if `--look` shows one. Too few rounds or tries? Say only how many are missing. After the sand: the block "Numbers for the letter" is ready to copy, only the lines that say measured. No block (damp, rounds missing)? Then no number goes into the letter, say so. A stop number on the motor page counts only after a GO. A no is a result: say it as calmly as a yes.

**7. What changes.** The command writes the page FACTS.html and says where it lies (what they may use now with the word **measured**, what not yet, the picture, the logbook line, the plan) and a table in the report. By hand: the line it names under "FOR THE CHAT", if there is one: read it first, change it only if this test makes it untrue. The drill changes the plan: name that one page, YES, HALF or NO, and from now on that way through the calendar. The first sand morning says if the scoop morning stays, a damp one leaves it open. When they can go again is for the calendar page. "Done" on the morning page lives in the student's phone, only they can tap it. Then save to git and say so.

**Never:** repair a number, or leave one out because it looks odd. Write why something happened, what the student felt or learned, or one sentence of a competition text. Say "it works" or "the first". Put a name, a face or an address into the project.

*Rehearsed on 24 December 2026 with invented photos only, never a real one: [photos/README.md](photos/README.md).*
