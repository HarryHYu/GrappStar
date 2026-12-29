# Does the drill get past 2 cm? A second number, made on its own

24 December 2026. **CALCULATED, nothing tested.** For the sentence "past 2 cm in 9 to 21 of 100 places". My own number was fixed first (`chance.py`, `chance.txt`, commit c030cdd1), only then I read `../LEG_OUT_PROGRAM.md`. Not quite blind: I had seen older tables of the same team in `../MORE_PUSH.md`, and I use the same drawing and their 47 g.

**Answer: in the same ground we agree within a factor of two. But "ordinary ground" is the wrong word for it.** Their 9 to 21 is for settled, moist garden soil. With lawns, parks and dry weeks mixed in, I get **about 7 of 100** (2 to 22). All the way in: 0, as they say.

| Ground, leg out, 47 g, rope loose: past 2 cm in x of 100 | First team, two sums | My sum, their hardness | My sum, my hardness |
|---|---|---|---|
| Settled garden soil, moist | **9 and 21** | 17 and 33 | not separate |
| Lawn or park, moist | 8 and 4 | 6 and 7 | 11 |
| Lawn or park after dry weeks | none | none | **1** |
| Lawns, parks and gardens, moist and dry mixed | none | none | **7** |
| Program as it is, 26 g, settled garden soil | 2 and 8 | 7 and 19 | 3 (mixed) |

## Where we differ, and who is right

- **Hardness of the first centimetre.** They take 0.4 to 0.6 MPa for settled garden soil and 0.9 for lawn. I took 0.9 for moist and 2.0 for dry lawns and parks. One city measured 60 plots in its parks: 1.63 MPa on average in the top 10 cm (0.47 to 2.89), rising sharply from the surface down, corrected for water ([Milan, 2026](https://doi.org/10.1111/sum.70200)). So at 1 cm their moist values are fair. **What is missing in theirs is dry ground.**
- **What the turning gives.** I let a turning point push with 25 to 60 % of the still one, they use measured curves that depend on the speed. Theirs is better founded. If the point really cuts, my 7 becomes 22.
- Both sums leave out grass roots, and mine takes 5 % stones.

**Better sentence:** "In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested."

## The two inputs that move it most

1. **Hardness of the top 2 cm:** soft tenth of the places 27 of 100, hard tenth 0.
2. **What turning does to the soil at the point:** 1 to 19 of 100 for the resistance left, and nearly the same (1 to 15) for the crumbs that the thread can still lean on.

The push matters less: twice the 47 g gives 14 instead of 7. The motor hardly matters for the first 2 cm, but it decides about "all the way in".

## Which one test by hand tells most?

**Ten tries with one drill, held flat, 50 g.** It is the dart's own case, and it holds both unknowns at once. In my made-up gardens it takes away about 88 % of the doubt. Knowing only the hardness (rod on the kitchen scale) takes away 23 %, three leaning tries with 150 g 53 %.

**`BITE_TEST` already has it**, on the second drill day behind the door YES. That order is right: if none of the three leaning tries with 150 g says yes, the dart gets past 2 cm in about 1 of 100 such gardens, and the 50 g tries can be saved.
**One thing to add:** write moist or dry and the days since rain beside the 50 g line too. A yes after rain says nothing about a dry week.

Files: `chance.py` (my sum), `compare.py` (after reading theirs). Sources for the hardness: the table and the results of the Milan paper, read in the paper itself, not all of it; other parks and pastures (0.8 to over 3 MPa in the top 5 cm) only from search results, not checked in the papers.
