# Where the lines of DECIDE.pdf come from

One page for the owner of a small rover: [DECIDE.pdf](DECIDE.pdf). 24 December 2026. **None of our machines has been tested.** "Calculated twice" means that two programs or teams agree on the sum. It does not mean that the guesses in it are right.

![Decide](decide.png)

| End | What it says | How sure | From | Which of our tests would change it |
|---|---|---|---|---|
| 1 Do nothing new | a blocked small wheel needs 0.5 to 0.97 of its weight | measured by others, three laboratories | [WHEELS_MEASURED](WHEELS_MEASURED.md) | [sand test](../which_ground/SAND_DAY.md), morning 1 |
| | so about 3 kg of pull for 3 kg, sunk to the axles | guessed | [PULL_SECOND_OPINION](../which_ground/PULL_SECOND_OPINION.md): 1.2 times the weight, 0.5 to 2.1 | the same |
| 2 Stop when the wheels slip | likely enough in all 3 loose soil cases, 6 of all 25 | judged by one person from reports of others | [WHAT_WOULD_HELP](../who_gets_stuck/what_would_help/WHAT_WOULD_HELP.md) | |
| | too late after a tenth of a turn to several, soonest with ribs | calculated twice, the sums do not agree. It hangs on the push of the motor, a guess | [POINT_OF_NO_RETURN](../who_gets_stuck/point_of_no_return/POINT_OF_NO_RETURN.md) | [TURN_TEST](../who_gets_stuck/point_of_no_return/TURN_TEST.pdf) |
| 3 Bigger wheels with ribs | ribs lift the push from 0.19 to 0.31 (10 mm) and 0.35 (15 mm) of the load | measured by others on one 31 cm wheel, read off a figure | [paper](https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0376.pdf) | |
| | help needed in under 1 of 100 crossings against about half (42 to 84) with narrow smooth wheels. They would weigh about 490 g and print 16 to 17 h (told by the team, their page is not merged yet) | calculated once with a rule fitted to measured wheels. How steep and soft a crossing is: guessed. Attacked and fitted again to 18 measurements; the half is still stretched | [WHICH_WHEEL](../../../jetson_smart/WHICH_WHEEL.md), smart rover team; [WHEELS_FIRST](../wheels_first/WHEELS_FIRST.md) | [DIG_IN](../../../jetson_smart/DIG_IN.md) |
| | 58 of 100 "no machine" at 3 kg: 65 with narrow smooth wheels, 51 with the best | calculated once more with the new wheel rule | [wheels_new_fit.txt](wheels_new_fit.txt), [RIBS](../wheels_first/RIBS.md) | table test in RIBS |
| | with ribs a slipping wheel stood 28 mm deep, a smooth one 17 | measured, the same paper | | |
| 4 Nothing we know helps | "no machine" in 76 / 88 / 94 of 100 at 5 / 10 / 20 kg, 89 to 98 with blocked wheels at 3 kg | calculated twice, from guesses | [one_rule.txt](one_rule.txt), [today.txt](today.txt), [BREAK_IT](BREAK_IT.md) | sand test, morning 1 |
| | up to 5 degrees uphill | calculated once | [USE_THE_SCOOP](../use_the_scoop/USE_THE_SCOOP.md) | |
| | a second rover | calculated once from guessed grip: 0.6 of the stuck one's weight (0 to 2) | WHAT_WOULD_HELP, 4.2 | |
| 5 Lay out a scoop | 32 of 100, 17 with 30 % less hold | calculated twice, from guesses | [scoop_checked](../scoop_checked/README.md) | sand test, morning 2 |
| | about 30 N when it digs in | three sums agree within a factor of 1.6 | the same | |
| | whether it digs in | with a front edge filed to 0.3 mm it slides in 4, 5 or 18 of 100 sands (104 g). As printed, 0.5 mm, in 78 by one sum. New files print it at about 0.32 mm: 10 | the same, [EDGE](../scoop_edge/EDGE.md) | drops of the small scoop |
| | a 250 g plough of others held 75 N | measured by others | [paper](https://aschepelmann.github.io/papers/ICRA2025.pdf) | |
| 6 Small screw, set before | 10 of 100 in settled soil, 18 in a dug bed, 3 kg rover. **Both 0 if our low sum for the soil is right** ([both ends](../anchor_tests/LOW_END.md)) | calculated twice, from guesses | [one_rule.txt](one_rule.txt) | [first hour](../set_before/machine/FIRST_HOUR.md) |
| | turning leaves about half of the push | measured by others | [TURNING](../drill_bite/turning/TURNING.md) | |
| 7 Everything else | no job where the dart is best for pulling | one list, one judge | [WHERE_THE_DART](WHERE_THE_DART.md) | |

**The 32 are a scoop laid out by hand.** It needs no letter and no launcher. A thrown one is out: today's light scoop holds after only 12 to 17 of 100 throws, calculated ([THROWN](../scoop_tips/THROWN.md)).

**The ends of 3 and the ends of 4 to 6 count different things:** crossings there, imagined places here. Do not add or compare them.

**Careful: all shares of 100 stand on a middle of about 0.4 of the weight for turning wheels.** Two numbers of others say about 0.6 ([PULL_TO_WEIGHT](../../report/PULL_TO_WEIGHT.md)). Then "no machine" comes out in 80 of 100 at 3 kg and not in 58, the scoop in 15 and not in 32, the small screw in 5 and not in 10. At 5 kg it is 98 and not 76 (last lines of [one_rule.txt](one_rule.txt)). The order of the questions stays.

**Weak points:** the order of the questions is one person's judgement. "Over about 3 kg" is a line drawn through a slope: 58 of 100 at 3 kg, 76 at 5. Nobody outside the project has tried the page. **Best check: give it to somebody with a small rover and watch where they stop reading.**

Made by `make_decide.py`, text of end 3 in `decide_wheels.json`.
