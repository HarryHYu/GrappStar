# Two small papers that need no launcher, and a short first step

**Nothing here has been measured.** These are frames for two real papers: question, sources, plan, program and text, with red gaps where numbers are missing. Both follow the order of the big report: the question, who gets stuck, what others measured, our sums and where they were wrong, the test planned. Most of it was written by an AI helper. Read "The hard truth first" in VENUES.md before you use a sentence of it.

**Which one first? The cart.** The report (section 11) puts the wheel test before all pulls on anchors, because it decides if a light anchor can help at all. It is 28 pulls and two prints.

| New, 29 December: where does an anchor help at all? A calculation from guesses | |
|---|---|
| [where_it_helps/one_picture](where_it_helps/one_picture/README.md) | 100 stuck rovers, seven ways out: the answer in one picture |
| [where_it_helps/RESULT.md](where_it_helps/RESULT.md), [paper.pdf, second version](where_it_helps/note_2/paper.pdf) | the map, the sweet spot, three places where it is useless; four pages as a note. The [first version](where_it_helps/note/README.md) is kept and replaced; [what still has to be repaired](where_it_helps/note_2/REPAIRS.md) |
| [where_it_helps/first_tests](where_it_helps/first_tests/FIRST_TESTS.md) | which test narrows the biggest gap: does a dug in rover drive back out by itself? A toy car gives a first hint in ten minutes |
| [where_it_helps/why_back](where_it_helps/why_back/WHY_BACK.md) | why our two sets of numbers differ so much, what others measured, and our honest odds |
| [alarm_study](alarm_study/README.md) | how early a simple slip alarm warns, on 12 events that others recorded |
| [grains/hold](grains/hold/RESULT.md), [proof](grains/proof/RESULT.md), [settings](grains/proof/SETTINGS.md) | how much the two drills hold, grain by grain, in four soils; a rope tied lower on the dart holds more |
| [grains/scale](grains/scale/RESULT.md) | the dart on the Moon, on Mars and up to four times as long, simulated grain by grain; keeping the nose down is worth more than a longer drill |
| [grains/after_slip](grains/after_slip/RESULT.md) | the anchor slips: stop early, drill in again on the spot, and most of the hold comes back in moist soil |
| [grains/drill_in](grains/drill_in/RESULT.md) | does the drill get in: in loose ground yes, in a soft dug bed most of the way, in harder ground not |
| [grains/heads](grains/heads/RESULT.md) | five anchor heads pulled through dry sand; the heads tip over in dense sand |
| [landings](landings/RESULT.md) | 5200 simulated landings of the dart on five kinds of hard ground |
| [ground_study](ground_study/README.md) | can a webcam see soft ground: it paints the ground, but does not yet find a landing spot |
| [where_it_helps/rope_rule](where_it_helps/rope_rule/ROPE_RULE.md) | how high the rope may leave the rover: a third of the wheelbase |

| The cart: how hard must you pull it out of dry sand, wheels locked and free? | |
|---|---|
| **CART_PAPER_PROTOCOL.md, .pdf** | two pages: has somebody done it, hypothesis, lot, number of pulls, error bar, what would make it worthless |
| [OUTSIDE_IN_FEBRUARY.md](OUTSIDE_IN_FEBRUARY.md) | five lines: what a sand morning of its own for this paper would need |
| cart_paper/cart_paper.pdf | the empty paper, 3 pages (`cart_paper.tex`, `make_cart_paper.sh`) |
| cart_paper/cart.py | the power sum, the empty table for your pulls, all figures. `test_cart.py` checks it |
| cart_paper/pretend/ | invented pulls and their figures, every one marked PRETEND. They only show that the program works. Nothing of them is in the paper |

| RULES_CHECKED.md | how often each yes / no rule of the first weeks fools us, and three to mend |
|---|---|

| The garden pulls: the short first step of the pins, with the two mornings of the garden day | |
|---|---|
| **garden_pulls/garden_pulls.pdf** | registered plan and empty paper in one, 4 pages: 36 pulls of three pieces, and 24 more only if they do not decide. Can be finished first. Start with garden_pulls/README.md |

| The pins: does a printed screw hold like a full peg or like its core? | |
|---|---|
| **PLAN.md, PLAN.pdf** | two pages: what to do on which day |
| **ONE_MORNING.md, .pdf** | no time? 30 pulls in one morning, with a form |
| TEACHER.md, .pdf | one page to hand to a science teacher |
| QUESTION.md | three questions, and why we took number 1 |
| PREREGISTRATION.md | the rules, fixed before the test |
| RELATED_WORK.md | 37 sources that were opened, and 3 that were not |
| VENUES.md | where it could go in 2027, and what they say about AI |
| paper/paper.pdf | the paper with gaps, 6 pages (`paper.tex`, `refs.bib`, `make_paper.sh`) |
| anchors_table.csv, anchors.png | force and own mass: 24 points measured by others on 23 anchors (one tent stake in two soils), with links, and four of our designs (calculated) |
| experiment/ | programs and pins |

In `experiment/`: `pins/` five STL files (made by `pins.py`), `draw.py` draws the lot, `analyse.py` makes every figure, table and number of the paper, `predict.py` the formulas, `power.py` the number of pulls, `simulate.py` and `test_analyse.py` check the analysis, `COLUMNS.md` explains the tables, `one_morning.py` does the draw and the sums of the short version, `check_print.py` slices the pins and does the strength sum, `anchors_figure.py` draws anchors.png from the table and checks its units, `design.py` holds all sizes in one place.

`check_paper.py` reads every main number of this folder again out of the file it comes from, and looks for words in the abstracts that sound like a result. `docs/report/make_report.py` runs it together with the check of the big report.

`invented/` and `invented_results/` hold made up numbers. They only show that the program works. Every figure says INVENTED. Never use them.

Needs: Python with numpy, scipy, matplotlib (`pins.py` also trimesh and manifold3d), LaTeX for the paper.
