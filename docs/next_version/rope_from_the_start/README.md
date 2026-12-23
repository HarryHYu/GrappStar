# Never let go of the rope

24 December 2026. This works out option C of [START_AGAIN](../who_gets_stuck/what_would_help/START_AGAIN.pdf): the rover takes a line along **from the start**. **All calculated. Nothing has been pulled, driven or tried.** Page for a first test: [ROPE_FROM_THE_START.pdf](ROPE_FROM_THE_START.pdf). Sums: `sums.py`, [sums.txt](sums.txt).

![Corners, and the line in the wheels](img/rope.png)

## The answer in short

- **The line does not stop the rover by its length.** 50 m of kitchen string on grass need about 0.7 N (0.3 to 1.3). A 2 kg rover pulls about 5 N on loose sand.
- **Corners do.** Each corner of 90 degrees nearly doubles the pull (1.8 times, 1.5 to 2.2). Going in, it doubles what the hand at the end holds back. Coming out, it halves what arrives at the rover.
- **So: good for one corner, a gamble with two, no use with three.** You pull with 100 N (10 kg), the rover gets 55, 30 or 17 N.
- **Best start: drum in the hand of the person, thin line, 0 g on the rover.** A drum on the rover pays only for a small rover with two corners or more. It does not make the rescue any stronger if a person pulls.
- **What probably fails first is not the pull but the wheels:** the line gets into them when the rover reverses or turns on the spot.

## 1. Drag

