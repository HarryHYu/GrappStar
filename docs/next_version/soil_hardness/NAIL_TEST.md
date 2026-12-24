# How hard is the soil? A rod and a kitchen scale

**Why:** the drills must push themselves in. This number says if they can. **Time:** about 30 minutes a soil (a guess).

![Sketch](nail_test.png)

**You need:** a steel rod 8 mm thick, about 20 cm long, flat or blunt end. **None at home?** A long nail about 4 mm thick, point filed flat, does it alone. No nail: a steel knitting needle or tent peg, end filed flat, 3 to 8 mm thick. Rings of tape on it, 30, 60 and 100 mm from the end. Then a piece of board with a hole half way through that fits the rod, kitchen scale up to 5 kg, luggage scale (none: leave step 4 out and write "no pull"), ruler, pen. Weigh scale and board together first: **own weight ______ g**.

**Safety:** nothing under your hand but the scale. Glasses on. Stop at 4.5 kg. No cable, no pipe: The cable plans are there (byda.com.au) and an adult shows the spot, 1 m away from any likely line. Glove on the hand that keeps the rod straight, low at the ground. It bends? New nail. 6 to 10 in the morning or after 4, hat, water.

1. Rod upright, board on it, scale on the board, set to zero. The other hand keeps the rod straight.
2. Press slowly, 1 to 2 cm a second. Read the scale when each ring reaches the ground (a nail that is too short: only 30 and 60 mm). It sinks by itself? Write 0. **With the 4 mm nail that is not enough:** scale and board alone are too heavy for it in soft soil. Take the scale off, put a cup on the board, pour water in until the ring reaches the ground, weigh cup, water and board: write that with a C.
3. Over 4.5 kg with the 8 mm rod: take the 4 mm rod for the whole soil.
4. At 3 of the 10 spots: hang the luggage scale on the rod and pull it straight out. Read it at 100, 60 and 30 mm. That is only the rubbing.
5. 10 spots, 20 cm apart, where the dart will be used. A stone or root: write it down, take a new spot. Do it again after rain or after a dry week.

**Reading to hardness:** kg = scale + own weight - rubbing. MPa = kg x 0.195 with an 8 mm rod, kg x 0.78 with a 4 mm rod. Another rod: kg x 64, divided twice by its thickness in mm, then read it as an 8 mm rod.

**What it means for ONE drill by hand with 150 g** (kg after that sum at the 30 mm ring, middle of your 10 spots; calculated, not tested)

| 8 mm rod | 4 mm nail | Gets past 2 cm |
|---|---|---|
| under 1 kg | under 0.25 kg | **nearly always** |
| 1 to 3 kg | 0.25 to 0.75 kg | about 2 of 3 |
| over 3 kg | over 0.75 kg | about 1 of 3 |

**The drill decides, not the rod.** The rod only says why.

**For the whole dart, all the way in** (older, stricter sum; read it at 60 mm)

| Garden soil, 8 mm rod | 4 mm rod | Today's dart, gentle pull of 300 g | Fork of the next version |
|---|---|---|---|
| under 0.5 kg | under 0.13 kg | **drills will probably go in** | goes in, even without its hammer |
| 0.5 to 1 kg | 0.13 to 0.25 kg | may go in | goes in with the hammer, mostly without |
| 1 to 2 kg | 0.25 to 0.5 kg | no | **only with hammering** |
| 2 to 4 kg | 0.5 to 1 kg | no | with hammering perhaps, often part way |
| over 6 kg | over 1.5 kg | **forget it** | **forget full depth**, sticks part way in |

Between 4 and 6 kg nobody can say. (Until 24 December this table was also used for the single drill. That was wrong: of 144 imagined gardens where the drill goes in, it said no in 137.) In dry sand use only the reading at 100 mm: under 0.5 kg (8 mm rod) both go in, over 3 kg neither.

**Date ________ Place ____________ Soil** (dry sand / damp sand / dug bed / settled loam / firm lawn) **____________ Rod ____ mm. Rain in the last 3 days: yes / no**

| Spot | 30 mm (kg) | 60 mm (kg) | 100 mm (kg) | Pull out: 100 / 60 / 30 mm (kg) | Note |
|---|---|---|---|---|---|
| 1 | | | | ....... / ....... / ....... | |
| 2 | | | | ....... / ....... / ....... | |
| 3 | | | | ....... / ....... / ....... | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
| 7 | | | | | |
| 8 | | | | | |
| 9 | | | | | |
| 10 | | | | | |

**Easiest: send a photo of this form in the chat.** Or type it in like `nail_readings_example.csv` (one line for each depth), then `python predict.py my_readings.csv`.
