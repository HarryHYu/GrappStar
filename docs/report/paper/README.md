# A small paper about printed ground screws

**Nothing here has been measured.** This is a frame for a real paper: question, sources, plan, program and text, with red gaps where numbers are missing. Most of it was written by an AI helper. Read "The hard truth first" in VENUES.md before you use a sentence of it.

| Start here | |
|---|---|
| **PLAN.md, PLAN.pdf** | two pages: what to do on which day |
| **ONE_MORNING.md, .pdf** | no time? 30 pulls in one morning, with a form |
| TEACHER.md, .pdf | one page to hand to a science teacher |
| QUESTION.md | three questions, and why we took number 1 |
| PREREGISTRATION.md | the rules, fixed before the test |
| RELATED_WORK.md | 34 sources that were opened, and 3 that were not |
| VENUES.md | where it could go in 2027, and what they say about AI |
| paper/paper.pdf | the paper with gaps, 5 pages (`paper.tex`, `refs.bib`, `make_paper.sh`) |
| anchors_table.csv, anchors.png | force and own mass of 23 anchors measured by others, with links, and four of our designs (calculated) |
| experiment/ | programs and pins |

In `experiment/`: `pins/` eight STL files (made by `pins.py`), `draw.py` draws the lot, `analyse.py` makes every figure, table and number of the paper, `predict.py` the formulas, `power.py` the number of pulls, `simulate.py` and `test_analyse.py` check the analysis, `COLUMNS.md` explains the tables, `one_morning.py` does the draw and the sums of the short version, `check_print.py` slices the pins and does the strength sum, `anchors_figure.py` draws anchors.png from the table and checks its units, `design.py` holds all sizes in one place.

`invented/` and `invented_results/` hold made up numbers. They only show that the program works. Every figure says INVENTED. Never use them.

Needs: Python with numpy, scipy, matplotlib (`pins.py` also trimesh and manifold3d), LaTeX for the paper.
