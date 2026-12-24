# The kit in a real classroom

24 December 2026. **Nobody has tried any of this. No class, no box, no piece.** Times are guesses, kilos and shares are calculated.

| Page | For whom |
|---|---|
| [CLASS_PUPIL.pdf](CLASS_PUPIL.pdf) | one for each group of 4 |
| [CLASS_TEACHER.pdf](CLASS_TEACHER.pdf) | the teacher |
| [CLASS_RISK.pdf](CLASS_RISK.pdf) | the teacher, to copy into the school's own form |

This is for **28 pupils of 13 to 15, indoors, one lesson of 50 minutes, 6 luggage scales.** The older pages one folder up ([TEACHER](../TEACHER.md), [PUPIL](../PUPIL.md)) stay right for a garden bed, a double lesson and small groups.

## What breaks when the older pages meet such a class

| Minute | What the older pages want | What happens |
|---|---|---|
| before | a dug garden bed, one patch of 1.2 x 1 m for each group | there is no garden. The tray way (bottle and string) is made for one table, not for seven |
| before | five groups of up to five | 28 pupils are more than 25. "One free kit" holds one stick, so 24 pupils watch |
| 0 to 8 | glasses, gloves, walk to the patch | 28 pupils on the way eat 5 minutes |
| 13 to 33 | ten pulls in 20 minutes, 2 minutes each | the first pull takes 4 to 6 minutes. Groups end with four or five pulls, all with the plain stick, and **have nothing to compare** |
| 13 to 33 | groups test three different second anchors | one or two groups for each anchor. No answer for the class |
| 33 to 38 | rake, count, wash hands | 28 pupils, two sinks |
| 38 to 50 | middle values, dots on graph paper, three questions | two pages to fill in. Most write nothing |
| any | a risk sheet for the head teacher | there was none, only a list on the teacher page |

## What was changed

- **One question for the whole class:** stick or plough. Each group does pairs, stick and plough in the same box one after the other. So a bad scale, a wet box or a strong puller hits both.
- **Two rounds, four pulls.** The board counts winners, not kilos. The rule for "clear" is in the table on the teacher page (`class_sum.py`, `class_sum.txt`).
- **Boxes of 30 x 20 cm, 9 to 10 cm high, not buckets.** A 10 litre bucket of damp sand weighs about 16 kg, and the cord cannot run level over its rim unless it is full.
- **6 scales for 7 groups:** two neighbours share one. A scale is needed about half a minute in every three.
- **The screw, the leaning stick, the short stick and the guide stay at home.** The short stick would be the cleaner test, only the depth changes, but by our sums it holds 0.3 kg, too little for many luggage scales.

## Pieces and printing

7 groups and one spare set: **8 sticks and 8 ploughs.** Real slicing with Bambu Studio, PLA, 6 walls, 20 % inside, no supports, no brim. The shapes are the ones of `../print`, not changed.

| Evening | File | Time | Plastic |
|---|---|---|---|
| 1 | `4_ploughs_print_twice_PLA.3mf` | 2 h 21 | 77 g |
| 2 | the same file again | 2 h 21 | 77 g |
| 3 | `8_sticks_PLA.3mf` | 2 h 37 | 83 g |
| **together** | | **7 h 19** | **237 g** |

Start at 18:30 and it ends about 21:15. Somebody is at home and awake until the printer stands still. Never all three in one night.

## Would a teacher really use this instead of a video?

**Today: no.** The helper who read it as a tired teacher said no as well. It costs 3 to 4 hours the first time and about an hour of work after every lesson. A video costs five minutes. What would have to be true for a yes:

1. **A real class has done it in 50 minutes,** and the page shows its photos and its numbers instead of "calculated".
2. **It arrives ready:** pieces, tied cords, checked scales, boxes with lids. The teacher buys only sand. Files to print are no help for most.
3. **It is used by three or more classes in the same week,** so that the first evening of work is shared.
4. **It does something a video cannot:** the class does not know the answer, and we do not know it either: nobody has pulled these pieces yet. After one good table it is less true, then the question must change.
5. The school has a technician, or the pupils fill the boxes.

If 1 fails in the first trial, drop the class version and offer **one box at the front** (last lines of the teacher page). That is what a teacher could say yes to first.

**For [WHO_TO_ASK_FIRST](../../business/WHO_TO_ASK_FIRST.md):** "one free kit" does not serve a class. The honest offer is one box for the front, or the full set of 16 pieces after the trial. Not changed there.

## Syllabus

Read on 24 December 2026 on [curriculum.nsw.edu.au](https://curriculum.nsw.edu.au/learning-areas/science/science-7-10-2023/outcomes), Science 7 to 10 (2023), outcomes. The site's robots.txt allows this page. In our words, not the official ones:

| Code | What it is about | Where in the lesson |
|---|---|---|
| SC4-FOR-01 | what forces do in everyday things | question 2. The best fit, for Year 8 |
| SC4-WS-02, SC4-WS-04, SC4-WS-06 | predict, follow a plan safely, conclude from data | guess, two rounds, board |
| SC5-WS-04, SC5-WS-06 | the same for Years 9 and 10, with "reliable" added | board and question 1 |

In Years 9 and 10 no content outcome fits well. SC5-WAM-02 is about motion and Newton's laws, a pull that stands still is only the edge of it.

## Two readers

Helpers without any knowledge of the project (language programs, not people) acted the first version out, one as a pupil, one as a tired teacher. **Changed because of them:** two rounds instead of three; "count to five" became "until it comes loose or 5 kg"; **the plough has no wide line, its foot lies on the sand (our mistake);** what "the same" means; a rule for every number of pairs; jobs while the sand is made; likely, bad and a name for each risk; good answers; newtons; honest hours. After these changes nobody read it again.

**Still open:** walls 8 to 20 cm away change the kilos, how much is not calculated. Whether a luggage scale shows the highest pull at all. Whether damp sand stays the same for four pulls.

`python pages.py` makes the three pages, `python class_sum.py` the counting rule, `python plates.py 8_sticks` a print file.
