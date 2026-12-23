# A light launcher: about 0.5 kg instead of 6

December 2026. **Everything here is calculated or guessed unless it says "measured". Nothing was printed, weighed, thrown or pulled.** It is a tool that throws one blunt, slow garden anchor on a line, and winds the line in again.

> **Do not build this before an adult has asked in writing and has the answer.** The draft letter to the police registry (`docs/safety/LETTER_FIREARMS_REGISTRY.md`) describes the present machine and says "no rubber or elastic band". This one has rubber, so an answer to that letter does **not** cover it. I do not know what the law says about it: the state's law site does not let programs in, so I opened no source. If the adult wants to ask about this design as well, two sentences to add:
>
> *"A later version would use four stretched rubber (latex) tubes instead of steel springs, storing at most 12 joules together, to throw the same kind of blunt anchor on a line. The sled would be held by a hook that a small electric motor lifts on a command from a computer: does the rubber, or the hook, change any of your answers, for example because the device is then treated like a slingshot or a similar device, and may it be made at all?"*
>
> The words "no rubber or elastic band" and "a gear ... has a gap in its teeth" must then be marked as true only for the present version.

## 1. The answer first

- **Under 1 kg looks possible: 410 g by the sum, 510 g with a quarter in reserve.** That is with winch, trigger, motor and electronics, without anchor and battery. A Californian university and a space agency built one of 543 g (**measured** [1]), so the number is believable.
- **The 6 kg are not needed for the throw.** They come from one car motor that has to do every job.
- **How the new one works:** rubber tubes throw, a small gear motor winds, two tiny servos release. The winch pulls the anchor back into the barrel and stretches the rubber with the same line.
- **A 250 g anchor flies 4.6 m** (3.3 to 5.8 m, because the rubber is not measured), at 7.1 m/s, with 6.2 J. The rubber stores 9.4 J.
- **The line pulls from 12 cm above the ground, not 55.** The tight line itself swings the barrel down. A 5 kg rover then tips at 54 N instead of 29 N, a 10 kg rover at 116 N instead of 43 N.
- **Is not throwing better? Yes, if you can choose.** A rover that sets its anchor on good ground *before* it gets stuck needs no thrower, saves about 120 g and can press the anchor in. Throwing is only better for a rover that is **already stuck**.
- **A light launcher does not hold better.** The anchor still decides. But the set needs less pull: a 5 kg rover on a 30 degree slope with freely rolling wheels needs 38 N instead of 77 N.

<img src="img/whole.png" width="62%" alt="The whole launcher"> <img src="img/throw_and_pull.png" width="36%" alt="Throw and pull">

## 2. Where the 6 kg are today

Printed parts from the parts list (calculated from the shapes), the rest from the project's own weight study.

| Group | Grams | What it is for | Why it is there |
|---|---|---|---|
| Car wiper motor | 1100 to 1280 | everything | free, strong, holds without current. **Not weighed** |
| Fitting that motor | 410 | plate, cover, joint, shaft | only because of the wiper motor |
| Gears that share the motor with the winch | 733 | main gear, three equal gears, gear stand | only because of one motor for two jobs |
| Gears that draw the sled, two one-way bearings | 369 + 240 | rack drive | only because the line does not draw the sled |
| Rail and side plates | 998 | guide the sled, take the force | needed, but thick, because it is plain PLA |
| Deck and electronics box | 938 | base plate | only because the parts stand apart |
| The winch itself | 283 | drum, frame, shaft | needed |
| Sled, pins, bumpers, contacts | 210 | push the anchor, stop softly | needed |
| Three steel springs | 160 | energy | needed, but heavy |
| Wires, driver, small computer, screws | 250 | | needed |
| **Sum** | **5.7 to 5.9 kg** | | **about 2.9 kg only for the car motor and for one motor doing it all** |

## 3. Ways to throw, compared

Goal: about 6 J in a 250 g anchor. "Thrower" is without winch and electronics. Weights marked C are calculated in `src/sums.py`, G are my guess.

| Way | Energy per gram | Thrower weighs | Parts cost | Comes back as speed | Verdict |
|---|---|---|---|---|---|
| **Rubber tube, pulled** | 2.1 J (C) | **123 g** (C) | A$10 | about 80 % (G) | **winner.** Ages in sun, must be renewed |
| Steel pull springs, the ones we own | 0.09 J (C) | 250 g (C) | A$0 | about 95 % (G) | **plan B**, very even, never tired |
| Steel spring pushing in a tube | 0.2 J at best (C) | about 220 g (G) | A$20 | 85 %, rubs in the tube (G) | heavier, no gain |
| Glass or carbon bow | 0.2 J in a simple shape (C) | about 170 g (G) | A$40 | 80 % (G) | 50 cm wide, looks like a weapon |
| Two spinning wheels | stores 36 J (C) | about 330 g (G) | A$80 | about 40 %, they slip (G) | nothing is loaded until they spin: safest. Two more motors, the line gets in the way |
| Swinging arm | rubber again | about 180 g (G) | A$15 | 60 % (G) | sweeps half a metre over the rover |
| Drone carries it | | 500 g or more (G) | A$300 or more | | farthest and most exact, but rules, a pilot and spinning blades beside a line |
| Rover drives out, leaves it there | none | **0 g** | A$0 | | **best if done before it is stuck** |
| Folding pole, 4 m | none | 140 g + a drive (G) | A$50 | | 250 g at its tip turns with 12.8 N m, a 5 kg rover resists 7.4: **it tips over** |

