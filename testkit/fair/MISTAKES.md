# Can the experiment lie? Eleven mistakes, simulated

`mistakes.py`, 3 000 experiments a row (`mistakes.txt`). **Simulated only**; how big each mistake is, is our guess.
"False" is counted in a made-up world where all four anchors truly hold the same: then every HOLDS or WRONG is a lie. A guess of one anchor is drawn by chance.

| Mistake | False HOLDS | False WRONG | False depth/width | What catches or prevents it |
|---|---|---|---|---|
| none (for comparison) | 0.0 % | 1.7 % | 1.3 % | |
| **no lots: all of A, then all of B, while the salt settles** (+60 % in an evening) | 1.0 % | **27.6 %** | **28.6 %** | analyse: "three times in a row" (seen 100 %). **Draw lots every round.** |
| the same drift, but with lots | 0.0 % | 0.5 % | 0.6 % | lots are enough |
| other salt on evening 2 (-30 %) | 0.0 % | 0.2 % | 0.3 % | analyse compares evening 1 and 2 (seen 49 %) |
| **card goes soft**, D's neck most (-50 %) | 0.0 % | **7.8 %** | 1.1 % | analyse: "grew much weaker" sees only 20 %. **A fresh set of cards for evening 2** brings it back to 1.7 % |
| thread rises 5 degrees on evening 2 | 0.0 % | 1.6 % | 1.1 % | harmless here: it touches all anchors alike |
| **quietly repeats a "bad" pull** of the favourite | 1.1 % | 0.2 % | **5.0 %** | **no program can see it.** Rule: every pull stays in the log; a witness for some rounds |
| scale read too early, every time (0 to -25 %) | 0.0 % | 1.5 % | 1.2 % | read when the number stands still |
| read too early only for the others | 0.9 % | 0.1 % | 3.9 % | the same rule; no program can see it |
| runs out of time after 38 of 54 | 0.1 % | 4.3 % | 3.4 % | stop only at the end of a round; report how many; analyse says OPEN under 8 pulls |
| one anchor cut 2 mm too wide | 0.0 % | 2.3 % | 1.6 % | measure each card with a ruler and write it in the log |

**In every row the true depth-against-width result (2.9 times by our sum) was still found, and the opposite was never claimed.** The mistakes matter when anchors are close, or truly equal.

analyse.py and analyse.html also warn about missing or double pull numbers. A warning does not change the verdict: the student has to report it.
