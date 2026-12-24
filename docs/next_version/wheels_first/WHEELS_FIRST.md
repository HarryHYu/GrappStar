# Good wheels first: does it stand?

24 December 2026. An attack on one sum, [WHICH_WHEEL.md](../../../jetson_smart/WHICH_WHEEL.md). **Nothing was tested by us.** MEASURED = by others, most of it read off their figures by eye. Again: `python wheels_first.py`, all numbers in [wheels_first.txt](wheels_first.txt). One page to print: [WHEELS_FIRST.pdf](WHEELS_FIRST.pdf).

## The answer

1. **"Good wheels first" stands.** A 3 kg robot on ribbed wheels of 15 x 5 cm still needs help in under 1 of 100 gentle crossings of dry sand, in 1 to 5 of 100 steeper ones. No single measured wheel carries that.
2. **"Narrow wheels need help in 89 of 100" does not stand.** Better: **about half, 42 to 84.** The old number lay outside all wheels it had seen.
3. **New: ribs and 5 cm of width do most of it.** On paper wheels of 9.5 x 5 cm with 3 mm ribs already come to about 1 of 100. Four big wheels (490 g, 16 hours of printing) are for steeper sand.
4. **It is about how steep, not about "of 100".** How steep a crossing is, was guessed. Safer to say: **ribbed 15 x 5 cm wheels climb about 17 degrees of loose dry sand, 9.5 x 5 cm about 13, the narrow smooth ones about none.** Dunes have a steep side of [32 to 35 degrees](https://arxiv.org/pdf/cond-mat/0203040). No wheel here climbs that.

![Measured wheels, old and new rule](wheels_first.png)

## 1. The ten wheels, and eight more

The rule needs one number for each wheel, the **load**: weight on the wheel, divided by (weight of the sand x width x diameter x diameter). Ours, 15 x 5 cm with 0.75 kg on it: **0.45**. The ten lie at 0.22 to 0.99, so ours lies between them. But the measured wheels carry 2 to 8 kg each, and a real wheel of just this size is not among them (nearest: 15 x 10 and 20 x 5 cm).

**Each left out once: 0.1 of 100 every time. A whole laboratory left out: still 0.1** (steeper sand: 1.0 to 1.7). It never comes near 10.

**But one input was wrong.** For four of the ten the weight was missing in the [slides](https://ewh.ieee.org/conf/icra/2010/workshops/PlanetaryRovers/05-Yoshida-Traction/Yoshida-Traction.pdf), and the sum took 4 kg. [The paper of the same laboratory about the same nine wheels](https://k-nagatani.org/pdf/2010-iSAIRAS-STO-online.pdf) says **6 kg on two wheels** (page 2). With that, and with wheels the sum had never seen:

| MEASURED wheels | Load | Push / weight, measured | Old rule |
|---|---|---|---|
| Nine wheels, 12 and 20 cm, ribs, five of the six | 0.33 to 1.5 | 0.17 to 0.37 | 0.02 to 0.06 too low |
| The narrow one of them, 12 x 5 cm | 3.0 | 0.14 | minus 0.01 |
| Four narrow wheels in one line, 10 x 4 cm (slides, pages 15 and 26), 1.5 to 3 kg each | 2.5 to 5 | **0.23 to 0.13** | **0.01 to minus 0.19** |
| [Smooth wheel, 20 x 7.5 cm](https://carleton.ca/mdl/wp-content/uploads/Irani_Dynamic-Wheel-Soil-Model-for-Lightweight-Mobile.pdf), at 50 % slip | 0.3 to 1.4 | 0.16, 0.07, 0.03 | 0.21, 0.08, 0.03 |

Our narrow cart wheel has a load of **4.0**. There the old rule was much too dark for wheels with ribs. For smooth ones it was good up to 1.4, further nobody has measured. Three wheels of 33 cm still held at 20 degrees, so for them we only know "more than 0.36".

**Fitted again to all 18** (push = 0.09 smooth, 0.25 low ribs, 0.31 high ribs, minus 0.078 x ln of the load; largest error 0.06):

| 3 kg, dry sand | Old: help in 100, gentle | **New, gentle** | New, steeper | Climbs about |
|---|---|---|---|---|
| 9.5 x 1.4 cm, smooth | 89 | **53** (42 to 84) | 52 | 0 degrees |
| The same with 3 mm ribs | 74 | **11** (6 to 55) | 18 | 8 |
| 9.5 x 5 cm, smooth | 23 | **21** | 24 | 5 |
| 9.5 x 5 cm, 3 mm ribs | 6 | **1** (0 to 3) | 5 | 13 |
| 9.5 x 5 cm, 1 cm ribs | 1 | **0** | 2 | 17 |
| **15 x 5 cm, 5 mm ribs** | 0 | **0** | 1 | 17 |
| 15 x 5 cm, 1.5 cm ribs | 0 | **0** | 0 | 20 |

Gentle and steeper: slopes spread by 6 and 10 degrees. In brackets: with other forms of the rule, without the four wheels in line or without the 12 x 5 cm one too.

**Weak point of the new fit:** the four wheels run behind each other in one rut, which may help them. Their diameter (10 cm) and ribs (3 mm) are not written down: I took them from the photo and the length.

## 2. What the sum does not know

| | What I can say | Changes "good wheels first"? |
|---|---|---|
| **Steep loose sand** | CALCULATED: at 15 degrees 6 of 100 do not get over with the big wheels, at 20 degrees 49, at 25 degrees 94. 8 and 18 of 100 then need help | **Yes. Over 15 degrees no wheel here is safe** |
| **Softer sand** | a third worse: 0 to 3 of 100. **Twice as bad: 10 to 16** | **Yes, this is the way over 10** |
| **Digging on the spot** | in the sum, but guessed. Digs 3 times as fast: under 1 of 100 | No |
| **Turning on the spot** | MEASURED on a 4 wheel robot that steers like a tank: the inner wheels sink deeper in tight curves, and wide curves cost less than turning on the spot ([source](https://easychair.org/publications/preprint/mxPZ/open)). Not in the sum | Open. Rule: on sand drive wide curves |
| **Ripples** | not in the sum, I looked for no number. A bump shorter than the wheel should matter less than a slope (a guess) | Probably not |
| **Wet sand** | damp: better, but only through a sticky moon soil. Full of water, as at the edge of the sea: nothing found | Open. **Stay off it** |
| **Gravel** | not in it. The rule is for grains much smaller than the ribs | Open |
| **Loose garden bed** | no measurement found | Open |
| **Driving speed** | the nine wheels turned at 2 cm a second. At 30 cm a second: 0 to 2 of 100 | Hardly |
| **A motor that is too weak, the belly on the sand** | not in it | Can spoil everything |

## 3. The smallest test that can prove it wrong

**One small wheel, two weights.** A big wheel is good, says the rule, because it carries **little weight for its size.** So the same wheel must pull a much smaller share of its weight when it is loaded heavily. If not, the size of a wheel does not matter, and "good wheels first" falls. This load rule is MEASURED by others for pairs of wheels ([source](https://arxiv.org/pdf/1604.02490)), not for ours.

**After `WHEEL_CHECK.md`, same tray, motor, guide and cup, about 25 minutes more (a guess).** An adult is there. **Battery out before a hand goes to the wheel.** Glasses on.

1. Take the plain wheel P. Make two packets of coins: with one the wheel shows **47 g** on the scale, with the other **170 g**. 170 g on this wheel is like 3 kg on the narrow cart wheels. The coins go on the pencil, right above the wheel, as in step 2 of [DIG_IN.md](../../../jetson_smart/DIG_IN.md). Else it tips over.
2. Stir and smooth the salt before every run. **Battery out, then before every run scoop out a lane 2 cm deep in the salt under the motor, 3 to 7 cm beside the wheel.** Else the motor can touch the salt: we expect the heavy wheel to sink 11 to 17 mm, and there are only 14. First 47 g: which is the heaviest cup that it pulls 20 cm far, twice? Go up in steps of 2 g.
3. Then 170 g. First **without** a cup. Does it drive at all? Then the heaviest cup, as before.
4. Then 47 g once more. A different cup than in step 2? Take the middle.
5. The motor touches the salt all the same or gets hot: stop, write it down. This is no result.

| | Heaviest cup, g |
|---|---|
| 47 g on the wheel, first / again | ______ / ______ |
| 170 g on the wheel | ______ |
| **Heavy divided by light** | ______ |

**Our guess, written before any try: the heavy wheel pulls 1.7 times the cup of the light one (0.6 to 2.8), about 16 g (5 to 28).** (The first guess, some hours older, said 10 g. The light wheel is now expected to pull 10 g, not 6.) If only the weight counted, it would be 3.6 times.

| You see | It means |
|---|---|
| **3 times or more** | **The rule is wrong. "Good wheels first" falls,** at least the part about size |
| under 3 times, but it drives | The rule holds here. Close to 3: do it again on another day |
| 170 g does not even drive without a cup | The old rule was right about narrow wheels, they are nearly always stuck. Good wheels count even more |

**The part about ribs** is tested by `WHEEL_CHECK.md` itself: NO GO there means that ribs do not help. **What neither can show:** a real rover, a slope, 15 cm.

## 4. What it would be worth to others

- **If you build a small robot for sand, look at its wheels before you add any rescue machine.** By this sum ribs and 5 cm of width do more than any anchor we have drawn.
- **Divide the weight on one wheel by its width and twice by its diameter.** With kilograms and decimetres: 3 kg on four wheels of 15 x 5 cm is 0.75 / 0.5 / 1.5 / 1.5 = 0.67. Under 1 looks good, over 3 looks bad, and smooth wheels are bad much earlier.
- **Know the slope at which your wheels give up, and turn round before it.** For ribbed wheels that is about 13 to 20 degrees, not the 32 of a dune.

**What is already known:** that bigger and wider wheels slip less, and that diameter counts more than width ([the nine wheel test](https://k-nagatani.org/pdf/2010-iSAIRAS-STO-online.pdf)). That ribs help ([same laboratory, 2012](https://www.jstage.jst.go.jp/article/jsmermd/2012/0/2012__1A2-L06_1/_article/-char/en)). That weight, width and diameter belong together in just this way ([the load rule, 2017](https://arxiv.org/pdf/1604.02490)). **So the physics is not ours.** Ours would be one table for robots of 2 to 5 kg, from 18 wheels of others. In two short searches we found no such table, that does not mean there is none. **It is worth something only after somebody has measured.**

## 5. Sentences that have to change

- "on our narrow cart wheels in 89" becomes "on our narrow, smooth cart wheels in about half of them".
- "15 centimetres high" is no longer the point: "ribbed wheels, 5 centimetres wide" is.
- `WHICH_WHEEL.md` said "Height and width count more than ribs" (corrected by its team on 24 December): not for a narrow wheel. There ribs bring it from 53 to 11, and more width without ribs only to 21.
