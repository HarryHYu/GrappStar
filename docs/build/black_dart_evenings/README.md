# The black dart, evening by evening

![The black dart open on a bench under a lamp, its covers, leg and drills beside it](../../../docs/media/dart_bench.jpg)
*Computer picture, not a photograph. How the bench could look. The black dart is not printed yet, and no battery cell lies there.*

[BLACK_DART_EVENINGS.pdf](BLACK_DART_EVENINGS.pdf), four pages, made by `make_page.py`. State of 24 December 2026. **Nothing black is printed, nothing here was tried.**

**Answer:** no working dart before 8 January. Beginning of February at the earliest, more likely March.

## Where the hours come from (one third is added on the page)

| | Hands, hours | Source |
|---|---|---|
| 1 Build the plastic dart | 2.8 | DART_ONE_EVENING, itself guessed |
| 2 Ask the plastic dart | 0.25 | SECOND_EVENING, itself guessed |
| 3 One drill in the garden | 1 | guess. BITE_TEST says 20 minutes for 12 tries, plan YES wants 20 |
| 4 Small plate of round 11 | 0.75 | guess. Printer 34 + 24 minutes: its sheet |
| 5 First black piece | 1 | guess. Printer 12 h of drying and 44 minutes: BLACK_PLASTIC |
| 6 Print the black dart, three goes | 2 | guess, half an hour of it for trying the pieces. Printer: 12 h of drying again, then 0.85 + 1.82 + 3.56 (the three goes, `GOES` in `kedge/round37.py`, Bambu Studio) + 2 x 1.28 (drills twice, one pair for the bucket) + 1.64 + 0.95 + 0.05 h. More than a day between two goes: 12 h of drying more |
| 7 Build it dry, bucket, rope, first drops, take it apart | 4.75 | guess, from number 1; the three tests about 1.5 h |
| 8 Four motors | 2.25 | 1.5 h in ELECTRONICS_BUILD 4.0 A, 45 minutes in the testkit for T1 part A |
| 9 Two trays | 5 | **guess, no paper gives hours for the wiring** |
| 10 Cells, closing | 3 | **guess** |
| 11 Bench test | 1.5 | BENCH_TEST: about 1 hour, plus half an hour for the program |
| 12 It gets up by itself | 1.5 | testkit, T3 |

## Built in the head, 24 December: what was wrong in the papers

| Found | Now |
|---|---|
| The bucket, the 8 kg on the rope and the first drops stood at the end of the run sheet, but they only count, or only do no harm, **before** motors, wires and cells go in | All three in evening 7, on the dry dart. It comes apart once |
| FIRST_DROPS wanted all four pulls first, the pull on the leg needs the leg's motor | Leg = pull 4, evening 11 |
| The second pair of drills and the second drying day were in no plan | Evening 6 |
| A look that protects a cut stood behind the cut or on another page: shaft of the leg motor, motor tabs, paperclip, drill wires, ON plug, motor into the arm | In the same step, before the cut (`RUN11` in `kedge/round37.py`) |
| No paper said which size changes which part | Run sheet, page 1, and page 3 here. Sums: `kedge/round10/checks/fits_from_test.py` |
| Five drops of the finished dart on a folded towel | Dug bed, or a towel at least 3 cm thick |

## Papers that contradicted each other, decided on 24 December

ELECTRONICS_BUILD 4.0 and the building guide say: **never a battery cell in the plastic test body.** `after_the_drill_test/PLAN_YES.md`, `after_the_drill_test/PLAN_HALF.md`, `testkit/protocols/T1_drill_bite.md` part B, `testkit/protocols/T3_righting.md` and `make_year_2027.py` (18 April) said or needed the opposite. **Decision: the battery rule wins everywhere.** Those papers are corrected.

**The way between:** the plastic dart turns over with one motor, power by cable, no cell: [ONE_MOTOR](../one_motor/ONE_MOTOR.pdf). In plan YES the black parts now wait for that, for one drill with its motor (T1 part A) and for the three photos of the dart evening (a size only when a photo is not enough), no longer for a whole plastic dart that works alone.
