# One hour, ten pulls, one kitchen table

**A plan. Nothing here has been done yet.** One student, a toy car, a kitchen scale. The big test is in [PLAN.md](PLAN.md). The chances come from [hour.txt](hour.txt), played 5000 times in the computer.

## The one question ten pulls can answer

**Does the pull at which the car tips fall with the height of the string as the lever rule says?** With the string 3 cm up the car should stand 4 times the pull that it stands at 12 cm. All our sums on tipping rest on this rule.

**Set up** as in the tow test (`testkit/tip_test`, steps 1 to 4): cardboard strip on the car, holes at 3 and 12 cm, a 2 mm strip in front of the front wheels. The string runs **level** over a smooth round pen at the table edge, down to a bottle; put books under the pen for the high hole. A towel lies under the bottle. Measure each height from the top of the strip, twice, to the millimetre.

**One pull (about 3 minutes):** add water slowly until a slip of paper under a rear wheel comes free. Weigh bottle and water. Let the car down, empty the bottle. First 3 practice pulls that do not count. Then the ten in the order drawn beforehand, [table_hour.csv](table_hour.csv): low, high, low, high, high, low, high, high, low, low. Then `python hour.py my_table.csv`.

**Or on the phone:** [hour.html](../../../../../testkit/hour/hour.html), one file, offline. It draws its own order, keeps the numbers, shows the answer only after the last pull (same rule, checked against `hour.py` on 200 made-up sets) and gives the table as text.

**The rule, fixed now:** *holds* if the measured ratio is surely (95 of 100) within a factor of 1.5 of the lever rule, so between 2.7 and 6; ***wrong*** if it is surely outside; else *open*.

| If one pull spreads by | Lever rule true: says "holds" | Height does not matter: says "wrong" | Height counts only half: says "wrong" |
|---|---|---|---|
| 5 % | 100 % | 100 % | 100 % |
| 10 % | 99 % | 100 % | 97 % |
| 15 % | 87 % | 100 % | 74 % |
| 20 % | 57 % | 100 % | 53 % |
| 30 % | 12 % | 99 % | 27 % |

In none of these cases did it call a true rule wrong. So work calmly: if the five pulls at one hole differ by more than about a third (largest against smallest), the answer will often be "open".

## What ten pulls cannot decide

- **How much the car really holds.** The string rubs on the pen, so the bottle must be heavier than the pull. Comparing two heights removes this, because the rubbing is in both. The absolute number stays too high.
- **Anything about sand,** sticking, coming free or turning wheels. This table test checks the lever, not the rescue.
- **A small error of the rule.** A rule that is off by 1.3 would pass or stay open.
- **A wrong ruler.** 2 mm at the low hole is 7 %, and more pulls do not repair it.
- **A real rover.** Afterwards one may say: "For our toy car on our table, the string at 3 cm stood _ times the pull of the string at 12 cm; the lever rule says 4."

## Why not ten pulls in a box of sand?

Because that test **could not lose**. With 5 low and 5 high pulls it would agree with us in 98 to 100 of 100 cases if our sums are right. But if all ten came free, it could still not say that we are wrong: five tries each are too few for that. It may be a nice demonstration; it is not a test. For the wheels, 5 tries each would miss the effect in up to 57 of 100 cases.