## 4. How it works

<img src="img/breech.png" width="46%" align="right" alt="The rear end">

1. **Draw.** The winch winds in. The anchor's rod sits in the sled, the sled comes back 20 cm, a hook snaps over its tail. About 3 s.
2. **Free the drum.** The motor gives a little line, so the hook carries the load. The clutch servo lifts the pawl and pulls the clutch ring back. The drum is loose.
3. **Throw.** The trigger servo lifts the hook. The sled stops on two soft rings, the anchor flies on and pulls line off the loose drum.
4. **Pull.** Clutch and pawl fall back in by themselves (spring from a ball pen). From about 40 N on the barrel lies flat. The pawl holds without current.
5. **Home again.** The anchor's rod slides into the funnel, tail first.

**The safety ideas stay:**
- **Two separate actions.** The hook and the line both hold the sled. If only the hook slips, the locked drum still holds the anchor. If only the clutch opens, the hook holds. Checked in the shapes, not on a machine.
- **Red bar, put on by hand.** It stands in front of the drawn sled. The plug that feeds both servos should hang on this bar, so with the bar on nothing can move. (The plug is not drawn yet.)
- **Empty for transport.** The winch takes the load again, the hook lifts, the motor lets the sled forward slowly.
- **Nobody in the lane.** Keep the zone of 20 x 10 m. Worst case without a line: 8.4 m, 9.1 m/s, 11.3 J.
- **New rule: rubber fits the anchor.** 200 to 250 g: four strands of 3 x 5 mm tube. 150 g: four of 2 x 4 mm (4.6 m). 100 g: two strands, crosswise (only 3.7 m). A 100 g anchor on four thick strands would leave at 10.5 m/s and fly 9.9 m without line: **never do that**.

## 5. The winch

