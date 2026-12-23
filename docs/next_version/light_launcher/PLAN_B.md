# Plan B: the light launcher with the steel springs he owns

**Calculated, nothing built.** Spring law: 4.0 N and 11.4 N more per 10 cm, 165 mm long, about 53 g each. Not weighed yet. Same frame, hook, clutch and small motor as [LIGHT_LAUNCHER.md](LIGHT_LAUNCHER.md). Run `src/planb.py`. Not drawn: only the barrel, the sled and the front would change.

| 250 g anchor, line on | Rubber | **Two steel springs** | Three, drawn only 17 cm | Three, drawn fully |
|---|---|---|---|---|
| Stored | 9.4 J | 9.9 J | 8.2 J | 14.8 J |
| Pull at the hook | 74 N | 68 N | 78 N | 103 N |
| Small motor, share of its short limit | 95 % | **89 %** | 100 % | **129 %: not allowed** |
| Speed | 7.1 m/s | 7.4 m/s | 6.6 m/s | 8.9 m/s |
| Lands at | 4.6 m | **5.0 m** | 4.1 m | 6.8 m |
| Range if my guesses are off | 3.3 to 5.8 m | **4.3 to 5.6 m** | 3.6 to 4.6 m | 5.9 to 7.6 m |
| Barrel | 35 cm | 48 cm | 41 cm | 48 cm |
| Mass | 410 g | 537 g | 586 g | 593 g |
| Mass with 25 % reserve | 510 g | 670 g | 730 g | 740 g |
| Sled hits its stops with | 0.6 J | **1.7 J** | 1.8 J | 3.3 J |
| Worst case without line | 8.4 m | 8.0 m | 6.8 m | 11.4 m |

**What it says**
- **Take two springs, not three.** Three are too strong for the small motor, or they must stop at 17 cm and then throw *less* far than two.
- **Two steel springs are the better first build.** 130 g more and a barrel 13 cm longer buy a throw that is known much better, no ageing, no waiting for rubber, and no rubber question in the letter. The motor, servos, hub, driver and carbon tube must still be bought.
- **Rubber wins only on weight and length.**

**What must change in the drawing**
- Carbon tubes 13 cm longer (two of 45 cm and the two short bars need 102 cm, so one 1 m tube is 2 cm short: print the "up and flat" bars or buy a second tube), and the anchor's rod 4 cm longer.
- One spring on each side, so the sled is pulled straight. That is the second reason against three.
- **The stops.** Steel moves with the sled, so it hits with three times the energy. The soft rings and the glued muzzle were made for 0.6 J. By the same sum the glue falls from factor 2.9 to about 1.7. Longer rings and a screwed muzzle are needed.
- A cord through each spring catches it if it breaks, as in the present launcher.
