# Standing in the hole: the best way out with the own wheels

24 December 2026. Dry sand, cart or rover of 2 to 5 kg, 4 or 6 wheels of 95 x 14 mm. **Nothing here was tested by us.** Measured = by the people in the source. Calculated = `src/out.py`, all numbers in [src/out.txt](src/out.txt). Test page: [WAY_OUT_TEST.pdf](WAY_OUT_TEST.pdf).

## 1. The answer in short

1. **Stop the wheels first.** Every extra turn makes every way out harder.
2. **Then straight back in the own track, all wheels, slowly, in one very short try.** If it does not move, stop again.
3. **It works only in a shallow hole.** By sum 2, when every wheel has dug itself in, it works up to about **2 mm** deeper than the normal track (0 to 8). When only two of four wheels have dug in: about **9 mm** (0 to 25). Two of six: about **18 mm** (0 to 40). By sum 1 almost nothing works, whatever the depth.
4. **What helps most without a new motor: take weight off the wheels that are deep.**
5. **The really good ways need extra motors** that move the wheels against each other or lift them. Two of them freed test rovers that were already stuck.
6. **Dangerous, because they dig: more speed, turning on the spot, and turning one wheel alone on a stiff frame.**

A half wheel deep hole is not a job for the own wheels of our rover. Then a rope, a hand or a spade is needed.

## 2. How the sums work

Push of the wheels against pull of the hole, both as a share of the weight.

- **Push of rolling wheels: 0.26 (0.20 to 0.35).** Measured 0.25 and 0.27 for a 400 kg rover on test soil [P]. For our small wheels this is a guess.
- **Pull of the hole:** the two sums of [point of no return](../point_of_no_return/POINT_OF_NO_RETURN.md). **Sum 1** takes the hardest moment at a steep wall (high side). **Sum 2** spreads the lifting over the way (low side). The truth should lie between.
- **The ranges are too narrow.** They hold only what I varied. Take every number as good to a factor of 1.5 at best.

**Straight back, level sand. Can the push of 0.26 do it?** Depth is measured from the flat sand to the lowest point of the wheel. One axle height is 47.5 mm.

| | Sunk to a quarter (12 mm) | half (24 mm) | three quarters (36 mm) | the axle (48 mm) |
|---|---|---|---|---|
| **2 kg, 4 wheels, all sunk**: sum 1 / sum 2 | 0.20 / 0.10 | 0.85 / 0.45 | 0.85 / 0.66 | 0.85 / 0.85 |
| 2 kg, 4 wheels, two sunk | 0.20 / 0.10 | 0.52 / 0.28 | 0.52 / 0.38 | 0.52 / 0.48 |
| 2 kg, 6 wheels, two sunk | 0.29 / 0.14 | 0.42 / 0.24 | 0.42 / 0.30 | 0.42 / 0.37 |
| **5 kg, 4 wheels, all sunk** | 0.16 / 0.10 | 0.32 / 0.16 | 0.85 / 0.48 | 0.85 / 0.68 |
| 5 kg, 4 wheels, two sunk | 0.18 / 0.10 | 0.26 / 0.13 | 0.52 / 0.29 | 0.52 / 0.39 |
| 5 kg, 6 wheels, two sunk | 0.20 / 0.10 | 0.38 / 0.18 | 0.42 / 0.26 | 0.42 / 0.32 |

- The heavier cart looks better at the same depth only because it stands deeper from the start (about 23 mm against 13 mm at rest). **What counts is how much deeper the wheel is than its own track.**
- **Six wheels help if only some of them are in the hole.** If all six are in, they do not help.

## 3. The ways, ranked for a rover without extra motors

| | Way | Verdict | How sure |
|---|---|---|---|
| 1 | Stop at once | **always** | 95 % |
| 2 | Straight back, slowly, short | **first try** | 80 % that it is the best first move |
| 3 | The same with weight taken off the deep wheels | **better, if something heavy can be moved** | 70 % that it helps |
| 4 | Gentle to and fro without slipping | only if it already moves a little | 45 % |
| 5 | Small steering swings while it moves back | only with steered wheels, only once it moves | 30 % |
| 6 | Crab, all wheels turned the same way | last, only with four steered wheels | 25 % |
| - | **More speed** | **dangerous** | 80 % |
| - | **Turning on the spot** | **dangerous** | 80 % |
| - | **One wheel after the other, stiff frame** | **dangerous and useless** | 85 % |

With extra motors: **push and pull (inching)** and **wheel walking** come before number 3.

