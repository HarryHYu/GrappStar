# When a photo of a filled page comes

For the AI session that gets it. The student only sends the photo. You read, ask once, type, run one command, and tell.

**1. Which page?** Title and page number say it. The pages: `docs/build/thin/THIN_FOLDER.pdf`, the motor: `docs/build/one_motor/ONE_MOTOR.pdf`.

| Page | Table | Outside this it cannot be |
|---|---|---|
| 4, drill by hand | `drill` | 0 to 110 mm, 0 to 3 kg |
| 8, garden form | `garden` | 0 to 15 kg |
| 9, up to three tables: cart in salt, scoop pulls, drops | `salt`, `scoop`, `drops` | 5 to 650 g, up to 1000 g; drops: Y, N or empty. A line that ends at 8 Y or at 3 N is finished |
| 12, sand morning | `sand` | 0 to 15 kg |
| One motor, step 0 | `motor` | 10 to 400 mA |

**2. Read twice.** Turn the picture straight, cut it into strips, enlarge. Write down every box, an empty one as "empty". Then read all again from new, larger cuts, last box first. Say what you see, not what you remember. Compare the two lists, and each number with the other tries in its row and with its tick. Several photos of one page: take each box from the photo that shows it best, a thumb on one is no reason to ask.

**3. The traps of handwriting.**

- **1 and 7.** In our rehearsal the only wrong numbers that slipped through were three 7s read as 1. Compare with a sure 7 and a sure 1 of the same hand (slip numbers, date). None on the page, or it fits neither? Ask, also if one of the two "makes more sense".
- **The comma** hides in the foot of a digit or in the printed line. A trace of it is enough. No trace, and the number is ten times its neighbours: ask.
- **S and 5** on page 9: compare. Not sure: ask.

**4. Ask back, never repair:** two readings that differ; anything under a finger or in a blot; an empty box beside a filled one (all kg boxes of page 4 empty: ask once if they pulled at all); a tick between two rows; a number that cannot be (52 kg for 5,2; 66 kg, perhaps newtons; 0,31 g; 0,096 mA).

Do not ask about a crossed-out number with a clear new one, "going" without a tick (that is a no), unused lines, a stone without kilos.

**All in one short message,** with one picture of the doubtful boxes, cut out and numbered: "I can read all but these three. What did the scale show? You do not know any more? Then say so, that is fine." Never write the number you expect. Hidden on every photo: ask for a new one. No day on the page: ask for it here too.

**What comes beside the page.** Garden and sand: what did the scale show with 2 litres of water, and in which letters? A photo of the scale counts as told. Put it into the line `# two litres showed:` (2.0 kg, 4.4 lb). The command changes pounds and newtons, you never do. Not told: ask, all numbers hang on it. **Not kg? Ask also: are the numbers on the page as the scale showed them, or already changed?** Already changed: write `4.4 lb, already kg`. A sentence like "stick 2 wobbled": the pull stays in, the words go into its note, in quotes: `"slip 2, wobbled"`. Slip 2 or the middle stick? Ask. Names of films: note of the first pull. Order, own guess, last rain: a line with # at the top, never ask.

**5. Type and run.** Points, not commas. An open box stays empty, "asked" goes into the note until the answer is in. A number nobody knows stays empty for good.

    python3 scripts/after_a_test.py --empty drill > typed.csv              then fill it in
    python3 scripts/after_a_test.py --look typed.csv --day 2027-01-03      writes nothing. Does it fit the photo?
    python3 scripts/after_a_test.py typed.csv --pdf --day 2027-01-03       the day of the test, not of the photo

The last line only when every answer is in. Nothing to ask? Run it at once. Two days on one page: give the first, write the second into the notes. The next visit: fill in the same table further and give it again. Wheel sizes and load go into a note. The photo stays out of the project: it may show a face or a name.

**6. Tell the student.** The command begins with three lines for the student. Send them as they are, with the picture "Is it normal?" after a garden morning, and one of its questions. Say which numbers were left out. Still open boxes? No result yet, also if `--look` shows one. Too few rounds or tries? Say only how many are missing. A stop number on the motor page counts only after a GO. A no is a result: say it as calmly as a yes.

**7. What changes.** The command writes the page FACTS.html and says where it lies (what they may use now with the word **measured**, what not yet, the picture, the logbook line, the plan) and a table in the report. By hand: the line it names under "FOR THE CHAT", if there is one. Only the drill changes the plan: name that one page, YES, HALF or NO, and from now on that way through the calendar. "Done" on the morning page lives in the student's phone, only they can tap it. Then save to git and say so.

**Never:** repair a number, or leave one out because it looks odd. Write why something happened, what the student felt or learned, or one sentence of a competition text. Say "it works" or "the first". Put a name, a face or an address into the project.

*Rehearsed on 24 December 2026 with invented photos only, never a real one: [photos/README.md](photos/README.md).*
