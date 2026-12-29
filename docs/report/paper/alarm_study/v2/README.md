# Version 2 of the alarm paper (29 December 2026)
Version 1 (the folder above) is unchanged. `study2.py` computes what the readers asked for, `paper2.py` writes `paper.html`, `node make.js` the PDF. Everything new was computed after the results of version 1 were known.

`curve.py`: Figure 3 (look-backs, chosen after seeing the data). `BLIND.md`, `blind.py`: the rule fixed before 17 unopened runs, and what came out.

`check3.py`, `check3b.py`: the third reader's points, recomputed (part 4c of the paper). Not quite repeated: without "came along" 32 events and 20 in time (reader: 34, 22); C1 3.6 s ahead on the true-time reading (reader: 2.6); "moment late by" 0.0 to 0.9 s, C2 1.4 (reader: 0.4 to 0.9); one change at a time 23 to 80 % in time, median 0.45 to 1.75 s (reader: 23 to 83 %, 0.6 to 1.9).

`repairs.py`: REPAIRS.md, repairs 1 to 12 and 15 (13, 14 were in). `check4.py`: their numbers counted again. Differences: fate of the calls 14 / 96 / 34 / 47 (list: 25 / 75 / 63 / 30, rules of counting not given); pull losses 0.22 to 0.37 (list: 0.21); spread of definitions is this program's own (23 to 80 %, 0.45 to 1.75 s); A1 is no event from 0.140 m on (list: 0.145); calls at limit 0.7 4.1 per 10 min (list: 4.0). Not done: the tags on 93bb23441 and 7e0e90bb3.

Open: the student's line on page 1 is empty; no picture of any stop was looked at.
