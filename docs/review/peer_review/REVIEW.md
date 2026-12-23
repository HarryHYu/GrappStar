# Referee report

Three texts: **the paper** ("Does the Thread Help?", `docs/report/paper`), **the report** (`docs/report/GrappStar_Report.md`), **the system page** (`docs/next_version/SYSTEM_SUM.md`). Read on 23 December 2026 as for a field robotics journal.

> **Conflict of interest.** I wrote the system page and parts of the soil sums that the report quotes. An editor would not let me judge them. I am the same kind of AI tool that wrote most of the other texts, so I probably share their blind spots. This report does not replace a human referee.

## 1. Summary

1. The paper asks whether a printed screw holds more than a plain peg of the same outside width when both are pulled level. It has a plan, programs and predictions. **It has no data.**
2. The report describes a launcher that throws a self drilling anchor. No complete system exists, no shot was fired, no drill was in soil. It says so openly.
3. The system page works out which rover such a machine could free, and proposes to set the anchor before the crossing.
4. Strong: rare honesty, fixed rules before the test, predictions written down, lots drawn, blind reading.
5. Weak: a control is missing, the main rule of the paper cannot tell its own two hypotheses apart cleanly, a close published study is not cited, and sums by one tool are called independent.

## 2. Verdict

| Text | Verdict | Reason |
|---|---|---|
| Paper, as a paper | **Reject** | nothing measured |
| Paper, as a plan ("registered report") | **Major revision** | worth doing. Points 1 to 5 must be mended **before** the first pull; afterwards it is too late |
| Report | **Reject for a journal** | a design study without a test. Good as a project report |
| System page | **Reject** | every "yes" rests on a judged number |

## 3. Major points

### The paper

**1. The control that decides the question is missing.** The paper wants to know whether the outside width counts (ratio 1) or only the core (ratio 0.81). But it never pulls a plain peg as thick as the **core**. Without it, 0.81 is only a formula, with guessed soil. *Mend:* a third shape, a plain peg of 12 mm (and 16 mm for the large screw). Then the screw lies between two measured pegs.

**2. "Practically the same" includes the rival hypothesis.** The zone is 0.80 to 1.25. Hypothesis B says 0.81, for single sizes 0.78 to 0.85. So B mostly lies **inside** the zone. My sum: if the true ratio is 0.85, the plan reports "practically the same" in 21 % of cases, at 0.90 in 49 %. *Mend:* zone 0.90 to 1.11 at most, and say honestly that 6 strips cannot show that (7 % chance with 0.91 to 1.10). Or drop the word "same" and report only the range.

