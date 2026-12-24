# Which launcher parts must be black?

24 December 2026. Made by `which_black.py`. **Everything is calculated, nothing black has been printed.** No shape changes.

**Answered: all of them. No black part of the launcher becomes ordinary plastic.** This page began as a proposal to save seven. The launcher team checked it part by part and said no: [WHICH_BLACK_ANSWER](../../../review/attack_launcher/WHICH_BLACK_ANSWER.md). The first version of this page was wrong.

**Nothing more is bought now. One 750 g roll covers the dart and the whole launcher worked by hand (605 g); the motor side comes after that, and its last three parts (disc, loose ring, cover) wait until the launcher has worked by hand.** In the 605 g are three prints of the dart once more. Without them it is 525 g, 215 g left. All black prints together: 769 g, 29 g more than the roll gives, even when nothing fails.

## Why the seven stay black

How many times stronger than the load the part would be **in ordinary plastic**. The project asks for 1.5.

| Part | Black | In use | When the motor's fuse breaks | Why black |
|---|---|---|---|---|
| Winch shaft | 63 g | 3.5 | 1.03 | too weak: its six sided end is only 16.8 mm across. The first version used 19.8 mm and said 1.7 |
| Winch gear, 20 teeth | 31 g | 1.9 | 1.51 | just at the limit |
| Winch collar | 27 g | 9.1 | 2.74 | when it sticks, the sled can hang on the line. Nobody knows how ordinary teeth wear |
| Motor shaft | 28 g | 3.8 | 1.74 | heat |
| Drive disc on the white wheel | 18 g | 6.4 | 2.99 | heat |
| Loose ring | 12 g | 18.4 | 8.75 | heat |
| Cover on the gearbox | 88 g | 14.6 | 6.86 | heat |

**The fault behind the winch parts:** the sled falls into the line and hangs there. Then the springs pull through line, drum, collar, winch shaft and gears, while an adult goes near to cut the line. If one of them breaks then, the sled shoots.

**Heat:** the rover paper calculates 22 to 27 degrees above the air for the motor, with 10 minutes pause between missions (section 6 of [ROVER_FIT](../../../rover/ROVER_FIT.md), good to about half, the motor is guessed). In a shed of 35 degrees that is 57 to 62. Bambu Studio's own profile takes 45 as the point where ordinary plastic turns soft.

The others were never in question: sled, gear axle, pins, keys, yoke and sleeve carry the springs (rule D64). Main shaft and small motor gear in ordinary plastic: only 1.5 and 1.5.

## What one roll covers, and what if a plate fails

In the order of printing. A print fails once, at its very end, and nothing of it can be used: that is the worst case.

| Print | This print | All together | If it fails once: launcher by hand, and the motor side? |
|---|---|---|---|
| First small piece, peel test | 13 g | 13 g, 727 g left | by hand yes, 202 g left, motor side too |
| Dart, go 1: leg and small pieces | 11 g | 24 g, 716 g left | by hand yes, 203 g left, motor side too |
| Dart, go 2: arms, caps, trays | 26 g | 50 g, 690 g left | by hand yes, 189 g left, motor side too |
| Two drills | 16 g | 66 g, 674 g left | by hand yes, 199 g left, motor side too |
| Two more drills, for the bucket test | 16 g | 82 g, 658 g left | by hand yes, 199 g left, motor side too |
| Dart, go 3, last: the body | 53 g | 135 g, 605 g left | by hand yes, 162 g left, motor side too |
| Launcher's fit test | 46 g | 181 g, 559 g left | by hand yes, 169 g left, motor side too |
| Launcher, sled and small parts | 122 g | 303 g, 437 g left | by hand yes, 93 g left, motor side no |
| **Launcher, tall parts** | 222 g | 525 g, 215 g left | **launcher by hand is 7 g short** |
| Launcher, motor side | 123 g | 648 g, 92 g left | the launcher by hand is done, this waits |
| Three parts on the wiper motor | 121 g | 769 g, 29 g short | the launcher by hand is done, this waits |

**The tall parts are the only plate whose loss one roll cannot carry.** 7 g short is less than our guesses are good for, so it may just fit. Do not count on it. So:

1. **Print the tall plate last of the launcher by hand.** Then the roll tells the truth: weigh it, and everything else is there already. The motor side comes only after it.
2. **Better: print it in two goes.** Open the file, delete winch shaft and collar, print yoke and sleeve (132 g). Then the same file, the other two (93 g). One start more, and when the bigger half fails, 80 g are still left. Nothing else in the file changes, all stays 100 % full.
3. **It stopped near the end?** Collar and sleeve are whole at 92 % ([the pieces](../launcher_pieces/README.md)). Then only yoke and winch shaft again, 140 g: 75 g left.
4. **Last of all the three parts on the wiper motor.** They fit on no roll of 750 g together with the rest.

**Two bad days:** the dart uses its whole reserve (body, go 1, drills once more, 80 g) and the tall plate fails too: 87 g short. In two goes: the roll is used up to the last gram, so do not count on it either.

**On a 500 g roll:** the dart, the fit test and the sled plate fit (303 g). Then 187 g are left: enough for yoke and sleeve alone, not for the winch shaft and collar too.

**What is in the grams:** out of the sliced files of today, parts, supports and rim. The program does not count what the printer pushes out to clean itself: 3 g for every start and 10 g at the end of the roll are GUESSED. Weigh the roll before and after the first small piece, then we know. How: [BLACK_ROLL.md](../../../../kedge/round11/BLACK_ROLL.md). A print file has changed? `slice_all.py`, then `which_black.py`; `docs/build/test_black_roll.py` goes red until then.