Friction round a corner is **MEASURED** by a [university team with 1 mm Dyneema line on trees, rocks and posts](https://arxiv.org/abs/2208.10646): 0.26 on smooth bark, 0.38 on redwood (mean of 10 trees), 0.5 on a fire hydrant. The corner formula fitted even on rough shapes, and wet or dry made no clear difference. **Friction of a thin line on grass, sand and gravel is GUESSED** (0.8, 0.5, 0.6). I found no published number. It hardly matters, because the line is so light. Weights of the lines are calculated or guessed.

| Pull at the rover in N, straight | 10 m | 20 m | 50 m |
|---|---|---|---|
| 1 mm Dyneema (0.6 g/m), sand / gravel / grass | 0.03 / 0.04 / 0.05 | 0.06 / 0.07 / 0.09 | 0.15 / 0.18 / 0.24 |
| Kitchen string (1.7 g/m) | 0.08 / 0.10 / 0.13 | 0.17 / 0.20 / 0.27 | 0.4 / 0.5 / 0.7 |
| 2 mm polyester (3.2 g/m) | 0.16 / 0.19 / 0.25 | 0.3 / 0.4 / 0.5 | 0.8 / 0.9 / 1.3 |
| Washing line 4 mm (10 g/m) | 0.5 / 0.6 / 0.8 | 1.0 / 1.2 / 1.6 | 2.5 / 2.9 / 3.9 |

What a rover can pull on loose sand (0.26 of its weight, 0.20 to 0.35): **2 kg: 5 N. 5 kg: 13 N. 20 kg: 51 N.** On firm ground more, uphill less.

**From which length does the line itself stop the rover?** Kitchen string on grass, the hand brakes with 1 N to keep it tight. In brackets the bad case.

| Corners | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 2 kg | 310 m (120) | 180 m (43) | 66 m (0) | **0 m** (0) |
| 5 kg | 880 m (350) | 580 m (190) | 350 m (75) | 170 m (0) |
| 20 kg | 3,700 m (1,500) | 2,600 m (930) | 1,800 m (520) | 1,100 m (250) |

The long ones are sums, not promises: **one tuft or stone that wedges the line stops any rover at once**, and no formula shows it.

## 2. Where is the drum?

| | Drum at the person | Drum on the rover |
|---|---|---|
| The line | slides along behind | lies still, only the drum turns |
| Pull at the rover, 50 m string, brake 0.5 N, 0 / 1 / 2 / 3 corners | 1.2 / 1.8 / 3.0 / 5.0 N | about 0.5 N, always |
| Weight on the rover | 0 g | 85 g of string and a drum of 50 to 100 g (guessed) |
| Keeping it tight, taking it in when reversing | by hand, simple | needs a spring or a motor |
| Pulling the rover out **by hand** | corners eat the pull | the same, and the drum must be locked first |
| If the rover has its own **winch** | - | the rover gets the full pull. Corners even help the anchor |

**So:** a person with a stick to wind on, up to about 50 m and one corner. For a 2 kg rover with two corners the hand's line takes 3 of its 5 N: then the drum belongs on the rover. Those who build such robots mostly [put it on the robot](https://robohub.org/should-your-robot-have-a-tether/).

**Slack** is the hidden enemy. On the volcano test the wheels [dug in while the rope was slack](../who_gets_stuck/CASES.md). A line lying in a quarter circle of 5 m radius is 0.8 m too long: so much comes in before it pulls.

## 3. Knot, place, wheels

- **Place: the back, in the middle, low.** The person is behind, and the rover comes out in its own tracks. The [wide bar of the rope hook](../rope_hook/README.md) can sit there, but it is not needed: here the line never comes off. A 2 kg rover with short axles tips at 38 N if the line pulls at 5 cm, and at **3.8 N** from a mast 50 cm high. So never pull from a mast.
- **Knot: a bowline round the bar or both back holes, its short end taped down.** It holds under load, but [without load it can work itself loose](https://www.animatedknots.com/bowline-knot), and this line is often without load. No slip hook: what lets go by a tug also lets go by accident.
- **If the line itself becomes the trap,** let go at the person's end. For a line that must come back: lead it doubled through the bar, both ends in the hand. Pull one end and it is free, without a knot. It costs twice the line.
- **Turning.** A tight line tied to the edge of the deck touches a wheel when the rover has turned by 75 degrees. From the wide bar 105, with a tail that reaches 20 cm behind the wheels 152. A full turn on the spot always winds it round the rover: turn back the same way. A swivel takes out twist, not this.
- **Reversing.** The wheels run over whatever lies there. The person must take in as fast as the rover comes, 0.3 m each second. **Rule: nobody at the line, no reverse.**
- **A light pull does most of the work.** With 0.5 N (50 g) a string that leaves 5 cm above the ground touches it only 1.7 m behind the rover. With 0.1 N 0.8 m.
- **Mast:** a stick 30 cm high with a clothes peg that holds the string loosely keeps it up for 4 m. The line is still tied low, and in a hard pull it must slip out of the peg.

## 4. How hard can a person pull?

- 30 young men stood on a floor like in a shop, two hands, one pull of 5 s: **135 to 148 N at 30 to 90 cm height, 100 N at 10 cm, 72 N at 160 cm** ([measured](https://www.jniosh.johas.go.jp/en/indu_hel/doc/IH_49_6_696.pdf), pages 698 and 699). So pull at knee to hip height. They were limited by grip too (shoe on floor 0.48).
- For work, [182 N with two hands at 81 cm](https://dam.assets.ohio.gov/image/upload/info.bwc.ohio.gov/forms/PushPullGuidelines.pdf) protects 80 % of people.
- **For a student: count on about 100 N, less on wet grass** (guessed from this). With a line of 1 to 2 mm only with a glove and a stick to pull on. Stop at 15 kg (150 N) in any case.

| Hand needed in N, corners 0 / 1 / 2 | 2 kg | 5 kg | 20 kg |
|---|---|---|---|
| Just begins to slip | 2 / 4 / 6 | 5 / 9 / 16 | 20 / 36 / 65 |
| Dug in, wheels turn slowly | 6 / 11 / 19 | 15 / 27 / 49 | 59 / 107 / 194 |
| Dug in, wheels dead | 31 / 56 / 102 | 64 / 116 / 210 | 211 / 383 / 695 |

The needs come from [which ground](../which_ground/WHICH_GROUND.md) and may be off by a factor of 2 or more. **So one person is enough for 2 and 5 kg up to one corner, except perhaps a 5 kg rover with dead wheels. For 20 kg only if somebody pulls early.** This is the real strength of the idea: the line is already there when the slipping begins.

**Sand bag instead of a person.** On level ground a bag holds about half its weight (guessed).
- **Enough:** to keep a rover from rolling down a slope. 25 degrees: 1.7 kg of sand for 2 kg, 4.2 kg for 5 kg, 17 kg for 20 kg. Also as firm end for a rover with its own winch and turning wheels: 1.2, 3 and 12 kg.
- **Not enough:** with dead wheels (6, 13 and 43 kg). And a bag never pulls: without a winch on the rover it can only hold.
- **One turn round a tree** before the bag multiplies its hold by 11 (5 to 23). Then 1 or 2 kg do.

## 5. The kit, nothing printed

20 to 50 m of kitchen string or brick line, a stick to wind it on, a glove, tape, a barbecue stick or thin bamboo as tail, a clothes peg, a shopping bag for sand, a felt pen for a mark every 5 m. On the rover: about 5 g.

String is for a 2 kg rover. For 5 kg and more take a line whose packet says at least 50 kg.

**The one printed part that would help most: a tail,** a smooth tube 20 to 30 cm long behind the rover, with a round mouth. It takes on the wheels, the likely first failure. The bamboo stick does nearly the same, so **print nothing before the test**. A printed drum comes second, and only for two corners or more. Neither is drawn.

## 6. The test

On the [page](ROPE_FROM_THE_START.pdf), 30 minutes, with the predictions in it. The toy car is taken as 0.7 kg with a pull of 2.4 N on short grass (guessed). The numbers for the wheels are pure guesses. The two that matter: **do two corners cost 3 times the pull, and does the string stay out of the wheels when somebody takes it in?**

## 7. What would kill it, and who does it already

**It is dead if**
1. the way in has three corners, or doors, roots, grates that wedge the line;
2. nobody stands at the edge, or the edge is too far (another planet, a mine);
3. the rover has to turn much on the spot or come back another way;
4. people, bikes or animals cross the line;
5. a radio and "stop when it slips" do it without any line. That is option A, and it helped in more of the 25 cases.

**Who does it already**
- **Sewer robots** drag a cable all day. Makers call drag [their worst enemy](https://blog.envirosight.com/resistance-a-sewer-crawlers-worst-enemy).
- **Planetary test rovers.** One rappels on a line it carries on its own drum, [up to 50 m, on near vertical slopes](https://ewh.ieee.org/conf/icra/2013/workshops/PlanetaryRovers/05-Nesnas,Burdick/nesnas,burdick_paper.pdf). Another pair used [62 m of 1 mm line](https://elib.dlr.de/204330/1/20240517_paper_winch_experiment_ELIB_copyright.pdf) in a volcano crater.
- **Cave and tunnel robots.** The organisers of a big contest told teams to think hard about the limits of a cable. One team used one anyway and had to [manage it carefully around corners](https://spectrum.ieee.org/how-teams-are-solving-the-biggest-challenge-at-darpa-subt).
- **Rescue robots.** One at the World Trade Center was [lost when its rope broke](../who_gets_stuck/CASES.md), and one in a reactor was trapped by its own cable.

**So the idea is old and the problems are known.** What we did not find is a simple table for small rovers: how many corners, which line, which pull. The garden test could give one. We looked only a little.

## What was not checked

Wedging, knots that catch, a line that cuts into sand at a corner, wind, stretch of the line, corners that are sharp stones (they also cut). A measured number for string on grass would replace three guesses at once.