**3. The nearest study is not cited, and it weakens the gap.** Khidri and Deng 2024, [Field lateral behaviour of full-scale screw micropiles](https://link.springer.com/article/10.1007/s10706-024-02753-0) (I could read only the summary). Six types of **threaded** piles, pulled sideways, three sites, clay and sand. A formula **without** the thread fitted the tests well, and the authors conclude that the thread's effect was "minimal". There was no plain pile beside them, as far as the summary says, so a gap remains. But "we did not find a test" can no longer stand alone. Read the full text: which width did they put into the formula? Also missing: Bai and others 2025, [threaded and plain piles of the same outer diameter](https://www.mdpi.com/2075-5309/15/19/3581), pressed **down**: about 50 % more for the thread (summary read). It supports your source 26.

**4. Hammering in and turning in are mixed with shape.** The peg is tapped in and pushes soil aside; the screw is turned in and loosens it. The paper says "this belongs to the comparison". Then the title is wrong: it does not test "the thread", but "a thread, turned in". *Mend:* change the title, or put some pegs into a hole first made with the screw.

**5. The power rests on a second guess that is hidden.** The 81 % needs a scatter of 25 % **and** a screw advantage that changes by only 5 % from strip to strip (`power.py`, `s=.05`). The paper names only the first. In real ground the second may well be larger:

| Scatter of single pulls | strip to strip 5 % (their guess) | 15 % | 25 % |
|---|---|---|---|
| 25 % | 82 % | **56 %** | 34 % |
| 30 % | 71 % | 51 % | 32 % |
| 40 % | 53 % | 40 % | 27 % |

Chance to see a true +25 % with 6 strips. With 15 % you need 9, 10 or 13 strips. The pilot (8 pulls of one peg in one place) cannot measure the second number at all.

**6. The stop spoils one cell.** The 16 mm peg, 100 mm deep, in soil left alone: predicted 68 N, range 15 to 133, stop at 98 N. About 19 % of these pulls end at the stop (my sum). A pull at the stop counts as the stop value, which pushes the ratio toward 1. *Mend:* shallower, or a test made for cut off values.

**7. The abstract is written as if it had happened** ("In a garden we pulled ..."). In a draft with red gaps this is understood. It is still a risk: the sentence about blind reading and lots would stay even if it was not done. Write the method in the future tense until it is true.

### The planned tests: are 10 pulls for each shape enough?

**For a factor of 2: yes. For a factor of 1.5: only with little scatter. For 25 %: never.**

| Scatter | x 1.25 | x 1.5 | x 2 | x 3 | Pulls for each shape for 80 % at x 1.25 / 1.5 / 2 |
|---|---|---|---|---|---|
| 20 % | 62 % | 98 % | 100 % | 100 % | 15 / 7 / 4 |
| 30 % | 30 % | 77 % | 100 % | 100 % | 31 / 11 / 6 |
| 40 % | 20 % | 53 % | 93 % | 100 % | 53 / 18 / 8 |

Percent: 10 pulls each, rank test as in the report. Pull numbers: in pairs. Pulling in pairs on neighbouring ground gives the same figures here, but it also removes differences between places, which these numbers leave out. **Always pull in pairs.** The five published plough pulls scatter by 16 %, in one beach.

**8. "Does it go in" with 10 tries is weak.** 0 of 10 still allows a true rate of 31 %. Telling 30 % from 85 % takes about 15 tries each (78 % chance); with 10 the chance is 55 %.

**9. Test 4a cannot test its own prediction.** The model says 38 N (20 to 60). On the plastic frame the pull stops at 39 N. By the model's own range about **47 %** of gardens end at the stop. With the real frame (8 kg) 5 %. Do 4a only with the real frame, or predict "at least 39 N in half the cases".

### The report

**10. "Independent" is used for sums that are not.** Sections 7.1, 7.4 and 8: the second spring sum, the "two independent sums" for the drills, the "independent reviewer". All are runs of the same tool, as section 14 admits. Write "a second sum by the same kind of tool". This matters most in 7.4, where the reader takes the spread of two sums for the real doubt.

**11. Percentages that are opinions.** The second column in 7.4 (30, 50, 85, 95 %) and "about 85 %" in 12.1 are judgements in the clothes of results. The text says so once, below the table. Take them out of the table or mark every cell.

**12. The simulation numbers read like results.** "Yes in all 170 simulated runs" stands in the summary table. The project's own later study (`kedge/sim_righting/ground_check/REPORT.md`) found failures from 7 degrees of slope and about half on 20 mm bumps. **It is not in the report.** A referee who finds it will ask why. Same for "0.00 N m in every run": the model has stiff stops, so it cannot give anything else.

**13. Numbers I could not redo in 10 minutes from the text**

| Number | What is missing |
|---|---|
| "9 to 15 s" for the drills (7.4, own sum) | 61 mm at 12 mm a turn and 60 turns a minute is **5 s**. 9 to 15 s means that only 34 to 57 % of each turn counts. Where does that come from? |
| 4.8 m with 3 springs | I get 5.7 m without line and air. The 0.9 m difference is the model of line and drum: no equation given |
| 38 N in settled soil | needs the program; the equation of the balance is not in the report |
| post factor 1.65 to 2.5, stop factor 2.8 | allowed stress of the plastic is assumed, no source, no test |
| 5 to 7 cm/s and 16.6 N per ampere | rest on a motor of guessed strength |
| 8.8 s to turn upright | simulation only |

**14. The comparison with the plough is not like with like.** 75 N is the highest force over 60 cm after 60 cm of dragging. The dart's 38 N is the pull at the first movement. The new rule for the test is fair. The table in section 2 is not yet: put the way of measuring into the row.

**15. Missing published work.** Anchors that robots set and release in loose ground: Ebert and Larochelle, [dynamic anchors in soft regolith](http://larochelle.sdsmt.edu/publications/2015-2019/Simulation%20of%20Soft%20Regolith%20Dynamic%20Anchors%20for%20Celestial%20Exploration.pdf) (first pages read): claws on legs, simulated and pulled in a Moon soil substitute. And field tests of small screw anchors: [72 piles at three sites](https://link.springer.com/article/10.1007/s10064-020-01956-y) (summary read): sideways 8 to 12 kN whatever the soil and the shape, far below the upward hold. That is a useful warning for a screw that is pulled level.

### The system page (mine)

**16. All green boxes hang on one judged number,** 0.3 of the weight for turning wheels (0 to 0.8). The "chance 80 %" comes from triangles that I drew myself. It is not a probability of anything in the world. The colours look firmer than they are.
**17. Wheelbases, the set of 0.45 kg and the loss on slopes are guessed.** The hold of the small screw in the same soil goes from 7 to 95 N, depending on one assumption.
**18. It changed three times in one day** (two motors to one, full depth to reached depth). That is honest, and it shows how little the first version was worth.

## 4. Minor points

1. Predictions use 60 random soils. With 150 I get 74 instead of 68 N and 8.5 instead of 7.5 N. Use more, or give no decimals.
2. "27 of 30 is 74 to 98 %": I get 73.5 to 97.9. Fine, but say which method.
3. Pegs face as the list says, screws where they stop. Then the flat side is not balanced between the shapes. Count it.
4. Luggage scale: the weakest cells are 2 to 15 N. A step of 0.05 kg is up to 20 % of the smallest.
5. The upward check compares shapes at one size only. Say so where you call it "the check of the test".
6. The sign flip test with 6 strips can only say 0.031 or more. Leave it out; it adds nothing.
7. Broms was not read in the original. Either get it or call the formula "as given in ...".
8. The report has [S] sources that only the team can open. A reader outside needs them in an appendix or a public link.
9. Report, section 2: the claim "to our knowledge not published" rests on one search in English. Keep it that narrow, and never put it into an abstract.
10. The student's own part (section 14) is still a gap. For a school journal this is the first thing an editor will look at.

## 5. Three experiments that would make a paper worth printing

80 % chance, two sided 5 %. Scatter 20 / 30 / 40 %. Measure the scatter in the first 6 rounds, then fix the number, and never look at the ratio while doing so.

| | Question | Pulls | Why it is worth printing |
|---|---|---|---|
| **A. Wheels** | Box or cart of 3 to 5 kg, sunk to its axles in dry sand: wheels blocked against turning slowly | If the factor is 2: **4 / 6 / 8 rounds of 2 pulls = 8 to 16 pulls.** One morning | We found no published pull for a small dug in rover. Any clear answer is new and useful to everybody with a rover |
| **B. Three shapes** | Screw, peg of the outside width, peg of the **core** width. One size, one soil state | To see 0.81: **17 / 34 / 59 rounds of 3 = 51 / 102 / 177 pulls.** Only do it if the scatter is near 20 % | The missing control. Decides A against B in the paper |
| **C. Anchors of the same mass** | Dart (or the small screw) against plough, best pull over 120 cm, two soils. Count "did not go in" as a result | If the factor is 2: **4 / 6 / 8 rounds of 2 in each soil = 16 to 32 pulls.** Entry alone: 15 tries each | The robotics question. A lost comparison is as printable as a won one |

**My order: A, C, B.** A costs one morning and every other sum hangs on it. B is the paper you have written, and it is the most expensive of the three. If the scatter is 30 % or more, one garden and one student cannot decide 0.81 against 1. Better to know that before the first 120 pulls.

## 6. What I redid

Own code, nothing imported from the project: `sums/redo.py`, `sums/power.py`, `sums/experiments.py`, results in the `.txt` files. **16 numbers: 14 agree** (ratio 0.81; powers 1.56 and 0.6; 81 %; 1.29 and 88 %; 14.8 J and 7.17 m/s; 6 kg; 197 N; 3.3 N m; the four success ranges; tipping pulls within 9 %; 75 N; 49 N; the 68 N peg within 10 %; 4.8 m only as "less than 5.7"). **2 do not:** the 7.5 N peg (8.5 N with more random soils; the formula itself agrees) and the 9 to 15 s (5 s).

Not checked: the programs' tests, the strength of printed parts, the flight model, and whether every cited source says what the text claims. I opened only the sources named here.
