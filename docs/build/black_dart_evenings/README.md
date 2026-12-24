# The black dart, evening by evening

[BLACK_DART_EVENINGS.pdf](BLACK_DART_EVENINGS.pdf), two pages, made by `make_page.py`. State of 24 December 2026. **Nothing black is printed, nothing here was tried.**

**Answer:** no working dart before 8 January. End of January at the earliest, more likely March.

## Where the hours come from (one third is added on the page)

| | Hands, hours | Source |
|---|---|---|
| 1 Build the plastic dart | 2.8 | DART_ONE_EVENING, itself guessed |
| 2 Ask the plastic dart | 0.25 | SECOND_EVENING, itself guessed |
| 3 One drill in the garden | 1 | guess. BITE_TEST says 20 minutes for 12 tries, plan YES wants 20 |
| 4 Small plate of round 11 | 0.75 | guess. Printer 34 + 24 minutes: its sheet |
| 5 First black piece | 1 | guess. Printer 12 h of drying and 44 minutes: BLACK_PLASTIC |
| 6 Print the black dart | 1.5 | guess. Printer 6.57 + 1.05 + 1.64 + 0.94 + 0.05 h: `slices.json` of round 11, branch helper/dart11 |
| 7 Build it dry, take it apart | 3.25 | guess, from number 1 |
| 8 Four motors | 2.25 | 1.5 h in ELECTRONICS_BUILD 4.0 A, 45 minutes in the testkit for T1 part A |
| 9 Two trays | 5 | **guess, no paper gives hours for the wiring** |
| 10 Cells, closing | 3 | **guess** |
| 11 Bench test | 1.5 | BENCH_TEST: about 1 hour, plus half an hour for the program |
| 12 It gets up by itself | 1.5 | testkit, T3 |

## Papers that contradict each other

ELECTRONICS_BUILD 4.0 and the building guide say: **never a battery cell in the plastic test body.** These say or need the opposite: `after_the_drill_test/PLAN_YES.md` ("first the plastic dart must stand up and drill in"), `testkit/protocols/T1_drill_bite.md` part B, `testkit/protocols/T3_righting.md`, `make_year_2027.py` (18 April). The page follows the stricter one, because it is about a battery. **Then plan YES cannot be fulfilled as it stands:** the black parts wait for a test that the plastic dart may not do.

**A way between, for the owner to decide:** the round 11 body in plain plastic (9.4 h of printing, the battery bay is repaired there). It would save the black print until something has got up on the lawn. Whether round 11 allows cells in plain plastic is not said in its report.