### 3.1 Straight back, slowly, short
- **Physics:** the track behind has just carried the rover, so it is pressed and has no new wall. The wheel must climb only its own hole. But a wheel that slipped forward has thrown loose sand behind itself, so a small heap may be in the way.
- **Others:** [4x4 Australia](https://www.4x4australia.com.au/gear/4x4-recovery-guide-the-basics) calls backing up in the own tracks the first tool, for cars. The [Spirit team](https://www.planetary.org/articles/2204) also chose the way back over the old tracks, because the level track spares the climb onto unbroken crust. Spirit moved only [34 cm in the last weeks](https://www.universetoday.com/articles/spirit-hunkered-down-for-winter-stuck-forever-maybe-not) and never got out, with four working wheels of six.
- **Sum:** the table above. **Needs:** nothing new.

### 3.2 Slow or fast?
- **Physics:** sand needs time to flow back under the wheel. A fast rib finds only loosened sand, throws it out and grips less.
- **Others, closest to our size:** a [250 g rover with two ribbed wheels of 100 x 25 mm](https://www.mdpi.com/2226-4310/12/2/115) on moon-like powder, Figure 15, read by eye. On the flat after 70 cm: sunk 7 mm at 6 turns a minute, 8 mm at 10, 15 mm at 14. On 5 degrees: 10 mm, 14 mm, and **at 14 turns a minute it got stuck after about 33 cm, 21 mm deep.** That is a rim speed of only 7 cm/s. At 3 and 5 cm/s it got through.
- **Against it:** a [test with bigger wheels](https://arxiv.org/pdf/2306.02167) found sinkage a little smaller at 0.2 m/s than at 0.1 m/s, and growing above that. So "slower is better" has a lower end, and our sand is not their powder.
- **Sum:** neither of my sums knows speed. What I can say: a run-up lifts the rover by its speed squared: **2 mm at 0.2 m/s, 13 mm at 0.5 m/s, over 1 m for a car at 5 m/s.** That is why momentum helps a car and not our rover.
- **Needs:** motors that turn steadily at about 3 to 5 cm/s at the rim, 6 to 10 turns a minute. Many cheap gear motors can't do that under load.

### 3.3 Weight off the deep wheels
- **Physics:** only the load on the deep wheels must be lifted out. The other wheels stand on firm sand and push with what they carry.
- **Others:** the [NASA test rover ERNEST](https://arxiv.org/pdf/2606.06790) (75 kg) shifts load between its wheels. On wet sand at 20 degrees it climbed where the passive frame dug in. It avoids digging in; I found no test that frees a dug in rover by weight alone.
- **Sum, 2 kg, two of four wheels 28 mm deep:** 0.52 / 0.32 of the weight with half the load on them, 0.39 / 0.25 with 30 %, 0.33 / 0.21 with 20 %. **So the need falls by about a quarter to a third, and by sum 2 just under the push.**
- **Needs:** a battery on a slide or an arm, one motor. It must not tip over. Weight on the wrong end makes it worse, so the program must know which wheels are deep.

### 3.4 To and fro
- **Physics:** each swing makes the hole longer and its wall flatter, and presses the sand. But every slip digs again.
- **Others:** an old trick for cars ([Isuzu UTE](https://www.isuzuute.com.au/experience/featured-articles/getting-unstuck-part-1?tabId=1)), partly by momentum. No measurement found for small rovers.
- **Sum, 2 kg, 4 wheels, 28 mm deep:** a hole made 3 cm longer needs 0.71 / 0.34 in place of 0.85 / 0.54. But the 3 cm must be won first. **A rover that can't move at all can't rock.**
- **Needs:** nothing new, but a program that stops at the first slip.

### 3.5 Steering swings, and crab
- **Physics:** a turned wheel pushes sand aside with its flank. That widens the hole, but the flank is a longer wall than the front.
- **Others:** [Isuzu UTE](https://www.isuzuute.com.au/discover/featured-stories/getting-unstuck-part-2) advises quick swings of 45 degrees for cars, once there is a hint of movement. The Spirit team [tested crab moves of 20 and 60 degrees](https://phys.org/news/2009-07-rover-crabwalk.html) in a sandbox. I found no published result that says they were better.
- **Sum for pure sideways pull, 4 wheels 28 mm deep:** 0.96 of the weight at 2 kg (0.67 to 1.33), 0.68 at 5 kg. **That is several times the push.** Crab at a small angle needs less, I did not calculate it.
- **Needs:** two to four steering motors.

### 3.6 Turning on the spot, by driving left and right against each other
- **Physics:** all wheels scrape sideways and dig at the same time.
- **Others:** a 470 kg robot sank to its belly by [turning on itself](https://arxiv.org/pdf/2506.16593) (page 16). The makers of a warning for polar robots write that a turn makes getting stuck much more likely ([warning method, 2022](https://par.nsf.gov/servlets/purl/10387711)).
- **Sum:** about 0.7 times the sideways need: 0.67 of the weight at 2 kg, 0.48 at 5 kg. **Over the push, so the wheels only dig.**

### 3.7 One wheel after the other
- **Physics:** a standing wheel holds well, a rolling one pushes weakly. On a stiff frame the one turning wheel must drag the three standing ones.
- **Sum:** push 0.07 against a hold of 0.68. **It can't move and digs one hole after another.** Not even one wheel rolls out, because the frame holds it.
- It becomes good only if the wheels can move against each other, see below.

## 4. Two ways with extra motors, measured by others

**Push and pull (inching).** Half of the wheels stand and hold, the others are moved by changing the wheelbase. Then they swap.
- A [400 kg rover in very soft test powder](https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf) [P] was first driven until it hardly moved and its rear hubs almost touched the ground. When it began to inch, **the sinkage went down at once and it moved again.** Pull measured on firmer test soil: 33 to 37 % of its weight, against 25 to 27 % when rolling.
- Its wheels turned at most 1.3 times a minute.
- **Sum for ours:** two standing wheels hold about 0.45 of the weight (0.42 to 0.48), rolling gives 0.26.
- **Needs:** one or two strong motors that change the wheelbase. A new rover, not a new program.

**Wheel walking and lifting single wheels.**
- The [ExoMars test rover](https://www.esa.int/media/rover-escapes-from-sand-trap), front wheels almost buried, walked out: 2 m in about 20 minutes.
- A [30 cm long mini rover](https://crablab.gatech.edu/pages/publications/pdf/2020-ScienceRoboticsCombined.pdf) that had buried itself by spinning got going again when it lifted and swept one leg after the other while the wheels turned. It did so in poppy seeds, level, in seven runs. This is the closest to our size.
- **Needs:** one or two more motors on each leg.

## 5. The test

[WAY_OUT_TEST.pdf](WAY_OUT_TEST.pdf): printed cart or toy car, 2 kg, two wheels pressed in to 27.5 mm, 16 pulls with the luggage scale, about 30 minutes. Our guess in kg:

| Way | Sum 1 | Sum 2 |
|---|---|---|
| Straight back | 1.0 | 0.6 |
| Weight over the other two wheels | 0.8 | 0.5 |
| Swung gently first | 0.9 | 0.4 |
| Sideways | 1.5 (1.1 to 2.2) | the same |

What the wheels of a 2 kg rover could push: about 0.5 kg (0.4 to 0.7).

**What it does not show:** the scale pulls, the wheels do not. Slipping, speed and digging deeper are missing. That needs a toy car with a motor: the second half of the sheet, if there is one at home.

## 6. The rule for the program

Our program does not drive, a person does. So these are words for the driver, until somebody decides otherwise.

1. **Warning comes: wheels off, at once.** Not faster, no turning on the spot.
2. **Camera blind, belly on the sand or wheels more than half under: leave them off and call a person.**
3. **All wheels straight back, slowly** (3 to 5 cm/s at the rim), for **4 cm of rim**, then off.
4. **Came at least half of that way? Do step 3 again,** until it has come one rover length. Then stop and look for another way.
5. **Came less than half? One more try, then off for good** and call a person.

**Why 4 cm:** with ribbed wheels the best guess for the point of no return is 0.1 to 0.2 turns, that is 3 to 6 cm of rim. Two failed tries use 8 cm and may already be too much. The numbers 4 cm, half and two tries are **my choice**, not measured.

**Can the camera see it?** The detector team tried it (branch helper/smart-rover, `jetson_smart/smart_rover/backout.py`): in clean, made up clips on photos of real ground, 2 cm were read as 1.9 to 2.1 cm. They compare still pictures from before and after the push. **Not tried with a real camera.** A camera height that is 20 % wrong makes the way 20 % wrong. The camera can't see whether the belly lies on the sand or how deep the wheels are: a person must look before the first push.

## 7. Not opened, so not used

News pages of the American space laboratory about the tests of 2005 and 2009 and a long paper about Spirit refuse programs. A thesis about recovery with broken wheels did not load. So the best record of what the Mars teams tried is missing here. Before each fetch the script asked the site's robots file. I did not read the full terms of every site.
