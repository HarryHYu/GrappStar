# The first 30 minutes after a test

**One command, for every test of the first weeks:**

    python3 scripts/after_a_test.py FILE

FILE is what the phone page saved ("Send all results" or "Save the table"), with whatever name the phone gave it. A filled table from `testkit/templates` or `first_numbers/paper` is fine too. It begins with three lines for the student. Then five plain sentences: what I got, what came out, what it means, what we guessed before, what comes next. Then it keeps the file, writes report, plan and logbook lines, and compares with our guesses.

| | |
|---|---|
| Wrong file? | `python3 scripts/after_a_test.py --undo` takes the last run back, also several times |
| Only look first | `--look FILE` writes nothing |
| "I already have another number" | It stops and changes nothing. The new one is right? `--replace` |
| The day is not in the file (sand) | `--day 2027-01-03` |
| Garden pulls: is my number normal? | At its end it names two more commands. They draw your middle pulls beside pulls that others measured. It does not run them, because `--undo` could not take them back |
| The PDF of the report too | `--pdf` |

**The numbers come as a photo of a filled page?** First [WHEN_A_PHOTO_COMES.md](../docs/build/WHEN_A_PHOTO_COMES.md): how to read it, what to ask back, that every number is read back to the student before it is kept, and `--empty drill`, the empty table for each paper page.

**Afterwards open** the page FACTS.html. The command says where it lies. On it: the plan now, the facts you may use now, the picture "Is it normal?", the sentences, the lines for the logbook, and three questions for you.

**The short report:** its table fills itself (only "Measured" and "Date", only numbers that may be written down). The sentences around it are yours: a note `DECIDE` above each says what to decide.

## What it must never write

**Not one sentence of a competition text.** It gives facts and questions only. Also never: why something happened, what you felt, decided or learned, who did what, "it works", "we proved", "the first", a number for another soil or for the whole machine, or a reason to leave a number out. It also does not touch the sentences of the report that say "nothing was tested". It only names their lines.

## What it refuses

- **Invented numbers.** The word INVENTED, PRETEND, PRACTICE or MADE UP anywhere, or our own examples without their mark: it shows the sentences and keeps nothing.
- A number that cannot be, from a badly read photo: 340 mm, 5.2 mm beside 48 and 55, 72 kg, a cart of 50 kg, sand dry down to 200 cm. A try or pull far from its neighbours is named ("read the box and the film once more") and stays in. **It cannot find a 35 read as 36.** Only the student with the paper can.
- A torn number it cannot be sure about (5,3,4), an empty or cut off file, a spreadsheet file, a photo, a file with an e-mail address. Each with one sentence that says what to do.
- The boxes "place" and "who" are emptied before the file is kept: this project is open for everybody.

It is no lock: an invented number without any mark looks like a real one. A crash in the middle takes everything back.

## Why it was needed: the old way, played on 24 December 2026 with 15 invented results

Invented files: a clear yes, a clear no and a muddle for the drill, the small screw, the garden and both sand mornings (`after_a_test_invented.py`, only into a folder outside the project).

| Test | Commands before | Files to copy | Now |
|---|---|---|---|
| Drill by hand | 4 | 1, into `testkit/data` | 1 command |
| Small screw, first hour | 4, **and no sentence came out** | 1 | 1 |
| Garden pulls | 3 | 1, **must be called exactly** `my_pulls.csv` | 1 |
| Sand morning 1 or 2 | 4 | 1, **exactly** `sand_short.csv` | 1 |

Commands: `from_phone.py`, `testkit/analyse.py` or `sand_short.py`, `score.py`, `make_report.py`. Plan and logbook were by hand.

**What went wrong on the way:**

1. The first hour typed on the phone gave no sentence at all. The drops and the salt wheel test had the same hole. Repaired, by their owner at the same time.
2. "The numbers stand in the report now" was printed for drill and screw, but **nothing stood there:** table 11.4 has no line for these tests. The message is repaired, and the facts now have their own table before Appendix D.
3. Garden and sand in one text ("Send all results"): the sand pulls were passed over, with one line in the middle of the output.
4. A file with the phone's own name in the guesses folder: "Nothing measured yet. That is right before the first test." The same text renamed to `my_pulls.csv`: the program crashed.
5. A comma in a note was called a torn number, and the pull was left out. Repaired. 6,67 with a 0 behind it is left out by the older program on purpose; the new command reads it as 6.67, because a stick has nothing or 0 in the second box.

**Messages that a beginner would not understand:** a Python error of ten lines for a missing part, for a wrong name and for a comma in the sand table; "end must be out, limit, broke or stone" for a torn number; "I cannot find the line with the names of the columns" for an empty file; "Lines filled in table 11.4: none".

**A mishap while trying it out:** the stand-in project had a link to the real PDF of the report, and making the PDF there wrote invented numbers into the real one. It was seen before anything was saved to git, and put back. Now the tests check that the real folders stay as they are. **Try things out only with the tests, or with a real copy, never with links.**

**Not tried:** a real phone, Windows, and a person who is no programmer. The minutes were not measured.

Test: `python3 -m pytest -q scripts/test_after_a_test.py` (about 2 minutes).
