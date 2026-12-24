# Where "envelope" stood

**Done, 24 December, except the phone page and the thin folder: their owners do them.** The rule below is in `make_student_set.py` (`where()`, and `words` for papers written by hand); `test_student_set.py` goes red on the word and on a file that is not there. The table shows how it was before.

24 December 2026, COUNTED in the finished papers. The student has a project folder and perhaps no envelopes. In the student folder the word stands 69 times in 17 PDFs (the parent's page is repaired already).

## Papers about the launcher: 22 places

| Paper | Times | What it says | Made by |
|---|---|---|---|
| `docs/build/TODAY_2.pdf` (= `5_Start_the_launcher`) | 1 | your plan in envelope 2 | `make_today.py` |
| `7_BOOK_1_rules_and_plate_1.pdf` | 1 | pages 6 to 19 lie in envelope 4 | line on top, `make_student_set.py` |
| `1_BOOK_1_plates_2_to_8.pdf` | 1 | rules: envelope 3, sheet 7 | the same |
| cover of folder 3 | 3 | its own name, round cells until 6, safety card in 1 | the same |
| cover of folder 4 | 3 | its own name, open 5 first, card also for 5 | the same |
| cover of folder 5 | 2 | its own name, emergency card in 4 | the same |
| cover of folder 6 | 4 | its own name, answers in 3, battery card in 4, "in no envelope" | the same |
| `00_READ_THIS_FIRST.pdf` of the print files | 3 | garden sheets 2, doors 2, BOOK 1 in 3 | `print_these_next.py` |
| `START_HERE` | 4 | 1, 2, 4, "six envelopes" | by hand |

**None in the launcher's own books and cards:** BOOK_1, BOOK_3, HOW_TO_BUILD_2, the wire page, the test day cards, the emergency card, the battery card, the mounting sheet.

Most of the rest: the thin folder 18, the three plans 21, the cover of folder 2 5, and outside of the PDFs the phone page 41 (made from `today_page/facts.py`).

## Proposal, two lines

1. **Never a number alone. Always folder and file name, as they stand on the disk:** not "envelope 4, sheet 4" but "folder `4_LATER_motor_side`, file `4_Battery_card`"; in the same folder only the file name.
2. **Nobody types it:** one function in `make_student_set.py`, `where("Battery_card")`, gives the words from the list of files; a test turns red on the word "envelope" and on a file name that is not there.

The folder numbers stay as they are, so "envelope 4" on an older print still leads to folder 4.
