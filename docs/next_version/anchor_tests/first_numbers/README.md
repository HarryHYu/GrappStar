# From your numbers to one sentence

> **After a real test use the one command `python3 scripts/after_a_test.py FILE`** ([what it does](../../../../scripts/AFTER_A_TEST.md)). It calls the programs of this folder, keeps the file and writes report, plan and logbook lines.

One command for every test of the first weeks. Give it all files you have, in any order, with the names the phone gave them:

    python3 from_phone.py my_pulls.csv GrappStar_tests_2026-12-28.txt drops.csv

It says what it left out and why, and for each small test **one sentence: what it means and what you do next.** The rule behind each sentence stands on the test's own sheet, and the program shows it. Nothing here has been measured yet.

| Test | Where you type it | What you give the program |
|---|---|---|
| Garden pulls, both mornings | phone page `../results/ENTER_PULLS.html` | `my_pulls.csv` |
| Sand day | the same page, "sand test" | `sand_short.csv` |
| Drill by hand | phone page `testkit/enter.html` | the one text file. `paper/drill.csv` is only for tries you wrote on paper |
| Kitchen table with the scoops | `testkit/enter.html` | the one text file |
| Hand winch and stuck cart | `testkit/enter.html` | the one text file |
| First hour with the small screw, 12 tries | `testkit/enter.html` | the one text file (or `paper/first_hour.csv`) |
| Three screws by hand (only if the first hour was unclear) | `testkit/enter.html` | the one text file |
| Scoop dropped from 1 m | `testkit/enter.html` | the one text file (or `paper/drops.csv`) |
| Big scoop, five pulls | no box | `paper/scoop_pulls.csv` |
| Wheel test at the table | `testkit/enter.html` | the one text file (or `paper/wheel.csv`) |
| Wheel test outside | no box | `paper/wheel.csv` |

The tables in `paper/` are empty forms: copy one, fill it in with any spreadsheet, save it as CSV.

**Made-up numbers:** write PRETEND into a note. Then every page and figure says so, and nothing goes into the report.

For whoever changes it: `small_tests.py` holds the rules with the words of the sheets, and `python -m pytest first_numbers` looks them up there. A changed sheet makes the test stop.
