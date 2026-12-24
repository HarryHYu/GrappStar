# Could a small rover set the stake by itself?

**On paper yes, but only a thin steel peg, and in soil only with a small hammer. Pressing alone is enough in soft damp sand and in a dug bed, if the rover weighs 5 kg. In dry sand it gets in easily and then holds too little.**

24 December 2026. **We have tested nothing.** **C** calculated, **M** measured by others, **G** guessed. The rover can press with 0.3 to 0.5 of its weight (G): 3 kg gives 0.9 to 1.5 kg, 5 kg gives 1.5 to 2.5. What the stake must hold, wheels turning: 3 kg rover 0.9 kg, careful 1.8; 5 kg rover 1.5, careful 3 (G).

| Steel peg 6 mm, 20 cm (C) | Dry sand | Damp sand | Dug bed | Settled soil |
|---|---|---|---|---|
| Push for all 20 cm, middle (soft to hard ground) | 1.8 kg (0.3 to 12) | 2.5 (0.7 to 9) | 1.3 (0.6 to 3) | 3.3 (1.7 to 6) |
| **Pressed by 3 kg:** depth, then holds | 10 to 17 cm, 0.3 to 0.7 kg | 7 to 12 cm, 0.9 to 2.1 kg | 2 to 20 cm, 0.1 to 3.4 kg | **under 1 cm, nothing** |
| **Pressed by 5 kg:** depth, then holds | 17 to 20 cm, 0.7 to 1.1 kg | 12 to 20 cm, 2.1 to 4.6 kg | 20 cm, 3.4 kg | **0 to 3 cm, nearly nothing** |
| **Hammer:** 200 g falling 20 cm, blows | 2 (0 to 49) | 5 (0 to 37) | 2 (0 to 17) | **21 (6 to 50)** |
| All 20 cm in: holds | 1.1 kg | 4.7 | 3.4 | about 11, then it bends |

- **Too kind:** only the point is counted, no rubbing at the sides. Take two or three times as many blows. The ground's hardness is the big doubt: [others measured](../../next_version/soil_hardness/HARDNESS.md) a factor of 10 and more between two places.
- **Too kind perhaps in all but dry sand:** the holds are from our high sum. By the low one a 6 mm peg all the way in holds 1.0 kg in damp sand and in a dug bed, 2.3 in settled soil. Then only settled soil is left, for a 3 kg rover, and with the hammer ([both ends](../../next_version/anchor_tests/LOW_END.md)).
- **A 2 cm stick is out for pressing:** 14 to 37 kg of push. With the hammer 90 to 340 blows (C).
- **Screwing it in like our drill** does not help in settled soil: the rover lifts itself first, a 3 kg one gets about 4 cm deep ([MACHINE](../../next_version/set_before/machine/MACHINE.md), C). In damp sand it works on paper.
- **Why a hammer helps:** the rover only lifts the small weight. It does not have to press with its own.

## Who has done it?

| Robot | What | Result (M) |
|---|---|---|
| [Robot that sets steel sheets in sand, 2019](https://people.seas.harvard.edu/~jkwerfel/icra19.pdf) | leans on the sheet with its own weight of about 24 kg and shakes it | up to 40 cm in loose sand of a laboratory. On a real beach only **6 to 8 cm.** Without shaking "drastically worse". Its push can reach twice its weight for a moment |
| [Robot for plant stakes, 2023](https://sc.edu/study/colleges_schools/engineering_and_computing/news_events/news/2023/robotics_ai_planting_staking_farming.php) | presses stakes into beds | 8 to 25 pounds of push needed, about 4 to 11 kg. Weight and size of the stake are not given |
| [The "mole" on Mars, 2018 to 2021](https://arxiv.org/pdf/2112.03234) | 0.85 kg, hammers itself down | about 37 cm instead of 3 to 5 m: the soil did not hold it against its own kick. We saw only the search excerpt |

**Not found:** a rover of 3 to 5 kg that sets its own anchor before a bad place and later pulls itself out with it.

## Questions

1. How does the rover know that the bad place comes? Without that no stake helps.
2. How does it keep the peg upright, and the rope at the ground?
3. How does it get the peg out again, or does it leave it there and carry several?
4. How many blows does your ground need? **No robot is needed for this:** a 6 mm steel peg and a 200 g weight dropped 20 cm through a tube. Count the blows to 20 cm.
5. Is it simpler to go round, or to drive back at the first slip? Both cost nothing.

*Sums: [by_itself.py](by_itself.py), [by_itself.txt](by_itself.txt). The stake set by hand: [STAKE.md](../STAKE.md).*
