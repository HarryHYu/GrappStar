# The garden question, played from print to verdict

24 December 2026. **Everything here is invented. Nobody has pulled a piece yet.** Three fresh computer readers had only the thin folder, the phone page, the page for the pulls and a picture of the print. A program gave them pulls from a garden with a known truth (one pull scatters by 20 %). They did not know the truth.

| | Careful pair | Tired pair, small garden | Student alone, an adult watches |
|---|---|---|---|
| Truth: screw / thick stick, screw / middle stick | 1.40, 1.70 | 1.00, 1.21 | 0.71, 1.00 |
| What went wrong | a stone, a jerk | cord slipped, a piece broke, rain in the night, two slips swapped in the garden, two more while copying | two jerks, a film missing, the phone died |
| Found (97 % range) | 1.31 (1.06 to 1.61), 1.76 (1.44 to 2.16) | 0.96 (0.76 to 1.20), 1.14 (0.86 to 1.51) | 0.80 (0.67 to 0.96), 1.10 (0.87 to 1.40) |
| Verdict | the screw holds clearly more than both: **true** | no clear difference: **not false, the small step of 1.21 was not found** | clearly less than the thick stick: **true** |
| Minutes (their guess): morning one, two | 185, 165 | 205, 200 | 195, 220 |
| Evening one, two (page 8 says 60) | 77, 75 | 75, 85 | 65, 75 |

## Does the verdict match the truth as often as the paper says?

`docs/report/paper/garden_pulls/whole_way.py`, 2000 invented gardens for each line, through the real program. Of 100 gardens, one pull scatters by 28 %:

| Truth | False sentence, clean / with mishaps | Not decided, clean / with mishaps |
|---|---|---|
| Thick stick better by 1.4 | 0.1 / 0.1 (thread no help), 0.3 / 0.4 (thread helps) | 9 / 35, 6 / 30 |
| Screw = thick stick | 4.3 / 3.2 | 52 / 70 |
| Thread no help, screw = middle stick | 4.5 / 3.2 | 53 / 71 |
| Screw better by 1.4 | 0.0 / 0.0 | 0 / 13 |
| All three the same (we do not expect that) | **7.5** / 5.2 | 95 / 97 |

So "at most 5 of 100 false" holds, but not if all three were the same. The paper promised too much about finding the answer: 46 of 100 is for gardens without mishaps, with them it is 28. Both now stand in the paper and in GARDEN_PULL_TEST.

## Repaired

1. **The logbook page showed 0 kg for every pull** that was typed on the sheet of the phone page. All three found it.
2. The slip check of the command said "then two slips are not swapped", but left out the rows "again" and slips 37 and 38. Now it says so. It also asked to correct void rounds that must stay empty.
3. The phone page showed the verdict with the first pull of round 12.
4. "Do the whole round again: it is round 7 now" (or 13), when page 8 says 16 or 18. After the verdict it still offered round 13.
5. Page 8 said "two people check the kilos". The tired pair only glanced. Now: "One reads the strip aloud, one looks at the form."
6. The headline for the careful pair spoke only of the middle stick. Now of both.
7. The page said our guess "fits", the command said "wrong". Now both say wrong when the ratio lies outside our range.
8. "No film" was reported as "a stone". Thick and middle stick were called "wide" and "thin" in the facts. "Only 12 of 14 rounds are whole" although 12 were planned.
9. A row "again" on the sheet shows thick, long, middle, but the round may have another order. Now a line says: look at the name over each box.

## Not repaired

- Two slips swapped **in the garden** cannot be found by anybody later. In the sums above they are in every second garden, and false answers do not become more.
- Rain between the mornings: page 7 and 8 do not say if the ground is still the same. GARDEN_DAY says wait until it feels as before. The comparison is made inside each round, so a weaker second day does not make it false.
- A garden of 3.5 x 5 m: page 7 asks for two such places.
- One phone, one person: page 7 says "alone: no pulls today". An adult who only watches is not enough, somebody must film and read the slip numbers.
- A day two needs up to four rows "again", page 8 has two. Only 8 whole rounds are needed, so nothing is lost.
- The phone page prints our guess as 0.63 to 1.15, the list of guesses as 0.6 to 1.1 (rounded, fixed before the test).
- The morning page says "18 more pulls", the form of day two has 20 with slips 37 and 38.
