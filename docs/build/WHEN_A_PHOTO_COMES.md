# When a photo of a filled page comes

For the AI session that gets it. The student only sends the photo. You read, ask once, type, run one command, and tell.

**1. Which page?** Title and page number say it. The pages: `docs/build/thin/THIN_FOLDER.pdf`, the motor: `docs/build/one_motor/ONE_MOTOR.pdf`.

| Page | Table | Outside this it cannot be |
|---|---|---|
| 4, drill by hand | `drill` | 0 to 110 mm, 0 to 3 kg |
| 8, garden form | `garden` | 0 to 15 kg |
| 9, up to three tables: cart in salt, scoop pulls, drops | `salt`, `scoop`, `drops` | 5 to 650 g, up to 1000 g, tick or none |
| 12, sand morning | `sand` | 0 to 15 kg |
| One motor, step 0 | `motor` | 10 to 400 mA |

**2. Read twice.** Turn the picture straight, cut it into strips, enlarge. Write down every box, an empty one as "empty". Then read all again from new, larger cuts, last box first. Say what you see, not what you remember. Compare the two lists, and each number with the other tries in its row and with its tick.

**3. The traps of handwriting.**

- **1 and 7.** In our rehearsal the only wrong numbers that slipped through were three 7s read as 1. Compare with a sure 7 and a sure 1 of the same hand (slip numbers, date). None on the page, or it fits neither? Ask, also if one of the two "makes more sense".
- **The comma** hides in the foot of a digit or in the printed line. A trace of it is enough. No trace, and the number is ten times its neighbours: ask.
- **S and 5** on page 9: compare. Not sure: ask.

**4. Ask back, never repair:** two readings that differ; anything under a finger or in a blot; an empty box beside a filled one (all kg boxes of page 4 empty: ask once if they pulled at all); a tick between two rows; a number that cannot be (52 kg for 5,2; 66 kg, perhaps newtons; 0,31 g; 0,096 mA).

Do not ask about a crossed-out number with a clear new one, "going" without a tick (that is a no), unused lines, a stone without kilos.

**All in one short message,** with one picture of the doubtful boxes, cut out and numbered: "I can read all but these three. What did the scale show? You do not know any more? Then say so, that is fine." Never write the number you expect. Under a finger: ask for a new photo. No day on the page: ask for it here too.

**5. Type and run.** Points, not commas. An open box stays empty, "asked" goes into the note. A number nobody knows stays empty for good.

    python3 scripts/after_a_test.py --empty drill > typed.csv      then fill it in
    python3 scripts/after_a_test.py --look typed.csv               writes nothing. Does it fit the photo?
    python3 scripts/after_a_test.py typed.csv --day 2027-01-03     the day of the test, not of the photo

The last line only when every answer is in. Nothing to ask? Run it at once. Two days on one page: give the first, write the second into the notes. The next visit: fill in the same table further and give it again. Wheel sizes and load go into a note. The photo stays out of the project: it may show a face or a name.

**6. Tell the student.** The command says five sentences for each test: what I got, what came out, what it means, what we guessed, what comes next. Pass them on in plain words, no file names, and say which numbers were left out. Still open boxes? No result yet, also if `--look` shows one. Too few rounds or tries? Say only how many are missing. A stop number on the motor page counts only after a GO. A no is a result: say it as calmly as a yes.

**7. What changes.** The command writes the facts in the report, the logbook lines, and the comparison with our guesses (the prediction page). By hand, after the drill: the plan is now YES, HALF or NO. Name that one page, and from now on that way through the calendar. Then save to git and say so.

**Never:** repair a number, or leave one out because it looks odd. Write why something happened, what the student felt or learned, or one sentence of a competition text. Say "it works" or "the first". Put a name, a face or an address into the project.

*Rehearsed on 24 December 2026 with invented photos only, never a real one: [photos/README.md](photos/README.md).*