- **Motor: 99:1 gear motor, 25 mm thick, 12 V, 91 g** (maker's data [2]). Stall 2.8 N m, 100 turns a minute without load, 5 A at stall.
- **The gears are the limit, not the motor.** The maker allows 0.39 N m for long and 0.78 N m for short [3]. So the drum must be thin: 15 mm.
- **On this drum:** 43 N for long, 85 N for short. 40 N at 7 to 8 cm/s and 0.9 A, 80 N at 6 to 7 cm/s and 1.5 A. Drawing the rubber needs 95 % of the short limit, for about a second.
- **Lighter does not work:** the small N20 motors we own are far too weak. **Heavier** (37 mm, 210 g [4]) would last longer. A small worm motor holds by itself, but the one I found weighs 165 g and stalls at only 0.22 N m [5].
- **Brake:** a printed pawl on the drum. A soft finger (0.5 N) stops the drum from running on.
- **Line:** 6.5 m of 0.5 mm braid of the 65 lb class, as in [1]. Factor 3.6 at 80 N.
- **The driver must cut the current at 1.7 A.** Stalled, the motor would break its own clutch bar.

## 6. Weight and strength

| Part | g | | Part | g |
|---|---|---|---|---|
| Motor (maker) | 91 | | Rear housing, PETG | 79 |
| Metal hub on its shaft (G) | 7 | | Foot on the rover, PETG | 49 |
| Two 9 g servos with horns | 20 | | Muzzle, PETG | 21 |
| Carbon tubes 10/8 mm, 0.76 m | 34 | | Sled, PPA-CF | 21 |
| Rubber, strap, line | 12 | | Drum, clutch, fork, pawl, hook | 21 |
| Driver, computer, wires (G) | 35 | | Two soft rings, TPU | 2 |
| Screws, glue (G) | 18 | | **Sum** | **410** |

The red bar (22 g) stays with the person. All prints fit on the 256 mm bed; the longest is 11 cm. No two parts cut into each other in 13 checked positions.

**The three weakest places** (factor = what it holds divided by the load; strengths are data sheet or guessed values, none tested):

| Place | Load | Factor | What to do |
|---|---|---|---|
| Ears of the foot | 80 N pulled 20 degrees **down**, anchor very near | 2.5 | limit the pull to 30 N on the last metre: 6.6 |
| Six sided bar of the clutch, 7 mm | motor at the gear limit | 2.7 | falls to 0.7 if the motor stalls: current limit |
| Glue between muzzle and tubes | sled hits the rings, up to 1100 N | 2.9 | roughen, glue, add one cross pin |

The motor shaft straight in plastic would have had a factor of 0.4. So a metal hub must be bought.

## 7. Flight and tipping

| Anchor | Leaves at | Lands at, with line | Without line | Highest point |
|---|---|---|---|---|
| 250 g | 7.1 m/s | **4.6 m** | 5.4 m | 1.2 m |
| 200 g | 7.8 m/s | 5.2 m | 6.4 m | 1.4 m |
| 150 g, thin tube | 7.6 m/s | 4.6 m | 6.1 m | 1.3 m |
| 100 g, two strands | 7.3 m/s | 3.7 m | 5.5 m | 1.2 m |

Barrel at 38 degrees. The sums count line weight, line drag in air, the loose drum and air on the anchor. The speed was worked out twice, step by step and from the energy: the same.

| Rover | Tips today (6 kg, line at 55 cm) | Tips with the new one | Same, uphill 20 degrees | If the barrel stays **up** | Safe pull, two thirds | Needed on 30 degrees, freely rolling wheels |
|---|---|---|---|---|---|---|
| 5 kg | 29 N | **54 N** | 74 N | 20 N | 36 N | 38 N |
| 10 kg | 43 N | **116 N** | 152 N | 42 N | 77 N | 71 N |

The project's own older sum gives 27 and 40 N for today, close to mine. Guessed rover: 30 cm between the axles, weight in the middle, front edge 5 cm ahead of the front axle. *Corrected on 24 December: the last column takes a drag of 0.2, that is freely rolling wheels, not dead ones. With locked wheels it is much more, see `../which_ground/WHICH_GROUND.md`, section 4.* **A 5 kg rover is only just enough.** The last column but two shows why the hinge matters: if it jams, the new one is worse than the old one.

## 8. What would have to be bought (next version only)

Nothing of this is needed for the present machine. Prices without postage, December 2026.

| Thing | Price | Seen |
|---|---|---|
| Gear motor 99:1, 25 mm, 12 V | US$32.95 | [2] |
| Metal hubs for a 4 mm shaft, two | US$10.95 | [6] |
| Motor driver with current limit | US$11.94 | [7] |
| Two 9 g servos | US$16.80 | [8] |
| Carbon tube 10/8 mm, 1 m | £11.00 + tax | [9] |
| Latex tube 3 x 5 mm, 2 m | about A$8 | in a search only, page not opened |
| Braided line 0.5 mm, 65 lb | about A$15 | guess |
| **All together** | **about A$155** | US$1 = A$1.50, £1 = A$2.00, guessed |

Printed from what is there: about 195 g of PETG, PPA-CF and TPU.

## 9. The three most likely reasons why it fails

1. **The line tangles.** The loose drum runs on when the anchor lands, loops jump over the rim, the next pull jams. Line is also wound without a guide. The university team lets the line slip off the end of a standing spool instead. *Test first:* drum, soft finger and a 250 g weight thrown by hand, 20 times. More than one tangle: change to a standing spool.
2. **The rubber is not what I calculated.** Its stiffness comes from published pulls of exercise bands [10], with a guessed band thickness. Cold, sun and hours of waiting make it weaker. 20 % softer means about 3.5 m. *Test first:* hang bottles of water on 7 cm of tube until it is 30 cm long. It should pull 18 N. If not: two of our steel springs, plus about 130 g and a barrel 13 cm longer ([PLAN_B.md](PLAN_B.md)).
3. **The anchor's rod sticks or the barrel does not swing down.** The heavy head bends the rod in the muzzle; the university team lost energy exactly there [1]. Sand in the hinge or a weak strap leaves the barrel up, and then the rover tips early. *Test first:* the hinge with a luggage scale. The program needs a contact that says "barrel is flat" before it pulls hard. (Not drawn yet.)

Also open: the present dart (6.5 cm wide) **does not fit**. This launcher wants an anchor with an 8 mm rod, 30 cm long, and the rod counts in the anchor's weight. The hold of such an anchor in garden soil is unknown. In dry beach sand a 250 g plough held about 75 N (**measured** [1]).

## 10. Files, checks, sources

[PLAN_B.md](PLAN_B.md) the same with steel springs, [HALF_WAY.md](HALF_WAY.md) what to do with the parts he owns. `src/params.py` sizes, `cad.py` shapes, `check.py` clashes and locks, `sums.py` all sums, `weigh_present.py` section 2, `render.py` pictures, `stl/` 12 parts. Run: `pip install -r src/requirements.txt`, then `python cad.py`, `check.py`, `sums.py` (all under half a minute).

**Not checked:** slicing, screws and wiring in detail, wear, fatigue, wet nylon, a real motor's heat, the law. The three small sums for bow, wheels and arm are rough.

Opened by me: [1] [launcher paper, ICRA 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf) [2] [gear motor](https://www.pololu.com/product/3207) [3] [its data sheet](https://www.pololu.com/file/0J1829/pololu-25d-metal-gearmotors.pdf) [4] [37 mm motor](https://www.pololu.com/product/4755/specs) [5] [worm motor](https://media.digikey.com/pdf/data%20sheets/seeed%20technology/108990007_web.pdf) [6] [hubs](https://www.pololu.com/product/1081) [7] [driver](https://www.pololu.com/product/4035) [8] [servo](https://www.pololu.com/product/2818) [9] [carbon tube](https://www.easycomposites.co.uk/10mm-roll-wrapped-carbon-fibre-tube-metric) [10] [band pulls](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4868225/fullTextXML)
